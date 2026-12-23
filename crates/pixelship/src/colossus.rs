//! Ships measured in kilometres. Ten pixels make a metre, a fighter keeps the size of its own
//! picture, so a carrier is ten to twenty thousand pixels long: too much for one sheet. It is
//! drawn in sections, each on a sheet of its own and by a thread of its own, then laid down in
//! order, with the shadows of the tall parts on the low ones.

use std::sync::Mutex;
use std::sync::atomic::{AtomicUsize, Ordering};

use crate::mask::{Mask, Pt};
use crate::paint::{Frame, Mat, Paint, Plating, Rgb};
use crate::rng::{Rng, hash, noise};
use crate::yards::{Ship, palette};
use crate::{Engine, Spec, Sprite, Yard};

/// Size of the plates and fittings: those of a ship of this length.
const GRAIN: f32 = 1700.0;
/// Half the dark joint between two sections.
const JOINT: f32 = 7.0;

type Work = Box<dyn Fn(&mut Ship) + Send + Sync>;

enum Layer {
    /// Bare dark structure under a body, seen through the joints.
    Fill { shape: Vec<Pt>, twin: bool },
    /// What a tall body throws on what lies aft of it.
    Shadow { shape: Vec<Pt>, reach: f32, twin: bool },
    /// Something painted in a window of the sheet: corner, size. Only what is inside `keep`
    /// is laid down.
    Part { at: [i32; 4], keep: [i32; 4], twin: bool, work: usize },
    /// A craft at its true size, hidden from a line of the frame on.
    Craft { kind: usize, at: Pt, ang: f32, under: Option<(Frame, f32)> },
    /// A number, `dot` pixels a dot, across a frame.
    Number { f: Frame, along: f32, across: f32, n: u32, dot: f32, colour: Rgb },
}

/// A runway that enters the hull: shares of its length where the slope begins, then the gate.
#[derive(Clone, Copy)]
pub(crate) struct Runway {
    pub f: Frame,
    pub half: f32,
    pub len: f32,
    pub pad: f32,
    pub gate: f32,
    /// Length of the hall behind it.
    pub hall: f32,
}

impl Runway {
    fn lanes(&self) -> f32 {
        (self.half * 2.0 / 380.0).floor().max(1.0)
    }

    fn quad(&self, side: f32, from: f32, to: f32) -> Vec<Pt> {
        [(-side, from), (side, from), (side, to), (-side, to)].iter().map(|p| self.f.world(p.0, p.1)).collect()
    }
}

pub(crate) struct Yardman {
    pub spec: Spec,
    pub major: Rng,
    pub minor: Rng,
    layers: Vec<Layer>,
    works: Vec<Work>,
    /// Places already taken on the hull.
    taken: Vec<Vec<Pt>>,
    /// Half width reached, for the light.
    wide: f32,
}

// -------------------------------------------------------------------- shapes

fn bounds(p: &[Pt]) -> [f32; 4] {
    p.iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, q| [b[0].min(q.0), b[1].min(q.1), b[2].max(q.0), b[3].max(q.1)])
}

fn inside(p: &[Pt], x: f32, y: f32) -> bool {
    let mut odd = false;
    let mut j = p.len() - 1;
    for i in 0..p.len() {
        if (p[i].1 > y) != (p[j].1 > y) && x < (p[j].0 - p[i].0) * (y - p[i].1) / (p[j].1 - p[i].1) + p[i].0 {
            odd = !odd;
        }
        j = i;
    }
    odd
}

fn rim(p: &[Pt], x: f32, y: f32) -> f32 {
    let mut best = f32::MAX;
    for i in 0..p.len() {
        let (a, b) = (p[i], p[(i + 1) % p.len()]);
        let (dx, dy) = (b.0 - a.0, b.1 - a.1);
        let t = (((x - a.0) * dx + (y - a.1) * dy) / (dx * dx + dy * dy).max(1e-6)).clamp(0.0, 1.0);
        best = best.min((x - a.0 - t * dx).hypot(y - a.1 - t * dy));
    }
    best
}

/// The part of a shape where `a x + b y >= c`.
fn cut(p: &[Pt], a: f32, b: f32, c: f32) -> Vec<Pt> {
    let mut out = Vec::new();
    for i in 0..p.len() {
        let (q, r) = (p[i], p[(i + 1) % p.len()]);
        let (u, v) = (a * q.0 + b * q.1 - c, a * r.0 + b * r.1 - c);
        if u >= 0.0 {
            out.push(q);
        }
        if (u >= 0.0) != (v >= 0.0) {
            let t = u / (u - v);
            out.push((q.0 + (r.0 - q.0) * t, q.1 + (r.1 - q.1) * t));
        }
    }
    out
}

pub(crate) fn mirrored(right: &[Pt]) -> Vec<Pt> {
    let mut p = right.to_vec();
    p.extend(right.iter().rev().map(|q| (-q.0, q.1)));
    p
}

/// A box with cut corners.
pub(crate) fn slab(x: f32, y: f32, a: f32, b: f32, c: f32) -> Vec<Pt> {
    vec![(x - a + c, y - b), (x + a - c, y - b), (x + a, y - b + c), (x + a, y + b - c), (x + a - c, y + b), (x - a + c, y + b), (x - a, y + b - c), (x - a, y - b + c)]
}

fn times(c: Rgb, k: f32) -> Rgb {
    c.map(|v| (v as f32 * k).clamp(0.0, 255.0) as u8)
}

const WARM: Rgb = [255, 222, 164];

impl Yardman {
    pub fn new(spec: &Spec, major: u64, minor: u64) -> Self {
        Yardman { spec: *spec, major: Rng::new(major), minor: Rng::new(minor), layers: Vec::new(), works: Vec::new(), taken: Vec::new(), wide: 1.0 }
    }

    pub fn scrap(&self) -> bool {
        self.spec.yard == Yard::Ferraille
    }

    /// A proportion: drawn by the seed, nudged by the variant.
    pub fn v(&mut self, a: f32, b: f32) -> f32 {
        let m = self.major.range(a, b);
        if self.spec.variant == 0 { m } else { m + self.minor.range(a - b, b - a) * 0.4 }
    }

    pub fn take(&mut self, p: Vec<Pt>) {
        self.taken.push(p);
    }

    fn part(&mut self, b: [f32; 4], margin: i32, twin: bool, work: Work) {
        let k = [b[0].floor() as i32, b[1].floor() as i32, b[2].ceil() as i32, b[3].ceil() as i32];
        let at = [k[0] - margin, k[1] - margin, k[2] - k[0] + 1 + 2 * margin, k[3] - k[1] + 1 + 2 * margin];
        self.works.push(work);
        self.layers.push(Layer::Part { at, keep: [i32::MIN, i32::MIN, i32::MAX, i32::MAX], twin, work: self.works.len() - 1 });
    }

    /// Something defined pixel by pixel, painted in tiles that fit without a seam.
    fn tiled(&mut self, b: [f32; 4], twin: bool, work: impl Fn(&mut Paint, i32, i32) + Send + Sync + Clone + 'static) {
        const SIDE: i32 = 1500;
        const EDGE: i32 = 12;
        let (x0, y0, x1, y1) = (b[0].floor() as i32, b[1].floor() as i32, b[2].ceil() as i32, b[3].ceil() as i32);
        let mut y = y0;
        while y <= y1 {
            let mut x = x0;
            while x <= x1 {
                let (w, h) = (SIDE.min(x1 - x + 1), SIDE.min(y1 - y + 1));
                let at = [x - EDGE, y - EDGE, w + 2 * EDGE, h + 2 * EDGE];
                let work = work.clone();
                self.works.push(Box::new(move |s: &mut Ship| {
                    for j in at[1]..at[1] + at[3] {
                        for i in at[0]..at[0] + at[2] {
                            work(&mut s.p, i, j);
                        }
                    }
                }));
                self.layers.push(Layer::Part { at, keep: [x, y, x + w - 1, y + h - 1], twin, work: self.works.len() - 1 });
                x += SIDE;
            }
            y += SIDE;
        }
    }

    /// A great body, cut in sections like a hull on its slip. `axis`: the shape is its right
    /// side and it straddles the axis; if not it is a closed shape, `twin` or not.
    pub fn mass(&mut self, shape: &[Pt], axis: bool, twin: bool, cell: f32, rise: f32, marks: Option<Marks>) {
        let whole = if axis { mirrored(shape) } else { shape.to_vec() };
        if rise > 0.0 {
            self.layers.push(Layer::Shadow { shape: whole.clone(), reach: rise, twin });
        }
        self.layers.push(Layer::Fill { shape: whole.clone(), twin });
        let b = bounds(&whole);
        self.wide = self.wide.max(b[2].abs()).max(b[0].abs());
        let slope: f32 = match self.spec.yard {
            Yard::Cinabre => -0.3,
            Yard::Egide => 0.45,
            Yard::Orfroi => -0.5,
            _ => 0.0,
        };
        // Columns of sections: one on the axis, then outwards.
        let mut columns: Vec<(f32, f32)> = Vec::new();
        let (mut x, end) = if axis {
            let c = (cell * self.minor.range(0.4, 0.55)).min(b[2]);
            columns.push((-c, c));
            (c, b[2])
        } else {
            (b[0], b[2])
        };
        while x < end - 1.0 {
            let mut w = cell * self.minor.range(0.7, 1.15);
            if x + w * 1.4 > end {
                w = end - x + 2.0;
            }
            columns.push((x, x + w));
            x += w;
        }
        for (i, (x0, x1)) in columns.into_iter().enumerate() {
            let mid = axis && i == 0;
            // How far the cuts drift over the column.
            let (hi, lo) = if mid { ((slope * x1).max(0.0), (slope * x1).min(0.0)) } else { ((slope * x0).max(slope * x1), (slope * x0).min(slope * x1)) };
            let mut y = b[1] - hi - cell * self.minor.range(0.0, 0.6);
            while y < b[3] - lo {
                let h = cell * self.minor.range(0.65, 1.2);
                let (y0, y1) = (y + JOINT, y + h - JOINT);
                let mut p = whole.clone();
                if mid {
                    // Chevrons on both sides of the axis: two half planes each way.
                    p = cut(&p, 1.0, 0.0, x0 + JOINT);
                    p = cut(&p, -1.0, 0.0, -(x1 - JOINT));
                    // and the far end of the V, which is not convex, a little too long.
                    if slope >= 0.0 {
                        p = cut(&cut(&p, -slope, 1.0, y0), slope, 1.0, y0);
                        p = cut(&p, 0.0, -1.0, -(y1 + slope * x1));
                    } else {
                        p = cut(&cut(&p, slope, -1.0, -y1), -slope, -1.0, -y1);
                        p = cut(&p, 0.0, 1.0, y0 + slope * x1);
                    }
                } else {
                    p = cut(&p, 1.0, 0.0, x0 + JOINT);
                    p = cut(&p, -1.0, 0.0, -(x1 - JOINT));
                    p = cut(&p, -slope, 1.0, y0);
                    p = cut(&p, slope, -1.0, -y1);
                }
                y += h;
                if p.len() < 3 {
                    continue;
                }
                // What the chevron leaves convex on the axis is handled by the mask below.
                let k = bounds(&p);
                if k[2] - k[0] < 24.0 || k[3] - k[1] < 24.0 {
                    continue;
                }
                let (from, to) = (y0, y1);
                let edge = whole.clone();
                let marks = marks.clone();
                let scrap = self.scrap();
                let work: Work = Box::new(move |s: &mut Ship| {
                    let mut m = Mask::poly(&p);
                    if mid && slope != 0.0 {
                        let (bx, by, bw, bh) = (m.x0, m.y0, m.w, m.h);
                        let old = m;
                        m = Mask::from_fn(bx, by, bx + bw - 1, by + bh - 1, |x, y| {
                            let t = y as f32 - slope * (x as f32).abs();
                            old.get(x, y) && t >= from && t <= to
                        });
                    }
                    if m.area() < 400 {
                        return;
                    }
                    // Fewer holes than on a small ship: there would be thousands.
                    let own = s.plating();
                    let c = Plating { round: 0.3, open: own.open * 0.45, ..*own };
                    s.p.armour(&m, 2.0, &c);
                    if let Some(k) = &marks {
                        k.paint(s, &m, &edge);
                    }
                    if scrap {
                        s.patches(&m, 2.0, m.area() as i32 / 260_000 + 1);
                    }
                });
                self.part(k, 26, (twin || axis) && !mid, work);
            }
        }
    }

    // ---------------------------------------------------------------- runways and halls

    pub fn runway(&mut self, r: Runway, twin: bool) {
        self.take(r.quad(r.half + 90.0, -60.0, r.len + r.hall + 60.0));
        let b = bounds(&r.quad(r.half, 0.0, r.len));
        self.tiled(b, twin, move |p, x, y| ramp_pixel(p, &r, x, y));
    }

    pub fn hall(&mut self, r: Runway, twin: bool, rise: f32) {
        let side = r.half + 60.0;
        let q = r.quad(side, r.len - 16.0, r.len + r.hall);
        self.layers.push(Layer::Shadow { shape: q.clone(), reach: rise, twin });
        self.tiled(bounds(&q), twin, move |p, x, y| hall_pixel(p, &r, side, x, y));
    }

    pub fn number(&mut self, f: Frame, along: f32, across: f32, n: u32, dot: f32, colour: Rgb) {
        self.layers.push(Layer::Number { f, along, across, n, dot, colour });
    }

    pub fn craft(&mut self, kind: usize, at: Pt, ang: f32, under: Option<(Frame, f32)>) {
        self.layers.push(Layer::Craft { kind, at, ang, under });
    }

    // ---------------------------------------------------------------- what stands on the hull

    /// Fills the free places of a body with towers, batteries, tanks, radiators and domes.
    pub fn districts(&mut self, shape: &[Pt], axis: bool, twin: bool, many: usize, size: f32) {
        let whole = if axis { mirrored(shape) } else { shape.to_vec() };
        let b = bounds(&whole);
        let mut done = 0;
        for _ in 0..many * 14 {
            if done >= many {
                break;
            }
            let a = size * self.minor.range(0.35, 1.0);
            let h = size * self.minor.range(0.45, 1.35);
            // Some astride the axis, most beside it.
            let on_axis = axis && self.minor.chance(0.22);
            let x = if on_axis { 0.0 } else { self.minor.range(if axis { a + 60.0 } else { b[0] }, b[2]) };
            let y = self.minor.range(b[1], b[3]);
            let q = slab(x, y, a + 40.0, h + 40.0, 30.0);
            let spots: Vec<Pt> = q.iter().copied().chain([(x, y), (x - a, y), (x + a, y), (x, y - h), (x, y + h)]).collect();
            if !spots.iter().all(|p| inside(&whole, p.0, p.1)) {
                continue;
            }
            let hit = self.taken.iter().any(|t| spots.iter().any(|p| inside(t, p.0, p.1)) || t.iter().any(|p| (p.0 - x).abs() < a + 40.0 && (p.1 - y).abs() < h + 40.0));
            if hit {
                continue;
            }
            self.take(q);
            done += 1;
            self.district(x, y, a, h, twin && !on_axis);
        }
    }

    pub fn district(&mut self, x: f32, y: f32, a: f32, b: f32, twin: bool) {
        let kind = self.minor.int(0, 9);
        let c = a.min(b) * self.minor.range(0.16, 0.4);
        let base = slab(x, y, a, b, c);
        let rise = 60.0 + a * 0.1;
        self.layers.push(Layer::Shadow { shape: base.clone(), reach: rise, twin });
        self.part([x - a, y - b, x + a, y + b], 60, twin, Box::new(move |s| {
            let plate = Plating { round: 0.5, ..*s.plating() };
            s.p.armour(&Mask::poly(&base), 2.0, &plate);
            match kind {
                // Storeys, a tower on top.
                0..=2 => {
                    let mut k = 1.0;
                    for i in 0..3 {
                        k *= 0.74;
                        let m = Mask::poly(&slab(x, y + b * 0.04 * i as f32, a * k, b * k, c * k));
                        let z = 5.0 + 2.6 * i as f32;
                        s.p.armour(&m, z, &plate);
                        s.p.windows(&m, z);
                    }
                    let w = (a * 0.34).clamp(40.0, 210.0);
                    s.p.bridge_at(x, y - b * 0.2, w, w * 1.7, 14.0);
                }
                // Batteries.
                3 | 4 => {
                    let r = (a * 0.2).clamp(24.0, 74.0);
                    let n = ((b * 2.0) / (r * 4.6)).max(1.0) as i32;
                    let out = if x.abs() < 1.0 { 0.0 } else { 0.5 };
                    for i in 0..n {
                        let q = y - b + b * 2.0 * (i as f32 + 0.6) / n as f32;
                        for u in if a > r * 3.4 { vec![-0.5, 0.5] } else { vec![0.0] } {
                            let turn = out + s.p.minor.range(-0.2, 0.2);
                            s.p.turret((x + u * a).round(), q.round(), r, turn, 3);
                        }
                    }
                }
                // Tanks lying side by side.
                5 => {
                    let n = (a / 62.0).max(1.0) as i32;
                    let w = a * 1.7 / n as f32;
                    for i in 0..n {
                        let q = x - a * 0.85 + w * (i as f32 + 0.5);
                        s.p.tank(&Mask::poly(&slab(q, y, w * 0.45, b * 0.84, w * 0.3)), 5.0, if i % 3 == 1 { Mat::Second } else { Mat::Metal }, 58);
                    }
                    for u in [-0.5, 0.0, 0.5] {
                        s.p.strut((x - a * 0.9, y + b * u), (x + a * 0.9, y + b * u), 16.0, 6.0);
                    }
                }
                // Radiators, hot between the fins.
                6 => {
                    let hot = s.p.pal.hot;
                    let m = Mask::poly(&slab(x, y, a * 0.86, b * 0.88, 14.0));
                    let d = m.depth();
                    m.each(|i, j| {
                        let (p, q) = ((i as f32 - x + 9000.0) % 130.0, (j as f32 - y + 9000.0) % 16.0);
                        let v = if d.get(i, j) < 3 { -4.6 } else if p < 10.0 { 1.0 - p * 0.2 } else { [1.6, 0.9, 0.2, -0.4, -1.0, -1.6, -4.4, -4.4, -4.4, -4.4, -4.0, 0.0, 0.4, 0.8, 1.0, 1.3][q as usize] };
                        s.p.put(i, j, 5.0, Mat::Metal, v);
                        if p >= 10.0 && (7.0..9.0).contains(&q) && d.get(i, j) > 3 {
                            s.p.glow(i, j, times(hot, 0.5 + 0.4 * noise(i as f32, j as f32, 90.0, 3)));
                        }
                    });
                    s.p.shine(x, y, a, hot, 0.12);
                }
                // Sensor domes.
                7 => {
                    let r = (a * 0.42).min(150.0);
                    let n = ((b / r) * 0.8).max(1.0) as i32;
                    for i in 0..n {
                        let q = y - b * 0.7 + b * 1.4 * (i as f32 + 0.5) / n as f32;
                        s.p.dome(x, q, r * if i % 2 == 0 { 1.0 } else { 0.6 }, Mat::Mark);
                    }
                }
                // Launch cells by the hundred.
                8 => {
                    let m = 46.0;
                    let (nx, ny) = ((a * 1.6 / m) as i32, (b * 1.7 / m) as i32);
                    for j in 0..ny {
                        for i in 0..nx {
                            let (p, q) = (x + (i as f32 - (nx - 1) as f32 * 0.5) * m, y + (j as f32 - (ny - 1) as f32 * 0.5) * m);
                            let open = hash(i, j, s.p.seed) < 0.14;
                            s.p.block(&Mask::poly(&slab(p, q, 19.0, 19.0, 5.0)), 4.6, if open { Mat::Mech } else { Mat::Prime }, if open { -2.4 } else { 0.2 + hash(i, j, 5) * 0.5 });
                            if open {
                                s.p.dome(p, q, 9.0, Mat::Accent);
                            }
                        }
                    }
                }
                // Freight doors.
                _ => {
                    let n = (b / 260.0).max(1.0) as i32;
                    for i in 0..n {
                        let q = y - b * 0.88 + b * 1.76 * (i as f32 + 0.5) / n as f32;
                        let (u, v) = (a * 0.8, b * 0.8 / n as f32);
                        let m = Mask::poly(&slab(x, q, u, v, 8.0));
                        let d = m.depth();
                        m.each(|i, j| {
                            let e = d.get(i, j);
                            let (mat, l) = if e < 3 || (22..25).contains(&e) {
                                (Mat::Mech, -4.4)
                            } else if e < 22 {
                                if (i + j).rem_euclid(48) < 24 { (Mat::Accent, 0.4) } else { (Mat::Mech, -2.2) }
                            } else {
                                let t = (i as f32 - x).abs();
                                let rib = (j as f32 - q + 9000.0) % 44.0;
                                (Mat::Second, if t < 3.0 { -4.2 } else if rib < 3.0 { -2.6 } else if rib < 6.0 { 1.2 } else { 0.2 - 0.6 * (j as f32 - q) / v })
                            };
                            s.p.put(i, j, 5.0, mat, l);
                        });
                    }
                }
            }
            // Lamps at the corners.
            let strip = s.p.pal.strip;
            for (u, v) in [(-0.93, -0.93), (0.93, -0.93), (-0.93, 0.93), (0.93, 0.93)] {
                s.p.lamp(x + a * u, y + b * v, 3.0, strip);
            }
        }));
    }

    /// The command citadel: tiers, a skyline of towers, the bridge over all.
    pub fn citadel(&mut self, x: f32, y: f32, a: f32, b: f32, twin: bool) {
        self.take(slab(x, y, a + 60.0, b + 60.0, 40.0));
        for (i, k) in [1.0f32, 0.78, 0.58].into_iter().enumerate() {
            let q = slab(x, y + b * 0.05 * i as f32, a * k, b * k, a * k * 0.34);
            self.mass(&q, false, twin, 1700.0, 190.0 + 40.0 * i as f32, None);
            // Lights along the storeys.
            self.part([x - a, y - b, x + a, y + b], 4, twin, {
                let q = q.clone();
                Box::new(move |s| lights(s, &q))
            });
        }
        let w = (a * 0.3).clamp(150.0, 420.0);
        let mut towers: Vec<(f32, f32, f32)> = vec![(0.0, -0.18, 1.0)];
        for (u, v) in [(-0.33, 0.1), (0.33, 0.1), (-0.2, 0.36), (0.2, 0.36), (0.0, 0.42), (-0.4, -0.2), (0.4, -0.2)] {
            towers.push((u, v, self.minor.range(0.35, 0.6)));
        }
        towers.reverse();
        for (u, v, k) in towers {
            let (tx, ty, w) = (x + a * u, y + b * v, w * k);
            self.layers.push(Layer::Shadow { shape: slab(tx, ty + w * 0.8, w * 0.6, w * 0.95, w * 0.2), reach: 260.0 * k.max(0.5), twin });
            self.part([tx - w, ty - w * 0.4, tx + w, ty + w * 2.0], 80, twin, Box::new(move |s| s.p.bridge_at(tx, ty, w, w * 1.7, 4.0)));
        }
    }

    /// A rank of great drives across the stern.
    pub fn drives(&mut self, x0: f32, x1: f32, y: f32, w: f32, twin: bool) {
        let n = ((x1 - x0) / (w * 1.12)).round().max(1.0) as i32;
        for i in 0..n {
            let x = x0 + (x1 - x0) * (i as f32 + 0.5) / n as f32;
            let y = y + if i % 2 == 0 { 0.0 } else { w * 0.24 };
            self.part([x - w * 0.62, y - w * 2.6, x + w * 0.62, y + 2.0], 4, twin, Box::new(move |s| s.p.engine(x, y, w, 2.0)));
        }
    }

    /// A gun the length of a frigate.
    pub fn great_gun(&mut self, x: f32, y0: f32, y1: f32, w: f32, twin: bool) {
        self.layers.push(Layer::Shadow { shape: slab(x, (y0 + y1) * 0.5, w * 0.5, (y1 - y0) * 0.5, 4.0), reach: 120.0, twin });
        self.part([x - w, y0, x + w, y1], 8, twin, Box::new(move |s| s.p.cannon(x, y0, y1, w, 4.0, Mat::Second)));
    }

    // ---------------------------------------------------------------- assembly

    pub fn assemble(self) -> Sprite {
        let pal = palette(self.spec.yard, self.spec.livery);
        let spec = self.spec;
        let seed = self.minor.clone().next();
        // Every part, by whichever thread is free.
        // Sections wholly hidden by a later body are not worth drawing.
        let mut covers: Vec<Vec<Pt>> = Vec::new();
        let mut jobs: Vec<([i32; 4], usize)> = Vec::new();
        for l in self.layers.iter().rev() {
            match l {
                Layer::Fill { shape, twin } => {
                    covers.push(shape.clone());
                    if *twin {
                        covers.push(shape.iter().map(|q| (-q.0, q.1)).collect());
                    }
                }
                Layer::Part { at, work, .. } => {
                    let hidden = at[2].max(at[3]) > 700 && covers.iter().any(|c| {
                        (0..196).all(|i| {
                            let (u, v) = ((i % 14) as f32 / 13.0, (i / 14) as f32 / 13.0);
                            inside(c, at[0] as f32 + at[2] as f32 * u, at[1] as f32 + at[3] as f32 * v)
                        })
                    });
                    if !hidden {
                        jobs.push((*at, *work));
                    }
                }
                _ => {}
            }
        }
        // The largest first, not to wait for one of them at the end.
        jobs.sort_by_key(|(at, _)| std::cmp::Reverse(at[2] as i64 * at[3] as i64));
        let done: Vec<Mutex<Option<(Sprite, i32, i32)>>> = self.works.iter().map(|_| Mutex::new(None)).collect();
        let next = AtomicUsize::new(0);
        let hands = std::thread::available_parallelism().map_or(4, |n| n.get().saturating_sub(3).clamp(2, 12));
        std::thread::scope(|scope| {
            for _ in 0..hands {
                scope.spawn(|| {
                    loop {
                        let i = next.fetch_add(1, Ordering::Relaxed);
                        let Some((at, work)) = jobs.get(i) else { return };
                        let p = Paint::window(*at, GRAIN, seed ^ (*work as u64).wrapping_mul(0x9E37_79B9_7F4A_7C15), pal);
                        let mut ship = Ship::workshop(p, &spec);
                        (self.works[*work])(&mut ship);
                        *done[*work].lock().unwrap() = Some(ship.p.finish_at());
                    }
                });
            }
        });
        let parts: Vec<Option<(Sprite, i32, i32)>> = done.into_iter().map(|m| m.into_inner().unwrap()).collect();
        // Craft wanted by the layers, in their own size.
        let crafts: Vec<Sprite> = (0..3).map(|k| Spec { class: crate::Class::Chasseur, variant: 0, seed: spec.seed.wrapping_add(k), ..spec }.draw()).collect();
        // The sheet: as wide on both sides of the axis.
        let (mut half, mut top, mut low) = (1i32, i32::MAX, 0i32);
        let mut engines = Vec::new();
        for l in &self.layers {
            let Layer::Part { keep, twin, work, .. } = l else { continue };
            let Some((s, x, y)) = &parts[*work] else { continue };
            if s.rgba.len() < 8 {
                continue;
            }
            let (x0, x1) = ((*x).max(keep[0]), (x + s.w - 1).min(keep[2]));
            half = half.max(x0.abs()).max(x1.abs());
            top = top.min((*y).max(keep[1]));
            low = low.max((y + s.h - 1).min(keep[3]));
            for e in &s.engines {
                engines.push(Engine { x: e.x + *x as f32, y: e.y + *y as f32, w: e.w });
                if *twin {
                    engines.push(Engine { x: -(e.x + *x as f32), y: e.y + *y as f32, w: e.w });
                }
            }
        }
        half += 2;
        let (w, h) = (2 * half + 1, low - top + 1);
        let mut rgba = vec![0u8; w as usize * h as usize * 4];
        // Shapes for the shadows and the fills, once and for all.
        let bands = 24usize;
        let rows = (h as usize).div_ceil(bands);
        let queue: Mutex<Vec<(usize, &mut [u8])>> = Mutex::new(rgba.chunks_mut(rows * w as usize * 4).enumerate().collect());
        let craft = self.layers.iter().filter(|l| matches!(l, Layer::Craft { .. })).count() as u32;
        let wide = self.wide;
        std::thread::scope(|scope| {
            for _ in 0..hands {
                scope.spawn(|| {
                    loop {
                        let Some((n, out)) = queue.lock().unwrap().pop() else { return };
                        let y0 = top + (n * rows) as i32;
                        let mut b = Band { out, w, half, y0, y1: y0 + (rows as i32).min(top + h - y0) - 1, wide, len: h as f32, top: top as f32, mech: pal.mech };
                        for l in &self.layers {
                            b.lay(l, &parts, &crafts);
                        }
                    }
                });
            }
        });
        for e in &mut engines {
            e.x += half as f32;
            e.y -= top as f32;
        }
        Sprite { w, h, axis: half, rgba, engines, flame: pal.flame, craft }
    }
}

/// A few rows of the final sheet.
struct Band<'a> {
    out: &'a mut [u8],
    w: i32,
    half: i32,
    y0: i32,
    y1: i32,
    wide: f32,
    len: f32,
    top: f32,
    mech: Rgb,
}

impl Band<'_> {
    fn at(&self, x: i32, y: i32) -> usize {
        ((y - self.y0) as usize * self.w as usize + (x + self.half) as usize) * 4
    }

    /// Runs over the pixels of a row inside a shape.
    fn spans(p: &[Pt], y: i32, mut f: impl FnMut(i32, i32)) {
        let fy = y as f32 + 0.013;
        let mut xs: Vec<f32> = Vec::new();
        for i in 0..p.len() {
            let (q, r) = (p[i], p[(i + 1) % p.len()]);
            if (q.1 <= fy) != (r.1 <= fy) {
                xs.push(q.0 + (fy - q.1) / (r.1 - q.1) * (r.0 - q.0));
            }
        }
        xs.sort_by(f32::total_cmp);
        for s in xs.chunks_exact(2) {
            f(s[0].ceil() as i32, s[1].floor() as i32);
        }
    }

    fn lay(&mut self, l: &Layer, parts: &[Option<(Sprite, i32, i32)>], crafts: &[Sprite]) {
        match l {
            Layer::Fill { shape, twin } => {
                for side in if *twin { &[1.0f32, -1.0][..] } else { &[1.0][..] } {
                    let p: Vec<Pt> = shape.iter().map(|q| (q.0 * side, q.1)).collect();
                    let b = bounds(&p);
                    for y in self.y0.max(b[1] as i32)..=self.y1.min(b[3] as i32) {
                        let (half, mech) = (self.half, self.mech);
                        let mut runs = Vec::new();
                        Self::spans(&p, y, |a, b| runs.push((a.max(-half), b.min(half))));
                        for (a, b) in runs {
                            for x in a..=b {
                                let i = self.at(x, y);
                                let v = 0.16 + 0.3 * hash(x / 3, y / 5, 7) * hash(x / 9, y / 2, 9);
                                for k in 0..3 {
                                    self.out[i + k] = (mech[k] as f32 * v) as u8;
                                }
                                self.out[i + 3] = 255;
                            }
                        }
                    }
                }
            }
            Layer::Shadow { shape, reach, twin } => {
                for side in if *twin { &[1.0f32, -1.0][..] } else { &[1.0][..] } {
                    let p: Vec<Pt> = shape.iter().map(|q| (q.0 * side, q.1)).collect();
                    let b = bounds(&p);
                    let mid = (b[0] + b[2]) * 0.5;
                    // Copies of the shape further and further aft, and a little outwards.
                    let taps = 9;
                    let (from, to) = (self.y0.max(b[1] as i32), self.y1.min((b[3] + reach) as i32));
                    let width = (b[2] - b[0] + reach * 1.4) as usize + 4;
                    let left = (b[0] - reach * 0.7) as i32 - 1;
                    let mut dark = vec![0u8; width];
                    for y in from..=to {
                        dark.fill(0);
                        for t in 1..=taps {
                            let q = *reach * t as f32 / taps as f32;
                            let grow = 1.0 + q * 0.35 / ((b[2] - b[0]) * 0.5).max(1.0);
                            Self::spans(&p, y - q as i32, |a, b| {
                                let (a, b) = (mid + (a as f32 - mid) * grow, mid + (b as f32 - mid) * grow);
                                let (a, b) = ((a as i32 - left).max(0) as usize, ((b as i32 - left).max(0) as usize).min(width - 1));
                                if a <= b {
                                    dark[a..=b].iter_mut().for_each(|v| *v += 1);
                                }
                            });
                        }
                        for (i, v) in dark.iter().enumerate() {
                            let x = left + i as i32;
                            if *v == 0 || x < -self.half || x > self.half {
                                continue;
                            }
                            let i = self.at(x, y);
                            if self.out[i + 3] > 0 {
                                let k = 1.0 - 0.6 * *v as f32 / taps as f32;
                                for c in &mut self.out[i..i + 3] {
                                    *c = (*c as f32 * k) as u8;
                                }
                            }
                        }
                    }
                }
            }
            Layer::Part { keep, twin, work, .. } => {
                let Some((s, sx, sy)) = &parts[*work] else { return };
                let (from, to) = (self.y0.max(*sy).max(keep[1]), self.y1.min(sy + s.h - 1).min(keep[3]));
                for y in from..=to {
                    let aft = 1.05 - 0.13 * (y as f32 - self.top) / self.len;
                    for x in (*sx).max(keep[0])..=(sx + s.w - 1).min(keep[2]) {
                        let q = ((y - sy) as usize * s.w as usize + (x - sx) as usize) * 4;
                        let c = &s.rgba[q..q + 4];
                        if c[3] == 0 {
                            continue;
                        }
                        // The whole ship is round too: darker towards its flanks.
                        let u = (x as f32 / self.wide).abs().min(1.0);
                        let k = aft * (1.06 - 0.3 * u * u);
                        let c = [0, 1, 2].map(|i| (c[i] as f32 * k).min(255.0) as u8);
                        for side in if *twin { &[1, -1][..] } else { &[1][..] } {
                            let i = self.at(x * side, y);
                            self.out[i..i + 3].copy_from_slice(&c);
                            self.out[i + 3] = 255;
                        }
                    }
                }
            }
            Layer::Craft { kind, at, ang, under } => {
                let s = &crafts[*kind % crafts.len()];
                let r = (s.w.max(s.h) as f32 * 0.75) as i32;
                let (sn, cs) = ang.sin_cos();
                let look = |dx: f32, dy: f32| -> Option<[u8; 3]> {
                    let (a, b) = (dx * cs + dy * sn + s.axis as f32 + 0.5, -dx * sn + dy * cs + s.h as f32 * 0.5);
                    if a < 0.0 || b < 0.0 || a >= s.w as f32 || b >= s.h as f32 {
                        return None;
                    }
                    let q = ((b as i32 * s.w + a as i32) * 4) as usize;
                    (s.rgba[q + 3] > 90).then(|| [s.rgba[q], s.rgba[q + 1], s.rgba[q + 2]])
                };
                let (px, py) = (at.0.round() as i32, at.1.round() as i32);
                for y in self.y0.max(py - r)..=self.y1.min(py + r) {
                    for x in (px - r).max(-self.half)..=(px + r).min(self.half) {
                        if under.is_some_and(|(f, b)| f.local(x as f32, y as f32).1 > b) {
                            continue;
                        }
                        let (dx, dy) = ((x - px) as f32, (y - py) as f32);
                        let i = self.at(x, y);
                        if let Some(c) = look(dx, dy) {
                            self.out[i..i + 3].copy_from_slice(&c);
                            self.out[i + 3] = 255;
                        } else if self.out[i + 3] > 0 && look(dx - 6.0, dy - 11.0).is_some() {
                            for c in &mut self.out[i..i + 3] {
                                *c = (*c as f32 * 0.45) as u8;
                            }
                        }
                    }
                }
            }
            Layer::Number { f, along, across, n, dot, colour } => {
                const F: [[u8; 5]; 10] = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 3, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 2, 2], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
                let digits = [*n as usize / 10 % 10, *n as usize % 10];
                let (w, h) = (7.0 * dot, 5.0 * dot);
                let o = f.world(*across, *along);
                let r = (w + h) as i32;
                for y in self.y0.max(o.1 as i32 - r)..=self.y1.min(o.1 as i32 + r) {
                    for x in (o.0 as i32 - r).max(-self.half)..=(o.0 as i32 + r).min(self.half) {
                        let (a, q) = f.local(x as f32, y as f32);
                        let (i, j) = (((a - across + w * 0.5) / dot).floor(), ((q - along + h * 0.5) / dot).floor());
                        if !(0.0..7.0).contains(&i) || !(0.0..5.0).contains(&j) || i == 3.0 {
                            continue;
                        }
                        let digit = digits[(i > 3.0) as usize];
                        if F[digit][j as usize] >> (2 - i as i32 % 4) & 1 == 0 || noise(x as f32, y as f32, 5.0, 3) < 0.2 {
                            continue;
                        }
                        // Paint takes the light of what is under it.
                        let i = self.at(x, y);
                        if self.out[i + 3] > 0 {
                            let l = (self.out[i] as f32 * 0.3 + self.out[i + 1] as f32 * 0.59 + self.out[i + 2] as f32 * 0.11) / 95.0;
                            for k in 0..3 {
                                self.out[i + k] = (colour[k] as f32 * (0.35 + 0.55 * l.min(1.2))) as u8;
                            }
                        }
                    }
                }
            }
        }
    }
}

// -------------------------------------------------------------------- paint on the hull

/// Great fields of paint, continuous over the sections.
#[derive(Clone)]
pub(crate) struct Marks {
    pub yard: Yard,
    /// Where the bands lie, and how wide they are.
    pub bands: Vec<(f32, f32, Mat)>,
    pub slope: f32,
    /// The line that follows the rim: distance, width.
    pub rim: Option<(f32, f32)>,
}

impl Marks {
    fn paint(&self, s: &mut Ship, m: &Mask, edge: &[Pt]) {
        // Over everything bolted there, not only the plates below.
        let mut over = |ask: &dyn Fn(f32, f32) -> bool, to: Mat| {
            m.each(|x, y| {
                if ask(x as f32, y as f32) {
                    if let Some(i) = s.p.index(x, y) {
                        let c = &mut s.p.cells[i];
                        if matches!(c.mat, Mat::Prime | Mat::Second) && c.lv > -3.2 {
                            c.mat = to;
                        }
                    }
                }
            });
        };
        for (y, w, mat) in &self.bands {
            let slope = self.slope;
            over(&|x, j| (*y..*y + *w).contains(&(j - slope * x.abs())) && noise(x, j, 9.0, 4) > 0.12, *mat);
        }
        if let Some((d, w)) = self.rim {
            let mat = if self.yard == Yard::Cinabre { Mat::Mark } else { Mat::Accent };
            // Only the sides that pass near enough count.
            let mid = (m.x0 as f32 + m.w as f32 * 0.5, m.y0 as f32 + m.h as f32 * 0.5);
            let far = (m.w as f32).hypot(m.h as f32) * 0.5 + d + w;
            let near: Vec<[Pt; 2]> = (0..edge.len()).map(|i| [edge[i], edge[(i + 1) % edge.len()]]).filter(|e| rim(e, mid.0, mid.1) < far).collect();
            if !near.is_empty() {
                over(&|x, y| (d..d + w).contains(&near.iter().map(|e| rim(e, x, y)).fold(f32::MAX, f32::min)), mat);
            }
        }
    }
}

/// Windows and lamps along the rim of a storey already laid.
fn lights(s: &mut Ship, q: &[Pt]) {
    let light = s.p.pal.light;
    let strip = s.p.pal.strip;
    for i in 0..q.len() {
        let (a, b) = (q[i], q[(i + 1) % q.len()]);
        let l = (b.0 - a.0).hypot(b.1 - a.1);
        let (ux, uy) = ((b.0 - a.0) / l, (b.1 - a.1) / l);
        for row in 0..3 {
            let d = 13.0 + 11.0 * row as f32;
            let mut t = 24.0;
            while t < l - 24.0 {
                let on = hash(t as i32, row * 7 + i as i32, s.p.seed) < 0.72;
                let o = (a.0 + ux * t - uy * d, a.1 + uy * t + ux * d);
                for k in 0..6 {
                    let (x, y) = ((o.0 + ux * k as f32) as i32, (o.1 + uy * k as f32) as i32);
                    for (i, j) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
                        s.p.put(x + i, y + j, 2.0, Mat::Mech, -3.4);
                        if on {
                            s.p.glow(x + i, y + j, light);
                        }
                    }
                }
                t += 13.0;
            }
        }
        s.p.put(a.0 as i32, a.1 as i32, 2.0, Mat::Metal, 0.0);
        s.p.glow(a.0 as i32, a.1 as i32, strip);
    }
}

// -------------------------------------------------------------------- a runway, a hall

fn ramp_pixel(p: &mut Paint, r: &Runway, x: i32, y: i32) {
    let (a, b) = r.f.local(x as f32, y as f32);
    let side = a.abs();
    if side > r.half || b < 0.0 || b > r.len {
        return;
    }
    let k = 77;
    let strip = p.pal.strip;
    // Everything grows a little on the widest ones.
    let g = (r.half / 150.0).sqrt().clamp(1.0, 2.6);
    let lip = 6.0 * g;
    let wide = r.half - lip;
    let (pad, gate) = (r.len * r.pad, r.len * r.gate);
    let deep = r.len - gate;
    let sections = 5.0;
    let part = deep / sections;
    let n = if b > gate { ((b - gate) / part).floor().min(sections - 1.0) } else { 0.0 };
    let room = if b < pad {
        wide
    } else if b < gate {
        wide - 26.0 * g * (b - pad) / (gate - pad)
    } else {
        wide - 26.0 * g * (1.0 + n) - 12.0 * g * (b - gate - n * part) / part
    };
    let (z, mut mat, mut low, mut raw) = (1.6, Mat::Deck, 1.4, None::<Rgb>);
    let mut v;
    let mut add: Vec<(Rgb, f32)> = Vec::new();
    let sill = 34.0 * g;
    let stripe = |w: f32| ((a + b + 90_000.0) / w) as i32 % 2 == 0;
    let lanes = r.lanes();
    let lane = wide * 2.0 / lanes;
    // Across its lane, from the middle.
    let q = (a + wide).rem_euclid(lane) - lane * 0.5;
    let bow = r.half * 0.24;
    let bend = bow * (1.0 - (a / wide).powi(2)).max(0.0).sqrt();
    if b < sill {
        let dark = stripe(24.0 * g);
        mat = if dark { Mat::Mech } else { Mat::Accent };
        low = 0.3;
        v = if b < 2.0 || b > sill - 3.0 { -4.8 } else if dark { -2.6 } else { 0.6 };
        if (b - sill * 0.5).abs() < 4.0 && (a + 90_000.0).rem_euclid(60.0) < 22.0 && !(b < 2.0) {
            raw = Some(strip.map(|c| (c as f32 * 0.6 + 102.0) as u8));
        }
    } else if side > wide {
        low = 0.0;
        mat = Mat::Metal;
        let e = r.half - side;
        v = if e < 1.5 || e > lip - 1.5 { -4.6 } else { 1.4 - 0.25 * e };
    } else if side > room {
        // Walls, ribbed, with their lamps.
        let out = (side - room) / (wide - room).max(1.0);
        mat = Mat::Mech;
        v = 0.2 + out * 1.4 - if b > gate { (n + 1.0) * 0.4 } else { 0.0 };
        let rib = b.rem_euclid(64.0);
        if rib < 4.0 {
            v -= 2.4;
        } else if rib < 9.0 {
            v += 1.0;
        } else if (out * 5.0).fract() < 0.12 {
            v -= 1.2;
        }
        if side - room < 2.0 {
            v = -4.6;
        }
        let lamp = (b.rem_euclid(128.0) - 64.0).hypot((side - room) - (wide - room) * 0.5);
        if wide - room > 14.0 && lamp < 4.5 {
            raw = Some(WARM);
        } else if wide - room > 14.0 && lamp < 70.0 {
            add.push((WARM, 0.7 * (1.0 - lamp / 70.0).powi(2)));
        }
        low = 1.4 - out;
    } else if b < gate {
        // The deck, then the slope.
        let count = ((gate - pad) / (170.0 * g)).round().clamp(3.0, 9.0);
        let step = (gate - pad - bow * 0.6) / count;
        let down = ((b - bend - pad) / step).ceil().clamp(0.0, count);
        low += down * 0.8;
        v = 0.25 - 0.5 * down * 4.0 / count.max(4.0) + (noise(a, b, 60.0, k) - 0.5) * 1.1 + (noise(a, b, 7.0, k + 1) - 0.5) * 0.5 + (noise(a, b, 2.4, k + 3) - 0.5) * 0.5;
        v -= (1.0 - (q.abs() / (lane * 0.2)).min(1.0)) * noise(a, b * 0.05, 11.0, k + 4) * 1.7;
        let (pa, pb) = ((a + 90_000.0).rem_euclid(48.0), b.rem_euclid(72.0));
        let (big_a, big_b) = ((a + 90_000.0).rem_euclid(384.0), b.rem_euclid(576.0));
        if big_a < 2.0 || big_b < 2.0 {
            v -= 2.8;
        } else if pa < 1.0 || pb < 1.0 {
            v -= 1.5;
        } else if pa < 2.0 || pb < 2.0 {
            v += 0.5;
        } else if (pa - 24.0).abs() < 1.6 && (pb - 36.0).abs() < 1.6 {
            v -= 2.6;
        } else if hash(((a + 90_000.0) / 48.0) as i32, (b / 72.0) as i32, k) > 0.86 {
            v -= 0.7;
        }
        // Lifts, down to the hangars, here and there on the deck.
        let (ca, cb) = (((a + wide) / lane).floor(), (b / 900.0).floor());
        let lift = hash(ca as i32, cb as i32, k + 9) < 0.2 && cb >= 1.0 && (cb + 1.0) * 900.0 < pad - 300.0;
        let (la, lb) = (q.abs(), (b - cb * 900.0 - 450.0).abs());
        if lift && la < 150.0 && lb < 170.0 {
            let e = (150.0 - la).min(170.0 - lb);
            if e < 3.0 || (22.0..25.0).contains(&e) {
                (mat, v) = (Mat::Mech, -4.4);
            } else if e < 22.0 {
                (mat, v) = if stripe(22.0) { (Mat::Accent, 0.4) } else { (Mat::Mech, -2.2) };
            } else {
                v += 0.9;
                if q.abs() < 1.5 {
                    v = -4.0;
                }
            }
        }
        if b > pad {
            if b.rem_euclid(14.0) < 2.0 {
                v -= 0.9;
            }
            let past = (b - bend - pad).rem_euclid(step);
            let edge = step - past;
            if down > 0.0 && past < 60.0 {
                v -= 2.2 * (1.0 - past / 60.0);
            }
            if down < count && b - bend - pad > -step {
                if edge < 7.0 * g.min(1.8) && (a + 90_000.0).rem_euclid(110.0) > 9.0 {
                    raw = Some(if edge < 4.0 * g.min(1.8) { strip.map(|c| (c as f32 * 0.6 + 102.0) as u8) } else { strip });
                } else if edge < 100.0 {
                    add.push((strip, 0.8 * (1.0 - edge / 100.0).powi(2)));
                }
            }
        } else if pad + bend - b < 100.0 && pad + bend - b > 0.0 {
            let edge = pad + bend - b;
            if edge < 7.0 * g.min(1.8) && (a + 90_000.0).rem_euclid(110.0) > 9.0 {
                raw = Some(strip);
            } else {
                add.push((strip, 0.8 * (1.0 - edge / 100.0).powi(2)));
            }
        }
        // Lines: each lane has its middle, its sides, its arrows towards the gate.
        let t = lane * 0.5 - q.abs();
        let mut paint = 0.0f32;
        if (10.0..16.0).contains(&t) || (22.0..25.0).contains(&t) {
            paint = 0.55;
        } else if q.abs() < 3.0 && b.rem_euclid(120.0) < 70.0 && !lift {
            paint = 0.5;
        }
        let head = lane * 0.24;
        for i in 0..5 {
            let at = pad - 120.0 - i as f32 * 62.0 * g;
            if i < 4 && q.abs() < head && (0.0..24.0 * g.min(1.7)).contains(&(b - at + q.abs() * 0.6)) {
                paint = paint.max(0.78);
            }
        }
        if (q.hypot(b - sill - lane * 1.1) - lane * 0.36).abs() < 3.0 {
            paint = paint.max(0.5);
        }
        if paint > 0.0 && raw.is_none() && noise(a, b, 6.0, k + 8) > 0.2 {
            raw = Some(times(strip, paint));
        }
        let from = (gate - b) / 420.0;
        if from < 1.0 {
            add.push((WARM, 0.8 * (1.0 - from).powi(2)));
        }
        // Lamps along the sides and between the lanes.
        for (d, every) in [((room - 16.0 * g - side).abs(), 58.0), (t, 116.0)] {
            let lamp = (b.rem_euclid(every) - every * 0.5).hypot(d);
            if lamp < 3.0 {
                raw = Some([255, 250, 226]);
            } else if lamp < 30.0 {
                add.push((strip, 0.55 * (1.0 - lamp / 30.0).powi(2)));
            }
        }
    } else {
        // The gate and the tunnel, frame after frame.
        let t = b - gate - n * part;
        let thick = if n == 0.0 { 60.0 * g } else { 26.0 * g };
        low += 3.0 + n;
        if t < thick {
            low = if n == 0.0 { -0.8 } else { 1.0 };
            let dark = stripe(30.0 * g);
            mat = if n > 0.0 { Mat::Metal } else if dark { Mat::Mech } else { Mat::Accent };
            let edge = t < 2.5 || t > thick - 2.5;
            v = if edge { -4.8 } else if n > 0.0 { 0.9 - (n + 1.0) * 0.5 } else if dark { -2.4 } else { 0.8 };
            if n == 0.0 && (t - thick * 0.5).abs() < 8.0 * g {
                raw = Some(if (a + 90_000.0).rem_euclid(90.0) < 46.0 { [150, 255, 170] } else { [22, 30, 28] });
            } else if n > 0.0 && !edge && (a + 90_000.0).rem_euclid(54.0) < 16.0 && (t - thick * 0.5).abs() < 5.0 {
                raw = Some(times(WARM, 1.1 - 0.13 * n));
            }
        } else {
            let u = (t - thick) / (part - thick);
            v = -0.1 - 0.4 * n - 1.1 * u + (noise(a, b, 30.0, k) - 0.5) * 0.7 + (noise(a, b, 3.0, k) - 0.5) * 0.5;
            if (a + 90_000.0).rem_euclid(96.0) < 2.0 || b.rem_euclid(48.0) < 2.0 {
                v -= 1.1;
            }
            if q.abs() < 3.0 && b.rem_euclid(40.0) < 24.0 {
                raw = Some(times(strip, 0.75 - 0.1 * n));
            }
            // Ceiling lamps in ranks: bright pools on the floor.
            let lamp = (b.rem_euclid(80.0) - 40.0).hypot((lane * 0.5 - q.abs()) - 14.0);
            if lamp < 4.0 {
                raw = Some(times(WARM, 1.1 - 0.08 * n));
            } else {
                add.push((WARM, 0.9 * (1.0 - u * 0.7) * (1.0 - 0.12 * n) * 0.8 + 0.6 * (1.0 - lamp / 80.0).max(0.0).powi(2)));
            }
        }
        // Under the brow of the hall, nothing is lit any more.
        let under = 90.0 * g;
        if b > r.len - under {
            let s = (b - r.len + under) / under;
            v -= 3.2 * s;
            add.iter_mut().for_each(|a| a.1 *= 1.0 - s);
        }
    }
    p.lay(x, y, z, mat, v, low, raw);
    for (c, power) in add {
        p.shine_at(x, y, c, power);
    }
}

fn hall_pixel(p: &mut Paint, r: &Runway, half: f32, x: i32, y: i32) {
    let (a, b) = r.f.local(x as f32, y as f32);
    let (b0, b1) = (r.len - 16.0, r.len + r.hall);
    if a.abs() > half || b < b0 || b > b1 {
        return;
    }
    let k = 41 ^ (r.f.y as i32 as u32);
    let strip = p.pal.strip;
    let g = (r.half / 150.0).sqrt().clamp(1.0, 2.6);
    // Vaults side by side, one to a lane.
    let vault = half * 2.0 / r.lanes();
    let c = ((a + half) / vault).floor();
    let u = ((a + half).rem_euclid(vault) / vault) * 2.0 - 1.0;
    let q = b - b0;
    let bay = 150.0;
    let n = (q / bay) as i32;
    let t = q.rem_euclid(bay);
    let brow = 46.0 * g;
    let id = n * 31 + c as i32;
    let mut mat = if hash(id, 4, k) < 0.22 { Mat::Second } else { Mat::Prime };
    let mut raw = None;
    let mut v = 1.7 - 3.2 * u * u + (noise(a, b, 40.0, k) - 0.5) * 0.9 + (noise(a, b, 5.0, k + 1) - 0.5) * 0.5 + (noise(a * 0.3, b, 3.0, k + 2) - 0.5) * 0.5;
    let rim = (half - a.abs()).min(b1 - b);
    if q < brow {
        mat = Mat::Metal;
        v = if q < 3.0 || q > brow - 3.0 { -4.8 } else { 2.0 - 2.6 * q / brow };
        if (brow * 0.3..brow * 0.5).contains(&q) && (a + 90_000.0).rem_euclid(70.0) < 44.0 {
            raw = Some(strip.map(|c| (c as f32 * 0.6 + 102.0) as u8));
        }
    } else if (u.abs() - 1.0).abs() * vault * 0.5 < 7.0 {
        // Gutters between the vaults.
        (mat, v) = (Mat::Mech, if b.rem_euclid(40.0) < 5.0 { -1.0 } else { -4.0 });
    } else if t < 17.0 {
        mat = Mat::Metal;
        v += if t < 2.0 || (13.0..15.0).contains(&t) { -4.2 } else { 1.4 - t * 0.16 };
    } else {
        let w = vault * 0.5;
        for s in [0.4, 0.74] {
            let d = (u.abs() - s) * w;
            if (0.0..1.5).contains(&d) {
                v -= 2.2;
            } else if (1.5..3.0).contains(&d) {
                v += 0.6;
            }
        }
        let kind = hash(id, 11, k);
        if u.abs() < 0.24 && kind < 0.55 && (32.0..136.0).contains(&t) {
            let frame = (0.24 - u.abs()) * w < 4.0 || !(36.0..132.0).contains(&t);
            let bar = (a + 90_000.0).rem_euclid(17.0) < 2.0 || (t - 84.0).abs() < 1.6 || (t - 60.0).abs() < 1.0 || (t - 108.0).abs() < 1.0;
            if frame || bar {
                (mat, v) = (Mat::Mech, if frame { -4.0 } else { -2.4 });
            } else {
                raw = Some(times(WARM, 0.6 + 0.32 * hash((a / 17.0).floor() as i32, id * 5 + (t / 24.0) as i32, k)));
            }
        } else if (0.45..0.68).contains(&u.abs()) && hash(id, 12 + (u > 0.0) as i32, k) < 0.35 && (40.0..130.0).contains(&t) {
            (mat, v) = (Mat::Mech, if t as i32 % 9 < 3 { 0.7 } else { -4.2 });
        } else {
            // Panels, hatches, rivets.
            let (pa, pb) = ((a + 90_000.0).rem_euclid(44.0), (t - 17.0).rem_euclid(44.0));
            if pa < 1.0 || pb < 1.0 {
                v -= 1.3;
            } else if hash(((a + 90_000.0) / 44.0) as i32, n * 7 + ((t - 17.0) / 44.0) as i32, k) > 0.8 {
                let e = (pa - 22.0).abs().max((pb - 22.0).abs());
                if (14.0..15.5).contains(&e) {
                    v -= 1.8;
                } else if e < 14.0 {
                    v += 0.4;
                }
            }
        }
    }
    if rim < 2.0 {
        (v, raw) = (-4.8, None);
    } else if rim < 5.0 {
        v += 1.3;
    }
    p.lay(x, y, 2.0, mat, v, 0.0, raw);
}

impl Yardman {
    pub fn turret(&mut self, x: f32, y: f32, r: f32, ang: f32, twin: bool) {
        let m = r * 2.6;
        self.part([x - m, y - m, x + m, y + m], 2, twin, Box::new(move |s| s.p.turret(x.round(), y.round(), r, ang, 3)));
    }
}
