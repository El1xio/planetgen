//! The waters of the mountains, near the ground: rain runs down the relief, gathers from cell to
//! cell into streams and rivers, and wears the rock as it goes.
//!
//! The planet is parted into squares that never move (tiles of a cube's faces), at three scales. A
//! country, hundreds of kilometres wide, says where the great rivers pass and what they carry; its
//! provinces, four along its side, take them in at their borders and work out their valleys finer;
//! the lands of a province do so again, down to a cell of sixty metres. Each square is worked out on
//! its own, with a wide margin: two neighbours start from the valleys of the same wider square, and
//! find the same ones where they meet.
//!
//! On its grid: hollows are filled from the outlets inwards (priority flood), so that every drop
//! finds its way to the sea, a lake or the border; the rain is gathered down those ways; then the
//! rock is worn, from the outlets upwards, in proportion to the water and the slope, while it rises
//! back towards the relief the planet has there (the balance of the two, solved at once: `wear`).
//! Coarse grids settle the great valleys first and hand them to finer ones.

use crate::generate::PatchSpec;
use crate::physics::facts;
use crate::preset::Preset;
use std::cmp::Reverse;
use std::collections::BinaryHeap;

/// Cells a side of a square, of the margin round it, and of both.
pub const CELLS: usize = 768;
const MARGIN: usize = 192;
/// How far each side of their edge two wide squares melt into one another, for their parts.
const MELT: f32 = 64.0;
const SIDE: usize = CELLS + 2 * MARGIN;
/// Cells kept past its edges, where it melts into the next one.
pub const RIM: usize = 24;
pub const KEPT: usize = CELLS + 2 * RIM;
/// Squares of the next scale along the side of one.
const PARTS: u32 = 4;
/// The scales: a country, a province, a land.
pub const LAND: u8 = 2;
/// Width of a country, metres (about: a whole number of them make a face).
const COUNTRY: f64 = 768_000.0;
const NONE: u32 = u32::MAX;

/// One square of the planet.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Square {
    /// 0: a country, 1: one of its provinces, 2: one of its lands.
    pub scale: u8,
    pub face: u8,
    pub i: u16,
    pub j: u16,
}

/// What the squares of a world are measured by.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Survey {
    /// Metres.
    pub radius: f64,
    /// Metres per unit of height.
    unit: f32,
    /// Raw height of altitude 0.
    zero: f32,
    seed: u32,
    /// Countries along the side of a face.
    countries: u32,
    /// How much of the mountains' own relief this world takes, 0 to 1.
    strength: f32,
}

type V3 = [f64; 3];

fn dot(a: V3, b: V3) -> f64 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}
fn norm(d: V3) -> V3 {
    let l = dot(d, d).sqrt();
    [d[0] / l, d[1] / l, d[2] / l]
}
fn wide(v: [f32; 3]) -> V3 {
    v.map(|x| x as f64)
}

/// Direction of the point (u, v) of a face, -1..1 (and a little beyond): even angles.
pub fn face_dir(face: u8, u: f64, v: f64) -> V3 {
    let (a, b) = ((u * std::f64::consts::FRAC_PI_4).tan(), (v * std::f64::consts::FRAC_PI_4).tan());
    norm(match face {
        0 => [1.0, -b, -a],
        1 => [-1.0, -b, a],
        2 => [a, 1.0, b],
        3 => [a, -1.0, -b],
        4 => [a, -b, 1.0],
        _ => [-a, -b, -1.0],
    })
}

/// Where a direction falls on the plane of a face (that it lies on, or near).
fn face_uv(face: u8, d: V3) -> (f64, f64) {
    let (a, b) = match face {
        0 => (-d[2] / d[0], -d[1] / d[0]),
        1 => (d[2] / -d[0], -d[1] / -d[0]),
        2 => (d[0] / d[1], d[2] / d[1]),
        3 => (d[0] / -d[1], -d[2] / -d[1]),
        4 => (d[0] / d[2], -d[1] / d[2]),
        _ => (-d[0] / -d[2], -d[1] / -d[2]),
    };
    (a.atan() / std::f64::consts::FRAC_PI_4, b.atan() / std::f64::consts::FRAC_PI_4)
}

/// The other way round.
pub fn face_of(d: V3) -> (u8, f64, f64) {
    let [x, y, z] = d.map(f64::abs);
    let (f, a, b) = if x >= y && x >= z {
        if d[0] > 0.0 { (0, -d[2] / x, -d[1] / x) } else { (1, d[2] / x, -d[1] / x) }
    } else if y >= z {
        if d[1] > 0.0 { (2, d[0] / y, d[2] / y) } else { (3, d[0] / y, -d[2] / y) }
    } else if d[2] > 0.0 {
        (4, d[0] / z, -d[1] / z)
    } else {
        (5, -d[0] / z, -d[1] / z)
    };
    (f, a.atan() / std::f64::consts::FRAC_PI_4, b.atan() / std::f64::consts::FRAC_PI_4)
}

impl Survey {
    pub fn new(p: &Preset, strength: f32) -> Survey {
        let f = facts(p);
        let radius = f.radius_km as f64 * 1000.0;
        let level = p.liquid.level;
        // (`datum` in ground.rs.)
        let t = ((level + 0.45) / 0.10).clamp(0.0, 1.0);
        let datum = if level < -0.4 { 0.5 * (1.0 - t * t * (3.0 - 2.0 * t)) } else { 0.0 };
        let countries = (radius * std::f64::consts::FRAC_PI_2 / COUNTRY).round().max(1.0) as u32;
        Survey { radius, unit: f.km_per_height * 1000.0, zero: level + datum, seed: p.seed as u32, countries, strength }
    }

    /// Squares along the side of a face.
    pub fn along(&self, scale: u8) -> u32 {
        self.countries * PARTS.pow(scale as u32)
    }

    /// Mean size of a cell, metres.
    pub fn cell(&self, scale: u8) -> f64 {
        self.radius * std::f64::consts::FRAC_PI_2 / (self.along(scale) as f64 * CELLS as f64)
    }

    /// The wider square one belongs to.
    pub fn within(s: Square) -> Option<Square> {
        (s.scale > 0).then(|| Square { scale: s.scale - 1, i: s.i / PARTS as u16, j: s.j / PARTS as u16, ..s })
    }

    /// Where a direction falls on a square, in cells from the corner of its margin.
    fn place(&self, s: Square, d: V3) -> (f64, f64) {
        let (u, v) = face_uv(s.face, d);
        let n = self.along(s.scale) as f64;
        let to = |u: f64, i: u16| ((u + 1.0) * 0.5 * n - i as f64) * CELLS as f64 + MARGIN as f64;
        (to(u, s.i), to(v, s.j))
    }

    /// Where a flat patch falls on a square (`Chart` in ground_streams.wgsl): it is so small, seen from
    /// the planet, that the terms up to the square of each side say it all.
    pub fn chart(&self, s: Square, spec: &PatchSpec, half: f64) -> [[f32; 4]; 9] {
        let (t1, t2) = spec.axes();
        let (c, t1, t2) = (norm(wide(spec.center)), wide(t1), wide(t2));
        let at = |a: f64, b: f64| {
            let (x, y) = self.place(s, norm([0, 1, 2].map(|k| c[k] + (t1[k] * a + t2[k] * b) * half)));
            [x, y].map(|x| x - (MARGIN - RIM) as f64)
        };
        let terms = |f: [[f64; 2]; 3]| -> [[f64; 2]; 3] {
            let [lo, mid, hi] = f;
            [mid, [0, 1].map(|k| (hi[k] - lo[k]) * 0.5), [0, 1].map(|k| (hi[k] + lo[k]) * 0.5 - mid[k])]
        };
        let rows = [-1.0, 0.0, 1.0].map(|b| terms([-1.0, 0.0, 1.0].map(|a| at(a, b))));
        let mut out = [[0.0; 4]; 9];
        for i in 0..3 {
            for (j, v) in terms([rows[0][i], rows[1][i], rows[2][i]]).into_iter().enumerate() {
                out[j * 3 + i] = [v[0] as f32, v[1] as f32, 0.0, 0.0];
            }
        }
        out
    }

    /// The wider squares one is worked out from: its own first, then those it comes close to.
    pub fn sources(&self, s: Square) -> Vec<Square> {
        let Some(own) = Survey::within(s) else { return Vec::new() };
        let mut out = vec![own];
        let n = self.along(own.scale) as f64;
        let reach = MELT as f64 * PARTS as f64;
        for y in 0..=4 {
            for x in 0..=4 {
                let at = |k: i32| -reach + (SIDE as f64 + 2.0 * reach) * k as f64 / 4.0;
                let (face, u, v) = face_of(self.dir(s, at(x), at(y)));
                let to = |u: f64| (((u + 1.0) * 0.5 * n) as i64).clamp(0, n as i64 - 1) as u16;
                let q = Square { scale: own.scale, face, i: to(u), j: to(v) };
                if !out.contains(&q) {
                    out.push(q);
                }
            }
        }
        out
    }

    /// The squares that lie within `reach` metres of a direction.
    pub fn around(&self, scale: u8, d: V3, reach: f64) -> Vec<Square> {
        let n = self.along(scale) as f64;
        let up = if d[1].abs() > 0.9 { [1.0, 0.0, 0.0] } else { [0.0, 1.0, 0.0] };
        let cross = |a: V3, b: V3| [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
        let e1 = norm(cross(up, d));
        let e2 = cross(d, e1);
        let steps = (reach / (self.cell(scale) * CELLS as f64 * 0.35)).ceil().max(1.0) as i32;
        let mut out: Vec<Square> = Vec::new();
        for y in -steps..=steps {
            for x in -steps..=steps {
                let (a, b) = (x as f64 / steps as f64 * reach / self.radius, y as f64 / steps as f64 * reach / self.radius);
                let to = norm([0, 1, 2].map(|k| d[k] + e1[k] * a + e2[k] * b));
                let (face, u, v) = face_of(to);
                let at = |u: f64| (((u + 1.0) * 0.5 * n) as i64).clamp(0, n as i64 - 1) as u16;
                let s = Square { scale, face, i: at(u), j: at(v) };
                if !out.contains(&s) {
                    out.push(s);
                }
            }
        }
        out
    }

    /// Direction of a point of a square, in cells from the corner of its margin.
    fn dir(&self, s: Square, x: f64, y: f64) -> V3 {
        let n = self.along(s.scale) as f64 * CELLS as f64;
        let to = |i: u16, x: f64| ((i as f64 * CELLS as f64 + x - MARGIN as f64) / n) * 2.0 - 1.0;
        face_dir(s.face, to(s.i, x), to(s.j, y))
    }

    /// The patch of the generator that covers a square and its margin, at the size of its cells.
    pub fn patch(&self, s: Square) -> PatchSpec {
        let mid = SIDE as f64 * 0.5;
        let c = self.dir(s, mid, mid);
        let spec = PatchSpec { center: c.map(|x| x as f32), half_tan: 1.0, size: 64 };
        let (t1, t2) = spec.axes();
        let mut half: f64 = 0.0;
        for k in 0..=16 {
            let e = SIDE as f64 * k as f64 / 16.0;
            for (x, y) in [(e, 0.0), (e, SIDE as f64), (0.0, e), (SIDE as f64, e)] {
                let d = self.dir(s, x, y);
                let w = dot(d, c);
                half = half.max((dot(d, wide(t1)) / w).abs()).max((dot(d, wide(t2)) / w).abs());
            }
        }
        half *= 1.004;
        // (Half as fine for the wide ones: they only guide the lands.)
        let coarse = if s.scale < LAND { 2.0 } else { 1.0 };
        let size = (2.0 * half * self.radius / self.cell(s.scale) / coarse).ceil() as u32;
        PatchSpec { half_tan: half as f32, size: size.next_multiple_of(64).min(2048), ..spec }
    }
}

/// The fields of a patch as the generator gives them, read back: raw heights, and rgba of the
/// material (water, snow, water balance, temperature).
pub struct Fields {
    pub spec: PatchSpec,
    pub height: Vec<f32>,
    pub material: Vec<[f32; 4]>,
}

/// A square once worked out: `KEPT` cells a side.
pub struct Waters {
    pub square: Square,
    /// What the ground gains there and the height it had, metres.
    pub height: Vec<[f32; 2]>,
    /// The bed of the stream that passes in the cell: where, in cells from its centre; its width,
    /// metres (0: none); which of the 8 neighbours it runs to, plus how much of the relief is
    /// the water's work here (0 to 0.9). -1: nowhere.
    pub streams: Vec<[f32; 4]>,
    /// What its parts ask of it.
    whole: Option<Whole>,
}

struct Whole {
    around: Vec<[f32; 4]>,
    /// What the water took from the rock.
    worn: Vec<f32>,
    to: Vec<u32>,
    area: Vec<f32>,
    rain: Vec<f32>,
}

fn step(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}
fn mix(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}

fn hash(x: i64, y: i64, z: i64, s: u32) -> u32 {
    let mut h = (x as u32).wrapping_mul(0x9E37_79B9) ^ (y as u32).wrapping_mul(0x85EB_CA6B) ^ (z as u32).wrapping_mul(0xC2B2_AE35) ^ s.wrapping_mul(0x27D4_EB2F);
    h ^= h >> 15;
    h = h.wrapping_mul(0x7FEB_352D);
    h ^= h >> 13;
    h = h.wrapping_mul(0x846C_A68B);
    h ^ (h >> 16)
}

/// Gradient noise, about -0.7..0.7.
fn noise(p: V3, s: u32) -> f32 {
    let c = p.map(|x| x.floor());
    let f = [0, 1, 2].map(|k| (p[k] - c[k]) as f32);
    let w = f.map(|t| t * t * t * (t * (t * 6.0 - 15.0) + 10.0));
    let mut sum = 0.0;
    for k in 0..8 {
        let o = [k & 1, k >> 1 & 1, k >> 2];
        let h = hash(c[0] as i64 + o[0] as i64, c[1] as i64 + o[1] as i64, c[2] as i64 + o[2] as i64, s);
        let g = [h & 1023, h >> 10 & 1023, h >> 20 & 1023].map(|x| x as f32 / 511.5 - 1.0);
        let v = [0, 1, 2].map(|a| f[a] - o[a] as f32);
        let q = [0, 1, 2].map(|a| if o[a] == 1 { w[a] } else { 1.0 - w[a] });
        sum += (g[0] * v[0] + g[1] * v[1] + g[2] * v[2]) * q[0] * q[1] * q[2];
    }
    sum
}

/// A square grid read between its cells.
fn between<const N: usize>(at: impl Fn(usize) -> [f32; N], n: usize, x: f32, y: f32) -> [f32; N] {
    let (x, y) = (x.clamp(0.0, n as f32 - 1.001), y.clamp(0.0, n as f32 - 1.001));
    let (i, j) = (x as usize, y as usize);
    let (f, g) = (x - i as f32, y - j as f32);
    let (a, b, c, d) = (at(j * n + i), at(j * n + i + 1), at((j + 1) * n + i), at((j + 1) * n + i + 1));
    std::array::from_fn(|k| (a[k] * (1.0 - f) + b[k] * f) * (1.0 - g) + (c[k] * (1.0 - f) + d[k] * f) * g)
}

/// Mean over the squares of 2r + 1 cells round each cell, twice.
fn blur(v: &[f32], n: usize, r: usize) -> Vec<f32> {
    let mut a = v.to_vec();
    let mut line = vec![0.0f64; n + 1];
    for _ in 0..2 {
        for across in [false, true] {
            for j in 0..n {
                let at = |i: usize| if across { i * n + j } else { j * n + i };
                for i in 0..n {
                    line[i + 1] = line[i] + a[at(i)] as f64;
                }
                for i in 0..n {
                    let (lo, hi) = (i.saturating_sub(r), (i + r + 1).min(n));
                    a[at(i)] = ((line[hi] - line[lo]) / (hi - lo) as f64) as f32;
                }
            }
        }
    }
    a
}

/// The lowest value within r cells of each.
fn lowest(v: &[f32], n: usize, r: usize) -> Vec<f32> {
    let mut a = v.to_vec();
    for across in [false, true] {
        let old = a.clone();
        for j in 0..n {
            let at = |i: usize| if across { i * n + j } else { j * n + i };
            for i in 0..n {
                a[at(i)] = (i.saturating_sub(r)..(i + r + 1).min(n)).fold(f32::MAX, |m, i| m.min(old[at(i)]));
            }
        }
    }
    a
}

/// The 8 neighbours; the one across is 7 - k.
const ROUND: [(i32, i32); 8] = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)];

/// The ground at one size of cell, and what the water makes of it.
struct Grid {
    n: usize,
    /// The place of its first cell on the lattice of the face: the same chance for all squares.
    first: [i64; 2],
    /// How far the neighbours are, metres.
    far: [f32; 8],
    /// The relief the rock rises to; how easily it is worn (0: not at all); how steep it holds.
    rock: Vec<f32>,
    soft: Vec<f32>,
    /// How high the ground stands along the edges, as far as one knows from outside.
    brink: Vec<f32>,
    hold: Vec<f32>,
    /// Where the water leaves for good.
    out: Vec<bool>,
    /// Rain that falls on a cell and what comes in from outside, square metres.
    rain: Vec<f32>,
    z: Vec<f32>,
    /// The floor of the great valleys, as the wider square has them, and the water it takes to run
    /// there: what is cut here meets them, no higher nor lower.
    floor: Vec<f32>,
    great: f32,
    /// Where each cell drains, the cells from the outlets upwards, and what each gathers.
    to: Vec<u32>,
    order: Vec<u32>,
    area: Vec<f32>,
}

impl Grid {
    fn near(&self, c: usize, k: usize) -> usize {
        (c as i32 + ROUND[k].1 * self.n as i32 + ROUND[k].0) as usize
    }

    fn edge(&self, c: usize) -> bool {
        let (i, j) = (c % self.n, c / self.n);
        i == 0 || j == 0 || i == self.n - 1 || j == self.n - 1
    }

    /// Finds the way down of every cell, over the brim of the hollows, and gathers the rain.
    fn drain(&mut self) {
        let len = self.n * self.n;
        // (Heights as whole numbers, a millimetre apart: they sort fast, and all alike.)
        let key = |z: f32| ((z as f64 + 100_000.0) * 1000.0) as u64;
        let mut heap: BinaryHeap<Reverse<u64>> = BinaryHeap::with_capacity(len / 4);
        let mut full = std::mem::take(&mut self.z);
        let own = full.clone();
        // (Over a hollow once filled the ground still rises a little, here more, there less: the way
        // out winds between, where on a table it would be drawn with a ruler.)
        let (size, first) = (self.far[4], self.first);
        let brim = |b: usize| {
            let h = hash((b % self.n) as i64 + first[0], (b / self.n) as i64 + first[1], 3, 9);
            size * 0.0004 * (0.15 + (h & 1023) as f32 / 300.0)
        };
        // 0: not seen, 1: in line, 2: settled.
        let mut seen = vec![0u8; len];
        self.to.clear();
        self.to.resize(len, NONE);
        self.order.clear();
        for c in 0..len {
            if self.edge(c) || self.out[c] {
                seen[c] = 1;
                heap.push(Reverse(key(full[c]) << 24 | c as u64));
            }
        }
        loop {
            let Some(Reverse(x)) = heap.pop() else { break };
            let c = (x & 0xFF_FFFF) as usize;
            seen[c] = 2;
            self.order.push(c as u32);
            if self.edge(c) {
                // (Only its neighbours inside the grid.)
                let (i, j) = ((c % self.n) as i32, (c / self.n) as i32);
                for (dx, dy) in ROUND {
                    let (x, y) = (i + dx, j + dy);
                    if x < 0 || y < 0 || x >= self.n as i32 || y >= self.n as i32 {
                        continue;
                    }
                    let b = y as usize * self.n + x as usize;
                    if seen[b] == 0 {
                        seen[b] = 1;
                        self.to[b] = c as u32;
                        full[b] = full[b].max(full[c] + brim(b));
                        heap.push(Reverse(key(full[b]) << 24 | b as u64));
                    }
                }
                continue;
            }
            // The steepest way among those already settled. (Rock is never even: a little chance, or
            // the streams would keep to the eight ways of the grid.)
            let mut best = 0.0;
            for k in 0..8 {
                let b = self.near(c, k);
                match seen[b] {
                    0 => {
                        seen[b] = 1;
                        self.to[b] = c as u32;
                        full[b] = full[b].max(full[c] + brim(b));
                        heap.push(Reverse(key(full[b]) << 24 | b as u64));
                    }
                    2 if !self.out[c] => {
                        let h = hash((c % self.n) as i64 + first[0], (c / self.n) as i64 + first[1], k as i64, 7);
                        let chance = 0.65 + 0.7 * (h & 255) as f32 / 255.0;
                        let down = (full[c] - full[b]) / self.far[k] * chance;
                        if down > best {
                            best = down;
                            self.to[c] = b as u32;
                        }
                    }
                    _ => {}
                }
            }
        }
        self.z = own;
        let mut area = std::mem::take(&mut self.area);
        area.clone_from(&self.rain);
        self.gather(&mut area);
        self.area = area;
    }

    /// Gathers down the streams what falls on each cell.
    fn gather(&self, area: &mut [f32]) {
        for &c in self.order.iter().rev() {
            let t = self.to[c as usize];
            if t != NONE {
                area[t as usize] += area[c as usize];
            }
        }
    }

    /// From the outlets upwards: where the rock that rises and the water that cuts it balance.
    fn wear(&mut self) {
        for at in 0..self.order.len() {
            let c = self.order[at] as usize;
            let t = self.to[c];
            if t == NONE || self.soft[c] <= 0.0 {
                self.z[c] = if self.edge(c) { self.brink[c] } else { self.rock[c] };
                continue;
            }
            let t = t as usize;
            let k = (0..8).find(|&k| self.near(c, k) == t).unwrap_or(1);
            let f = self.soft[c] * self.area[c].sqrt() / self.far[k];
            let foot = self.z[t];
            // (Under its outlet, a hollow fills with what the water brings.)
            let mut z = ((self.rock[c] + f * foot) / (1.0 + f)).max(foot + 0.0006 * self.far[k]);
            if !self.floor.is_empty() && self.area[c] > self.great {
                let k = step(1.0, 4.0, self.area[c] / self.great);
                z = mix(z, self.floor[c], k).max(foot + 0.0006 * self.far[4]);
            }
            // Steeper than it holds, it crumbles.
            for k in 0..8 {
                let b = self.near(c, k);
                if self.z[b] < z {
                    z = z.min((self.z[b] + self.hold[c] * self.far[k]).max(foot + 0.0006 * self.far[k]));
                }
            }
            self.z[c] = z;
        }
    }

    /// The same ground on cells twice as wide.
    fn coarser(&self) -> Grid {
        let (n, m) = (self.n, self.n / 2);
        let mean = |v: &[f32]| -> Vec<f32> {
            (0..m * m).map(|c| { let a = c / m * 2 * n + c % m * 2; 0.25 * (v[a] + v[a + 1] + v[a + n] + v[a + n + 1]) }).collect()
        };
        let out = (0..m * m).map(|c| { let a = c / m * 2 * n + c % m * 2; [a, a + 1, a + n, a + n + 1].iter().filter(|&&a| self.out[a]).count() > 1 }).collect();
        let rock = mean(&self.rock);
        let z = mean(&self.z);
        Grid { n: m, first: self.first.map(|x| x / 2), floor: if self.floor.is_empty() { Vec::new() } else { mean(&self.floor) }, great: self.great, brink: mean(&self.brink), far: self.far.map(|x| x * 2.0), z, rock, soft: mean(&self.soft), hold: mean(&self.hold), out, rain: mean(&self.rain).into_iter().map(|x| x * 4.0).collect(), to: Vec::new(), order: Vec::new(), area: Vec::new() }
    }

    /// Lets the water work, the great valleys first: from a grid `least` cells wide.
    fn settle(&mut self, depth: usize, least: usize) {
        if self.n > least {
            let mut c = self.coarser();
            c.settle(depth + 1, least);
            let worn: Vec<f32> = c.z.iter().zip(&c.rock).map(|(z, r)| z - r).collect();
            for a in 0..self.n * self.n {
                let (x, y) = ((a % self.n) as f32 * 0.5 - 0.25, (a / self.n) as f32 * 0.5 - 0.25);
                if self.soft[a] > 0.0 {
                    let [x, y] = winding(x, y, c.first, depth as u32);
                    self.z[a] = self.rock[a] + between(|k| [worn[k]], c.n, x, y)[0];
                }
            }
        }
        for _ in 0..[3, 4, 5, 6][depth.min(3)] {
            self.drain();
            self.wear();
        }
    }
}

/// Where to read a coarse grid from a finer one: a little aside. Its streams keep to the eight ways
/// of the grid over many cells; they come out winding, at each size in turn.
fn winding(x: f32, y: f32, first: [i64; 2], salt: u32) -> [f32; 2] {
    let p = [(x as f64 + first[0] as f64) / 5.3, (y as f64 + first[1] as f64) / 5.3];
    let at = |k: f64, s: u32| noise([p[0] * k, p[1] * k, 0.5], s + 4 * salt) * 1.0;
    [x + 1.9 * at(1.0, 101) + 3.2 * at(0.37, 102), y + 1.9 * at(1.0, 103) + 3.2 * at(0.37, 104)]
}

/// How the waters shape a square. `wider`: those it is worked out from (`Survey::sources`).
pub fn work(survey: &Survey, s: Square, fields: &Fields, wider: &[&Waters]) -> Waters {
    let n = SIDE;
    let (t1, t2) = fields.spec.axes();
    let (c, t1, t2) = (wide(fields.spec.center), wide(t1), wide(t2));
    let (m, half) = (fields.spec.size as usize, fields.spec.half_tan as f64);
    let dirs: Vec<V3> = (0..n * n).map(|a| survey.dir(s, (a % n) as f64 + 0.5, (a / n) as f64 + 0.5)).collect();
    let mut land = vec![0.0f32; n * n];
    let mut soil = vec![[0.0f32; 4]; n * n];
    for a in 0..n * n {
        let d = dirs[a];
        let w = dot(d, c) * half;
        let at = |t: V3| ((dot(d, t) / w * 0.5 + 0.5) * m as f64 - 0.5) as f32;
        let (x, y) = (at(t1), at(t2));
        land[a] = (between(|k| [fields.height[k]], m, x, y)[0] - survey.zero) * survey.unit;
        soil[a] = between(|k| fields.material[k], m, x, y);
    }
    let cell = survey.cell(s.scale) as f32;
    let far = {
        let mid = n as f64 * 0.5;
        let o = survey.dir(s, mid, mid);
        ROUND.map(|(x, y)| {
            let d = survey.dir(s, mid + x as f64, mid + y as f64);
            ([0, 1, 2].map(|k| (d[k] - o[k]) * (d[k] - o[k])).iter().sum::<f64>().sqrt() * survey.radius) as f32
        })
    };
    let ground = far[4] * far[6];

    // The country around: mean altitude, that of the closest part, how much it varies, its lakes.
    // (From the wider squares, melted into one another: the same for all the squares they serve.)
    let from: Vec<(Square, &Whole)> = wider.iter().filter_map(|w| Some((w.square, w.whole.as_ref()?))).collect();
    let mut worn = vec![0.0f32; n * n];
    let around: Vec<[f32; 4]> = match from.is_empty() {
        false => (0..n * n).map(|a| {
            let (mut sum, mut all) = ([0.0f32; 5], 0.0f32);
            for &(q, w) in &from {
                let (x, y) = survey.place(q, dirs[a]);
                let (x, y) = (x as f32, y as f32);
                let deep = |x: f32| step(-MELT, MELT, (x - MARGIN as f32).min((MARGIN + CELLS) as f32 - x));
                let k = deep(x) * deep(y);
                if k <= 0.0 {
                    continue;
                }
                let f = between(|k| w.around[k], n, x - 0.5, y - 0.5);
                let [x, y] = winding(x - 0.5, y - 0.5, [q.i, q.j].map(|i| i as i64 * CELLS as i64), 9);
                let z = between(|k| [w.worn[k]], n, x, y)[0];
                for (s, v) in sum.iter_mut().zip([f[0], f[1], f[2], f[3], z]) {
                    *s += k * v;
                }
                all += k;
            }
            let v = sum.map(|x| x / all.max(1e-6));
            worn[a] = v[4];
            [v[0], v[1], v[2], v[3]]
        }).collect(),
        true => {
            let r = |metres: f32| (metres / cell / 2.0).round().max(1.0) as usize;
            let mean = blur(&land, n, r(38_000.0));
            let square: Vec<f32> = land.iter().zip(&mean).map(|(h, m)| (h - m) * (h - m)).collect();
            let varies = blur(&square, n, r(38_000.0));
            let close = blur(&land, n, r(14_000.0));
            let lakes: Vec<f32> = soil.iter().zip(&land).map(|(s, h)| s[0] * step(20.0, 80.0, *h)).collect();
            let lakes = blur(&lakes, n, r(38_000.0));
            (0..n * n).map(|a| [mean[a], close[a], varies[a].max(0.0).sqrt(), lakes[a]]).collect()
        }
    };
    let water: Vec<f32> = soil.iter().map(|s| s[0]).collect();
    let shore = blur(&water, n, (500.0 / cell).round().max(1.0) as usize);

    // What stands there before the water, and what it is made of.
    let mut rock = vec![0.0f32; n * n];
    let mut soft = vec![0.0f32; n * n];
    let mut hold = vec![0.0f32; n * n];
    let mut work = vec![0.0f32; n * n];
    let mut rain = vec![0.0f32; n * n];
    let mut runs = vec![0.0f32; n * n];
    for a in 0..n * n {
        let [mean, close, spread, lakes] = around[a];
        let alt = land[a];
        // (As in ground_raise.wgsl: high ground stands higher, and what is rugged more so.)
        let gain = 2600.0 * step(500.0, 4500.0, close.min(alt + 400.0)) * step(40.0, 900.0, alt);
        let mut k = (step(50.0, 300.0, spread) * step(250.0, 1000.0, mean + spread) + 0.6 * step(1300.0, 2800.0, close)).clamp(0.0, 1.0);
        k *= 1.0 - step(0.02, 0.10, lakes) * step(1200.0, 600.0, spread);
        k *= (1.0 - step(0.02, 0.25, shore[a])) * step(60.0, 500.0, alt) * survey.strength;
        let over = mix(0.35, 1.0, step(-0.9, 0.4, (close - mean) / spread.max(30.0)));
        let mut up = 0.0;
        let mut hard = 0.0;
        if k > 0.0 {
            let p = dirs[a].map(|x| x * survey.radius);
            let at = |lam: f64, salt: u32| noise(p.map(|x| x / lam + 0.37), survey.seed ^ salt);
            up = 0.45 + 0.9 * at(19_000.0, 11) + 0.42 * at(8_300.0, 12) + if s.scale == 0 { 0.0 } else { 0.20 * at(3_100.0, 13) + if s.scale == LAND { 0.07 * at(1_150.0, 14) + 0.025 * at(430.0, 15) } else { 0.0 } };
            hard = at(5_700.0, 16) + 0.6 * at(1_900.0, 17);
        }
        rock[a] = alt + gain * survey.strength + 2100.0 * k * over * up.max(-0.1);
        soft[a] = if k > 0.003 { CUT * step(0.0, 0.5, k) * (1.0 - 0.75 * hard).clamp(0.35, 1.8) } else { 0.0 };
        hold[a] = (0.82 + 0.45 * hard).clamp(0.55, 1.3);
        work[a] = step(0.0, 0.25, k);
        // Rain, metres a year or so: what runs off once the heat has had its share. Even deserts have
        // their storms, which cut the rock and leave dry beds.
        let wet = step(0.05, 0.75, soil[a][2]);
        rain[a] = ground * (0.30 + 0.70 * wet);
        runs[a] = ground * 1.1 * wet * step(-7.0, -1.0, soil[a][3]);
    }
    let out: Vec<bool> = (0..n * n).map(|a| land[a] <= 0.0 || (water[a] > 0.5 && soft[a] <= 0.0)).collect();
    // The valleys of the wider square are there already.
    let mut z = rock.clone();
    for a in 0..n * n {
        z[a] += worn[a] * step(0.0, 0.2, soft[a]);
    }
    let floor = if from.is_empty() { Vec::new() } else { lowest(&z, n, PARTS as usize) };
    let first = [s.i, s.j].map(|i| i as i64 * CELLS as i64 - MARGIN as i64);
    let mut grid = Grid { n, floor, great: 40.0 * ground * (PARTS * PARTS) as f32, first, brink: z.clone(), far, z, rock, soft, hold, out, rain, to: Vec::new(), order: Vec::new(), area: Vec::new() };

    // What the great rivers bring from beyond the margin.
    if let Some(&(q, whole)) = from.first() {
        debug_assert!(Some(q) == Survey::within(s));
        let from = |i: u16| (i as i32 % PARTS as i32) * (CELLS / PARTS as usize) as i32 + MARGIN as i32 - (MARGIN / PARTS as usize) as i32;
        let (x0, y0, wide) = (from(s.i), from(s.j), (n / PARTS as usize) as i32);
        let inside = |c: usize| { let (x, y) = ((c % n) as i32 - x0, (c / n) as i32 - y0); x >= 0 && y >= 0 && x < wide && y < wide };
        for y in y0 - 1..=y0 + wide {
            for x in x0 - 1..=x0 + wide {
                if x < 0 || y < 0 || x >= n as i32 || y >= n as i32 {
                    continue;
                }
                let c = y as usize * n + x as usize;
                let t = whole.to[c];
                if inside(c) || t == NONE || !inside(t as usize) {
                    continue;
                }
                // At the lowest place near where it comes in.
                let l = PARTS as i32;
                let (u, v) = (((t as usize % n) as i32 - x0) * l, ((t as usize / n) as i32 - y0) * l);
                let mut at = (f32::MAX, 0);
                for j in (v - l).max(3)..(v + 2 * l).min(n as i32 - 3) {
                    for i in (u - l).max(3)..(u + 2 * l).min(n as i32 - 3) {
                        let b = j as usize * n + i as usize;
                        if grid.z[b] < at.0 { at = (grid.z[b], b); }
                    }
                }
                if at.0 < f32::MAX {
                    grid.rain[at.1] += whole.area[c];
                    runs[at.1] += whole.rain[c];
                }
            }
        }
    }
    grid.settle(0, if s.scale == 0 { 144 } else { n / 2 });
    grid.drain();
    // What each stream carries in fact.
    grid.gather(&mut runs);
    // Slopes weather smooth, all but the beds.
    for _ in 0..2 {
        let z = grid.z.clone();
        for j in 1..n - 1 {
            for i in 1..n - 1 {
                let a = j * n + i;
                if grid.soft[a] > 0.0 && grid.area[a] < 40.0 * ground {
                    let mean = 0.25 * (z[a - 1] + z[a + 1] + z[a - n] + z[a + n]);
                    grid.z[a] += 0.35 * (mean - z[a]);
                }
            }
        }
    }

    // The streams, as lines that wind: each point drawn towards the ones before and after it.
    let wide: Vec<f32> = (0..n * n).map(|a| {
        let flow = runs[a] / 3.15e7;
        let w = 7.0 * flow.max(0.0).sqrt();
        if w > 2.0 && grid.soft[a] > 0.0 && s.scale > 0 { w.min(2.2 * cell) } else { 0.0 }
    }).collect();
    let mut main = vec![NONE; n * n];
    for a in 0..n * n {
        let t = grid.to[a];
        if wide[a] > 0.0 && t != NONE && (main[t as usize] == NONE || runs[main[t as usize] as usize] < runs[a]) {
            main[t as usize] = a as u32;
        }
    }
    let mut bed: Vec<[f32; 2]> = (0..n * n).map(|a| {
        let h = hash(a as i64 % n as i64 + s.i as i64 * CELLS as i64, a as i64 / n as i64 + s.j as i64 * CELLS as i64, s.face as i64, 5);
        [(h & 255) as f32 / 255.0 - 0.5, (h >> 8 & 255) as f32 / 255.0 - 0.5].map(|x| x * 0.9)
    }).collect();
    for _ in 0..4 {
        let old = bed.clone();
        let at = |b: usize, a: usize| { let (b, a) = ((b % n, b / n, old[b]), (a % n, a / n)); [b.0 as f32 - a.0 as f32 + b.2[0], b.1 as f32 - a.1 as f32 + b.2[1]] };
        for a in 0..n * n {
            let (t, f) = (grid.to[a], main[a]);
            if wide[a] <= 0.0 || t == NONE {
                continue;
            }
            let next = at(t as usize, a);
            let before = if f == NONE { [2.0 * old[a][0] - next[0], 2.0 * old[a][1] - next[1]] } else { at(f as usize, a) };
            bed[a] = std::array::from_fn(|k| (0.45 * old[a][k] + 0.275 * (next[k] + before[k])).clamp(-0.95, 0.95));
        }
    }

    let kept = |a: usize| (a / KEPT + MARGIN - RIM) * n + a % KEPT + MARGIN - RIM;
    let height = (0..KEPT * KEPT).map(|a| { let c = kept(a); [grid.z[c] - land[c], land[c]] }).collect();
    let streams = (0..KEPT * KEPT).map(|a| {
        let c = kept(a);
        let way = (0..8).find(|&k| grid.to[c] != NONE && grid.near(c, k) == grid.to[c] as usize).map_or(-1.0, |k| k as f32);
        [bed[c][0], bed[c][1], if way < 0.0 { 0.0 } else { wide[c] }, way.max(0.0) + 0.9 * work[c]]
    }).collect();
    let whole = (s.scale < LAND).then(|| Whole { around, worn: grid.z.iter().zip(&grid.rock).map(|(z, r)| z - r).collect(), to: grid.to, area: grid.area, rain: runs });
    Waters { square: s, height, streams, whole }
}

/// How much the water cuts, against the rise of the rock.
const CUT: f32 = 1.0;

#[cfg(test)]
mod tests {
    use super::*;

    /// On hills under the rain, every stream goes down to the border, and two squares side by side
    /// lie where they should.
    #[test]
    fn the_water_runs_down() {
        let survey = Survey { radius: 6.4e6, unit: 10_000.0, zero: 0.0, seed: 7, countries: 13, strength: 1.0 };
        let s = Square { scale: LAND, face: 4, i: 100, j: 90 };
        let spec = survey.patch(s);
        let n = spec.size as usize;
        let height = (0..n * n).map(|a| 0.25 + 0.05 * noise([(a % n) as f64 / 190.0, (a / n) as f64 / 190.0, 0.5], 3) + 0.05 * (a % n) as f32 / n as f32).collect();
        let w = work(&survey, s, &Fields { spec, height, material: vec![[0.0, 0.0, 0.6, 12.0]; n * n] }, &[]);
        let level = |a: usize| w.height[a][0] + w.height[a][1];
        let mut streams = 0;
        for j in 1..KEPT - 1 {
            for i in 1..KEPT - 1 {
                let a = j * KEPT + i;
                if w.streams[a][2] > 0.0 {
                    let (dx, dy) = ROUND[w.streams[a][3] as usize];
                    let b = (a as i32 + dy * KEPT as i32 + dx) as usize;
                    assert!(level(b) < level(a), "a stream climbs from {} to {}", level(a), level(b));
                    streams += 1;
                }
            }
        }
        assert!(streams > 500, "{streams} cells of streams");
        // The middle of a square falls in its middle, and on the edge of its neighbour's margin.
        let c = wide(spec.center);
        let (x, y) = survey.place(s, c);
        assert!((x - SIDE as f64 / 2.0).abs() < 0.1 && (y - SIDE as f64 / 2.0).abs() < 0.1);
        let (x, _) = survey.place(Square { i: s.i + 1, ..s }, c);
        assert!((x - (SIDE as f64 / 2.0 - CELLS as f64)).abs() < 0.1);
        assert_eq!(Survey::within(s), Some(Square { scale: 1, face: 4, i: 25, j: 22 }));
    }
}
