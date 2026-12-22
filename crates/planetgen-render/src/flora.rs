//! Meshes of the plants and boulders of the ground view (ground_trees.wgsl): one unit high,
//! standing at the origin, each in a full and a far version. A world draws eight of them at
//! most, the ones its flora is made of (`slots`).

/// Position, normal, part (0 wood, 1 leaves, 2 stone, 3 flesh of a fungus, 4 its gills, 5 moss,
/// 6 blades of grass and fronds, 7 crystal) and light reaching there.
#[repr(C)]
#[derive(Clone, Copy, Debug, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Vertex {
    pub pos: [f32; 3],
    pub normal: [f32; 3],
    pub part: [f32; 2],
}

/// Kinds of plants a world can have: the size of the lists of ground_plants.wgsl.
pub const KINDS: usize = 8;

/// The meshes, in the order of `Flora::parts`.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Form {
    Conifer,
    Broadleaf,
    Tall,
    Acacia,
    Shrub,
    Boulder,
    Vessel,
    Mushroom,
    Cluster,
    Coral,
    Cushion,
    Reeds,
    Cypress,
    Giant,
    Stump,
    Log,
    Poplar,
    Cherry,
    Fern,
    Snag,
    Crystal,
}

pub const FORMS: [Form; 21] = {
    use Form::*;
    [
        Conifer, Broadleaf, Tall, Acacia, Shrub, Boulder, Vessel, Mushroom, Cluster, Coral, Cushion, Reeds, Cypress, Giant, Stump, Log, Poplar,
        Cherry, Fern, Snag, Crystal,
    ]
};

/// What grows on a world, by `Preset::biota`: ground_plants.wgsl sows these eight by their
/// rank, ground_trees.wgsl colours them. The first four are the large ones, 5 the stones.
pub fn slots(biota: u32) -> [Form; KINDS] {
    use Form::*;
    match biota {
        1 => [Vessel, Broadleaf, Vessel, Coral, Shrub, Boulder, Snag, Fern],
        2 => [Conifer, Broadleaf, Tall, Snag, Shrub, Boulder, Fern, Log],
        3 => [Conifer, Broadleaf, Reeds, Snag, Shrub, Boulder, Cushion, Log],
        4 => [Poplar, Broadleaf, Acacia, Cherry, Shrub, Boulder, Fern, Log],
        5 => [Mushroom, Cluster, Mushroom, Coral, Cushion, Boulder, Snag, Log],
        6 => [Conifer, Cherry, Cherry, Broadleaf, Shrub, Boulder, Log, Fern],
        7 => [Cushion, Cushion, Fern, Snag, Shrub, Boulder, Log, Coral],
        8 => [Cypress, Reeds, Broadleaf, Snag, Shrub, Boulder, Log, Fern],
        9 => [Conifer, Broadleaf, Cherry, Acacia, Shrub, Boulder, Log, Fern],
        10 => [Conifer, Broadleaf, Giant, Tall, Shrub, Boulder, Fern, Log],
        11 => [Stump, Log, Snag, Crystal, Shrub, Boulder, Stump, Log],
        _ => [Conifer, Broadleaf, Tall, Acacia, Shrub, Boulder, Fern, Log],
    }
}

/// All the meshes in one pair of buffers.
#[derive(Default)]
pub struct Flora {
    pub vertices: Vec<Vertex>,
    pub indices: Vec<u32>,
    /// First index, index count and base vertex of form x 2 + far.
    pub parts: Vec<(u32, u32, i32)>,
}

type V3 = [f32; 3];

fn add(a: V3, b: V3) -> V3 {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}
fn scale(a: V3, k: f32) -> V3 {
    a.map(|x| x * k)
}
fn norm(a: V3) -> V3 {
    let l = (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt().max(1e-6);
    a.map(|x| x / l)
}
/// 0..1, always the same for the same numbers.
fn rnd(a: u32, b: u32) -> f32 {
    let mut v = a.wrapping_mul(0x9E37_79B9) ^ b.wrapping_mul(0x85EB_CA6B).wrapping_add(0x1234_5677);
    v ^= v >> 15;
    v = v.wrapping_mul(0x2C1B_3C6D);
    v ^= v >> 12;
    v = v.wrapping_mul(0x297A_2D39);
    v ^= v >> 15;
    (v >> 8) as f32 / 16_777_216.0
}

/// Unit icosphere.
fn ico(sub: u32) -> (Vec<V3>, Vec<[u32; 3]>) {
    let t = (1.0 + 5f32.sqrt()) / 2.0;
    let mut v: Vec<V3> = [
        [-1.0, t, 0.0], [1.0, t, 0.0], [-1.0, -t, 0.0], [1.0, -t, 0.0], [0.0, -1.0, t], [0.0, 1.0, t],
        [0.0, -1.0, -t], [0.0, 1.0, -t], [t, 0.0, -1.0], [t, 0.0, 1.0], [-t, 0.0, -1.0], [-t, 0.0, 1.0],
    ]
    .map(norm)
    .to_vec();
    let mut f: Vec<[u32; 3]> = vec![
        [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
        [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
    ];
    for _ in 0..sub {
        let mut seen = std::collections::HashMap::new();
        let mut out = Vec::with_capacity(f.len() * 4);
        for [a, b, c] in f {
            let mut mid = |i: u32, j: u32| {
                *seen.entry((i.min(j), i.max(j))).or_insert_with(|| {
                    v.push(norm(add(v[i as usize], v[j as usize])));
                    v.len() as u32 - 1
                })
            };
            let (x, y, z) = (mid(a, b), mid(b, c), mid(c, a));
            out.extend([[a, x, z], [b, y, x], [c, z, y], [x, y, z]]);
        }
        f = out;
    }
    (v, f)
}

#[derive(Default)]
struct Mesh {
    v: Vec<Vertex>,
    i: Vec<u32>,
}

impl Mesh {
    /// A knobbly ball: a mass of leaves (`part` 1) or a boulder (2).
    fn ball(&mut self, at: V3, r: V3, sub: u32, knobs: f32, part: f32, seed: u32) {
        let (vs, fs) = ico(sub);
        let base = self.v.len() as u32;
        for (k, d) in vs.iter().enumerate() {
            let s = 1.0 + knobs * (rnd(seed, k as u32) - 0.5) * 2.0;
            let pos = add(at, [d[0] * r[0] * s, d[1] * r[1] * s, d[2] * r[2] * s]);
            let normal = norm([d[0] / r[0], d[1] / r[1], d[2] / r[2]]);
            // The undersides and the heart of the crown get little light.
            let light = (0.55 + 0.45 * d[1]).clamp(0.12, 1.0);
            self.v.push(Vertex { pos, normal, part: [part, light] });
        }
        self.i.extend(fs.iter().flatten().map(|k| k + base));
    }

    /// A cone frustum between two points.
    fn limb(&mut self, a: V3, b: V3, ra: f32, rb: f32, n: u32) {
        let base = self.v.len() as u32;
        for (p, r) in [(a, ra), (b, rb)] {
            for k in 0..n {
                let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                self.v.push(Vertex { pos: [p[0] + c * r, p[1], p[2] + s * r], normal: [c, 0.15, s], part: [0.0, 0.7] });
            }
        }
        for k in 0..n {
            let j = (k + 1) % n;
            self.i.extend([k, j, k + n, j, j + n, k + n].map(|x| x + base));
        }
    }

    /// A drooping skirt of branches: a tier of a conifer.
    fn skirt(&mut self, y: f32, top: f32, r: f32, n: u32, seed: u32) {
        let base = self.v.len() as u32;
        self.v.push(Vertex { pos: [0.0, top, 0.0], normal: [0.0, 1.0, 0.0], part: [1.0, 0.75] });
        for k in 0..n {
            // Branch tips and the gaps between them.
            let tip = k % 2 == 0;
            let rr = r * if tip { 0.88 + 0.24 * rnd(seed, k) } else { 0.62 };
            let (s, c) = ((k as f32 + 0.35 * rnd(seed + 9, k)) / n as f32 * std::f32::consts::TAU).sin_cos();
            let yy = y + if tip { -0.02 } else { 0.022 };
            self.v.push(Vertex { pos: [c * rr, yy, s * rr], normal: norm([c, 0.65, s]), part: [1.0, if tip { 1.0 } else { 0.35 }] });
        }
        for k in 0..n {
            self.i.extend([base, base + 1 + (k + 1) % n, base + 1 + k]);
        }
    }
}

/// A vector of length 1 across `d`, and the one across both.
fn across(d: V3) -> (V3, V3) {
    let a = if d[1].abs() > 0.9 { [1.0, 0.0, 0.0] } else { [0.0, 1.0, 0.0] };
    let u = norm(cross(a, d));
    (u, cross(d, u))
}

fn cross(a: V3, b: V3) -> V3 {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

impl Mesh {
    /// A branch in any direction, round whatever way it leans.
    fn bough(&mut self, a: V3, b: V3, ra: f32, rb: f32, n: u32, part: f32, light: f32) {
        let base = self.v.len() as u32;
        let (u, w) = across(norm(add(b, scale(a, -1.0))));
        for (p, r) in [(a, ra), (b, rb)] {
            for k in 0..n {
                let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                let normal = add(scale(u, c), scale(w, s));
                self.v.push(Vertex { pos: add(p, scale(normal, r)), normal, part: [part, light] });
            }
        }
        for k in 0..n {
            let j = (k + 1) % n;
            self.i.extend([k, j, k + n, j, j + n, k + n].map(|x| x + base));
        }
    }

    /// A surface of revolution: (radius, height, part, light) from ring to ring, a little uneven.
    fn lathe(&mut self, at: V3, rings: &[(f32, f32, f32, f32)], n: u32, wobble: f32, seed: u32) {
        let base = self.v.len() as u32;
        let m = rings.len();
        for (j, &(r, y, part, light)) in rings.iter().enumerate() {
            let (r0, y0, ..) = rings[j.saturating_sub(1)];
            let (r1, y1, ..) = rings[(j + 1).min(m - 1)];
            // Outwards from the profile, seen from outside as it goes up.
            let (nr, ny) = (y1 - y0, r0 - r1);
            for k in 0..n {
                let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                let q = r * (1.0 + wobble * (rnd(seed, k) - 0.5) * 2.0);
                self.v.push(Vertex { pos: add(at, [c * q, y, s * q]), normal: norm([c * nr, ny, s * nr]), part: [part, light] });
            }
        }
        for j in 0..m as u32 - 1 {
            for k in 0..n {
                let l = (k + 1) % n;
                let (a, b) = (j * n, (j + 1) * n);
                self.i.extend([a + k, a + l, b + k, a + l, b + l, b + k].map(|x| x + base));
            }
        }
    }

    /// A blade that bends over: `seg` quads from the foot to the tip.
    fn blade(&mut self, at: V3, dir: f32, reach: f32, top: f32, droop: f32, width: f32, seg: u32) {
        let base = self.v.len() as u32;
        let (s, c) = dir.sin_cos();
        for k in 0..=seg {
            let t = k as f32 / seg as f32;
            let out = reach * t;
            let y = top * t - droop * t * t;
            let w = width * (0.35 + 2.4 * t * (1.0 - t)) * if k == seg { 0.15 } else { 1.0 };
            for side in [-1.0f32, 1.0] {
                self.v.push(Vertex { pos: add(at, [c * out - s * w * side, y, s * out + c * w * side]), normal: norm([-c * 0.4, 1.0, -s * 0.4]), part: [6.0, 0.35 + 0.65 * t] });
            }
        }
        for k in 0..seg {
            let a = base + k * 2;
            self.i.extend([a, a + 1, a + 2, a + 1, a + 3, a + 2]);
        }
    }

    /// A mushroom: stem, gills, cap.
    fn fungus(&mut self, at: V3, height: f32, cap: f32, dome: f32, n: u32, seed: u32) {
        let y = |t: f32| height * t;
        let stem = cap * 0.2;
        let brim = height - dome;
        if n <= 8 {
            // From afar: a post under a hat.
            self.lathe(at, &[(stem * 1.3, -0.06, 3.0, 0.4), (stem * 0.8, brim + dome * 0.2, 3.0, 0.4)], n, 0.0, seed);
            self.lathe(at, &[(cap, brim, 3.0, 0.75), (cap * 0.7, brim + dome * 0.7, 3.0, 1.0), (0.001, height, 3.0, 1.0)], n, 0.05, seed);
            return;
        }
        self.lathe(at, &[(stem * 1.5, -0.06, 3.0, 0.35), (stem, y(0.25), 3.0, 0.55), (stem * 0.8, y(0.8), 3.0, 0.4)], n.min(9), 0.06, seed);
        self.lathe(
            at,
            &[
                (stem * 0.8, brim + dome * 0.2, 4.0, 0.2),
                (cap * 0.96, brim - dome * 0.08, 4.0, 0.5),
                (cap, brim, 3.0, 0.8),
                (cap * 0.9, brim + dome * 0.42, 3.0, 0.95),
                (cap * 0.62, brim + dome * 0.78, 3.0, 1.0),
                (cap * 0.25, brim + dome * 0.97, 3.0, 1.0),
                (0.001, brim + dome, 3.0, 1.0),
            ],
            n,
            0.05,
            seed + 1,
        );
    }

    /// Branches that fork again and again; `tip` is called at each end.
    #[allow(clippy::too_many_arguments)]
    fn fork(&mut self, at: V3, dir: V3, len: f32, r: f32, depth: u32, spread: f32, part: f32, seed: u32, tips: &mut Vec<V3>) {
        let to = add(at, scale(dir, len));
        self.bough(at, to, r, r * 0.68, if depth > 1 { 5 } else { 3 }, part, 0.75);
        if depth == 0 {
            tips.push(to);
            return;
        }
        let (u, w) = across(dir);
        let a = rnd(seed, 1) * std::f32::consts::TAU;
        for k in 0..2 {
            let (s, c) = (a + k as f32 * std::f32::consts::PI + rnd(seed, 2 + k) * 0.8).sin_cos();
            let bend = spread * (0.7 + 0.6 * rnd(seed, 5 + k));
            let d = norm(add(dir, scale(add(scale(u, c), scale(w, s)), bend)));
            self.fork(to, d, len * (0.68 + 0.16 * rnd(seed, 8 + k)), r * 0.68, depth - 1, spread, part, seed * 2 + 1 + k, tips);
        }
    }

    /// Stretched so that it stands exactly one high.
    fn one_high(mut self) -> Self {
        let top = self.v.iter().fold(1e-3f32, |t, v| t.max(v.pos[1]));
        for v in &mut self.v {
            v.pos = scale(v.pos, 1.0 / top);
        }
        self
    }
}

/// Forks like the vessels of an eye, a tuft of leaves at the end of each.
fn vessel(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let mut tips = Vec::new();
    m.fork([0.0, -0.06, 0.0], [0.03, 1.0, 0.0], 0.34, 0.034, if far { 2 } else { 5 }, 0.62, 0.0, 3, &mut tips);
    for (k, t) in tips.iter().enumerate() {
        let r = if far { 0.17 } else { 0.06 + 0.035 * rnd(31, k as u32) };
        m.ball(*t, [r, r * 0.6, r], 0, 0.25, 1.0, 400 + k as u32);
    }
    m.one_high()
}

fn mushroom(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.fungus([0.0; 3], 1.0, 0.44, 0.3, if far { 8 } else { 22 }, 21);
    m
}

/// Mushrooms of every age, side by side.
fn cluster(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 4 } else { 9 } {
        let a = k as f32 * 2.4;
        let ring = 0.18 * (k as f32).sqrt() * 1.25;
        let h = if k == 0 { 1.0 } else { 0.3 + 0.55 * rnd(41, k) };
        m.fungus([a.cos() * ring, 0.0, a.sin() * ring], h, h * (0.2 + 0.1 * rnd(42, k)), h * 0.26, if far { 6 } else { 12 }, 60 + k * 2);
    }
    m
}

/// A fungus branching like a coral.
fn coral(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 2 } else { 5 } {
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let mut tips = Vec::new();
        m.fork([c * 0.05, -0.05, s * 0.05], norm([c * 0.5, 1.0, s * 0.5]), 0.36, 0.06, if far { 1 } else { 3 }, 0.38, 3.0, 70 + k, &mut tips);
        if !far {
            for (j, t) in tips.iter().enumerate() {
                m.ball(*t, [0.035; 3], 0, 0.1, 3.0, 500 + j as u32);
            }
        }
    }
    m.one_high()
}

/// A cushion of moss, lobed, wider than it is high.
fn cushion(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let sub = if far { 1 } else { 2 };
    m.ball([0.0, 0.1, 0.0], [1.25, 0.88, 1.15], sub, 0.05, 5.0, 23);
    if !far {
        for k in 0..5 {
            let a = k as f32 * 1.35;
            let r = 0.42 + 0.3 * rnd(24, k);
            m.ball([a.cos() * 1.0, 0.05, a.sin() * 0.95], [r, r * 0.72, r], 2, 0.05, 5.0, 25 + k);
        }
    }
    m
}

fn reeds(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 9 } else { 46 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let ring = 0.62 * (k as f32 / n as f32).sqrt();
        let tall = 0.65 + 0.35 * rnd(51, k);
        m.blade([a.cos() * ring, -0.03, a.sin() * ring], a + rnd(52, k), 0.16 + 0.16 * rnd(53, k), tall * 1.12, tall * 0.14, if far { 0.055 } else { 0.014 }, if far { 1 } else { 3 });
        if !far && k % 4 == 0 {
            // Its brown spike.
            let top = [a.cos() * ring, tall, a.sin() * ring];
            m.bough([top[0], tall * 0.82, top[2]], top, 0.014, 0.012, 4, 0.0, 0.8);
        }
    }
    m
}

/// A tree of the swamps: a trunk flared at the foot, a thin crown hung with moss.
fn cypress(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 4 } else { 9 };
    m.lathe([0.0; 3], &[(0.13, -0.05, 0.0, 0.6), (0.075, 0.06, 0.0, 0.7), (0.036, 0.2, 0.0, 0.7), (0.026, 0.55, 0.0, 0.6), (0.006, 0.96, 0.0, 0.6)], n, 0.3, 61);
    for k in 0..if far { 5 } else { 17 } {
        let t = (k as f32 + 0.4) / if far { 5.0 } else { 17.0 };
        let a = k as f32 * 2.4;
        let ring = 0.21 * (1.0 - t * 0.75);
        let y = 0.42 + 0.53 * t;
        let r = (if far { 0.17 } else { 0.105 }) * (1.15 - 0.55 * t);
        let at = [a.cos() * ring, y, a.sin() * ring];
        if !far {
            m.bough([0.0, y - 0.03, 0.0], at, 0.009, 0.003, 3, 0.0, 0.6);
            m.blade([at[0], y, at[2]], a, 0.02, 0.0, 0.13 + 0.09 * rnd(62, k), 0.02, 2);
        }
        m.ball(at, [r, r * 0.42, r], if far { 0 } else { 1 }, 0.2, 1.0, 600 + k);
    }
    m
}

/// A tree of several hundred metres: buttresses, great boughs, a crown on each.
fn giant(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 16 };
    m.lathe([0.0; 3], &[(0.088, -0.04, 0.0, 0.5), (0.048, 0.035, 0.0, 0.6), (0.034, 0.12, 0.0, 0.7), (0.028, 0.45, 0.0, 0.6), (0.015, 0.82, 0.0, 0.5)], n, 0.28, 71);
    let boughs = if far { 7 } else { 15 };
    for k in 0..boughs {
        let t = (k as f32 + 0.3) / boughs as f32;
        let a = k as f32 * 2.4;
        let out = 0.33 * (1.0 - 0.72 * t * t) * (0.75 + 0.4 * rnd(72, k));
        let from = 0.4 + 0.42 * t;
        let end = [a.cos() * out, from + 0.07 + 0.05 * rnd(73, k), a.sin() * out];
        if !far {
            m.bough([0.0, from, 0.0], end, 0.013, 0.004, 5, 0.0, 0.55);
        }
        // Clumps along the outer half of the bough.
        let clumps = if far { 1 } else { 6 };
        for j in 0..clumps {
            let u = if far { 0.75 } else { 0.42 + 0.62 * j as f32 / clumps as f32 };
            let side = (rnd(74, k * 8 + j) - 0.5) * 0.17;
            let r = if far { 0.15 } else { 0.05 + 0.04 * rnd(75, k * 8 + j) };
            let at = [end[0] * u - a.sin() * side, from + (end[1] - from) * u + 0.02, end[2] * u + a.cos() * side];
            m.ball(at, [r, r * 0.52, r], if far { 0 } else { 1 }, 0.2, 1.0, 700 + k * 8 + j);
        }
    }
    m.ball([0.0, 0.92, 0.0], [0.13, 0.085, 0.13], if far { 0 } else { 2 }, 0.16, 1.0, 799);
    m
}

/// What is left standing of a trunk: broken off, with the roots showing.
fn stump(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 14 };
    m.lathe([0.0; 3], &[(0.24, -0.05, 0.0, 0.55), (0.15, 0.08, 0.0, 0.75), (0.118, 0.35, 0.0, 0.85), (0.105, 0.8, 0.0, 0.95)], n, 0.12, 81);
    // The break: splinters of every length, hollow within.
    let base = m.v.len() as u32;
    for k in 0..n {
        let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
        let r = 0.105 * (1.0 + 0.12 * (rnd(81, k) - 0.5) * 2.0);
        m.v.push(Vertex { pos: [c * r, 0.8, s * r], normal: [c, 0.1, s], part: [0.0, 0.95] });
        m.v.push(Vertex { pos: [c * r * 0.9, 0.82 + 0.18 * rnd(82, k), s * r * 0.9], normal: norm([c, 0.7, s]), part: [0.0, 1.0] });
    }
    let heart = m.v.len() as u32;
    m.v.push(Vertex { pos: [0.0, 0.78, 0.0], normal: [0.0, 1.0, 0.0], part: [0.0, 0.5] });
    for k in 0..n {
        let j = (k + 1) % n;
        m.i.extend([base + k * 2, base + j * 2, base + k * 2 + 1, base + j * 2, base + j * 2 + 1, base + k * 2 + 1, base + k * 2 + 1, base + j * 2 + 1, heart]);
    }
    if !far {
        for k in 0..3 {
            let a = k as f32 * 2.2 + 0.6;
            let y = 0.4 + 0.14 * k as f32;
            m.bough([a.cos() * 0.09, y, a.sin() * 0.09], [a.cos() * 0.24, y + 0.09, a.sin() * 0.24], 0.032, 0.022, 6, 0.0, 0.85);
        }
    }
    m.one_high()
}

/// A trunk lying on the ground, broken in lengths: one across, some nine long.
fn log(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 5 } else { 12 };
    let mut x = -4.6;
    for k in 0..if far { 2 } else { 5 } {
        let len = if far { 4.4 } else { 1.0 + 1.3 * rnd(91, k) };
        let r = 0.5 - 0.022 * (x + 4.6);
        let (z, y) = ((rnd(92, k) - 0.5) * 0.35, r * 0.82);
        let (a, b) = ([x, y, z], [x + len, y - 0.02, z + (rnd(93, k) - 0.5) * 0.2]);
        m.bough(a, b, r, r * 0.96, n, 0.0, 0.85);
        // The cut ends, where the rings show.
        for (at, d) in [(a, -1.0f32), (b, 1.0)] {
            let base = m.v.len() as u32;
            m.v.push(Vertex { pos: at, normal: [d, 0.0, 0.0], part: [0.0, 1.0] });
            for j in 0..n {
                let (s, c) = (j as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                m.v.push(Vertex { pos: add(at, [0.0, c * r * 0.97, s * r * 0.97]), normal: [d, 0.0, 0.0], part: [0.0, 0.9] });
            }
            for j in 0..n {
                m.i.extend([base, base + 1 + j, base + 1 + (j + 1) % n]);
            }
        }
        x += len + 0.12 + 0.3 * rnd(94, k);
    }
    m
}

/// A narrow column of leaves.
fn poplar(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.limb([0.0, -0.08, 0.0], [0.0, 0.5, 0.0], 0.02, 0.01, if far { 3 } else { 6 });
    for k in 0..if far { 3 } else { 15 } {
        let t = (k as f32 + 0.5) / if far { 3.0 } else { 15.0 };
        let a = k as f32 * 2.4;
        let wide = 0.125 * (t * std::f32::consts::PI * 0.86 + 0.35).sin().max(0.12);
        let off = if far { 0.0 } else { wide * 0.45 };
        m.ball([a.cos() * off, 0.12 + 0.8 * t, a.sin() * off], [wide, if far { 0.2 } else { 0.095 }, wide], if far { 0 } else { 1 }, 0.16, 1.0, 800 + k);
    }
    m
}

/// Boughs spreading low and wide under clouds of blossom.
fn cherry(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        for k in 0..6 {
            let a = k as f32 * 1.26;
            let ring = if k == 0 { 0.0 } else { 0.42 };
            m.ball([a.cos() * ring, if k == 0 { 0.82 } else { 0.64 + 0.1 * rnd(101, k) }, a.sin() * ring], [0.34, 0.2, 0.34], 0, 0.2, 1.0, 900 + k);
        }
        m.limb([0.0, -0.08, 0.0], [0.0, 0.6, 0.0], 0.045, 0.02, 3);
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.03, 0.27, 0.0], 0.055, 0.04, 7);
    for k in 0..6 {
        let a = k as f32 * 1.05 + 0.4 * rnd(102, k);
        let (s, c) = a.sin_cos();
        let mid = [0.03 + c * 0.26, 0.5 + 0.1 * rnd(103, k), s * 0.26];
        m.bough([0.03, 0.25, 0.0], mid, 0.028, 0.016, 5, 0.0, 0.6);
        for j in 0..4 {
            let b = a + (j as f32 - 1.5) * 0.42;
            let out = 0.36 + 0.24 * rnd(104, k * 4 + j);
            let end = [b.cos() * out, 0.6 + 0.27 * rnd(105, k * 4 + j) * (1.2 - out), b.sin() * out];
            m.bough(mid, end, 0.013, 0.004, 3, 0.0, 0.6);
            let r = 0.12 + 0.05 * rnd(106, k * 4 + j);
            m.ball(end, [r, r * 0.62, r], 1, 0.22, 1.0, 920 + k * 4 + j);
        }
    }
    m.ball([0.0, 0.84, 0.0], [0.25, 0.14, 0.25], 1, 0.2, 1.0, 990);
    m
}

/// A rosette of fronds.
fn fern(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 15 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let up = 0.75 + 0.5 * rnd(111, k);
        m.blade([0.0, -0.02, 0.0], a, 0.85 + 0.3 * rnd(112, k), up * 2.1, up * 1.75, if far { 0.2 } else { 0.11 }, if far { 2 } else { 5 });
    }
    m.one_high()
}

/// A dead tree, its bare branches still up.
fn snag(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.bough([0.0, -0.06, 0.0], [0.04, 0.55, 0.01], 0.042, 0.026, if far { 3 } else { 7 }, 0.0, 0.8);
    m.bough([0.04, 0.55, 0.01], [0.02, 1.0, 0.03], 0.026, 0.004, if far { 3 } else { 6 }, 0.0, 0.9);
    for k in 0..if far { 3 } else { 8 } {
        let t = (k as f32 + 0.5) / if far { 3.0 } else { 8.0 };
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let y = 0.36 + 0.5 * t;
        let out = 0.27 * (1.1 - 0.7 * t);
        let end = [0.03 + c * out, y + 0.13, s * out];
        m.bough([0.035, y, 0.015], end, 0.013, 0.005, 3, 0.0, 0.85);
        if !far {
            m.bough(end, add(end, [c * 0.07 - s * 0.06, 0.08, s * 0.07 + c * 0.06]), 0.005, 0.002, 3, 0.0, 0.9);
        }
    }
    m
}

/// Prisms of crystal grown from one root.
fn crystal(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 3 } else { 9 } {
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let lean = if k == 0 { 0.06 } else { 0.3 + 0.4 * rnd(121, k) };
        let d = norm([c * lean, 1.0, s * lean]);
        let len = if k == 0 { 0.84 } else { 0.32 + 0.38 * rnd(122, k) };
        let r = 0.09 + 0.06 * rnd(123, k);
        let at = [c * 0.1, -0.05, s * 0.1];
        let top = add(at, scale(d, len));
        // Six faces, each flat: their corners are not shared.
        let (u, w) = across(d);
        let ring = |a: f32| add(scale(u, a.cos()), scale(w, a.sin()));
        for j in 0..6 {
            let (a, b) = (j as f32 * std::f32::consts::FRAC_PI_3, (j + 1) as f32 * std::f32::consts::FRAC_PI_3);
            let normal = ring((a + b) * 0.5);
            let base = m.v.len() as u32;
            for (p, l) in [(add(at, scale(ring(a), r)), 0.5), (add(at, scale(ring(b), r)), 0.5), (add(top, scale(ring(a), r * 0.9)), 0.9), (add(top, scale(ring(b), r * 0.9)), 0.9)] {
                m.v.push(Vertex { pos: p, normal, part: [7.0, l] });
            }
            m.v.push(Vertex { pos: add(top, scale(d, r * 1.3)), normal: norm(add(normal, d)), part: [7.0, 1.0] });
            m.i.extend([0, 1, 2, 1, 3, 2, 2, 3, 4].map(|x| x + base));
        }
    }
    m.one_high()
}

fn conifer(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let (tiers, n) = if far { (3, 6) } else { (9, 14) };
    if !far {
        m.limb([0.0, -0.08, 0.0], [0.0, 0.9, 0.0], 0.022, 0.004, 5);
    }
    for k in 0..tiers {
        let t = k as f32 / tiers as f32;
        let y = 0.1 + 0.82 * t;
        let r = 0.2 * (1.0 - t).powf(0.85) + 0.015;
        m.skirt(y, (y + if far { 0.45 } else { 0.2 } * (1.1 - t * 0.6)).min(1.0), r, n, 40 + k);
    }
    m
}

fn broadleaf(far: bool, tall: bool) -> Mesh {
    let mut m = Mesh::default();
    // Forest giants of the tropics: a long trunk under a wide, layered crown.
    let (low, wide, flat) = if tall { (0.55, 0.36, 0.17) } else { (0.3, 0.36, 0.28) };
    if far {
        for k in 0..5 {
            let a = k as f32 * 2.4;
            let ring = if k == 0 { 0.0 } else { wide * 0.5 };
            let y = if k == 0 { 0.98 - flat * 0.9 } else { low + (1.0 - low) * (0.3 + 0.12 * (k % 3) as f32) };
            m.ball([a.cos() * ring, y, a.sin() * ring], [wide * 0.62, flat * 0.95, wide * 0.62], 0, 0.15, 1.0, 5 + k);
        }
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.0, low + 0.2, 0.0], if tall { 0.028 } else { 0.034 }, 0.014, 6);
    let n = 16;
    for k in 0..n {
        let a = k as f32 * 2.4;
        let t = (k as f32 + 0.5) / n as f32;
        let ring = wide * 0.72 * (t * std::f32::consts::PI * 0.85 + 0.25).sin().max(0.0);
        let y = low + 0.08 + (1.0 - low - flat * 0.75) * t;
        let r = wide * (0.3 + 0.2 * rnd(3, k));
        let at = [a.cos() * ring, y, a.sin() * ring];
        if k % 2 == 0 {
            m.limb([0.0, low * 0.9, 0.0], scale(at, 1.0), 0.012, 0.004, 3);
        }
        m.ball(at, [r, flat * (0.42 + 0.25 * rnd(4, k)), r], 1, 0.16, 1.0, 100 + k);
    }
    m
}

fn acacia(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.0, 0.84, 0.0], [0.6, 0.13, 0.6], 1, 0.2, 1.0, 6);
        m.limb([0.0, -0.08, 0.0], [0.0, 0.8, 0.0], 0.03, 0.02, 3);
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.03, 0.42, 0.0], 0.04, 0.028, 6);
    for k in 0..7 {
        let a = k as f32 * 2.4 + 0.4;
        let ring = if k == 0 { 0.05 } else { 0.24 + 0.16 * rnd(8, k) };
        let at = [a.cos() * ring, 0.8 + 0.12 * rnd(9, k), a.sin() * ring];
        m.limb([0.03, 0.4, 0.0], at, 0.018, 0.006, 4);
        m.ball(at, [0.25 + 0.08 * rnd(10, k), 0.075, 0.25 + 0.08 * rnd(11, k)], 1, 0.16, 1.0, 200 + k);
    }
    m
}

fn shrub(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.0, 0.42, 0.0], [0.6, 0.55, 0.6], 0, 0.2, 1.0, 7);
        return m;
    }
    for k in 0..5 {
        let a = k as f32 * 2.4;
        let ring = if k == 0 { 0.0 } else { 0.36 };
        m.ball([a.cos() * ring, 0.42 + 0.12 * rnd(12, k), a.sin() * ring], [0.36, 0.42, 0.36], 1, 0.2, 1.0, 300 + k);
    }
    m
}

fn boulder(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.ball([0.0, 0.25, 0.0], [0.72, 0.6, 0.55], if far { 1 } else { 2 }, if far { 0.16 } else { 0.08 }, 2.0, 11);
    m
}

pub fn flora() -> Flora {
    let mut out = Flora::default();
    for form in FORMS {
        for far in [false, true] {
            let m = match form {
                Form::Conifer => conifer(far),
                Form::Broadleaf => broadleaf(far, false),
                Form::Tall => broadleaf(far, true),
                Form::Acacia => acacia(far),
                Form::Shrub => shrub(far),
                Form::Boulder => boulder(far),
                Form::Vessel => vessel(far),
                Form::Mushroom => mushroom(far),
                Form::Cluster => cluster(far),
                Form::Coral => coral(far),
                Form::Cushion => cushion(far),
                Form::Reeds => reeds(far),
                Form::Cypress => cypress(far),
                Form::Giant => giant(far),
                Form::Stump => stump(far),
                Form::Log => log(far),
                Form::Poplar => poplar(far),
                Form::Cherry => cherry(far),
                Form::Fern => fern(far),
                Form::Snag => snag(far),
                Form::Crystal => crystal(far),
            };
            out.parts.push((out.indices.len() as u32, m.i.len() as u32, out.vertices.len() as i32));
            out.vertices.extend(m.v);
            out.indices.extend(m.i);
        }
    }
    out
}

#[cfg(test)]
mod tests {
    #[test]
    fn meshes_stand_one_high() {
        let f = super::flora();
        assert_eq!(f.parts.len(), super::FORMS.len() * 2);
        for (k, &(first, count, base)) in f.parts.iter().enumerate() {
            let ys = f.indices[first as usize..(first + count) as usize].iter().map(|&i| f.vertices[(i as i32 + base) as usize].pos[1]);
            let top = ys.fold(0.0f32, f32::max);
            assert!((0.7..1.25).contains(&top), "{k}: {top}");
            // Light enough to be sown by the thousand; the far ones by the hundred thousand.
            let form = super::FORMS[k / 2];
            let most = match (k % 2 == 1, form) {
                (false, super::Form::Giant) => 9000,
                (false, _) => 2600,
                (true, _) => 210,
            };
            assert!(count / 3 <= most, "{form:?} far {}: {} triangles", k % 2, count / 3);
        }
    }

    #[test]
    fn forms_are_ranked_as_listed() {
        for (k, f) in super::FORMS.iter().enumerate() {
            assert_eq!(*f as usize, k);
        }
        // The usual flora keeps the meshes it always had, in their order.
        assert_eq!(super::slots(0)[..6], super::FORMS[..6]);
    }

    #[test]
    fn normals_are_sound() {
        for v in super::flora().vertices {
            let l = v.normal.iter().map(|x| x * x).sum::<f32>().sqrt();
            assert!((0.8..1.2).contains(&l), "{:?}", v);
        }
    }
}
