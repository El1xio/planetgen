//! The buildings of a city as things one bumps into, slides along and stands on: which heights each
//! fills at a place. All from the plan and the shapes of the meshes; only the height of the ground under
//! them, and whether they are there at all, comes from the GPU (`Ground::walls`).

use std::sync::Arc;

use glam::{DVec3, Vec2, vec2};

use super::plan::Quarter;
use super::roofs::over;
use crate::flora_city::{CITY_FORMS, CityMesh, is_small, natural};
use crate::ground::LOWEST;

/// Width of the cells, metres; most of them a side (the greatest ports have wider ones).
const CELL: f32 = 1.0;
const MOST: f32 = 640.0;
/// What starts no higher than this part of a building goes all the way down.
const GROUND: f32 = 0.02;
/// Threads that work the shapes out.
const HANDS: usize = 12;
/// One steps over what is no higher than this, metres.
const STEP: f64 = 1.3;
/// Room kept over the eye, and around it, metres.
const HEAD: f64 = 0.4;
const ELBOWS: f32 = 0.7;
/// One found lower than this under a roof is put on it, as over the low blocks; else let through.
const CLIMB: f64 = 100.0;
/// How far around one feels for walls (`clear`), metres.
pub const FEEL: f32 = 250.0;

/// What a building fills, seen from above: from where to where in each cell, as parts of its height.
/// shortcut: one span a cell, so what hangs over a terrace fills it; keep a list a cell if one wants to walk under.
struct Shape {
    n: usize,
    cells: Vec<[f32; 2]>,
}

pub struct Solids(Vec<Shape>);

impl Solids {
    pub fn new<'a>(meshes: impl Iterator<Item = &'a CityMesh>) -> Solids {
        let meshes: Vec<&CityMesh> = meshes.collect();
        // (Seconds of work for one thread.)
        let mut shapes: Vec<Option<Shape>> = meshes.iter().map(|_| None).collect();
        let left = std::sync::Mutex::new(shapes.iter_mut().enumerate());
        let work = || {
            loop {
                // (Its own statement: the lock is let go before the work.)
                let next = left.lock().unwrap_or_else(|e| e.into_inner()).next();
                let Some((kind, x)) = next else { break };
                *x = Some(shape(meshes[kind], natural(CITY_FORMS[kind])[0], is_small(kind)));
            }
        };
        std::thread::scope(|s| (0..HANDS).for_each(|_| drop(s.spawn(work))));
        Solids(shapes.into_iter().flatten().collect())
    }
}

/// `hangs`: it does not stand on the ground.
fn shape(m: &CityMesh, wide: f32, hangs: bool) -> Shape {
    let n = (wide / CELL).clamp(24.0, MOST) as usize;
    let mut cells = vec![[f32::INFINITY, f32::NEG_INFINITY]; n * n];
    over(m, n, |c, y| cells[c] = [cells[c][0].min(y), cells[c][1].max(y)]);
    if !hangs {
        // Under what overhangs one passes, coming from outside; within walls all is full.
        let mut open = vec![false; n * n];
        let mut next: Vec<usize> = (0..n).flat_map(|k| [k, (n - 1) * n + k, k * n, k * n + n - 1]).collect();
        while let Some(c) = next.pop() {
            if open[c] || cells[c][0] <= GROUND {
                continue;
            }
            open[c] = true;
            let (x, y) = (c % n, c / n);
            next.extend([(x > 0).then(|| c - 1), (x + 1 < n).then(|| c + 1), (y > 0).then(|| c - n), (y + 1 < n).then(|| c + n)].into_iter().flatten());
        }
        for (c, open) in cells.iter_mut().zip(open) {
            if !open && c[1] >= c[0] {
                c[0] = f32::NEG_INFINITY;
            }
        }
    }
    Shape { n, cells }
}

/// One building near the camera.
pub struct House {
    /// The direction from the planet's centre to its middle, and the way its x axis points.
    pub(crate) dir: DVec3,
    way: DVec3,
    half: f32,
    lift: f64,
    tall: f64,
    kind: u8,
    /// Number of its dice (ground_city_sow.wgsl).
    pub(crate) own: u32,
}

impl House {
    pub(super) fn round<'a>(q: &'a Quarter, dir: DVec3, radius: f64, reach: f32) -> impl Iterator<Item = House> + 'a {
        q.standing(q.local(dir, radius), reach).map(move |(s, lift, tall, kind, own)| House { dir: q.dir(s.c, radius), way: q.x * s.way.x as f64 + q.z * s.way.y as f64, half: s.half, lift: lift as f64, tall: tall as f64, kind, own })
    }

    /// Whether it hangs over the ground (bridges, ledges).
    pub(crate) fn hangs(&self) -> bool {
        self.lift != 0.0
    }
}

struct Wall {
    c: Vec2,
    half: f32,
    way: Vec2,
    /// Its foot above the sea.
    foot: f64,
    tall: f64,
    kind: u8,
}

/// Where one ends up on the way somewhere.
pub struct Went {
    pub at: Vec2,
    /// Of the feet above the sea.
    pub feet: f64,
    /// Within a tower all along: nothing was in the way.
    pub inside: bool,
}

/// The buildings around a point. Places are metres east and south of it, heights metres above the sea.
pub struct Walls {
    middle: DVec3,
    east: DVec3,
    south: DVec3,
    radius: f64,
    walls: Vec<Wall>,
    solids: Arc<Solids>,
}

impl Walls {
    /// `houses`: each with the height of the ground it stands on.
    pub(crate) fn new(houses: impl Iterator<Item = (House, f64)>, solids: Arc<Solids>, dir: DVec3, radius: f64) -> Walls {
        let middle = dir.normalize();
        let east = DVec3::Y.cross(middle).normalize_or(DVec3::X);
        let mut all = Walls { middle, east, south: east.cross(middle), radius, walls: Vec::new(), solids };
        all.walls = houses
            .map(|(h, floor)| Wall { c: all.place(h.dir), half: h.half, way: vec2(h.way.dot(all.east) as f32, h.way.dot(all.south) as f32).normalize_or(Vec2::X), foot: floor + h.lift, tall: h.tall, kind: h.kind })
            .collect();
        all
    }

    pub fn place(&self, dir: DVec3) -> Vec2 {
        let k = self.radius / dir.dot(self.middle);
        vec2((dir.dot(self.east) * k) as f32, (dir.dot(self.south) * k) as f32)
    }

    pub fn dir(&self, p: Vec2) -> DVec3 {
        (self.middle + (self.east * p.x as f64 + self.south * p.y as f64) / self.radius).normalize()
    }

    /// What of a building fills a place: from where to where.
    fn span(&self, w: &Wall, p: Vec2) -> Option<[f64; 2]> {
        let d = p - w.c;
        let q = vec2(d.dot(w.way), w.way.perp_dot(d)) / (2.0 * w.half);
        if q.abs().max_element() >= 0.5 {
            return None;
        }
        let s = &self.solids.0[w.kind as usize];
        let cell = |x: f32| (((x + 0.5) * s.n as f32) as usize).min(s.n - 1);
        let [low, top] = s.cells[cell(q.y) * s.n + cell(q.x)];
        (top >= low).then(|| [low, top].map(|y| w.foot + y as f64 * w.tall))
    }

    /// The building that keeps one from being at a place, the feet so high.
    fn shut(&self, p: Vec2, feet: f64) -> Option<&Wall> {
        self.walls.iter().find(|w| self.span(w, p).is_some_and(|[low, top]| top > feet + STEP && low < feet + LOWEST + HEAD))
    }

    /// The same, with room for the elbows.
    fn tight(&self, p: Vec2, feet: f64) -> Option<&Wall> {
        self.shut(p, feet).or_else(|| AROUND.iter().find_map(|o| self.shut(p + *o * ELBOWS, feet)))
    }

    /// The roof under one's feet, or a step over them.
    pub fn under(&self, p: Vec2, feet: f64) -> Option<f64> {
        self.walls.iter().filter_map(|w| self.span(w, p)).map(|s| s[1]).filter(|top| *top <= feet + STEP).reduce(f64::max)
    }

    /// From the middle, the feet at a height, to a place and a height: along the walls, not through them, down to
    /// the roofs and no further.
    pub fn go(&self, feet: f64, to: Vec2, down_to: f64) -> Went {
        let mut p = Vec2::ZERO;
        if self.shut(p, feet).is_some() {
            let top = self.walls.iter().filter_map(|w| self.span(w, p)).filter(|s| s[0] < feet + LOWEST + HEAD).map(|s| s[1]).fold(feet, f64::max);
            return if top - feet < CLIMB { Went { at: p, feet: top, inside: false } } else { Went { at: to, feet: down_to, inside: true } };
        }
        let steps = (((to.length() as f64).hypot(down_to - feet) / 0.4).ceil()).clamp(1.0, 4000.0);
        let (d, rise) = (to / steps as f32, (down_to - feet) / steps);
        let mut feet = feet;
        for _ in 0..steps as usize {
            // (Between walls closer than one's elbows one still gets out.)
            let stop = |q: Vec2| self.tight(q, feet).filter(|_| self.shut(q, feet).is_some() || self.tight(p, feet).is_none());
            if let Some(w) = stop(p + d) {
                // Along it; along what is askew in it.
                let (a, b) = (w.way * w.way.dot(d), w.way.perp() * w.way.perp_dot(d));
                let (a, b) = if a.length_squared() > b.length_squared() { (a, b) } else { (b, a) };
                let ways = [a, b, Vec2::from_angle(0.8).rotate(d) * 0.7, Vec2::from_angle(-0.8).rotate(d) * 0.7];
                p += ways.into_iter().find(|d| stop(p + *d).is_none()).unwrap_or(Vec2::ZERO);
            } else {
                p += d;
            }
            if rise < 0.0 {
                feet = (feet + rise).max(self.under(p, feet).map_or(f64::NEG_INFINITY, |s| s.min(feet)));
            } else if self.shut(p, feet + rise).is_none() {
                feet += rise;
            }
        }
        // (Come down close beside a wall: a little away from it.)
        for o in AROUND {
            if self.shut(p + o * ELBOWS, feet).is_some() && self.shut(p - o * 0.1, feet).is_none() {
                p -= o * 0.1;
            }
        }
        Went { at: p, feet, inside: false }
    }

    /// How far the nearest wall or roof is, metres, up to `FEEL`; None: further.
    pub fn clear(&self, p: Vec2, feet: f64) -> Option<f64> {
        let below = self.under(p, feet).map(|s| (feet - s).max(0.0));
        let beside = std::iter::successors(Some(ELBOWS), |r| Some(r * 1.4)).take_while(|r| *r < FEEL).find(|r| (0..12).any(|k| self.shut(p + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 12.0) * *r, feet).is_some()));
        below.into_iter().chain(beside.map(|r| r as f64)).filter(|d| *d < FEEL as f64).reduce(f64::min)
    }
}

const AROUND: [Vec2; 4] = [Vec2::X, Vec2::Y, Vec2::NEG_X, Vec2::NEG_Y];

#[cfg(test)]
mod tests {
    use super::super::plan::{Temper, near, plan};
    use super::*;
    use crate::flora_city::{self, Style, is_block};
    use planetgen_core::Preset;

    /// On every city: whoever flies at a building, however fast, stays out of it; whoever comes down ends on its roof.
    #[test]
    fn walls_stop_one() {
        for code in ["ECT-00000001", "ECI-00000002", "ECN-00000001", "ECM-00000001", "ECV-00000001", "ECF-00000001", "ECA-00000001"] {
            let p = Preset::from_code(code).unwrap();
            let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
            let none = CityMesh::default();
            let meshes: Vec<Option<[CityMesh; 3]>> = flora_city::all(Style::of(&p)).collect();
            let start = std::time::Instant::now();
            let solids = Arc::new(Solids::new(meshes.iter().map(|m| m.as_ref().map_or(&none, |m| &m[0]))));
            println!("{code}: {:?}, {} cells", start.elapsed(), solids.0.iter().map(|s| s.cells.len()).sum::<usize>());
            let q = plan(&t, r, near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 9_000.0)[0].1);
            let (mut towers, mut blocks, mut landed) = (0, 0, 0);
            for (s, _, tall, kind, _) in q.standing(Vec2::ZERO, 2500.0).filter(|h| h.1 == 0.0).enumerate().filter(|(k, h)| k % 40 == 0 || !is_block(h.3 as usize)).map(|x| x.1) {
                let dir = q.dir(s.c, r);
                let around = |dir: DVec3| Walls::new(House::round(&q, dir, r, 400.0).map(|h| (h, 50.0)), solids.clone(), dir, r);
                // Straight down onto it.
                let w = around(dir);
                let went = w.go(50.0 + 3000.0, Vec2::ZERO, -500.0);
                if let Some(top) = w.under(Vec2::ZERO, 4000.0) {
                    assert!((went.feet - top).abs() < 0.01, "{code}: kind {kind}, {} for {top}", went.feet);
                    assert!(w.clear(Vec2::ZERO, went.feet).is_some_and(|d| d < 0.01));
                    landed += 1;
                }
                if !is_block(kind as usize) && towers < 3 {
                    // (To go and see: before it, then over it.)
                    for (o, high) in [(vec2(0.0, s.half + 120.0), tall * 0.4), (Vec2::ZERO, tall + 60.0)] {
                        let d = w.dir(o);
                        println!("kind {kind}, {tall:.0} m: --lieu {:.6},{:.6},{:.0},0", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees(), high - 90.0);
                    }
                }
                if is_block(kind as usize) { blocks += 1 } else { towers += 1 }
                // Across it, a third of the way up, from each side.
                for a in 0..8 {
                    let from = Vec2::from_angle(a as f32 * 0.785 + 0.1) * (s.half * 1.42 + 8.0);
                    let w = around(w.dir(from));
                    let feet = 50.0 + tall as f64 / 3.0;
                    if w.shut(Vec2::ZERO, feet).is_some() {
                        continue;
                    }
                    let to = w.place(dir) * 2.0;
                    let went = w.go(feet, to, feet);
                    assert!(!went.inside && w.shut(went.at, went.feet).is_none(), "{code}: into kind {kind}");
                    if w.shut(to * 0.5, feet).is_some_and(|x| x.c.distance(to * 0.5) < 1.0) {
                        assert!(went.at.distance(to) > 1.0, "{code}: through kind {kind}");
                    }
                }
            }
            println!("{code}: {towers} towers, {blocks} blocks, {landed} landed on");
            assert!(landed > 20, "{code}");
        }
    }
}
