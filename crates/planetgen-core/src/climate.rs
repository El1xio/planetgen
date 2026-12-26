//! Climate of the living worlds: where it rains, and why.
//!
//! The prevailing winds (trades, westerlies, polar easterlies, or the inflow under the star of a
//! locked world) carry the water the seas give off. It falls where the air rises: along the
//! equator, in the middle latitudes, and above all where the wind climbs a range, which leaves a
//! dry shadow behind. What the plants breathe out goes on inland, so that the heart of a large
//! continent is dry and its windward coasts are green. Two seasons are run, the rain belts
//! following the sun: where they disagree the year has a dry season (savannas, monsoons).
//!
//! The result is a small cube texture the ground is coloured from (biomes.wgsl).

use std::sync::Barrier;
use std::sync::atomic::{AtomicU32, Ordering::Relaxed};

use crate::par;
use crate::preset::Preset;
use crate::rivers::{COARSE, cell_dir, cell_of, f16_bits, face_of, face_point};

/// Cells per cube face of the climate.
pub const RES: u32 = 128;
/// Steps of the air: enough to cross the widest continent.
const STEPS: usize = 110;

/// Everything the climate depends on.
pub fn key(p: &Preset) -> String {
    format!("{} {} {}", crate::rivers::key(p), p.rotation.tilt, p.rotation.period)
}

type V3 = [f32; 3];

fn gauss(x: f32) -> f32 {
    (-x * x).exp()
}

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

fn norm(v: V3) -> V3 {
    let l = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().max(1e-9);
    v.map(|x| x / l)
}

fn dot(a: V3, b: V3) -> f32 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

/// The four cells around a direction and their weights, across the cube's edges too.
fn stencil(d: V3) -> [(u32, f32); 4] {
    let n = RES as f32;
    let (f, a, b) = face_of(d);
    let (x, y) = ((a * 0.5 + 0.5) * n - 0.5, (b * 0.5 + 0.5) * n - 0.5);
    let (x0, y0) = (x.floor(), y.floor());
    let (fx, fy) = (x - x0, y - y0);
    let at = |i: f32, j: f32| cell_of(face_point(f, (i + 0.5) / n * 2.0 - 1.0, (j + 0.5) / n * 2.0 - 1.0), RES) as u32;
    [
        (at(x0, y0), (1.0 - fx) * (1.0 - fy)),
        (at(x0 + 1.0, y0), fx * (1.0 - fy)),
        (at(x0, y0 + 1.0), (1.0 - fx) * fy),
        (at(x0 + 1.0, y0 + 1.0), fx * fy),
    ]
}

/// Annual mean temperature (°C) of a slider temperature, as biomes.wgsl reads it.
fn celsius(t: f32, freezing: f32) -> f32 {
    35.0 * (t - freezing) - 8.0
}

/// Rain (about 1 in a wet climate), how much of it is missing in the dry season (0..1),
/// distance to the sea (0 on the shore, 1 deep inland), 0. rgba f16, 6 layers of RES x RES.
///
/// `height`: the relief without rivers, 6 layers of COARSE x COARSE.
pub fn climate_field(p: &Preset, height: &[f32]) -> Vec<u16> {
    let total = (6 * RES * RES) as usize;
    let ratio = COARSE / RES;
    let level = p.liquid.level;
    // Mean relief of each cell, above the sea.
    let mut land = vec![0.0f32; total];
    let mut e = vec![0.0f32; total];
    for c in 0..total {
        let nn = (RES * RES) as usize;
        let (f, r) = (c / nn, c % nn);
        let (j, i) = (r as u32 / RES, r as u32 % RES);
        for dj in 0..ratio {
            for di in 0..ratio {
                let k = f * (COARSE * COARSE) as usize + ((j * ratio + dj) * COARSE + i * ratio + di) as usize;
                let h = height[k] - level;
                e[c] += h.max(0.0);
                land[c] += if h > 0.0 { 1.0 } else { 0.0 };
            }
        }
        let k = 1.0 / (ratio * ratio) as f32;
        e[c] *= k;
        land[c] *= k;
    }
    let dirs: Vec<V3> = par::make(total, |c| cell_dir(c, RES));
    let locked = p.climate.tidal;
    let star = norm(p.star.direction);
    // The slower a world turns, the wider its cells of air: one per hemisphere at the limit.
    let wide = (p.rotation.period.max(1.0) / 24.0).powf(0.35).clamp(0.7, 2.6);
    // (Past 90 degrees the axis is upside down, but in its own frame the planet turns, and its
    // winds blow, as all the others.)
    let tilt = if p.rotation.tilt > 90.0 { 180.0 - p.rotation.tilt } else { p.rotation.tilt };
    // How far the rain belts follow the sun (never quite still: the seas lag behind).
    let swing = if locked { 0.0 } else { (tilt * 0.45).clamp(4.0, 16.0) };

    let season = |lat0: f32| -> Vec<f32> {
        // Where the air of each cell comes from, how fast it rains there, what it can hold.
        #[derive(Clone, Copy, Default)]
        struct Air {
            from: [(u32, f32); 4],
            lift: (f32, f32),
            hold: f32,
        }
        let air = par::make(total, |c| {
            let d = dirs[c];
            let (wind, belt, t);
            if locked {
                // Air flows in towards the point under the star and rises there.
                let mu = dot(d, star);
                let w = norm([star[0] - d[0] * mu, star[1] - d[1] * mu, star[2] - d[2] * mu]);
                let ang = mu.clamp(-1.0, 1.0).acos().to_degrees();
                wind = w;
                belt = 0.3 + 1.3 * gauss(ang / 38.0);
                t = p.climate.pole_temperature + (p.climate.equator_temperature - p.climate.pole_temperature) * (mu * 0.5 + 0.5).clamp(0.0, 1.0).powf(1.6);
            } else {
                let lat = d[1].clamp(-1.0, 1.0).asin().to_degrees();
                let phi = lat - lat0;
                let a = (phi.abs() / wide).min(90.0);
                let s = (std::f32::consts::PI * a / 30.0).sin();
                let u = -s - 0.35 * gauss(a / 9.0);
                let v = -phi.signum() * 0.55 * s;
                let l = (d[0] * d[0] + d[2] * d[2]).sqrt().max(1e-3);
                // (The way the planet turns, as in sim.wgsl.)
                let east = [-d[2] / l, 0.0, d[0] / l];
                let north = [-d[0] * d[1] / l, l, -d[2] * d[1] / l];
                wind = norm([east[0] * u + north[0] * v, north[1] * v, east[2] * u + north[2] * v]);
                // Rising air on the equator and around 50 degrees, sinking around 27.
                belt = 0.42 + 1.35 * gauss(a / 11.0) - 0.3 * gauss((a - 26.0) / 8.0) + 0.5 * gauss((a - 50.0) / 14.0);
                t = p.climate.equator_temperature
                    + (p.climate.pole_temperature - p.climate.equator_temperature) * ((lat - lat0 * 0.5).to_radians().sin().abs()).powf(1.4);
            }
            let step = std::f32::consts::FRAC_PI_2 / RES as f32 * 1.1;
            let up = norm([d[0] - wind[0] * step, d[1] - wind[1] * step, d[2] - wind[2] * step]);
            let st = stencil(up);
            let before: f32 = st.iter().map(|&(k, w)| e[k as usize] * w).sum();
            let tc = celsius(t - p.climate.lapse_rate * e[c], p.climate.freezing);
            let lift = (belt * 0.034, ((e[c] - before) * 14.0).clamp(0.0, 0.45));
            // Warm air holds more water. (Past the boiling point of a scorched face the seas are gone.)
            let dry = 1.0 - smooth(p.climate.boiling - 0.7, p.climate.boiling, t);
            Air { from: st, lift, hold: ((tc.min(40.0) - 26.0) * 0.05).exp().max(0.04) * dry }
        });
        // The same threads go through all the steps, each with its share of the cells, and wait
        // for one another in between. (Atomics only so that all may read what each writes.)
        let cells = |f: &dyn Fn(usize) -> f32| -> Vec<AtomicU32> { (0..total).map(|c| AtomicU32::new(f(c).to_bits())).collect() };
        let q = [cells(&|c| air[c].hold * 0.6), cells(&|_| 0.0)];
        let mut rain = vec![0.0f32; total];
        // (Two seasons at a time.)
        let share = total.div_ceil((par::threads() / 2).max(1));
        let gate = Barrier::new(total.div_ceil(share));
        std::thread::scope(|s| {
            for (k, rn) in rain.chunks_mut(share).enumerate() {
                let (q, air, land, gate) = (&q, &air, &land, &gate);
                s.spawn(move || {
                    for step in 0..STEPS {
                        let (q, next) = (&q[step % 2], &q[1 - step % 2]);
                        for (i, rn) in rn.iter_mut().enumerate() {
                            let c = k * share + i;
                            let Air { from, lift: (belt, climb), hold } = air[c];
                            let mut a: f32 = from.iter().map(|&(k, w)| f32::from_bits(q[k as usize].load(Relaxed)) * w).sum();
                            // Eddies mix the air a little with what was there.
                            a = a * 0.93 + f32::from_bits(q[c].load(Relaxed)) * 0.07;
                            // Over the sea it fills up again.
                            let sea = 1.0 - land[c];
                            a += (hold * 0.85 - a).max(0.0) * 0.16 * sea;
                            let shower = a * (belt + climb);
                            // Whatever the colder air can no longer hold falls too.
                            let excess = (a - shower - hold).max(0.0) * 0.6;
                            // Forests and wet ground give about half of it back.
                            let kept = 0.5 * land[c];
                            next[c].store((a - shower * (1.0 - kept) - excess).max(0.0).to_bits(), Relaxed);
                            *rn = shower + excess;
                        }
                        gate.wait();
                    }
                });
            }
        });
        rain
    };
    let (a, b) = std::thread::scope(|s| {
        let a = s.spawn(|| season(swing));
        let b = season(-swing);
        (a.join().expect("climate"), b)
    });

    // Distance to the sea, spread cell by cell.
    let mut far: Vec<f32> = land.iter().map(|&l| if l < 0.5 { 0.0 } else { 1e3 }).collect();
    let around: Vec<[u32; 4]> = {
        let s = std::f32::consts::FRAC_PI_2 / RES as f32;
        par::make(total, |c| {
            let d = dirs[c];
            let t = if d[1].abs() > 0.9 { [1.0, 0.0, 0.0] } else { [0.0, 1.0, 0.0] };
            let t1 = norm([t[1] * d[2] - t[2] * d[1], t[2] * d[0] - t[0] * d[2], t[0] * d[1] - t[1] * d[0]]);
            let t2 = [d[1] * t1[2] - d[2] * t1[1], d[2] * t1[0] - d[0] * t1[2], d[0] * t1[1] - d[1] * t1[0]];
            let go = |v: V3, k: f32| cell_of(norm([d[0] + v[0] * s * k, d[1] + v[1] * s * k, d[2] + v[2] * s * k]), RES) as u32;
            [go(t1, 1.0), go(t1, -1.0), go(t2, 1.0), go(t2, -1.0)]
        })
    };
    // (Each round reaches the cells one farther than the last.)
    let mut left: Vec<u32> = (0..total as u32).filter(|&c| far[c as usize] > 0.0).collect();
    for ring in 0..40 {
        let before = left.len();
        left.retain(|&c| {
            let near = around[c as usize].iter().any(|&k| far[k as usize] == ring as f32);
            if near {
                far[c as usize] = ring as f32 + 1.0;
            }
            !near
        });
        if left.len() == before {
            break;
        }
    }

    // Showers drift: the grid's own steps are smoothed out.
    let blur = |v: Vec<f32>| -> Vec<f32> {
        let mut v = v;
        for _ in 0..2 {
            v = par::make(total, |c| v[c] * 0.4 + around[c].iter().map(|&k| v[k as usize]).sum::<f32>() * 0.15);
        }
        v
    };
    let (a, b) = (blur(a), blur(b));
    let mut out = vec![0u16; total * 4];
    for c in 0..total {
        let mean = 0.5 * (a[c] + b[c]);
        let dry = 1.0 - a[c].min(b[c]) / mean.max(1e-5);
        out[c * 4] = f16_bits(mean * 48.0);
        out[c * 4 + 1] = f16_bits(dry.clamp(0.0, 1.0));
        out[c * 4 + 2] = f16_bits((far[c].min(40.0) / 24.0).min(1.0));
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn half(x: u16) -> f32 {
        let (e, m) = ((x >> 10) & 31, (x & 1023) as f32);
        if e == 0 { m / 1024.0 / 16384.0 } else { (1.0 + m / 1024.0) * 2f32.powi(e as i32 - 15) }
    }

    /// A continent on the equator, with a range across it: the easterly trades must leave its
    /// windward (eastern) side wet and the ground behind the range drier.
    #[test]
    fn ranges_cast_a_rain_shadow() {
        let mut p = Preset::default();
        p.liquid.level = 0.0;
        let lon = |d: V3| d[2].atan2(d[0]).to_degrees();
        let n = (6 * COARSE * COARSE) as usize;
        let h: Vec<f32> = (0..n)
            .map(|c| {
                let d = cell_dir(c, COARSE);
                let (la, lo) = (d[1].asin().to_degrees(), lon(d));
                if la.abs() < 35.0 && lo.abs() < 30.0 { 0.02 + 0.25 * gauss((lo - 12.0) / 4.0) } else { -0.2 }
            })
            .collect();
        let mut q = p.clone();
        let f = climate_field(&p, &h);
        let rain = |lo: f32| {
            let (s, c) = lo.to_radians().sin_cos();
            half(f[cell_of([c, 0.05, s], RES) * 4])
        };
        assert!(rain(14.0) > 1.5 * rain(0.0), "{} {}", rain(14.0), rain(0.0));
        assert!(rain(24.0) > rain(-20.0), "{} {}", rain(24.0), rain(-20.0));
        // Upside down, a planet still turns the same way in its own frame.
        (p.rotation.tilt, q.rotation.tilt) = (170.0, 10.0);
        assert!(climate_field(&p, &h) == climate_field(&q, &h));
    }
}
