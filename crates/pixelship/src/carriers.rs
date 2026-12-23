//! Carriers, to the scale of their fighters. The hull is made of halls: each ramp of the V
//! goes down through a gate into its own hangar, a long vault that runs in to the core of the
//! ship. Few craft are outside; the bulk is where the others are.

use crate::hangars::Ramp;
use crate::mask::{Mask, Pt};
use crate::paint::{Frame, Mat};
use crate::yards::Ship;
use crate::{Class, Spec, Yard};

/// Half width of a ramp: room for a fighter's wings; and of the wall beside it.
const HALF: f32 = 150.0;
const WALL: f32 = 58.0;
const RAMP: f32 = 830.0;

impl Ship {
    /// A body given in pixels, for the right side or astride the axis.
    fn mass(&mut self, right: &[Pt], z: f32) -> Mask {
        let c = self.plating();
        let m = Mask::sym(right);
        self.p.armour(&m, z, c);
        if self.spec.yard == Yard::Ferraille {
            let n = m.area() as i32 / 90_000 + 1;
            self.patches(&m, z, n);
        } else {
            self.livery(&m, z);
        }
        m
    }

    pub(crate) fn carrier(&mut self) {
        let l = self.p.len;
        let yard = self.spec.yard;
        let scrap = yard == Yard::Ferraille;
        let plating = self.plating();
        let big = self.class == Class::Porteur;
        let n = if big { 5 } else { 4 };
        let ang = self.p.v(0.78, 0.86);
        let (sn, cs) = ang.sin_cos();
        let pitch = 2.0 * (HALF + WALL) / sn;
        // Half width of the core.
        let c = if big { 330.0 } else { 260.0 };
        let last = l * 0.795;
        let first = last - pitch * (n - 1) as f32;
        let base = if big { 470.0 } else { 330.0 };
        let layout = self.layout;
        let hall = |t: f32| {
            base * match layout {
                0 => 0.45 + 0.85 * t,
                1 => 0.95,
                _ => 0.5 + 0.8 * (t * 3.1).sin().max(0.0),
            }
        };
        // Every ramp from its root on the core outwards.
        let mut ramps: Vec<(f32, Ramp)> = Vec::new();
        let sides: &[f32] = if scrap { &[1.0, -1.0] } else { &[1.0] };
        for s in sides {
            for k in 0..n {
                let t = k as f32 / (n - 1) as f32;
                let h = hall(t) * if scrap { self.p.v(0.7, 1.25) } else { 1.0 };
                let far = RAMP + h;
                let root = (s * c * 0.72, first + pitch * k as f32);
                let f = Frame { x: root.0 + s * sn * far, y: root.1 - cs * far, ang: s * ang };
                ramps.push((*s, Ramp { f, half: HALF, len: RAMP, hall: h }));
            }
        }
        // The hull under it all: bow, flanks a little inside the mouths, a heavy stern.
        let bow: Vec<Pt> = match yard {
            Yard::Cinabre => vec![(0.75, 0.0), (0.95, 0.03), (1.0, 0.3), (1.3, 0.42), (1.3, 0.56)],
            Yard::Egide => vec![(0.1, 0.0), (0.45, 0.1), (0.7, 0.26), (1.1, 0.4), (1.15, 0.55)],
            Yard::Orfroi => vec![(0.04, -0.06), (0.16, 0.06), (0.5, 0.18), (0.45, 0.25), (0.95, 0.36), (1.0, 0.52)],
            Yard::Halden => vec![(0.9, 0.02), (1.15, 0.06), (1.15, 0.24), (0.85, 0.28), (0.85, 0.34), (1.35, 0.4), (1.35, 0.56)],
            _ => vec![(0.6, 0.0), (1.2, 0.08), (0.95, 0.24), (1.4, 0.38), (1.2, 0.55)],
        };
        let bow = if layout == 1 { vec![(0.78, 0.0), (0.92, 0.02), (0.92, 0.36), (1.25, 0.5), (1.25, 0.6)] } else { bow };
        let mut hull: Vec<Pt> = bow.iter().map(|p| (p.0 * c, p.1 * first)).collect();
        for (_, r) in ramps.iter().take(n) {
            let q = r.f.world(0.0, 230.0);
            hull.push((q.0, q.1));
        }
        let aft = ramps[n - 1].1.f.world(0.0, 230.0);
        hull.extend([(aft.0 * 0.97, aft.1 + 420.0), (aft.0 * 0.8, l * 0.86), (c * 2.35, l * 0.9), (c * 2.35, l * 0.955), (c * 1.9, l * 0.985), (0.0, l * 0.985)]);
        let m = self.mass(&hull, 2.0);
        self.p.fringe(&m, 0.8, 0.7);
        // Piers, one around each ramp and its hall, with horns at their outer corners.
        for (s, r) in &ramps {
            let w = HALF + WALL;
            let pier = r.mask(w, -34.0, r.len + r.hall);
            for q in [-1.0, 1.0] {
                let a = q * (HALF + WALL * 0.5);
                let h = WALL * 0.5;
                let at = |x: f32, y: f32| r.f.world(a + x, y);
                let horn: Vec<Pt> = match yard {
                    Yard::Cinabre => vec![at(-h, 60.0), at(-h, -66.0), at(-h * 0.6, -84.0), at(h * 0.6, -84.0), at(h, -66.0), at(h, 60.0)],
                    Yard::Egide => vec![at(-h, 60.0), at(-h, -40.0), at(0.0, -170.0), at(h * 0.6, -120.0), at(h, -20.0), at(h, 60.0)],
                    Yard::Orfroi => vec![at(-h, 60.0), at(-h * 0.8, -50.0), at(-2.5, -230.0), at(2.5, -230.0), at(h * 0.8, -50.0), at(h, 60.0)],
                    Yard::Halden => vec![at(-h, 60.0), at(-h, -30.0), at(-h * 1.5, -40.0), at(-h * 1.5, -110.0), at(h * 1.5, -110.0), at(h * 1.5, -40.0), at(h, -30.0), at(h, 60.0)],
                    _ => vec![at(-h, 60.0), at(-h * 1.2, -40.0), at(h * 0.2, -120.0), at(h, -70.0), at(h, 60.0)],
                };
                let m = Mask::poly(&horn);
                self.p.armour(&m, 2.2, plating);
                match yard {
                    Yard::Cinabre => self.p.colour_all(&m, 2.2, |x, y| r.f.local(x, y).1 as i32 % 34 < -17, Mat::Mark),
                    Yard::Halden => self.p.colour_all(&m, 2.2, |x, y| r.f.local(x, y).1 < -84.0, Mat::Accent),
                    _ => self.p.trim(&m, 2.2, 4, 3, 0.0, l * 2.0, Mat::Accent),
                }
            }
            self.p.armour(&pier, 2.4, plating);
            if scrap {
                self.patches(&pier, 2.4, 5);
            }
            // The rim of the pier in the colour of the yard.
            self.p.trim(&pier, 2.4, 6, 4, 0.0, l * 2.0, if yard == Yard::Cinabre { Mat::Mark } else { Mat::Accent });
            self.p.ramp(r);
            self.p.hall(r, HALF + 26.0, 4.9);
            // Guns on the walls, beside the ramp and beside the hall.
            for q in [-1.0, 1.0] {
                for b in [70.0, 330.0, 590.0] {
                    let o = r.f.world(q * (HALF + WALL * 0.5), b + if q > 0.0 { 40.0 } else { 0.0 });
                    let r = if b < 100.0 { 21.0 } else { 14.0 };
                    self.p.turret(o.0.round(), o.1.round(), r, s * ang + q * 0.5 * (b / 600.0), 2);
                }
            }
        }
        // The core rides over the inner end of the halls.
        let (a, b) = (first * 0.46, l * 0.95);
        let core: Vec<Pt> = vec![(c * 0.55, a), (c * 0.8, a + 60.0), (c * 0.8, first - 60.0), (c, first + 20.0), (c, l * 0.42), (c * 0.86, l * 0.45), (c * 0.86, l * 0.68), (c, l * 0.71), (c * 1.1, l * 0.82), (c * 1.5, l * 0.87), (c * 1.5, l * 0.93), (c * 1.1, b), (0.0, b)];
        let runway = layout == 1;
        let mut core = core;
        if runway {
            // A ramp in the bow as well, straight ahead.
            let r = Ramp { f: Frame { x: 0.0, y: 26.0, ang: 0.0 }, half: HALF, len: RAMP.min(first * 0.9), hall: 240.0 };
            self.p.ramp(&r);
            self.p.hall(&r, HALF + 26.0, 4.9);
            ramps.push((0.0, r));
            core.retain(|p| p.1 > r.len + 180.0);
            core.insert(0, (c * 0.6, r.len + 170.0));
        }
        self.mass(&core, 6.0);
        // Along the spine: main guns ahead, the citadel, then what keeps the ship alive.
        let start = core[0].1;
        let top = l * if big { 0.42 } else { 0.45 };
        let mut y = start + 110.0;
        while y < top - 150.0 {
            self.p.turret(0.0, y.round(), 46.0, 0.0, 3);
            self.p.turret((c * 0.62).round(), (y + 70.0).round(), 17.0, 0.5, 2);
            if scrap {
                self.p.turret(-(c * 0.62).round(), (y + 60.0).round(), 17.0, -0.5, 2);
            }
            y += 215.0;
        }
        let w = c * 0.76;
        let tiers = [(1.0, 0.0, 1.0), (0.78, 0.07, 0.9), (0.6, 0.15, 0.78)];
        let h = if big { 760.0 } else { 600.0 };
        for (i, (k, from, to)) in tiers.into_iter().enumerate() {
            let (a, y0, y1) = (w * k, top + h * from, top + h * to);
            let shape = vec![(a * 0.45, y0), (a * 0.95, y0 + 70.0), (a, y0 + 130.0), (a, y1 - 90.0), (a * 0.7, y1), (0.0, y1)];
            let m = Mask::sym(&shape);
            let z = 7.4 + 1.7 * i as f32;
            self.p.armour(&m, z, plating);
            self.p.windows(&m, z);
            for q in [0.35, 0.7] {
                self.p.turret((a * 0.8).round(), (y0 + (y1 - y0) * q).round(), 11.0, 0.7, 2);
            }
        }
        self.p.bridge(top + h * 0.2, 170.0, h * 0.44, 12.0);
        for k in 0..3 {
            let q = top + h * (0.72 + 0.09 * k as f32);
            self.p.spike((w * 0.5, q), (w * 0.5 + 150.0, q - 60.0), 2.4, 11.0);
        }
        let mut y = top + h + 90.0;
        let mut i = 0;
        while y < l * 0.86 {
            if i % 3 == 1 {
                self.p.dome(0.0, y, 56.0, Mat::Mark);
                self.p.module((c * 0.6).round(), y, 44.0, 60.0, 7.2);
            } else {
                self.p.module(0.0, y, 74.0, 78.0, 7.2);
                self.p.module((c * 0.62).round(), y, 40.0, 66.0, 7.2);
            }
            if scrap {
                self.p.module(-(c * 0.6).round(), y, 40.0, 56.0, 7.2);
            }
            y += 185.0;
            i += 1;
        }
        self.p.turret(0.0, (l * 0.905).round(), 46.0, 0.0, 3);
        for s in sides {
            for (x, y) in [(1.2, 0.9), (1.9, 0.93)] {
                self.p.turret((s * c * x).round(), (l * y).round(), 32.0, s * 0.8, 3);
            }
            if let Some(e) = self.p.edge(l * 0.855) {
                self.p.turret((s * (e - 70.0)).round(), (l * 0.855).round(), 32.0, s * 0.9, 3);
            }
        }
        // Drives, in number rather than in size.
        let d = if big { 132.0 } else { 108.0 };
        let y = l * 0.985 + 96.0;
        let count = ((c * 1.95) / (d + 5.0)) as i32;
        for s in sides {
            for k in 0..count {
                let x = (k as f32 + 0.5) * (d + 5.0);
                self.p.engine(s * x, y + if k % 3 == 1 { 16.0 } else { 0.0 } - if k > count - 3 { 26.0 } else { 0.0 }, d, 1.0);
            }
        }
        self.ramps = ramps.into_iter().map(|r| r.1).collect();
    }

    /// Two or three craft, at the size they have in their own pictures; numbers on the ramps.
    pub(crate) fn crew(&mut self) {
        let mut ramps = std::mem::take(&mut self.ramps);
        if self.spec.yard != Yard::Ferraille {
            let twins: Vec<Ramp> = ramps.iter().filter(|r| r.f.ang != 0.0).map(|r| r.twin()).collect();
            ramps.extend(twins);
        }
        // From bow to stern, odd to starboard.
        ramps.sort_by(|a, b| a.f.y.total_cmp(&b.f.y).then(b.f.x.total_cmp(&a.f.x)));
        let strip = self.p.pal.strip;
        for (i, r) in ramps.iter().enumerate() {
            self.p.stencil(&r.f, 62.0, i as u32 + 1, 9.0, Some(strip.map(|c| (c as f32 * 0.6) as u8)));
            let core = if self.class == Class::Porteur { 330.0 } else { 260.0 };
            if let Some(b) = r.quiet(self.p.seed, core) {
                self.p.stencil(&r.f, b, i as u32 + 1, 7.0, None);
            }
        }
        let many = if self.class == Class::Porteur { 3 } else { 2 };
        let start = self.p.minor.int(0, ramps.len() as i32 - 1) as usize;
        for i in 0..many {
            let r = &ramps[(start + i * (ramps.len() / many | 1)) % ramps.len()];
            let s = Spec { class: Class::Chasseur, variant: 0, seed: self.spec.seed.wrapping_add(i as u32 / 2), ..self.spec }.draw();
            if i == 1 {
                // Rolling in: the nose is already under the gate.
                self.p.dock(&s, r.f.world(0.0, r.gate() - 96.0), r.f.ang + std::f32::consts::PI, 1.9, Some((r.f, r.gate() + 1.0)));
            } else {
                self.p.dock(&s, r.f.world(0.0, r.pad() * 0.46 + 10.0), r.f.ang, 1.9, None);
            }
            self.p.aboard += 1;
        }
    }
}
