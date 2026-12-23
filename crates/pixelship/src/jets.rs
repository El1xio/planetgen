//! Aircraft: smooth skins with thin panel lines, wings that know their span and their chord,
//! canopies, vectoring nozzles, markings.

use crate::mask::{Mask, Pt};
use crate::paint::{Engine, Mat, Paint, Rgb};
use crate::rng::{hash, noise};

/// A wing, fin or tailplane. Shares of the span run from the root, of the chord from the
/// leading edge.
#[derive(Clone, Copy)]
pub(crate) struct Wing<'a> {
    pub mat: Mat,
    /// The leading edge, this many pixels deep.
    pub edge: Mat,
    pub slat: i32,
    pub ribs: &'a [f32],
    pub spars: &'a [f32],
    /// Control surfaces at the back, by shares of the span.
    pub flaps: &'a [(f32, f32)],
    pub stripe: Option<(f32, f32, Mat)>,
    pub tip: Option<(f32, Mat)>,
}

pub(crate) const PLAIN: Wing<'static> =
    Wing { mat: Mat::Prime, edge: Mat::Second, slat: 3, ribs: &[0.3, 0.62], spars: &[0.34, 0.66], flaps: &[(0.1, 0.45), (0.5, 0.82)], stripe: None, tip: None };
pub(crate) const FIN: Wing<'static> = Wing { mat: Mat::Prime, edge: Mat::Second, slat: 2, ribs: &[0.55], spars: &[0.6], flaps: &[], stripe: None, tip: None };

/// A fuselage or a nacelle.
#[derive(Clone, Copy)]
pub(crate) struct Body<'a> {
    pub mat: Mat,
    /// Share of the length taken by the radome, and its tone.
    pub nose: (f32, Mat),
    /// Panel joints across, by shares of the length.
    pub joints: &'a [f32],
    /// Where the top turns into the flank, by share of the half width.
    pub chine: f32,
}

pub(crate) const TUBE: Body<'static> = Body { mat: Mat::Prime, nose: (0.0, Mat::Second), joints: &[0.3, 0.52, 0.78], chine: 0.5 };

impl Paint {
    /// The skin of a wing.
    pub(crate) fn airfoil(&mut self, m: &Mask, z: f32, w: &Wing) {
        let d = m.depth();
        let k = self.seed;
        let cols: Vec<Option<(i32, i32)>> = (m.x0..m.x0 + m.w)
            .map(|x| {
                let a = (m.y0..m.y0 + m.h).find(|y| m.get(x, *y))?;
                let b = (m.y0..m.y0 + m.h).rev().find(|y| m.get(x, *y))?;
                Some((a, b))
            })
            .collect();
        let near = (m.x0).abs().min((m.x0 + m.w - 1).abs());
        let far = (m.x0).abs().max((m.x0 + m.w - 1).abs());
        let span = (far - near).max(1) as f32;
        m.each(|x, y| {
            let Some((a, b)) = cols[(x - m.x0) as usize] else { return };
            let u = (x.abs() - near) as f32 / span;
            let chord = (b - a + 1) as f32;
            let v = (y - a) as f32 / chord;
            let e = d.get(x, y);
            let across = |r: f32| (u - r) * span;
            let along = |s: f32| (v - s) * chord;
            let panel = w.ribs.iter().filter(|r| u > **r).count() * 7 + w.spars.iter().filter(|s| v > **s).count();
            // Rounded from the leading edge back, each panel a touch of its own.
            let mut lv = 1.3 - 2.5 * v + (hash(panel as i32, near, k) - 0.5) * 0.9 + (noise(x as f32, y as f32, 9.0, k) - 0.5) * 0.7 - u * 0.4;
            let mut mat = w.mat;
            if let Some((t, m)) = w.tip {
                if u > t {
                    mat = m;
                } else if across(t) > -1.0 {
                    lv -= 1.8;
                }
            }
            if let Some((t0, t1, m)) = w.stripe {
                if u > t0 && u < t1 {
                    mat = m;
                }
            }
            let mut flap = false;
            for (f0, f1) in w.flaps {
                if u >= *f0 && u <= *f1 && chord > 16.0 {
                    let deep = (chord * 0.22).clamp(5.0, 20.0);
                    let q = y as f32 - (b as f32 - deep);
                    if q >= 0.0 {
                        flap = true;
                        let side = across(*f0).min(-across(*f1));
                        lv = if q < 1.0 || side < 1.0 { -3.8 } else if q < 2.0 { 1.3 } else { -0.1 - q / deep * 1.2 };
                    }
                }
            }
            if !flap && chord > 14.0 {
                for s in w.spars {
                    let q = along(*s);
                    if (0.0..1.0).contains(&q) {
                        lv -= 1.7;
                    } else if (1.0..2.0).contains(&q) {
                        lv += 0.6;
                    }
                }
                for r in w.ribs {
                    // One tooth in the joint, as on a skin that hides from radars.
                    let tooth = if (0.36..0.5).contains(&v) { (0.07 - (v - 0.43).abs()) * chord * 0.6 } else { 0.0 };
                    let q = across(*r) - tooth;
                    if (0.0..1.0).contains(&q) {
                        lv -= 1.7;
                    } else if (1.0..2.0).contains(&q) {
                        lv += 0.5;
                    }
                    // Fasteners.
                    if (3.0..4.0).contains(&q) && y % 4 == 0 {
                        lv -= 0.9;
                    }
                }
            }
            let ahead = e <= w.slat + 1 && (1..=(w.slat + 1) * 3).any(|q| !m.get(x, y - q));
            if ahead {
                mat = w.edge;
                lv = if e == w.slat + 1 { -3.4 } else { 2.0 - 0.6 * e as f32 / w.slat as f32 };
            }
            if !ahead {
                lv += self.camouflage(x, y);
            }
            if e == 1 {
                lv = -4.6;
            }
            self.put(x, y, z, mat, lv);
        });
        self.stencils(m, z);
    }

    /// Splinters of a darker tone, for the yards that hide their ships; soot towards the back.
    fn camouflage(&self, x: i32, y: i32) -> f32 {
        let a = x.abs() as f32;
        let y = y as f32;
        let soot = (y / self.len - 0.62).max(0.0) * (noise(a * 1.4, y * 0.12, 3.0, self.seed) - 0.2) * 3.4;
        if !self.camo {
            return -soot;
        }
        let q = self.len / 260.0;
        let n = ((a * 0.8 + y) / (41.0 * q)).floor() + ((y * 0.55 - a) / (33.0 * q)).floor();
        -soot - if n.rem_euclid(3.0) < 1.0 { 0.9 } else { 0.0 }
    }

    /// Small hatches, filler caps, warning marks.
    fn stencils(&mut self, m: &Mask, z: f32) {
        let d = m.depth();
        for _ in 0..m.area() / 170 {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let (a, b) = (self.minor.int(2, 5), self.minor.int(1, 4));
            if d.get(x, y) < a.max(b) + 4 || (self.height(x, y) - z).abs() > 0.01 {
                continue;
            }
            match self.minor.int(0, 7) {
                0..=3 => {
                    for j in -b..=b {
                        for i in -a..=a {
                            let rim = i.abs() == a || j.abs() == b;
                            self.shade(x + i, y + j, if rim { -1.2 } else { 0.35 });
                        }
                    }
                    self.shade(x + a - 1, y, -1.4);
                }
                4 => {
                    for (i, j) in [(-1, 0), (1, 0), (0, -1), (0, 1)] {
                        self.shade(x + i * 2, y + j * 2, -1.2);
                        self.shade(x + i, y + j, 0.6);
                    }
                }
                5 => {
                    let c = self.pal.strip;
                    for i in 0..a {
                        self.glow(x + i, y, c.map(|v| (v as f32 * 0.7) as u8));
                    }
                }
                6 => {
                    for j in 0..3 {
                        for i in -(j / 2)..=j / 2 {
                            self.glow(x + i, y + j, [196, 62, 48]);
                        }
                    }
                }
                _ => {
                    for i in 0..4 {
                        self.shade(x, y + i * 2, -1.6);
                    }
                }
            }
        }
    }

    /// The skin of a fuselage: a bright top deck, darker flanks, a crisp crease between them.
    pub(crate) fn fuselage(&mut self, m: &Mask, z: f32, f: &Body) {
        let d = m.depth();
        let k = self.seed;
        let rows: Vec<(f32, f32)> = (0..m.h).map(|j| m.row(m.y0 + j).map_or((0.0, 0.5), |(a, b)| ((a + b) as f32 * 0.5, (b - a + 1) as f32 * 0.5))).collect();
        let half = |j: i32| rows[j.clamp(0, m.h - 1) as usize].1;
        m.each(|x, y| {
            let j = y - m.y0;
            let t = j as f32 / m.h as f32;
            let (c, hw) = rows[j as usize];
            let off = x as f32 - c;
            let a = (off.abs() / hw).min(1.0);
            // Where it widens it faces forward and catches the light.
            let slope = ((half(j + 4) - half(j - 4)) / 8.0).clamp(-0.5, 0.6);
            let mut lv = if a < f.chine { 1.0 - 0.5 * a / f.chine } else { -0.7 - 1.5 * (a - f.chine) / (1.0 - f.chine) };
            lv += slope * (1.0 + 2.6 * a) - (t - 0.4) * 0.7 + (noise(x as f32, y as f32, 9.0, k) - 0.5) * 0.7;
            let joint = f.joints.iter().filter(|s| t > **s).count() as i32;
            lv += (hash(joint, m.x0, k) - 0.5) * 0.6;
            let mut mat = f.mat;
            if t < f.nose.0 {
                mat = f.nose.1;
            }
            if hw > 5.0 {
                let q = (a - f.chine) * hw;
                if (-0.5..0.5).contains(&q) {
                    lv = lv.max(0.0) + 1.5;
                } else if (0.5..1.5).contains(&q) {
                    lv -= 1.0;
                }
            }
            if f.nose.0 > 0.0 && (0.0..1.0).contains(&((t - f.nose.0) * m.h as f32)) {
                lv -= 2.0;
            }
            for s in f.joints {
                // Saw-toothed joints.
                let tooth = if hw > 8.0 { ((off.abs() as i32 % 8) - 4).abs() as f32 - 2.0 } else { 0.0 };
                let q = (t - s) * m.h as f32 - tooth;
                if (0.0..1.0).contains(&q) {
                    lv -= 1.9;
                } else if (1.0..2.0).contains(&q) {
                    lv += 0.6;
                }
            }
            lv += self.camouflage(x, y);
            if d.get(x, y) == 1 {
                lv = -4.6;
            }
            self.put(x, y, z, mat, lv);
        });
        self.stencils(m, z);
    }

    /// A long faceted canopy, one or two seats.
    pub(crate) fn cockpit(&mut self, y0: f32, y1: f32, w: f32, z: f32, seats: i32) {
        let h = y1 - y0;
        let shape = |g: f32| {
            Mask::sym(&[(w * 0.06 + g * 0.4, y0 - g * 1.6), (w * 0.3 + g, y0 + h * 0.16), (w * 0.48 + g, y0 + h * 0.36), (w * 0.5 + g, y0 + h * 0.6), (w * 0.34 + g, y0 + h * 0.86), (w * 0.08 + g * 0.4, y1 + g * 1.6)])
        };
        self.block(&shape(2.4), z - 0.5, Mat::Second, -1.4);
        let m = shape(0.0);
        let d = m.depth();
        let bows: &[f32] = if seats > 1 { &[0.24, 0.5, 0.76] } else { &[0.27, 0.72] };
        let heads: &[f32] = if seats > 1 { &[0.38, 0.62] } else { &[0.46] };
        let r = (w * 0.17).max(1.8);
        m.each(|x, y| {
            let t = (y as f32 - y0) / h;
            let u = x as f32 / (w * 0.5);
            // The sky in the glass: bright on the crown, dark on the sides and aft.
            let mut lv = 0.4 - 2.6 * u.abs() - 1.8 * t;
            if t < bows[0] {
                lv += 1.6 - 2.0 * t / bows[0];
            }
            for q in heads {
                let (dx, dy) = (x as f32, y as f32 - (y0 + h * q));
                if dy > -r && dy < r * 2.6 && dx.abs() < r * 1.25 {
                    lv = -4.2;
                }
                if dx.hypot(dy) < r {
                    lv = -2.0 - dy / r * 1.4;
                }
            }
            // Glints down both panes, broken by the frames.
            let g = u.abs() - 0.66 + 0.34 * (t - 0.45).abs();
            if g.abs() < 0.09 && t > 0.12 && t < 0.84 {
                lv = 4.4 - 3.4 * t;
            }
            let mut mat = Mat::Glass;
            if bows.iter().any(|b| ((t - b) * h + u * u * 2.0).abs() < 0.75) {
                (mat, lv) = (Mat::Metal, 0.0);
            }
            if d.get(x, y) == 1 {
                (mat, lv) = (Mat::Mech, -4.6);
            }
            self.put(x, y, z, mat, lv);
        });
    }

    /// A flat vectoring nozzle with toothed petals.
    pub(crate) fn vector(&mut self, x: f32, y: f32, w: f32, z: f32) {
        let h = w * 0.85;
        self.greeble(&Mask::chamfer(x - w * 0.5, y - h * 2.0, x + w * 0.5, y - h * 0.7, 2.0), z - 0.6);
        let e = (w * 0.5).round() as i32;
        let (xi, top) = (x.round() as i32, (y - h) as i32);
        let teeth = (w / 3.0).round().max(4.0) as i32;
        for i in -e..=e {
            let end = y as i32 - ((i + e) % teeth - teeth / 2).abs();
            for j in top..=end {
                let t = (j - top) as f32 / h;
                let edge = i.abs() == e || j == end || j == top;
                let split = (i + e) % teeth == 0;
                let v = if edge { -4.6 } else if (t - 0.36).abs() * h < 0.7 { -3.4 } else { 0.9 - 1.8 * t - 1.1 * (i as f32 / e as f32).powi(2) - if split { 1.6 } else { 0.0 } };
                self.put(xi + i, j, z, Mat::Metal, v);
                if t > 0.6 {
                    self.shine_at(xi + i, j, self.pal.flame, (t - 0.6) * 0.9);
                }
            }
            if i.abs() < e {
                self.glow(xi + i, end, self.pal.flame);
            }
        }
        self.engines.push(Engine { x, y: y - 1.0, w: w * 0.92 });
    }

    /// The dark mouth of a side intake, its lip and its splitter plate; `lean` pushes the outer
    /// side back.
    pub(crate) fn mouth(&mut self, x: f32, y: f32, w: f32, h: f32, lean: f32, z: f32) {
        let s = if x < 0.0 { -1.0 } else { 1.0 };
        let m = Mask::poly(&[(x - s * w * 0.5, y), (x + s * w * 0.5, y + lean), (x + s * w * 0.42, y + h + lean * 0.6), (x - s * w * 0.42, y + h)]);
        let d = m.depth();
        m.each(|i, j| {
            let across = ((i as f32 - x) / w * s + 0.5) * lean;
            let t = (j as f32 - y - across) / h;
            let (mat, v) = if t < 0.0 || d.get(i, j) == 1 { (Mat::Metal, if d.get(i, j - 1) == 0 { 2.2 } else { -2.0 }) } else { (Mat::Mech, -4.8 + 3.2 * t.max(0.0).powi(2)) };
            self.put(i, j, z, mat, v);
        });
    }

    /// A hexagonal grille, struts crossing over the dark.
    pub(crate) fn grille(&mut self, x: f32, y: f32, w: f32, h: f32, z: f32) {
        let m = Mask::poly(&[(x - w * 0.25, y - h * 0.5), (x + w * 0.25, y - h * 0.5), (x + w * 0.5, y - h * 0.28), (x + w * 0.5, y + h * 0.28), (x + w * 0.25, y + h * 0.5), (x - w * 0.25, y + h * 0.5), (x - w * 0.5, y + h * 0.28), (x - w * 0.5, y - h * 0.28)]);
        let d = m.depth();
        let p = (w * 0.5).max(4.0);
        m.each(|i, j| {
            let (a, b) = (i as f32 - x, j as f32 - y);
            let (q, r) = ((a + b).rem_euclid(p), (a - b).rem_euclid(p));
            let (mat, v) = match d.get(i, j) {
                1 => (Mat::Mech, -4.8),
                2 => (Mat::Second, 0.6 - 1.4 * b / h),
                _ if q < 1.0 || r < 1.0 || a.abs() < 0.6 => (Mat::Metal, -0.6),
                _ => (Mat::Mech, -4.4),
            };
            self.put(i, j, z, mat, v);
        });
    }

    /// A ducted fan.
    pub(crate) fn fan(&mut self, x: f32, y: f32, r: f32, z: f32) {
        Mask::disc(x, y, r + 1.0, r + 1.0).each(|i, j| {
            let (dx, dy) = (i as f32 - x, j as f32 - y);
            let d = dx.hypot(dy) / r;
            let turn = (dy.atan2(dx) / std::f32::consts::TAU + d * 0.09).rem_euclid(1.0) * 9.0;
            let (mat, v) = if d > 1.02 {
                (Mat::Mech, -4.8)
            } else if d > 0.84 {
                (Mat::Prime, 0.6 - 2.0 * dy / r)
            } else if d > 0.78 {
                (Mat::Mech, -4.8)
            } else if d < 0.2 {
                (Mat::Metal, 1.4 - 5.0 * dy / r)
            } else {
                (Mat::Metal, if turn.fract() < 0.5 { 0.4 - 3.0 * turn.fract() } else { -4.4 })
            };
            self.put(i, j, z, mat, v);
        });
        self.strut((x - r * 0.8, y), (x + r * 0.8, y), 2.0, z + 0.1);
    }

    /// A lit strip along the skin.
    pub(crate) fn lightbar(&mut self, x: f32, y0: f32, y1: f32, w: i32, c: Rgb) {
        for y in y0 as i32..=y1 as i32 {
            for i in 0..w {
                self.glow(x.round() as i32 + i, y, c.map(|v| (v as f32 * 0.7 + 76.0) as u8));
            }
        }
        for k in 0..3 {
            self.shine(x, y0 + (y1 - y0) * k as f32 * 0.5, 9.0, c, 0.45);
        }
    }

    /// The mark of the yard: a star in a ring.
    pub(crate) fn roundel(&mut self, x: f32, y: f32, r: f32) {
        Mask::disc(x, y, r, r).each(|i, j| {
            let (dx, dy) = ((i as f32 - x) / r, (j as f32 - y) / r);
            let d = dx.hypot(dy);
            let star = d < 0.72 && (dx.abs() * dy.abs()).sqrt() < 0.2 * (1.0 - d);
            if let Some(n) = self.index(i, j) {
                if matches!(self.cells[n].mat, Mat::Prime | Mat::Second | Mat::Mark | Mat::Accent) && self.cells[n].lv > -3.0 {
                    self.cells[n].mat = if d > 0.78 || star { Mat::Mark } else { Mat::Mech };
                    self.cells[n].lv = if d > 0.78 || star { 0.2 } else { -1.6 };
                }
            }
        });
    }

    /// A number painted on the skin, 3 by 5 dots of `k` pixels each.
    pub(crate) fn number(&mut self, x: i32, y: i32, n: u32, k: i32, mat: Mat) {
        const F: [[u8; 5]; 10] = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 3, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 2, 2], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
        for (i, c) in format!("{n:02}").bytes().enumerate() {
            for (row, bits) in F[(c - b'0') as usize].iter().enumerate() {
                for q in 0..3 * k {
                    for r in 0..k {
                        if bits >> (2 - q / k) & 1 == 1 {
                            if let Some(n) = self.index(x + i as i32 * 4 * k + q, y + row as i32 * k + r) {
                                let c = &mut self.cells[n];
                                if matches!(c.mat, Mat::Prime | Mat::Second) && c.lv > -3.0 {
                                    c.mat = mat;
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    pub(crate) fn index(&self, x: i32, y: i32) -> Option<usize> {
        self.at(x, y)
    }

    /// A drop tank or torpedo with pointed ends.
    pub(crate) fn pontoon(&mut self, x: f32, y0: f32, y1: f32, w: f32, z: f32, mat: Mat) {
        let h = y1 - y0;
        let p: Vec<Pt> = vec![(x, y0), (x + w * 0.36, y0 + h * 0.12), (x + w * 0.5, y0 + h * 0.3), (x + w * 0.5, y0 + h * 0.72), (x + w * 0.2, y1), (x - w * 0.2, y1), (x - w * 0.5, y0 + h * 0.72), (x - w * 0.5, y0 + h * 0.3), (x - w * 0.36, y0 + h * 0.12)];
        self.tank(&Mask::poly(&p), z, mat, (h * 0.24).max(4.0) as i32);
    }
}
