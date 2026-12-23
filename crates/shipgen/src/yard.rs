//! The yard: turns the silhouettes of `fleet`, drawn on a grid 8 long, into parts in metres.
//! Volumes are plated along their own lines; equipment differs from army to army.

use crate::kit::*;
use crate::rng::Rng;
use crate::{Army, Class};

/// Which sides a volume is on.
#[derive(Clone, Copy, PartialEq)]
enum On {
    Keel,
    Both,
    One(f32),
}

/// Where the paint puts its colour.
#[derive(Clone, Copy, PartialEq)]
pub enum Livery {
    Plain,
    /// Two lines along the back.
    Lines,
    /// A dark nose and a band aft.
    Nose,
    /// The outer edge of the wings and pods.
    Edges,
    /// A band across.
    Band,
}

pub struct Yard {
    pub d: Design,
    /// One step of the grid: an eighth of the length.
    pub b: f32,
    /// Size of the plates.
    pub u: f32,
    pub pose: Pose,
    pub livery: Livery,
    /// Places taken by equipment: x, y, radius.
    pub taken: Vec<[f32; 3]>,
    /// Smooth, glossy hulls rather than faceted ones.
    pub sleek: bool,
    /// Nothing is raised over what is higher than this.
    pub cap: f32,
    /// How the grid is bent: widths, a swell along the ship, a shift of its middle.
    pub bend: [f32; 4],
    /// Cockpit and turrets against those of the smallest class of their kind; 0: none.
    pub cabin: f32,
    pub arms: f32,
    /// Volumes laid so far: each has its own random stream.
    pub count: u64,
}

impl Yard {
    fn army(&self) -> Army {
        self.d.spec.army
    }

    /// A point of the grid, in metres.
    fn at(&self, x: f32, y: f32) -> P {
        let [wide, swell, phase, shift] = self.bend;
        let x = x * wide * (1.0 + swell * (y * 0.9 + phase).sin());
        let y = y + shift * (y / 8.0 * std::f32::consts::PI).sin();
        [x * self.b, (y - 4.0) * self.b]
    }

    pub fn c(&mut self, st: &[[f32; 2]], z: (f32, f32), mat: Mat) {
        let st: Vec<[f32; 3]> = st.iter().map(|s| [s[0], 0.0, s[1]]).collect();
        self.volume(On::Keel, &st, z, mat);
    }

    pub fn s(&mut self, st: &[[f32; 3]], z: (f32, f32), mat: Mat) {
        self.volume(On::Both, st, z, mat);
    }

    pub fn one(&mut self, side: f32, st: &[[f32; 3]], z: (f32, f32), mat: Mat) {
        self.volume(On::One(side), st, z, mat);
    }

    fn volume(&mut self, on: On, st: &[[f32; 3]], z: (f32, f32), mat: Mat) {
        let (b, u) = (self.b, self.u);
        self.count += 1;
        let mut r = Rng::new(self.d.spec.seed as u64 ^ self.count << 32, "volume");
        let curvy = matches!(self.army(), Army::Sylve | Army::Essaim) && st.len() > 4;
        let st = if curvy { curve(st) } else { st.to_vec() };
        // y, inner and outer edge, in metres.
        let v: Vec<[f32; 3]> = st.iter().map(|s| [self.at(0.0, s[0])[1], self.at(s[1], s[0])[0], self.at(s[2], s[0])[0]]).collect();
        let half = |f: f32| v.iter().map(move |s| [s[1] + (s[2] - s[1]) * f, s[0]]);
        let whole: Vec<P> = if on == On::Keel { both(&half(1.0).collect::<Vec<_>>()) } else { half(0.0).chain(half(1.0).rev()).collect() };
        let wide = v.iter().map(|s| s[2] - s[1]).fold(0.0, f32::max);
        let w = if on == On::Keel { wide } else { wide * 0.5 };
        let (z0, z1) = (z.0 * b, z.1 * b);
        let profile = if self.sleek { Profile::Round((w * 0.95).min(b * 0.6)) } else { Profile::Facet((w * 0.2).min(b * 0.14), 0.5, (w * 0.55).min(b * 0.5)) };
        let under = if mat == Mat::Dark { Mat::Dark } else { Mat::Dark };
        for m in sides(on) {
            let poly = if m < 0.0 { mirror(&whole) } else { whole.clone() };
            self.add(Shape::Poly(poly, 0.0), [0.0, 0.0], (z0, z1), profile, under);
        }
        if mat == Mat::Dark {
            return;
        }
        self.cap = z1 + u * 0.7;
        let (top, end) = (v[0][0], v[v.len() - 1][0]);
        let edge = |y: f32| -> [f32; 2] {
            let i = v.iter().rposition(|s| s[0] <= y).unwrap_or(0).min(v.len() - 2);
            let (p, q) = (v[i], v[i + 1]);
            let t = ((y - p[0]) / (q[0] - p[0]).max(1e-5)).clamp(0.0, 1.0);
            [p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t]
        };
        // One long edge of a plate: at a share of the width, between two heights.
        let line = |f: f32, y0: f32, y1: f32| -> Vec<P> {
            let mid = v.iter().map(|s| s[0]).filter(|y| *y > y0 + 1e-3 && *y < y1 - 1e-3);
            std::iter::once(y0).chain(mid).chain(std::iter::once(y1)).map(|y| { let e = edge(y); [e[0] + (e[1] - e[0]) * f, y] }).collect()
        };
        // Armour laid over the first skin of the broad volumes.
        if !self.sleek && w > u * 1.8 && r.chance(0.8) {
            let (f0, f1) = if on == On::Keel { (0.0, r.range(0.42, 0.7)) } else { (r.range(0.12, 0.25), r.range(0.72, 0.88)) };
            let (y0, y1) = (top + (end - top) * r.range(0.12, 0.3), end - (end - top) * r.range(0.1, 0.3));
            let cut = (y1 - y0) * 0.08;
            let mut p = line(f1, y0 + cut, y1 - cut);
            let q = line(f1 * 0.7, y0, y1);
            p.insert(0, q[0]);
            p.push(q[q.len() - 1]);
            let p = if on == On::Keel { both(&p) } else { p.into_iter().chain(line(f0, y0, y1).into_iter().rev()).collect() };
            for m in sides(on) {
                let p = if m < 0.0 { mirror(&p) } else { p.clone() };
                self.on(Shape::Poly(p, 0.0), [0.0, 0.0], u * 0.2, u * 0.16, Mat::Dark);
            }
        }
        // Columns of plates, side by side.
        let n = ((wide / (u * if self.sleek { 2.6 } else { 1.35 })).round() as usize).clamp(1, 5);
        let shares: Vec<f32> = (0..n).map(|_| r.range(0.6, 1.4)).collect();
        let total: f32 = shares.iter().sum();
        let mut cols = vec![0.0];
        for s in &shares {
            cols.push(cols[cols.len() - 1] + s / total);
        }
        // A channel open on the machinery between two of them.
        let channel = if n > 1 && !self.sleek && r.chance(0.65) { r.int(1, n as i32 - 1) as usize } else { 0 };
        let groove = (u * 0.1 / wide.max(1e-3)).min(0.06);
        // Seams across: at the corners of the outline, and in between.
        let mut rows = vec![top];
        let mut corners: Vec<f32> = if curvy { vec![] } else { v.iter().map(|s| s[0]).collect() };
        corners.push(end);
        for y in corners {
            let last = rows[rows.len() - 1];
            if y - last < u * 0.5 && y < end {
                continue;
            }
            let k = ((y - last) / (u * if self.sleek { 3.2 } else { 1.5 })).round().max(1.0) as i32;
            for i in 1..=k {
                rows.push(last + (y - last) * i as f32 / k as f32);
            }
        }
        let slant = match self.army() {
            Army::Union => 0.35,
            Army::Essaim => 0.9,
            Army::Sylve => 0.3,
            _ => 0.0,
        } * if on == On::Keel { 1.0 } else { r.pick(&[1.0, -1.0, 0.0]) };
        let gap = u * if self.sleek { 0.009 } else { 0.014 };
        for j in 0..n {
            let (mut f0, mut f1) = (cols[j], cols[j + 1]);
            if channel > 0 && j == channel {
                f0 += groove;
            }
            if channel > 0 && j + 1 == channel {
                f1 -= groove;
            }
            let mut i = 0;
            while i + 1 < rows.len() {
                let run = r.pick(&[1, 1, 2, 2, 3]);
                let k = (i + run).min(rows.len() - 1);
                let (y0, y1) = (rows[i], rows[k]);
                i = k;
                let tilt = |y: f32, f: f32| if y <= top || y >= end { y } else { (y + slant * f * wide * 0.6).clamp(top, end) };
                let right = line(f1, tilt(y0, f1), tilt(y1, f1).max(tilt(y0, f1) + 1e-3));
                let middle = on == On::Keel && j == 0;
                let cell: Vec<P> = if middle {
                    let mut p = right;
                    if slant != 0.0 {
                        p.insert(0, [0.0, tilt(y0, 0.0)]);
                        p.push([0.0, tilt(y1, 0.0)]);
                    }
                    both(&p)
                } else {
                    let left = line(f0, tilt(y0, f0), tilt(y1, f0).max(tilt(y0, f0) + 1e-3));
                    left.into_iter().chain(right.into_iter().rev()).collect()
                };
                if area(&cell) < u * u * 0.02 {
                    continue;
                }
                let own = r.f();
                if !self.sleek && own < 0.012 {
                    continue;
                }
                let yg = (y0 + y1) * 0.5 / b + 4.0;
                let odd = own > 0.965;
                let coat = self.coat(mat, on, j, n, yg);
                let coat = if odd && coat == mat { if mat == Mat::Trim { Mat::Hull } else { Mat::Trim } } else { coat };
                let h = u * if self.sleek { 0.03 } else { r.range(0.04, 0.075) };
                let bevel = u * if self.sleek { 0.02 } else { 0.03 };
                let twin = if middle { vec![1.0] } else if on == On::Keel { vec![1.0, -1.0] } else { sides(on) };
                // On the larger plates, a second one set in, or a service panel.
                let large = area(&cell) > u * u * 0.9;
                let (inner, panel) = (large && !self.sleek && r.chance(0.34), large && !self.sleek && r.chance(0.5));
                let tone = if r.chance(0.3) { Mat::Trim } else { coat };
                let at = {
                    let y = y0 + (y1 - y0) * r.range(0.3, 0.7);
                    let e = edge(y);
                    [if middle { 0.0 } else { e[0] + (e[1] - e[0]) * (f0 + f1) * 0.5 }, y]
                };
                let (a, c, kind) = (u * r.range(0.1, 0.2), u * r.range(0.1, 0.32), r.int(0, 3));
                for m in twin {
                    let p = if m < 0.0 { mirror(&cell) } else { cell.clone() };
                    self.on(Shape::Poly(p.clone(), gap), [0.0, 0.0], h, bevel, coat);
                    if inner {
                        self.on(Shape::Poly(p, u * 0.15), [0.0, 0.0], u * 0.03, u * 0.025, tone);
                    }
                    if panel {
                        let q = [at[0] * m, at[1]];
                        self.on(Shape::Box(a, c, a * 0.2), q, -u * 0.035, u * 0.02, if kind == 0 { Mat::Dark } else { Mat::Trim });
                        self.on(Shape::Box(a * 0.86, c * 0.9, a * 0.14), q, u * 0.03, u * 0.015, if kind == 1 { Mat::Gun } else { coat });
                        if kind >= 2 {
                            for k in 0..3 {
                                self.paint(Shape::Box(a * 0.5, u * 0.009, 0.0), [q[0], q[1] + c + u * (0.06 + 0.035 * k as f32)], 0.0, Mat::Mark);
                            }
                        }
                    }
                }
            }
        }
        self.cap = f32::MAX;
    }

    /// The paint of a plate, after the ship's livery.
    fn coat(&self, mat: Mat, on: On, col: usize, cols: usize, y: f32) -> Mat {
        let painted = matches!(mat, Mat::Hull | Mat::Upper);
        match self.livery {
            Livery::Lines if painted && on == On::Keel && col == 1 && (1.4..6.4).contains(&y) => Mat::Accent,
            Livery::Nose if painted && y < 0.75 => Mat::Trim,
            Livery::Nose if painted && (5.7..6.2).contains(&y) => Mat::Accent,
            Livery::Edges if painted && on != On::Keel && col + 1 == cols && cols > 1 => Mat::Accent,
            Livery::Band if painted && (2.7..3.25).contains(&y) => Mat::Accent,
            _ => mat,
        }
    }

    /// `f` at a place of the grid, and at its reflection when it is off the keel.
    fn twice(&mut self, x: f32, y: f32, mut f: impl FnMut(&mut Yard, P)) {
        let p = self.at(x, y);
        f(self, p);
        if x > 0.0 {
            f(self, [-p[0], p[1]]);
        }
    }

    /// An engine ending at `y`, `r` in half width.
    pub fn eng(&mut self, x: f32, y: f32, r: f32) {
        let r = r * self.b;
        let army = self.army();
        self.twice(x, y, |s, [x, y]| {
            let z = r * 1.15;
            let strip = |s: &mut Yard, w: f32, y: f32| s.add(Shape::Box(w, r * 0.045, 0.0), [x, y], (0.0, z * 1.04), Profile::Bevel(r * 0.03), Mat::Glow);
            let tail;
            match army {
                Army::Union => {
                    // A flat vectored nozzle: two jaws between cheeks.
                    let jaw = vec![[x - r, y - r], [x + r, y - r], [x + r * 0.94, y + r * 0.2], [x + r * 0.78, y + r * 0.62], [x - r * 0.78, y + r * 0.62], [x - r * 0.94, y + r * 0.2]];
                    s.add(Shape::Poly(jaw, 0.0), [0.0, 0.0], (0.0, z), Profile::Bevel(r * 0.3), Mat::Heat);
                    for k in -2..=2 {
                        s.on(Shape::Box(r * 0.018, r * 0.28, 0.0), [x + k as f32 * r * 0.3, y + r * 0.34], -r * 0.06, r * 0.01, Mat::Dark);
                    }
                    s.on(Shape::Box(r * 0.95, r * 0.05, 0.0), [x, y + r * 0.1], r * 0.07, r * 0.03, Mat::Gun);
                    for m in [-1.0, 1.0] {
                        s.add(Shape::Box(r * 0.1, r * 0.55, r * 0.06), [x + m * r * 0.98, y + r * 0.1], (0.0, z * 1.1), Profile::Bevel(r * 0.05), Mat::Trim);
                    }
                    tail = y + r * 0.62;
                    strip(s, r * 0.68, tail);
                }
                Army::Empire => {
                    // A slot between two long walls.
                    s.add(Shape::Box(r * 0.86, r * 0.8, 0.0), [x, y - r * 0.4], (0.0, z * 0.8), Profile::Bevel(r * 0.1), Mat::Gun);
                    for k in 0..3 {
                        s.on(Shape::Box(r * 0.7, r * 0.04, 0.0), [x, y + r * (0.08 + 0.1 * k as f32)], -r * 0.12, r * 0.02, Mat::Glow);
                    }
                    for m in [-1.0, 1.0] {
                        s.add(Shape::Box(r * 0.15, r * 1.0, r * 0.05), [x + m * r * 0.95, y], (0.0, z * 1.15), Profile::Bevel(r * 0.06), Mat::Trim);
                    }
                    tail = y + r * 0.42;
                    strip(s, r * 0.76, tail);
                }
                Army::Sylve => {
                    let lip = |k: f32, e: f32| Shape::Poly((0..24).map(|i| (i as f32 * std::f32::consts::TAU / 24.0).sin_cos()).map(|(a, c)| [x + r * k * a, y - r * 0.4 + r * e * c]).collect(), 0.0);
                    s.add(lip(0.95, 0.8), [0.0, 0.0], (0.0, z), Profile::Round(r), Mat::Heat);
                    s.add(lip(0.84, 0.86), [0.0, 0.0], (0.0, z * 0.9), Profile::Round(r), Mat::Gun);
                    tail = y + r * 0.42;
                    strip(s, r * 0.4, tail);
                }
                Army::Essaim => {
                    s.add(Shape::Circle(r * 0.7), [x, y - r * 0.2], (0.0, z * 0.8), Profile::Round(r * 0.7), Mat::Gun);
                    tail = y + r * 0.42;
                    strip(s, r * 0.5, tail);
                    for m in [-1.0, 1.0] {
                        let petal = vec![[x + m * r * 0.3, y - r], [x + m * r * 1.05, y - r * 0.8], [x + m * r * 0.95, y + r * 0.4], [x + m * r * 0.55, y + r * 1.2], [x + m * r * 0.62, y + r * 0.1]];
                        s.add(Shape::Poly(petal, 0.0), [0.0, 0.0], (0.0, z * 1.2), Profile::Bevel(r * 0.25), Mat::Trim);
                    }
                }
                _ => {
                    // A bell, its hoops and petals.
                    let tight = if army == Army::Consortium { 0.82 } else { 0.7 };
                    let bell = vec![[x - r * 0.96, y - r], [x + r * 0.96, y - r], [x + r, y], [x + r * tight, y + r * 0.95], [x - r * tight, y + r * 0.95], [x - r, y]];
                    s.add(Shape::Poly(bell, 0.0), [0.0, 0.0], (0.0, z), Profile::Round(r), Mat::Heat);
                    for (k, w) in [(-0.3, 1.05), (0.05, 1.06), (0.42, 0.95), (0.78, tight + 0.07)] {
                        s.add(Shape::Box(r * w, r * 0.05, 0.0), [x, y + r * k], (0.0, z * 1.07), Profile::Round(r * w), if k == 0.05 { Mat::Trim } else { Mat::Gun });
                    }
                    for k in -2..=2 {
                        s.on(Shape::Box(r * 0.02, r * 0.3, 0.0), [x + k as f32 * r * 0.3, y + r * 0.6], -r * 0.05, r * 0.01, Mat::Dark);
                    }
                    tail = y + r * 0.95;
                    strip(s, r * tight * 0.86, tail);
                }
            }
            s.d.plumes.push(Plume { x, y: tail, r: r * 0.66, len: s.pose.thrust * r * 9.0 });
        });
    }

    /// A strut across the ship, between two half widths; right through from the keel.
    pub fn bar(&mut self, y: f32, a: f32, c: f32, w: f32) {
        self.strut(y, if a == 0.0 { -c } else { a }, c, w);
        if a > 0.0 {
            self.strut(y, -c, -a, w);
        }
    }

    pub fn beam(&mut self, side: f32, y: f32, a: f32, c: f32, w: f32) {
        self.strut(y, (a * side).min(c * side), (a * side).max(c * side), w);
    }

    fn strut(&mut self, y: f32, a: f32, c: f32, w: f32) {
        let (p, q) = (self.at(a, y), self.at(c, y));
        self.span(p[1], p[0], q[0], w * self.b);
    }

    fn span(&mut self, y: f32, x0: f32, x1: f32, w: f32) {
        let (b, p) = (self.b, [0.0, y]);
        let (x, l) = ((x0 + x1) * 0.5, (x1 - x0) * 0.5);
        let z = b * 0.2 + w * 0.5;
        self.add(Shape::Box(l, w, 0.0), [x, p[1]], (0.0, z), Profile::Bevel(w * 0.35), Mat::Trim);
        // Its ducts.
        if w > b * 0.07 {
            self.cap = z + 0.01 * b;
            self.on(Shape::Box(l, w * 0.36, 0.0), [x, p[1]], -w * 0.3, w * 0.1, Mat::Dark);
            for k in [-0.18, 0.12] {
                self.put(Shape::Box(l, w * 0.09, 0.0), [x, p[1] + k * w], 0.0, (0.0, w * 0.2), Profile::Round(w * 0.09), Mat::Gun, Op::Raise);
            }
            self.cap = f32::MAX;
        }
    }

    /// The separate pieces the ship is in, seen from above: for each, its cells on a grid of
    /// `STEP` (columns from the keel, rows from the nose). Edges that barely touch do not count.
    pub fn pieces(&self) -> Vec<Vec<(i32, i32)>> {
        let step = self.b * STEP;
        let mut solid = std::collections::HashSet::new();
        for p in self.d.parts.iter().filter(|p| p.op == Op::Add) {
            let e = p.bounds();
            for j in (e[1] / step).floor() as i32..=(e[3] / step).ceil() as i32 {
                for i in (e[0] / step).floor() as i32..=(e[2] / step).ceil() as i32 {
                    if p.depth([i as f32 * step, j as f32 * step]) > step * 0.7 {
                        solid.insert((i, j));
                    }
                }
            }
        }
        let mut order: Vec<_> = solid.iter().copied().collect();
        order.sort();
        let mut out = Vec::new();
        for start in order {
            if !solid.remove(&start) {
                continue;
            }
            let (mut piece, mut k) = (vec![start], 0);
            while k < piece.len() {
                let (i, j) = piece[k];
                k += 1;
                for n in [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)] {
                    if solid.remove(&n) {
                        piece.push(n);
                    }
                }
            }
            out.push(piece);
        }
        out.sort_by_key(|p| std::cmp::Reverse(p.len()));
        out
    }

    /// Ties to the ship what floats beside it, with struts under both.
    pub fn tie(&mut self) {
        for _ in 0..12 {
            let pieces = self.pieces();
            // Barrels are too thin to be sure of: they hold to their guns.
            let span = |v: &mut dyn Iterator<Item = i32>| v.fold((i32::MAX, i32::MIN), |s, c| (s.0.min(c), s.1.max(c)));
            let broad = |p: &&Vec<(i32, i32)>| {
                let (x, y) = (span(&mut p.iter().map(|c| c.0)), span(&mut p.iter().map(|c| c.1)));
                x.1 - x.0 >= 8 || y.1 - y.0 >= 50
            };
            let Some(loose) = pieces.iter().skip(1).find(broad) else { return };
            let main = &pieces[0];
            let mut across: std::collections::HashMap<i32, Vec<i32>> = Default::default();
            for &(i, j) in main {
                across.entry(j).or_default().push(i);
            }
            for v in across.values_mut() {
                v.sort();
            }
            // The nearest places on a same row, ahead and aft of the middle.
            let mut rows: std::collections::BTreeMap<i32, (i32, i32)> = Default::default();
            for &(i, j) in loose {
                let near = across.get(&j).and_then(|v| {
                    let k = v.partition_point(|c| *c < i);
                    v[k.saturating_sub(1)..(k + 1).min(v.len())].iter().copied().min_by_key(|c| (c - i).abs())
                });
                if let Some(c) = near {
                    let best = rows.entry(j).or_insert((i, c));
                    if (c - i).abs() < (best.1 - best.0).abs() {
                        *best = (i, c);
                    }
                }
            }
            let step = self.b * STEP;
            let list: Vec<(i32, (i32, i32))> = rows.into_iter().collect();
            if list.is_empty() {
                // Nothing beside it: a boom along the ship.
                let near = loose.iter().step_by(1 + loose.len() / 300).flat_map(|a| main.iter().step_by(1 + main.len() / 4000).map(move |c| (a, c))).min_by_key(|(a, c)| (a.0 - c.0).pow(2) + (a.1 - c.1).pow(2));
                let Some((a, c)) = near else { return };
                let (p, q) = ([a.0 as f32 * step, a.1 as f32 * step], [c.0 as f32 * step, c.1 as f32 * step]);
                let (dx, dy) = (q[0] - p[0], q[1] - p[1]);
                let w = self.b * 0.07;
                self.put(Shape::Box(w, dx.hypot(dy) * 0.5 + w * 2.0, 0.0), [(p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5], (-dx).atan2(dy), (0.0, self.b * 0.2), Profile::Bevel(w * 0.4), Mat::Trim, Op::Add);
                continue;
            }
            let long = list.len() as f32 * step;
            let at: &[f32] = if long > self.b * 1.2 { &[0.28, 0.72] } else { &[0.5] };
            for f in at {
                let (j, (i, c)) = list[((list.len() - 1) as f32 * f) as usize];
                let (a, c) = (i.min(c) as f32 * step, i.max(c) as f32 * step);
                let w = (long * 0.12).clamp(self.b * 0.05, self.b * 0.17);
                self.span(j as f32 * step, a - self.b * 0.1, c + self.b * 0.1, w);
            }
        }
    }

    /// A line of light in its housing.
    pub fn lit(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let b = self.b;
        self.twice(x, y, |s, p| {
            let (w, l) = (w * b, l * b);
            let z = s.z(p).max(b * 0.12);
            let edge = w.min(l) * 1.2;
            s.add(Shape::Box(w + edge, l + edge, edge * 0.5), p, (0.0, z + edge * 0.5), Profile::Bevel(edge * 0.5), Mat::Gun);
            s.add(Shape::Box(w * 0.6, l, 0.0), p, (0.0, z + edge * 0.7), Profile::Bevel(w * 0.3), Mat::Glow);
        });
    }

    /// The cockpit: glass of each army's own cut, in a frame.
    pub fn cab(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let k = self.cabin * self.b;
        if k == 0.0 {
            return;
        }
        let ([x, y], w, l) = (self.at(x, y), w * k, l * k);
        let z = self.z([x, y]).max(0.0);
        let q: &[P] = match self.army() {
            Army::Union => &[[0.0, -1.0], [0.34, -0.94], [0.8, -0.4], [1.0, 0.15], [0.86, 0.75], [0.5, 1.0], [0.0, 1.0]],
            Army::Empire => &[[0.0, -0.7], [0.55, -1.0], [1.0, -0.6], [1.0, 0.45], [0.55, 1.0], [0.0, 0.7]],
            Army::Forges => &[[0.0, -1.0], [0.85, -1.0], [1.0, -0.8], [1.0, 0.8], [0.8, 1.0], [0.0, 1.0]],
            Army::Sylve => &[[0.0, -1.0], [0.28, -0.93], [0.6, -0.68], [0.88, -0.28], [1.0, 0.14], [0.9, 0.52], [0.6, 0.84], [0.25, 0.98], [0.0, 1.0]],
            Army::Essaim => &[[0.0, -1.0], [0.3, -0.5], [0.8, 0.1], [1.0, 0.6], [0.4, 0.75], [0.0, 1.0]],
            Army::Consortium => &[[0.0, -1.0], [0.6, -0.95], [0.95, -0.5], [1.0, 0.35], [0.8, 0.9], [0.0, 1.0]],
        };
        let v = |e: f32| both(&q.iter().map(|p| [p[0] * (w + e), p[1] * (l + e)]).collect::<Vec<_>>());
        let frame = w.min(l) * 0.17;
        self.add(Shape::Poly(v(frame), 0.0), [x, y], (z * 0.6, z + w * 0.2), Profile::Bevel(frame * 0.8), Mat::Trim);
        self.add(Shape::Poly(v(0.0), 0.0), [x, y], (z * 0.7, z + w * 0.72), Profile::Round(w * 1.05), Mat::Glass);
        let rib = (w.min(l) * 0.045).max(self.u * 0.012);
        let hoop = |s: &mut Yard, dx: f32, dy: f32, a: f32, c: f32| s.put(Shape::Box(a, c, 0.0), [x + dx, y + dy], 0.0, (0.0, rib), Profile::Bevel(rib * 0.6), Mat::Trim, Op::Raise);
        match self.army() {
            Army::Sylve => hoop(self, 0.0, l * 0.36, w * 0.88, rib),
            Army::Essaim => hoop(self, 0.0, l * 0.3, rib, l * 0.7),
            Army::Forges | Army::Consortium => {
                for k in [-0.36, 0.36] {
                    hoop(self, w * k, 0.0, rib, l * 0.92);
                }
                hoop(self, 0.0, -l * 0.1, w * 0.95, rib);
            }
            _ => {
                hoop(self, 0.0, -l * 0.36, w * 0.76, rib);
                hoop(self, 0.0, l * 0.3, w * 0.94, rib);
            }
        }
        for t in [-0.7, 0.0, 0.7] {
            self.taken.push([x, y + l * t, w * 1.25]);
        }
    }

    /// The bridge of a large ship: storeys set back, windows all along their brows, masts.
    pub fn bridge(&mut self, x: f32, y: f32, w: f32) {
        let ([x, y], w) = (self.at(x, y), w * self.b * 0.8);
        let sleek = self.sleek;
        let mut z = self.z([x, y]).max(0.0);
        let q: &[P] = match self.army() {
            Army::Union => &[[0.0, -1.2], [0.5, -1.2], [0.9, -0.7], [1.0, 0.7], [0.6, 1.2], [0.0, 1.2]],
            Army::Empire => &[[0.0, -1.5], [0.42, -1.5], [0.5, -1.3], [0.5, -0.3], [1.0, -0.2], [1.0, 0.2], [0.5, 0.3], [0.5, 1.3], [0.0, 1.3]],
            Army::Sylve => &[[0.0, -1.6], [0.36, -1.35], [0.66, -0.7], [0.78, 0.1], [0.62, 0.9], [0.3, 1.4], [0.0, 1.6]],
            Army::Essaim => &[[0.0, -1.8], [0.3, -0.8], [0.8, 0.0], [1.0, 1.0], [0.4, 0.8], [0.0, 1.4]],
            _ => &[[0.0, -1.0], [0.8, -1.0], [1.0, -0.8], [1.0, 0.8], [0.8, 1.0], [0.0, 1.0]],
        };
        let mut k = 1.0;
        let mut back = 0.0;
        for i in 0..3 {
            let shape = |e: f32| Shape::Poly(both(&q.iter().map(|p| [p[0] * w * k * e, (p[1] * k * e + back) * w]).collect::<Vec<_>>()), 0.0);
            let h = w * 0.2;
            // A dark band of windows under each brow.
            self.add(shape(1.0), [x, y], (z - h, z + h * 0.62), Profile::Bevel(w * 0.05), if i == 0 { Mat::Dark } else { Mat::Glass });
            self.add(shape(0.9), [x, y], (z - h, z + h), if sleek { Profile::Round(w * 0.5 * k) } else { Profile::Bevel(w * 0.08) }, if i == 1 { Mat::Hull } else { Mat::Upper });
            z += h;
            k *= 0.66;
            back += 0.16;
        }
        if !sleek {
            for (dx, dy, l) in [(-0.3, 0.55, 0.5), (0.34, 0.5, 0.36)] {
                self.add(Shape::Box(w * 0.018, w * l, 0.0), [x + dx * w, y + dy * w], (z - w * 0.5, z + w * 0.25), Profile::Bevel(w * 0.01), Mat::Gun);
            }
            self.on(Shape::Circle(w * 0.13), [x, y + w * 0.34], w * 0.1, w * 0.07, Mat::Trim);
        }
        self.taken.push([x, y, w * 1.3]);
    }

    /// A mouth for the engines, its vanes inside.
    pub fn intake(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let (w, l) = (w * self.b, l * self.b);
        self.twice(x, y, |s, p| {
            s.on(Shape::Box(w * 1.1, l * 1.1, w * 0.25), p, w * 0.1, w * 0.08, Mat::Trim);
            s.on(Shape::Box(w, l, w * 0.2), p, -w * 0.5, w * 0.08, Mat::Gun);
            for k in -3..=3 {
                s.on(Shape::Box(w * 0.02, l * 0.94, 0.0), [p[0] + k as f32 * w * 0.25, p[1]], w * 0.3, w * 0.01, Mat::Trim);
            }
            s.taken.push([p[0], p[1], w.max(l)]);
        });
    }

    /// The same, half hidden in the skin.
    pub fn scoop(&mut self, x: f32, y: f32, w: f32) {
        let w = w * self.b;
        self.twice(x, y, |s, [x, y]| {
            s.on(Shape::Poly(vec![[x - w, y - w * 0.3], [x, y - w * 0.7], [x + w, y - w * 0.3], [x + w * 0.7, y + w * 1.4], [x - w * 0.7, y + w * 1.4]], 0.0), [0.0, 0.0], -w * 0.45, w * 0.5, Mat::Gun);
            s.taken.push([x, y, w * 1.4]);
        });
    }

    /// A flat exhaust sunk in the hull.
    pub fn slot(&mut self, x: f32, y: f32, w: f32) {
        let w = w * self.b;
        self.twice(x, y, |s, p| {
            s.on(Shape::Box(w * 1.12, w * 0.6, w * 0.1), p, -w * 0.3, w * 0.12, Mat::Heat);
            s.on(Shape::Box(w * 0.96, w * 0.05, 0.0), [p[0], p[1] - w * 0.46], 0.0, w * 0.01, Mat::Glow);
            for k in -1..=1 {
                s.on(Shape::Box(w * 1.0, w * 0.03, 0.0), [p[0], p[1] + w * (0.1 + 0.2 * k as f32)], w * 0.1, w * 0.01, Mat::Gun);
            }
            s.taken.push([p[0], p[1], w * 1.2]);
        });
    }

    /// Louvres.
    pub fn vent(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let (w, l) = (w * self.b, l * self.b);
        self.twice(x, y, |s, p| {
            s.on(Shape::Box(w, l, w * 0.15), p, -w * 0.16, w * 0.06, Mat::Gun);
            for k in 0..7 {
                s.on(Shape::Box(w * 0.92, l * 0.045, 0.0), [p[0], p[1] + l * (k as f32 / 3.5 - 0.86)], w * 0.13, w * 0.03, Mat::Heat);
            }
            s.taken.push([p[0], p[1], w.max(l)]);
        });
    }

    /// A hold open to the sky, its frames.
    pub fn cage(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let ([x, y], w, l) = (self.at(x, y), w * self.b, l * self.b);
        let deep = w * 0.45;
        self.on(Shape::Box(w * 1.08, l + w * 0.08, w * 0.12), [x, y], w * 0.05, w * 0.05, Mat::Trim);
        self.on(Shape::Box(w, l, w * 0.08), [x, y], -deep, w * 0.05, Mat::Dark);
        for k in [-0.5, 0.1, 0.45] {
            self.put(Shape::Box(w * 0.07, l * 0.98, 0.0), [x + k * w, y], 0.0, (0.0, deep * 0.5), Profile::Round(w * 0.07), Mat::Gun, Op::Raise);
        }
        for k in 0..4 {
            self.on(Shape::Box(w, w * 0.035, 0.0), [x, y + l * (k as f32 * 0.5 - 0.75)], deep * 0.75, w * 0.02, Mat::Trim);
        }
        self.taken.push([x, y, w.max(l)]);
    }

    /// A pressure tank and its straps.
    pub fn tank(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let ([x, y], w, l) = (self.at(x, y), w * self.b, l * self.b);
        let z = self.z([x, y]).max(0.0) * 0.6;
        let caps: Vec<P> = (0..28).map(|i| (i as f32 * std::f32::consts::TAU / 28.0).sin_cos()).map(|(s, c)| [w * s.signum() * s.abs().powf(0.6), l * c.signum() * c.abs().powf(0.6)]).collect();
        self.add(Shape::Poly(caps, 0.0), [x, y], (z, z + w * 1.1), Profile::Round(w), Mat::Hull);
        for k in [-0.84f32, -0.42, 0.0, 0.42, 0.84] {
            self.add(Shape::Box(w * if k.abs() > 0.8 { 0.72 } else { 1.02 }, w * 0.045, 0.0), [x, y + l * k], (z, z + w * 1.16), Profile::Round(w * 1.02), Mat::Trim);
        }
        self.on(Shape::Box(w * 0.16, w * 0.16, w * 0.04), [x, y], w * 0.08, w * 0.05, Mat::Trim);
        self.taken.push([x, y, w.max(l)]);
        self.d.cargo += 2;
    }

    /// A module locked in its cradle.
    pub fn module(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let ([x, y], w, l) = (self.at(x, y), w * self.b, l * self.b);
        let z = self.z([x, y]).max(0.0);
        self.add(Shape::Box(w, l, w * 0.18), [x, y], (z * 0.5, z + w * 0.42), Profile::Bevel(w * 0.16), Mat::Accent);
        for k in [-0.72, 0.0, 0.72] {
            self.add(Shape::Box(w * 1.06, w * 0.07, w * 0.02), [x, y + l * k], (z * 0.5, z + w * 0.5), Profile::Bevel(w * 0.12), Mat::Trim);
        }
        for m in [-1.0, 1.0] {
            self.on(Shape::Box(w * 0.26, l * 0.2, w * 0.04), [x + m * w * 0.42, y - l * 0.36], -w * 0.05, w * 0.03, Mat::Hull);
            self.on(Shape::Box(w * 0.26, l * 0.2, w * 0.04), [x + m * w * 0.42, y + l * 0.36], w * 0.05, w * 0.03, Mat::Hull);
        }
        self.taken.push([x, y, w.max(l)]);
        self.d.cargo += 4;
    }

    /// A gun fixed ahead, on small ships.
    pub fn gun(&mut self, x: f32, y: f32, w: f32, l: f32) {
        if self.d.spec.class == Class::Frigate {
            return;
        }
        let (b, w, l) = (self.b, w * self.b, l * self.b);
        self.twice(x, y, |s, [x, y]| {
            // Only where there is something to hold it.
            if [0.0, 0.25, 0.45].iter().all(|k| s.z([x, y + l * k]) < 0.0) {
                return;
            }
            let z = s.z([x, y]).max(b * 0.1);
            s.add(Shape::Box(w * 0.3, l * 0.5, 0.0), [x, y - l * 0.5], (z - w, z + w * 0.3), Profile::Round(w * 0.3), Mat::Gun);
            s.add(Shape::Box(w * 0.46, l * 0.12, 0.0), [x, y - l * 0.32], (z - w, z + w * 0.45), Profile::Round(w * 0.46), Mat::Trim);
            s.add(Shape::Box(w * 0.44, l * 0.06, w * 0.1), [x, y - l * 0.95], (z - w, z + w * 0.4), Profile::Round(w * 0.44), Mat::Dark);
            s.add(Shape::Box(w * 0.85, l * 0.3, w * 0.4), [x, y + l * 0.1], (z - w, z + w * 0.7), Profile::Bevel(w * 0.4), Mat::Gun);
            s.d.guns += 1;
        });
    }

    /// A turret, those of the stern looking back.
    pub fn tur(&mut self, x: f32, y: f32, s: f32) {
        let s = s * self.b * self.arms;
        if s == 0.0 {
            return;
        }
        let rest = if y > 4.6 { std::f32::consts::PI } else { 0.0 };
        self.twice(x, y, |yard, p| yard.turret(p[0], p[1], s, if p[0] < 0.0 { -rest } else { rest }));
    }

    pub fn pod(&mut self, x: f32, y: f32, s: f32) {
        self.tur(x, y, s);
    }

    /// Doors of missile tubes over an area.
    pub fn cells(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let (w, l) = (w * self.b, l * self.b);
        let s = (self.u * 0.24).min(w * 0.3);
        let (nx, ny) = (((w / s) as i32).max(2), ((l / s) as i32).max(2));
        self.twice(x, y, |yard, [x, y]| {
            if yard.z([x, y]) < 0.0 {
                return;
            }
            yard.on(Shape::Box(w + s * 0.5, l + s * 0.5, s * 0.6), [x, y], s * 0.2, s * 0.2, Mat::Trim);
            for i in 0..nx {
                for j in 0..ny {
                    let p = [x + w * ((i as f32 + 0.5) * 2.0 / nx as f32 - 1.0), y + l * ((j as f32 + 0.5) * 2.0 / ny as f32 - 1.0)];
                    yard.on(Shape::Box(s * 0.86, s * 0.86, s * 0.12), p, -s * 0.2, s * 0.06, Mat::Gun);
                    yard.on(Shape::Box(s * 0.7, s * 0.7, s * 0.1), p, s * 0.22, s * 0.06, Mat::Hull);
                }
            }
            yard.taken.push([x, y, w.max(l) * 1.1]);
            yard.d.cells += (nx * ny) as u32;
        });
    }

    /// A hangar open in the hull, on both sides when off the keel.
    pub fn bay(&mut self, x: f32, y: f32, w: f32, l: f32) {
        self.twice(x, y, |s, p| s.pit(p, w * s.b, l * s.b));
    }

    pub fn bay1(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let p = self.at(x, y);
        self.pit(p, w * self.b, l * self.b);
    }

    fn pit(&mut self, [x, y]: P, a: f32, l: f32) {
        if self.z([x, y]) < 0.0 {
            return;
        }
        let deep = a * 0.7;
        self.on(Shape::Box(a * 1.14, l + a * 0.14, a * 0.25), [x, y], self.u * 0.12, self.u * 0.08, Mat::Trim);
        self.on(Shape::Box(a, l, a * 0.15), [x, y], -deep, self.u * 0.04, Mat::Gun);
        let z = self.z([x, y]).max(0.0);
        let n = ((l / a * 3.0) as i32).max(3);
        for k in 0..n {
            let v = y + l * ((k as f32 + 0.5) / n as f32 * 2.0 - 1.0);
            for m in [-1.0, 1.0] {
                self.on(Shape::Box(a * 0.02, l * 0.3 / n as f32, 0.0), [x + m * a * 0.88, v], 0.01, 0.01, Mat::Lamp);
            }
        }
        let craft = ((l / a / 0.95) as i32).max(1);
        for k in 0..craft {
            let v = y + l * ((k as f32 + 0.5) / craft as f32 * 2.0 - 1.0);
            self.craft(x, v, z, a * 0.62, 0.0);
        }
        for k in -3..=3 {
            self.taken.push([x, y + l * k as f32 / 3.0, a * 1.2]);
        }
    }

    /// A flight deck, on both sides when off the keel.
    pub fn deck(&mut self, x: f32, y: f32, w: f32, l: f32) {
        self.twice(x, y, |s, p| s.strip(p, w * s.b, l * s.b));
    }

    pub fn deck1(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let p = self.at(x, y);
        self.strip(p, w * self.b, l * self.b);
    }

    fn strip(&mut self, [x, y]: P, a: f32, l: f32) {
        let u = self.u;
        self.cap = self.b * 0.55;
        self.on(Shape::Box(a * 1.05, l + a * 0.05, a * 0.1), [x, y], u * 0.1, u * 0.1, Mat::Hull);
        self.on(Shape::Box(a, l, a * 0.08), [x, y], -u * 0.22, u * 0.05, Mat::Gun);
        self.cap = f32::MAX;
        // A lane to one side, its dashes and edge lights; craft parked along the other.
        let lane = x - a * 0.3;
        for m in [-1.0, 1.0] {
            self.paint(Shape::Box(a * 0.008, l * 0.94, 0.0), [lane + m * a * 0.42, y], 0.0, Mat::Mark);
        }
        let n = (l / a * 5.0) as i32;
        for k in 0..n {
            let v = y + l * 0.94 * ((k as f32 + 0.5) / n as f32 * 2.0 - 1.0);
            self.paint(Shape::Box(a * 0.012, l * 0.4 / n as f32, 0.0), [lane, v], 0.0, Mat::Mark);
            for m in [-1.0, 1.0] {
                self.on(Shape::Circle(a * 0.014), [lane + m * a * 0.5, v], 0.01, 0.01, Mat::Lamp);
            }
        }
        for m in [-1.0, 1.0] {
            for k in -3..=3 {
                self.paint(Shape::Box(a * 0.022, a * 0.13, 0.0), [lane + k as f32 * a * 0.11, y + m * l * 0.84], 0.0, Mat::Accent);
            }
        }
        let s = a * 0.21;
        let mut r = Rng::new(self.d.spec.seed as u64 ^ (x > 0.0) as u64, "parking");
        let mut v = y - l * 0.9;
        while v < y + l * 0.92 {
            let p = [x + a * 0.62, v];
            let z = self.z(p);
            if z >= 0.0 && r.chance(0.82) {
                self.craft(p[0], p[1], z, s, -0.7);
            }
            v += s * 2.05;
        }
        for k in -6..=6 {
            self.taken.push([x, y + l * k as f32 / 6.0, a]);
        }
    }

    /// Containers between two places, `w` in half width, stacked unevenly.
    pub fn load(&mut self, y0: f32, y1: f32, w: f32, r: &mut Rng) {
        let floor = self.b * 0.1;
        let (p, q) = (self.at(w, y0), self.at(w, y1));
        let w = p[0].min(q[0]);
        self.add(Shape::Box(w, (q[1] - p[1]) * 0.5, 0.0), [0.0, (p[1] + q[1]) * 0.5], (0.0, floor), Profile::Bevel(0.01), Mat::Dark);
        self.boxes(-w, w, p[1], q[1], r);
    }

    /// The same, hung on both sides of a keel, `a` to `c` from it.
    pub fn rack(&mut self, y0: f32, y1: f32, a: f32, c: f32, r: &mut Rng) {
        let (p, q) = (self.at(a, y0), self.at(c, y1));
        self.add(Shape::Box(p[0], (q[1] - p[1]) * 0.5 + self.b * 0.3, 0.0), [0.0, (p[1] + q[1]) * 0.5], (0.0, self.b * 0.42), Profile::Bevel(p[0] * 0.3), Mat::Trim);
        self.boxes(p[0], q[0], p[1], q[1], r);
        self.boxes(-q[0], -p[0], p[1], q[1], r);
    }

    fn boxes(&mut self, x0: f32, x1: f32, y0: f32, y1: f32, r: &mut Rng) {
        let b = self.b;
        let n = ((x1 - x0) / (b * 0.3)).round().max(1.0);
        let m = ((y1 - y0) / (b * 0.72)).round().max(1.0);
        let (a, l) = ((x1 - x0) / n * 0.5, (y1 - y0) / m * 0.5);
        for j in 0..m as i32 {
            // Whole rows of a kind, a few strays.
            let kind = r.pick(&[Mat::CargoA, Mat::CargoB, Mat::CargoC, Mat::CargoB]);
            let v = y0 + l * (2.0 * j as f32 + 1.0);
            self.add(Shape::Box((x1 - x0) * 0.5, b * 0.03, 0.0), [(x0 + x1) * 0.5, v - l], (0.0, b * 0.32), Profile::Bevel(b * 0.015), Mat::Trim);
            for i in 0..n as i32 {
                if r.chance(0.1) {
                    continue;
                }
                let p = [x0 + a * (2.0 * i as f32 + 1.0), v];
                let mat = if r.chance(0.2) { r.pick(&[Mat::CargoA, Mat::CargoB, Mat::CargoC, Mat::Hull]) } else { kind };
                let z = b * r.pick(&[0.28, 0.42, 0.42, 0.56]);
                self.add(Shape::Box(a * 0.94, l * 0.92, a * 0.05), p, (0.0, z), Profile::Bevel(a * 0.05), mat);
                for k in -3..=3 {
                    self.on(Shape::Box(a * 0.84, l * 0.012, 0.0), [p[0], v + k as f32 * l * 0.25], -a * 0.05, a * 0.01, mat);
                }
                self.d.cargo += 1;
            }
            self.taken.push([(x0 + x1) * 0.5, v, (x1 - x0) * 0.5]);
        }
    }

    /// A band of black glass along the back.
    pub fn sash(&mut self, y0: f32, y1: f32, w: f32) {
        let half: Vec<P> = (0..=20).map(|i| i as f32 / 20.0).map(|t| self.at(w * (t * std::f32::consts::PI).sin().max(0.0).powf(0.55), y0 + (y1 - y0) * t)).collect();
        self.on(Shape::Poly(both(&half), 0.0), [0.0, 0.0], self.b * 0.02, self.b * 0.04, Mat::Trim);
    }

    /// Long windows along a flank.
    pub fn ports(&mut self, x: f32, y0: f32, y1: f32) {
        let b = self.b;
        for i in 0..14 {
            let t = (i as f32 + 0.5) / 14.0;
            self.twice(x, y0 + (y1 - y0) * t, |s, p| s.on(Shape::Box(b * 0.011, b * (y1 - y0) * 0.028, b * 0.005), p, -b * 0.012, b * 0.004, if i % 4 == 1 { Mat::Lamp } else { Mat::Glass }));
        }
    }

    /// Ridges down the back, a dim light between some.
    pub fn ribs(&mut self, y0: f32, y1: f32, w: f32) {
        let b = self.b;
        let n = ((y1 - y0) / 0.3) as i32;
        for i in 0..n {
            let t = i as f32 / n as f32;
            let w = w * (0.55 + 0.45 * (t * std::f32::consts::PI).sin());
            let ([_, y], v) = (self.at(0.0, y0 + (y1 - y0) * t), self.at(w, 4.0)[0]);
            let ridge = vec![[0.0, y - b * 0.05], [v, y + b * 0.12], [v * 0.96, y + b * 0.19], [0.0, y + b * 0.05]];
            self.on(Shape::Poly(both(&ridge), 0.0), [0.0, 0.0], b * 0.07, b * 0.035, Mat::Trim);
            if i % 3 == 1 {
                for m in [-1.0, 1.0] {
                    let slit = vec![[m * v * 0.25, y + b * 0.105], [m * v * 0.8, y + b * 0.195], [m * v * 0.8, y + b * 0.215], [m * v * 0.25, y + b * 0.125]];
                    self.on(Shape::Poly(slit, 0.0), [0.0, 0.0], 0.0, b * 0.01, Mat::Glow);
                }
            }
        }
        self.taken.push([self.at(0.0, 0.0)[0], self.at(0.0, (y0 + y1) * 0.5)[1], w * b]);
    }

    #[allow(clippy::too_many_arguments)]
    pub fn put(&mut self, shape: Shape, p: P, angle: f32, z: (f32, f32), profile: Profile, mat: Mat, op: Op) {
        self.d.parts.push(Part { shape, x: p[0], y: p[1], angle, z0: z.0, z1: z.1, profile, mat, op, cap: self.cap });
    }

    pub fn add(&mut self, shape: Shape, p: P, z: (f32, f32), profile: Profile, mat: Mat) {
        self.put(shape, p, 0.0, z, profile, mat, Op::Add);
    }

    /// Something `h` high on what is there.
    pub fn on(&mut self, shape: Shape, p: P, h: f32, bevel: f32, mat: Mat) {
        self.put(shape, p, 0.0, (0.0, h), Profile::Bevel(bevel), mat, Op::Raise);
    }

    pub fn paint(&mut self, shape: Shape, p: P, angle: f32, mat: Mat) {
        self.put(shape, p, angle, (0.0, 0.0), Profile::Bevel(1.0), mat, Op::Paint);
    }

    /// Height of the ship so far at a point; negative beside it.
    pub fn z(&self, p: P) -> f32 {
        self.d.parts.iter().filter(|q| q.op != Op::Paint).fold(-1.0, |z, q| q.lay(z, p).unwrap_or(z))
    }

    pub fn free(&self, p: P, r: f32) -> bool {
        self.taken.iter().all(|t| (p[0] - t[0]).hypot(p[1] - t[1]) > r + t[2])
    }

    /// A turret of `s` half width; `rest`: where it looks at rest.
    pub fn turret(&mut self, x: f32, y: f32, s: f32, rest: f32) {
        let z = self.z([x, y]);
        if z < 0.0 {
            return;
        }
        // All come round to the engaged side.
        let aim = self.pose.aim.to_radians();
        let a = if rest.cos() < 0.0 { rest - aim } else { rest + aim };
        let f = |p: P| {
            let q = turn(p, a);
            [x + q[0], y + q[1]]
        };
        let h = s * 0.7;
        self.add(Shape::Circle(s * 1.18), [x, y], (z - s, z + s * 0.16), Profile::Bevel(s * 0.12), Mat::Trim);
        self.add(Shape::Circle(s * 1.0), [x, y], (z - s, z + s * 0.22), Profile::Bevel(s * 0.06), Mat::Dark);
        for u in [-0.3, 0.3] {
            self.put(Shape::Box(s * 0.075, s * 1.0, 0.0), f([u * s, -s * 1.35]), a, (z, z + h * 0.72), Profile::Round(s * 0.075), Mat::Gun, Op::Add);
            self.put(Shape::Box(s * 0.13, s * 0.42, s * 0.03), f([u * s, -s * 0.85]), a, (z, z + h * 0.86), Profile::Bevel(s * 0.06), Mat::Trim, Op::Add);
        }
        let body = vec![[-0.42 * s, -0.7 * s], [0.42 * s, -0.7 * s], [0.74 * s, -0.2 * s], [0.66 * s, 0.62 * s], [0.34 * s, 0.86 * s], [-0.34 * s, 0.86 * s], [-0.66 * s, 0.62 * s], [-0.74 * s, -0.2 * s]];
        self.put(Shape::Poly(body, 0.0), [x, y], a, (z, z + h), Profile::Facet(s * 0.1, 0.55, s * 0.3), Mat::Upper, Op::Add);
        self.put(Shape::Box(s * 0.13, s * 0.3, 0.0), f([0.0, s * 0.22]), a, (0.0, -s * 0.1), Profile::Bevel(s * 0.04), Mat::Dark, Op::Raise);
        self.put(Shape::Circle(s * 0.1), f([s * 0.3, -s * 0.18]), 0.0, (0.0, s * 0.1), Profile::Round(s * 0.1), Mat::Glass, Op::Raise);
        self.taken.push([x, y, s * 1.35]);
        self.d.turrets += 1;
    }

    /// Steering jets: a recess and its vanes.
    pub fn jets(&mut self, x: f32, y: f32, s: f32) {
        if self.z([x, y]) < 0.0 || !self.free([x, y], s) {
            return;
        }
        self.on(Shape::Box(s, s * 0.72, s * 0.2), [x, y], s * 0.12, s * 0.12, Mat::Trim);
        self.on(Shape::Box(s * 0.78, s * 0.5, s * 0.1), [x, y], -s * 0.34, s * 0.06, Mat::Gun);
        for k in -1..=1 {
            self.on(Shape::Box(s * 0.74, s * 0.05, 0.0), [x, y + k as f32 * s * 0.26], s * 0.2, s * 0.03, Mat::Heat);
        }
        self.taken.push([x, y, s]);
    }

    /// Small equipment, alike on both sides, following the hull.
    pub fn fittings(&mut self, amount: i32, t: (f32, f32), wide: f32, r: &mut Rng) {
        let u = self.u * 0.34;
        for _ in 0..amount {
            let y = (r.range(t.0, t.1) * 8.0 - 4.0) * self.b;
            let x = r.range(0.0, wide) * self.b;
            let (a, b) = (u * r.range(0.2, 0.8), u * r.range(0.25, 1.4));
            let x = if x < a * 1.3 { 0.0 } else { x };
            if !self.free([x, y], a.max(b)) || !self.free([-x, y], a.max(b)) || self.z([x, y]) < 0.0 {
                continue;
            }
            let kind = r.int(0, 8);
            let h = u * r.range(0.12, 0.4);
            for m in if x == 0.0 { vec![1.0] } else { vec![1.0, -1.0] } {
                let p = [x * m, y];
                // Some hulls are not alike on both sides.
                if self.z(p) < 0.0 {
                    continue;
                }
                match kind {
                    0 | 1 => {
                        self.on(Shape::Box(a, b, a * 0.35), p, h, a * 0.3, Mat::Upper);
                        self.on(Shape::Box(a * 0.5, b * 0.6, a * 0.1), p, h * 0.3, a * 0.1, Mat::Trim);
                    }
                    2 | 3 => {
                        // A grille.
                        self.on(Shape::Box(a, b, a * 0.15), p, -h * 0.5, a * 0.1, Mat::Gun);
                        let n = (b / a * 3.0).clamp(3.0, 8.0) as i32;
                        for k in 0..n {
                            let v = (k as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                            self.on(Shape::Box(a * 0.9, b * 0.22 / n as f32, 0.0), [p[0], y + v * b * 0.9], h * 0.5, a * 0.03, Mat::Trim);
                        }
                    }
                    4 => {
                        for k in [-0.5, 0.0, 0.5] {
                            self.put(Shape::Box(a * 0.13, b * 1.5, 0.0), [p[0] + k * a, y], 0.0, (0.0, a * 0.24), Profile::Round(a * 0.13), Mat::Gun, Op::Raise);
                        }
                    }
                    5 => self.on(Shape::Box(a * 0.6, a * 0.6, a * 0.18), p, -h * 0.6, a * 0.08, Mat::Dark),
                    6 => {
                        self.on(Shape::Circle(a * 0.6), p, h * 0.3, a * 0.08, Mat::Trim);
                        self.put(Shape::Circle(a * 0.42), p, 0.0, (0.0, h * 0.7), Profile::Round(a * 0.42), Mat::Upper, Op::Raise);
                    }
                    7 => {
                        // An aerial.
                        self.on(Shape::Box(a * 0.05, b, 0.0), p, h * 2.0, a * 0.03, Mat::Gun);
                        self.on(Shape::Box(a * 0.25, a * 0.05, 0.0), p, h * 2.0, a * 0.03, Mat::Gun);
                    }
                    _ => {
                        for k in 0..3 {
                            self.paint(Shape::Box(a * 0.4, a * 0.04, 0.0), [p[0], y + k as f32 * a * 0.16], 0.0, Mat::Mark);
                        }
                    }
                }
            }
            self.taken.push([x, y, a.max(b * 0.8)]);
            self.taken.push([-x, y, a.max(b * 0.8)]);
        }
    }

    /// A small craft at rest.
    pub fn craft(&mut self, x: f32, y: f32, z: f32, s: f32, a: f32) {
        let mut part = |v: &[P], h: f32, p: Profile, m: Mat| self.put(Shape::Poly(both(v), 0.0), [x, y], a, (z, z + s * h), p, m, Op::Add);
        part(&[[0.0, -s * 0.1], [s * 0.3, s * 0.05], [s * 0.8, s * 0.5], [s * 0.78, s * 0.72], [s * 0.25, s * 0.62], [0.0, s * 0.6]], 0.16, Profile::Bevel(s * 0.12), Mat::Hull);
        part(&[[0.0, -s], [s * 0.09, -s * 0.9], [s * 0.2, -s * 0.2], [s * 0.26, s * 0.4], [s * 0.18, s * 0.9], [0.0, s * 0.85]], 0.34, Profile::Bevel(s * 0.16), Mat::Upper);
        part(&[[0.0, -s * 0.6], [s * 0.08, -s * 0.4], [s * 0.07, -s * 0.1], [0.0, 0.0]], 0.42, Profile::Bevel(s * 0.06), Mat::Glass);
        self.d.craft += 1;
    }

    /// The ship's number, `s` metres high.
    pub fn number(&mut self, x: f32, y: f32, s: f32, n: u32, angle: f32, mat: Mat) {
        const FONT: [[u8; 5]; 10] = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 7, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 1, 1], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
        let c = s / 5.0;
        for (k, d) in format!("{n:02}").bytes().enumerate() {
            let glyph = FONT[(d - b'0') as usize];
            for (j, bits) in glyph.iter().enumerate() {
                for i in 0..3 {
                    if bits >> (2 - i) & 1 == 1 {
                        let q = turn([(k as f32 * 4.0 + i as f32 - 3.0) * c, (j as f32 - 2.0) * c], angle);
                        self.paint(Shape::Box(c * 0.51, c * 0.51, 0.0), [x + q[0], y + q[1]], angle, mat);
                    }
                }
            }
        }
    }
}

/// Fineness of the grid pieces are looked for on, against `b`.
const STEP: f32 = 0.02;

fn sides(on: On) -> Vec<f32> {
    match on {
        On::Keel => vec![1.0],
        On::Both => vec![1.0, -1.0],
        On::One(m) => vec![m],
    }
}

/// Stations of a volume joined by monotone curves rather than straight lines.
fn curve(st: &[[f32; 3]]) -> Vec<[f32; 3]> {
    let n = st.len();
    let slope = |i: usize, k: usize| (st[i + 1][k] - st[i][k]) / (st[i + 1][0] - st[i][0]).max(1e-4);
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
    let mut out = Vec::new();
    for i in 0..n - 1 {
        let h = st[i + 1][0] - st[i][0];
        for j in 0..7 {
            let u = j as f32 / 7.0;
            let (u2, u3) = (u * u, u * u * u);
            let f = |k: usize| (2.0 * u3 - 3.0 * u2 + 1.0) * st[i][k] + (u3 - 2.0 * u2 + u) * h * tangent(i, k) + (3.0 * u2 - 2.0 * u3) * st[i + 1][k] + (u3 - u2) * h * tangent(i + 1, k);
            out.push([st[i][0] + h * u, f(1), f(2)]);
        }
    }
    out.push(st[n - 1]);
    out
}
