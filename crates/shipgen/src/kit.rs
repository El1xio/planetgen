//! The parts ships are made of, and the yard that lays them: positions in metres, nose up
//! (towards -y), heights above the lowest point of the ship.

use crate::Spec;
use crate::rng::Rng;

pub type P = [f32; 2];

#[derive(Clone, Debug)]
pub enum Shape {
    Circle(f32),
    /// Half sizes, and how much the corners are cut.
    Box(f32, f32, f32),
    /// Points, and how far inside its edge the part really starts.
    Poly(Vec<P>, f32),
}

/// How the height rises from the edge inwards.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Profile {
    Bevel(f32),
    Round(f32),
    /// Up to a share of the height over a first distance, the rest over a second one: the
    /// slopes of an armoured hull.
    Facet(f32, f32, f32),
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Op {
    /// From one height to another, where it is above what is there.
    Add,
    /// Follows what is there, that much higher (or lower), and only over it.
    Raise,
    /// Only the material.
    Paint,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Mat {
    Hull,
    Upper,
    Trim,
    Accent,
    Mark,
    /// Machinery left open.
    Dark,
    Gun,
    /// Metal blued by the heat.
    Heat,
    Glass,
    Glow,
    Lamp,
    CargoA,
    CargoB,
    CargoC,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tex {
    /// Painted armour: fine seams, chips on the edges.
    Paint,
    /// Pipes and boxes, with a height of their own.
    Mech,
    /// The same, lived in: lit windows.
    City,
    Plain,
}

pub struct Material {
    pub color: [f32; 3],
    pub metal: f32,
    pub rough: f32,
    pub emit: f32,
    pub tex: Tex,
}

pub struct Part {
    pub shape: Shape,
    pub x: f32,
    pub y: f32,
    /// Clockwise, radians.
    pub angle: f32,
    pub z0: f32,
    pub z1: f32,
    pub profile: Profile,
    pub mat: Mat,
    pub op: Op,
}

pub struct Plume {
    pub x: f32,
    pub y: f32,
    pub r: f32,
    pub len: f32,
}

/// What can change without the ship being another one.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Pose {
    /// Turrets turned from their rest, degrees, to starboard.
    pub aim: f32,
    /// Engine power, 0 to 1.
    pub thrust: f32,
    /// Dirt and worn paint, 0 to 1.
    pub wear: f32,
}

impl Default for Pose {
    fn default() -> Self {
        Pose { aim: 0.0, thrust: 0.5, wear: 0.45 }
    }
}

pub struct Design {
    pub spec: Spec,
    pub name: String,
    pub parts: Vec<Part>,
    pub plumes: Vec<Plume>,
    pub mats: Vec<Material>,
    pub glow: [f32; 3],
    pub wear: f32,
    pub length: f32,
    /// Half width of the fuselage, wings left out.
    pub beam: f32,
    /// Size of the armour plates.
    pub plate: f32,
    pub turrets: u32,
    pub guns: u32,
    pub cells: u32,
    pub craft: u32,
    pub crew: u32,
    /// Cargo, in containers.
    pub cargo: u32,
}

pub fn turn(p: P, a: f32) -> P {
    let (s, c) = a.sin_cos();
    [p[0] * c - p[1] * s, p[0] * s + p[1] * c]
}

fn poly_depth(v: &[P], x: f32, y: f32) -> f32 {
    let (mut best, mut inside) = (f32::MAX, false);
    let mut a = v[v.len() - 1];
    for &b in v {
        let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
        let (wx, wy) = (x - a[0], y - a[1]);
        let t = ((wx * ex + wy * ey) / (ex * ex + ey * ey).max(1e-9)).clamp(0.0, 1.0);
        let (dx, dy) = (wx - ex * t, wy - ey * t);
        best = best.min(dx * dx + dy * dy);
        if (a[1] > y) != (b[1] > y) && x < ex * (y - a[1]) / ey + a[0] {
            inside = !inside;
        }
        a = b;
    }
    if inside { best.sqrt() } else { -1.0 }
}

impl Part {
    /// A point of the ship in the part's own axes.
    pub fn local(&self, p: P) -> P {
        let q = [p[0] - self.x, p[1] - self.y];
        if self.angle == 0.0 { q } else { turn(q, -self.angle) }
    }

    /// Distance inside the edge; negative or zero outside.
    pub fn depth(&self, p: P) -> f32 {
        let [x, y] = self.local(p);
        match &self.shape {
            Shape::Circle(r) => r - (x * x + y * y).sqrt(),
            Shape::Box(a, b, cut) => {
                let (dx, dy) = (a - x.abs(), b - y.abs());
                dx.min(dy).min((dx + dy - cut) * std::f32::consts::FRAC_1_SQRT_2)
            }
            Shape::Poly(v, inset) => poly_depth(v, x, y) - inset,
        }
    }

    /// The height at a point where there was `z` (negative: nothing), if this part changes it.
    pub fn lay(&self, z: f32, p: P) -> Option<f32> {
        if self.op != Op::Add && z < 0.0 {
            return None;
        }
        let depth = self.depth(p);
        if depth <= 0.0 {
            return None;
        }
        let f = match self.profile {
            Profile::Bevel(b) => (depth / b.max(1e-4)).min(1.0),
            Profile::Round(b) => {
                let t = 1.0 - (depth / b.max(1e-4)).min(1.0);
                (1.0 - t * t).sqrt()
            }
            Profile::Facet(a, share, b) => {
                if depth < a {
                    share * depth / a
                } else {
                    share + (1.0 - share) * ((depth - a) / b).min(1.0)
                }
            }
        };
        let h = self.z0 + (self.z1 - self.z0) * f;
        match self.op {
            Op::Add => (h > z).then_some(h),
            Op::Raise => Some((z + h).max(0.0)),
            Op::Paint => Some(z),
        }
    }

    pub fn outline(&self) -> Vec<P> {
        let own: Vec<P> = match &self.shape {
            Shape::Circle(r) => (0..24).map(|i| turn([*r, 0.0], i as f32 * std::f32::consts::TAU / 24.0)).collect(),
            Shape::Box(a, b, c) => {
                let c = c.min(*a).min(*b);
                vec![[-a + c, -b], [a - c, -b], [*a, -b + c], [*a, b - c], [a - c, *b], [-a + c, *b], [-a, b - c], [-a, -b + c]]
            }
            Shape::Poly(v, _) => v.clone(),
        };
        own.into_iter().map(|p| turn(p, self.angle)).map(|p| [p[0] + self.x, p[1] + self.y]).collect()
    }

    pub fn bounds(&self) -> [f32; 4] {
        self.outline().iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])])
    }
}

impl Design {
    /// Everything drawn, engine trails included, with a margin; centred on the keel.
    pub fn bounds(&self) -> [f32; 4] {
        let mut b = self.solid();
        for p in &self.plumes {
            b[3] = b[3].max(p.y + p.len);
        }
        let m = self.length * 0.02;
        let side = b[2].max(-b[0]) + m;
        [-side, b[1] - m, side, b[3] + m]
    }

    /// The ship alone.
    pub fn solid(&self) -> [f32; 4] {
        let all = self.parts.iter().filter(|p| p.op == Op::Add).map(|p| p.bounds());
        all.fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, q| [b[0].min(q[0]), b[1].min(q[1]), b[2].max(q[2]), b[3].max(q[3])])
    }
}

/// Half an outline (x from the keel, y) closed by its reflection.
pub fn both(half: &[P]) -> Vec<P> {
    half.iter().copied().chain(half.iter().rev().filter(|p| p[0] > 1e-4).map(|p| [-p[0], p[1]])).collect()
}

pub fn mirror(v: &[P]) -> Vec<P> {
    v.iter().map(|p| [-p[0], p[1]]).collect()
}

/// What is left of a polygon on the side `n` points to, past the line at `d` along it.
pub fn clip(v: &[P], n: P, d: f32) -> Vec<P> {
    let side = |p: P| p[0] * n[0] + p[1] * n[1] - d;
    let mut out = Vec::with_capacity(v.len() + 2);
    for i in 0..v.len() {
        let (a, b) = (v[i], v[(i + 1) % v.len()]);
        let (sa, sb) = (side(a), side(b));
        if sa >= 0.0 {
            out.push(a);
        }
        if (sa > 0.0 && sb < 0.0) || (sa < 0.0 && sb > 0.0) {
            let t = sa / (sa - sb);
            out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
        }
    }
    out
}

pub fn extent(v: &[P]) -> [f32; 4] {
    v.iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])])
}

pub fn area(v: &[P]) -> f32 {
    (0..v.len()).map(|i| (v[i], v[(i + 1) % v.len()])).map(|(a, b)| a[0] * b[1] - b[0] * a[1]).sum::<f32>().abs() * 0.5
}

/// A smooth curve through points, `n` steps between two of them.
pub fn smooth(pts: &[P], n: usize) -> Vec<P> {
    let at = |i: i32| pts[i.clamp(0, pts.len() as i32 - 1) as usize];
    let mut out = Vec::new();
    for i in 0..pts.len() as i32 - 1 {
        let (a, b, c, d) = (at(i - 1), at(i), at(i + 1), at(i + 2));
        for k in 0..n {
            let t = k as f32 / n as f32;
            let f = |j: usize| 0.5 * (2.0 * b[j] + (c[j] - a[j]) * t + (2.0 * a[j] - 5.0 * b[j] + 4.0 * c[j] - d[j]) * t * t + (3.0 * b[j] - a[j] - 3.0 * c[j] + d[j]) * t * t * t);
            out.push([f(0).max(0.0), f(1)]);
        }
    }
    out.push(pts[pts.len() - 1]);
    out
}

pub struct Yard {
    pub d: Design,
    /// Half the length and half the width of the fuselage.
    pub l: f32,
    pub b: f32,
    /// Size of the plates, and of the small equipment.
    pub u: f32,
    pub pose: Pose,
    /// Places taken by equipment: x, y, radius.
    pub taken: Vec<[f32; 3]>,
    /// Smooth, glossy hulls rather than faceted ones.
    pub sleek: bool,
}

impl Yard {
    #[allow(clippy::too_many_arguments)]
    pub fn put(&mut self, shape: Shape, p: P, angle: f32, z: (f32, f32), profile: Profile, mat: Mat, op: Op) {
        self.d.parts.push(Part { shape, x: p[0], y: p[1], angle, z0: z.0, z1: z.1, profile, mat, op });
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

    pub fn y(&self, t: f32) -> f32 {
        (t * 2.0 - 1.0) * self.l
    }

    /// Half an outline from (half width in beams, place along the ship) pairs.
    pub fn half(&self, v: &[(f32, f32)]) -> Vec<P> {
        v.iter().map(|&(x, t)| [x * self.b, self.y(t)]).collect()
    }

    /// Height of the ship so far at a point; negative beside it.
    pub fn z(&self, p: P) -> f32 {
        self.d.parts.iter().filter(|q| q.op != Op::Paint).fold(-1.0, |z, q| q.lay(z, p).unwrap_or(z))
    }

    pub fn free(&self, p: P, r: f32) -> bool {
        self.taken.iter().all(|t| (p[0] - t[0]).hypot(p[1] - t[1]) > r + t[2])
    }

    /// A volume of the ship: machinery under armour plates. `half` is one side, from the nose
    /// to the stern; `size` that of the plates, against the usual.
    pub fn hull(&mut self, half: &[P], z: (f32, f32), size: f32, mat: Mat, r: &mut Rng) {
        let whole = both(half);
        let e = extent(&whole);
        let w = e[2];
        self.form(whole.clone(), z, w);
        // A row of plates down the middle, the rest alike on both sides.
        let c = (w * r.range(0.16, 0.3)).min(self.u * 1.3);
        let mid = clip(&clip(&whole, [1.0, 0.0], -c), [-1.0, 0.0], -c);
        let mut y = e[1];
        while y < e[3] {
            let next = y + self.u * size * r.range(0.8, 2.6);
            let cell = clip(&clip(&mid, [0.0, 1.0], y), [0.0, -1.0], -next.min(e[3]));
            self.plate(cell, mat, false, r);
            y = next;
        }
        let side = clip(&whole, [1.0, 0.0], c);
        self.cut(side, self.u * size, mat, true, 0, r);
    }

    /// The bare volume.
    pub fn form(&mut self, v: Vec<P>, z: (f32, f32), w: f32) {
        let profile = if self.sleek { Profile::Round(w * 0.95) } else { Profile::Facet(w * 0.16, 0.5, w * 0.55) };
        self.add(Shape::Poly(v, 0.0), [0.0, 0.0], z, profile, Mat::Dark);
    }

    /// Plates over an area on one side, and its reflection if `twin`.
    pub fn cut(&mut self, v: Vec<P>, size: f32, mat: Mat, twin: bool, depth: u32, r: &mut Rng) {
        if v.len() < 3 {
            return;
        }
        let e = extent(&v);
        let (w, h) = (e[2] - e[0], e[3] - e[1]);
        let goal = size * r.range(0.8, 1.9);
        if (w < goal && h < goal * 1.7) || depth > 11 {
            self.plate(v, mat, twin, r);
            return;
        }
        // Across or along; often askew, as the plates follow the shape.
        let along = w > h * 0.62;
        let skew = if self.sleek { r.range(-0.12, 0.12) } else { if r.chance(0.16) { r.pick(&[0.22, -0.22, 0.5, -0.5]) } else { 0.0 } };
        let n: P = if along { [1.0, skew * 0.5] } else { [skew, 1.0] };
        let f = r.range(0.34, 0.66);
        let p = [e[0] + w * if along { f } else { 0.5 }, e[1] + h * if along { 0.5 } else { f }];
        let d = p[0] * n[0] + p[1] * n[1];
        self.cut(clip(&v, n, d), size, mat, twin, depth + 1, r);
        self.cut(clip(&v, [-n[0], -n[1]], -d), size, mat, twin, depth + 1, r);
    }

    fn plate(&mut self, v: Vec<P>, mat: Mat, twin: bool, r: &mut Rng) {
        let gap = self.u * if self.sleek { 0.009 } else { 0.013 };
        if v.len() < 3 || area(&v) < self.u * self.u * 0.03 {
            return;
        }
        let k = r.f();
        // A few are missing, open on the machinery; a few are of another make.
        let large = self.d.spec.class.capital();
        if !self.sleek && k < if large { 0.018 } else { 0.03 } {
            return;
        }
        let mat = if k > 0.988 { Mat::Accent } else if k > if self.sleek { 0.98 } else { 0.945 } { Mat::Trim } else { mat };
        let h = self.u * if self.sleek { 0.035 } else { r.range(0.03, 0.09) };
        let bevel = self.u * if self.sleek { 0.02 } else { r.range(0.015, 0.05) };
        if twin {
            self.on(Shape::Poly(mirror(&v), gap), [0.0, 0.0], h, bevel, mat);
        }
        self.on(Shape::Poly(v.clone(), gap), [0.0, 0.0], h, bevel, mat);
        // A second, smaller plate on some of the large ones.
        if !self.sleek && k > 0.3 && k < 0.42 {
            let inset = self.u * 0.17;
            if twin {
                self.on(Shape::Poly(mirror(&v), inset), [0.0, 0.0], h * 0.6, bevel, mat);
            }
            self.on(Shape::Poly(v, inset), [0.0, 0.0], h * 0.6, bevel, mat);
        }
    }

    /// An engine bell seen from above, its throat towards +y.
    pub fn nozzle(&mut self, x: f32, y: f32, r: f32, z: f32) {
        let l = r * 1.25;
        let bell = |a: f32, b: f32| Shape::Poly(vec![[-a * r, -l], [a * r, -l], [a * r * 1.02, -l * 0.35], [b * r, l * 0.55], [-b * r, l * 0.55], [-a * r * 1.02, -l * 0.35]], 0.0);
        let top = |k: f32| (z - r * k * 0.9, z + r * k * 0.75);
        self.add(bell(0.98, 0.72), [x, y], top(1.0), Profile::Round(r), Mat::Heat);
        for k in 0..5 {
            let v = y - l * 0.8 + l * 0.27 * k as f32;
            let w = if k < 2 { 1.06 } else { 1.06 - (k - 1) as f32 * 0.085 };
            self.add(Shape::Box(r * w, l * 0.04, 0.0), [x, v], top(1.05), Profile::Round(r * w), if k == 0 { Mat::Trim } else { Mat::Gun });
        }
        // Petals.
        for k in -2..=2 {
            self.on(Shape::Box(r * 0.025, l * 0.4, 0.0), [x + k as f32 * r * 0.3, y + l * 0.1], -r * 0.05, r * 0.02, Mat::Dark);
        }
        self.add(Shape::Box(r * 0.62, l * 0.035, 0.0), [x, y + l * 0.55], (0.0, z + r * 0.3), Profile::Round(r * 0.62), Mat::Glow);
        self.d.plumes.push(Plume { x, y: y + l * 0.58, r: r * 0.6, len: self.pose.thrust * r * 11.0 });
    }

    /// An engine pod: intake, armour, an open waist, a bell. `w`, `l`: half sizes.
    pub fn nacelle(&mut self, x: f32, y: f32, w: f32, l: f32, z: (f32, f32), mat: Mat, r: &mut Rng) {
        let v: Vec<P> = [[-0.62, -1.0], [0.62, -1.0], [1.0, -0.72], [1.0, 0.42], [0.78, 1.0], [-0.78, 1.0], [-1.0, 0.42], [-1.0, -0.72]].iter().map(|p| [x + p[0] * w, y + p[1] * l]).collect();
        self.nozzle(x, y + l + w * 0.75, w * 0.78, (z.0 + z.1) * 0.5);
        let round = if self.sleek { Profile::Round(w) } else { Profile::Facet(w * 0.42, 0.72, w * 0.4) };
        self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], z, round, Mat::Dark);
        let waist = (y + l * r.range(0.1, 0.25), y + l * r.range(0.34, 0.46));
        let size = self.u * 0.8;
        self.cut(clip(&v, [0.0, -1.0], -waist.0), size, mat, false, 0, r);
        self.cut(clip(&v, [0.0, 1.0], waist.1), size, mat, false, 0, r);
        // The intake: a dark mouth and its vanes.
        self.on(Shape::Box(w * 0.5, l * 0.1, w * 0.08), [x, y - l * 0.86], -w * 0.3, w * 0.05, Mat::Gun);
        for k in -2..=2 {
            self.on(Shape::Box(w * 0.025, l * 0.095, 0.0), [x + k as f32 * w * 0.19, y - l * 0.86], w * 0.2, w * 0.02, Mat::Trim);
        }
        self.taken.push([x, y, w]);
        self.taken.push([x, y - l * 0.6, w]);
        self.taken.push([x, y + l * 0.6, w]);
    }

    /// A wing on side `m`, from its root to its tip: leading and trailing edge of each.
    pub fn wing(&mut self, m: f32, root: (f32, f32, f32), tip: (f32, f32, f32), z: f32, mat: Mat, seed: u64) {
        let v: Vec<P> = vec![[m * root.0, root.1], [m * tip.0, tip.1], [m * tip.0, tip.2], [m * root.0, root.2]];
        let chord = (root.2 - root.1).min((tip.0 - root.0).abs() * 2.0);
        self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (z * 0.35, z), Profile::Facet(chord * 0.05, 0.4, chord * 0.32), Mat::Dark);
        // Both wings are cut alike.
        let mut r = Rng::new(seed, "wing");
        self.cut(if m < 0.0 { mirror(&v) } else { v.clone() }.to_vec(), self.u * 1.15, mat, false, 0, &mut r);
        if m < 0.0 {
            // The plates were laid for the other side: bring them over.
            let from = self.d.parts.iter().rposition(|p| p.op == Op::Add).map_or(0, |k| k + 1);
            for p in &mut self.d.parts[from..] {
                if let Shape::Poly(v, _) = &mut p.shape {
                    *v = mirror(v);
                }
            }
        }
        // Flaps along the trailing edge.
        let e = |t: f32, back: f32| [m * (root.0 + (tip.0 - root.0) * t), (root.2 + (tip.2 - root.2) * t) - back];
        let c = (root.2 - root.1) * 0.13;
        for (a, b) in [(0.16, 0.5), (0.53, 0.88)] {
            self.on(Shape::Poly(vec![e(a, c), e(b, c * 0.8), e(b, 0.0), e(a, 0.0)], self.u * 0.02), [0.0, 0.0], -self.u * 0.05, self.u * 0.03, Mat::Trim);
        }
        // A light at the tip.
        self.on(Shape::Circle(self.u * 0.07), [m * (tip.0 - self.u * 0.14), (tip.1 + tip.2) * 0.5], self.u * 0.05, self.u * 0.05, Mat::Lamp);
    }

    /// A canopy of `w` by `l` half sizes: a frame, dark glass, its ribs.
    pub fn canopy(&mut self, x: f32, y: f32, w: f32, l: f32, rise: f32) {
        let z = self.z([x, y]).max(0.0);
        let v = |k: f32| -> Vec<P> {
            let q = [[0.0, -1.0], [0.34, -0.94], [0.78, -0.42], [1.0, 0.12], [0.86, 0.72], [0.5, 1.0]];
            both(&q.iter().map(|p| [p[0] * w * k, p[1] * l * (1.0 - (1.0 - k) * w / l)]).collect::<Vec<_>>())
        };
        let shape = |k: f32| if self.sleek { Shape::Poly(both(&smooth(&v(k)[..6], 4)), 0.0) } else { Shape::Poly(v(k), 0.0) };
        let (frame, glass) = (shape(1.16), shape(1.0));
        self.add(frame, [x, y], (z * 0.6, z + rise * 0.3), Profile::Bevel(w * 0.12), Mat::Trim);
        self.add(glass, [x, y], (z * 0.7, z + rise), Profile::Round(w * 1.1), Mat::Glass);
        let rib = self.u.min(w * 0.6) * 0.05;
        for t in [-0.42, 0.3] {
            self.put(Shape::Box(w * 0.97, rib, 0.0), [x, y + l * t], 0.0, (0.0, rib), Profile::Bevel(rib * 0.6), Mat::Trim, Op::Raise);
        }
        for m in [-1.0, 1.0] {
            self.put(Shape::Box(rib, l * 0.62, 0.0), [x + m * w * 0.4, y - l * 0.08], m * 0.13, (0.0, rib), Profile::Bevel(rib * 0.6), Mat::Trim, Op::Raise);
        }
        self.taken.push([x, y, w * 1.2]);
        self.taken.push([x, y - l * 0.5, w]);
        self.taken.push([x, y + l * 0.6, w]);
    }

    /// A fixed gun looking ahead: housing and barrel.
    pub fn gun(&mut self, x: f32, y: f32, w: f32, l: f32) {
        let z = self.z([x, y]).max(self.b * 0.12);
        self.add(Shape::Box(w * 0.42, l * 0.8, 0.0), [x, y - l * 0.9], (z - w, z + w * 0.2), Profile::Round(w * 0.42), Mat::Gun);
        self.add(Shape::Box(w * 0.62, l * 0.14, 0.0), [x, y - l * 1.62], (z - w, z + w * 0.35), Profile::Round(w * 0.62), Mat::Dark);
        self.add(Shape::Box(w, l * 0.5, w * 0.5), [x, y], (z - w, z + w * 0.7), Profile::Bevel(w * 0.5), Mat::Trim);
        self.d.guns += 1;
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

    /// Doors of missile tubes.
    pub fn tubes(&mut self, x: f32, y: f32, nx: i32, ny: i32, s: f32) {
        let (a, b) = (nx as f32 * s, ny as f32 * s);
        if self.z([x, y]) < 0.0 || !self.free([x, y], a.max(b)) {
            return;
        }
        self.on(Shape::Box(a + s * 0.3, b + s * 0.3, s * 0.3), [x, y], s * 0.1, s * 0.1, Mat::Trim);
        for i in 0..nx {
            for j in 0..ny {
                let p = [x + (i as f32 * 2.0 + 1.0) * s - a, y + (j as f32 * 2.0 + 1.0) * s - b];
                self.on(Shape::Box(s * 0.84, s * 0.84, s * 0.12), p, -s * 0.12, s * 0.05, Mat::Gun);
                self.on(Shape::Box(s * 0.72, s * 0.72, s * 0.1), p, s * 0.16, s * 0.05, Mat::Upper);
            }
        }
        self.taken.push([x, y, a.max(b) * 1.1]);
        self.d.cells += (nx * ny) as u32;
    }

    /// Small equipment, alike on both sides, following the hull.
    pub fn fittings(&mut self, amount: i32, t: (f32, f32), wide: f32, r: &mut Rng) {
        let u = self.u * 0.34;
        for _ in 0..amount {
            let y = self.y(r.range(t.0, t.1));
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

    /// An opening in the hull with its lights, and craft on the floor.
    pub fn bay(&mut self, x: f32, y: f32, a: f32, l: f32, deep: f32, craft: i32) {
        self.on(Shape::Box(a * 1.12, l + a * 0.12, a * 0.2), [x, y], self.u * 0.12, self.u * 0.08, Mat::Trim);
        self.on(Shape::Box(a, l, a * 0.12), [x, y], -deep, self.u * 0.04, Mat::Gun);
        let z = self.z([x, y]).max(0.0);
        let n = (l / a * 3.0) as i32;
        for k in 0..n {
            let v = y + l * ((k as f32 + 0.5) / n as f32 * 2.0 - 1.0);
            for m in [-1.0, 1.0] {
                self.on(Shape::Box(a * 0.025, l * 0.25 / n as f32, 0.0), [x + m * a * 0.86, v], 0.01, 0.01, Mat::Lamp);
            }
            self.paint(Shape::Box(a * 0.02, l * 0.3 / n as f32, 0.0), [x, v], 0.0, Mat::Mark);
        }
        for k in 0..craft {
            let v = y + l * ((k as f32 + 0.5) / craft as f32 * 2.0 - 1.0);
            self.craft(x, v, z, (a * 0.62).min(l * 0.75 / craft as f32), 0.0);
        }
        for k in -3..=3 {
            self.taken.push([x, y + l * k as f32 / 3.0, a * 1.2]);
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
}
