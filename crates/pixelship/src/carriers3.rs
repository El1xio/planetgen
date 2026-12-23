//! The carriers of the third rules, for `PIX3-…` codes only: a spine, and decks in a V where
//! the squadrons wait in the open. Nothing here changes any more.

use crate::mask::{Mask, Pt};
use crate::paint::{Frame, Mat};
use crate::yards::Ship;
use crate::{Class, Spec, Yard};

/// Length of a parked fighter, and the room it takes along a deck.
const CRAFT: f32 = 30.0;
const PITCH: f32 = 27.0;

impl Ship {
    pub(crate) fn carrier3(&mut self) {
        let l = self.p.len;
        let yard = self.spec.yard;
        let scrap = yard == Yard::Ferraille;
        let c = self.plating();
        let (sr, br) = self.guns();
        // Decks on a side.
        let n = if self.class == Class::Porteur { 5 } else { 4 };
        let ang = self.p.v(0.66, 0.8);
        let (sn, cs) = ang.sin_cos();
        let runway = self.layout == 1;
        let core = if runway { 0.088 } else { 0.072 };
        // From the first root to the last.
        let (first, last) = (self.p.v(0.35, 0.37), 0.845);
        let pitch = (last - first) / n as f32;
        // Between two arms, measured square to them: the deck, and half an arm on each side.
        let across = pitch * l * sn;
        let half = across * 0.335;
        let arm = across * 0.165;
        let sides: &[f32] = if scrap { &[1.0, -1.0] } else { &[1.0] };
        for s in sides {
            // Scrapyards do not match their two sides.
            let cut = if scrap { self.p.v(0.8, 1.06) } else { 1.0 };
            let shift = if scrap { self.p.v(-0.012, 0.012) } else { 0.0 };
            let root = |k: f32| (s * core * 0.72 * l, (first + shift + pitch * k) * l);
            let layout = self.layout;
            let reach = |t: f32| (span(layout, t) * cut - core * 0.72) * l / sn;
            // A dark body underneath ties the arms together.
            let (a, b) = (root(0.0), root(n as f32));
            let (ra, rb) = (reach(0.0) * 0.8, reach(1.0) * 0.8);
            let under = Mask::poly(&[(0.0, a.1 - 0.05 * l), a, (a.0 + s * sn * ra, a.1 - cs * ra), (b.0 + s * sn * rb, b.1 - cs * rb), b, (0.0, b.1 + 0.04 * l)]);
            self.p.greeble(&under, 0.3);
            // The arms, bow to stern; each carries an apron and ends in the manner of its yard.
            for k in 0..=n {
                let t = k as f32 / n as f32;
                let r = root(k as f32);
                let len = reach(t) * if scrap { self.p.v(0.92, 1.1) } else { 1.05 };
                // Along the arm from its root, and across it.
                let at = |along: f32, off: f32| (r.0 + s * (sn * along + cs * off), r.1 - cs * along + sn * off);
                let w = arm * if k == 0 || k == n { 1.5 } else { 1.0 };
                let tip: Vec<Pt> = match yard {
                    Yard::Cinabre => vec![at(len, -w), at(len + w * 0.4, -w * 0.5), at(len + w * 0.4, w * 0.6), at(len - w * 0.4, w * 1.1)],
                    Yard::Egide => vec![at(len - w, -w * 1.1), at(len + w * 2.4, -w * 0.5), at(len + w * 1.6, w * 0.2), at(len - w * 0.6, w * 1.1)],
                    Yard::Orfroi => vec![at(len - w * 1.6, -w), at(len - w * 0.4, -w * 0.45), at(len + w * 2.8, 0.0), at(len - w * 0.4, w * 0.45), at(len - w * 1.6, w)],
                    Yard::Halden => vec![at(len - w * 1.8, -w), at(len - w * 1.8, -w * 1.35), at(len + w * 0.5, -w * 1.35), at(len + w * 0.5, w * 1.35), at(len - w * 1.8, w * 1.35), at(len - w * 1.8, w)],
                    _ => vec![at(len - w * 0.6, -w * 1.2), at(len + w * 0.8, -w * 0.3), at(len, w), at(len - w * 1.4, w * 1.3)],
                };
                let mut p = vec![at(-arm * 2.0, w), at(-arm * 2.0, -w)];
                p.extend(tip);
                let m = Mask::poly(&p);
                self.p.armour(&m, 2.0, c);
                if scrap {
                    self.patches(&m, 2.0, 3);
                }
                match yard {
                    Yard::Cinabre => self.p.bands(&m, 2.0, at(len * 0.9, 0.0).1 - w, self.p.s(6.0), 2, 0.0, Mat::Mark),
                    Yard::Halden => self.p.bands(&m, 2.0, at(len, 0.0).1 - w, self.p.s(5.0), 2, 0.6, Mat::Accent),
                    Yard::Orfroi => self.p.trim(&m, 2.0, 4, 3, 0.0, l * 2.0, Mat::Accent),
                    Yard::Egide => self.p.trim(&m, 2.0, 4, 2, 0.0, l * 2.0, Mat::Accent),
                    _ => {}
                }
                // Turret or lamp at the end.
                let e = at(len - w * 0.4, 0.0);
                self.p.turret(e.0.round(), e.1.round(), (w * 0.62).min(br), s * ang * 0.8, 2);
                // The apron.
                let f = { let o = at(len - w * 2.4, 0.0); Frame { x: o.0, y: o.1, ang: s * ang } };
                let (h, a) = (len - w * 2.4 - core * 0.6 * l, w - 4.0);
                if a > CRAFT * 0.36 && h > PITCH * 2.0 {
                    let q: Vec<Pt> = [(-a, 0.0), (a, 0.0), (a, h), (-a, h)].iter().map(|p| f.world(p.0, p.1)).collect();
                    self.p.apron(&Mask::poly(&q), 2.5, &f, PITCH);
                    for i in 0..(h / PITCH) as i32 {
                        let q = f.world(0.0, PITCH * (i as f32 + 0.5));
                        self.p.pads.push((q.0, q.1, 4.4, s * ang));
                    }
                }
            }
            // The decks between them.
            for k in 0..n {
                let mid = k as f32 + 0.5;
                let r = root(mid);
                let len = reach(mid / n as f32);
                let at = |along: f32| (r.0 + s * sn * along, r.1 - cs * along);
                let o = at(len);
                let f = Frame { x: o.0, y: o.1, ang: s * ang };
                let q: Vec<Pt> = [(-half, 0.0), (half, 0.0), (half, len), (-half, len)].iter().map(|p| f.world(p.0, p.1)).collect();
                self.p.deck(&Mask::poly(&q), 1.6, &f, len, half);
                // Two rows wait on the flat part, either side of the launch tube.
                for i in 0..((len * 0.6 - 10.0) / PITCH) as i32 {
                    for side in [-0.56, 0.56] {
                        let q = f.world(side * half, 12.0 + PITCH * (i as f32 + 0.5));
                        self.p.pads.push((q.0, q.1, 2.4, s * ang));
                    }
                }
                // Posts at the mouth.
                for side in [-1.0, 1.0] {
                    let q = f.world(side * (half + 2.0), 2.0);
                    self.p.lamp(q.0, q.1, self.p.s(1.3), self.p.pal.strip);
                }
            }
        }
        // Bow, spine and stern.
        let w = core;
        let bow: Vec<Pt> = match yard {
            Yard::Cinabre => vec![(w * 0.7, 0.0), (w * 0.95, 0.02), (w * 1.35, 0.1), (w * 1.35, 0.24), (w, 0.31)],
            Yard::Egide => vec![(0.012, 0.0), (w * 0.6, 0.06), (w * 0.9, 0.16), (w * 1.5, 0.24), (w * 1.4, 0.3), (w, 0.35)],
            Yard::Orfroi => vec![(0.004, -0.03), (0.018, 0.05), (w * 0.6, 0.11), (w * 0.55, 0.15), (w * 1.1, 0.2), (w * 1.15, 0.29), (w, 0.34)],
            Yard::Halden => vec![(w * 0.8, 0.02), (w * 1.1, 0.04), (w * 1.1, 0.13), (w * 0.8, 0.15), (w * 0.8, 0.19), (w * 1.5, 0.22), (w * 1.5, 0.29), (w, 0.32)],
            _ => vec![(w * 0.5, 0.0), (w * 1.1, 0.05), (w * 0.9, 0.14), (w * 1.4, 0.22), (w, 0.3)],
        };
        let mut hull = bow;
        // Bow wide enough for a runway of its own.
        if runway {
            hull = vec![(w * 0.92, 0.0), (w * 1.12, 0.03), (w * 1.12, 0.16), (w * 1.4, 0.23), (w * 1.3, 0.3), (w, 0.35)];
        }
        let e = (span(self.layout, 1.0) * 0.66).clamp(0.155, 0.2);
        hull.extend([(w, 0.6), (w * 1.1, 0.78), (e * 0.8, 0.86), (e, 0.9), (e * 0.94, 0.96), (w * 0.8, 0.985), (0.03, 0.985)]);
        let m = self.hull(&hull, 3.4, c, 0.2);
        match yard {
            Yard::Cinabre => self.white_bands(&m, 3.4, 0.05, 3),
            Yard::Halden => self.p.bands(&m, 3.4, l * 0.05, self.p.s(8.0), 3, 0.6, Mat::Accent),
            Yard::Orfroi => self.inlay(&m, 3.4, 0.0, 0.98),
            Yard::Egide => self.edging(&m, 3.4, 0.0, 0.34),
            _ => self.patches(&m, 3.4, 14),
        }
        self.p.fringe(&m, 1.0, 0.5);
        if runway {
            let (a, h) = (w * 0.62 * l, l * 0.44);
            let f = Frame { x: 0.0, y: l * 0.012, ang: 0.0 };
            self.p.deck(&Mask::rect(-a as i32, f.y as i32, a as i32, (f.y + h) as i32), 3.0, &f, h, a);
            for i in 0..((h * 0.6 - 14.0) / PITCH) as i32 {
                for side in [-0.62, 0.62] {
                    self.p.pads.push((side * a, f.y + 14.0 + PITCH * (i as f32 + 0.5), 3.8, 0.0));
                }
            }
        } else {
            self.p.cannon(0.0, -l * 0.02, l * 0.1, l * 0.02, 5.6, Mat::Metal);
            self.arm(&m, 0.0, 0.16, 0.36, 3, br, 3);
        }
        self.arm(&m, 0.72, 0.1, 0.3, 3, sr, 2);
        self.arm(&m, 0.7, 0.9, 0.93, 1, br, 3);
        self.arm(&m, 0.66, 0.42, 0.8, 8, sr, 2);
        // The island: a tall bridge, its masts, sensors behind.
        let y = if runway { 0.5 } else { self.p.v(0.4, 0.44) };
        self.p.bridge(l * y, l * w * 1.15, l * 0.15, 5.0);
        self.p.dome(0.0, l * (y + 0.21), l * 0.018, Mat::Mark);
        self.p.module(0.0, l * (y + 0.27), l * 0.022, l * 0.026, 5.0);
        for k in 0..2 {
            let q = l * (y + 0.17 + 0.05 * k as f32);
            self.p.spike((l * w * 0.5, q), (l * (w * 0.5 + 0.05), q - l * 0.03), 1.6, 6.0);
        }
        self.arm(&m, 0.0, 0.88, 0.9, 1, br * 1.1, 3);
        let d = l * 0.036;
        // Off the axis by a hair, all four are drawn.
        self.p.drives(if scrap { 0.01 } else { 0.0 }, l * 1.03, 4, d, 1.0);
        if scrap {
            self.arm(&m, -0.7, 0.1, 0.3, 2, sr, 2);
            self.arm(&m, -0.66, 0.46, 0.78, 5, sr, 1);
            self.arm(&m, -0.6, 0.92, 0.92, 1, br, 3);
        }
        for s in sides {
            self.p.drives(s * l * (e * 0.94 - 0.045), l * 1.0, 2, d, 1.0);
        }
    }

    /// The squadrons, in the ship's own colours: one type for the decks, now and then another.
    pub(crate) fn parked3(&mut self) {
        let mut spots = std::mem::take(&mut self.p.pads);
        if self.spec.yard != Yard::Ferraille {
            // The other side, which the mirror gave its decks.
            let twins: Vec<_> = spots.iter().filter(|p| p.3 != 0.0).map(|p| (-p.0, p.1, p.2, -p.3)).collect();
            spots.extend(twins);
        }
        let small = |class: Class, seed: u32| {
            let s = Spec { class, variant: 0, seed, ..self.spec }.draw();
            s.halved().halved()
        };
        let types = [small(Class::Chasseur, self.spec.seed), small(Class::Chasseur, self.spec.seed.wrapping_add(1)), small(Class::Bombardier, self.spec.seed)];
        for (i, (x, y, z, ang)) in spots.into_iter().enumerate() {
            // Whole flights are away, not one craft here and there.
            if crate::rng::hash(i as i32 / 3, 5, self.p.seed) < 0.1 {
                continue;
            }
            let kind = if crate::rng::hash(i as i32 / 8, 3, self.p.seed) < 0.72 { 0 } else { 1 + i / 8 % 2 };
            let len = if kind == 2 { CRAFT * 1.1 } else { CRAFT };
            self.p.park(&types[kind], x, y, len, ang, z);
            self.p.aboard += 1;
        }
    }
}

/// Half span at a share of the length of the decks, by layout: growing aft, even, a lozenge.
fn span(layout: u32, t: f32) -> f32 {
    match layout {
        0 => 0.2 + 0.13 * t,
        1 => 0.285,
        _ => 0.33 - 0.5 * (t - 0.42).powi(2),
    }
}
