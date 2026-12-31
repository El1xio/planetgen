//! The roofs of a city as one who goes from one to the next needs them (the contemplative camera of the
//! app): where one can stand, what stands in the way, which way the view is finest. All from the plan and
//! the shapes of the meshes, without the GPU.

use std::sync::Arc;

use glam::{DVec3, Vec2, vec2};

use super::plan::Quarter;
use super::DECK;
use crate::flora_city::{CityMesh, Style, is_block, is_raised, is_slab, is_small};

/// Cells a side of the heights of a building: two metres on a megablock.
const N: usize = 55;
/// The square of the city, on which one lands by other means.
const PLAZA: u8 = 20;

/// Heights of a building seen from above, as parts of its own, by kind (none for the small ones).
pub struct Tops(Vec<Vec<f32>>, Style);

impl Tops {
    /// How high such a part of a building is, one `tall` on the plan.
    fn high(&self, kind: u8, part: f32, tall: f32) -> f32 {
        if part > 0.0 && is_raised(kind as usize, self.1) { DECK + part * (tall - DECK) } else { part * tall }
    }
}

impl Tops {
    pub fn new<'a>(meshes: impl Iterator<Item = &'a CityMesh>, style: Style) -> Tops {
        Tops(meshes.enumerate().map(|(kind, m)| if is_small(kind) { Vec::new() } else { heights(m) }).collect(), style)
    }
}

fn heights(m: &CityMesh) -> Vec<f32> {
    let mut high = vec![0.0f32; N * N];
    over(m, N, |c, y| high[c] = high[c].max(y));
    high
}

/// Goes all over the surface of a building: each cell it lies in, of `n` a side, and its height there.
pub(super) fn over(m: &CityMesh, n: usize, mut each: impl FnMut(usize, f32)) {
    let at = |x: f32| (((x + 0.5) * n as f32).max(0.0) as usize).min(n - 1);
    for c in m.i.chunks_exact(3) {
        let p = [0, 1, 2].map(|k| glam::Vec3::from(m.v[c[k] as usize].pos));
        let (u, v) = (p[1] - p[0], p[2] - p[0]);
        let long = [u, v, v - u].iter().map(|e| vec2(e.x, e.z).length()).fold(0.0, f32::max);
        let steps = ((long * n as f32 * 1.6).ceil() as usize).clamp(1, 2 * n);
        for a in 0..=steps {
            for b in 0..=steps - a {
                let q = p[0] + u * (a as f32 / steps as f32) + v * (b as f32 / steps as f32);
                each(at(q.z) * n + at(q.x), q.y);
            }
        }
    }
}

struct House {
    c: Vec2,
    half: f32,
    way: Vec2,
    tall: f32,
    kind: u8,
}

/// A place to stand on a roof.
#[derive(Clone, Copy, Debug)]
pub struct Perch {
    /// Metres east and south of the middle of the surroundings.
    pub at: Vec2,
    /// Of the roof there, over the floor of the city.
    pub high: f32,
}

/// The buildings around a point. Heights are metres over the floor the city stands on (`DECK`: its level).
pub struct Rooftops {
    middle: DVec3,
    east: DVec3,
    south: DVec3,
    radius: f64,
    houses: Vec<House>,
    tops: Arc<Tops>,
}

impl Rooftops {
    pub(super) fn new<'a>(quarters: impl Iterator<Item = &'a Quarter>, tops: Arc<Tops>, dir: DVec3, radius: f64, reach: f32) -> Rooftops {
        let middle = dir.normalize();
        let east = DVec3::Y.cross(middle).normalize_or(DVec3::X);
        let south = east.cross(middle);
        let mut all = Rooftops { middle, east, south, radius, houses: Vec::new(), tops };
        for q in quarters {
            let turn = Vec2::new(q.x.dot(east) as f32, q.x.dot(south) as f32).normalize_or(Vec2::X);
            let houses: Vec<House> = q
                .round(q.local(middle, radius), reach)
                .filter(|(_, _, kind)| !is_small(*kind as usize))
                .map(|(s, tall, kind)| House { c: all.place(q.dir(s.c, radius)), half: s.half, way: turn.rotate(s.way), tall, kind })
                .collect();
            all.houses.extend(houses);
        }
        all
    }

    pub fn is_empty(&self) -> bool {
        self.houses.is_empty()
    }

    /// Metres east and south of the middle.
    pub fn place(&self, dir: DVec3) -> Vec2 {
        let k = self.radius / dir.dot(self.middle);
        vec2((dir.dot(self.east) * k) as f32, (dir.dot(self.south) * k) as f32)
    }

    /// The direction from the planet's centre to such a place.
    pub fn dir(&self, p: Vec2) -> DVec3 {
        (self.middle + (self.east * p.x as f64 + self.south * p.y as f64) / self.radius).normalize()
    }

    fn top_of(&self, h: &House, p: Vec2) -> f32 {
        let d = p - h.c;
        let q = vec2(d.dot(h.way), h.way.perp_dot(d)) / (2.0 * h.half);
        if q.abs().max_element() > 0.5 {
            return 0.0;
        }
        let cell = |x: f32| (((x + 0.5) * N as f32) as usize).min(N - 1);
        self.tops.0[h.kind as usize].get(cell(q.y) * N + cell(q.x)).map_or(0.0, |t| self.tops.high(h.kind, *t, h.tall))
    }

    /// The height of what stands at a place, 0 in the streets.
    pub fn top(&self, p: Vec2) -> f32 {
        self.houses.iter().filter(|h| h.c.distance_squared(p) <= 2.0 * h.half * h.half).map(|h| self.top_of(h, p)).fold(0.0, f32::max)
    }

    /// What stands on the way from a place to another, some metres to the sides too: how far along
    /// (0 to 1) and how high.
    pub fn between(&self, a: Vec2, b: Vec2) -> Vec<(f32, f32)> {
        let long = a.distance(b).max(0.1);
        let side = (b - a).perp() / long * 5.0;
        let near: Vec<&House> = self
            .houses
            .iter()
            .filter(|h| {
                let t = ((h.c - a).dot(b - a) / (long * long)).clamp(0.0, 1.0);
                h.c.distance(a + (b - a) * t) < h.half * 1.42 + 6.0
            })
            .collect();
        let steps = (long / 3.0).ceil().max(4.0) as usize;
        (0..=steps)
            .map(|k| {
                let s = k as f32 / steps as f32;
                let p = a + (b - a) * s;
                let high = near.iter().flat_map(|h| [p, p + side, p - side].map(|p| self.top_of(h, p))).fold(0.0, f32::max);
                (s, high)
            })
            .collect()
    }

    /// Places to stand on the megablocks between two distances of a point, one a building at most: level
    /// roofs, clear of what rises from them, near an edge where there is one.
    pub fn perches(&self, from: Vec2, near: f32, far: f32) -> Vec<Perch> {
        let mut out = Vec::new();
        for h in self.houses.iter().filter(|h| is_block(h.kind as usize) && !is_slab(h.kind as usize) && h.kind != PLAZA) {
            let away = h.c.distance(from);
            if away < near || away > far {
                continue;
            }
            let cell = 2.0 * h.half / N as f32;
            let of = &self.tops.0[h.kind as usize];
            let high = |x: i32, y: i32| if (0..N as i32).contains(&x) && (0..N as i32).contains(&y) { self.tops.high(h.kind, of[y as usize * N + x as usize], h.tall) } else { 0.0 };
            // (So many cells for a span of metres.)
            let cells = |m: f32| (m / cell).ceil() as i32;
            let (foot, room, brink) = (cells(2.0), cells(6.0), cells(9.0));
            let mut best: Option<(f32, i32, i32)> = None;
            for y in (foot..N as i32 - foot).step_by(2) {
                for x in (foot..N as i32 - foot).step_by(2) {
                    let own = high(x, y);
                    if own < h.tall * 0.45 {
                        continue;
                    }
                    let around = |r: i32| (-r..=r).flat_map(move |b| (-r..=r).map(move |a| (a, b)));
                    if around(foot).any(|(a, b)| (high(x + a, y + b) - own).abs() > 0.5) || around(room).any(|(a, b)| high(x + a, y + b) > own + 1.3) {
                        continue;
                    }
                    let edge = [(1, 0), (-1, 0), (0, 1), (0, -1)].iter().any(|(a, b)| high(x + a * brink, y + b * brink) < own - 12.0);
                    let score = own / h.tall + if edge { 0.5 } else { 0.0 };
                    if best.is_none_or(|b| score > b.0) {
                        best = Some((score, x, y));
                    }
                }
            }
            if let Some((_, x, y)) = best {
                let q = vec2((x as f32 + 0.5) * cell - h.half, (y as f32 + 0.5) * cell - h.half);
                out.push(Perch { at: h.c + h.way * q.x + h.way.perp() * q.y, high: high(x, y) });
            }
        }
        out
    }

    /// How far one sees along a heading (clockwise from north) from a height, metres; 1500 at most.
    pub fn sight(&self, at: Vec2, eye: f32, heading: f32) -> f32 {
        let way = vec2(heading.sin(), -heading.cos());
        let mut free = 1500.0f32;
        for h in self.houses.iter().filter(|h| h.tall > eye) {
            // In and out of its square.
            let d = at - h.c;
            let (o, v) = (vec2(d.dot(h.way), h.way.perp_dot(d)), vec2(way.dot(h.way), h.way.perp_dot(way)));
            let (mut t0, mut t1) = (0.0f32, free);
            for (o, v) in [(o.x, v.x), (o.y, v.y)] {
                let v = if v.abs() < 1e-5 { 1e-5 } else { v };
                let (a, b) = ((-h.half - o) / v, (h.half - o) / v);
                (t0, t1) = (t0.max(a.min(b)), t1.min(a.max(b)));
            }
            if t0 >= t1 {
                continue;
            }
            let steps = ((t1 - t0) / 5.0).ceil().clamp(2.0, 40.0) as usize;
            if let Some(t) = (0..steps).map(|k| t0 + (t1 - t0) * (k as f32 + 0.5) / steps as f32).find(|&t| self.top_of(h, at + way * t) > eye) {
                free = free.min(t);
            }
        }
        free
    }

    /// The heading of the finest view from there, preferably not far from `toward`, and how fine it is:
    /// open, with towers standing further off.
    pub fn view(&self, at: Vec2, eye: f32, toward: f32) -> (f32, f32) {
        use std::f32::consts::{PI, TAU};
        let towers: Vec<f32> = self.houses.iter().filter(|h| h.tall > eye + 90.0 && h.c.distance(at) > 220.0).map(|h| (h.c - at).x.atan2(-(h.c - at).y)).collect();
        let apart = |a: f32, b: f32| ((a - b + PI).rem_euclid(TAU) - PI).abs();
        (0..32)
            .map(|k| {
                let heading = toward + k as f32 * TAU / 32.0;
                // (The whole of the picture, not a gap between two walls.)
                let open: f32 = [-0.45, -0.2, 0.0, 0.2, 0.45].iter().map(|o| (self.sight(at, eye, heading + o) / 600.0).min(1.0)).sum::<f32>() / 5.0;
                let seen = towers.iter().filter(|t| apart(**t, heading) < 0.55).count().min(5) as f32 / 5.0;
                (heading, open + 0.45 * seen - 0.12 * apart(heading, toward))
            })
            .max_by(|a, b| a.1.total_cmp(&b.1))
            .unwrap_or((toward, 0.0))
    }
}

#[cfg(test)]
mod tests {
    use super::super::plan::{Temper, near, plan};
    use super::*;
    use crate::flora_city::{self, CITY_FORMS, Style};
    use planetgen_core::Preset;

    /// On every city there are roofs to go to from any roof, one stands on them, and the way is known.
    #[test]
    fn roofs_to_stand_on() {
        for code in ["ECT-00000001", "ECI-00000002", "ECN-00000001", "ECM-00000001", "ECV-00000001", "ECF-00000001", "ECA-00000001"] {
            let p = Preset::from_code(code).unwrap();
            let r = crate::ground::radius(&p);
            let t = Temper::of(&p);
            let dir = DVec3::new(0.3, 0.2, 0.9).normalize();
            let quarters: Vec<Quarter> = near(&t, r, dir, 9_000.0).into_iter().map(|n| plan(&t, r, n.1)).collect();
            let style = Style::of(&p);
            let meshes: Vec<CityMesh> = CITY_FORMS.map(|k| { let [a, _, _] = flora_city::meshes(k, style); a }).into();
            let tops = Arc::new(Tops::new(meshes.iter(), Style::of(&p)));
            let mut found = 0;
            for place in quarters[0].places.iter().take(6) {
                let start = std::time::Instant::now();
                let roofs = Rooftops::new(quarters.iter(), tops.clone(), quarters[0].dir(place.stand, r), r, 1500.0);
                let all = roofs.perches(Vec2::ZERO, 30.0, 700.0);
                for s in &all {
                    assert!((roofs.top(s.at) - s.high).abs() < 0.6, "{code}: {} over {}", s.high, roofs.top(s.at));
                    assert!(roofs.place(roofs.dir(s.at)).distance(s.at) < 0.05);
                }
                if let Some(s) = all.first() {
                    let (h, fine) = roofs.view(s.at, s.high + 3.0, 0.0);
                    println!("{code}: {} houses, {} perches, first {:?}, looks {h:.2} ({fine:.2}), sees {:.0} m, {:?}", roofs.houses.len(), all.len(), s, roofs.sight(s.at, s.high + 3.0, h), start.elapsed());
                }
                found += all.len();
            }
            assert!(found > 60, "{code}: {found} perches");
        }
    }
}
