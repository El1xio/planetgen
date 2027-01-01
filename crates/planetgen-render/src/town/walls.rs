//! The buildings of a city as things one bumps into, slides along and stands on: which heights each
//! fills at a place. All from the plan and the shapes of the meshes; only the height of the ground under
//! them, and whether they are there at all, comes from the GPU (`Ground::walls`).

use std::sync::Arc;

use glam::{DVec3, Vec2, vec2};

use super::plan::Quarter;
use super::roofs::over;
use crate::flora_city::{CITY_FORMS, CityMesh, Make, Style, is_isle, is_raised, is_small, natural};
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
const ELBOWS: f32 = 1.25;
/// How far the fronts stand out of the walls at most (town/fronts.rs), metres.
const SKIN: f32 = 1.12;
/// One found lower than this under a roof is put on it, as over the low blocks; else let through.
const CLIMB: f64 = 100.0;
/// How far around one feels for walls (`clear`), metres.
pub const FEEL: f32 = 250.0;

/// What a building fills, seen from above: from where to where in each cell, as parts of its height.
/// shortcut: one span a cell, so what hangs over a terrace fills it; the whole blocks of the town on a floor and its stairs, where
/// one walks under what is above, have a list a cell: from where in `cells` each begins.
struct Shape {
    n: usize,
    cells: Vec<[f32; 2]>,
    firsts: Vec<u32>,
}

pub struct Solids(Vec<Shape>, Style);

impl Solids {
    pub fn new<'a>(meshes: impl Iterator<Item = &'a CityMesh>, style: Style) -> Solids {
        let meshes: Vec<&CityMesh> = meshes.collect();
        // (Seconds of work for one thread.)
        let mut shapes: Vec<Option<Shape>> = meshes.iter().map(|_| None).collect();
        let left = std::sync::Mutex::new(shapes.iter_mut().enumerate());
        let work = || {
            loop {
                // (Its own statement: the lock is let go before the work.)
                let next = left.lock().unwrap_or_else(|e| e.into_inner()).next();
                let Some((kind, x)) = next else { break };
                *x = Some(if is_isle(kind) || kind == 133 && style == Style::Steel(Make::Floored) { storeys(meshes[kind], natural(CITY_FORMS[kind])[0]) } else { shape(meshes[kind], natural(CITY_FORMS[kind])[0], is_small(kind)) });
            }
        };
        std::thread::scope(|s| (0..HANDS).for_each(|_| drop(s.spawn(work))));
        Solids(shapes.into_iter().flatten().collect(), style)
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
    Shape { n, cells, firsts: Vec::new() }
}

/// The same for a whole block: down through the middle of each cell, full from a face that looks up to the next that looks down.
/// (What nobody can see has no face: a second roof under the first, a floor under a house.)
fn storeys(m: &CityMesh, wide: f32) -> Shape {
    let n = (wide * 2.0) as usize;
    let mut met: Vec<Vec<(f32, bool)>> = vec![Vec::new(); n * n];
    for t in m.i.chunks_exact(3) {
        let p = [0, 1, 2].map(|k| glam::Vec3::from(m.v[t[k] as usize].pos));
        let up = (p[1] - p[0]).cross(p[2] - p[0]);
        if up.y.abs() < up.length() * 0.05 {
            continue;
        }
        let q = p.map(|p| (vec2(p.x, p.z) + 0.5) * n as f32 - 0.5);
        let (lo, hi) = (q[0].min(q[1]).min(q[2]).ceil().max(Vec2::ZERO), q[0].max(q[1]).max(q[2]).floor().min(Vec2::splat(n as f32 - 1.0)));
        let whole = (q[1] - q[0]).perp_dot(q[2] - q[0]);
        for y in lo.y as i32..=hi.y as i32 {
            for x in lo.x as i32..=hi.x as i32 {
                let c = vec2(x as f32, y as f32);
                let [a, b] = [(c - q[0]).perp_dot(q[2] - q[0]) / whole, (q[1] - q[0]).perp_dot(c - q[0]) / whole];
                if a >= -1e-4 && b >= -1e-4 && a + b <= 1.0 + 1e-4 {
                    met[y as usize * n + x as usize].push((p[0].y + a * (p[1].y - p[0].y) + b * (p[2].y - p[0].y), up.y > 0.0));
                }
            }
        }
    }
    let (mut cells, mut firsts) = (Vec::new(), vec![0]);
    for l in &mut met {
        l.sort_by(|a, b| b.0.total_cmp(&a.0));
        let mut top = None;
        for &(y, up) in l.iter() {
            match top {
                None if up => top = Some(y),
                Some(t) if !up => {
                    cells.push([y, t]);
                    top = None;
                }
                _ => {}
            }
        }
        cells.extend(top.map(|t| [f32::NEG_INFINITY, t]));
        firsts.push(cells.len() as u32);
    }
    Shape { n, cells, firsts }
}

/// One building near the camera.
pub struct House {
    /// The direction from the planet's centre to its middle, and the way its x axis points.
    pub(crate) dir: DVec3,
    pub(super) way: DVec3,
    pub(super) half: f32,
    lift: f64,
    pub(super) tall: f64,
    pub(super) kind: u8,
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

    /// What of a building fills a place: from where to where, from the top down.
    fn spans<'a>(&'a self, w: &'a Wall, p: Vec2) -> impl Iterator<Item = [f64; 2]> + 'a {
        let d = p - w.c;
        let q = vec2(d.dot(w.way), w.way.perp_dot(d)) / (2.0 * w.half);
        let inside = q.abs().max_element() < 0.5;
        let s = &self.solids.0[w.kind as usize];
        let cell = |x: f32| (((x + 0.5) * s.n as f32) as usize).min(s.n - 1);
        let c = cell(q.y) * s.n + cell(q.x);
        let own = if s.firsts.is_empty() { c..c + 1 } else { s.firsts[c] as usize..s.firsts[c + 1] as usize };
        let deck = if is_raised(w.kind as usize, self.solids.1) { super::DECK as f64 } else { 0.0 };
        s.cells[if inside { own } else { 0..0 }].iter().filter(|[low, top]| top >= low).map(move |c| c.map(|y| w.foot + deck + y as f64 * (w.tall - deck)))
    }

    /// The building that keeps one from being at a place, the feet so high.
    fn shut(&self, p: Vec2, feet: f64) -> Option<&Wall> {
        self.walls.iter().find(|w| self.spans(w, p).any(|[low, top]| top > feet + STEP && low < feet + LOWEST + HEAD))
    }

    /// The same, with room for the elbows.
    fn tight(&self, p: Vec2, feet: f64) -> Option<&Wall> {
        self.shut(p, feet).or_else(|| AROUND.iter().find_map(|o| self.shut(p + *o * ELBOWS, feet)))
    }

    /// The roof under one's feet, or a step over them.
    pub fn under(&self, p: Vec2, feet: f64) -> Option<f64> {
        self.walls.iter().flat_map(|w| self.spans(w, p)).map(|s| s[1]).filter(|top| *top <= feet + STEP).reduce(f64::max)
    }

    /// From the middle, the feet at a height, to a place and a height: along the walls, not through them, down to
    /// the roofs and no further.
    pub fn go(&self, feet: f64, to: Vec2, down_to: f64) -> Went {
        let mut p = Vec2::ZERO;
        if self.shut(p, feet).is_some() {
            let top = self.walls.iter().flat_map(|w| self.spans(w, p)).filter(|s| s[0] < feet + LOWEST + HEAD).map(|s| s[1]).fold(feet, f64::max);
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
        below.into_iter().chain(beside.map(|r| (r - SKIN) as f64)).filter(|d| *d < FEEL as f64).reduce(f64::min)
    }
}

const AROUND: [Vec2; 4] = [Vec2::X, Vec2::Y, Vec2::NEG_X, Vec2::NEG_Y];

#[cfg(test)]
mod tests {
    /// From the street round each whole block one walks, by its lanes, its stairs and under its houses, down to its lower streets;
    /// and out of them on all four sides.
    #[test]
    fn one_walks_down_into_the_lower_town() {
        use super::*;
        let style = Style::Steel(flora_city::Make::Floored);
        for kind in flora_city::ISLES {
            let forms = flora_city::meshes(CITY_FORMS[kind], style);
            let [wide, tall] = natural(CITY_FORMS[kind]);
            let s = storeys(&forms[0], wide);
            // (Each floor there is room to stand on: cell, number of its span there; its height.)
            let floors = |c: usize| {
                let own = &s.cells[s.firsts[c] as usize..s.firsts[c + 1] as usize];
                (0..own.len()).filter(move |&k| k == 0 || (own[k - 1][0] - own[k][1]) * tall > (LOWEST + HEAD) as f32).map(move |k| (k, own[k][1] * tall))
            };
            let n = s.n;
            let mut seen = std::collections::HashSet::new();
            let mut next: Vec<(usize, usize, f32)> = (0..n).flat_map(|k| [k, (n - 1) * n + k, k * n, k * n + n - 1]).flat_map(|c| floors(c).filter(|f| (f.1 - 90.0).abs() < 0.1).map(move |(k, y)| (c, k, y))).collect();
            assert!(next.len() > 4 * n - 90, "{kind}: a street all round, {}", next.len());
            while let Some((c, k, y)) = next.pop() {
                if !seen.insert((c, k)) {
                    continue;
                }
                let (x, z) = (c % n, c / n);
                // (With room for the elbows.)
                let shut = |c: usize| s.cells[s.firsts[c] as usize..s.firsts[c + 1] as usize].iter().any(|[low, top]| top * tall > y + STEP as f32 && low * tall < y + (LOWEST + HEAD) as f32);
                if [(x.max(2) - 2, z), ((x + 2).min(n - 1), z), (x, z.max(2) - 2), (x, (z + 2).min(n - 1))].iter().any(|c| shut(c.1 * n + c.0)) {
                    continue;
                }
                for c in [(x > 0).then(|| c - 1), (x + 1 < n).then(|| c + 1), (z > 0).then(|| c - n), (z + 1 < n).then(|| c + n)].into_iter().flatten() {
                    next.extend(floors(c).filter(|f| (f.1 - y).abs() <= STEP as f32).map(|(k, y)| (c, k, y)));
                }
            }
            let low = |c: usize| floors(c).any(|(k, y)| (y - 54.0).abs() < 0.3 && seen.contains(&(c, k)));
            let doors = [|k: usize, _: usize| k, |k, n| (n - 1) * n + k, |k, n| k * n, |k, n| k * n + n - 1].map(|side: fn(usize, usize) -> usize| (0..n).filter(|&k| low(side(k, n))).count());
            let all = (0..n * n).filter(|&c| low(c)).count();
            println!("{kind}: {} m2 to walk on, {} of them below, {doors:?} half metres of lower streets on its sides", seen.len() / 4, all / 4);
            assert!(all > 4 * 800 && doors.iter().all(|d| *d >= 18), "{kind}: {doors:?}");
        }
    }

    /// Up the stairs of a rift, from a terrace to the next.
    #[test]
    fn one_climbs_out_of_a_rift() {
        let style = Style::Steel(Make::Floored);
        let s = storeys(&flora_city::meshes(CITY_FORMS[133], style)[0], 20.0);
        let mut solids: Vec<Shape> = (0..133).map(|_| Shape { n: 1, cells: vec![[1.0, 0.0]], firsts: vec![] }).collect();
        solids.push(s);
        let wall = Wall { c: Vec2::ZERO, half: 10.0, way: Vec2::X, foot: 0.0, tall: 31.2, kind: 133 };
        let w = Walls { middle: DVec3::Y, east: DVec3::X, south: DVec3::Z, radius: 1e6, walls: vec![wall], solids: Arc::new(Solids(solids, style)) };
        // (Its back, where it comes out, is at -y here.)
        let way = [vec2(-7.8, 6.0), vec2(-7.8, 2.2), vec2(7.8, 2.2), vec2(7.8, -2.2), vec2(-7.8, -2.2), vec2(-7.8, 2.2), vec2(7.8, 2.2), vec2(7.8, -2.2), vec2(-7.8, -2.2), vec2(-7.8, -4.0)];
        let mut feet = 0.0;
        for l in way.windows(2) {
            for k in 0..=80 {
                let p = l[0].lerp(l[1], k as f32 / 80.0);
                let now = w.under(p, feet).unwrap_or(0.0);
                assert!(now > feet - 0.7 && w.tight(p, now).is_none(), "at {p}, {feet} then {now}");
                feet = now;
            }
        }
        assert!((feet - 30.0).abs() < 0.1, "{feet}");
    }

    /// Out of the lower streets of a whole block one comes into those of the next, or up against a wall: never over the void.
    #[test]
    fn lower_streets_meet_or_end() {
        let p = Preset::from_code("ECP-00000002").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let none = CityMesh::default();
        let meshes: Vec<Option<[CityMesh; 3]>> = flora_city::all(Style::of(&p)).collect();
        let solids = Arc::new(Solids::new(meshes.iter().map(|m| m.as_ref().map_or(&none, |m| &m[0])), Style::of(&p)));
        let q = plan(&t, r, near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 9_000.0)[0].1);
        let isles: Vec<Square> = q.standing(Vec2::ZERO, 1e6).filter(|h| is_isle(h.3 as usize)).map(|h| h.0).collect();
        let (mut on, mut ended) = (0, 0);
        for s in isles.iter().step_by(isles.len() / 25 + 1) {
            for way in [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y] {
                // (Their middle, from that of the side: 65 m in the plan of the blocks, cells 17 and 18 of 80.)
                for side in [-66.0, 66.0] {
                    let from = q.dir(s.c + way * 112.0 + way.perp() * side, r);
                    let w = Walls::new(House::round(&q, from, r, 400.0).map(|h| (h, 0.0)), solids.clone(), from, r);
                    let low = super::super::DECK as f64 - 36.0;
                    assert!(w.under(Vec2::ZERO, low + 0.5).is_some_and(|f| (f - low).abs() < 0.3), "a lower street");
                    let to = w.place(q.dir(s.c + way * 138.0 + way.perp() * side, r));
                    let went = w.go(low + 0.05, to, low + 0.05);
                    assert!(!went.inside && w.under(went.at, went.feet).is_some_and(|f| (f - low).abs() < STEP), "over the void, {} m on", went.at.length());
                    if went.at.distance(to) < 2.0 { on += 1 } else { ended += 1 }
                }
            }
        }
        println!("{} whole blocks: {on} lower streets go on into the next, {ended} end at a wall", isles.len());
        assert!(on > 20);
    }

    use super::super::plan::{Square, Temper, near, plan};
    use super::*;
    use crate::flora_city::{self, is_block};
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
            let solids = Arc::new(Solids::new(meshes.iter().map(|m| m.as_ref().map_or(&none, |m| &m[0])), Style::of(&p)));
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

    /// On the slab of a quarter of affairs one goes on foot, over the avenues too, up to the great towers.
    #[test]
    fn one_walks_the_slab() {
        let p = Preset::from_code("ECA-00000001").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let none = CityMesh::default();
        let meshes: Vec<Option<[CityMesh; 3]>> = flora_city::all(Style::of(&p)).collect();
        let solids = Arc::new(Solids::new(meshes.iter().map(|m| m.as_ref().map_or(&none, |m| &m[0])), Style::of(&p)));
        let (la, lo) = (12.74795f64.to_radians(), 18.15549f64.to_radians());
        let here = DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos());
        let q = plan(&t, r, near(&t, r, here, 9_000.0)[0].1);
        const WIDE: f32 = 400.0;
        // (The ground at nought: the floor is as high as its tiles.)
        let w = Walls::new(House::round(&q, here, r, WIDE + 50.0).map(|h| (h, 0.0)), solids, here, r);
        let slab = |k: u8| flora_city::is_slab(k as usize);
        let deck = super::super::DECK as f64;
        let away = |x: &Wall, p: Vec2| { let d = p - x.c; (vec2(d.dot(x.way), x.way.perp_dot(d)).abs() - x.half).max(Vec2::ZERO).length() };
        // Step by step, two metres each, to all one can walk to from the middle.
        let n = WIDE as i32;
        let at = |c: (i32, i32)| vec2((c.0 - n / 2) as f32, (c.1 - n / 2) as f32) * 2.0;
        let mut been = vec![false; (n * n) as usize];
        // (Where the feet are once there, coming from a height; the floor is up to three metres higher or lower.)
        let step = |p: Vec2, feet: f64| w.under(p, feet).filter(|h| *h > feet - 1.5 && (*h - deck).abs() < 5.0 && w.tight(p, *h).is_none());
        let first = (0..n * n).map(|k| (k % n, k / n)).filter(|c| step(at(*c), deck).is_some()).min_by(|a, b| at(*a).length().total_cmp(&at(*b).length())).unwrap();
        let (mut next, mut walked, mut other) = (vec![(first, deck)], Vec::new(), [0, 0]);
        while let Some((c, feet)) = next.pop() {
            if c.0.min(c.1) < 0 || c.0.max(c.1) >= n || been[(c.1 * n + c.0) as usize] {
                continue;
            }
            let Some(feet) = step(at(c), feet) else { continue };
            been[(c.1 * n + c.0) as usize] = true;
            walked.push(at(c));
            // (On the floor of a part higher, or lower.)
            let tile = w.walls.iter().filter(|x| slab(x.kind) && away(x, at(c)) <= 0.0).map(|x| x.tall).fold(0.0, f64::max);
            if (feet - tile).abs() < 0.3 && (tile - deck).abs() > 1.5 {
                other[usize::from(tile > deck)] += 1;
            }
            next.extend([(c.0 + 1, c.1), (c.0 - 1, c.1), (c.0, c.1 + 1), (c.0, c.1 - 1)].map(|c| (c, feet)));
        }
        println!("{} m2 of it lower, {} m2 higher", other[0] * 4, other[1] * 4);
        assert!(other[0] + other[1] > 1000);
        let on = |p: Vec2| w.walls.iter().any(|x| slab(x.kind) && away(x, p) < 10.0);
        let towers: Vec<&Wall> = w.walls.iter().filter(|x| x.foot == 0.0 && !is_block(x.kind as usize) && !flora_city::is_small(x.kind as usize) && x.c.abs().max_element() < WIDE - 80.0 && on(x.c)).collect();
        let reached = towers.iter().filter(|x| walked.iter().any(|p| away(x, *p) < 25.0)).count();
        println!("{} m2 walked over, {reached} of {} towers reached", walked.len() * 4, towers.len());
        for x in towers.iter().filter(|x| !walked.iter().any(|p| away(x, *p) < 25.0)) {
            println!("not {} at {}, {:.1}", x.kind, x.c, walked.iter().map(|p| away(x, *p)).fold(f32::MAX, f32::min));
        }
        assert!(towers.len() > 5 && reached == towers.len());
    }
}
