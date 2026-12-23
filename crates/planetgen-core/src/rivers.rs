//! River networks that drain the relief to the sea.
//!
//! The relief is first generated without rivers on a coarse cube grid. On that grid the
//! depressions are filled from the sea inwards (priority flood), every land cell drains to its
//! steepest neighbour on the filled surface, and the rain gathered upstream is accumulated
//! down the network. Every path therefore runs downhill to the sea: no loops, no dead ends,
//! tributaries joining into ever larger rivers. The network is then smoothed into curves
//! through jittered nodes and written into a fine cube texture: for each texel the distance to
//! the nearest river, that river's half-width, the surface level of the lake filling the
//! depression there (the filled depressions are the lakes) and how close that lake is, which the relief pass reads to carve the
//! channels and valleys (adding meanders at the scales the coarse grid cannot hold).

use std::cmp::Ordering;
use std::collections::BinaryHeap;

use crate::preset::Preset;

/// Texels per cube face of the grid the drainage is computed on.
pub const COARSE: u32 = 256;
/// Texels per cube face of the river texture.
pub const FINE: u32 = 1024;
/// Smallest upstream area (in coarse cells) that makes a river worth storing; whether it shows
/// depends on the resolution it is seen at.
const MIN_CELLS: f32 = 10.0;
/// Values are stored in f16 as radians times this, to stay in its normal range.
pub const SCALE: f32 = 100.0;
/// Offset stored where no river is near (radians): far enough that interpolation with it
/// never comes close to zero.
const FAR_OFFSET: f32 = 50.0;
/// Texels per cube face of the lake texture (smooth, so coarser).
pub const LAKE_RES: u32 = 512;

/// The river network's textures (rgba f16 data, 6 layers, cube layout).
pub struct RiverMaps {
    /// FINE: offset to the nearest river (xyz, radians x SCALE), its half-width (x SCALE).
    pub rivers: Vec<u16>,
    /// LAKE_RES: lake surface above the sea level, nearness to a lake (0..1).
    pub lakes: Vec<u16>,
}
const NONE: u32 = u32::MAX;

type V3 = [f32; 3];

fn norm(v: V3) -> V3 {
    let l = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().max(1e-12);
    [v[0] / l, v[1] / l, v[2] / l]
}
fn sub(a: V3, b: V3) -> V3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}
fn dot(a: V3, b: V3) -> f32 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

/// Direction of the point (a, b) of a face, a and b in -1..1 (the shaders' `face_dir`);
/// also valid a little beyond the face, which is how neighbours across edges are found.
pub(crate) fn face_point(face: usize, a: f32, b: f32) -> V3 {
    let d = match face {
        0 => [1.0, -b, -a],
        1 => [-1.0, -b, a],
        2 => [a, 1.0, b],
        3 => [a, -1.0, -b],
        4 => [a, -b, 1.0],
        _ => [-a, -b, -1.0],
    };
    norm(d)
}

/// Face and (a, b) of a direction (the shaders' `field_uv`).
pub(crate) fn face_of(d: V3) -> (usize, f32, f32) {
    let (ax, ay, az) = (d[0].abs(), d[1].abs(), d[2].abs());
    if ax >= ay && ax >= az {
        if d[0] > 0.0 { (0, -d[2] / ax, -d[1] / ax) } else { (1, d[2] / ax, -d[1] / ax) }
    } else if ay >= az {
        if d[1] > 0.0 { (2, d[0] / ay, d[2] / ay) } else { (3, d[0] / ay, -d[2] / ay) }
    } else if d[2] > 0.0 {
        (4, d[0] / az, -d[1] / az)
    } else {
        (5, -d[0] / az, -d[1] / az)
    }
}

pub(crate) fn cell_of(d: V3, n: u32) -> usize {
    let (f, a, b) = face_of(d);
    let i = (((a * 0.5 + 0.5) * n as f32) as i64).clamp(0, n as i64 - 1) as usize;
    let j = (((b * 0.5 + 0.5) * n as f32) as i64).clamp(0, n as i64 - 1) as usize;
    f * (n * n) as usize + j * n as usize + i
}

/// Direction of cell c of a cube of n x n cells a face, in the planet's own frame.
pub fn cell_dir(c: usize, n: u32) -> V3 {
    let nn = (n * n) as usize;
    let f = c / nn;
    let r = c % nn;
    let (j, i) = (r / n as usize, r % n as usize);
    face_point(f, (i as f32 + 0.5) / n as f32 * 2.0 - 1.0, (j as f32 + 0.5) / n as f32 * 2.0 - 1.0)
}

fn hash(c: u32, k: u32) -> f32 {
    let mut x = c.wrapping_mul(0x9E37_79B9) ^ k.wrapping_mul(0x85EB_CA6B);
    x ^= x >> 16;
    x = x.wrapping_mul(0x7FEB_352D);
    x ^= x >> 15;
    x = x.wrapping_mul(0x846C_A68B);
    x ^= x >> 16;
    (x >> 8) as f32 / (1u32 << 24) as f32
}

/// The 8 neighbours of every cell, across face edges too.
fn neighbours(n: u32) -> Vec<[u32; 8]> {
    let total = 6 * (n * n) as usize;
    let mut out = vec![[NONE; 8]; total];
    for (c, slot) in out.iter_mut().enumerate() {
        let nn = (n * n) as usize;
        let f = c / nn;
        let r = c % nn;
        let (j, i) = ((r / n as usize) as f32, (r % n as usize) as f32);
        let mut k = 0;
        for dj in -1i32..=1 {
            for di in -1i32..=1 {
                if di == 0 && dj == 0 {
                    continue;
                }
                let a = (i + di as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                let b = (j + dj as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                let nb = cell_of(face_point(f, a, b), n);
                slot[k] = if nb == c { NONE } else { nb as u32 };
                k += 1;
            }
        }
    }
    out
}

#[derive(PartialEq)]
struct Item(f64, u32);
impl Eq for Item {}
impl PartialOrd for Item {
    fn partial_cmp(&self, o: &Self) -> Option<Ordering> {
        Some(self.cmp(o))
    }
}
impl Ord for Item {
    // Min-heap on the elevation.
    fn cmp(&self, o: &Self) -> Ordering {
        o.0.total_cmp(&self.0).then(o.1.cmp(&self.1))
    }
}

/// Whether a planet gets rivers at all: rocky, with a sea to drain into.
pub fn has_rivers(p: &Preset) -> bool {
    !p.gas.enabled && !p.stellar.enabled && p.liquid.level >= -0.35
}

/// Key of everything the river network depends on.
pub fn key(p: &Preset) -> String {
    format!("{} {:?} {:?} {} {} {:?}", p.seed, p.terrain, p.climate, p.liquid.level, p.palette.biomes, p.star.direction)
}

/// Builds the river and lake textures (see [`RiverMaps`]; 6 layers of FINE x FINE, cube layout) from the
/// coarse heights (6 layers of COARSE x COARSE, rows of i). None when no river forms.
pub fn river_field(p: &Preset, height: &[f32]) -> Option<RiverMaps> {
    let n = COARSE;
    let total = 6 * (n * n) as usize;
    if height.len() < total {
        return None;
    }
    let level = p.liquid.level;
    let nb = neighbours(n);
    let dirs: Vec<V3> = (0..total).map(|c| cell_dir(c, n)).collect();
    let sea: Vec<bool> = height[..total].iter().map(|h| *h < level).collect();
    if !sea.iter().any(|s| *s) {
        return None;
    }

    // Priority flood: fill the depressions so that every land cell has a way down to the sea.
    let mut filled: Vec<f64> = height[..total].iter().map(|h| *h as f64).collect();
    let mut done = vec![false; total];
    let mut heap = BinaryHeap::new();
    for c in 0..total {
        if sea[c] {
            done[c] = true;
            if nb[c].iter().any(|&k| k != NONE && !sea[k as usize]) {
                heap.push(Item(filled[c], c as u32));
            }
        }
    }
    let mut order: Vec<u32> = Vec::with_capacity(total);
    const EPS: f64 = 1e-7;
    while let Some(Item(h, c)) = heap.pop() {
        if !sea[c as usize] {
            order.push(c);
        }
        for &k in &nb[c as usize] {
            if k == NONE || done[k as usize] {
                continue;
            }
            done[k as usize] = true;
            filled[k as usize] = filled[k as usize].max(h + EPS);
            heap.push(Item(filled[k as usize], k));
        }
    }

    // Each land cell drains to its steepest lower neighbour on the filled surface (always
    // lower than the cell, so the paths end in the sea).
    let mut down = vec![NONE; total];
    for &c in &order {
        let c = c as usize;
        let mut best = 0.0f64;
        for &k in &nb[c] {
            if k == NONE {
                continue;
            }
            let k = k as usize;
            let drop = filled[c] - filled[k];
            if drop <= 0.0 {
                continue;
            }
            let dist = (1.0 - dot(dirs[c], dirs[k]) as f64).max(1e-12).sqrt();
            let slope = drop / dist;
            if slope > best {
                best = slope;
                down[c] = k as u32;
            }
        }
    }

    // Rain: less in the subtropical desert belts when the planet has climate biomes.
    let biomes = p.palette.biomes.clamp(0.0, 1.0);
    let tidal = if p.climate.tidal { 1.0f32 } else { 0.0 };
    let mut acc = vec![0.0f32; total];
    for &c in &order {
        let c = c as usize;
        let lat = dirs[c][1].clamp(-1.0, 1.0).asin().abs().to_degrees();
        let g = (-((lat - 26.0) / 9.0).powi(2)).exp();
        acc[c] = 1.0 - 0.85 * biomes * g * (1.0 - tidal);
    }
    for &c in order.iter().rev() {
        let c = c as usize;
        if down[c] != NONE {
            acc[down[c] as usize] += acc[c];
        }
    }

    // Lakes: the depressions the flood filled, deep enough to hold water. Their surface
    // (above the sea level) is spread two cells around them, so that the fine relief, not the
    // coarse grid, draws their shores.
    // Each depression (a connected set of flooded cells) holds a lake filled only part of the
    // way to its brim: how far depends on the basin (evaporation, outflow), so most lakes are
    // modest and only some brim over. Shallow hollows stay dry.
    const LAKE_MIN: f64 = 0.006;
    let mut lake = vec![f32::NEG_INFINITY; total];
    let mut basin = vec![NONE; total];
    let flooded = |c: usize| !sea[c] && filled[c] - height[c] as f64 > 1e-5;
    let mut stack = Vec::new();
    let mut members = Vec::new();
    for start in 0..total {
        if basin[start] != NONE || !flooded(start) {
            continue;
        }
        members.clear();
        stack.push(start);
        basin[start] = start as u32;
        while let Some(c) = stack.pop() {
            members.push(c);
            for &k in &nb[c] {
                let k = k as usize;
                if k as u32 != NONE && basin[k] == NONE && flooded(k) {
                    basin[k] = start as u32;
                    stack.push(k);
                }
            }
        }
        let hmin = members.iter().map(|&c| height[c] as f64).fold(f64::INFINITY, f64::min);
        let spill = members.iter().map(|&c| filled[c]).fold(f64::NEG_INFINITY, f64::max);
        let frac = 0.15 + 0.6 * hash(start as u32, 9) as f64;
        let surface = hmin + (spill - hmin) * frac;
        if surface - hmin < LAKE_MIN || members.len() < 8 {
            continue;
        }
        for &c in &members {
            if (height[c] as f64) < surface {
                lake[c] = (surface - level as f64) as f32;
            }
        }
    }
    // Spread around each lake: its surface, and a weight fading over three rings.
    let mut lake_near = lake.clone();
    let mut lake_w: Vec<f32> = lake.iter().map(|l| if l.is_finite() { 1.0 } else { 0.0 }).collect();
    for ring in 1..=3 {
        let prev = lake_near.clone();
        let prev_w = lake_w.clone();
        let wr = 1.0 - ring as f32 / 4.0;
        for c in 0..total {
            for &k in &nb[c] {
                if k == NONE {
                    continue;
                }
                let k = k as usize;
                if prev[k] > lake_near[c] {
                    lake_near[c] = prev[k];
                }
                if prev_w[k] > 0.0 && lake_w[c] < wr {
                    lake_w[c] = wr;
                }
            }
        }
    }

    let is_river = |c: usize| !sea[c] && down[c] != NONE && acc[c] >= MIN_CELLS;
    if !(0..total).any(is_river) && !lake.iter().any(|l| l.is_finite()) {
        return None;
    }
    // Main upstream branch of each cell, to carry the curve smoothly through it.
    let mut main_up = vec![NONE; total];
    for c in 0..total {
        if is_river(c) {
            let d = down[c] as usize;
            if main_up[d] == NONE || acc[main_up[d] as usize] < acc[c] {
                main_up[d] = c as u32;
            }
        }
    }

    // Nodes jittered inside their cells, so the network loses the grid's directions.
    let cell_ang = std::f32::consts::FRAC_PI_2 / n as f32;
    let node = |c: usize| -> V3 {
        let d = dirs[c];
        let j = cell_ang * 0.7;
        norm([
            d[0] + (hash(c as u32, 1) - 0.5) * j,
            d[1] + (hash(c as u32, 2) - 0.5) * j,
            d[2] + (hash(c as u32, 3) - 0.5) * j,
        ])
    };
    // Half-width in radians: grows slowly with the area drained.
    let half_width = |a: f32| 4.5e-5 * (a / MIN_CELLS).powf(0.42);

    // Each river cell's stretch to its downstream cell, as a Catmull-Rom curve.
    const SUB: usize = 5;
    struct Reach {
        pts: [V3; SUB + 1],
        hw: f32,
    }
    let mut reaches: Vec<Reach> = Vec::new();
    let mut reach_of = vec![NONE; total];
    for c in 0..total {
        if !is_river(c) {
            continue;
        }
        let d = down[c] as usize;
        let p1 = node(c);
        let p2 = node(d);
        let p0 = if main_up[c] != NONE { node(main_up[c] as usize) } else { sub([2.0 * p1[0], 2.0 * p1[1], 2.0 * p1[2]], p2) };
        let p3 = if down[d] != NONE && !sea[d] { node(down[d] as usize) } else { sub([2.0 * p2[0], 2.0 * p2[1], 2.0 * p2[2]], p1) };
        let mut pts = [[0.0; 3]; SUB + 1];
        for (s, pt) in pts.iter_mut().enumerate() {
            let t = s as f32 / SUB as f32;
            let (t2, t3) = (t * t, t * t * t);
            let w0 = -0.5 * t3 + t2 - 0.5 * t;
            let w1 = 1.5 * t3 - 2.5 * t2 + 1.0;
            let w2 = -1.5 * t3 + 2.0 * t2 + 0.5 * t;
            let w3 = 0.5 * t3 - 0.5 * t2;
            *pt = norm([
                p0[0] * w0 + p1[0] * w1 + p2[0] * w2 + p3[0] * w3,
                p0[1] * w0 + p1[1] * w1 + p2[1] * w2 + p3[1] * w3,
                p0[2] * w0 + p1[2] * w1 + p2[2] * w2 + p3[2] * w3,
            ]);
        }
        reach_of[c] = reaches.len() as u32;
        reaches.push(Reach { pts, hw: half_width(acc[c]) });
    }

    // For every coarse cell, the reaches that may pass near it (starting within two rings).
    let mut near: Vec<Vec<u32>> = vec![Vec::new(); total];
    for c in 0..total {
        if reach_of[c] == NONE {
            continue;
        }
        let r = reach_of[c];
        let mut ring: Vec<usize> = vec![c];
        for &k in &nb[c] {
            if k != NONE {
                ring.push(k as usize);
            }
        }
        let first = ring.clone();
        for &k in &first {
            for &k2 in &nb[k] {
                if k2 != NONE {
                    ring.push(k2 as usize);
                }
            }
        }
        ring.sort_unstable();
        ring.dedup();
        for k in ring {
            near[k].push(r);
        }
    }

    // The river texture, a face per thread: for each texel the vector to the nearest point of
    // a river and that river's half-width. A vector, not a distance: for a locally straight
    // river it varies linearly, so the GPU's interpolation stays exact and the channel stays
    // sharp at any zoom, far below the texture's own texel size.
    let fine = FINE as usize;
    let ratio = (FINE / COARSE) as usize;
    let mut rivers_out = vec![0u16; 6 * fine * fine * 4];
    // Far from any river: a huge offset, so interpolating with it never fakes a river.
    let far = f16_bits(FAR_OFFSET * SCALE);
    std::thread::scope(|scope| {
        for (f, chunk) in rivers_out.chunks_mut(fine * fine * 4).enumerate() {
            let near = &near;
            let reaches = &reaches;
            scope.spawn(move || {
                for j in 0..fine {
                    for i in 0..fine {
                        let o = (j * fine + i) * 4;
                        let cc = f * (n * n) as usize + (j / ratio) * n as usize + (i / ratio);
                        let list = &near[cc];
                        if list.is_empty() {
                            chunk[o] = far;
                            chunk[o + 1] = far;
                            chunk[o + 2] = far;
                            chunk[o + 3] = 0;
                            continue;
                        }
                        let pdir = face_point(f, (i as f32 + 0.5) / fine as f32 * 2.0 - 1.0, (j as f32 + 0.5) / fine as f32 * 2.0 - 1.0);
                        let mut best = f32::MAX;
                        let mut off = [FAR_OFFSET; 3];
                        let mut hw = 0.0;
                        for &r in list {
                            let rc = &reaches[r as usize];
                            for s in 0..SUB {
                                let a = rc.pts[s];
                                let b = rc.pts[s + 1];
                                let ab = sub(b, a);
                                let t = (dot(sub(pdir, a), ab) / dot(ab, ab).max(1e-14)).clamp(0.0, 1.0);
                                let q = [a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t];
                                let dq = sub(q, pdir);
                                // Distance minus the half-width: wider rivers win their banks.
                                let score = dot(dq, dq).sqrt() - rc.hw;
                                if score < best {
                                    best = score;
                                    off = dq;
                                    hw = rc.hw;
                                }
                            }
                        }
                        chunk[o] = f16_bits(off[0] * SCALE);
                        chunk[o + 1] = f16_bits(off[1] * SCALE);
                        chunk[o + 2] = f16_bits(off[2] * SCALE);
                        chunk[o + 3] = f16_bits(hw * SCALE);
                    }
                }
            });
        }
    });

    // The lake texture: surface and nearness, interpolated smoothly from the coarse grid,
    // so the lowering around the shores has no steps.
    let lr = LAKE_RES as usize;
    let mut lakes_out = vec![0u16; 6 * lr * lr * 4];
    for f in 0..6 {
        for j in 0..lr {
            for i in 0..lr {
                let x = (i as f32 + 0.5) / lr as f32 * n as f32 - 0.5;
                let y = (j as f32 + 0.5) / lr as f32 * n as f32 - 0.5;
                let (x0, y0) = (x.floor(), y.floor());
                let (fx, fy) = (x - x0, y - y0);
                let mut sv = 0.0;
                let mut wv = 0.0;
                for (dx, dy, w) in [(0, 0, (1.0 - fx) * (1.0 - fy)), (1, 0, fx * (1.0 - fy)), (0, 1, (1.0 - fx) * fy), (1, 1, fx * fy)] {
                    // The sample's cell, across face edges too (no seams along the cube's edges).
                    let a = (x0 + dx as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                    let b = (y0 + dy as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                    let c = cell_of(face_point(f, a, b), n);
                    if lake_near[c].is_finite() {
                        sv += lake_near[c].max(0.0) * w;
                    }
                    wv += lake_w[c] * w;
                }
                let o = ((f * lr + j) * lr + i) * 4;
                lakes_out[o] = f16_bits(sv);
                lakes_out[o + 1] = f16_bits(wv);
            }
        }
    }
    Some(RiverMaps { rivers: rivers_out, lakes: lakes_out })
}

/// f32 to IEEE half (round to nearest; values here are small and positive).
pub(crate) fn f16_bits(x: f32) -> u16 {
    let b = x.to_bits();
    let sign = ((b >> 16) & 0x8000) as u16;
    let exp = ((b >> 23) & 0xff) as i32 - 127 + 15;
    let man = b & 0x7f_ffff;
    if exp <= 0 {
        if exp < -10 {
            return sign;
        }
        let m = (man | 0x80_0000) >> (1 - exp);
        return sign | ((m + 0x1000) >> 13) as u16;
    }
    if exp >= 31 {
        return sign | 0x7c00;
    }
    let v = ((exp as u32) << 10) | (man >> 13);
    let round = (man >> 12) & 1;
    sign | (v + round) as u16
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cube_cells_round_trip() {
        let n = 32;
        for c in 0..6 * (n * n) as usize {
            assert_eq!(cell_of(cell_dir(c, n), n), c);
        }
    }

    #[test]
    fn half_floats() {
        assert_eq!(f16_bits(1.0), 0x3c00);
        assert_eq!(f16_bits(0.5), 0x3800);
        assert_eq!(f16_bits(3.0), 0x4200);
    }

    #[test]
    fn rivers_run_down_to_the_sea() {
        // A bowl-free test world: a cone rising from a sea, rivers must form and reach it.
        let mut p = Preset::default();
        p.liquid.level = 0.0;
        let n = COARSE;
        let total = 6 * (n * n) as usize;
        let h: Vec<f32> = (0..total)
            .map(|c| {
                let d = cell_dir(c, n);
                d[1] * 0.3 + 0.05 * (d[0] * 7.0).sin() * (d[2] * 5.0).cos()
            })
            .collect();
        let f = river_field(&p, &h).expect("rivers");
        // Some texel lies on a river: its offset is (nearly) zero.
        assert!(f.rivers.chunks(4).any(|t| t[3] > 0 && (t[0] & 0x7fff) < f16_bits(0.001 * SCALE) && (t[1] & 0x7fff) < f16_bits(0.001 * SCALE) && (t[2] & 0x7fff) < f16_bits(0.001 * SCALE)));
    }
}
