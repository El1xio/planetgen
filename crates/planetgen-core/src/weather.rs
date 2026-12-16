//! The weather of a gas giant, laid out on the CPU and handed to the generation shader:
//! where its bands are, and which storms live where.
//!
//! Built from the bands up, as on Jupiter and Saturn:
//! - light zones (rising air, high thick clouds) alternate with dark belts (sinking air,
//!   lower broken clouds), and jet streams run along every zone-belt boundary, one way then
//!   the other;
//! - the shear between two jets makes zones anticyclonic and belts cyclonic, so the white
//!   ovals (anticyclones, high domes of fresh ice) sit in zones and the dark elongated
//!   "barges" (cyclones, holes down to the deeper, warmer layer) sit in belts;
//! - a great storm is a large anticyclone in a southern tropical zone, wide enough to bite
//!   into the belt next to it, with a turbulent wake trailing downstream;
//! - convective plumes erupt on the jets and are drawn out into streamers by them;
//! - every vortex leaves a wake on the side where the faster jet sweeps past it.

use crate::preset::Preset;
use crate::random::Rng;

pub(crate) const MAX_BANDS: usize = 64;
pub(crate) const MAX_STORMS: usize = 48;

/// Storm kinds, as read by the shader.
pub(crate) const OVAL: f32 = 0.0;
pub(crate) const BARGE: f32 = 1.0;
pub(crate) const GREAT: f32 = 2.0;
pub(crate) const PLUME: f32 = 4.0;

pub(crate) struct Weather {
    /// Band boundaries, 0 (south pole) to 1 (north pole), `bands + 1` of them, packed by 4.
    pub bounds: [[f32; 4]; MAX_BANDS / 4 + 1],
    /// Two vec4 per storm: centre direction + half-height (radians), then
    /// east-west stretch, kind, spin (+1 / -1), wake (signed: direction along east, strength).
    pub storms: [[f32; 4]; MAX_STORMS * 2],
    pub count: usize,
}

/// Number of bands the layout uses.
pub(crate) fn band_count(p: &Preset) -> usize {
    (p.gas.bands.ceil() as usize).clamp(1, MAX_BANDS)
}

impl Weather {
    pub fn new(p: &Preset) -> Weather {
        let mut w = Weather { bounds: [[0.0; 4]; MAX_BANDS / 4 + 1], storms: [[0.0; 4]; MAX_STORMS * 2], count: 0 };
        if !p.gas.enabled {
            return w;
        }

        // Uneven band widths: log-normal around 1, spread by the variance, so broad zones sit
        // next to thin belts and no two giants share a layout.
        let nb = band_count(p);
        let var = p.gas.band_variance.clamp(0.0, 0.95);
        let mut r = Rng::new(p.seed, 0xba4d);
        let widths: Vec<f32> = (0..nb).map(|_| (var * 2.2 * (r.unit() + r.unit() - 1.0)).exp()).collect();
        let total: f32 = widths.iter().sum();
        let mut bounds = vec![0.0f32];
        for wd in &widths {
            bounds.push(bounds.last().unwrap() + wd / total);
        }
        *bounds.last_mut().unwrap() = 1.0;
        for (i, b) in bounds.iter().enumerate() {
            w.bounds[i / 4][i % 4] = *b;
        }

        let pi = std::f32::consts::PI;
        let lat_of = |t: f32| (t - 0.5) * pi;
        let zone = |k: usize| k % 2 == 0;
        // Jet direction on boundary k (between bands k-1 and k): alternates boundary to boundary.
        let jet = |k: usize| if k % 2 == 0 { 1.0f32 } else { -1.0 };
        // Wake side of a vortex in band k: downstream of the jet on its poleward edge.
        let wake_dir = |k: usize, lat: f32| if lat > 0.0 { jet(k + 1) } else { jet(k) };

        let storms = p.gas.storms.clamp(0.0, 1.0);
        let mut r = Rng::new(p.seed, 0x5707);
        let mut list: Vec<([f32; 3], f32, f32, f32, f32, f32)> = Vec::new();
        let dir = |lat: f32, lon: f32| [lat.cos() * lon.cos(), lat.sin(), lat.cos() * lon.sin()];
        // Places a storm unless it overlaps one already there (a few tries at other longitudes).
        let place = |list: &mut Vec<([f32; 3], f32, f32, f32, f32, f32)>, r: &mut Rng, lat: f32, size: f32, stretch: f32, kind: f32, spin: f32, wake: f32, lon: Option<f32>| {
            let fixed = lon.is_some();
            for _ in 0..10 {
                let lon = lon.unwrap_or_else(|| r.range(0.0, 2.0 * pi));
                let c = dir(lat, lon);
                let clear = list.iter().all(|(o, s, st, ..)| {
                    let d = (c[0] * o[0] + c[1] * o[1] + c[2] * o[2]).clamp(-1.0, 1.0).acos();
                    d > (size * stretch + s * st) * 1.05
                });
                if clear {
                    list.push((c, size, stretch, kind, spin, wake));
                    return;
                }
                if fixed {
                    return;
                }
            }
        };
        // Anticyclones turn one way in each hemisphere, cyclones the other.
        let anti_spin = |lat: f32| if lat > 0.0 { -1.0 } else { 1.0 };
        let band = |k: usize| (bounds[k], bounds[k + 1]);
        let zones: Vec<usize> = (0..nb).filter(|&k| zone(k)).collect();
        let belts: Vec<usize> = (0..nb).filter(|&k| !zone(k)).collect();

        // Great storms: in a southern tropical zone, reaching into the belt on their equator side.
        let greats = if storms > 0.25 && r.chance(0.3 + 0.65 * storms) { 1 + (storms > 0.8 && r.chance(0.35)) as usize } else { 0 };
        let mut tropical: Vec<usize> = zones
            .iter()
            .copied()
            .filter(|&k| {
                let (a, b) = band(k);
                let lat = lat_of((a + b) * 0.5);
                (-0.75..-0.15).contains(&lat)
            })
            .collect();
        if tropical.is_empty() {
            tropical = zones.clone();
        }
        for g in 0..greats {
            let Some(&k) = tropical.get((r.next_u32() as usize + g) % tropical.len().max(1)) else { break };
            let (a, b) = band(k);
            let wlat = (b - a) * pi;
            // Pushed towards the equator side of its zone: it carves a hollow into the next belt.
            let lat = lat_of(a + (b - a) * r.range(0.55, 0.7));
            let size = (wlat * 0.62).clamp(0.06, 0.17) * if g == 0 { 1.0 } else { 0.6 };
            let a0 = r.range(1.7, 2.2);
            place(&mut list, &mut r, lat, size, a0, GREAT, anti_spin(lat), wake_dir(k, lat) * 1.0, None);
        }

        // White ovals in the zones, some lined up as a string of pearls on one latitude.
        let ovals = (1.0 + storms * 16.0).round() as usize;
        if !zones.is_empty() && storms > 0.35 && r.chance(0.6) {
            let k = zones[r.next_u32() as usize % zones.len()];
            let (a, b) = band(k);
            let lat = lat_of(a + (b - a) * r.range(0.25, 0.75));
            let size = ((b - a) * pi * 0.3).clamp(0.008, 0.03);
            let n = 4 + r.next_u32() as usize % 6;
            let lon0 = r.range(0.0, 2.0 * pi);
            let step = r.range(0.12, 0.22);
            // Not a row of identical beads: sizes, spacing and latitude wander a little.
            let mut lon = lon0;
            for _ in 0..n {
                let sz = size * r.range(0.65, 1.3);
                let la = lat + r.range(-0.3, 0.3) * size;
                let st = r.range(1.2, 1.7);
                place(&mut list, &mut r, la, sz, st, OVAL, anti_spin(la), wake_dir(k, la) * 0.3, Some(lon));
                lon += step * r.range(0.7, 1.5);
            }
        }
        for _ in 0..ovals {
            if zones.is_empty() {
                break;
            }
            let k = zones[r.next_u32() as usize % zones.len()];
            let (a, b) = band(k);
            let lat = lat_of(a + (b - a) * r.range(0.3, 0.7));
            // Many small ones, a few large: the small ones give the sense of scale.
            let u = r.unit();
            let size = ((b - a) * pi * 0.5 * (0.2 + 0.7 * u * u)).clamp(0.006, 0.07);
            let a0 = r.range(1.3, 2.0);
            let a1 = r.range(0.2, 0.5);
            place(&mut list, &mut r, lat, size, a0, OVAL, anti_spin(lat), wake_dir(k, lat) * a1, None);
        }

        // Barges: dark cyclones drawn out along the belts.
        let barges = (storms * 10.0).round() as usize;
        for _ in 0..barges {
            if belts.is_empty() {
                break;
            }
            let k = belts[r.next_u32() as usize % belts.len()];
            let (a, b) = band(k);
            let lat = lat_of(a + (b - a) * r.range(0.35, 0.65));
            let size = ((b - a) * pi * 0.5 * r.range(0.3, 0.6)).clamp(0.006, 0.045);
            let a0 = r.range(2.4, 3.8);
            let a1 = r.range(0.3, 0.6);
            place(&mut list, &mut r, lat, size, a0, BARGE, -anti_spin(lat), wake_dir(k, lat) * a1, None);
        }

        // Convective plumes on the jets, blown into streamers downstream.
        let plumes = (storms * 12.0).round() as usize;
        for _ in 0..plumes {
            if nb < 2 {
                break;
            }
            let k = 1 + r.next_u32() as usize % (nb - 1);
            let lat = lat_of(bounds[k]);
            if lat.abs() > 1.1 {
                continue;
            }
            let a0 = r.range(0.008, 0.02);
            let a1 = r.range(0.6, 1.0);
            place(&mut list, &mut r, lat, a0, 1.0, PLUME, anti_spin(lat), jet(k) * a1, None);
        }

        list.truncate(MAX_STORMS);
        for (i, (c, size, stretch, kind, spin, wake)) in list.iter().enumerate() {
            w.storms[2 * i] = [c[0], c[1], c[2], *size];
            w.storms[2 * i + 1] = [*stretch, *kind, *spin, *wake];
        }
        w.count = list.len();
        w
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::random::ARCHETYPES;

    #[test]
    fn giants_get_bands_and_storms_in_place() {
        let arch = ARCHETYPES.iter().find(|a| a.prefix == "GAZ").unwrap();
        let mut p = Preset::generate(arch, 7);
        p.gas.storms = 1.0;
        let w = Weather::new(&p);
        let nb = band_count(&p);
        let b = |i: usize| w.bounds[i / 4][i % 4];
        assert_eq!(b(0), 0.0);
        assert_eq!(b(nb), 1.0);
        assert!((1..=nb).all(|i| b(i) > b(i - 1)));
        assert!(w.count > 10, "{}", w.count);
        // Same preset, same weather.
        assert_eq!(Weather::new(&p).storms, w.storms);
        // Ovals in zones, barges in belts.
        for i in 0..w.count {
            let s = w.storms[2 * i];
            let kind = w.storms[2 * i + 1][1];
            let t = s[1].clamp(-1.0, 1.0).asin() / std::f32::consts::PI + 0.5;
            let k = (0..nb).find(|&k| t < b(k + 1)).unwrap_or(nb - 1);
            if kind == OVAL {
                assert_eq!(k % 2, 0);
            }
            if kind == BARGE {
                assert_eq!(k % 2, 1);
            }
        }
    }
}
