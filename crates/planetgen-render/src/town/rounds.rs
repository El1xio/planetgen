//! Makes true curves of what the recipes turned with a dozen sides: round towers, tanks, domes, vaults, chimneys, arches,
//! pipes, rounded corners. At load, near meshes only.
//!
//! The mesh is read as facets (its coplanar triangles) and the folds between them. A run of facets that turn the same way by
//! like angles was round: each is given one or two `Band`s, which tell how far an arc leaves the facet at any of its points.
//! A side shared with a roof, a cornice or a rib moves in the plane of that one, so that what met still meets.
//!
//! The eaves of the great masses, planed once at 45 degrees, are bands too: what leaves them is the moulding of the style.

use glam::{Mat3, Vec2, Vec3, vec2, vec3};
use std::collections::HashMap;
use std::hash::{BuildHasherDefault, Hasher};

use crate::flora::Vertex;
use crate::flora_city::{CityForm, CityMesh, Style, is_small, natural};

/// How far a chord may leave its arc, metres; looser, step by step, where a building would cost too much.
const LEAVES: [f32; 12] = [0.012, 0.016, 0.022, 0.03, 0.04, 0.055, 0.07, 0.09, 0.12, 0.18, 0.3, 1e9];
/// Triangles it may cost, as a part of what there was: as counted beforehand, which is mostly too much, and as they come out.
const MORE: [f32; 2] = [0.66, 0.6];
/// Between two facets of a round (cosine): ten sides at least.
const TURN: [f32; 2] = [0.752, 0.99985];

/// The most an arc may stand over its chord, metres.
const BULGE: f32 = 1.5;
/// A facet of wall as wide as this stays flat, metres: it has room for a front (town/fronts.rs).
const FRONT: f32 = 11.5;

/// (The usual one takes longer than all the rest here.)
#[derive(Default)]
struct Quick(u64);
impl Hasher for Quick {
    fn write(&mut self, bytes: &[u8]) {
        bytes.chunks(4).for_each(|b| self.write_u32(b.iter().fold(0, |x, b| x << 8 | *b as u32)));
    }
    fn write_u32(&mut self, x: u32) {
        self.0 = (self.0.rotate_left(5) ^ x as u64).wrapping_mul(0x517c_c1b7_2722_0a95);
    }
    fn finish(&self) -> u64 {
        self.0 ^ self.0 >> 32
    }
}
type Map<K, V> = HashMap<K, V, BuildHasherDefault<Quick>>;

/// What may be turned over where a curve runs over what is beside it, square metres (twice).
const SPOILT: f32 = 0.3;

const NONE: u32 = u32::MAX;

/// A moulding, from the wall (0) to the roof (1) over a planed eave: how far it leaves the slope at each of its corners, as a
/// part of its width; whether it is round rather than sharp.
struct Moulding {
    at: &'static [[f32; 2]],
    soft: bool,
}

/// (In a corner planed off a square: x out, y up, both 0 to 1, t = (1 - x + y) / 2 and d = (x + y - 1) / 2. Never out of that square.)
fn moulding(style: Style) -> &'static Moulding {
    const fn at(x: f32, y: f32) -> [f32; 2] {
        [(1.0 - x + y) * 0.5, (x + y - 1.0) * 0.5]
    }
    match style {
        // A ledge, a quarter round, a fillet.
        Style::Cleft => &const { Moulding { at: &[at(1.0, 0.0), at(0.84, 0.02), at(0.84, 0.30), at(0.72, 0.56), at(0.50, 0.74), at(0.24, 0.82), at(0.22, 1.0), at(0.0, 1.0)], soft: false } },
        // The rim of the shuttering, and the slab behind it.
        Style::Carried => &const { Moulding { at: &[at(1.0, 0.0), at(1.0, 0.62), at(0.52, 0.66), at(0.50, 1.0), at(0.0, 1.0)], soft: false } },
        // Folded sheet.
        Style::Racks => &const { Moulding { at: &[at(1.0, 0.0), at(0.80, 0.02), at(0.80, 0.96), at(0.0, 1.0)], soft: false } },
        // The flange of a beam.
        Style::Yards => &const { Moulding { at: &[at(1.0, 0.0), at(1.0, 0.34), at(0.70, 0.36), at(0.70, 0.98), at(0.0, 1.0)], soft: false } },
        Style::Panes => &const { Moulding { at: &[at(1.0, 0.0), at(1.0, 0.90), at(0.90, 1.0), at(0.0, 1.0)], soft: false } },
        Style::Shells => &const { Moulding { at: &[at(1.0, 0.0), at(0.966, 0.259), at(0.866, 0.5), at(0.707, 0.707), at(0.5, 0.866), at(0.259, 0.966), at(0.0, 1.0)], soft: true } },
        // A plate a hair behind the other.
        Style::Steel(_) => &const { Moulding { at: &[at(1.0, 0.0), at(1.0, 0.46), at(0.84, 0.48), at(0.82, 0.98), at(0.0, 1.0)], soft: false } },
    }
}

/// Coplanar triangles that hold together.
#[derive(Clone)]
struct Facet {
    n: Vec3,
    c: Vec3,
    /// The bands it has, by number.
    bands: [u32; 2],
    /// It lies on a round and goes along with it.
    rides: bool,
}

/// Where two facets meet.
#[derive(Clone)]
struct Fold {
    of: [u32; 2],
    a: Vec3,
    b: Vec3,
    /// Its angle, below zero in a hollow.
    turn: f32,
}

/// A side of a band: the line it lies along and the way in from it; the folds there, how far the arc leans there.
#[derive(Clone)]
struct Edge {
    at: Vec3,
    way: Vec3,
    folds: Vec<u32>,
    lean: f32,
}

/// A facet as a part of an arc, from one side to the other.
struct Band {
    facet: u32,
    sides: [Edge; 2],
    wide: f32,
    sign: f32,
    /// How many chords stand for it.
    cuts: u32,
    good: bool,
    eave: Option<&'static Moulding>,
}

impl Band {
    fn far(&self, p: Vec3) -> [f32; 2] {
        [0, 1].map(|k| self.sides[k].way.dot(p - self.sides[k].at))
    }
    /// How far across it a point is, 0 to 1, and how wide it is there.
    fn across(&self, p: Vec3) -> (f32, f32) {
        let [a, b] = self.far(p);
        let wide = (a + b).max(1e-4);
        ((a / wide).clamp(0.0, 1.0), wide)
    }
    fn way(&self) -> Vec3 {
        (self.sides[0].way - self.sides[1].way).normalize_or_zero()
    }
    /// Where it is cut, and how near a corner may be to a cut.
    fn levels(&self) -> (impl Iterator<Item = f32> + '_, f32) {
        let n = if self.cuts > 1 { self.eave.map_or(self.cuts as usize, |e| e.at.len() - 1) } else { 1 };
        ((1..n).map(move |k| self.eave.map_or(k as f32 / n as f32, |e| e.at[k][0])), if self.eave.is_some() { 0.004 } else { 0.2 / n as f32 })
    }
    /// The slope of the moulding between its corners k and k + 1; beyond the last, of the wall and of the roof.
    fn slope(&self, k: isize) -> f32 {
        let Some(e) = self.eave else { return 0.0 };
        if k < 0 { return 1.0; }
        let Some([a, b]) = e.at.get(k as usize..k as usize + 2).map(|x| [x[0], x[1]]) else { return -1.0 };
        (b[1] - a[1]) / (b[0] - a[0]).max(1e-3)
    }
    /// How far the arc leaves the facet at a point, and which way its normal leans there (a tangent).
    fn arc(&self, p: Vec3) -> (f32, Vec3) {
        let (t, wide) = self.across(p);
        if let Some(e) = self.eave {
            if self.cuts < 2 { return (0.0, Vec3::ZERO); }
            let k = e.at.windows(2).position(|x| t <= x[1][0]).unwrap_or(e.at.len() - 2);
            return (wide * (e.at[k][1] + (t - e.at[k][0]) * self.slope(k as isize)), Vec3::ZERO);
        }
        let [a, b] = [self.sides[0].lean, self.sides[1].lean];
        let s = 1.0 - t;
        let u = self.way();
        (self.sign * wide * t * s * (a * s + b * t), u * (-self.sign * (a * s * (1.0 - 3.0 * t) + b * t * (2.0 - 3.0 * t)).tan()))
    }
}

struct Rounds {
    facets: Vec<Facet>,
    folds: Vec<Fold>,
    bands: Vec<Band>,
    /// Facets that would swallow what lies on them.
    greedy: Vec<u32>,
}

/// A corner of what is laid anew: where it was, where it goes.
#[derive(Clone, Copy)]
struct Point {
    q: Vec3,
    p: Vec3,
    v: u32,
}

impl Rounds {
    fn of(&self, f: u32) -> impl Iterator<Item = &Band> {
        self.facets[f as usize].bands.into_iter().filter(|b| *b != NONE).map(|b| &self.bands[b as usize])
    }
    fn round(&self, f: u32) -> bool {
        self.facets[f as usize].bands[0] != NONE
    }
    fn linked(&self, f: u32, g: u32) -> bool {
        self.of(f).any(|b| b.sides.iter().flat_map(|s| &s.folds).any(|&e| self.folds[e as usize].of.contains(&g))) && self.round(g)
    }
    /// How far the round leaves a facet, and its normal there.
    fn leaves(&self, f: u32, p: Vec3) -> (f32, Vec3) {
        let n = self.facets[f as usize].n;
        let (d, lean) = self.of(f).map(|b| b.arc(p)).fold((0.0, Vec3::ZERO), |a, b| (a.0 + b.0, a.1 + b.1));
        (d, (n + lean).normalize())
    }
    /// Its normal at a point where the facets `all` meet: the same for those that go on into one another.
    fn normal(&self, f: u32, all: &[u32], p: Vec3) -> Vec3 {
        let mut n = self.leaves(f, p).1;
        for &g in all {
            if g != f && self.linked(f, g) {
                n += self.leaves(g, p).1;
            }
        }
        n.normalize()
    }
    /// How a point moves where the facets `all` meet: onto each of them, as near as can be.
    fn moves(&self, all: &[u32], p: Vec3) -> Vec3 {
        if !all.iter().any(|f| self.round(*f)) {
            return Vec3::ZERO;
        }
        // (Straight out, its thin sides with it.)
        if let Some(&f) = all.iter().find(|f| self.facets[**f as usize].rides) {
            return self.facets[f as usize].n * self.leaves(f, p).0;
        }
        // (Round one way, cut by flat ones: along its axis, so as to stay as far across it.)
        let mut rounds = all.iter().filter(|f| self.round(**f));
        if let (Some(&f), None) = (rounds.next(), rounds.next()) {
            let n = self.facets[f as usize].n;
            let mut moving = self.of(f).filter(|b| b.arc(p).0.abs() > 1e-5);
            if let (Some(band), None) = (moving.next(), moving.next()) {
                let (d, axis) = (n * band.arc(p).0, n.cross(band.way()));
                let flat = || all.iter().filter(|g| **g != f).map(|g| self.facets[*g as usize].n);
                let (over, by) = flat().fold((0.0, 0.0), |s, m| (s.0 + m.dot(d) * m.dot(axis), s.1 + m.dot(axis) * m.dot(axis)));
                let to = d - axis * if by > 0.05 { over / by } else { 0.0 };
                if to.length() < 2.0 * d.length() && flat().all(|m| m.dot(to).abs() < 0.003) {
                    return to;
                }
            }
        }
        let (mut m, mut r, mut most) = (Mat3::from_diagonal(Vec3::splat(2e-3)), Vec3::ZERO, 0.0f32);
        for &f in all {
            let n = self.facets[f as usize].n;
            let d = self.leaves(f, p).0;
            m += Mat3::from_cols(n * n.x, n * n.y, n * n.z);
            r += n * d;
            most = most.max(d.abs());
        }
        if most < 1e-5 { Vec3::ZERO } else { (m.inverse() * r).clamp_length_max(most * 2.0) }
    }
    /// Where a straight line is cut to follow the arcs, as parts of it.
    fn cut(&self, all: &[u32], a: Vec3, b: Vec3, out: &mut Vec<f32>) {
        out.clear();
        for band in all.iter().flat_map(|f| self.of(*f)).filter(|b| b.cuts > 1) {
            let ([a0, a1], [b0, b1], (levels, near)) = (band.far(a), band.far(b), band.levels());
            let (t, s) = (band.across(a).0, band.across(b).0);
            for k in levels {
                if k > t.min(s) + near && k < t.max(s) - near {
                    let (f, g) = (a0 - k * (a0 + a1), b0 - k * (b0 + b1));
                    out.push((f / (f - g)).clamp(0.0, 1.0));
                }
            }
        }
        out.sort_by(f32::total_cmp);
        let long = a.distance(b);
        out.dedup_by(|x, y| (*x - *y) * long < 0.008);
        out.retain(|x| x.min(1.0 - x) * long > 0.004);
    }
}

fn root(of: &mut [u32], mut k: u32) -> u32 {
    while of[k as usize] != k {
        of[k as usize] = of[of[k as usize] as usize];
        k = of[k as usize];
    }
    k
}

/// The sides of the triangles, each once: its ends (the lesser first) and where its triangles are in `list`.
struct Seams {
    ends: Vec<[u32; 2]>,
    first: Vec<u32>,
    list: Vec<u32>,
    /// By triangle and side.
    by: Vec<u32>,
}

impl Seams {
    fn new(t: &[[u32; 3]]) -> Seams {
        let mut all: Vec<(u64, u32)> = Vec::with_capacity(t.len() * 3);
        for (k, t) in t.iter().enumerate() {
            for e in 0..3 {
                let (a, b) = (t[e], t[(e + 1) % 3]);
                all.push(((a.min(b) as u64) << 32 | a.max(b) as u64, (3 * k + e) as u32));
            }
        }
        all.sort_unstable();
        let mut s = Seams { ends: Vec::new(), first: Vec::new(), list: Vec::with_capacity(all.len()), by: vec![0; all.len()] };
        let mut last = u64::MAX;
        for (key, at) in all {
            if key != last {
                last = key;
                s.first.push(s.list.len() as u32);
                s.ends.push([(key >> 32) as u32, key as u32]);
            }
            s.by[at as usize] = s.ends.len() as u32 - 1;
            s.list.push(at);
        }
        s.first.push(s.list.len() as u32);
        s
    }
    fn at(&self, e: usize) -> &[u32] {
        &self.list[self.first[e] as usize..self.first[e + 1] as usize]
    }
}

/// The facets round each corner: where they begin, and they.
fn corners(many: usize, t: &[[u32; 3]], of: &[u32]) -> (Vec<u32>, Vec<u32>) {
    listed(many, t.iter().zip(of).flat_map(|(t, f)| t.map(|v| (v as u64) << 32 | *f as u64)).collect())
}

/// Pairs (the first in the high half) as lists: where that of each first begins, and the seconds.
fn listed(many: usize, mut round: Vec<u64>) -> (Vec<u32>, Vec<u32>) {
    round.sort_unstable();
    round.dedup();
    let mut first = vec![0u32; many + 1];
    for x in &round {
        first[(x >> 32) as usize + 1] += 1;
    }
    for k in 0..many {
        first[k + 1] += first[k];
    }
    (first, round.into_iter().map(|x| x as u32).collect())
}

/// A mesh as it is, in metres.
struct Plain {
    /// Its corners by place alone, and which of them each corner of the mesh is.
    p: Vec<Vec3>,
    at: Vec<u32>,
    t: Vec<[u32; 3]>,
    seams: Seams,
    facets: Vec<Facet>,
    folds: Vec<Fold>,
    /// The folds of each facet; the facet of each triangle.
    has: Vec<Vec<u32>>,
    of: Vec<u32>,
}

/// Two triangles, and on either side of it: no more, no less.
fn pair(t: &[[u32; 3]], seams: &Seams, e: usize) -> Option<[u32; 2]> {
    let s = seams.at(e);
    (s.len() == 2 && t[s[0] as usize / 3][s[0] as usize % 3] != t[s[1] as usize / 3][s[1] as usize % 3]).then(|| [s[0], s[1]])
}

/// Its facets and their folds. `fine`: the step of the grid its corners were packed on, metres.
fn read(m: &CityMesh, size: Vec3, fine: Vec3) -> Plain {
    let mut order: Vec<([u32; 3], u32)> = m.v.iter().zip(0..).map(|(v, k)| (v.pos.map(f32::to_bits), k)).collect();
    order.sort_unstable();
    let (mut own, mut p) = (vec![0u32; m.v.len()], Vec::<Vec3>::new());
    for (k, o) in order.iter().enumerate() {
        if k == 0 || o.0 != order[k - 1].0 {
            p.push(Vec3::from(m.v[o.1 as usize].pos) * size);
        }
        own[o.1 as usize] = p.len() as u32 - 1;
    }
    let t: Vec<[u32; 3]> = m.i.chunks_exact(3).map(|t| [0, 1, 2].map(|k| own[t[k] as usize])).collect();
    let stored: Vec<Vec3> = m.i.chunks_exact(3).map(|t| t.iter().map(|k| Vec3::from(m.v[*k as usize].normal)).sum::<Vec3>().normalize_or(Vec3::Y)).collect();
    let seams = Seams::new(&t);
    let at = |k: usize| t[k].map(|v| p[v as usize]);
    // (A splinter does not know which way it faces: its corners do.)
    let n: Vec<(Vec3, f32)> = (0..t.len()).map(|k| {
        let q = at(k);
        let c = (q[1] - q[0]).cross(q[2] - q[0]);
        let long = (0..3).map(|e| q[e].distance(q[(e + 1) % 3])).fold(0.0, f32::max);
        (if c.length() > 0.03 * long { c.normalize() } else { stored[k] }, c.length() * 0.5)
    }).collect();
    let mut of: Vec<u32> = (0..t.len() as u32).collect();
    let pair = |e: usize| pair(&t, &seams, e);
    for e in 0..seams.ends.len() {
        let Some([a, b]) = pair(e) else { continue };
        let (mut a, mut b) = (a as usize, b as usize);
        if n[a / 3].1 < n[b / 3].1 {
            (a, b) = (b, a);
        }
        let own = n[a / 3].0;
        let off = own.dot(at(b / 3)[(b % 3 + 2) % 3] - at(a / 3)[a % 3]).abs();
        if off < 0.006 + 0.75 * fine.dot(own.abs()) && own.dot(n[b / 3].0) > 0.98 {
            let (x, y) = (root(&mut of, a as u32 / 3), root(&mut of, b as u32 / 3));
            of[x as usize] = y;
        }
    }
    let mut facets: Vec<Facet> = Vec::new();
    let mut area = Vec::new();
    let mut name = vec![NONE; t.len()];
    for k in 0..t.len() {
        let r = root(&mut of, k as u32) as usize;
        if name[r] == NONE {
            name[r] = facets.len() as u32;
            facets.push(Facet { n: Vec3::ZERO, c: Vec3::ZERO, bands: [NONE; 2], rides: false });
            area.push(0.0f32);
        }
        let (f, q, a) = (name[r] as usize, at(k), n[k].1.max(1e-7));
        facets[f].n += n[k].0 * a;
        facets[f].c += (q[0] + q[1] + q[2]) / 3.0 * a;
        area[f] += a;
    }
    for (f, a) in facets.iter_mut().zip(&area) {
        f.n = f.n.normalize_or(Vec3::Y);
        f.c /= *a;
    }
    let of: Vec<u32> = (0..t.len() as u32).map(|k| name[root(&mut of, k) as usize]).collect();

    // The folds.
    let mut some: Vec<(u32, u32, u32)> = Vec::new();
    for e in 0..seams.ends.len() {
        let Some([a, b]) = pair(e) else { continue };
        let (f, g) = (of[a as usize / 3], of[b as usize / 3]);
        let d = facets[f as usize].n.dot(facets[g as usize].n);
        if f != g && d > TURN[0] && d < TURN[1] {
            some.push((f.min(g), f.max(g), e as u32));
        }
    }
    some.sort_unstable();
    let mut folds: Vec<Fold> = Vec::new();
    let mut has: Vec<Vec<u32>> = vec![Vec::new(); facets.len()];
    for s in some.chunk_by(|a, b| (a.0, a.1) == (b.0, b.1)) {
        let ends = |k: usize| seams.ends[s[k].2 as usize].map(|v| p[v as usize]);
        let longest = (0..s.len()).max_by(|a, b| { let l = |k: usize| ends(k)[0].distance(ends(k)[1]); l(*a).total_cmp(&l(*b)) }).unwrap_or(0);
        let [mut a, mut b] = ends(longest);
        let way = (b - a).normalize_or_zero();
        let from = a;
        for q in (0..s.len()).flat_map(ends) {
            if way.dot(q - from) < way.dot(a - from) { a = q; }
            if way.dot(q - from) > way.dot(b - from) { b = q; }
        }
        let (f, g) = (s[0].0, s[0].1);
        // (Which way it turns, by the third corner of the triangle over there.)
        let list = seams.at(s[longest].2 as usize);
        let other = *list.iter().find(|x| of[**x as usize / 3] == g).unwrap_or(&list[0]) as usize;
        let up = facets[f as usize].n.dot(at(other / 3)[(other % 3 + 2) % 3] - a);
        if a.distance(b) < 0.02 {
            continue;
        }
        for x in [f, g] {
            has[x as usize].push(folds.len() as u32);
        }
        folds.push(Fold { of: [f, g], a, b, turn: facets[f as usize].n.dot(facets[g as usize].n).acos() * if up > 0.0 { -1.0 } else { 1.0 } });
    }

    Plain { p, at: own, t, seams, facets, folds, has, of }
}

/// What of it was round; not the facets `spoilt`.
fn bend(plain: &Plain, eave: Option<&'static Moulding>, spoilt: &[u32]) -> Rounds {
    let Plain { p, t, seams, has, of, .. } = plain;
    let (mut facets, folds) = (plain.facets.clone(), plain.folds.clone());
    let at = |k: usize| t[k].map(|v| p[v as usize]);
    let pair = |e: usize| pair(t, seams, e);
    // The bands: two folds of a facet, over against each other, that turn alike.
    let mut bands: Vec<Band> = Vec::new();
    let side = |f: &Facet, e: &Fold| {
        let mut way = f.n.cross(e.b - e.a).normalize_or_zero();
        if way.dot(f.c - e.a) < 0.0 { way = -way; }
        (e.a, way)
    };
    for f in 0..facets.len() {
        if has[f].len() < 2 || has[f].len() > 40 {
            continue;
        }
        let mut found: Vec<(f32, u32, u32)> = Vec::new();
        for (k, &i) in has[f].iter().enumerate() {
            for &j in &has[f][k + 1..] {
                let (a, b) = (&folds[i as usize], &folds[j as usize]);
                let like = a.turn / b.turn;
                let ((pa, wa), (pb, wb)) = (side(&facets[f], a), side(&facets[f], b));
                if !(0.38..2.6).contains(&like) || wa.dot(wb) > -0.8 {
                    continue;
                }
                let far = |w: Vec3, o: Vec3, e: &Fold| w.dot((e.a + e.b) * 0.5 - o);
                if far(wa, pa, b) < 0.01 || far(wb, pb, a) < 0.01 {
                    continue;
                }
                let along = facets[f].n.cross(wa - wb).normalize_or_zero();
                let span = |e: &Fold| { let (x, y) = (along.dot(e.a), along.dot(e.b)); [x.min(y), x.max(y)] };
                let (x, y) = (span(a), span(b));
                let both = (x[1].min(y[1]) - x[0].max(y[0])) / (x[1] - x[0]).min(y[1] - y[0]).max(1e-3);
                if both > 0.3 {
                    found.push((both.min(1.0) * (x[1] - x[0]).min(y[1] - y[0]) * like.min(1.0 / like), i, j));
                }
            }
        }
        found.sort_by(|a, b| b.0.total_cmp(&a.0));
        for (_, i, j) in found {
            let sides = [i, j].map(|e| { let (at, way) = side(&facets[f], &folds[e as usize]); Edge { at, way, folds: vec![e], lean: 0.0 } });
            // (One band to each way across it.)
            let own = facets[f].bands;
            if own[1] != NONE || own[0] != NONE && bands[own[0] as usize].sides[0].way.dot(sides[0].way).abs() > 0.6 {
                continue;
            }
            let mut band = Band { facet: f as u32, sides, wide: 0.0, sign: folds[i as usize].turn.signum(), cuts: 1, good: false, eave: None };
            band.wide = band.far(facets[f].c).iter().sum();
            // (Folds along the same line, with other facets.)
            for &e in has[f].iter().filter(|e| **e != i && **e != j) {
                let x = &folds[e as usize];
                for s in &mut band.sides {
                    if [x.a, x.b].iter().all(|q| s.way.dot(*q - s.at).abs() < 0.02) && x.turn * band.sign > 0.0 {
                        s.folds.push(e);
                    }
                }
            }
            facets[f].bands[(own[0] != NONE) as usize] = bands.len() as u32;
            bands.push(band);
        }
    }
    let mut r = Rounds { facets, folds, bands, greedy: Vec::new() };

    // What goes on from a band over a fold: the band there, and by which of its sides.
    let next = |r: &Rounds, b: u32, e: u32| -> Option<(u32, usize)> {
        let g = r.folds[e as usize].of.into_iter().find(|g| *g != r.bands[b as usize].facet)?;
        r.facets[g as usize].bands.into_iter().filter(|c| *c != NONE).find_map(|c| r.bands[c as usize].sides.iter().position(|s| s.folds.contains(&e)).map(|s| (c, s)))
    };
    // (A flat wall between two rounded corners is no part of them.)
    let flat: Vec<bool> = (0..r.bands.len() as u32).map(|b| {
        let band = &r.bands[b as usize];
        band.sides.iter().any(|s| next(&r, b, s.folds[0]).is_some_and(|(c, _)| band.wide > 2.6 * r.bands[c as usize].wide))
    }).collect();
    let mut good: Vec<Option<f32>> = (0..r.bands.len() as u32).map(|b| {
        if flat[b as usize] {
            return None;
        }
        let turn = |e: u32| r.folds[e as usize].turn.abs();
        let mut turns = Vec::new();
        let mut ends = Vec::new();
        for way in 0..2 {
            let (mut b, mut way) = (b, way);
            for step in 0..6 {
                let e = r.bands[b as usize].sides[way].folds[0];
                turns.push(turn(e));
                match next(&r, b, e).filter(|(c, _)| !flat[*c as usize]) {
                    Some((c, s)) if step < 5 => (b, way) = (c, 1 - s),
                    None => { ends.push(turn(e)); break }
                    _ => break,
                }
            }
        }
        turns.sort_by(f32::total_cmp);
        let middle = turns[turns.len() / 2];
        let full = turns.iter().filter(|x| (0.7..1.45).contains(&(**x / middle))).count();
        (full > 2 || full == 2 && ends.len() == 2 && ends.iter().all(|x| (0.35..0.65).contains(&(x / middle)))).then_some(middle)
    }).collect();
    // Vast facets are what they are; and with them all that goes on from them, or the rim of a deck would leave its wall.
    let bulge: Vec<f32> = r.facets.iter().map(|f| f.bands.iter().filter(|b| **b != NONE).filter_map(|b| good[*b as usize].map(|m| { let wide = r.bands[*b as usize].wide; if wide > FRONT && f.n.y.abs() < 0.24 { BULGE * 1.01 } else { wide * m / 8.0 } })).fold(0.0, f32::max)).collect();
    if bulge.iter().any(|b| *b > BULGE) {
        let mut beside: Vec<Vec<u32>> = vec![Vec::new(); r.facets.len()];
        for e in 0..seams.ends.len() {
            let Some([a, b]) = pair(e) else { continue };
            let (f, g) = (of[a as usize / 3], of[b as usize / 3]);
            // (Over a flat deck too, from its inner rim to its outer one.)
            let next = |f: u32, g: u32| { let (x, y) = (bulge[f as usize], bulge[g as usize]); x > 0.0 && y > 0.0 && x.min(y) > BULGE * 0.2 || x.min(y) == 0.0 && x.max(y) > BULGE * 0.5 };
            if f != g && next(f, g) {
                beside[f as usize].push(g);
                beside[g as usize].push(f);
            }
        }
        let mut seen = vec![false; r.facets.len()];
        let mut todo: Vec<u32> = (0..r.facets.len() as u32).filter(|f| bulge[*f as usize] > BULGE).collect();
        while let Some(f) = todo.pop() {
            if !std::mem::replace(&mut seen[f as usize], true) {
                todo.extend(&beside[f as usize]);
                r.facets[f as usize].bands.iter().filter(|b| **b != NONE).for_each(|b| good[*b as usize] = None);
            }
        }
    }
    for (b, g) in r.bands.iter_mut().zip(&good) {
        b.good = g.is_some();
    }
    // The last facet of an arc that stops short: no wider than the one before it.
    let mut last: Map<u32, (u32, u32, f32)> = Map::default();
    for b in 0..r.bands.len() as u32 {
        let Some(middle) = good[b as usize] else { continue };
        for e in r.bands[b as usize].sides.iter().flat_map(|s| &s.folds) {
            let g = r.folds[*e as usize].of.into_iter().find(|g| *g != r.bands[b as usize].facet).unwrap_or(0);
            let taken = r.facets[g as usize].bands.iter().any(|c| *c != NONE && r.bands[*c as usize].sides.iter().any(|s| s.folds.contains(e)));
            if !taken && r.folds[*e as usize].turn.abs() > 0.75 * middle {
                last.insert(g, (*e, b, 0.0));
            }
        }
    }
    for (k, f) in of.iter().enumerate() {
        if let Some(l) = last.get_mut(f) {
            let (at_, way) = side(&r.facets[*f as usize], &r.folds[l.0 as usize]);
            l.2 = at(k).iter().map(|q| way.dot(*q - at_)).fold(l.2, f32::max);
        }
    }
    let mut last: Vec<_> = last.into_iter().collect();
    last.sort_unstable_by_key(|l| l.0);
    // (Bands that were not good leave their place.)
    for f in 0..r.facets.len() {
        let mut keep = r.facets[f].bands.into_iter().filter(|b| *b != NONE && r.bands[*b as usize].good).collect::<Vec<_>>();
        keep.resize(2, NONE);
        r.facets[f].bands = [keep[0], keep[1]];
    }
    for (g, (e, b, far)) in last {
        let wide = r.bands[b as usize].wide;
        let own = r.facets[g as usize].bands;
        if far > wide * 1.25 || own[1] != NONE {
            continue;
        }
        let (at, way) = side(&r.facets[g as usize], &r.folds[e as usize]);
        if own[0] != NONE && r.bands[own[0] as usize].sides[0].way.dot(way).abs() > 0.6 {
            continue;
        }
        // (It leaves nothing at its far side, whatever is there.)
        let lean = r.folds[e as usize].turn.abs() * far / (far + wide);
        let wide = far.max(0.01);
        let sides = [Edge { at, way, folds: vec![e], lean: 0.0 }, Edge { at: at + way * wide, way: -way, folds: Vec::new(), lean }];
        r.facets[g as usize].bands[(own[0] != NONE) as usize] = r.bands.len() as u32;
        let sign = r.bands[b as usize].sign;
        r.bands.push(Band { facet: g, sides, wide, sign, cuts: 1, good: true, eave: None });
    }
    // What goes on from a round over its edge, facet for facet, is round as well, even where ribs part its facets from one
    // another (the cone over a drum): it takes the planes in which the round has its folds.
    let (first_tri, tris) = listed(r.facets.len(), of.iter().zip(0..).map(|(f, k)| (*f as u64) << 32 | k).collect());
    let facets_dot = |r: &Rounds, f: u32, g: u32| r.facets[f as usize].n.dot(r.facets[g as usize].n).abs();
    let mut borders: Vec<(u32, u32, u32)> = Vec::new();
    for e in 0..seams.ends.len() {
        let Some([a, b]) = pair(e) else { continue };
        let (f, g) = (of[a as usize / 3], of[b as usize / 3]);
        if f != g && (0.15..0.97).contains(&facets_dot(&r, f, g)) {
            borders.extend([(f, g, e as u32), (g, f, e as u32)]);
        }
    }
    borders.sort_unstable();
    let mut found = true;
    while std::mem::take(&mut found) {
        for x in borders.chunk_by(|a, b| (a.0, a.1) == (b.0, b.1)) {
            let (f, g) = (x[0].0, x[0].1);
            if !r.round(f) || r.round(g) || spoilt.contains(&g) {
                continue;
            }
            for own in r.facets[f as usize].bands.into_iter().filter(|b| *b != NONE) {
                let from = &r.bands[own as usize];
                let (mut a, mut b) = ((f32::MAX, Vec3::ZERO), (f32::MIN, Vec3::ZERO));
                for q in x.iter().flat_map(|x| seams.ends[x.2 as usize]).map(|v| p[v as usize]) {
                    let [i, j] = from.far(q);
                    let t = i / (i + j).max(1e-4);
                    if t < a.0 { a = (t, q); }
                    if t > b.0 { b = (t, q); }
                }
                if a.0.abs() > 0.03 || (b.0 - 1.0).abs() > 0.03 {
                    continue;
                }
                let (n, o) = (r.facets[f as usize].n, r.facets[g as usize].n);
                let planes = [0, 1].map(|s| {
                    let side = &from.sides[s];
                    let normal = side.folds.first().and_then(|e| r.folds[*e as usize].of.into_iter().find(|h| *h != f)).map_or(n * side.lean.cos() - side.way * (from.sign * side.lean.sin()), |h| n + r.facets[h as usize].n);
                    normal.cross(n.cross(side.way)).normalize_or_zero()
                });
                let axis = planes[0].cross(planes[1]).normalize_or_zero();
                let out = (n - axis * n.dot(axis)).normalize_or_zero().dot(o) * from.sign;
                let ends = [a.1, b.1];
                let sides = [0, 1].map(|s| {
                    let mut way = o.cross(o.cross(planes[s])).normalize_or_zero();
                    if way.dot(ends[1 - s] - ends[s]) < 0.0 { way = -way; }
                    let folds = has[g as usize].iter().copied().filter(|e| { let x = &r.folds[*e as usize]; [x.a, x.b].iter().all(|q| way.dot(*q - ends[s]).abs() < 0.03) }).collect();
                    Edge { at: ends[s], way, folds, lean: o.dot(planes[s]).abs().min(1.0).asin() }
                });
                let turn = sides[0].lean.max(sides[1].lean) * 2.0;
                let mut band = Band { facet: g, sides, wide: 0.0, sign: out.signum(), cuts: 1, good: true, eave: None };
                band.wide = band.far(r.facets[g as usize].c).iter().sum();
                // (All of it between those planes, or it is a lid.)
                let wide = band.wide;
                if turn.cos() < TURN[0] || turn < 0.015 || out.abs() < 0.15 || wide * turn / 8.0 > BULGE || wide < 0.01 || !tris[first_tri[g as usize] as usize..first_tri[g as usize + 1] as usize].iter().all(|k| at(*k as usize).iter().all(|q| band.far(*q).iter().all(|d| *d > -0.03 * wide - 0.01))) {
                    continue;
                }
                r.facets[g as usize].bands[0] = r.bands.len() as u32;
                r.bands.push(band);
                found = true;
                break;
            }
        }
    }
    // Where a ring of facets stays as it is, the one it borders on does too: their common edge would wave.
    let (first, about) = corners(p.len(), t, of);
    let known = spoilt;
    let mut spoilt = spoilt.to_vec();
    loop {
        let mut todo = std::mem::take(&mut spoilt);
        for v in 0..p.len() {
            let all = &about[first[v] as usize..first[v + 1] as usize];
            if all.len() < 4 || !all.iter().any(|f| r.round(*f)) {
                continue;
            }
            let turns = |f: u32, g: u32| { let (a, b) = (r.facets[f as usize].n, r.facets[g as usize].n); (0.5..TURN[1]).contains(&a.dot(b)).then(|| (a - b).normalize()) };
            for (k, &f) in all.iter().enumerate() {
                for &g in &all[k + 1..] {
                    if !r.linked(f, g) { continue }
                    let Some(own) = turns(f, g) else { continue };
                    // (Where it meets them squarely, or where they are all but one plane, it hardly waves.)
                    let flat = |x: &&u32| !r.round(**x) && facets_dot(&r, f, **x) > 0.35;
                    if all.iter().filter(flat).any(|x| all.iter().filter(flat).any(|y| x < y && r.facets[*x as usize].n.dot(r.facets[*y as usize].n) < 0.9986 && turns(*x, *y).is_some_and(|o| o.dot(own).abs() > 0.9))) {
                        todo.push(f);
                    }
                }
            }
        }
        if todo.is_empty() {
            break;
        }
        while let Some(f) = todo.pop() {
            for b in std::mem::replace(&mut r.facets[f as usize].bands, [NONE; 2]) {
                if b != NONE {
                    r.bands[b as usize].good = false;
                    todo.extend(r.bands[b as usize].sides.iter().flat_map(|s| &s.folds).flat_map(|e| r.folds[*e as usize].of));
                }
            }
        }
    }
    // How each leans at its sides: what a circle through the folds would.
    for b in 0..r.bands.len() as u32 {
        if !r.bands[b as usize].good {
            continue;
        }
        for s in 0..2 {
            let Some(&e) = r.bands[b as usize].sides[s].folds.first() else { continue };
            let turn = r.folds[e as usize].turn.abs();
            let own = r.bands[b as usize].wide;
            r.bands[b as usize].sides[s].lean = match next(&r, b, e) {
                Some((c, _)) => turn * own / (own + r.bands[c as usize].wide),
                // (Into a flat wall: it ends along it.)
                None if good.get(b as usize).copied().flatten().is_none_or(|m| turn < 0.75 * m) => turn,
                None => turn * 0.5,
            };
        }
    }
    // What lies on a round (a strip of light, a band, a window) goes along with it; if it cannot, the round stays as it was.
    let cell = |q: Vec3| (q / 4.0).floor().as_ivec3();
    // (By place: the triangle, its plane, how far the arc leaves it at most.)
    let mut near: Map<[i32; 3], Vec<(u32, Vec3, [f32; 2])>> = Map::default();
    let bulge: Vec<f32> = (0..r.facets.len() as u32).map(|f| r.of(f).map(|b| b.wide * (b.sides[0].lean + b.sides[1].lean) / 7.0).sum()).collect();
    for (k, &f) in of.iter().enumerate() {
        if bulge[f as usize] < 0.02 {
            continue;
        }
        let q = at(k);
        let (n, most) = (r.facets[f as usize].n, bulge[f as usize] + 0.004);
        let (lo, hi) = (cell(q[0].min(q[1]).min(q[2]) + n.min(Vec3::ZERO) * most), cell(q[0].max(q[1]).max(q[2]) + n.max(Vec3::ZERO) * most));
        // (Not under the ground, where nothing is.)
        for x in lo.x..=hi.x {
            for y in lo.y.max(-1)..=hi.y {
                for z in lo.z..=hi.z {
                    near.entry([x, y, z]).or_default().push((k as u32, n, [n.dot(q[0]), most]));
                }
            }
        }
    }
    let mut rides: Vec<(u32, u32)> = Vec::new();
    for (k, &g) in of.iter().enumerate().filter(|_| !near.is_empty()) {
        let q = at(k);
        for p in [(q[0] + q[1] + q[2]) / 3.0, (q[0] + q[1]) / 2.0, (q[1] + q[2]) / 2.0, (q[2] + q[0]) / 2.0] {
            for &(o, n, [on, most]) in near.get(&cell(p).to_array()).into_iter().flatten() {
                let high = n.dot(p) - on;
                if high < 0.004 || high > most {
                    continue;
                }
                let f = of[o as usize];
                if f == g || n.dot(r.facets[g as usize].n) < 0.5 {
                    continue;
                }
                let c = at(o as usize);
                if !(0..3).all(|e| (c[(e + 1) % 3] - c[e]).cross(p - c[e]).dot(n) > 0.0) || r.linked(f, g) {
                    continue;
                }
                if high + r.leaves(g, p).0 < r.leaves(f, p).0 + 0.004 {
                    rides.push((g, f));
                }
            }
        }
    }
    rides.sort_unstable();
    rides.dedup();
    for x in rides.chunk_by(|a, b| a.0 == b.0) {
        let (g, f) = x[0];
        let along = x.len() == 1 && !r.round(g) && r.facets[g as usize].n.dot(r.facets[f as usize].n) > 0.998;
        let all = &tris[first_tri[g as usize] as usize..first_tri[g as usize + 1] as usize];
        if along && r.of(f).all(|b| all.iter().all(|k| at(*k as usize).iter().all(|q| b.far(*q).iter().all(|d| *d > -0.15 * b.wide)))) {
            for (s, b) in r.facets[f as usize].bands.into_iter().enumerate().filter(|b| b.1 != NONE) {
                let b = &r.bands[b as usize];
                let sides = b.sides.each_ref().map(|s| Edge { folds: Vec::new(), ..s.clone() });
                r.facets[g as usize].bands[s] = r.bands.len() as u32;
                r.facets[g as usize].rides = true;
                r.bands.push(Band { facet: g, sides, wide: b.wide, sign: b.sign, cuts: 1, good: true, eave: None });
            }
        } else {
            r.greedy.extend(x.iter().map(|x| x.1));
        }
    }
    // The planed eaves: a wall below, a roof above, level sides.
    let mut eaves: Map<u32, [Option<[Vec3; 2]>; 2]> = Map::default();
    for e in 0..seams.ends.len() {
        let Some(list) = pair(e) else { continue };
        for (x, y) in [(list[0], list[1]), (list[1], list[0])] {
            let (f, g) = (of[x as usize / 3], of[y as usize / 3]);
            let (n, o) = (r.facets[f as usize].n, r.facets[g as usize].n);
            let (wall, roof) = (o.y.abs() < 0.05, o.y > 0.995);
            if !(0.45..0.88).contains(&n.y) || !(wall || roof) || !(0.45..0.88).contains(&n.dot(o)) || (r.facets[g as usize].c - r.facets[f as usize].c).dot(n) > 0.0 {
                continue;
            }
            let own = &mut eaves.entry(f).or_default()[roof as usize];
            let q = seams.ends[e].map(|v| p[v as usize]);
            if (q[0].y - q[1].y).abs() < 0.03 && own.is_none_or(|w| w[0].distance(w[1]) < q[0].distance(q[1])) {
                *own = Some(q);
            }
        }
    }
    let mut eaves: Vec<_> = eaves.into_iter().collect();
    eaves.sort_unstable_by_key(|e| e.0);
    for (f, ends) in eaves.into_iter().filter(|e| eave.is_some() && known.binary_search(&e.0).is_err()) {
        let ([Some(wall), Some(roof)], own) = (ends, r.facets[f as usize].bands) else { continue };
        let line = |q: [Vec3; 2]| { let (at, way) = side(&r.facets[f as usize], &Fold { of: [f, f], a: q[0], b: q[1], turn: 0.0 }); Edge { at, way, folds: Vec::new(), lean: 0.0 } };
        let sides = [line(wall), line(roof)];
        if own[1] != NONE || sides[0].way.dot(sides[1].way) > -0.999 || own[0] != NONE && r.bands[own[0] as usize].sides[0].way.dot(sides[0].way).abs() > 0.6 {
            continue;
        }
        let mut band = Band { facet: f, sides, wide: 0.0, sign: 1.0, cuts: 1, good: true, eave };
        band.wide = band.far(r.facets[f as usize].c).iter().sum();
        if (0.4..1.8).contains(&band.wide) {
            r.facets[f as usize].bands[(own[0] != NONE) as usize] = r.bands.len() as u32;
            r.bands.push(band);
        }
    }
    r
}

/// Lays the triangles of an outline, straight ahead as long as `t` grows on both of its sides.
fn zip(q: &[Point], t: impl Fn(Vec3) -> f32, out: &mut Vec<u32>) {
    let n = q.len();
    let t: Vec<f32> = q.iter().map(|q| t(q.q)).collect();
    let first = (0..n).min_by(|a, b| t[*a].total_cmp(&t[*b])).unwrap_or(0);
    let last = (0..n).max_by(|a, b| t[*a].total_cmp(&t[*b])).unwrap_or(0);
    let (mut a, mut b) = (first, first);
    while a != last || b != last {
        let (x, y) = ((a + 1) % n, (b + n - 1) % n);
        let ahead = if a == last { false } else if b == last || (t[x] - t[y]).abs() > 1e-3 { b == last || t[x] < t[y] } else { q[x].q.distance_squared(q[b].q) < q[y].q.distance_squared(q[a].q) };
        let tri = if ahead { [a, x, b] } else { [a, y, b] };
        if tri[0] != tri[1] && tri[1] != tri[2] && tri[2] != tri[0] {
            out.extend(tri.map(|k| q[k].v));
        }
        if ahead { a = x } else { b = y }
    }
}

/// Lays the triangles of an outline in its plane, whatever its shape, cutting its corners one by one.
fn fill(q: &[Point], n: Vec3, out: &mut Vec<u32>) {
    let e = n.any_orthonormal_vector();
    let g = n.cross(e);
    let mut left: Vec<(Vec2, u32)> = q.iter().map(|q| (vec2(q.p.dot(e), q.p.dot(g)), q.v)).collect();
    let turn = |a: Vec2, b: Vec2, c: Vec2| (b - a).perp_dot(c - a);
    while left.len() > 3 {
        let m = left.len();
        let ear = |k: usize| [left[(k + m - 1) % m].0, left[k].0, left[(k + 1) % m].0];
        let best = (0..m).filter_map(|k| {
            let [a, b, c] = ear(k);
            let high = turn(a, b, c);
            if high <= 1e-7 || left.iter().any(|(p, _)| *p != a && *p != b && *p != c && turn(a, b, *p) >= 0.0 && turn(b, c, *p) >= 0.0 && turn(c, a, *p) >= 0.0) {
                return None;
            }
            // (The fattest first.)
            Some((high / (a.distance_squared(b) + b.distance_squared(c) + c.distance_squared(a)), k))
        }).max_by(|a, b| a.0.total_cmp(&b.0));
        let k = best.map_or(0, |b| b.1);
        out.extend([left[(k + m - 1) % m].1, left[k].1, left[(k + 1) % m].1]);
        left.remove(k);
    }
    out.extend(left.iter().map(|l| l.1));
}

/// Turns the sides between the triangles of a flat facet where the curve of its border has run over some of them. `n`: its
/// normal; `t`: its triangles, by their first index.
fn untangle(i: &mut [u32], t: &[u32], n: Vec3, at: impl Fn(u32) -> Vec3) {
    let over = |a: u32, b: u32, c: u32| (at(b) - at(a)).cross(at(c) - at(a)).dot(n);
    let tri = |i: &[u32], k: u32| [0, 1, 2].map(|e| i[k as usize + e]);
    if t.iter().all(|&k| { let [a, b, c] = tri(i, k); over(a, b, c) > -1e-4 }) {
        return;
    }
    let mut by: Map<(u32, u32), u32> = Map::default();
    for &k in t {
        let c = tri(i, k);
        by.extend((0..3).map(|e| ((c[e], c[(e + 1) % 3]), k)));
    }
    for _ in 0..12 {
        let mut done = true;
        for &k in t {
            for e in 0..3 {
                let own = tri(i, k);
                let (a, b, c) = (own[e], own[(e + 1) % 3], own[(e + 2) % 3]);
                if over(a, b, c) > -1e-4 {
                    break;
                }
                let Some(&o) = by.get(&(b, a)).filter(|o| **o != k) else { continue };
                let Some(d) = tri(i, o).into_iter().find(|v| *v != a && *v != b) else { continue };
                if over(a, d, c).abs() + over(d, b, c).abs() < over(a, b, c).abs() + over(b, a, d).abs() - 1e-4 {
                    by.remove(&(a, b));
                    by.remove(&(b, a));
                    for (k, t) in [(k, [a, d, c]), (o, [d, b, c])] {
                        i[k as usize..k as usize + 3].copy_from_slice(&t);
                        by.extend((0..3).map(|e| ((t[e], t[(e + 1) % 3]), k)));
                    }
                    done = false;
                    break;
                }
            }
        }
        if done {
            break;
        }
    }
}

pub fn takes(kind: CityForm) -> bool {
    !is_small(kind as usize)
}

pub fn smooth(m: &mut CityMesh, kind: CityForm, style: Style) {
    // (Where a curve runs over what is beside it, that one is left as it was, and all begins again.)
    let mut spoilt = Vec::new();
    let [large, tall] = natural(kind);
    let size = vec3(large, tall, large);
    let plain = read(m, size, vec3(large / 65536.0, tall / 40960.0, large / 65536.0));
    // (What carries a port is hollow, and walked on.)
    let eave = (kind != CityForm::Starport).then(|| moulding(style));
    let many = m.i.len();
    let mut loose = 0;
    let mut turn = 0;
    loop {
        let mut r = bend(&plain, eave, &spoilt);
        if !r.greedy.is_empty() && turn < 4 {
            spoilt.append(&mut r.greedy);
            spoilt.sort_unstable();
            turn += 1;
            continue;
        }
        if r.facets.iter().all(|f| f.bands[0] == NONE) {
            return;
        }
        let bare = (m.v.len(), m.i.clone());
        let more = curved(m, size, &plain, r, &mut loose);
        if m.i.len() as f32 > many as f32 * (1.0 + MORE[1]) && loose + 1 < LEAVES.len() {
            loose += 1;
        } else if more.is_empty() || turn == 4 {
            break;
        } else {
            spoilt.extend(more);
            spoilt.sort_unstable();
            turn += 1;
        }
        m.v.truncate(bare.0);
        m.i = bare.1;
    }
    // The corners nothing uses any more.
    let mut to = vec![NONE; m.v.len()];
    let mut v = Vec::with_capacity(m.v.len());
    for i in &mut m.i {
        let k = *i as usize;
        if to[k] == NONE {
            to[k] = v.len() as u32;
            v.push(m.v[k]);
        }
        *i = to[k];
    }
    m.v = v;
}

/// Lays the curves, as near as `loose` lets them be (it tells which of LEAVES would do); the facets where they run over something.
fn curved(m: &mut CityMesh, size: Vec3, plain: &Plain, mut r: Rounds, loose: &mut usize) -> Vec<u32> {
    let Plain { p, at, t, seams, of, .. } = plain;
    // The facets round each corner; and the sides that may be cut.
    let (first, round) = corners(p.len(), t, of);
    let about = |v: u32| &round[first[v as usize] as usize..first[v as usize + 1] as usize];
    let beside = |e: usize, all: &mut Vec<u32>| {
        all.clear();
        all.extend(seams.at(e).iter().map(|x| of[*x as usize / 3]));
        all.sort_unstable();
        all.dedup();
    };
    let (mut all, mut cuts) = (Vec::new(), Vec::new());
    let bent: Vec<u32> = (0..seams.ends.len() as u32).filter(|e| { beside(*e as usize, &mut all); all.iter().any(|f| r.round(*f)) }).collect();
    for (k, leave) in LEAVES.into_iter().enumerate().skip(*loose) {
        *loose = k;
        for b in r.bands.iter_mut() {
            if let Some(e) = b.eave {
                b.cuts = if leave < 0.05 { e.at.len() as u32 - 1 } else { 1 };
                continue;
            }
            let lean = b.sides[0].lean + b.sides[1].lean;
            let n = (b.wide * lean / 8.0 / leave).sqrt().max(if b.wide > 0.12 && leave < 0.05 { lean / 0.45 } else { 0.0 });
            b.cuts = [1, 2, 3, 4, 6, 8, 12, 16].into_iter().find(|c| n <= *c as f32 * 1.1).unwrap_or(16);
        }
        // (Within what is round both ways, then along the sides.)
        let mut more: usize = r.facets.iter().filter(|f| f.bands[1] != NONE).map(|f| f.bands.map(|b| r.bands[b as usize].cuts as usize - 1)).map(|[a, b]| 2 * a * b).sum();
        for &e in &bent {
            beside(e as usize, &mut all);
            let [a, b] = seams.ends[e as usize].map(|v| p[v as usize]);
            r.cut(&all, a, b, &mut cuts);
            // (A diagonal goes away: its two triangles are laid as one.)
            more += cuts.len() * if all.len() == 1 { 1 } else { seams.at(e as usize).len() };
        }
        if more as f32 <= t.len() as f32 * MORE[0] {
            break;
        }
    }

    // Where all goes: the corners, then the cuts.
    let moved: Vec<Vec3> = (0..p.len() as u32).map(|v| p[v as usize] + r.moves(about(v), p[v as usize])).collect();
    let mut split: Vec<Vec<(f32, Vec3)>> = vec![Vec::new(); seams.ends.len()];
    for &e in &bent {
        beside(e as usize, &mut all);
        let [a, b] = seams.ends[e as usize].map(|v| p[v as usize]);
        r.cut(&all, a, b, &mut cuts);
        if !cuts.is_empty() {
            split[e as usize] = cuts.iter().map(|s| { let q = a.lerp(b, *s); (*s, q + r.moves(&all, q)) }).collect();
        }
    }

    let old = std::mem::take(&mut m.i);
    let mut out: Vec<u32> = Vec::with_capacity(old.len() * 3 / 2);
    let mut corners: Map<(u32, u32), u32> = Map::default();
    let mut middles: Map<(u32, u32, u32), u32> = Map::default();
    let mut faces: Map<(u32, [i32; 3]), u32> = Map::default();
    // Where the new corners of flat facets come from: a corner, or a side. And the facets where a curve runs over something.
    let mut made: Map<u32, (u32, bool)> = Map::default();
    let mut over: Vec<u32> = Vec::new();
    let mut done = vec![false; t.len()];
    let own = |k: usize| [0, 1, 2].map(|e| old[3 * k + e]);
    let mut outline: Vec<Point> = Vec::new();
    // The triangles of the flat facets: facet, first index, whether something in them moved.
    let mut flat: Vec<(u32, u32, bool)> = Vec::new();
    // (Which triangles have something to say.)
    for k in 0..t.len() {
        let f = of[k];
        let is_round = r.round(f);
        let touched = is_round || (0..3).any(|e| !split[seams.by[3 * k + e] as usize].is_empty()) || t[k].iter().any(|v| moved[*v as usize] != p[*v as usize]);
        if done[k] {
            continue;
        }
        if !is_round {
            flat.push((f, out.len() as u32, touched));
        }
        if !touched {
            out.extend(own(k));
            continue;
        }
        done[k] = true;
        // The outline: a triangle, or two of a round that share a side as long as any.
        let mut sides: Vec<(usize, usize)> = (0..3).map(|e| (k, e)).collect();
        if is_round {
            let long = |e: usize| p[t[k][e] as usize].distance_squared(p[t[k][(e + 1) % 3] as usize]);
            let mut by = [0, 1, 2];
            by.sort_by(|a, b| long(*b).total_cmp(&long(*a)));
            for e in by {
                let list = seams.at(seams.by[3 * k + e] as usize);
                let Some(&o) = list.iter().find(|o| **o as usize / 3 != k) else { continue };
                let (j, o) = (o as usize / 3, o as usize % 3);
                let (a, b) = (own(k), own(j));
                if list.len() != 2 || done[j] || of[j] != f || a[e] != b[(o + 1) % 3] || a[(e + 1) % 3] != b[o] {
                    continue;
                }
                let four = [(k, (e + 1) % 3), (k, (e + 2) % 3), (j, (o + 1) % 3), (j, (o + 2) % 3)];
                let q = four.map(|(k, e)| p[t[k][e] as usize]);
                let n = r.facets[f as usize].n;
                if (0..4).all(|i| { let (x, y) = (q[(i + 1) % 4] - q[i], q[(i + 2) % 4] - q[(i + 1) % 4]); x.cross(y).dot(n) > 0.05 * x.length() * y.length() }) {
                    done[j] = true;
                    sides = four.to_vec();
                    break;
                }
            }
        }
        outline.clear();
        let n = r.facets[f as usize].n;
        for (k, e) in &sides {
            let (a, b) = (own(*k)[*e], own(*k)[(*e + 1) % 3]);
            let (wa, wb) = (t[*k][*e], t[*k][(*e + 1) % 3]);
            // The normal of a corner: that of the round there, with what the one it had leant the other way (a planed edge, a
            // round of too few sides to be one).
            let normal = |m: &CityMesh, v: u32, w: u32| -> Vec3 {
                let was = Vec3::from(m.v[v as usize].normal);
                if !is_round {
                    return was;
                }
                let up = was.dot(n);
                let lean = r.of(f).fold(was - n * up, |lean, b| { let u = b.way(); lean - u * lean.dot(u) });
                (r.normal(f, about(w), p[w as usize]) * up.max(0.05) + lean).normalize()
            };
            // (What lies flat is unwrapped by where it is: moved in its plane, its uv go along.)
            let uv = |m: &CityMesh, q: Vec3, else_: Vec2| -> Vec2 {
                let c = t[*k].map(|v| p[v as usize]);
                let (x, y, d) = (c[1] - c[0], c[2] - c[0], q - c[0]);
                let over = x.cross(y).dot(n);
                if is_round || over.abs() < 0.02 * x.length().max(y.length()) {
                    return else_;
                }
                let u = own(*k).map(|v| Vec2::from(m.v[v as usize].uv));
                u[0] + (u[1] - u[0]) * (d.cross(y).dot(n) / over) + (u[2] - u[0]) * (x.cross(d).dot(n) / over)
            };
            let v = match corners.get(&(a, f)) {
                Some(v) => *v,
                None if !is_round && moved[wa as usize] == p[wa as usize] => a,
                None => {
                    let mut v = m.v[a as usize];
                    v.normal = normal(m, a, wa).to_array();
                    if moved[wa as usize] != p[wa as usize] {
                        v.pos = (moved[wa as usize] / size).to_array();
                        v.uv = uv(m, moved[wa as usize], v.uv.into()).to_array();
                    }
                    m.v.push(v);
                    if !is_round { made.insert(m.v.len() as u32 - 1, (wa, false)); }
                    corners.insert((a, f), m.v.len() as u32 - 1);
                    m.v.len() as u32 - 1
                }
            };
            outline.push(Point { q: p[wa as usize], p: moved[wa as usize], v });
            let seam = seams.by[3 * k + e];
            let list = &split[seam as usize];
            if list.is_empty() {
                continue;
            }
            // (Step by step from this corner to the next.)
            let step = |i: usize| if wa < wb { list[i] } else { let (s, to) = list[list.len() - 1 - i]; (1.0 - s, to) };
            let from = match middles.get(&(a.min(b), a.max(b), f)) {
                Some(from) => *from,
                None => {
                    let from = m.v.len() as u32;
                    beside(seam as usize, &mut all);
                    let (na, nb) = (normal(m, a, wa), normal(m, b, wb));
                    let (oa, ob) = if is_round { (na - r.normal(f, about(wa), p[wa as usize]), nb - r.normal(f, about(wb), p[wb as usize])) } else { (na, nb) };
                    // (Laid down from the lesser corner to the other.)
                    let (va, vb) = (m.v[a as usize], m.v[b as usize]);
                    for j in 0..list.len() {
                        let (s, to) = step(if a < b { j } else { list.len() - 1 - j });
                        let q = p[wa as usize].lerp(p[wb as usize], s);
                        let normal = (oa.lerp(ob, s) + if is_round { r.normal(f, &all, q) } else { Vec3::ZERO }).normalize_or(n);
                        let sky = va.part[1] + (vb.part[1] - va.part[1]) * s;
                        let u = uv(m, to, Vec2::from(va.uv).lerp(vb.uv.into(), s));
                        m.v.push(Vertex { pos: (to / size).to_array(), normal: normal.to_array(), part: [va.part[0], sky], uv: u.to_array() });
                        if !is_round { made.insert(m.v.len() as u32 - 1, (seam, true)); }
                    }
                    middles.insert((a.min(b), a.max(b), f), from);
                    from
                }
            };
            for i in 0..list.len() {
                let (s, to) = step(i);
                outline.push(Point { q: p[wa as usize].lerp(p[wb as usize], s), p: to, v: from + if a < b { i } else { list.len() - 1 - i } as u32 });
            }
        }
        if !is_round {
            fill(&outline, n, &mut out);
            let from = flat.last().map_or(0, |l| l.1);
            flat.extend((from + 3..out.len() as u32).step_by(3).map(|k| (f, k, true)));
            continue;
        }
        let bands = r.facets[f as usize].bands;
        let one = &r.bands[bands[0] as usize];
        let two = (bands[1] != NONE).then(|| &r.bands[bands[1] as usize]).filter(|b| b.cuts > 1);
        let eave = [Some(one), two].into_iter().flatten().find(|b| b.eave.is_some() && b.cuts > 1);
        // (A moulding has the normal of each of its faces.)
        let mut lay = |m: &mut CityMesh, q: &[Point]| {
            let from = out.len();
            zip(q, |q| one.across(q).0, &mut out);
            if out[from..].chunks_exact(3).any(|t| {
                let v = [0, 1, 2].map(|k| m.v[t[k] as usize]);
                let q = v.map(|v| Vec3::from(v.pos) * size);
                (q[1] - q[0]).cross(q[2] - q[0]).dot(v.iter().map(|v| Vec3::from(v.normal)).sum::<Vec3>().normalize_or_zero()) < -SPOILT
            }) {
                over.push(f);
            }
            let Some((b, e)) = eave.and_then(|b| b.eave.map(|e| (b, e))) else { return };
            let u = b.way();
            for t in out[from..].chunks_exact_mut(3) {
                let at = [0, 1, 2].map(|k| q.iter().find(|q| q.v == t[k]).map_or(Vec3::ZERO, |q| q.q));
                let across = at.map(|q| b.across(q).0);
                let middle = (across[0] + across[1] + across[2]) / 3.0;
                let face = e.at.windows(2).position(|x| middle <= x[1][0]).unwrap_or(e.at.len() - 2) as isize;
                for k in 0..3 {
                    let base = r.leaves(f, at[k]).1;
                    let of = |face: isize| (base - u * b.slope(face)).normalize();
                    let own = of(face);
                    let normal = if !e.soft { own } else if across[k] < middle { (own + of(face - 1)).normalize() } else { (own + of(face + 1)).normalize() };
                    let mut v = m.v[t[k] as usize];
                    v.normal = normal.to_array();
                    t[k] = *faces.entry((t[k], normal.to_array().map(|x| (x * 500.0) as i32))).or_insert_with(|| { m.v.push(v); m.v.len() as u32 - 1 });
                }
            }
        };
        let Some(two) = two else {
            lay(m, &outline);
            continue;
        };
        // Round both ways: cut across in slices first.
        let mut rest = outline.clone();
        let (levels, near) = two.levels();
        for level in levels {
            let far: Vec<f32> = rest.iter().map(|q| two.across(q.q).0).collect();
            let n = rest.len();
            let low = (0..n).min_by(|a, b| far[*a].total_cmp(&far[*b])).unwrap_or(0);
            let high = (0..n).max_by(|a, b| far[*a].total_cmp(&far[*b])).unwrap_or(0);
            // (On the way up, and on the way down: the corner nearest to that level.)
            let nearest = |from: usize, to: usize| {
                let count = (to + n - from) % n;
                (0..=count).map(|k| (from + k) % n).min_by(|a, b| (far[*a] - level).abs().total_cmp(&(far[*b] - level).abs())).unwrap_or(from)
            };
            let (a, b) = (nearest(low, high), nearest(high, low));
            let room = |a: usize, b: usize| (b + n - a) % n;
            if (far[a] - level).abs().max((far[b] - level).abs()) > near * 1.5 || room(a, b) < 2 || room(b, a) < 2 {
                continue;
            }
            // From a to b through the facet.
            r.cut(&[f], rest[a].q, rest[b].q, &mut cuts);
            let across: Vec<Point> = cuts.iter().map(|s| {
                let q = rest[a].q.lerp(rest[b].q, *s);
                let (d, normal) = r.leaves(f, q);
                let to = q + r.facets[f as usize].n * d;
                let (va, vb) = (m.v[rest[a].v as usize], m.v[rest[b].v as usize]);
                let mix = |x: f32, y: f32| x + (y - x) * s;
                m.v.push(Vertex { pos: (to / size).to_array(), normal: normal.to_array(), part: [va.part[0], mix(va.part[1], vb.part[1])], uv: [mix(va.uv[0], vb.uv[0]), mix(va.uv[1], vb.uv[1])] });
                Point { q, p: to, v: m.v.len() as u32 - 1 }
            }).collect();
            // What lies under the level: from b round by the lowest to a, then across.
            let mut under: Vec<Point> = (0..=room(b, a)).map(|k| rest[(b + k) % n]).collect();
            under.extend(&across);
            let mut over: Vec<Point> = (0..=room(a, b)).map(|k| rest[(a + k) % n]).collect();
            over.extend(across.iter().rev());
            lay(m, &under);
            rest = over;
        }
        lay(m, &rest);
    }
    m.i = out;
    flat.sort_unstable_by_key(|x| x.0);
    let mut tris = Vec::new();
    for x in flat.chunk_by(|a, b| a.0 == b.0).filter(|x| x.iter().any(|x| x.2)) {
        tris.clear();
        tris.extend(x.iter().map(|x| x.1));
        let (n, at_) = (r.facets[x[0].0 as usize].n, |v: u32| Vec3::from(m.v[v as usize].pos) * size);
        untangle(&mut m.i, &tris, n, at_);
        for &k in &tris {
            let c = [0, 1, 2].map(|e| m.i[k as usize + e]);
            if (at_(c[1]) - at_(c[0])).cross(at_(c[2]) - at_(c[0])).dot(n) > -SPOILT {
                continue;
            }
            for v in c {
                match made.get(&v) {
                    Some(&(_, true)) => { beside(made[&v].0 as usize, &mut all); over.extend(&all) }
                    Some(&(w, false)) => over.extend(about(w)),
                    None => over.extend(about(at[v as usize])),
                }
            }
        }
    }
    over.retain(|f| r.round(*f));
    over.sort_unstable();
    over.dedup();
    over
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{CITY_FORMS, is_built, meshes};

    /// How long the sides are, metres, that have a triangle on one hand only.
    fn open(m: &CityMesh, size: Vec3) -> f32 {
        let mut sides: HashMap<[[u32; 3]; 2], i32> = HashMap::new();
        for t in m.i.chunks_exact(3) {
            for e in 0..3 {
                let [a, b] = [t[e], t[(e + 1) % 3]].map(|k| m.v[k as usize].pos.map(f32::to_bits));
                *sides.entry([a.min(b), a.max(b)]).or_default() += if a < b { 1 } else { -1 };
            }
        }
        sides.iter().filter(|(_, n)| **n != 0).map(|(e, _)| { let [a, b] = e.map(|p| Vec3::from(p.map(f32::from_bits)) * size); a.distance(b) }).sum()
    }

    /// The area of the triangles that face against their normals, square metres.
    fn over(m: &CityMesh, size: Vec3, say: &str) -> f32 {
        m.i.chunks_exact(3).map(|t| {
            let v = [0, 1, 2].map(|k| m.v[t[k] as usize]);
            let q = v.map(|v| Vec3::from(v.pos) * size);
            let c = (q[1] - q[0]).cross(q[2] - q[0]);
            let bad = c.length() > 0.02 && c.dot(v.iter().map(|v| Vec3::from(v.normal)).sum()) < 0.0;
            if bad && !say.is_empty() {
                println!("@ {say} {:.3} {:.2?} n {:.2?}", c.length() / 2.0, q.map(|q| q.to_array()), v.map(|v| v.normal));
            }
            if bad { c.length() * 0.5 } else { 0.0 }
        }).sum()
    }

    #[test]
    fn rounded() {
        for style in Style::ALL {
            let (mut most, mut sum, mut time, mut many, mut turned) = (0.0f32, [0; 2], 0.0, 0, 0.0);
            for kind in CITY_FORMS.into_iter().filter(|k| takes(*k) && is_built(*k as usize, style)) {
                let [mut m, ..] = meshes(kind, style);
                let size = vec3(natural(kind)[0], natural(kind)[1], natural(kind)[0]);
                let (was, n, before) = (open(&m, size), m.i.len() / 3, over(&m, size, ""));
                let say = if std::env::var("SAY").is_ok() { format!("{style:?}-{kind:?}") } else { String::new() };
                let start = std::time::Instant::now();
                smooth(&mut m, kind, style);
                time += start.elapsed().as_secs_f64();
                let now = m.i.len() / 3;
                let more = now as f32 / n as f32 - 1.0;
                (most, sum, many) = (most.max(more), [sum[0] + n, sum[1] + now], many + (now != n) as usize);
                let wrong = over(&m, size, &say) - before;
                turned += wrong;
                println!("{style:?} {kind:?}: {n} -> {now} (+{:.0} %), open {was:.1} -> {:.1}, {wrong:.1} turned over", more * 100.0, open(&m, size));
                assert!(more <= 0.6, "{style:?} {kind:?}: {:.0} % more", more * 100.0);
                assert!(open(&m, size) <= was * 1.05 + 1.0, "{style:?} {kind:?}: open sides {was} -> {}", open(&m, size));
                for v in &m.v {
                    assert!((Vec3::from(v.normal).length() - 1.0).abs() < 1e-3 && v.uv.iter().chain(&v.pos).all(|x| x.is_finite()));
                }
            }
            println!("== {style:?}: {many} rounded, {} -> {} triangles, +{:.0} % at most, {turned:.0} m2 turned over, {:.0} ms", sum[0], sum[1], most * 100.0, time * 1000.0);
        }
    }
}
