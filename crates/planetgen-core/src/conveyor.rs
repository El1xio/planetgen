//! The great overturning of a world's seas (the thermohaline circulation, the "conveyor belt").
//!
//! Where the sea is cold, salty and still open (next to the pack ice, in basins shut in by dry
//! land) its water grows heavy and sinks. It creeps along the bottom, hugging the western shores
//! of the basins, from ocean to ocean, comes up again far away, and flows back at the surface,
//! warm, to where it sank. A turn takes about a thousand years: far too slow for the simulated
//! seas to settle into, so it is worked out here at its balance, from the shape of the oceans
//! and the climate:
//! - the sinking places, then the upwellings, the farthest from them by sea;
//! - the way of least effort between them, below then above, on a grid of the sea (what the
//!   effort depends on: the western shores, the trade winds and the westerlies, the ice);
//! - from these paths, the currents, the warmth they carry and the ribbons the map shows.
//!
//! Only the weather reads it: nothing of the ground, its relief or its colours depends on it.

use std::cmp::Ordering;
use std::collections::BinaryHeap;

use crate::par;
use crate::preset::Climate;
use crate::rivers::{cell_dir, cell_of, face_point};

/// Cells per cube face of the grid the paths are searched on.
pub const CONVEYOR_GRID: u32 = 64;
/// Layers of the fields: four of six faces.
pub const CONVEYOR_LAYERS: u32 = 24;
/// Distance between two arrows along a ribbon, radians.
const PERIOD: f32 = 0.42;
/// Spacing of the points of a path, radians.
const STEP: f32 = 0.03;
/// Half-width of the currents, radians.
const WIDTH: f32 = 0.075;
/// "Far from any ribbon".
const FAR: f32 = 1.0;

type V3 = [f32; 3];

fn dot(a: V3, b: V3) -> f32 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}
fn sub(a: V3, b: V3) -> V3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}
fn mul_add(a: V3, b: V3, k: f32) -> V3 {
    [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]
}
fn len(a: V3) -> f32 {
    dot(a, a).sqrt()
}
fn norm(a: V3) -> V3 {
    let l = len(a).max(1e-9);
    a.map(|x| x / l)
}
fn dist(a: V3, b: V3) -> f32 {
    2.0 * (len(sub(a, b)) * 0.5).min(1.0).asin()
}
fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// East (the way every planet turns, in its own frame: spin() in common.wgsl) and north at n.
fn axes(n: V3) -> (V3, V3) {
    let l = (n[0] * n[0] + n[2] * n[2]).sqrt().max(1e-3);
    let east = [-n[2] / l, 0.0, n[0] / l];
    (east, [-n[0] * n[1] / l, l, -n[2] * n[1] / l])
}

/// What the circulation depends on.
pub struct Seas<'a> {
    /// Share of each cell under water (0..1), 6 faces of CONVEYOR_GRID x CONVEYOR_GRID.
    pub water: &'a [f32],
    pub climate: &'a Climate,
    /// Hours a turn of the planet takes, and where its star stands (planet-fixed; only read on
    /// a locked world).
    pub period: f32,
    pub sun: V3,
    pub seed: u32,
}

/// One stretch of the circulation: points about STEP apart, in the way of the water.
struct Stretch {
    p: Vec<V3>,
    /// Water it carries (1: all of it), and distance along the circuit at its first point.
    flow: Vec<f32>,
    s0: f32,
}

/// The circulation, as fields of 6 faces of `cells` x `cells` (rgba, CONVEYOR_LAYERS layers):
/// 0: surface current xyz (1: its full speed), departure of the sea's temperature;
/// 1: deep current xyz, water coming up (> 0) or sinking (< 0), -1..1;
/// 2: distance to the surface ribbon (radians), cosine and sine of the place between two
///    arrows, how close the water is to where it sinks (1) or comes up (1);
/// 3: the same for the deep ribbon, and the strength of the whole circulation.
pub struct Conveyor {
    pub fields: Vec<[f32; 4]>,
    /// 0 (no sea cold enough, or none open) to 1.
    pub strength: f32,
    /// Where the water sinks and where it comes up.
    pub sinks: Vec<V3>,
    pub wells: Vec<V3>,
}

#[derive(PartialEq)]
struct Visit(f32, u32);
impl Eq for Visit {}
impl PartialOrd for Visit {
    fn partial_cmp(&self, o: &Self) -> Option<Ordering> {
        Some(self.cmp(o))
    }
}
impl Ord for Visit {
    fn cmp(&self, o: &Self) -> Ordering {
        o.0.total_cmp(&self.0).then(o.1.cmp(&self.1))
    }
}

/// The grid of the sea.
struct Grid {
    dir: Vec<V3>,
    near: Vec<Vec<u32>>,
    wet: Vec<bool>,
    /// Cells to the nearest shore.
    shore: Vec<f32>,
    /// How much this is the western side of a basin (land a little way to the west).
    west: Vec<f32>,
    east: Vec<f32>,
    temp: Vec<f32>,
}

impl Grid {
    /// The effort of each step between two cells of water, `effort(a, b)`: for every cell, to
    /// each of those near it. Worked out once for all the paths looked for with it.
    fn efforts(&self, effort: impl Fn(usize, usize) -> f32 + Sync) -> Vec<[f32; 8]> {
        par::make(self.dir.len(), |c| {
            let mut out = [f32::INFINITY; 8];
            if self.wet[c] {
                for (e, &b) in out.iter_mut().zip(&self.near[c]) {
                    if self.wet[b as usize] {
                        *e = effort(c, b as usize);
                    }
                }
            }
            out
        })
    }

    /// Least effort from the cells `from` (of water) to every cell.
    fn spread(&self, from: &[u32], efforts: &[[f32; 8]]) -> (Vec<f32>, Vec<u32>) {
        let mut cost = vec![f32::INFINITY; self.dir.len()];
        let mut back = vec![u32::MAX; self.dir.len()];
        let mut heap = BinaryHeap::new();
        for &c in from {
            cost[c as usize] = 0.0;
            heap.push(Visit(0.0, c));
        }
        while let Some(Visit(k, c)) = heap.pop() {
            let c = c as usize;
            if k > cost[c] {
                continue;
            }
            for (&b, &effort) in self.near[c].iter().zip(&efforts[c]) {
                let j = b as usize;
                let t = k + effort;
                if t < cost[j] {
                    cost[j] = t;
                    back[j] = c as u32;
                    heap.push(Visit(t, b));
                }
            }
        }
        (cost, back)
    }

    fn is_wet(&self, p: V3) -> bool {
        self.wet[cell_of(p, CONVEYOR_GRID)]
    }

    /// The path that ends at `to`, eased into a curve that keeps off the land.
    fn path(&self, back: &[u32], to: u32) -> Vec<V3> {
        let mut p = vec![self.dir[to as usize]];
        let mut c = to;
        while back[c as usize] != u32::MAX {
            c = back[c as usize];
            p.push(self.dir[c as usize]);
        }
        p.reverse();
        p
    }

    fn ease(&self, p: Vec<V3>) -> Vec<V3> {
        let mut p = resample(&p);
        self.relax(&mut p, 60);
        self.meander(resample(&p))
    }

    /// Lets a path sway from side to side, where there is room, but at its ends.
    fn meander(&self, p: Vec<V3>) -> Vec<V3> {
        let total = arc(&p);
        let sway = 0.075 * smooth(0.3, 1.2, total);
        // (A whole number of half turns; which way first depends on where it starts.)
        let turns = (total / 0.75).round().max(1.0);
        let side = if (p[0][0] * 37.0 + p[0][2] * 53.0).sin() > 0.0 { 1.0 } else { -1.0 };
        let mut out = p.clone();
        for i in 1..p.len().saturating_sub(1) {
            let t = i as f32 / (p.len() - 1) as f32;
            let d = norm(sub(p[i + 1], p[i - 1]));
            let across = [p[i][1] * d[2] - p[i][2] * d[1], p[i][2] * d[0] - p[i][0] * d[2], p[i][0] * d[1] - p[i][1] * d[0]];
            let k = side * sway * (t * turns * std::f32::consts::PI).sin() * smooth(0.0, 0.15, t.min(1.0 - t));
            // As far as the sea allows, with some water left beyond.
            for part in [1.0, 0.6, 0.3] {
                if self.is_wet(norm(mul_add(p[i], across, k * part * 1.6))) && self.is_wet(norm(mul_add(p[i], across, k * part))) {
                    out[i] = norm(mul_add(p[i], across, k * part));
                    break;
                }
            }
        }
        self.relax(&mut out, 6);
        resample(&out)
    }

    /// Evens out a path between its two ends, off the land.
    fn relax(&self, p: &mut [V3], times: usize) {
        for _ in 0..times {
            let old = p.to_vec();
            for i in 1..p.len().saturating_sub(1) {
                let mid = norm(mul_add(old[i - 1], old[i + 1], 1.0));
                let q = norm(mul_add(old[i], sub(mid, old[i]), 0.7));
                if self.is_wet(q) || !self.is_wet(old[i]) {
                    p[i] = q;
                }
            }
        }
    }

    /// Rounds off the turns where the water of one layer goes over to the other: the end of a
    /// stretch of `a` and the start of one of `b` at the same place.
    fn round_off(&self, a: &mut [Stretch], b: &mut [Stretch]) {
        const N: usize = 9;
        for i in 0..a.len() {
            for j in 0..b.len() {
                let (n, turn) = (a[i].p.len(), b[j].p[0]);
                if n < 3 * N || b[j].p.len() < 3 * N || dist(a[i].p[n - 1], turn) > 1e-4 {
                    continue;
                }
                let mut bend: Vec<V3> = a[i].p[n - N..].iter().chain(&b[j].p[1..N]).copied().collect();
                self.relax(&mut bend, 24);
                a[i].p[n - N..].copy_from_slice(&bend[..N]);
                b[j].p[..N].copy_from_slice(&bend[N - 1..]);
                // The branches that share the place follow.
                for s in a.iter_mut().chain(b.iter_mut()) {
                    let last = s.p.len() - 1;
                    for k in [0, last] {
                        if dist(s.p[k], turn) < 1e-4 {
                            s.p[k] = bend[N - 1];
                        }
                    }
                }
            }
        }
    }
}

fn resample(p: &[V3]) -> Vec<V3> {
    let total: f32 = p.windows(2).map(|w| dist(w[0], w[1])).sum();
    if p.len() < 2 || total < 1e-5 {
        return p.to_vec();
    }
    let n = (total / STEP).ceil().max(2.0) as usize;
    let mut out = vec![p[0]];
    let (mut i, mut done) = (0, 0.0);
    for k in 1..n {
        let want = total * k as f32 / n as f32;
        while i + 2 < p.len() && done + dist(p[i], p[i + 1]) < want {
            done += dist(p[i], p[i + 1]);
            i += 1;
        }
        let t = ((want - done) / dist(p[i], p[i + 1]).max(1e-6)).clamp(0.0, 1.0);
        out.push(norm(mul_add(p[i], sub(p[i + 1], p[i]), t)));
    }
    out.push(p[p.len() - 1]);
    out
}

fn arc(p: &[V3]) -> f32 {
    p.windows(2).map(|w| dist(w[0], w[1])).sum()
}

/// Shares of the water taken by the n sinking places (or upwellings): the first most of it, so
/// that no stretch between two branches ever stands still.
fn share(i: usize, n: usize) -> f32 {
    match (i, n) {
        (_, 1) => 1.0,
        (0, _) => 0.6,
        _ => 0.4 / (n - 1) as f32,
    }
}

impl Conveyor {
    /// No such circulation: seas too warm, too small or missing.
    pub fn none(cells: u32) -> Conveyor {
        let n = (6 * cells * cells) as usize;
        let mut fields = vec![[0.0; 4]; n * 4];
        fields[2 * n..].fill([FAR, 0.0, 0.0, 0.0]);
        Conveyor { fields, strength: 0.0, sinks: Vec::new(), wells: Vec::new() }
    }

    pub fn new(seas: &Seas, cells: u32) -> Conveyor {
        let g = grid(seas);
        let total = g.dir.len();
        let c = seas.climate;
        // The largest sea that holds together.
        let mut part = vec![0u32; total];
        let mut best = (0usize, 0u32);
        let mut id = 0;
        for s in 0..total {
            if part[s] != 0 || !g.wet[s] {
                continue;
            }
            id += 1;
            part[s] = id;
            let mut stack = vec![s];
            let mut size = 0;
            while let Some(k) = stack.pop() {
                size += 1;
                for &j in &g.near[k] {
                    if g.wet[j as usize] && part[j as usize] == 0 {
                        part[j as usize] = id;
                        stack.push(j as usize);
                    }
                }
            }
            if size > best.0 {
                best = (size, id);
            }
        }
        // A sea too small has no room for it.
        if best.0 < total / 25 {
            return Conveyor::none(cells);
        }
        let main: Vec<usize> = (0..total).filter(|&k| part[k] == best.1).collect();

        // How readily the water sinks: cold but not frozen over, in the open, and salty: in a
        // basin with land around it, whose dry winds take the water and leave the salt.
        let cold = |t: f32| smooth(0.45, 0.12, t) * smooth(-0.4, -0.06, t);
        let shut_in = |k: usize| {
            let n = g.dir[k];
            let (mut land, mut all) = (0.0, 0.0f32);
            let (e, u) = axes(n);
            for ring in [0.2f32, 0.4, 0.6] {
                for a in 0..12 {
                    let (s, co) = (a as f32 / 12.0 * std::f32::consts::TAU).sin_cos();
                    let d = norm(mul_add(mul_add(n, e, ring * co), u, ring * s));
                    land += if g.is_wet(d) { 0.0 } else { 1.0 };
                    all += 1.0;
                }
            }
            land / all
        };
        let mut score = vec![0.0f32; total];
        for &k in &main {
            let q = cold(g.temp[k]);
            if q > 0.02 && g.shore[k] >= 2.0 {
                score[k] = q * (0.45 + 1.1 * smooth(0.0, 0.5, shut_in(k)));
            }
        }
        let pick = |score: &[f32], taken: &[u32], apart: f32| {
            main.iter()
                .copied()
                .filter(|&k| taken.iter().all(|&t| dist(g.dir[k], g.dir[t as usize]) > apart))
                .max_by(|&a, &b| score[a].total_cmp(&score[b]).then(b.cmp(&a)))
                .filter(|&k| score[k] > 0.0)
        };
        let Some(first) = pick(&score, &[], 0.0) else { return Conveyor::none(cells) };
        let strength = main.iter().map(|&k| cold(g.temp[k])).fold(0.0, f32::max).clamp(0.0, 1.0);
        if strength < 0.08 {
            return Conveyor::none(cells);
        }
        let mut sinks = vec![first as u32];
        while sinks.len() < 3 {
            match pick(&score, &sinks, 1.1) {
                Some(k) if score[k] > score[first] * 0.55 => sinks.push(k as u32),
                _ => break,
            }
        }

        // It comes up far from there, in mild seas: the farthest by sea.
        let step = |a: usize, b: usize| dist(g.dir[a], g.dir[b]);
        let (away, _) = g.spread(&sinks, &g.efforts(|a, b| step(a, b) * if g.shore[b] < 2.0 { 1.5 } else { 1.0 }));
        let farthest = main.iter().map(|&k| away[k]).fold(0.0, f32::max);
        let warmest = main.iter().map(|&k| g.temp[k]).fold(f32::MIN, f32::max);
        let mut rise = vec![0.0f32; total];
        for &k in &main {
            if g.shore[k] >= 2.0 {
                let lat = g.dir[k][1].abs();
                let mild = smooth(0.0, 0.35, g.temp[k] - warmest + 0.9) * if c.tidal { 1.0 } else { smooth(0.88, 0.7, lat) * smooth(0.0, 0.3, lat + 0.12) };
                rise[k] = away[k] / farthest.max(1e-3) * mild;
            }
        }
        let Some(up) = pick(&rise, &[], 0.0) else { return Conveyor::none(cells) };
        if away[up] < 0.5 {
            return Conveyor::none(cells);
        }
        let mut wells = vec![up as u32];
        while wells.len() < 3 {
            match pick(&rise, &wells, 1.2) {
                Some(k) if rise[k] > rise[up] * 0.5 && away[k] > 0.6 => wells.push(k as u32),
                _ => break,
            }
        }

        // Slow and locked worlds have neither trade winds nor western shores to speak of.
        let turning = if c.tidal { 0.0 } else { smooth(240.0, 48.0, seas.period) };
        // (No sea bed is even: the ways wander a little.)
        let ph = |k: u32| (seas.seed.wrapping_mul(0x9E37_79B9).rotate_left(k * 7) % 6283) as f32 / 1000.0;
        let phases = [ph(0), ph(1), ph(2), ph(3)];
        let uneven = move |n: V3| {
            1.0 + 0.3 * (n[0] * 5.1 + phases[0] + 1.7 * (n[1] * 4.3 + phases[1]).sin()).sin() * (n[2] * 4.7 + phases[2] + 1.3 * (n[0] * 3.9 + phases[3]).sin()).sin()
        };
        let going = |a: usize, b: usize| {
            let (e, n) = axes(g.dir[a]);
            let d = norm(sub(g.dir[b], g.dir[a]));
            (dot(d, e), dot(d, n))
        };
        let deep_effort = |a: usize, b: usize| {
            let (x, y) = going(a, b);
            let lat = g.dir[a][1].abs();
            // Along the western shores from one hemisphere to the other; eastwards round the
            // cold belt where the way is free; hardly along the equator.
            let ns = 1.0 + 0.9 * (1.0 - g.west[b]) * turning;
            let belt = smooth(0.6, 0.8, lat) * smooth(0.97, 0.9, lat);
            let ew = 1.0 + turning * (0.9 * (1.0 - belt) - if x > 0.0 { 0.45 * belt } else { -0.3 * belt });
            step(a, b) * (ns * y * y + ew * x * x) * uneven(g.dir[b]) * if g.shore[b] < 2.0 { 2.2 } else { 1.0 }
        };
        let mut deep = network(&g, &sinks, &wells, &g.efforts(deep_effort));
        // Above: with the trade winds then the westerlies, poleward along the western shores,
        // back along the eastern ones; not under the ice, nor right over the deep current.
        let below: Vec<f32> = {
            let mut v = vec![0.0f32; total];
            for q in deep.iter().flat_map(|s| s.p.iter()) {
                if sinks.iter().chain(&wells).any(|&e| dist(*q, g.dir[e as usize]) < 0.12) {
                    continue;
                }
                for k in 0..total {
                    let d2 = 2.0 - 2.0 * dot(*q, g.dir[k]);
                    if d2 < 0.12 {
                        v[k] = v[k].max((-d2 / 0.02).exp());
                    }
                }
            }
            v
        };
        let top_effort = |a: usize, b: usize| {
            let (x, y) = going(a, b);
            let lat = g.dir[a][1].abs();
            let trades = smooth(0.5, 0.35, lat);
            let west_wind = smooth(0.45, 0.6, lat) * smooth(0.95, 0.85, lat);
            let ew = 1.0 + turning * 0.45 * (if x < 0.0 { -trades + west_wind } else { trades - west_wind });
            let poleward = y * g.dir[a][1] > 0.0;
            let ns = 1.15 - 0.45 * turning * if poleward { g.west[b] } else { g.east[b] };
            let ice = 1.0 + 3.0 * smooth(-0.04, -0.25, g.temp[b]);
            step(a, b) * (ns * y * y + ew * x * x) * ice * uneven(g.dir[b]) * (1.0 + 2.2 * below[b]) * if g.shore[b] < 2.0 { 1.8 } else { 1.0 }
        };
        let mut top = network(&g, &wells, &sinks, &g.efforts(top_effort));
        if deep.is_empty() || top.is_empty() {
            return Conveyor::none(cells);
        }
        g.round_off(&mut deep, &mut top);
        g.round_off(&mut top, &mut deep);
        let place = |v: &[u32]| v.iter().map(|&k| g.dir[k as usize]).collect::<Vec<V3>>();
        let (sinks, wells) = (place(&sinks), place(&wells));
        let fields = paint(seas, &top, &deep, &sinks, &wells, strength, cells);
        Conveyor { fields, strength, sinks, wells }
    }
}

/// Temperature of the sea at n over the year (the settings' scale).
fn sea_temperature(seas: &Seas, n: V3) -> f32 {
    let c = seas.climate;
    if c.tidal {
        let mu = (dot(n, seas.sun) * 0.5 + 0.5).clamp(0.0, 1.0);
        return c.pole_temperature + (c.equator_temperature - c.pole_temperature) * mu.powf(1.6);
    }
    c.equator_temperature + (c.pole_temperature - c.equator_temperature) * n[1].abs().powf(1.4)
}

fn grid(seas: &Seas) -> Grid {
    let n = CONVEYOR_GRID;
    let total = (6 * n * n) as usize;
    let dir: Vec<V3> = (0..total).map(|c| cell_dir(c, n)).collect();
    // (No sea where it has boiled away.)
    let wet: Vec<bool> = seas.water.iter().zip(&dir).map(|(&w, &d)| w > 0.6 && sea_temperature(seas, d) < seas.climate.boiling - 0.1).collect();
    let near: Vec<Vec<u32>> = (0..total)
        .map(|c| {
            let nn = (n * n) as usize;
            let (f, r) = (c / nn, c % nn);
            let (j, i) = ((r / n as usize) as f32, (r % n as usize) as f32);
            let mut v = Vec::with_capacity(8);
            for dj in -1i32..=1 {
                for di in -1i32..=1 {
                    let at = |k: f32, d: i32| (k + d as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                    let b = cell_of(face_point(f, at(i, di), at(j, dj)), n) as u32;
                    if b as usize != c && !v.contains(&b) {
                        v.push(b);
                    }
                }
            }
            v
        })
        .collect();
    let mut shore: Vec<f32> = wet.iter().map(|&w| if w { 99.0 } else { 0.0 }).collect();
    for _ in 0..12 {
        let old = shore.clone();
        for c in 0..total {
            for &b in &near[c] {
                shore[c] = shore[c].min(old[b as usize] + 1.0);
            }
        }
    }
    // Land within some 15 degrees to one side, nearer counting for more, but not right there.
    let side = |c: usize, sign: f32| {
        if !wet[c] {
            return 0.0;
        }
        let (e, _) = axes(dir[c]);
        for k in 1..=12 {
            let a = k as f32 * 0.022;
            if !wet[cell_of(norm(mul_add(dir[c], e, sign * a)), n)] {
                return smooth(0.28, 0.12, a);
            }
        }
        0.0
    };
    let west = (0..total).map(|c| side(c, -1.0)).collect();
    let east = (0..total).map(|c| side(c, 1.0)).collect();
    let temp = dir.iter().map(|&d| sea_temperature(seas, d)).collect();
    Grid { dir, near, wet, shore, west, east, temp }
}

/// The paths that take the water from the places `from` to the places `to`: a trunk between
/// the first of each, which the others join (upstream) and leave (downstream).
fn network(g: &Grid, from: &[u32], to: &[u32], efforts: &[[f32; 8]]) -> Vec<Stretch> {
    let (cost, back) = g.spread(&from[..1], efforts);
    if !cost[to[0] as usize].is_finite() {
        return Vec::new();
    }
    let p = g.ease(g.path(&back, to[0]));
    let n = p.len();
    let mut net = vec![Stretch { p, flow: vec![share(0, from.len()); n], s0: 0.0 }];
    // How far along the trunk a branch curves in before it meets it.
    const LEAD: usize = 5;
    let nearest = |q: V3, p: &[V3]| (0..p.len()).min_by(|&a, &b| dist(q, p[a]).total_cmp(&dist(q, p[b]))).unwrap_or(0);
    for (i, &s) in from.iter().enumerate().skip(1) {
        let (cost, back) = g.spread(&[s], efforts);
        // At the nearest point of it, be it its end, or it would run beside it against the stream.
        let last = net[0].p.len() - 1;
        let Some(j) = (0..=last).min_by(|&a, &b| cost[cell_of(net[0].p[a], CONVEYOR_GRID)].total_cmp(&cost[cell_of(net[0].p[b], CONVEYOR_GRID)])) else { continue };
        let cell = cell_of(net[0].p[j], CONVEYOR_GRID) as u32;
        if !cost[cell as usize].is_finite() {
            continue;
        }
        let mut p = g.path(&back, cell);
        let j = nearest(p[p.len() - 1], &net[0].p);
        let k = (j + LEAD).min(net[0].p.len() - 1);
        p.pop();
        p.push(net[0].p[k]);
        let p = g.ease(p);
        let q = share(i, from.len());
        for f in &mut net[0].flow[k..] {
            *f += q;
        }
        let s0 = net[0].s0 + arc(&net[0].p[..=k]) - arc(&p);
        net.push(Stretch { flow: vec![q; p.len()], p, s0 });
    }
    for (i, &t) in to.iter().enumerate().skip(1) {
        let starts: Vec<u32> = net[0].p.iter().map(|&q| cell_of(q, CONVEYOR_GRID) as u32).filter(|&c| g.wet[c as usize]).collect();
        let (cost, back) = g.spread(&starts, efforts);
        if !cost[t as usize].is_finite() {
            continue;
        }
        let mut p = g.path(&back, t);
        let j = nearest(p[0], &net[0].p);
        let k = j.saturating_sub(LEAD);
        p[0] = net[0].p[k];
        let p = g.ease(p);
        let q = share(i, to.len());
        for f in &mut net[0].flow[k..] {
            *f = (*f - q).max(0.1);
        }
        let s0 = net[0].s0 + arc(&net[0].p[..=k]);
        net.push(Stretch { flow: vec![q; p.len()], p, s0 });
    }
    net
}

/// A short piece of a path, as the fields are painted from it.
struct Piece {
    a: V3,
    b: V3,
    mid: V3,
    dir: V3,
    len: f32,
    s: f32,
    speed: f32,
    warm: f32,
}

fn pieces(net: &[Stretch], ends: &[V3], temperature: impl Fn(V3) -> f32) -> Vec<Piece> {
    let mut out = Vec::new();
    // Water temperature at each point of the trunk, for the branches that leave it.
    let mut trunk: Vec<f32> = Vec::new();
    for (i, st) in net.iter().enumerate() {
        let from = if i == 0 || trunk.is_empty() { None } else { (0..net[0].p.len()).find(|&k| dist(net[0].p[k], st.p[0]) < 0.02).map(|k| trunk[k]) };
        let mut water = from.unwrap_or_else(|| temperature(st.p[0]));
        let mut s = st.s0;
        for k in 0..st.p.len().saturating_sub(1) {
            let (a, b) = (st.p[k], st.p[k + 1]);
            let l = dist(a, b);
            if i == 0 {
                trunk.push(water);
            }
            let mid = norm(mul_add(a, b, 1.0));
            let here = temperature(mid);
            // The water keeps its warmth over some thousands of kilometres.
            water += (here - water) * (1.0 - (-l / 0.5f32).exp());
            // Slack where it wells up and sinks.
            let slack = ends.iter().map(|&e| smooth(0.0, 0.5, dist(e, mid))).fold(1.0, f32::min);
            out.push(Piece { a, b, mid, dir: norm(sub(b, a)), len: l, s, speed: st.flow[k].sqrt() * (0.12 + 0.88 * slack), warm: water - here });
            s += l;
        }
        if i == 0 {
            trunk.push(water);
        }
    }
    out
}

fn paint(seas: &Seas, top: &[Stretch], deep: &[Stretch], sinks: &[V3], wells: &[V3], strength: f32, cells: u32) -> Vec<[f32; 4]> {
    let ends: Vec<V3> = sinks.iter().chain(wells).copied().collect();
    let layers = [pieces(top, &ends, |n| sea_temperature(seas, n)), pieces(deep, &ends, |_| 0.0)];
    let face = (cells * cells) as usize;
    let mut fields = vec![[0.0f32; 4]; face * CONVEYOR_LAYERS as usize];
    let painted = par::make(6 * face, |c| at(cell_dir(c, cells), &layers, sinks, wells, strength));
    for (c, q) in painted.iter().enumerate() {
        for (k, x) in q.iter().enumerate() {
            fields[k * 6 * face + c] = *x;
        }
    }
    fields
}

fn at(n: V3, layers: &[Vec<Piece>; 2], sinks: &[V3], wells: &[V3], strength: f32) -> [[f32; 4]; 4] {
    let mut out = [[0.0f32; 4]; 4];
    let bump = |v: &[V3], w: f32| v.iter().map(|&e| (-(dist(e, n) / w).powi(2)).exp()).fold(0.0, f32::max);
    let (down, up) = (bump(sinks, 0.16), bump(wells, 0.16));
    for (l, pieces) in layers.iter().enumerate() {
        let mut v = [0.0f32; 3];
        let (mut heat, mut heat_w) = (0.0f32, 0.0f32);
        let (mut near, mut s) = (FAR, 0.0f32);
        for p in pieces {
            let c = dot(n, p.mid);
            if c < 0.75 {
                continue;
            }
            let ab = sub(p.b, p.a);
            let t = (dot(sub(n, p.a), ab) / dot(ab, ab).max(1e-9)).clamp(0.0, 1.0);
            let d = len(sub(n, mul_add(p.a, ab, t)));
            if d < near {
                (near, s) = (d, p.s + t * p.len);
            }
            let d2 = 2.0 - 2.0 * c;
            // (Normalised: 1 in the middle of a straight stretch.)
            let g = (-d2 / (WIDTH * WIDTH)).exp() * p.len / (WIDTH * 1.772);
            v = mul_add(v, p.dir, g * p.speed);
            // The warmth spreads wider than the stream: eddies carry it off.
            let wide = 0.17;
            let h = (-d2 / (wide * wide)).exp() * p.len / (wide * 1.772);
            heat += h * p.warm;
            heat_w += h;
        }
        v = mul_add(v, n, -dot(v, n));
        let l1 = len(v);
        let v = v.map(|x| x / l1.max(1.0) * strength);
        let (sn, cs) = (s / PERIOD * std::f32::consts::TAU).sin_cos();
        let warm = (heat / heat_w.max(1.0)).clamp(-0.12, 0.3) * strength;
        out[l] = [v[0], v[1], v[2], if l == 0 { warm } else { (up - down) * strength }];
        out[l + 2] = [near, cs, sn, if l == 0 { down.max(up) } else { strength }];
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::preset::Preset;

    fn lat_lon(d: V3) -> (f32, f32) {
        // (Longitude growing eastwards.)
        (d[1].asin().to_degrees(), d[0].atan2(d[2]).to_degrees())
    }

    /// Two oceans open to a southern one, the first with a cold northern end.
    fn water() -> Vec<f32> {
        (0..(6 * CONVEYOR_GRID * CONVEYOR_GRID) as usize)
            .map(|c| {
                let (la, lo) = lat_lon(cell_dir(c, CONVEYOR_GRID));
                let land = la > -40.0 && ((lo > -100.0 && lo < -50.0) || (lo > 10.0 && lo < 80.0)) || la > 72.0;
                if land { 0.0 } else { 1.0 }
            })
            .collect()
    }

    fn world(equator: f32, pole: f32) -> Conveyor {
        let mut p = Preset::default();
        p.climate.tidal = false;
        (p.climate.equator_temperature, p.climate.pole_temperature) = (equator, pole);
        Conveyor::new(&Seas { water: &water(), climate: &p.climate, period: 24.0, sun: [0.0, 0.0, 1.0], seed: 7 }, 64)
    }

    #[test]
    fn cold_seas_overturn_and_warm_ones_do_not() {
        let w = world(0.95, -0.25);
        assert!(w.strength > 0.5 && !w.sinks.is_empty() && !w.wells.is_empty());
        let warmest = |v: &[V3]| v.iter().map(|d| lat_lon(*d).0.abs()).fold(0.0, f32::max);
        let polar = w.sinks.iter().map(|d| lat_lon(*d).0.abs()).fold(90.0, f32::min);
        assert!(polar > 45.0 && warmest(&w.wells) < 62.0, "{polar} {}", warmest(&w.wells));
        assert!(w.fields.iter().flatten().all(|x| x.is_finite()));
        assert_eq!(world(1.3, 0.8).strength, 0.0);
        // The same seas always give the same circulation.
        assert!(world(0.95, -0.25).fields == w.fields);
    }

    /// No two streams of a layer run side by side in opposite ways.
    #[test]
    fn branches_go_with_the_stream() {
        let p = Preset::default();
        let w = water();
        let g = grid(&Seas { water: &w, climate: &p.climate, period: 24.0, sun: [0.0, 0.0, 1.0], seed: 7 });
        let cell = |la: f32, lo: f32| {
            let ((a, b), (c, d)) = (la.to_radians().sin_cos(), lo.to_radians().sin_cos());
            cell_of([b * c, a, b * d], CONVEYOR_GRID) as u32
        };
        let from = [cell(55.0, -20.0), cell(-60.0, 40.0), cell(50.0, 120.0)];
        let to = [cell(20.0, 170.0), cell(10.0, -30.0)];
        let net = network(&g, &from, &to, &g.efforts(|a, b| dist(g.dir[a], g.dir[b])));
        assert_eq!(net.len(), 4);
        for b in &net[1..] {
            for k in 1..b.p.len() - 1 {
                for j in 1..net[0].p.len() - 1 {
                    if dist(b.p[k], net[0].p[j]) < 0.03 {
                        let way = |p: &[V3], i: usize| norm(sub(p[i + 1], p[i - 1]));
                        assert!(dot(way(&b.p, k), way(&net[0].p, j)) > -0.5);
                    }
                }
            }
        }
    }

    #[test]
    fn currents_keep_to_the_sea() {
        let w = world(0.95, -0.25);
        let (wet, n) = (water(), (6 * 64 * 64) as usize);
        for k in [2, 3] {
            let on = (0..n).filter(|&c| w.fields[k * n + c][0] < 0.02);
            let (all, dry) = on.fold((0, 0), |(a, d), c| (a + 1, d + (wet[c] < 0.5) as usize));
            assert!(all > 100 && dry * 50 < all, "{dry} / {all}");
        }
    }
}
