//! The plates that hover beside the towers (plan.rs), as things one can stand on: where they are, how
//! high their deck is at a place, what stands on it. All from the plan and the shapes of the meshes;
//! only the height of the ground under them comes from the GPU.

use std::sync::Arc;

use glam::{DVec3, Vec2, Vec3, vec2};

use super::plan::{PLATES, Quarter, Square};
use crate::flora_city::{CITY_FORMS, CityMesh, Make, Style, natural};

/// Cells a side: less than a metre on the widest.
const N: usize = 96;
/// Their decks, metres over their foot: the lowest and the highest (recettes.py).
const LEVELS: [[f32; 2]; 6] = [[9.0, 9.0], [7.6, 9.6], [7.6, 7.6], [9.4, 9.4], [9.0, 9.0], [7.6, 7.6]];
/// Those of the town on a floor, which has four of its own (recettes_plancher.py, plan/floored.rs: `own_size`).
const FLOORED: [[f32; 2]; 6] = [[19.11, 19.11], [12.61, 20.11], [58.31, 58.31], [17.11, 17.11], [9.0, 9.0], [7.6, 7.6]];
/// One steps over what is no higher than this, and does not go through what is.
const STEP: f32 = 1.3;
/// Of their engines, what one may still fly through; of the one with a long stem (the third of the town on a floor), all but its head.
const KEEL: f64 = 2.0;
const STEM: f64 = 42.0;

#[derive(Clone, Copy)]
struct Cell {
    /// The deck there (0: none), and the top of what stands on it, metres.
    deck: f32,
    top: f32,
}

/// The decks of the six kinds, by cell, and whether they are those of the town on a floor.
pub struct Decks(Vec<Vec<Cell>>, bool);

impl Decks {
    pub fn new<'a>(mesh: impl Fn(usize) -> Option<&'a CityMesh>, style: Style) -> Decks {
        let floor = style == Style::Steel(Make::Floored);
        let size = |k: u8| if floor { super::plan::floored::own_size(k) } else { natural(CITY_FORMS[k as usize]) };
        Decks(PLATES.iter().zip(if floor { FLOORED } else { LEVELS }).map(|(&k, l)| mesh(k as usize).map_or(Vec::new(), |m| cells(m, size(k), l))).collect(), floor)
    }
}

fn cells(m: &CityMesh, [wide, high]: [f32; 2], [low, up]: [f32; 2]) -> Vec<Cell> {
    let mut out = vec![Cell { deck: 0.0, top: 0.0 }; N * N];
    let at = |x: f32| (((x / wide + 0.5) * N as f32).max(0.0) as usize).min(N - 1);
    for c in m.i.chunks_exact(3) {
        let p = [0, 1, 2].map(|k| Vec3::from(m.v[c[k] as usize].pos) * Vec3::new(wide, high, wide));
        let (u, v) = (p[1] - p[0], p[2] - p[0]);
        let level = u.cross(v).normalize_or_zero().y.abs() > 0.9;
        let long = [u, v, v - u].iter().map(|e| vec2(e.x, e.z).length()).fold(0.0, f32::max);
        let steps = ((long / wide * N as f32 * 1.6).ceil() as usize).clamp(1, 170);
        for a in 0..=steps {
            for b in 0..=steps - a {
                let q = p[0] + u * (a as f32 / steps as f32) + v * (b as f32 / steps as f32);
                let c = &mut out[at(q.z) * N + at(q.x)];
                c.top = c.top.max(q.y);
                if level && q.y > low - 0.4 && q.y < up + 0.2 {
                    c.deck = c.deck.max(q.y);
                }
            }
        }
    }
    out
}

/// One of them, near the camera. Places on it are metres along its own axes from its middle.
#[derive(Clone)]
pub struct Plate {
    /// The direction from the planet's centre to its middle.
    pub dir: DVec3,
    /// Of its foot over the floor of the city.
    pub lift: f64,
    /// Number of its dice (ground_city_sow.wgsl).
    pub(crate) own: u32,
    ways: [DVec3; 2],
    half: f32,
    radius: f64,
    kind: usize,
    decks: Arc<Decks>,
}

impl Plate {
    pub(super) fn new(q: &Quarter, (s, lift, kind, own): (Square, f32, u8, u32), radius: f64, decks: Arc<Decks>) -> Plate {
        let dir = q.dir(s.c, radius);
        let axis = |w: Vec2| {
            let w = q.x * w.x as f64 + q.z * w.y as f64;
            (w - dir * w.dot(dir)).normalize()
        };
        Plate { dir, lift: lift as f64, own, ways: [axis(s.way), axis(s.way.perp())], half: s.half, radius, kind: PLATES.iter().position(|k| *k == kind).unwrap_or(0), decks }
    }

    /// The place on it under a direction, whether on the plate or beside it.
    pub fn place(&self, dir: DVec3) -> Vec2 {
        let k = self.radius / dir.dot(self.dir);
        vec2((dir.dot(self.ways[0]) * k) as f32, (dir.dot(self.ways[1]) * k) as f32)
    }

    pub fn dir(&self, p: Vec2) -> DVec3 {
        (self.dir + (self.ways[0] * p.x as f64 + self.ways[1] * p.y as f64) / self.radius).normalize()
    }

    fn cell(&self, p: Vec2) -> Option<Cell> {
        let q = p / (2.0 * self.half) + 0.5;
        if q.min_element() < 0.0 || q.max_element() >= 1.0 {
            return None;
        }
        self.decks.0[self.kind].get((q.y * N as f32) as usize * N + (q.x * N as f32) as usize).copied().filter(|c| c.deck > 0.0)
    }

    /// The deck at a place, metres over the plate's foot; None beside it.
    pub fn deck(&self, p: Vec2) -> Option<f64> {
        self.cell(p).map(|c| c.deck as f64)
    }

    /// Whether something stands there that one does not go through.
    pub fn taken(&self, p: Vec2) -> bool {
        self.cell(p).is_some_and(|c| c.top > c.deck + STEP)
    }

    /// The nearest free place of the deck to another.
    pub fn free(&self, p: Vec2) -> Option<Vec2> {
        let cell = 2.0 * self.half / N as f32;
        (0..N * N)
            .map(|k| vec2((k % N) as f32 + 0.5, (k / N) as f32 + 0.5) * cell - self.half)
            .filter(|c| self.deck(*c).is_some() && !self.taken(*c))
            .min_by(|a, b| a.distance_squared(p).total_cmp(&b.distance_squared(p)))
    }

    /// How far a point is from it, 0 inside; `high`: over its foot.
    pub fn away(&self, p: Vec2, high: f64) -> f64 {
        let top = if self.decks.1 { FLOORED } else { LEVELS }[self.kind][1] as f64;
        let side = (p.abs() - self.half).max(Vec2::ZERO).length() as f64;
        side.hypot((high - top).max(-high).max(0.0))
    }

    /// Where one who flies from a place (and height over its foot) to another meets it, if on the way.
    /// `eye`: how high one stands.
    pub fn met(&self, a: (Vec2, f64), b: (Vec2, f64), eye: f64) -> Option<Vec2> {
        let keel = if self.decks.1 && self.kind == 2 { STEM } else { KEEL };
        let long = (a.0.distance(b.0) as f64).hypot(b.1 - a.1);
        let steps = (long / 0.5).ceil().clamp(1.0, 4000.0) as usize;
        (0..=steps).find_map(|k| {
            let t = k as f64 / steps as f64;
            let p = a.0.lerp(b.0, t as f32);
            let high = a.1 + (b.1 - a.1) * t;
            self.deck(p).filter(|d| high > keel && high < d + eye).map(|_| p)
        })
    }
}

#[cfg(test)]
mod tests {
    use super::super::plan::{Temper, near, plan};
    use super::*;
    use crate::flora_city::{self, Style};
    use planetgen_core::Preset;

    /// Each kind has a deck as wide as it looks, with room on it, and whoever tries to go through ends on it.
    #[test]
    fn plates_bear_one() {
        for code in ["ECT-00000001", "ECI-00000002", "ECN-00000001", "ECV-00000001", "ECA-00000001", "ECP-00000001"] {
            let p = Preset::from_code(code).unwrap();
            let (r, t, style) = (crate::ground::radius(&p), Temper::of(&p), Style::of(&p));
            let meshes: Vec<CityMesh> = CITY_FORMS.map(|k| { let [a, _, _] = flora_city::meshes(k, style); a }).into();
            let decks = Arc::new(Decks::new(|k| meshes.get(k), style));
            // (What lies under the foot of a mesh is drawn down to the street: a lamp there became a bar of light.)
            assert!(!decks.1 || PLATES[..4].iter().all(|k| flora_city::meshes(CITY_FORMS[*k as usize], style).iter().all(|m| m.v.iter().all(|v| v.pos[1] >= 0.0))), "{code}: under its foot");
            // (Of a few quarters: among the works there are hardly any. In the towns of glass towers stand in the centres of affairs alone.)
            let (reach, many) = if style == Style::Panes { (60_000.0, 40) } else { (24_000.0, 6) };
            let plates: Vec<Plate> = near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), reach).into_iter().take(many).flat_map(|(_, n)| {
                let q = plan(&t, r, n);
                q.plates(Vec2::ZERO, 20_000.0).map(|s| Plate::new(&q, s, r, decks.clone())).collect::<Vec<_>>()
            }).collect();
            let mut kinds = [0; 6];
            for l in &plates {
                kinds[l.kind] += 1;
                if kinds[l.kind] > 1 {
                    continue;
                }
                let cell = (2.0 * l.half / N as f32).powi(2);
                let all: Vec<Vec2> = (0..N * N).map(|k| (vec2((k % N) as f32 + 0.5, (k / N) as f32 + 0.5) / N as f32 - 0.5) * 2.0 * l.half).filter(|p| l.deck(*p).is_some()).collect();
                let free = all.iter().filter(|p| !l.taken(**p)).count();
                println!("{code} kind {}: {} m, {:.0} m² of deck, {:.0} free", l.kind, 2.0 * l.half, all.len() as f32 * cell, free as f32 * cell);
                let least = if decks.1 { [2700.0, 2300.0, 850.0, 2200.0, 0.0, 0.0] } else { [1700.0, 2800.0, 650.0, 1850.0, 2400.0, 640.0] }[l.kind];
                assert!(all.len() as f32 * cell > least && free as f32 > all.len() as f32 * 0.75, "{code}: kind {}", l.kind);
                let c = l.free(Vec2::ZERO).unwrap();
                assert!(l.place(l.dir(c)).distance(c) < 0.05);
                let d = l.deck(c).unwrap();
                // (Its highest deck: one of them has two.)
                let over = all.iter().filter_map(|p| l.deck(*p)).fold(d, f64::max);
                // From above, from below, from the side, however fast; not beside it, nor over it.
                assert!(l.met((c, 400.0), (c, -100.0), 1.8).is_some_and(|m| m.distance(c) < 0.1));
                assert!(l.met((c, -100.0), (c, 60.0), 1.8).is_some());
                assert!(l.met((c - vec2(300.0, 0.0), d - 1.0), (c + vec2(300.0, 0.0), d - 1.0), 1.8).is_some_and(|m| m.x < c.x));
                assert!(l.met((c + vec2(300.0, 0.0), 400.0), (c + vec2(300.0, 0.0), -100.0), 1.8).is_none());
                assert!(l.met((c - vec2(300.0, 0.0), over + 2.5), (c + vec2(300.0, 0.0), over + 2.5), 1.8).is_none());
                assert!(l.away(c, d) < 0.1 && (l.away(c, over + 50.0) - 50.0).abs() < 2.5);
            }
            assert!(kinds[..if decks.1 { 4 } else { 6 }].iter().all(|k| *k > 0), "{code}: {kinds:?}");
        }
    }
}
