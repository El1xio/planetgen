//! Meshes of the plants and boulders of the ground view (ground_trees.wgsl): one unit high,
//! standing at the origin. Six kinds, each in a full and a far version.

/// Position, normal, part (0 wood, 1 leaves, 2 stone) and light reaching there.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Vertex {
    pub pos: [f32; 3],
    pub normal: [f32; 3],
    pub part: [f32; 2],
}

pub const KINDS: usize = 6;

/// All the meshes in one pair of buffers.
#[derive(Default)]
pub struct Flora {
    pub vertices: Vec<Vertex>,
    pub indices: Vec<u32>,
    /// First index, index count and base vertex of kind x 2 + far.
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
    for kind in 0..KINDS {
        for far in [false, true] {
            let m = match kind {
                0 => conifer(far),
                1 => broadleaf(far, false),
                2 => broadleaf(far, true),
                3 => acacia(far),
                4 => shrub(far),
                _ => boulder(far),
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
        assert_eq!(f.parts.len(), super::KINDS * 2);
        for (k, &(first, count, base)) in f.parts.iter().enumerate() {
            let ys = f.indices[first as usize..(first + count) as usize].iter().map(|&i| f.vertices[(i as i32 + base) as usize].pos[1]);
            let top = ys.fold(0.0f32, f32::max);
            assert!((0.7..1.25).contains(&top), "{k}: {top}");
        }
    }
}
