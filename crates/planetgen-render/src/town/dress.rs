//! What gives the buildings the size of people: handrails and copings along the free edges of their roofs and
//! terraces; at the foot of the walls that rise from a roof, doors, ladders to the next level, rain pipes, cable
//! trays and lockers. All of it follows the edges found in the near mesh of a building; nothing is put askew.
//!
//! What is thin (rails, rungs, cables) is stored as its centre line; how far each corner stands from it goes, in
//! metres, with its light in `part[1]`, and `part[0]` is a hundred more: `built` in ground_trees.wgsl lets it
//! shrink away where it is thinner than a pixel.

use std::collections::HashMap;

use glam::{Vec2, Vec3, vec2, vec3};

use crate::flora::Vertex;
use crate::flora_city::{CityForm, CityMesh, Style, is_small, natural};

/// Most triangles added to a building: once the ladders and doors are there, then the copings, the handrails, the machines.
const FEET: usize = 2_400;
const COPINGS: usize = 3_600;
const RAILS: usize = 11_000;
const MOST: usize = 11_650;
/// The step of the offsets of what is thin, metres (as in ground_trees.wgsl); they go 31 steps each way.
const FINE: f32 = 0.004;
/// The step of the way to the point what is larger goes into (as there too).
const COARSE: f32 = 0.15;
/// Matters (tools/ville/kit.py).
pub(super) const TRIM: f32 = 37.0;
pub(super) const MACHINE: f32 = 38.0;
/// How far in from the edge a handrail stands, and how high, metres.
const INSET: f32 = 0.24;
const HIGH: f32 = 1.05;

/// How a style makes its handrails.
struct Manner {
    round: bool,
    /// Half the width of a post along the edge, across it; how far apart they are.
    post: [f32; 2],
    every: f32,
    /// Half the width and the height of the upper rail; the heights of the others, and half their width.
    top: [f32; 2],
    rails: &'static [f32],
    thin: f32,
}

fn manner(style: Style) -> Manner {
    let bars = |post, every, top, rails, thin| Manner { round: false, post, every, top, rails, thin };
    let tubes = |r: f32, every, rails| Manner { round: true, post: [r, r], every, top: [r, r], rails, thin: 0.016 };
    match style {
        Style::Cleft => bars([0.028, 0.028], 2.0, [0.048, 0.020], &[0.28, 0.62], 0.012),
        Style::Carried => tubes(0.026, 2.0, &[0.38, 0.70]),
        Style::Racks => tubes(0.022, 1.8, &[0.55]),
        Style::Yards => tubes(0.026, 2.2, &[0.38, 0.70]),
        Style::Panes => bars([0.012, 0.036], 1.6, [0.032, 0.016], &[0.25, 0.42, 0.59, 0.76], 0.008),
        Style::Shells => tubes(0.026, 1.5, &[0.35, 0.60]),
        Style::Steel(_) => bars([0.016, 0.040], 2.0, [0.040, 0.020], &[0.36, 0.68], 0.016),
    }
}

pub(super) struct Tri {
    pub(super) p: [Vec3; 3],
    pub(super) n: Vec3,
    pub(super) sky: f32,
}

/// The mesh as it is, in metres, told by where it is seen from above.
pub(super) struct Shape {
    pub(super) tris: Vec<Tri>,
    pub(super) cells: Vec<Vec<u32>>,
    pub(super) side: usize,
    large: f32,
}

impl Shape {
    pub(super) fn new(m: &CityMesh, [large, tall]: [f32; 2]) -> Shape {
        let side = ((large / 2.0) as usize).clamp(16, 128);
        let mut s = Shape { tris: Vec::with_capacity(m.i.len() / 3), cells: vec![Vec::new(); side * side], side, large };
        for t in m.i.chunks_exact(3) {
            let v = [0, 1, 2].map(|k| &m.v[t[k] as usize]);
            let p = v.map(|v| Vec3::from(v.pos) * vec3(large, tall, large));
            let n = (p[1] - p[0]).cross(p[2] - p[0]).normalize_or_zero();
            let (lo, hi) = (p[0].min(p[1]).min(p[2]), p[0].max(p[1]).max(p[2]));
            for z in s.cell(lo.z)..=s.cell(hi.z) {
                for x in s.cell(lo.x)..=s.cell(hi.x) {
                    s.cells[z * side + x].push(s.tris.len() as u32);
                }
            }
            s.tris.push(Tri { p, n, sky: (v[0].part[1] + v[1].part[1] + v[2].part[1]) / 3.0 });
        }
        s
    }

    pub(super) fn cell(&self, x: f32) -> usize {
        (((x / self.large + 0.5) * self.side as f32).max(0.0) as usize).min(self.side - 1)
    }

    /// The heights at which a plumb line goes through it.
    pub(super) fn levels(&self, p: Vec3) -> impl Iterator<Item = f32> {
        self.levels_of(p).map(|l| l.1)
    }

    /// The same, each with the number of its triangle.
    pub(super) fn levels_of(&self, p: Vec3) -> impl Iterator<Item = (usize, f32)> {
        self.cells[self.cell(p.z) * self.side + self.cell(p.x)].iter().filter_map(move |&k| {
            let t = &self.tris[k as usize];
            if t.n.y.abs() < 0.02 {
                return None;
            }
            let side = |a: Vec3, b: Vec3| ((b.z - a.z) * (p.x - a.x) - (b.x - a.x) * (p.z - a.z)) * t.n.y.signum();
            let inside = (0..3).all(|k| side(t.p[k], t.p[(k + 1) % 3]) >= -1e-4);
            inside.then(|| (k as usize, t.p[0].y - ((p.x - t.p[0].x) * t.n.x + (p.z - t.p[0].z) * t.n.z) / t.n.y))
        })
    }

    /// Whether a point is on a level floor with `high` metres of air over it.
    pub(super) fn free(&self, p: Vec3, high: f32) -> bool {
        let mut floor = false;
        for y in self.levels(p) {
            floor |= (y - p.y).abs() < 0.03;
            if y > p.y + 0.04 && y < p.y + high {
                return false;
            }
        }
        floor
    }

    /// How far down the next thing is under a point.
    fn drop(&self, p: Vec3) -> f32 {
        p.y - self.levels(p).filter(|y| *y < p.y + 0.05).fold(-1e3, f32::max)
    }

    /// Whether the wall whose plane goes through `p`, facing `n`, is there, flat and bare.
    pub(super) fn wall(&self, p: Vec3, n: Vec3) -> bool {
        let from = p + n * 0.9;
        let mut near = f32::MAX;
        let mut cells = [p, from].map(|q| self.cell(q.z) * self.side + self.cell(q.x)).to_vec();
        cells.dedup();
        for &k in cells.iter().flat_map(|&c| &self.cells[c]) {
            let t = &self.tris[k as usize];
            let down = t.n.dot(-n);
            if down > -1e-4 {
                continue;
            }
            let far = t.n.dot(t.p[0] - from) / down;
            let q = from - n * far;
            if far > 0.0 && far < near && (0..3).all(|k| (t.p[(k + 1) % 3] - t.p[k]).cross(q - t.p[k]).dot(t.n) >= -1e-4) {
                near = far;
            }
        }
        (near - 0.9).abs() < 0.02
    }
}

/// A side of a roof, the roof on its left: one that ends over the void, or meets a wall.
#[derive(Clone, Copy)]
pub(super) struct Side {
    a: Vec3,
    b: Vec3,
    sky: f32,
    /// How wide the planed edge beyond it is, metres.
    planed: f32,
    /// The matter of the wall there.
    matter: f32,
    /// The roof it is a side of, by number.
    roof: u32,
}

/// A level stretch of roof: metres square, how wide it is where it is least; whether a door opens on it.
pub(super) struct Roof {
    pub(super) area: f32,
    pub(super) wide: f32,
    door: bool,
}

/// Sides that follow one another, straight ones made one.
pub(super) struct Line {
    pub(super) p: Vec<Vec3>,
    pub(super) sky: f32,
    planed: f32,
    pub(super) matter: f32,
    pub(super) roof: u32,
}

impl Line {
    pub(super) fn long(&self) -> f32 {
        self.p.windows(2).map(|w| w[0].distance(w[1])).sum()
    }
}

/// The level sides of its roofs: those over the void, and those at the foot of a wall; then the roofs.
pub(super) fn sides(m: &CityMesh, s: &Shape) -> ([Vec<Side>; 2], Vec<Roof>) {
    let key = |k: u32| m.v[k as usize].pos.map(f32::to_bits);
    let mut across = HashMap::with_capacity(m.i.len());
    for (k, t) in m.i.chunks_exact(3).enumerate() {
        for e in 0..3 {
            across.insert((key(t[e]), key(t[(e + 1) % 3])), (k, (e + 2) % 3));
        }
    }
    // (A roof: the level triangles that share sides.)
    let level = |k: usize| s.tris[k].n.y > 0.9995 && s.tris[k].p[0].y > 3.0;
    let (mut of, mut roofs) = (vec![u32::MAX; s.tris.len()], Vec::new());
    for first in 0..s.tris.len() {
        if of[first] != u32::MAX || !level(first) {
            continue;
        }
        let (mut todo, mut area, mut reach) = (vec![first], 0.0, [[f32::MAX, f32::MIN]; 8]);
        of[first] = roofs.len() as u32;
        while let Some(k) = todo.pop() {
            let (t, p) = (&m.i[3 * k..3 * k + 3], s.tris[k].p);
            area += 0.5 * (p[1] - p[0]).cross(p[2] - p[0]).length();
            for (j, r) in reach.iter_mut().enumerate() {
                let (z, x) = (j as f32 * std::f32::consts::PI / 8.0).sin_cos();
                for q in p {
                    let at = q.x * x + q.z * z;
                    *r = [r[0].min(at), r[1].max(at)];
                }
            }
            for e in 0..3 {
                if let Some(&(other, _)) = across.get(&(key(t[(e + 1) % 3]), key(t[e]))).filter(|o| of[o.0] == u32::MAX && level(o.0)) {
                    of[other] = roofs.len() as u32;
                    todo.push(other);
                }
            }
        }
        roofs.push(Roof { area, wide: reach.iter().map(|r| r[1] - r[0]).fold(f32::MAX, f32::min), door: false });
    }
    let mut out = [Vec::new(), Vec::new()];
    for (k, t) in m.i.chunks_exact(3).enumerate() {
        let own = &s.tris[k];
        if !level(k) {
            continue;
        }
        for e in 0..3 {
            let Some(&(other, third)) = across.get(&(key(t[(e + 1) % 3]), key(t[e]))) else { continue };
            let (n, q) = (s.tris[other].n, s.tris[other].p[third]);
            let (a, b) = (own.p[e], own.p[(e + 1) % 3]);
            if n.y > 0.9995 || a.distance_squared(b) < 1e-4 {
                continue;
            }
            let wall = n.y.abs() < 0.02 && q.y > a.y;
            if !wall && q.y > a.y - 0.01 {
                continue;
            }
            let planed = if n.y > 0.1 { outward(a, b).dot(q - a).max(0.0) } else { 0.0 };
            out[wall as usize].push(Side { a, b, sky: own.sky, planed, matter: m.v[m.i[3 * other] as usize].part[0].floor(), roof: of[k] });
        }
    }
    (out, roofs)
}

/// Out of the roof whose side it is.
pub(super) fn outward(a: Vec3, b: Vec3) -> Vec3 {
    vec3(a.z - b.z, 0.0, b.x - a.x).normalize_or_zero()
}

/// Puts sides end to end; `bends`: lines that turn stay one.
pub(super) fn lines(sides: &[Side], bends: bool) -> Vec<Line> {
    let key = |p: Vec3| p.to_array().map(f32::to_bits);
    let mut from: HashMap<_, Vec<usize>> = HashMap::new();
    let mut ends: HashMap<_, u32> = HashMap::new();
    for (k, s) in sides.iter().enumerate() {
        from.entry(key(s.a)).or_default().push(k);
        *ends.entry(key(s.b)).or_default() += 1;
    }
    let mut used = vec![false; sides.len()];
    let mut out = Vec::new();
    // (From where a line begins; then the rings, which begin nowhere.)
    let starts = (0..sides.len()).filter(|&k| !ends.contains_key(&key(sides[k].a))).chain(0..sides.len());
    for start in starts.collect::<Vec<_>>() {
        let (mut k, mut p) = (start, Vec::<Vec3>::new());
        let (mut sky, mut planed, mut long) = (0.0, f32::MAX, 0.0);
        while !used[k] {
            used[k] = true;
            let s = &sides[k];
            let l = s.a.distance(s.b);
            if p.is_empty() {
                p.push(s.a);
            }
            let n = p.len();
            let way = (s.b - s.a) / l;
            let straight = n > 1 && (p[n - 1] - p[n - 2]).normalize().dot(way) > 0.99995;
            if straight {
                p[n - 1] = s.b;
            } else {
                p.push(s.b);
            }
            (sky, planed, long) = (sky + s.sky * l, planed.min(s.planed), long + l);
            let next = from.get(&key(s.b)).and_then(|f| f.iter().find(|&&j| !used[j]));
            match next {
                Some(&j) if bends || (sides[j].b - sides[j].a).normalize().dot(way) > 0.99995 => k = j,
                _ => break,
            }
        }
        if p.len() > 1 {
            out.push(Line { p, sky: sky / long, planed, matter: sides[start].matter, roof: sides[start].roof });
        }
    }
    out
}

/// The stretches of a line where `good` holds, looked at every metre; none across the gaps (their middles, a
/// ladder's width).
fn stretches(line: &Line, gaps: &[Vec3], good: impl Fn(Vec3, Vec3) -> bool) -> Vec<Line> {
    let mut out: Vec<Line> = Vec::new();
    let mut open = false;
    for w in line.p.windows(2) {
        let (long, way, o) = (w[0].distance(w[1]), (w[1] - w[0]).normalize(), outward(w[0], w[1]));
        let n = long.ceil().max(1.0);
        let mut cuts: Vec<f32> = (0..=n as usize).map(|k| long * k as f32 / n).collect();
        for g in gaps {
            let at = way.dot(*g - w[0]);
            if (*g - w[0] - way * at).length() < 0.6 {
                cuts.retain(|c| (c - at).abs() > 0.4);
                cuts.extend([at - 0.4, at + 0.4].into_iter().filter(|c| (0.0..=long).contains(c)));
            }
        }
        cuts.sort_by(f32::total_cmp);
        let mut fresh = true;
        for c in cuts.windows(2) {
            let (a, b) = (w[0] + way * c[0], w[0] + way * c[1]);
            let m = (a + b) * 0.5;
            if gaps.iter().any(|g| g.distance(m) < 0.3) || !good(m, o) {
                open = false;
                continue;
            }
            if !open {
                out.push(Line { p: vec![a], sky: line.sky, planed: line.planed, matter: line.matter, roof: line.roof });
                (open, fresh) = (true, true);
            }
            let p = &mut out.last_mut().expect("a stretch").p;
            if fresh {
                p.push(b);
            } else {
                *p.last_mut().expect("its end") = b;
            }
            fresh = false;
        }
    }
    out
}

/// The same line with fewer points where it bends little: what is left out was within a hand of it (a rail along a smooth
/// curve would cost as much as ten).
fn eased(p: &[Vec3]) -> Vec<Vec3> {
    let mut out = vec![p[0]];
    let mut from = 0;
    for k in 2..p.len() {
        let way = (p[k] - p[from]).normalize_or_zero();
        if p[from + 1..k].iter().any(|q| (*q - p[from]).cross(way).length() > 0.15) {
            from = k - 1;
            out.push(p[from]);
        }
    }
    out.push(p[p.len() - 1]);
    out
}

/// A line moved into the roof and up; with the planes in which its pieces meet.
fn moved(p: &[Vec3], inward: f32, up: f32) -> Vec<(Vec3, Vec3)> {
    let n = p.len();
    let ring = n > 3 && p[0].distance(p[n - 1]) < 1e-3;
    let way = |k: usize| (p[k + 1] - p[k]).normalize();
    (0..n)
        .map(|k| {
            let before = if k > 0 { way(k - 1) } else if ring { way(n - 2) } else { way(0) };
            let after = if k + 1 < n { way(k) } else if ring { way(0) } else { way(n - 2) };
            let plane = (before + after).normalize_or(after);
            let o = vec3(-plane.z, 0.0, plane.x);
            (p[k] - o * (inward / plane.dot(after).max(0.5)) + Vec3::Y * up, plane)
        })
        .collect()
}

/// Lays bars and boxes in the mesh of a building.
pub(super) struct Smith<'a> {
    pub(super) m: &'a mut CityMesh,
    pub(super) size: Vec3,
    pub(super) sky: f32,
    pub(super) bare: usize,
}

/// How it goes away with the distance: not at all, drawn in to its middle line, down into the roof it lies on, or whole into a
/// point (its foot, less than four metres from any corner).
#[derive(Clone, Copy, PartialEq)]
pub(super) enum Fades {
    Never,
    In,
    Down,
    Into(Vec3),
}

#[derive(Clone, Copy, PartialEq)]
pub(super) enum Cut {
    Flat,
    Round,
}

impl Smith<'_> {
    pub(super) fn spent(&self) -> usize {
        self.m.i.len() / 3 - self.bare
    }

    pub(super) fn put(&mut self, at: Vec3, off: Vec3, normal: Vec3, uv: Vec2, matter: f32, fades: Fades) {
        // (As `house` in ground_city_tones.wgsl tells them: metalwork, or plain pieces of the matter of the wall.)
        let set = if fades == Fades::Down || matter < TRIM { matter - 0.4 } else { matter + 0.4 };
        let storeys = (matter < 33.5 || matter == 39.0) && !matches!(fades, Fades::Into(_));
        let (at, part) = if let Fades::Into(to) = fades {
            let o = ((to - at - off) / COARSE).round().clamp(Vec3::splat(-31.0), Vec3::splat(31.0)) + 32.0;
            (at + off, [200.0 + set, (self.sky * 63.0).round() + 64.0 * (o.x + 64.0 * (o.y + 64.0 * o.z))])
        } else if fades != Fades::Never {
            let (at, off) = if fades == Fades::Down { (at + vec3(off.x, 0.0, off.z), off * Vec3::Y) } else { (at, off) };
            let o = (off / FINE).round().clamp(Vec3::splat(-31.0), Vec3::splat(31.0)) + 32.0;
            // (Four numbers of six bits: a float holds twenty-four.)
            (at, [100.0 + set, (self.sky * 63.0).round() + 64.0 * (o.x + 64.0 * (o.y + 64.0 * o.z))])
        } else {
            (at + off, [set, self.sky])
        };
        self.m.v.push(Vertex { pos: (at / self.size).to_array(), normal: normal.to_array(), part, uv: [uv.x / self.size.x, uv.y / if storeys { self.size.y } else { self.size.x }] });
    }

    /// A bar from `a` to `b`, cut there by planes; `side`: its first axis, `half` how far it goes each way along that one
    /// and along the other. Closed at the end `b` if told.
    pub(super) fn cut_bar(&mut self, [a, b]: [(Vec3, Vec3); 2], side: Vec3, half: [f32; 2], cut: Cut, matter: f32, fades: Fades, shut: bool) {
        let long = a.0.distance(b.0);
        let way = (b.0 - a.0) / long.max(1e-4);
        let u = (side - way * side.dot(way)).normalize();
        let w = way.cross(u);
        let sharp = |o: Vec3, n: Vec3| o - way * (o.dot(n) / way.dot(n));
        let n = if cut == Cut::Round { 6 } else { 4 };
        let ring: Vec<Vec3> = (0..n)
            .map(|k| {
                if cut == Cut::Round {
                    let t = k as f32 * std::f32::consts::TAU / 6.0;
                    return u * (t.cos() * half[0]) + w * (t.sin() * half[1]);
                }
                u * if k == 0 || k == 3 { half[0] } else { -half[0] } + w * if k < 2 { half[1] } else { -half[1] }
            })
            .collect();
        let first = self.m.v.len() as u32;
        if cut == Cut::Round {
            for (k, o) in ring.iter().enumerate() {
                let v = k as f32 * half[0];
                self.put(a.0, sharp(*o, a.1), o.normalize(), vec2(0.0, v), matter, fades);
                self.put(b.0, sharp(*o, b.1), o.normalize(), vec2(long, v), matter, fades);
            }
            for k in 0..6 {
                let (i, j) = (first + 2 * k, first + 2 * ((k + 1) % 6));
                self.m.i.extend([i, j, j + 1, i, j + 1, i + 1]);
            }
        } else {
            for k in 0..4 {
                let (o, q) = (ring[k], ring[(k + 1) % 4]);
                let normal = (o + q).normalize();
                let wide = o.distance(q);
                for (o, v) in [(o, 0.0), (q, wide)] {
                    self.put(a.0, sharp(o, a.1), normal, vec2(0.0, v), matter, fades);
                    self.put(b.0, sharp(o, b.1), normal, vec2(long, v), matter, fades);
                }
                let i = first + 4 * k as u32;
                self.m.i.extend([i, i + 2, i + 3, i, i + 3, i + 1]);
            }
        }
        if shut {
            let first = self.m.v.len() as u32;
            for o in &ring {
                self.put(b.0, *o, way, vec2(u.dot(*o), w.dot(*o)), matter, fades);
            }
            self.m.i.extend((1..n as u32 - 1).flat_map(|k| [first, first + k, first + k + 1]));
        }
    }

    /// What is thin.
    pub(super) fn rod(&mut self, a: Vec3, b: Vec3, side: Vec3, half: [f32; 2], cut: Cut) {
        let n = (b - a).normalize();
        self.cut_bar([(a, n), (b, n)], side, half, cut, TRIM, Fades::In, false);
    }

    /// A box upright on `foot`, `size`: along `side`, up, and across.
    fn case(&mut self, foot: Vec3, side: Vec3, size: Vec3, matter: f32) {
        self.cut_bar([(foot, Vec3::Y), (foot + Vec3::Y * size.y, Vec3::Y)], side, [size.x * 0.5, size.z * 0.5], Cut::Flat, matter, Fades::Never, true);
    }

    /// A box that hangs in the air: closed below as well.
    fn shelf(&mut self, foot: Vec3, side: Vec3, size: Vec3, matter: f32) {
        self.case(foot, side, size, matter);
        let across = side.cross(Vec3::Y);
        let first = self.m.v.len() as u32;
        for (x, z) in [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)] {
            let o = side * (x * size.x * 0.5) + across * (z * size.z * 0.5);
            self.put(foot, o, -Vec3::Y, vec2(x * size.x, z * size.z) * 0.5, matter, Fades::Never);
        }
        self.m.i.extend([0, 1, 2, 0, 2, 3].map(|k| first + k));
    }

    fn along(&mut self, path: &[(Vec3, Vec3)], half: [f32; 2], cut: Cut, fades: Fades) {
        for w in path.windows(2).filter(|w| w[0].0.distance(w[1].0) > 0.01) {
            let side = vec3(w[1].0.z - w[0].0.z, 0.0, w[0].0.x - w[1].0.x);
            self.cut_bar([w[0], w[1]], side, half, cut, TRIM, fades, false);
        }
    }

    /// A handrail along the side of a roof.
    fn rail(&mut self, line: &Line, by: &Manner) {
        self.sky = line.sky;
        let cut = if by.round { Cut::Round } else { Cut::Flat };
        let foot = moved(&line.p, INSET, 0.0);
        let up = |y: f32| foot.iter().map(|(p, n)| (*p + Vec3::Y * y, *n)).collect::<Vec<_>>();
        self.along(&up(HIGH - by.top[1]), by.top, cut, Fades::In);
        for &y in by.rails {
            self.along(&up(y), [by.thin; 2], if by.round { Cut::Round } else { Cut::Flat }, Fades::In);
        }
        // (The board at its foot, so that nothing is kicked over the edge.)
        self.along(&up(0.14), [0.008, 0.072], Cut::Flat, Fades::In);
        // Posts: at the ends and the corners, evenly between them.
        let mut from = 0;
        for k in 1..foot.len() {
            let turns = k + 1 < foot.len() && (foot[k].0 - foot[k - 1].0).normalize().dot((foot[k + 1].0 - foot[k].0).normalize()) > 0.9;
            if turns {
                continue;
            }
            let part = &foot[from..=k];
            let long: f32 = part.windows(2).map(|w| w[0].0.distance(w[1].0)).sum();
            let n = (long / by.every).round().max(1.0) as usize;
            let ring = foot[0].0.distance(foot[foot.len() - 1].0) < 1e-3;
            for j in (from > 0) as usize..=n - (ring && k + 1 == foot.len()) as usize {
                let mut left = long * j as f32 / n as f32;
                let mut w = &part[..2];
                for q in part.windows(2) {
                    w = q;
                    let l = q[0].0.distance(q[1].0);
                    if left <= l + 1e-3 {
                        break;
                    }
                    left -= l;
                }
                let way = (w[1].0 - w[0].0).normalize();
                let p = w[0].0 + way * left.min(w[0].0.distance(w[1].0));
                self.rod(p + Vec3::Y * 0.02, p + Vec3::Y * (HIGH - by.top[1]), way, by.post, Cut::Flat);
            }
            from = k;
        }
    }

    /// A coping over the bare edge, of the matter of the wall: its nose is round, its back slopes into the roof
    /// (or meets the coping of the other side, on what is narrow).
    fn coping(&mut self, line: &Line, inner: f32, narrow: bool) {
        self.sky = line.sky;
        // (Over the planed edge too, unless that is a slope of its own.)
        let (out, low) = if line.planed < 0.45 { (line.planed.min(0.13) + 0.05, line.planed.min(0.06) + 0.10) } else { (0.04, 0.08) };
        // Out of the roof, up; and how the light sees it. (Its middle line lies under the roof: there it goes, far off.)
        let half = std::f32::consts::FRAC_1_SQRT_2;
        let profile = [(out, -low, 1.0, 0.0), (out, -0.012, half, half), (out - 0.07, 0.048, 0.0, 1.0), (-inner, if narrow { 0.048 } else { -0.012 }, 0.0, 1.0)];
        let paths = profile.map(|(x, ..)| moved(&line.p, -x, -0.024));
        for k in 0..line.p.len() - 1 {
            let o = outward(line.p[k], line.p[k + 1]);
            let first = self.m.v.len() as u32;
            let mut across = 0.0;
            for (j, &(x, y, side, up)) in profile.iter().enumerate() {
                if j > 0 {
                    across += vec2(x - profile[j - 1].0, y - profile[j - 1].1).length();
                }
                let along = (line.p[k + 1] - line.p[k]).normalize();
                for e in [k, k + 1] {
                    let at = paths[j][e].0;
                    self.put(at, Vec3::Y * (y + 0.024), o * side + Vec3::Y * up, vec2(along.dot(at - line.p[k]), across), line.matter, Fades::Down);
                }
            }
            self.m.i.extend((0..3).flat_map(|j| [0, 1, 3, 0, 3, 2].map(|c| first + 2 * j + c)));
        }
    }

    /// A ladder up a wall of height `high`, its cage round it if it is long. `n`: out of the wall.
    fn ladder(&mut self, foot: Vec3, n: Vec3, high: f32) {
        let side = n.cross(Vec3::Y);
        let at = |x: f32, y: f32, z: f32| foot + side * x + Vec3::Y * y + n * z;
        let end = high + 1.10;
        for x in [-0.23, 0.23] {
            self.rod(at(x, 0.02, 0.20), at(x, end, 0.20), side, [0.012, 0.032], Cut::Flat);
            // (Over the edge, down to the roof it leads to.)
            self.rod(at(x, end, 0.23), at(x, end, -0.42), side, [0.012, 0.024], Cut::Flat);
            self.rod(at(x, end, -0.40), at(x, high, -0.40), side, [0.012, 0.024], Cut::Flat);
            let k = (high / 2.4).ceil();
            for j in 0..k as usize {
                let y = 0.5 + (high - 0.9) * j as f32 / (k - 1.0).max(1.0);
                self.rod(at(x, y, 0.0), at(x, y, 0.20), side, [0.008, 0.024], Cut::Flat);
            }
        }
        let k = ((high - 0.1) / 0.32).round();
        for j in 1..=k as usize {
            let y = high * j as f32 / k;
            self.rod(at(-0.23, y, 0.20), at(0.23, y, 0.20), n, [0.012; 2], Cut::Flat);
        }
        if high < 3.4 {
            return;
        }
        let hoop = [(-0.23, 0.20), (-0.37, 0.42), (-0.30, 0.78), (0.0, 0.93), (0.30, 0.78), (0.37, 0.42), (0.23, 0.20)];
        let k = ((end - 2.3) / 1.3).ceil();
        for j in 0..=k as usize {
            let y = 2.3 + (end - 2.3) * j as f32 / k;
            for w in hoop.windows(2) {
                self.rod(at(w[0].0, y, w[0].1), at(w[1].0, y, w[1].1), Vec3::Y, [0.024, 0.008], Cut::Flat);
            }
        }
        for (x, z) in &hoop[1..6] {
            self.rod(at(*x, 2.3, *z), at(*x, end, *z), side, [0.012; 2], Cut::Flat);
        }
    }

    /// A door for those who look after the roof: a frame, a leaf, a step, a canopy, a lamp that is off.
    /// `wall`: the matter round it.
    fn door(&mut self, foot: Vec3, n: Vec3, wall: f32) {
        let side = n.cross(Vec3::Y);
        let at = |x: f32, y: f32, z: f32| foot + side * x + Vec3::Y * y + n * z;
        self.case(at(0.0, 0.0, 0.40), side, vec3(1.60, 0.16, 0.80), TRIM);
        // (A plain stretch of wall behind it: windows are only drawn, one may be there.)
        if wall < TRIM {
            self.case(at(0.0, 0.0, 0.0), side, vec3(2.40, 2.95, 0.11), wall);
        }
        self.case(at(0.0, 0.16, 0.0), side, vec3(1.02, 2.10, 0.14), MACHINE);
        for x in [-0.59, 0.59] {
            self.case(at(x, 0.10, 0.0), side, vec3(0.16, 2.18, 0.30), TRIM);
        }
        self.shelf(at(0.0, 2.24, 0.0), side, vec3(1.42, 0.18, 0.36), TRIM);
        self.shelf(at(0.0, 2.58, 0.48), side, vec3(1.90, 0.09, 1.00), TRIM);
        self.shelf(at(0.0, 2.44, 0.18), side, vec3(0.34, 0.10, 0.14), MACHINE);
        // (Two panels in relief, a pull, a plate against kicks.)
        for (y, high) in [(0.52, 0.62), (1.34, 0.72)] {
            self.case(at(-0.03, y, 0.0), side, vec3(0.62, high, 0.172), MACHINE);
        }
        self.case(at(0.0, 0.20, 0.0), side, vec3(0.90, 0.22, 0.160), TRIM);
        self.rod(at(0.36, 1.02, 0.13), at(0.36, 1.42, 0.13), side, [0.016; 2], Cut::Flat);
    }

    /// A rain pipe down a wall, its hopper at the top, a shoe at its foot.
    fn pipe(&mut self, foot: Vec3, n: Vec3, high: f32) {
        let side = n.cross(Vec3::Y);
        let at = |y: f32, z: f32| foot + Vec3::Y * y + n * z;
        self.rod(at(0.32, 0.14), at(high - 0.70, 0.14), side, [0.060; 2], Cut::Round);
        self.rod(at(0.10, 0.36), at(0.36, 0.12), side, [0.060; 2], Cut::Round);
        self.shelf(at(high - 0.75, 0.12), side, vec3(0.36, 0.34, 0.24), TRIM);
        let k = (high / 3.0).ceil() as usize;
        for j in 0..k {
            let y = 0.6 + (high - 1.6) * j as f32 / k as f32;
            self.rod(at(y, 0.12), at(y + 0.06, 0.12), side, [0.088, 0.120], Cut::Flat);
        }
    }

    /// Cables on a tray, on blocks along the foot of a wall.
    fn tray(&mut self, a: Vec3, b: Vec3, n: Vec3) {
        let long = a.distance(b);
        let way = (b - a) / long;
        let (p, q) = (a + n * 0.42 + Vec3::Y * 0.20, b + n * 0.42 + Vec3::Y * 0.20);
        for z in [-0.17, 0.17] {
            self.rod(p + n * z, q + n * z, n, [0.008, 0.044], Cut::Flat);
        }
        let k = (long / 2.0).round().max(1.0) as usize;
        for j in 0..=k {
            let c = a + n * 0.42 + way * (0.12 + (long - 0.24) * j as f32 / k as f32);
            self.case(c - Vec3::Y * 0.02, way, vec3(0.14, 0.18, 0.44), MACHINE);
        }
        for z in [-0.10, -0.03, 0.08] {
            let r = if z > 0.0 { 0.036 } else { 0.024 };
            let up = Vec3::Y * (r - 0.03);
            self.cut_bar([(p + n * z + up, way), (q + n * z + up, way)], n, [r; 2], Cut::Round, TRIM, Fades::In, true);
        }
    }

    /// A machine that breathes for the floors below: on a plinth, a hood on top, a lid at its side.
    fn unit(&mut self, foot: Vec3, way: Vec3, n: Vec3) {
        self.case(foot, way, vec3(1.50, 0.18, 0.90), TRIM);
        self.shelf(foot + Vec3::Y * 0.17, way, vec3(1.70, 1.05, 1.10), MACHINE);
        self.shelf(foot + Vec3::Y * 1.20, way, vec3(1.78, 0.07, 1.18), TRIM);
        self.case(foot + Vec3::Y * 1.26 - way * 0.35, way, vec3(0.74, 0.22, 0.74), TRIM);
        self.case(foot + Vec3::Y * 1.47 - way * 0.35, way, vec3(0.86, 0.06, 0.86), TRIM);
        // (Slats on both sides, between two posts.)
        for z in [-0.56, 0.56] {
            for y in [0.38, 0.52, 0.66, 0.80, 0.94] {
                self.rod(foot + way * -0.66 + n * z + Vec3::Y * y, foot + way * 0.26 + n * z + Vec3::Y * y, n, [0.028, 0.028], Cut::Flat);
            }
            for x in [-0.70, 0.30, 0.80] {
                self.rod(foot + way * x + n * z + Vec3::Y * 0.24, foot + way * x + n * z + Vec3::Y * 1.16, way, [0.032, 0.024], Cut::Flat);
            }
        }
    }

    /// Lockers in a row on a wall.
    fn lockers(&mut self, foot: Vec3, way: Vec3, n: Vec3, many: usize) {
        for k in 0..many {
            let c = foot + way * (k as f32 * 0.92) + n * 0.17;
            self.shelf(c + Vec3::Y * 0.45, way, vec3(0.80, 1.20, 0.34), MACHINE);
            self.shelf(c + Vec3::Y * 1.66 + n * 0.02, way, vec3(0.86, 0.05, 0.42), TRIM);
            self.rod(c + n * 0.18 + way * 0.30 + Vec3::Y * 0.95, c + n * 0.18 + way * 0.30 + Vec3::Y * 1.15, way, [0.016; 2], Cut::Flat);
        }
        // (Their cables come up from below.)
        let c = foot + way * ((many - 1) as f32 * 0.46) + n * 0.10;
        self.rod(c + Vec3::Y * 0.02, c + Vec3::Y * 0.46, way, [0.044; 2], Cut::Round);
    }
}

/// The first ones matter most: long, under the open sky (not down in a street), at the levels round those one lands on.
pub(super) fn sorted(mut lines: Vec<Line>) -> Vec<Line> {
    let last = |l: &Line| {
        let y = l.p[0].y;
        (1.0 - l.sky) * 6.0 + ((35.0 - y).max(0.0) * 2.0 + (y - 110.0).max(0.0)) / 25.0 - l.long().min(120.0) / 50.0
    };
    lines.sort_by(|a, b| last(a).total_cmp(&last(b)));
    lines
}

/// (Not what is small, nor the ports; the square and the slab are made by hand.)
pub fn takes(kind: CityForm) -> bool {
    !is_small(kind as usize) && !crate::flora_city::is_slab(kind as usize) && !matches!(kind, CityForm::Plaza | CityForm::Starport)
}

pub fn dress(m: &mut CityMesh, kind: CityForm, style: Style) {
    let size = natural(kind);
    let s = Shape::new(m, size);
    let ([free, feet], mut roofs) = sides(m, &s);
    let by = manner(style);
    let bare = m.i.len() / 3;
    let mut smith = Smith { m, size: vec3(size[0], size[1], size[0]), sky: 1.0, bare };

    // The feet of the walls: what serves the roof stands along them.
    let feet = sorted(lines(&feet, false).into_iter().filter(|l| l.long() > 1.6).collect());
    let (mut gaps, mut doors): (Vec<Vec3>, Vec<Vec3>) = (Vec::new(), Vec::new());
    let (mut pipes, mut trays) = (0, 0);
    for l in &feet {
        if smith.spent() > FEET {
            break;
        }
        smith.sky = l.sky;
        let (a, b) = (l.p[0], l.p[1]);
        let (long, way, n) = (a.distance(b), (b - a).normalize(), -outward(a, b));
        let at = |x: f32| a + way * x;
        // (How high the wall goes, bare, with nothing before it; none where one cannot stand.)
        let height = |x: f32, half: f32| {
            let p = at(x);
            if ![-half, half].iter().all(|h| [0.25, 0.9, 1.5].iter().all(|z| s.free(p + way * *h + n * *z, 2.6))) {
                return 0.0;
            }
            let mut y = 0.5;
            while y < 40.0 && [-half, half].iter().all(|h| s.wall(p + way * *h + Vec3::Y * y, n)) {
                y += 0.5;
            }
            y - 0.5
        };
        // (Along a parapet there is nothing to serve.)
        if [0.5, 0.2, 0.8].iter().all(|k| height(long * k, 0.2) < 2.2) {
            continue;
        }
        // (The roof it leads to, if the wall goes all the way; over its parapet if it has one.)
        let top = |x: f32, bare: f32| {
            let p = at(x);
            let y = s.levels(p - n * 0.3).filter(|y| *y > p.y + 1.0).fold(f32::MAX, f32::min) - p.y;
            let up = |z: f32| p - n * z + Vec3::Y * (y + 0.1);
            let lands = y < bare + 1.0 && [0.3, 1.0, 1.6].iter().all(|z| s.drop(up(*z)) < 1.6 && s.levels(up(*z)).all(|q| q < p.y + y + 0.1 || q > p.y + y + 2.2));
            (lands && s.levels(p + n * 0.3).all(|q| q < p.y + 0.1 || q > p.y + y + 2.2)).then_some(y)
        };
        let mut taken: Vec<(f32, f32)> = Vec::new();
        let door = [0.5, 0.35, 0.65, 0.2, 0.8].map(|k| long * k).into_iter().find(|&x| x > 1.3 && x < long - 1.3 && doors.iter().all(|d| d.distance(at(x)) > 12.0) && height(x, 1.25) >= 3.0);
        // (Not in rows of windows nor in glass: 33 and 40 on.)
        if let Some(x) = door.filter(|_| doors.len() < 12 && l.matter != 33.0 && l.matter < 40.0) {
            smith.door(at(x), n, l.matter);
            doors.push(at(x));
            roofs[l.roof as usize].door = true;
            taken.push((x - 1.3, x + 1.3));
            if x + 4.6 < long && height(x + 2.6, 1.3) >= 2.5 {
                let many = if x + 5.5 < long { 3 } else { 2 };
                smith.lockers(at(x + 1.75), way, n, many);
                taken.push((x + 1.1, x + 1.4 + many as f32 * 0.92));
            }
        }
        // A ladder a little way from the end, its like nowhere near.
        for x in [long - 1.6, 1.6, long * 0.5] {
            if x < 0.5 || x > long - 0.5 || taken.iter().any(|t| x > t.0 - 0.9 && x < t.1 + 0.9) || gaps.len() > 2 || gaps.iter().any(|g| vec2(g.x - at(x).x, g.z - at(x).z).length() < 15.0) {
                continue;
            }
            if let Some(y) = top(x, height(x, 0.35)).filter(|y| (2.0..16.0).contains(y)) {
                smith.ladder(at(x), n, y);
                gaps.push(at(x) + Vec3::Y * y);
                taken.push((x - 0.6, x + 0.6));
            }
        }
        for x in [0.7, long - 0.7] {
            let y = height(x, 0.2);
            if long > 4.0 && y >= 2.5 && pipes < 16 && taken.iter().all(|t| x < t.0 - 0.3 || x > t.1 + 0.3) {
                pipes += 1;
                smith.pipe(at(x), n, top(x, y).unwrap_or(y));
                taken.push((x - 0.3, x + 0.3));
            }
        }
        // The tray takes the longest stretch that is left.
        taken.extend([(0.0, 0.3), (long - 0.3, long)]);
        taken.sort_by(|a, b| a.0.total_cmp(&b.0));
        // (No longer than two dozen metres of it.)
        if let Some((from, to)) = taken.windows(2).map(|w| (w[0].1 + 0.2, w[1].0 - 0.2)).max_by(|a, b| (a.1 - a.0).total_cmp(&(b.1 - b.0))).map(|(from, to)| (from, to.min(from + 24.0))) {
            let n_ = (to - from).ceil().max(1.0) as usize;
            if to - from > 3.0 && trays < 10 && (0..=n_).all(|k| s.free(at(from + (to - from) * k as f32 / n_ as f32) + n * 0.42, 1.0)) {
                trays += 1;
                smith.tray(at(from), at(to), n);
            }
        }
    }

    // The free edges: copings first, they cost little.
    let edges = sorted(lines(&free, true));
    let wide = |p: Vec3, o: Vec3, to: &[f32], high: f32| to.iter().all(|z| s.free(p - o * *z, high));
    let breadth = |p: Vec3, o: Vec3| (1..17).map(|k| k as f32 * 0.05).take_while(|z| s.free(p - o * *z, 0.3)).last().unwrap_or(0.0);
    for l in &edges {
        // (Looking is what takes time: no further once all is spent.)
        if smith.spent() >= COPINGS {
            break;
        }
        // (A box of machines needs none.)
        let roof = &roofs[l.roof as usize];
        if roof.wide > 1.5 && roof.area < 14.0 {
            continue;
        }
        // (Half of what is narrow: the other side has the other half.)
        let least = std::cell::Cell::new(0.8f32);
        let good = |p: Vec3, o: Vec3| {
            let w = breadth(p, o);
            let good = w > 0.15 && (s.drop(p + o * (0.3 + l.planed.min(0.5))) > 0.25 || s.drop(p + o * 0.8) > 0.25);
            if good { least.set(least.get().min(w)); }
            good
        };
        for l in stretches(l, &[], good) {
            if l.long() > 1.0 && smith.spent() < COPINGS {
                let narrow = least.get() < 0.75;
                smith.coping(&l, if narrow { least.get() * 0.5 } else { 0.38 }, narrow);
            }
        }
    }
    for line in &edges {
        if smith.spent() + 100 > RAILS {
            break;
        }
        // Where people come: roofs wide enough to walk about on, and those a door opens on.
        let roof = &roofs[line.roof as usize];
        if !roof.door && (roof.wide < 6.0 || roof.area < 60.0) {
            continue;
        }
        let over = |a: Vec3, b: Vec3| {
            let n = (a.distance(b) / 1.5).ceil();
            let deep = (0..n as usize).filter(|k| s.drop(a.lerp(b, (*k as f32 + 0.5) / n) + outward(a, b) * 1.2) > 1.2).count();
            deep as f32 >= n * 0.4
        };
        for mut l in stretches(line, &gaps, |p, o| wide(p, o, &[0.1, 0.3, 0.9, 1.6], 1.6)) {
            // From a corner or a wall to another; cut back to the last corner if it would end in the open.
            let held = |p: Vec3, way: Vec3, o: Vec3| gaps.iter().any(|g| g.distance(p) < 0.5) || [0.2, 0.6, 1.1, 1.6].iter().any(|d| s.levels(p + way * *d - o * INSET).any(|y| y > p.y + 0.9 && y < p.y + 60.0));
            let corner = |p: Vec3| line.p.iter().any(|q| q.distance_squared(p) < 1e-4);
            let n = l.p.len();
            if !corner(l.p[n - 1]) && !held(l.p[n - 1], (l.p[n - 1] - l.p[n - 2]).normalize(), outward(l.p[n - 2], l.p[n - 1])) {
                l.p.pop();
            }
            if l.p.len() > 1 && !corner(l.p[0]) && !held(l.p[0], (l.p[0] - l.p[1]).normalize(), outward(l.p[0], l.p[1])) {
                l.p.remove(0);
            }
            // (Nor along a side from which nobody could fall: the ends without a drop go.)
            while l.p.len() > 1 && !over(l.p[l.p.len() - 2], l.p[l.p.len() - 1]) {
                l.p.pop();
            }
            while l.p.len() > 1 && !over(l.p[0], l.p[1]) {
                l.p.remove(0);
            }
            if l.p.len() > 2 {
                l.p = eased(&l.p);
            }
            let long = l.long();
            // (Told before it is made: posts, and the rails between the corners.)
            let cost = (long / by.every + 2.0) * 8.0 + (l.p.len() as f32 - 1.0) * 12.0 * (2 + by.rails.len()) as f32;
            if long > 5.0 && smith.spent() + cost as usize <= RAILS {
                smith.rail(&l, &by);
            }
        }
    }
    // Machines in rows along the edges, a few metres in: where a roof is wide and bare.
    let mut rows: Vec<Vec3> = Vec::new();
    for l in &edges {
        if smith.spent() + 380 > MOST {
            break;
        }
        for w in l.p.windows(2) {
            let (long, way, n) = (w[0].distance(w[1]), (w[1] - w[0]).normalize(), -outward(w[0], w[1]));
            let many = ((long - 6.0) / 2.6).clamp(0.0, 3.0) as usize;
            let c = (w[0] + w[1]) * 0.5 + n * 3.6;
            let spot = |k: usize| c + way * ((k as f32 - (many as f32 - 1.0) * 0.5) * 2.6);
            let bare = |p: Vec3| [-1.2, 0.0, 1.2].iter().all(|x| [-1.1, 0.0, 1.1].iter().all(|z| s.free(p + way * *x + n * *z, 2.5)));
            if many < 2 || smith.spent() + many * 190 > MOST || rows.iter().any(|r| r.distance(c) < 16.0) || !(0..many).all(|k| bare(spot(k))) {
                continue;
            }
            rows.push(c);
            smith.sky = l.sky;
            for k in 0..many {
                smith.unit(spot(k), way, n);
            }
            // (One pipe from the first to the last.)
            let up = n * 0.75 + Vec3::Y * 0.30;
            smith.cut_bar([(spot(0) - way * 0.9 + up, way), (spot(many - 1) + way * 0.9 + up, way)], n, [0.060; 2], Cut::Round, TRIM, Fades::In, true);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{CITY_FORMS, meshes};

    #[test]
    fn dressed() {
        for style in Style::ALL {
            let (mut most, mut bytes, mut railed) = (0, 0, 0);
            for kind in CITY_FORMS.into_iter().filter(|k| takes(*k) && crate::flora_city::is_built(*k as usize, style)) {
                let [mut m, ..] = meshes(kind, style);
                crate::town::rounds::smooth(&mut m, kind, style);
                let (v, i) = (m.v.len(), m.i.len());
                dress(&mut m, kind, style);
                let [large, tall] = natural(kind);
                let more = (m.i.len() - i) / 3;
                (most, bytes, railed) = (more.max(most), bytes + (m.v.len() - v) * size_of::<Vertex>() + more * 12, railed + (more > 500) as usize);
                assert!(more <= 12_000, "{style:?} {kind:?}: {more} triangles more");
                assert!(m.i[i..].iter().all(|k| (v..m.v.len()).contains(&(*k as usize))));
                for q in &m.v[v..] {
                    assert!((Vec3::from(q.normal).length() - 1.0).abs() < 1e-3, "{style:?} {kind:?}: normal {:?}", q.normal);
                    assert!(q.uv.iter().chain(&q.pos).all(|x| x.is_finite()));
                    let out = [(q.pos[0].abs() - 0.5) * large, (q.pos[2].abs() - 0.5) * large, (q.pos[1] - 1.0) * tall - 1.2];
                    assert!(out.iter().all(|o| *o < 0.6), "{style:?} {kind:?}: out of its box by {out:?}");
                }
            }
            println!("{style:?}: {} MB, {most} at most, {railed} well dressed", bytes >> 20);
            assert!(bytes < 120 << 20 && railed > 40);
        }
    }

    /// The first block has handrails: thin things a metre over one of its roofs.
    #[test]
    fn handrails() {
        let [mut m, ..] = meshes(CityForm::Court, Style::Cleft);
        let (s, v) = (Shape::new(&m, natural(CityForm::Court)), m.v.len());
        dress(&mut m, CityForm::Court, Style::Cleft);
        let [large, tall] = natural(CityForm::Court);
        let rails = m.v[v..].iter().filter(|q| q.part[0] > 99.5).map(|q| Vec3::from(q.pos) * vec3(large, tall, large)).filter(|p| (s.drop(*p) - HIGH).abs() < 0.04).count();
        assert!(rails > 500, "{rails}");
    }
}
