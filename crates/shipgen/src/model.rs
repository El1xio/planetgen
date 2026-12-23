//! The modelling tools: bodies, plates, seams, and the equipment ships share. Everything is in
//! metres, `y` from the nose; what is off the keel is made on both sides.

use std::sync::Arc;

use crate::kit::*;
use crate::rng::Rng;

/// The shape of a body across: place of the crest (0 to 1), flat share, roundness of the sides
/// (1 straight, 2 round).
#[derive(Clone, Copy)]
pub struct Cut(pub f32, pub f32, pub f32);

pub struct Model {
    pub d: Design,
    pub pose: Pose,
    pub rng: Rng,
    /// Heights above this are left alone by what is laid next.
    pub cap: f32,
    /// Places taken by equipment: x, y, radius.
    pub taken: Vec<[f32; 3]>,
}

const NOWHERE: f32 = f32::MAX;

impl Model {
    fn g(&self) -> f32 {
        self.d.seam
    }

    #[allow(clippy::too_many_arguments)]
    pub fn put(&mut self, shape: Shape, at: P, angle: f32, flip: bool, z: (f32, f32), slope: P, profile: Profile, mat: Mat, op: Op) {
        let at = [at[0], at[1] - self.d.length * 0.5];
        let p = Part { shape, at, angle, flip, z0: z.0, z1: z.1, slope, profile, mat, op, cap: self.cap };
        self.d.boxes.push(p.bounds());
        self.d.parts.push(p);
    }

    /// Height of the ship so far; negative beside it.
    pub fn z(&self, x: f32, y: f32) -> f32 {
        let p = [x, y - self.d.length * 0.5];
        let near = self.d.parts.iter().zip(&self.d.boxes).filter(|(q, b)| !matches!(q.op, Op::Paint | Op::Glass) && p[0] >= b[0] && p[0] <= b[2] && p[1] >= b[1] && p[1] <= b[3]);
        near.fold(-1.0, |z, (q, _)| q.lay(z, p).unwrap_or(z))
    }

    /// Once on the keel, twice beside it: the shape, moved and turned.
    fn twice(&mut self, shape: Shape, at: P, angle: f32, z: (f32, f32), profile: Profile, mat: Mat, op: Op) {
        if at[0] != 0.0 {
            self.put(shape.clone(), [-at[0], at[1]], -angle, true, z, [0.0; 2], profile, mat, op);
        }
        self.put(shape, at, angle, false, z, [0.0; 2], profile, mat, op);
    }

    /// The same for outlines, drawn in the ship's axes: `half` ones touch the keel.
    fn drawn(&mut self, v: &[P], inset: f32, z: (f32, f32), slope: P, profile: Profile, mat: Mat, op: Op) {
        let half = v[0][0] == 0.0 && v[v.len() - 1][0] == 0.0;
        if half {
            self.put(Shape::Poly(Arc::new(both(v)), inset), [0.0; 2], 0.0, false, z, slope, profile, mat, op);
        } else {
            let v = Arc::new(v.to_vec());
            for flip in [false, true] {
                self.put(Shape::Poly(v.clone(), inset), [0.0; 2], 0.0, flip, z, slope, profile, mat, op);
            }
        }
    }

    fn take(&mut self, x: f32, y: f32, r: f32) {
        self.taken.push([x, y, r]);
    }

    fn free(&self, x: f32, y: f32, r: f32) -> bool {
        self.taken.iter().all(|t| (x - t[0]).hypot(y - t[1]) > r + t[2])
    }

    /// Rivets along a line, that far apart.
    fn rivets(&mut self, a: P, b: P, every: f32, twin: bool) {
        let n = ((b[0] - a[0]).hypot(b[1] - a[1]) / every) as u16;
        if n < 3 {
            return;
        }
        let r = self.g() * 0.5;
        for flip in if twin { vec![false, true] } else { vec![false] } {
            self.put(Shape::Dots(a, b, n, r), [0.0; 2], 0.0, flip, (0.0, r * 0.7), [0.0; 2], Profile::Round(r), Mat::Steel, Op::Raise);
        }
    }

    // Bodies.

    /// A body along the ship: stations `[y, inner, outer, crest, edge]`; on the keel when the
    /// inner edges are 0. `soft`: through curves. Panels cut at `rows`, and across at `cols`
    /// (shares of the width), some of them in the second paint.
    #[allow(clippy::too_many_arguments)]
    pub fn body(&mut self, st: &[[f32; 5]], cut: Cut, soft: bool, rows: &[f32], cols: &[f32], mat: Mat, odd: f32) {
        let keel = st.iter().all(|s| s[1] == 0.0);
        let (y0, y1) = (st[0][0], st[st.len() - 1][0]);
        let n = 160;
        let sampled: Vec<[f32; 4]> = (0..=n)
            .map(|k| {
                let y = y0 + (y1 - y0) * k as f32 / n as f32;
                let r = between(st, y, soft);
                [if keel { -r[1] } else { r[0] }, r[1], r[2], r[3]]
            })
            .collect();
        let top = sampled.iter().map(|r| r[2]).fold(0.0, f32::max);
        let cut = if keel { Cut(0.5, cut.1, cut.2) } else { cut };
        let loft = Arc::new(Loft { y0, y1, rows: sampled, crest: cut.0, flat: cut.1, round: cut.2 });
        for flip in if keel { vec![false] } else { vec![false, true] } {
            self.put(Shape::Loft(loft.clone()), [0.0; 2], 0.0, flip, (0.0, 0.0), [0.0; 2], Profile::Bevel(1.0), Mat::Seam, Op::Add);
        }
        // The panels, along the lines of the body.
        let g = self.g();
        let cap = std::mem::replace(&mut self.cap, top + g * 2.0);
        let edge = |f: f32, a: f32, b: f32| -> Vec<P> {
            let m = ((b - a) / (y1 - y0) * 60.0).ceil().max(1.0) as i32;
            (0..=m)
                .map(|i| {
                    let y = a + (b - a) * i as f32 / m as f32;
                    let r = between(st, y, soft);
                    [r[0] + (r[1] - r[0]) * f, y]
                })
                .collect()
        };
        let ys: Vec<f32> = std::iter::once(y0).chain(rows.iter().copied()).chain(std::iter::once(y1)).collect();
        let xs: Vec<f32> = std::iter::once(0.0).chain(cols.iter().copied()).chain(std::iter::once(1.0)).collect();
        for j in 0..xs.len() - 1 {
            let mut i = 0;
            while i + 1 < ys.len() {
                // Columns do not all break at the same places.
                let run = if j > 0 && self.rng.chance(0.3) { 2 } else { 1 };
                let k = (i + run).min(ys.len() - 1);
                let (a, b) = (ys[i], ys[k]);
                i = k;
                let coat = if self.rng.chance(odd) { if mat == Mat::Second { Mat::Hull } else { Mat::Second } } else { mat };
                let mut v = if keel && j == 0 { vec![[0.0, a]] } else { edge(xs[j], a, b) };
                let right = edge(xs[j + 1], a, b);
                if keel && j == 0 {
                    v.extend(right);
                    v.push([0.0, b]);
                } else {
                    v.extend(right.into_iter().rev());
                }
                self.drawn(&v, g * 0.5, (0.0, g * 0.8), [0.0; 2], Profile::Bevel(g * 0.7), coat, Op::Raise);
                // Rivets inside some of the edges: across, or along the outer one.
                let k = self.rng.f();
                let (e0, e1) = (g * 3.5, g * 9.0);
                if k < 0.4 && b - a > e1 * 2.0 {
                    let (p, q) = (edge(xs[j], a + e0, b - e0), edge(xs[j + 1], a + e0, b - e0));
                    let (p, q) = if k < 0.2 { (p[0], q[0]) } else { (p[p.len() - 1], q[q.len() - 1]) };
                    if q[0] - p[0] > e1 {
                        self.rivets([if keel && j == 0 { -q[0] + e0 } else { p[0] + e0 }, p[1]], [q[0] - e0, q[1]], g * 7.0, !(keel && j == 0));
                    }
                } else if k > 0.72 {
                    let q = edge(xs[j + 1], a + e0, b - e0);
                    for w in q.chunks(12) {
                        let (p, q) = (w[0], w[w.len() - 1]);
                        self.rivets([p[0] - e0, p[1]], [q[0] - e0, q[1]], g * 7.0, true);
                    }
                }
            }
        }
        self.cap = cap;
    }

    /// A wing: an outline, its height at the first point, and how it falls outwards; seams
    /// between pairs of points.
    pub fn wing(&mut self, v: &[P], z: f32, thick: f32, fall: f32, mat: Mat) {
        let e = v.iter().fold([f32::MAX, f32::MIN], |e, p| [e[0].min(p[1]), e[1].max(p[1])]);
        let chord = (e[1] - e[0]).min(thick * 9.0);
        let top = z + self.g() * 3.0;
        // The fall counts from the first point outwards.
        let z = z - fall * v[0][0];
        self.drawn(v, 0.0, (z - thick, z), [fall, 0.0], Profile::Round(chord * 0.3), Mat::Seam, Op::Add);
        let cap = std::mem::replace(&mut self.cap, top);
        self.drawn(v, 0.0, (0.0, self.g() * 0.8), [0.0; 2], Profile::Bevel(self.g()), mat, Op::Raise);
        self.cap = cap;
    }

    /// A plate laid on what is there.
    pub fn plate(&mut self, v: &[P], h: f32, mat: Mat) {
        let g = self.g();
        self.drawn(v, -g * 0.7, (0.0, 0.0), [0.0; 2], Profile::Bevel(g), Mat::Seam, Op::Paint);
        self.drawn(v, 0.0, (0.0, h), [0.0; 2], Profile::Bevel(h.abs().max(g) * 0.9), mat, Op::Raise);
    }

    pub fn paint(&mut self, v: &[P], mat: Mat) {
        self.drawn(v, 0.0, (0.0, 0.0), [0.0; 2], Profile::Bevel(1.0), mat, Op::Paint);
    }

    /// Paint in a stroke, `w` wide.
    pub fn stripe(&mut self, v: &[P], w: f32, mat: Mat) {
        // Square ends and sharp corners: an outline rather than a stroke.
        let part = Part { shape: Shape::Line(Arc::new(v.to_vec()), w * 0.5), at: [0.0; 2], angle: 0.0, flip: false, z0: 0.0, z1: 0.0, slope: [0.0; 2], profile: Profile::Bevel(1.0), mat, op: Op::Paint, cap: NOWHERE };
        let shape = Shape::Poly(Arc::new(part.outline()), 0.0);
        for flip in if v.iter().all(|p| p[0] == 0.0) { vec![false] } else { vec![false, true] } {
            self.put(shape.clone(), [0.0; 2], 0.0, flip, (0.0, 0.0), [0.0; 2], Profile::Bevel(1.0), mat, Op::Paint);
        }
    }

    fn stroke(&mut self, v: &[P], w: f32, z: (f32, f32), mat: Mat, op: Op) {
        let on_keel = v.iter().all(|p| p[0] == 0.0);
        let v = Arc::new(v.to_vec());
        for flip in if on_keel { vec![false] } else { vec![false, true] } {
            self.put(Shape::Line(v.clone(), w), [0.0; 2], 0.0, flip, z, [0.0; 2], Profile::Bevel(w * 0.8), mat, op);
        }
    }

    /// A seam cut in the skin.
    pub fn seam(&mut self, v: &[P]) {
        let g = self.g();
        self.stroke(v, g * 0.6, (0.0, -g * 1.2), Mat::Seam, Op::Raise);
    }

    /// A pipe or a cable lying on the skin.
    pub fn pipe(&mut self, v: &[P], r: f32, mat: Mat) {
        let on_keel = v.iter().all(|p| p[0] == 0.0);
        let v = Arc::new(v.to_vec());
        for flip in if on_keel { vec![false] } else { vec![false, true] } {
            self.put(Shape::Line(v.clone(), r), [0.0; 2], 0.0, flip, (0.0, r * 1.3), [0.0; 2], Profile::Round(r), mat, Op::Raise);
        }
    }

    /// Screws in a row.
    pub fn screws(&mut self, a: P, b: P, n: i32) {
        let r = self.g() * 1.1;
        for i in 0..n {
            let t = i as f32 / (n - 1).max(1) as f32;
            let p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
            self.twice(Shape::Circle(r), p, 0.0, (0.0, -r * 0.5), Profile::Bevel(r * 0.4), Mat::Steel, Op::Raise);
        }
    }

    // Openings.

    /// An access panel: outline, latches.
    pub fn hatch(&mut self, x: f32, y: f32, w: f32, l: f32, mat: Mat) {
        let g = self.g();
        self.take(x, y, w.max(l) + g * 3.0);
        self.twice(Shape::Box(w + g, l + g, w * 0.25), [x, y], 0.0, (0.0, -g), Profile::Bevel(g * 0.5), Mat::Seam, Op::Raise);
        self.twice(Shape::Box(w, l, w * 0.22), [x, y], 0.0, (0.0, g * 1.5), Profile::Bevel(g * 0.7), mat, Op::Raise);
        for s in [-1.0, 1.0] {
            self.twice(Shape::Box(w * 0.16, g * 1.3, 0.0), [x + w * 0.45 * s, y - l * 0.72], 0.0, (0.0, -g), Profile::Bevel(g * 0.4), Mat::Gun, Op::Raise);
        }
    }

    /// Slats in a dark opening.
    pub fn vent(&mut self, x: f32, y: f32, w: f32, l: f32, n: i32, angle: f32) {
        let g = self.g();
        self.take(x, y, w.max(l) + g * 4.0);
        self.twice(Shape::Box(w + g * 2.0, l + g * 2.0, w * 0.2), [x, y], angle, (0.0, g * 1.4), Profile::Bevel(g), Mat::Trim, Op::Raise);
        self.twice(Shape::Box(w, l, w * 0.15), [x, y], angle, (0.0, -w * 0.5), Profile::Bevel(g), Mat::Seam, Op::Raise);
        for i in 0..n {
            let q = turn([0.0, l * ((i as f32 + 0.5) * 2.0 / n as f32 - 1.0)], angle);
            self.twice(Shape::Box(w * 0.98, l * 0.5 / n as f32, 0.0), [x + q[0], y + q[1]], angle, (0.0, w * 0.42), Profile::Bevel(l * 0.6 / n as f32), Mat::Gun, Op::Raise);
        }
    }

    /// A pit full of machinery: pipes along it, boxes, clamps.
    pub fn trench(&mut self, v: &[P], deep: f32) {
        let g = self.g();
        self.drawn(v, -g * 2.5, (0.0, g * 1.5), [0.0; 2], Profile::Bevel(g), Mat::Trim, Op::Raise);
        self.drawn(v, 0.0, (0.0, -deep), [0.0; 2], Profile::Bevel(g * 1.5), Mat::Mech, Op::Raise);
        let e = v.iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])]);
        let half = v[0][0] == 0.0;
        let inside = |x: f32, y: f32, m: f32| {
            let p = Part { shape: Shape::Poly(Arc::new(if half { both(v) } else { v.to_vec() }), m), at: [0.0; 2], angle: 0.0, flip: false, z0: 0.0, z1: 0.0, slope: [0.0; 2], profile: Profile::Bevel(1.0), mat: Mat::Mech, op: Op::Add, cap: NOWHERE };
            p.depth([x, y]) > 0.0
        };
        let (w, l) = (e[2] - e[0], e[3] - e[1]);
        let n = (l / w.max(0.01)).ceil().max(1.0) as i32;
        for i in 0..n {
            self.take((e[0] + e[2]) * 0.5, e[1] + l * (i as f32 + 0.5) / n as f32, w * 0.62);
        }
        let r = (w * 0.075).min(l * 0.075).max(g * 2.0);
        for _ in 0..9 {
            let (x, a) = (self.rng.range(e[0], e[2]), self.rng.range(0.25, 0.45) * l);
            let y = self.rng.range(e[1] + a, e[3] - a);
            if inside(x, y - a, r) && inside(x, y + a, r) {
                let m = self.rng.pick(&[Mat::Gun, Mat::Steel, Mat::Trim]);
                self.twice(Shape::Box(r * 0.5, a, 0.0), [x, y], 0.0, (0.0, r), Profile::Round(r * 0.5), m, Op::Raise);
            }
        }
        for _ in 0..((w * l / (r * r * 14.0)) as i32).clamp(6, 40) {
            let (a, b) = (self.rng.range(0.7, 2.2) * r, self.rng.range(0.6, 2.6) * r);
            let (x, y) = (self.rng.range(e[0], e[2]), self.rng.range(e[1], e[3]));
            if !inside(x - a, y - b, 0.0) || !inside(x + a, y + b, 0.0) || !inside(x + a, y - b, 0.0) || !inside(x - a, y + b, 0.0) {
                continue;
            }
            let h = self.rng.range(0.25, 0.85) * deep;
            let m = self.rng.pick(&[Mat::Gun, Mat::Trim, Mat::Steel, Mat::Second]);
            self.twice(Shape::Box(a, b, a * 0.2), [x, y], 0.0, (0.0, h), Profile::Bevel(g * 1.5), m, Op::Raise);
            self.twice(Shape::Box(a * 0.6, b * 0.6, a * 0.1), [x, y], 0.0, (0.0, g * 1.5), Profile::Bevel(g), m, Op::Raise);
        }
    }

    /// Steering jets: a recessed bell in a dark frame.
    pub fn jet(&mut self, x: f32, y: f32, r: f32) {
        self.take(x, y, r * 1.5);
        self.twice(Shape::Circle(r * 1.3), [x, y], 0.0, (0.0, r * 0.12), Profile::Bevel(r * 0.1), Mat::Trim, Op::Raise);
        self.twice(Shape::Circle(r), [x, y], 0.0, (0.0, -r * 0.7), Profile::Bevel(r * 0.25), Mat::Gun, Op::Raise);
        self.twice(Shape::Ring(r * 0.72, r * 0.5), [x, y], 0.0, (0.0, r * 0.3), Profile::Round(r * 0.12), Mat::Steel, Op::Raise);
        self.twice(Shape::Circle(r * 0.26), [x, y], 0.0, (0.0, r * 0.3), Profile::Round(r * 0.26), Mat::Heat, Op::Raise);
    }

    /// The same, in a slot along the hull.
    pub fn slots(&mut self, x: f32, y: f32, w: f32, l: f32, angle: f32) {
        let g = self.g();
        self.twice(Shape::Box(w + g * 2.0, l + g * 2.0, w * 0.5), [x, y], angle, (0.0, g * 1.5), Profile::Bevel(g), Mat::Trim, Op::Raise);
        for i in -1..=1 {
            let q = turn([0.0, l * 0.62 * i as f32], angle);
            self.twice(Shape::Box(w * 0.8, l * 0.24, w * 0.2), [x + q[0], y + q[1]], angle, (0.0, -w * 0.6), Profile::Bevel(w * 0.3), Mat::Heat, Op::Raise);
        }
    }

    pub fn light(&mut self, x: f32, y: f32, r: f32, mat: Mat) {
        self.twice(Shape::Circle(r * 1.8), [x, y], 0.0, (0.0, r * 0.4), Profile::Bevel(r * 0.4), Mat::Trim, Op::Raise);
        self.twice(Shape::Circle(r), [x, y], 0.0, (0.0, r * 0.5), Profile::Round(r), mat, Op::Raise);
    }

    /// Navigation lights: red to port, green to starboard.
    pub fn navigation(&mut self, x: f32, y: f32, w: f32, l: f32) {
        for (m, mat) in [(-1.0, Mat::Red), (1.0, Mat::Green)] {
            self.put(Shape::Box(w, l, w * 0.4), [x * m, y], 0.0, false, (0.0, w * 0.4), [0.0; 2], Profile::Round(w), mat, Op::Raise);
        }
    }

    /// A line of light let in the skin.
    pub fn strip(&mut self, v: &[P], w: f32) {
        self.stroke(v, w, (0.0, -w * 0.4), Mat::Trim, Op::Raise);
        self.stroke(v, w * 0.4, (0.0, 0.0), Mat::Glow, Op::Raise);
    }

    // Solids.

    pub fn block(&mut self, x: f32, y: f32, w: f32, l: f32, cut: f32, h: f32, mat: Mat) {
        let b = (h.abs() * 0.5).min(w * 0.3).max(self.g());
        self.twice(Shape::Box(w, l, cut), [x, y], 0.0, (0.0, h), Profile::Bevel(b), mat, Op::Raise);
    }

    /// A tube along the ship, its middle at a height.
    pub fn tube(&mut self, x: f32, y0: f32, y1: f32, r: f32, z: f32, mat: Mat) {
        self.twice(Shape::Box(r, (y1 - y0) * 0.5, r * 0.15), [x, (y0 + y1) * 0.5], 0.0, (z - r * 0.4, z + r), Profile::Round(r), mat, Op::Add);
    }

    /// A gun: housing, jacket, barrels, muzzle at `y`.
    pub fn gun(&mut self, x: f32, y: f32, l: f32, r: f32, z: f32, barrels: i32) {
        self.tube(x, y + l * 0.62, y + l, r * 1.7, z, Mat::Trim);
        self.tube(x, y + l * 0.7, y + l * 0.92, r * 1.9, z, Mat::Second);
        self.tube(x, y + l * 0.36, y + l * 0.66, r * 1.2, z, Mat::Gun);
        for i in 0..4 {
            let v = y + l * (0.39 + 0.065 * i as f32);
            self.tube(x, v, v + l * 0.02, r * 1.34, z, Mat::Steel);
        }
        if barrels == 1 {
            self.tube(x, y, y + l * 0.4, r * 0.62, z, Mat::Gun);
        } else {
            for i in 0..barrels {
                let u = (i as f32 - (barrels - 1) as f32 * 0.5) * r * 0.62;
                self.tube(x + u, y, y + l * 0.4, r * 0.28, z + r * 0.2, Mat::Steel);
            }
            self.tube(x, y + l * 0.2, y + l * 0.225, r * 1.05, z, Mat::Gun);
        }
        self.tube(x, y, y + l * 0.07, r * 0.95, z, Mat::Gun);
        self.d.guns += if x == 0.0 { 1 } else { 2 };
    }

    /// A missile on its rail.
    pub fn missile(&mut self, x: f32, y: f32, l: f32, r: f32, z: f32) {
        self.tube(x, y, y + l * 0.16, r * 0.7, z, Mat::Steel);
        self.tube(x, y + l * 0.1, y + l, r, z, Mat::Pale);
        self.tube(x, y + l * 0.3, y + l * 0.34, r * 1.02, z, Mat::Accent);
        for t in [0.45, 0.84] {
            self.twice(Shape::Box(r * 2.3, l * 0.05, l * 0.03), [x, y + l * t], 0.0, (z - r * 0.5, z + r * 0.3), Profile::Bevel(r * 0.1), Mat::Gun, Op::Add);
        }
        self.d.missiles += if x == 0.0 { 1 } else { 2 };
    }

    /// An engine bell from `y`, `r` at its throat: hoops, petals, heat, and its trail.
    pub fn nozzle(&mut self, x: f32, y: f32, r: f32, l: f32, z: f32) {
        let bell = |k: f32, t: f32| -> Vec<P> { vec![[-r * k, -r * 1.2], [r * k, -r * 1.2], [r * k * 1.03, l * 0.45], [r * t, l], [-r * t, l], [-r * k * 1.03, l * 0.45]] };
        self.twice(Shape::Poly(Arc::new(bell(1.0, 0.8)), 0.0), [x, y], 0.0, (z - r * 0.5, z + r), Profile::Round(r), Mat::Heat, Op::Add);
        // Petals, narrower towards the sides as on a cylinder.
        for i in -5..=5 {
            let u = (i as f32 * 0.27).sin();
            self.twice(Shape::Line(Arc::new(vec![[u * r, l * 0.48], [u * r * 0.8, l * 0.985]]), r * 0.012), [x, y], 0.0, (0.0, -r * 0.05), Profile::Bevel(r * 0.01), Mat::Seam, Op::Raise);
        }
        for (t, w, k, m) in [(0.03, 0.05, 1.07, Mat::Trim), (0.16, 0.02, 1.04, Mat::Steel), (0.24, 0.02, 1.04, Mat::Steel), (0.32, 0.02, 1.04, Mat::Steel), (0.46, 0.035, 1.08, Mat::Gun), (0.985, 0.02, 0.83, Mat::Steel)] {
            self.twice(Shape::Box(r * k, l * w, 0.0), [x, y + l * t], 0.0, (z - r * 0.5, z + r * k), Profile::Round(r * k), m, Op::Add);
        }
        self.twice(Shape::Box(r * 0.7, l * 0.012, 0.0), [x, y + l * 1.0], 0.0, (0.0, z + r * 0.4), Profile::Round(r * 0.7), Mat::Glow, Op::Add);
        let (yy, len) = (y + l - self.d.length * 0.5, self.pose.thrust * r * 11.0);
        for x in if x == 0.0 { vec![0.0] } else { vec![x, -x] } {
            self.d.plumes.push(Plume { x, y: yy, r: r * 0.76, len });
        }
    }

    /// A turret in its ring: `r` the radius of the ball.
    pub fn turret(&mut self, x: f32, y: f32, r: f32, rest: f32, long: f32) {
        let g = self.g();
        for m in if x == 0.0 { vec![1.0] } else { vec![1.0, -1.0] } {
            let c = [x * m, y];
            let z = self.z(c[0], c[1]).max(0.0);
            self.take(c[0], c[1], r * 1.5);
            let aim = self.pose.aim.to_radians();
            let a = if rest.cos() < -0.1 { rest * m - aim } else { rest * m + aim };
            let mut put = |s: Shape, q: P, z: (f32, f32), p: Profile, mat: Mat| {
                let o = turn(q, a);
                self.put(s, [c[0] + o[0], c[1] + o[1]], a, false, z, [0.0; 2], p, mat, Op::Add);
            };
            put(Shape::Circle(r * 1.42), [0.0; 2], (z - r, z + r * 0.1), Profile::Bevel(r * 0.08), Mat::Trim);
            put(Shape::Ring(r * 1.32, r * 1.14), [0.0; 2], (z - r, z + r * 0.16), Profile::Round(r * 0.06), Mat::Steel);
            for i in 0..28 {
                let q = turn([0.0, r * 1.23], i as f32 * std::f32::consts::TAU / 28.0);
                put(Shape::Circle(r * 0.035), q, (z, z + r * 0.2), Profile::Round(r * 0.03), Mat::Gun);
            }
            put(Shape::Circle(r * 1.08), [0.0; 2], (z - r, z + r * 0.13), Profile::Bevel(r * 0.03), Mat::Seam);
            for u in [-0.52, 0.52] {
                put(Shape::Box(r * 0.17, r * 0.62, r * 0.05), [u * r, -r * 0.2], (z, z + r * 0.62), Profile::Bevel(r * 0.08), Mat::Second);
                put(Shape::Box(r * 0.1, r * long * 0.34, 0.0), [u * r, -r * (0.7 + long * 0.3)], (z, z + r * 0.5), Profile::Round(r * 0.1), Mat::Gun);
                put(Shape::Box(r * 0.055, r * long * 0.5, 0.0), [u * r, -r * (0.8 + long * 0.5)], (z, z + r * 0.46), Profile::Round(r * 0.055), Mat::Steel);
                put(Shape::Box(r * 0.085, r * 0.1, 0.0), [u * r, -r * (0.8 + long)], (z, z + r * 0.5), Profile::Round(r * 0.085), Mat::Gun);
            }
            let body = vec![[-0.36 * r, -0.72 * r], [0.36 * r, -0.72 * r], [0.46 * r, -0.3 * r], [0.7 * r, 0.1 * r], [0.62 * r, 0.62 * r], [0.3 * r, 0.86 * r], [-0.3 * r, 0.86 * r], [-0.62 * r, 0.62 * r], [-0.7 * r, 0.1 * r], [-0.46 * r, -0.3 * r]];
            put(Shape::Poly(Arc::new(body), 0.0), [0.0; 2], (z, z + r * 0.78), Profile::Round(r * 0.42), Mat::Hull);
            put(Shape::Box(r * 0.2, r * 0.26, r * 0.08), [0.0, -r * 0.34], (z, z + r * 0.86), Profile::Round(r * 0.18), Mat::Lens);
            put(Shape::Box(r * 0.26, r * 0.1, g), [0.0, r * 0.46], (z, z + r * 0.84), Profile::Bevel(r * 0.03), Mat::Trim);
            self.d.turrets += 1;
        }
    }

    /// A cockpit under clear glass: half outline of the canopy, places of its hoops, of its seats.
    pub fn cockpit(&mut self, half: &[P], rise: f32, hoops: &[f32], seats: &[P], scale: f32) {
        let g = self.g();
        let v = both(half);
        let e = half.iter().fold([f32::MAX, f32::MIN, 0.0f32], |e, p| [e[0].min(p[1]), e[1].max(p[1]), e[2].max(p[0])]);
        let z = self.z(0.0, (e[0] + e[1]) * 0.5).max(self.z(0.0, e[1] - 0.05)).max(0.0);
        let poly = |inset: f32| Shape::Poly(Arc::new(v.clone()), inset);
        self.put(poly(-0.09 * scale), [0.0; 2], 0.0, false, (0.0, 0.05 * scale), [0.0; 2], Profile::Bevel(0.06 * scale), Mat::Trim, Op::Raise);
        self.put(poly(0.0), [0.0; 2], 0.0, false, (0.0, -0.55 * scale), [0.0; 2], Profile::Bevel(0.035 * scale), Mat::Cloth, Op::Raise);
        self.put(poly(0.05 * scale), [0.0; 2], 0.0, false, (0.0, 0.0), [0.0; 2], Profile::Bevel(1.0), Mat::Trim, Op::Paint);
        self.put(poly(0.12 * scale), [0.0; 2], 0.0, false, (0.0, -0.04 * scale), [0.0; 2], Profile::Bevel(0.02 * scale), Mat::Cloth, Op::Raise);
        self.take(0.0, (e[0] + e[1]) * 0.5, (e[1] - e[0]) * 0.5);
        for s in seats {
            let [x, y] = *s;
            let s = scale;
            let mut b = |dx: f32, dy: f32, w: f32, l: f32, h: f32, m: Mat, round: bool| {
                let p = if round { Profile::Round(w.min(l)) } else { Profile::Bevel(0.03 * s) };
                self.put(Shape::Box(w * s, l * s, 0.03 * s), [x + dx * s, y + dy * s], 0.0, false, (0.0, h * s), [0.0; 2], p, m, Op::Raise);
            };
            // Seat, side consoles, dash and its screens, then who sits there.
            b(0.0, 0.28, 0.27, 0.1, 0.42, Mat::Gun, false);
            b(0.0, 0.0, 0.26, 0.26, 0.12, Mat::Trim, false);
            for m in [-1.0, 1.0] {
                b(m * 0.42, -0.12, 0.09, 0.46, 0.16, Mat::Gun, false);
                b(m * 0.42, -0.2, 0.05, 0.1, 0.01, Mat::Screen, false);
                b(m * 0.42, 0.06, 0.05, 0.06, 0.01, Mat::Red, false);
            }
            // The coaming ahead, a shelf of black boxes behind.
            b(0.0, -1.02, 0.4, 0.22, 0.34, Mat::Trim, true);
            b(0.0, 0.72, 0.3, 0.26, 0.2, Mat::Gun, false);
            for k in [-0.18, 0.0, 0.18] {
                b(k, 0.68, 0.06, 0.16, 0.08, Mat::Trim, false);
            }
            for m in [-1.0, 1.0] {
                b(m * 0.1, 0.0, 0.018, 0.2, 0.13, Mat::Seam, false);
                b(m * 0.42, -0.42, 0.035, 0.035, 0.1, Mat::Steel, true);
            }
            b(0.0, -0.72, 0.36, 0.1, 0.26, Mat::Gun, false);
            b(-0.17, -0.7, 0.13, 0.05, 0.01, Mat::Screen, false);
            b(0.17, -0.7, 0.13, 0.05, 0.01, Mat::Screen, false);
            b(0.0, 0.06, 0.24, 0.13, 0.2, Mat::Suit, true);
            for m in [-1.0, 1.0] {
                b(m * 0.12, -0.26, 0.07, 0.24, 0.12, Mat::Suit, true);
                b(m * 0.27, -0.1, 0.055, 0.2, 0.14, Mat::Suit, true);
            }
            self.put(Shape::Circle(0.135 * s), [x, y + 0.03 * s], 0.0, false, (0.0, 0.3 * s), [0.0; 2], Profile::Round(0.135 * s), Mat::Pale, Op::Raise);
            self.put(Shape::Box(0.09 * s, 0.045 * s, 0.02 * s), [x, y - 0.06 * s], 0.0, false, (0.0, 0.02 * s), [0.0; 2], Profile::Round(0.05 * s), Mat::Lens, Op::Raise);
        }
        self.put(poly(0.0), [0.0; 2], 0.0, false, (z, z + rise), [0.0; 2], Profile::Round(e[2] * 1.05), Mat::Lens, Op::Glass);
        // The hoops stand on the glass.
        for y in hoops {
            let x = half.windows(2).find(|s| s[0][1] <= *y && s[1][1] >= *y).map_or(e[2], |s| s[0][0] + (s[1][0] - s[0][0]) * (y - s[0][1]) / (s[1][1] - s[0][1]).max(1e-4));
            self.put(Shape::Box(x, 0.026 * scale, 0.0), [0.0, *y], 0.0, false, (z - 0.2 * rise, z + rise * 1.02), [0.0; 2], Profile::Round(x * 1.02), Mat::Trim, Op::Add);
        }
        self.screws([e[2] + 0.05 * scale + g, e[0] + (e[1] - e[0]) * 0.55], [e[2] + 0.05 * scale + g, e[0] + (e[1] - e[0]) * 0.78], 5);
    }

    // Lettering.

    /// Stencilled text, `h` high, its middle at a place; the same way round on both sides.
    pub fn text(&mut self, x: f32, y: f32, h: f32, angle: f32, s: &str, mat: Mat) {
        for m in if x == 0.0 { vec![1.0] } else { vec![1.0, -1.0] } {
            let n = s.chars().count() as f32;
            self.take(x * m, y, h * n * 0.45);
            for (k, c) in s.chars().enumerate() {
                for l in glyph(c) {
                    let v: Vec<P> = l.iter().map(|p| turn([((p[0] as f32 / 4.0 * 0.62) + (k as f32 - n * 0.5) * 0.86 + 0.12) * h, (p[1] as f32 / 6.0 - 0.5) * h], angle * m)).collect();
                    self.put(Shape::Line(Arc::new(v), h * 0.075), [x * m, y], 0.0, false, (0.0, 0.0), [0.0; 2], Profile::Bevel(1.0), mat, Op::Paint);
                }
            }
        }
    }

    /// Slanted warning stripes over a box.
    pub fn hazard(&mut self, x: f32, y: f32, w: f32, l: f32) {
        self.twice(Shape::Box(w, l, 0.0), [x, y], 0.0, (0.0, 0.0), Profile::Bevel(1.0), Mat::Seam, Op::Paint);
        let along = l > w;
        let (long, short) = if along { (l, w) } else { (w, l) };
        let n = (long / short / 1.1) as i32;
        for i in 0..n.max(1) {
            let t = long * ((i as f32 + 0.5) * 2.0 / n.max(1) as f32 - 1.0);
            let q = short * 0.42;
            let v = if along { vec![[-w, t + q], [w, t - q], [w, t], [-w, t + q * 2.0]] } else { vec![[t - q, l], [t + q, -l], [t + q * 2.0, -l], [t, l]] };
            self.twice(Shape::Poly(Arc::new(v), 0.0), [x, y], 0.0, (0.0, 0.0), Profile::Bevel(1.0), Mat::Accent, Op::Paint);
        }
    }

    /// The same fittings at the size of a man, on ships whose own are large.
    pub fn dress_small(&mut self, x: (f32, f32), y: (f32, f32), n: i32) {
        let seam = std::mem::replace(&mut self.d.seam, 0.015);
        self.dress(x, y, n);
        self.d.seam = seam;
    }

    /// Small fittings of all sorts strewn over an area, few and even.
    pub fn dress(&mut self, x: (f32, f32), y: (f32, f32), n: i32) {
        let g = self.g();
        for _ in 0..n {
            let (px, py) = (self.rng.range(x.0, x.1), self.rng.range(y.0, y.1));
            let (z, s) = (self.z(px, py), g * self.rng.range(5.0, 11.0));
            let flat = [[s, 0.0], [-s, 0.0], [0.0, s * 1.4], [0.0, -s * 1.4]].iter().all(|q| (self.z(px + q[0], py + q[1]) - z).abs() < s * 0.45);
            if z < 0.0 || !flat || !self.free(px, py, s * 1.3) {
                continue;
            }
            self.take(px, py, s * 1.3);
            let p = [px, py];
            match self.rng.int(0, 7) {
                0 => self.hatch(px, py, s * 0.8, s * 1.2, Mat::Hull),
                1 => self.hatch(px, py, s * 0.7, s * 0.7, Mat::Second),
                2 => {
                    self.twice(Shape::Circle(s * 0.5), p, 0.0, (0.0, -g), Profile::Bevel(g * 0.6), Mat::Seam, Op::Raise);
                    self.twice(Shape::Circle(s * 0.42), p, 0.0, (0.0, g), Profile::Bevel(g * 0.6), Mat::Steel, Op::Raise);
                }
                3 => {
                    for i in 0..4 {
                        self.block(px, py + (i as f32 - 1.5) * g * 2.6, s * 0.7, g * 0.7, 0.0, -g * 2.0, Mat::Seam);
                    }
                }
                4 => {
                    let word = self.rng.pick(&["DANGER", "VIDE", "O2", "NE PAS MARCHER", "LEVAGE", "ACCES 4", "HT 400V", "PURGE"]);
                    self.text(px, py, g * 3.4, 0.0, word, Mat::Mark);
                }
                5 => self.block(px, py, s * 0.5, s * 0.5, g, -g * 5.0, Mat::Seam),
                6 => self.block(px, py, g * 1.2, s * 1.5, g, g * 3.0, Mat::Trim),
                _ => {
                    self.block(px, py, s * 0.55, s * 1.0, g * 2.0, g * 3.5, Mat::Trim);
                    self.block(px, py - s * 0.2, s * 0.3, s * 0.4, g, g * 1.5, Mat::Steel);
                }
            }
        }
    }
}

/// A station of a body at a place along it: inner and outer edge, crest, edges' height.
fn between(st: &[[f32; 5]], y: f32, soft: bool) -> [f32; 4] {
    let n = st.len();
    let i = st.iter().rposition(|s| s[0] <= y).unwrap_or(0).min(n - 2);
    let h = (st[i + 1][0] - st[i][0]).max(1e-5);
    let u = ((y - st[i][0]) / h).clamp(0.0, 1.0);
    let slope = |i: usize, k: usize| (st[i + 1][k] - st[i][k]) / (st[i + 1][0] - st[i][0]).max(1e-5);
    let tangent = |i: usize, k: usize| {
        if i == 0 {
            slope(0, k)
        } else if i == n - 1 {
            slope(n - 2, k)
        } else {
            let (a, b) = (slope(i - 1, k), slope(i, k));
            if a * b <= 0.0 { 0.0 } else { 2.0 * a * b / (a + b) }
        }
    };
    std::array::from_fn(|c| {
        let k = c + 1;
        let (a, b) = (st[i][k], st[i + 1][k]);
        // Heights always flow; edges only when asked.
        if !soft && k < 3 {
            return a + (b - a) * u;
        }
        let (u2, u3) = (u * u, u * u * u);
        (2.0 * u3 - 3.0 * u2 + 1.0) * a + (u3 - 2.0 * u2 + u) * h * tangent(i, k) + (3.0 * u2 - 2.0 * u3) * b + (u3 - u2) * h * tangent(i + 1, k)
    })
}

/// Strokes of a letter on a grid 4 wide and 6 high.
fn glyph(c: char) -> &'static [&'static [[u8; 2]]] {
    match c {
        'A' => &[&[[0, 6], [0, 2], [2, 0], [4, 2], [4, 6]], &[[0, 4], [4, 4]]],
        'B' => &[&[[0, 0], [0, 6], [3, 6], [4, 5], [4, 4], [3, 3], [0, 3]], &[[0, 0], [3, 0], [4, 1], [4, 2], [3, 3]]],
        'C' => &[&[[4, 0], [1, 0], [0, 1], [0, 5], [1, 6], [4, 6]]],
        'D' => &[&[[0, 0], [0, 6], [3, 6], [4, 5], [4, 1], [3, 0], [0, 0]]],
        'E' => &[&[[4, 0], [0, 0], [0, 6], [4, 6]], &[[0, 3], [3, 3]]],
        'F' => &[&[[4, 0], [0, 0], [0, 6]], &[[0, 3], [3, 3]]],
        'G' => &[&[[4, 0], [1, 0], [0, 1], [0, 5], [1, 6], [4, 6], [4, 3], [2, 3]]],
        'H' => &[&[[0, 0], [0, 6]], &[[4, 0], [4, 6]], &[[0, 3], [4, 3]]],
        'I' => &[&[[2, 0], [2, 6]]],
        'K' => &[&[[0, 0], [0, 6]], &[[4, 0], [0, 3], [4, 6]]],
        'L' => &[&[[0, 0], [0, 6], [4, 6]]],
        'M' => &[&[[0, 6], [0, 0], [2, 3], [4, 0], [4, 6]]],
        'N' => &[&[[0, 6], [0, 0], [4, 6], [4, 0]]],
        'O' | '0' => &[&[[1, 0], [3, 0], [4, 1], [4, 5], [3, 6], [1, 6], [0, 5], [0, 1], [1, 0]]],
        'P' => &[&[[0, 6], [0, 0], [3, 0], [4, 1], [4, 2], [3, 3], [0, 3]]],
        'R' => &[&[[0, 6], [0, 0], [3, 0], [4, 1], [4, 2], [3, 3], [0, 3]], &[[2, 3], [4, 6]]],
        'S' => &[&[[4, 0], [1, 0], [0, 1], [0, 2], [1, 3], [3, 3], [4, 4], [4, 5], [3, 6], [0, 6]]],
        'T' => &[&[[0, 0], [4, 0]], &[[2, 0], [2, 6]]],
        'U' => &[&[[0, 0], [0, 5], [1, 6], [3, 6], [4, 5], [4, 0]]],
        'V' => &[&[[0, 0], [2, 6], [4, 0]]],
        'X' => &[&[[0, 0], [4, 6]], &[[4, 0], [0, 6]]],
        'Z' => &[&[[0, 0], [4, 0], [0, 6], [4, 6]]],
        '1' => &[&[[1, 1], [2, 0], [2, 6]]],
        '2' => &[&[[0, 0], [3, 0], [4, 1], [4, 2], [0, 5], [0, 6], [4, 6]]],
        '3' => &[&[[0, 0], [3, 0], [4, 1], [4, 2], [3, 3], [1, 3]], &[[3, 3], [4, 4], [4, 5], [3, 6], [0, 6]]],
        '4' => &[&[[3, 6], [3, 0], [0, 4], [4, 4]]],
        '5' => &[&[[4, 0], [0, 0], [0, 3], [3, 3], [4, 4], [4, 5], [3, 6], [0, 6]]],
        '6' => &[&[[4, 0], [1, 0], [0, 1], [0, 5], [1, 6], [3, 6], [4, 5], [4, 4], [3, 3], [0, 3]]],
        '7' => &[&[[0, 0], [4, 0], [1, 6]]],
        '8' => &[&[[1, 0], [3, 0], [4, 1], [4, 2], [3, 3], [1, 3], [0, 2], [0, 1], [1, 0]], &[[1, 3], [0, 4], [0, 5], [1, 6], [3, 6], [4, 5], [4, 4], [3, 3]]],
        '9' => &[&[[4, 3], [1, 3], [0, 2], [0, 1], [1, 0], [3, 0], [4, 1], [4, 5], [3, 6], [0, 6]]],
        '-' => &[&[[1, 3], [3, 3]]],
        _ => &[],
    }
}

impl Model {
    /// A round collar.
    pub fn ring(&mut self, x: f32, y: f32, r: f32, h: f32, mat: Mat) {
        let w = r * 0.13;
        self.twice(Shape::Ring(r, r - w), [x, y], 0.0, (0.0, h), Profile::Bevel(w * 0.3), mat, Op::Raise);
        self.twice(Shape::Ring(r - w, r - w - self.g() * 1.5), [x, y], 0.0, (0.0, -self.g() * 1.5), Profile::Bevel(self.g()), Mat::Seam, Op::Raise);
    }

    /// A free-standing hoop, mirrored: centre, radius, half width.
    pub fn arc(&mut self, c: P, r: f32, w: f32, z: f32, mat: Mat) {
        self.twice(Shape::Ring(r + w, r - w), c, 0.0, (z * 0.6, z + w * 0.7), Profile::Round(w), mat, Op::Add);
    }
}
