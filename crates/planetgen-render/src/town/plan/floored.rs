//! The city on a floor (ECP): where the other cities have a gulf down every street, one paved level goes from side to side of
//! a quarter, and of the next ones, and the houses stand on it. What is laid out: the avenues (`lay_out`, as everywhere, so
//! that the map and the look from orbit find them), the towers, the openings and the rifts. What piles up: all the rest,
//! ground shared out in uneven plots along the avenues and a few old streets that were there before them.
//!
//! The floor is a sheet of cells of `CELL` metres, each at the level of the city, lower (the terraces of a rift) or open;
//! it is laid in the largest squares that fit. Under it there is nothing yet: the lower town is to come.
//!
//! Every house is as tall on the plan as it is over the bottom of the streets: its height and `DECK` (`on_deck` in
//! ground_city.wgsl draws it from the floor up), so that all that reads a plan finds its roofs where they are.

use super::*;

/// What a house is good for: to fill lanes and terraces, to make the streets, to stand over several of them, to be seen afar.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Class {
    Small,
    Middling,
    Great,
    Tower,
}
/// One of the houses of its packs, at its true size (tools/ville/plancher_tailles.py), masts and all.
struct House {
    kind: u8,
    name: &'static str,
    class: Class,
    wide: f32,
    deep: f32,
    tall: f32,
}
const HOUSES: &[House] = &[
    House { kind: 0, name: "La Proue", class: Class::Small, wide: 48.6, deep: 43.6, tall: 74.6 },
    House { kind: 1, name: "L'Équerre", class: Class::Small, wide: 56.0, deep: 56.0, tall: 53.5 },
    House { kind: 2, name: "Le Trapèze", class: Class::Small, wide: 46.4, deep: 46.0, tall: 52.1 },
    House { kind: 3, name: "Le Carrefour", class: Class::Small, wide: 44.0, deep: 44.0, tall: 50.1 },
    House { kind: 4, name: "La Fourche", class: Class::Tower, wide: 64.0, deep: 52.0, tall: 345.6 },
    House { kind: 5, name: "L'Alcôve", class: Class::Tower, wide: 66.0, deep: 60.0, tall: 290.6 },
    House { kind: 6, name: "Le Tremplin", class: Class::Tower, wide: 70.0, deep: 46.0, tall: 272.6 },
    House { kind: 7, name: "Le Menhir", class: Class::Tower, wide: 69.0, deep: 68.0, tall: 201.5 },
    House { kind: 8, name: "Le Grand Fût", class: Class::Tower, wide: 102.0, deep: 66.0, tall: 959.4 },
    House { kind: 9, name: "L'Obélisque", class: Class::Tower, wide: 118.0, deep: 98.0, tall: 859.4 },
    House { kind: 10, name: "Le Coin", class: Class::Tower, wide: 116.0, deep: 90.0, tall: 646.4 },
    House { kind: 21, name: "Le Couvercle", class: Class::Tower, wide: 110.0, deep: 88.0, tall: 548.4 },
    House { kind: 24, name: "Le Genou", class: Class::Small, wide: 34.0, deep: 30.0, tall: 76.6 },
    House { kind: 25, name: "Le Pli", class: Class::Small, wide: 26.0, deep: 27.1, tall: 86.6 },
    House { kind: 26, name: "La Loge", class: Class::Small, wide: 42.0, deep: 28.0, tall: 48.6 },
    House { kind: 27, name: "Le Faîte", class: Class::Small, wide: 44.0, deep: 44.0, tall: 46.1 },
    House { kind: 28, name: "Les Quatre Pans", class: Class::Small, wide: 30.0, deep: 30.0, tall: 81.6 },
    House { kind: 29, name: "Le Gousset", class: Class::Small, wide: 60.0, deep: 20.0, tall: 84.6 },
    House { kind: 30, name: "Le Lingot", class: Class::Small, wide: 64.0, deep: 26.0, tall: 17.1 },
    House { kind: 31, name: "La Grille", class: Class::Small, wide: 42.8, deep: 42.0, tall: 25.1 },
    House { kind: 32, name: "Le Fourreau", class: Class::Small, wide: 38.0, deep: 38.0, tall: 67.1 },
    House { kind: 33, name: "La Traversée", class: Class::Small, wide: 62.0, deep: 45.0, tall: 60.1 },
    House { kind: 34, name: "Les Cornes", class: Class::Small, wide: 52.0, deep: 28.0, tall: 65.6 },
    House { kind: 35, name: "Les Redents", class: Class::Small, wide: 62.0, deep: 29.0, tall: 30.1 },
    House { kind: 36, name: "Le Grand Panneau", class: Class::Tower, wide: 112.0, deep: 76.0, tall: 694.4 },
    House { kind: 37, name: "Le Biseau", class: Class::Tower, wide: 108.0, deep: 92.0, tall: 596.4 },
    House { kind: 38, name: "Le Diptyque", class: Class::Tower, wide: 112.0, deep: 84.0, tall: 811.4 },
    House { kind: 39, name: "La Porte", class: Class::Tower, wide: 280.0, deep: 120.0, tall: 516.4 },
    House { kind: 40, name: "L'Étrave", class: Class::Tower, wide: 89.8, deep: 97.2, tall: 729.1 },
    House { kind: 41, name: "Le Faisceau", class: Class::Tower, wide: 104.0, deep: 100.0, tall: 944.1 },
    House { kind: 42, name: "L'Équerre", class: Class::Tower, wide: 98.0, deep: 104.0, tall: 790.1 },
    House { kind: 43, name: "Le Chas", class: Class::Tower, wide: 112.0, deep: 54.0, tall: 774.1 },
    House { kind: 44, name: "La Voile", class: Class::Tower, wide: 119.0, deep: 55.0, tall: 725.1 },
    House { kind: 45, name: "La Facette", class: Class::Tower, wide: 94.0, deep: 94.0, tall: 804.1 },
    House { kind: 46, name: "La Selle", class: Class::Great, wide: 260.0, deep: 75.8, tall: 195.6 },
    House { kind: 47, name: "Le Peigne", class: Class::Great, wide: 256.0, deep: 164.5, tall: 143.6 },
    House { kind: 48, name: "Les Deux Dalles", class: Class::Great, wide: 146.0, deep: 136.0, tall: 203.6 },
    House { kind: 49, name: "La Spirale", class: Class::Great, wide: 184.0, deep: 176.0, tall: 203.6 },
    House { kind: 50, name: "Le Taillé", class: Class::Middling, wide: 86.0, deep: 86.0, tall: 116.1 },
    House { kind: 51, name: "La Forge", class: Class::Middling, wide: 112.0, deep: 68.0, tall: 114.1 },
    House { kind: 52, name: "L'Îlot Pointu", class: Class::Middling, wide: 80.7, deep: 75.9, tall: 96.0 },
    House { kind: 53, name: "La Cuvette", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 106.6 },
    House { kind: 54, name: "Le Porche", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 134.6 },
    House { kind: 55, name: "Les Sheds", class: Class::Middling, wide: 111.6, deep: 110.0, tall: 90.1 },
    House { kind: 63, name: "Le Glacis", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 70.1 },
    House { kind: 64, name: "Les Quatre Plis", class: Class::Middling, wide: 112.0, deep: 70.0, tall: 92.1 },
    House { kind: 65, name: "Le Chevron", class: Class::Middling, wide: 106.8, deep: 76.7, tall: 107.3 },
    House { kind: 66, name: "L'Équerre", class: Class::Middling, wide: 104.0, deep: 92.0, tall: 118.1 },
    House { kind: 67, name: "La Quille", class: Class::Middling, wide: 100.5, deep: 53.7, tall: 98.1 },
    House { kind: 68, name: "Le Berceau", class: Class::Middling, wide: 110.0, deep: 64.0, tall: 108.1 },
    House { kind: 69, name: "Le Faîte", class: Class::Middling, wide: 100.0, deep: 68.0, tall: 100.1 },
    House { kind: 70, name: "Le Peigne", class: Class::Middling, wide: 114.4, deep: 84.0, tall: 86.1 },
    House { kind: 71, name: "Les Trois Losanges", class: Class::Middling, wide: 96.6, deep: 96.6, tall: 124.1 },
    House { kind: 72, name: "La Croisée", class: Class::Middling, wide: 92.0, deep: 86.0, tall: 148.6 },
    House { kind: 73, name: "La Voile", class: Class::Middling, wide: 112.0, deep: 80.0, tall: 142.6 },
    House { kind: 74, name: "Le Coup de Hache", class: Class::Middling, wide: 84.0, deep: 76.0, tall: 122.1 },
    House { kind: 75, name: "La Baïonnette", class: Class::Middling, wide: 114.0, deep: 62.0, tall: 91.1 },
    House { kind: 76, name: "La Béquille", class: Class::Tower, wide: 124.0, deep: 76.0, tall: 806.1 },
    House { kind: 77, name: "L'Entaille", class: Class::Tower, wide: 96.0, deep: 80.0, tall: 743.6 },
    House { kind: 78, name: "Le Donjon", class: Class::Tower, wide: 120.0, deep: 116.0, tall: 436.1 },
    House { kind: 79, name: "La Fracture", class: Class::Tower, wide: 98.0, deep: 78.0, tall: 793.6 },
    House { kind: 80, name: "Le Pignon", class: Class::Tower, wide: 108.0, deep: 84.0, tall: 709.1 },
    House { kind: 81, name: "L'Empennage", class: Class::Tower, wide: 120.0, deep: 120.0, tall: 958.1 },
    House { kind: 84, name: "Les Trois Branches", class: Class::Great, wide: 218.4, deep: 209.1, tall: 216.6 },
    House { kind: 85, name: "Le Paravent", class: Class::Great, wide: 309.5, deep: 107.7, tall: 181.7 },
    House { kind: 86, name: "La Mâchoire", class: Class::Great, wide: 160.0, deep: 144.0, tall: 162.6 },
    House { kind: 87, name: "Le Barrage", class: Class::Great, wide: 300.0, deep: 122.0, tall: 236.1 },
    House { kind: 95, name: "La Pente", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 132.6 },
    House { kind: 96, name: "Le Bloc Fendu", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 117.6 },
    House { kind: 97, name: "La Dalle", class: Class::Middling, wide: 110.2, deep: 110.2, tall: 59.6 },
    House { kind: 98, name: "L'Angle Abattu", class: Class::Middling, wide: 110.0, deep: 110.0, tall: 96.1 },
    House { kind: 105, name: "Le Canyon", class: Class::Great, wide: 124.0, deep: 281.0, tall: 420.1 },
    House { kind: 106, name: "L'Enceinte", class: Class::Great, wide: 270.0, deep: 270.0, tall: 400.1 },
];
/// The sign with the name of a great square: at its corners, and here and there in its streets, never nearer one another than this, metres.
const LAME: u8 = 128;
const SIGNS_APART: f32 = 220.0;
/// The one that hovers over the avenues: how far from one to the next, metres, and how high over the pavement.
pub(crate) const FLYER: u8 = 122;
const FLYERS_APART: (f32, f32) = (90.0, 210.0);
const FLYERS_HIGH: (f32, f32) = (8.5, 13.0);
/// What stands on the pavement (tools/ville/recettes_plancher.py): a door, a covered passage, a lamp, people.
const LAMP: u8 = 134;
const PEOPLE: [u8; 2] = [120, 121];
/// Little scenes along the streets (the end of recettes_plancher.py): how long, how deep, how often. A cafe, a
/// delivery, machines, a lift, vehicles on their stand, a bench and its sculpture, a hatch opened.
const SCENES: [(u8, f32, f32, f32); 7] = [
    (130, 13.6, 4.9, 1.0), (123, 12.8, 4.3, 0.6), (124, 9.0, 2.6, 1.0),
    (131, 6.8, 5.2, 0.45), (125, 14.2, 4.4, 0.7), (129, 9.0, 2.8, 1.0), (126, 8.6, 4.2, 0.5),
];
/// Cables and lamps over a lane, from side to side.
const GANTRY: u8 = 127;
/// What closes a lower street that goes no further; the stairs from a terrace of a rift up to the next, in a cell against its
/// wall (its back at +y), and how far apart they are along one terrace, metres.
const GATE: u8 = 132;
const STAIR: u8 = 133;
const STAIRS_APART: f32 = 320.0;

/// The golden statues of Malitia (`STATUES` in flora_city.rs, tools/ville/sortes.py): their names, in the order of their kinds.
const MALITIAS: [&str; 3] = ["La Sentinelle", "L'Appel", "Le Linceul"];
const MALITIA: u8 = *crate::flora_city::STATUES.start() as u8;
/// Which of them go where: down the avenues, where they cross, on the boulevards and by the stairs, seen from all round; with their
/// back to a wall.
const AHEAD: [u8; 2] = [0, 1];
const BACKED: [u8; 3] = [2, 2, 1];
/// Most of them in a quarter.
const MOST_STATUES: usize = 1900;

/// Side of a cell of the floor, metres; its levels under the city's, and what is open.
const CELL: f32 = 20.0;
const DROP: f32 = 30.0;
const OPEN: u8 = 255;
/// Where a whole block lies, which brings its own ground (`flora_city::is_isle`): its side, metres.
const ISLE: u8 = 254;
const ISLE_WIDE: f32 = 240.0;
/// Its two lower streets come out of each side so far from the middle, so deep under the pavement (PORTES, BAS in tools/ville/ilots/plan.py).
const ISLE_GATES: [f32; 2] = [-66.0, 66.0];
const ISLE_DEEP: f32 = 36.0;
const ISLE_KINDS: (u8, u8) = (*crate::flora_city::ISLES.start() as u8, *crate::flora_city::ISLES.end() as u8);
/// How many houses each of them is made of, all with a number (tools/ville/numeros.py tells them).
const ISLE_HOUSES: [u32; 12] = [108, 118, 126, 108, 121, 133, 97, 120, 121, 94, 127, 129];
fn numbers_of(kind: u8) -> u32 {
    kind.checked_sub(ISLE_KINDS.0).map_or(1, |k| ISLE_HOUSES[k as usize])
}
/// Whether what parts two quarters is a void, by half its width: all but the boulevards.
fn gulf(half: f32) -> bool {
    half > BORDERS[0]
}
/// How far it is paved from the side of a quarter: a boulevard whole, a void not at all.
fn shore(half: f32) -> f32 {
    if gulf(half) { 0.0 } else { half }
}
/// How far from the brink the houses along it stand, metres.
const BRINK: (f32, f32) = (2.0, 3.0);

/// Half the width of the walk along each side of a boulevard, metres.
const WALK: f32 = 15.0;

/// How wide the box of one is, its pavement and all, and how tall.
fn size_of(h: &House) -> [f32; 2] {
    [h.wide.max(h.deep) + 6.4, h.tall]
}
/// The same by its kind, None if it is none of them.
pub(crate) fn sized(kind: usize) -> Option<[f32; 2]> {
    HOUSES.iter().find(|h| h.kind as usize == kind).map(size_of)
}

/// The name of a statue.
pub(super) fn statue(kind: u8) -> Option<&'static str> {
    MALITIAS.get(kind.checked_sub(MALITIA)? as usize).copied()
}

/// The name of any of its houses.
pub(super) fn any_name(kind: u8) -> Option<&'static str> {
    HOUSES.iter().find(|h| h.kind == kind).map(|h| h.name)
}

/// The name of one that is worth looking for.
pub(super) fn name(kind: u8) -> Option<&'static str> {
    HOUSES.iter().find(|h| h.kind == kind && matches!(h.class, Class::Tower | Class::Great)).map(|h| h.name)
}

/// A rectangle along the axes of the quarter.
#[derive(Clone, Copy, Debug)]
struct Plot {
    lo: Vec2,
    hi: Vec2,
}
impl Plot {
    fn at(c: Vec2, size: Vec2) -> Plot {
        Plot { lo: c - size * 0.5, hi: c + size * 0.5 }
    }
    fn size(&self) -> Vec2 {
        self.hi - self.lo
    }
    fn middle(&self) -> Vec2 {
        (self.lo + self.hi) * 0.5
    }
    fn grown(&self, by: f32) -> Plot {
        Plot { lo: self.lo - by, hi: self.hi + by }
    }
    fn meets(&self, o: &Plot) -> bool {
        self.lo.cmplt(o.hi).all() && self.hi.cmpgt(o.lo).all()
    }
    fn holds(&self, p: Vec2) -> bool {
        p.cmpge(self.lo).all() && p.cmple(self.hi).all()
    }
    fn corners(&self) -> [Vec2; 4] {
        [self.lo, vec2(self.hi.x, self.lo.y), self.hi, vec2(self.lo.x, self.hi.y)]
    }
}

/// A rectangle that looks any way as plots, the smaller the more it lies askew.
fn parts(c: Vec2, way: Vec2, size: Vec2) -> Vec<Plot> {
    let n = (size * way.abs().min_element().max(1e-3) / 3.0).ceil();
    let one = size / n;
    let own = way.abs() * one.x + way.perp().abs() * one.y;
    (0..(n.x * n.y) as i32).map(|k| {
        let q = (vec2((k % n.x as i32) as f32, (k / n.x as i32) as f32) + 0.5) * one - size * 0.5;
        Plot::at(c + way * q.x + way.perp() * q.y, own)
    }).collect()
}

/// Plots by the squares of 128 metres they touch.
struct Taken {
    all: Vec<Plot>,
    cells: std::collections::HashMap<(i32, i32), Vec<u32>>,
}
impl Taken {
    const WIDE: f32 = 128.0;
    fn over(p: &Plot) -> impl Iterator<Item = (i32, i32)> + use<> {
        let at = |v: f32| (v / Self::WIDE).floor() as i32;
        let (x0, x1, y0, y1) = (at(p.lo.x), at(p.hi.x), at(p.lo.y), at(p.hi.y));
        (y0..=y1).flat_map(move |y| (x0..=x1).map(move |x| (x, y)))
    }
    fn add(&mut self, p: Plot) {
        for c in Self::over(&p) {
            self.cells.entry(c).or_default().push(self.all.len() as u32);
        }
        self.all.push(p);
    }
    fn first(&self, p: &Plot) -> Option<usize> {
        Self::over(p).find_map(|c| self.cells.get(&c)?.iter().map(|&k| k as usize).find(|&k| self.all[k].meets(p)))
    }
    fn free(&self, p: &Plot) -> bool {
        self.first(p).is_none()
    }
}

/// The floor: a level for each cell, 0 that of the city.
struct Floor {
    n: usize,
    from: Vec2,
    level: Vec<u8>,
}
impl Floor {
    fn cell(&self, p: Vec2) -> Option<usize> {
        let q = ((p - self.from) / CELL).floor();
        (q.x >= 0.0 && q.y >= 0.0 && q.x < self.n as f32 && q.y < self.n as f32).then(|| q.y as usize * self.n + q.x as usize)
    }
    fn at(&self, p: Vec2) -> u8 {
        self.cell(p).map_or(OPEN, |c| self.level[c])
    }
    /// Lowers it there, never raises it; whole cells.
    fn cut(&mut self, p: Plot, level: u8) {
        let [a, b] = [p.lo, p.hi].map(|q| ((q - self.from) / CELL).round().max(Vec2::ZERO).min(Vec2::splat(self.n as f32)));
        for y in a.y as usize..b.y as usize {
            for l in &mut self.level[y * self.n + a.x as usize..y * self.n + b.x as usize] {
                *l = (*l).max(level);
            }
        }
    }
    /// The nearest line between two cells.
    fn snap(&self, p: Vec2) -> Vec2 {
        self.from + ((p - self.from) / CELL).round() * CELL
    }
    /// Whether all of a plot lies at one level.
    fn even(&self, p: &Plot, level: u8) -> bool {
        let steps = (p.size() / (CELL * 0.75)).ceil().max(Vec2::ONE);
        (0..=steps.y as i32).all(|j| (0..=steps.x as i32).all(|i| self.at(p.lo + p.size() * vec2(i as f32, j as f32) / steps) == level))
    }
}

struct Piler {
    d: Dice,
    floor: Floor,
    /// What is laid along the sides, where there are no whole cells.
    bands: Vec<Built>,
    taken: Taken,
    avenues: Vec<Avenue>,
    /// The boulevards it shares with the next quarters: their middles, looking out, from where to where.
    boulevards: Vec<(Avenue, f32, f32)>,
    ground: Lot,
    /// Points along the old streets, some metres apart, by squares of 64.
    old: std::collections::HashMap<(i32, i32), Vec<Vec2>>,
    hearts: Vec<(Vec2, f32)>,
    /// The towns within the town, each of one of three greys.
    greys: Vec<(Vec2, u8)>,
    houses: Vec<(Built, u8, Class)>,
    wares: Vec<Built>,
    /// Whole blocks, and their greys.
    isles: Vec<(Built, u8)>,
    /// The cells stairs come up to, and the side they come from.
    landings: std::collections::HashSet<(usize, usize)>,
    /// How much larger the plots are than usual: a quarter has room for so many houses.
    coarse: f32,
}

impl Piler {
    fn grey(&mut self, c: Vec2) -> u8 {
        if self.d.chance(0.14) {
            return self.d.below(3) as u8;
        }
        self.greys.iter().min_by(|a, b| a.0.distance_squared(c).total_cmp(&b.0.distance_squared(c))).map_or(1, |g| g.1)
    }

    /// Puts a house in the middle of a plot, `turns` quarters round.
    fn build(&mut self, h: &House, c: Vec2, size: f32, high: f32, turns: usize, level: u8) -> Plot {
        let own = if turns % 2 == 0 { vec2(h.wide, h.deep) } else { vec2(h.deep, h.wide) } * size;
        self.stand(h, c, size, high, turned(Vec2::X, turns), level);
        let p = Plot::at(c, own);
        self.taken.add(p);
        p
    }
    /// The house alone, looking any way.
    fn stand(&mut self, h: &House, c: Vec2, size: f32, high: f32, way: Vec2, level: u8) {
        let grey = self.grey(c);
        let seed = self.d.next() as u32;
        // (Its box is square, as wide as its longer side: `large` in plancher_tailles.py.)
        let s = Square { c, half: size_of(h)[0] * 0.5 * size, way };
        self.houses.push((Built { s, tall: DECK + h.tall * high, lift: -DROP * level as f32, kind: h.kind, seed, zone: 0, rim: 0.0 }, grey, h.class));
    }

    /// The houses along a void, from `a` to `b`, square to it whichever way it runs: wall to wall, two or three metres from the
    /// brink, open only where an avenue or an old street comes out.
    fn brink(&mut self, a: Vec2, b: Vec2) {
        let (way, long) = ((b - a).normalize_or(Vec2::X), a.distance(b));
        let back = (b - a).perp().normalize_or_zero();
        let mut s = 2.0;
        'along: while s < long - 20.0 {
            for _ in 0..6 {
                let class = if self.d.chance(0.6) { Class::Small } else { Class::Middling };
                let of: Vec<&House> = HOUSES.iter().filter(|h| h.class == class).collect();
                let h = of[self.d.below(of.len())];
                let (k, turns) = (self.d.range(0.85, 1.15), self.d.below(4));
                let size = if turns % 2 == 0 { vec2(h.wide, h.deep) } else { vec2(h.deep, h.wide) } * k;
                let from = a + way * s + back * self.d.range(BRINK.0, BRINK.1);
                let at = |x: f32, y: f32| from + way * x + back * y;
                let Some(parts) = self.askew(from, way, back, size) else { continue };
                // (A street comes out in the front alone: behind, it ends at the house and turns.)
                if (0..=(size.x / 5.0) as i32).any(|i| self.on_old(&Plot::at(at(i as f32 * 5.0, 5.0), Vec2::ZERO), 7.0)) {
                    continue;
                }
                let high = k * self.d.range(0.74, 1.14);
                self.stand(h, at(size.x * 0.5, size.y * 0.5), k, high, turned(way, turns), 0);
                parts.into_iter().for_each(|p| self.taken.add(p));
                s += size.x + self.d.pick(&[(0.6, 2.0), (1.2, 1.0), (3.0, 1.0), (5.0, 0.5)]);
                continue 'along;
            }
            s += 4.0;
        }
    }
    /// A rectangle that looks any way, from its corner on, as plots. None if it is not clear.
    fn askew(&self, from: Vec2, way: Vec2, back: Vec2, size: Vec2) -> Option<Vec<Plot>> {
        let at = |q: Vec2| from + way * q.x + back * q.y;
        let (c, r) = (at(size * 0.5), size * 0.5);
        let inside = [vec2(0.0, 0.0), vec2(size.x, 0.0), size, vec2(0.0, size.y)].iter().all(|q| self.ground.inside(at(*q), 1.0));
        let clear = self.avenues.iter().all(|v| (v.n.dot(c) - v.d).abs() > v.half + v.n.dot(way).abs() * r.x + v.n.dot(back).abs() * r.y + 1.0);
        if !inside || !clear {
            return None;
        }
        let steps = (size / 10.0).ceil();
        let firm = (0..=steps.y as i32).all(|j| (0..=steps.x as i32).all(|i| { let p = at(size * vec2(i as f32, j as f32) / steps); self.floor.at(p) == 0 || self.bands.iter().any(|b| b.s.away(p) <= 0.0) }));
        if !firm {
            return None;
        }
        let parts = parts(c, way, size);
        parts.iter().all(|p| self.taken.free(p)).then_some(parts)
    }

    /// Whether a plot is clear of the avenues and within the quarter.
    fn within(&self, p: &Plot, gap: f32) -> bool {
        p.corners().iter().all(|c| self.ground.inside(*c, gap)) && {
            let (c, r) = (p.middle(), p.size() * 0.5 + gap);
            self.avenues.iter().all(|a| (a.n.dot(c) - a.d).abs() > a.half + a.n.abs().dot(r))
        }
    }
    fn on_old(&self, p: &Plot, gap: f32) -> bool {
        let p = p.grown(gap);
        let at = |v: f32| (v / 64.0).floor() as i32;
        (at(p.lo.y)..=at(p.hi.y)).any(|y| (at(p.lo.x)..=at(p.hi.x)).any(|x| self.old.get(&(x, y)).is_some_and(|l| l.iter().any(|q| p.holds(*q)))))
    }

    /// A tower near a point, if there is room for one.
    fn tower(&mut self, near: Vec2, loose: f32, class: Class, size: (f32, f32)) -> bool {
        let of: Vec<&House> = HOUSES.iter().filter(|h| h.class == class).collect();
        let h = of[self.d.below(of.len())];
        let k = self.d.range(size.0, size.1);
        // (Less wide than it is low: a tower half as tall keeps three quarters of its girth.)
        let wide = if class == Class::Tower && h.tall > 380.0 { k.sqrt().max(0.62) } else { k };
        for i in 0..10 {
            let c = (near + Vec2::from_angle(self.d.unit() * 6.283) * loose * self.d.unit().sqrt() * (0.3 + 0.1 * i as f32)).round();
            let turns = self.d.below(4);
            let own = if turns % 2 == 0 { vec2(h.wide, h.deep) } else { vec2(h.deep, h.wide) } * wide;
            let p = Plot::at(c, own);
            if self.within(&p, 4.0) && self.taken.free(&p.grown(7.0)) && self.floor.even(&p.grown(6.0), 0) {
                self.build(h, c, wide, k, turns, 0);
                return true;
            }
        }
        false
    }

    /// The house that fills a plot best: which, how large, which way round. None if none does.
    fn fitting(&mut self, size: Vec2, classes: &[Class], spare: f32) -> Option<(&'static House, f32, usize)> {
        let mut of: Vec<(&House, f32, usize)> = Vec::new();
        for h in HOUSES.iter().filter(|h| classes.contains(&h.class)) {
            for turns in 0..2 {
                let own = if turns == 0 { vec2(h.wide, h.deep) } else { vec2(h.deep, h.wide) };
                let k = (size / own).min_element();
                let filled = own.x * own.y * k * k / (size.x * size.y);
                if (0.82..1.22).contains(&k) && filled > 1.0 - spare {
                    of.push((h, k, turns));
                }
            }
        }
        if of.is_empty() {
            return None;
        }
        let (h, k, turns) = of[self.d.below(of.len())];
        Some((h, k, turns + 2 * self.d.below(2)))
    }

    /// Shares a piece of ground out in uneven plots, a house on each.
    fn share(&mut self, p: Plot, depth: u32) {
        let s = p.size();
        let (long, short) = (s.max_element(), s.min_element());
        if short < 17.0 || depth > 16 {
            return;
        }
        // (All of it in the way of something: nothing to look for within.)
        if long < 170.0 * self.coarse && long / short < 4.2 {
            let whole = self.within(&p, 1.0) && self.taken.free(&p.grown(0.2)) && self.floor.even(&p.grown(5.0), 0) && !self.on_old(&p, 8.5);
            if whole && (long < 74.0 * self.coarse || self.d.chance(0.55)) {
                if let Some((h, k, turns)) = self.fitting(s, &[Class::Small, Class::Middling], if long < 46.0 { 0.38 } else { 0.22 }) {
                    let near = self.hearts.iter().map(|h| 1.0 - (h.0.distance(p.middle()) / 900.0).min(1.0)).fold(0.0, f32::max);
                    let high = k * self.d.range(0.74, 1.14) * (1.0 + 0.40 * near);
                    self.build(h, p.middle(), k, high, turns, 0);
                    return;
                }
            }
        }
        if long < 38.0 {
            return;
        }
        let at = self.d.range(0.32, 0.68) * long;
        let gap = if long > 420.0 { self.d.range(13.0, 18.0) } else if long > 190.0 { self.d.range(6.0, 10.0) } else { self.d.pick(&[(0.6, 2.0), (1.2, 1.0), (3.0, 1.0), (5.0, 1.0)]) } * 0.5;
        let (mut a, mut b) = (p, p);
        if s.x > s.y {
            (a.hi.x, b.lo.x) = (p.lo.x + at - gap, p.lo.x + at + gap);
        } else {
            (a.hi.y, b.lo.y) = (p.lo.y + at - gap, p.lo.y + at + gap);
        }
        self.share(a, depth + 1);
        self.share(b, depth + 1);
    }

    /// Towns of whole blocks in a lot, side by side: so their lower streets meet.
    fn isles(&mut self, lot: &Plot) {
        let wide = Vec2::splat(ISLE_WIDE);
        let from = self.floor.snap(lot.lo + CELL * 0.5);
        let many = ((lot.hi - from) / wide).floor();
        if many.min_element() < 1.0 {
            return;
        }
        // (A middle for each town, as far apart as they are wide.)
        let count = (many.x * many.y / 22.0).ceil() as usize;
        let towns: Vec<(Vec2, f32)> = (0..count).map(|_| (vec2(self.d.range(lot.lo.x, lot.hi.x), self.d.range(lot.lo.y, lot.hi.y)), self.d.range(380.0, 760.0))).collect();
        for j in 0..many.y as i32 {
            for i in 0..many.x as i32 {
                let lo = from + vec2(i as f32, j as f32) * wide;
                let q = Plot { lo, hi: lo + wide };
                let c = q.middle();
                if !towns.iter().any(|t| t.0.distance(c) < t.1) || !self.within(&q, 2.0) || !self.taken.free(&q.grown(-0.1)) || !self.level(&q.grown(CELL * 0.5)) {
                    continue;
                }
                let grey = self.grey(c);
                let turns = self.d.below(4);
                let kind = ISLE_KINDS.0 + self.d.below((ISLE_KINDS.1 - ISLE_KINDS.0 + 1) as usize) as u8;
                let seed = self.d.next() as u32;
                self.isles.push((Built { s: Square { c, half: ISLE_WIDE * 0.5 + 0.03, way: turned(Vec2::X, turns) }, tall: ISLE_WIDE, lift: 0.0, kind, seed, zone: 0, rim: 0.0 }, grey));
                self.taken.add(q.grown(-0.25));
                self.floor.cut(q, ISLE);
            }
        }
    }
    /// Gates where their lower streets find no other block to go on into.
    fn gates(&mut self) {
        for k in 0..self.isles.len() {
            let c = self.isles[k].0.s.c;
            for side in 0..4 {
                let out = turned(Vec2::X, side);
                if self.floor.at(c + out * (ISLE_WIDE * 0.5 + 1.0)) != ISLE {
                    for aside in ISLE_GATES {
                        self.ware(GATE, c + out * (ISLE_WIDE * 0.5 - 0.5) + out.perp() * aside, out.perp(), -ISLE_DEEP);
                    }
                }
            }
        }
    }
    /// Whether all of a plot is the floor itself, or whole blocks.
    fn level(&self, p: &Plot) -> bool {
        let n = (p.size() / (CELL * 0.75)).ceil();
        (0..=n.y as i32).all(|j| (0..=n.x as i32).all(|i| matches!(self.floor.at(p.lo + p.size() * vec2(i as f32, j as f32) / n), 0 | ISLE)))
    }

    /// An old street from one side of a lot to the other, bent here and there.
    fn wander(&mut self, lot: &Plot) {
        let s = lot.size();
        let along = self.d.chance(s.x / (s.x + s.y));
        let (long, wide) = if along { (s.x, s.y) } else { (s.y, s.x) };
        let n = (long / 420.0).round().max(2.0) as usize;
        let (mut y, lean) = (wide * self.d.range(0.12, 0.88), self.d.range(-0.35, 0.35) * long);
        let mut last: Option<Vec2> = None;
        for k in 0..=n {
            let q = vec2(long * k as f32 / n as f32, y);
            let q = lot.lo + if along { q } else { vec2(q.y, q.x) };
            if let Some(a) = last {
                let steps = (a.distance(q) / 7.0).ceil();
                for i in 0..steps as usize {
                    let p = a + (q - a) * i as f32 / steps;
                    self.old.entry(((p.x / 64.0).floor() as i32, (p.y / 64.0).floor() as i32)).or_default().push(p);
                }
            }
            last = Some(q);
            y = (y + lean / n as f32 + self.d.range(-90.0, 90.0)).clamp(20.0, (wide - 20.0).max(21.0));
        }
    }

    /// A rift through a lot: a void with two terraces on each side, none of whose edges runs straight for long.
    fn rift(&mut self, lot: &Plot) {
        let s = lot.size();
        let along = s.x > s.y;
        let (long, wide) = if along { (s.x, s.y) } else { (s.y, s.x) };
        let from = CELL * (self.d.range(60.0, 160.0) / CELL).round();
        let n = ((long - 2.0 * from) / CELL) as usize;
        let mut middle = wide * self.d.range(0.42, 0.58);
        let lean = self.d.range(-0.7, 0.7);
        let mut stay = 8;
        let mut line = vec![middle; n];
        // (Each edge keeps its place for a while, then steps aside.)
        let mut edge = [self.d.range(70.0, 110.0), 0.0, 0.0, 0.0, 0.0, 0.0];
        let mut left = [0usize; 6];
        for k in 0..n {
            for (i, (e, left)) in edge.iter_mut().zip(&mut left).enumerate() {
                if *left == 0 {
                    *left = 3 + self.d.below(10);
                    *e = if i < 2 { self.d.pick(&[(60.0, 1.0), (80.0, 1.2), (100.0, 1.0), (130.0, 0.5)]) } else { self.d.pick(&[(20.0, 0.7), (40.0, 1.0), (60.0, 1.0), (80.0, 0.8), (120.0, 0.4)]) };
                }
                *left -= 1;
            }
            // (Its line too steps aside now and then, the same way more often than not.)
            stay -= 1;
            if stay == 0 {
                stay = 7 + self.d.below(12);
                let aside = CELL * self.d.pick(&[(1.0, 1.0), (2.0, 1.0), (3.0, 0.5)]) * if self.d.chance(0.5 + 0.5 * lean) { 1.0 } else { -1.0 };
                middle = (middle + aside).clamp(wide * 0.36, wide * 0.64);
            }
            line[k] = middle;
            // (It closes at both ends in three steps.)
            let end = [0.0, 0.45, 0.75, 1.0][(k.min(n - 1 - k) / 4).min(3)];
            let row = |a: f32, b: f32| {
                let (x, y0, y1) = (from + k as f32 * CELL, middle - a, middle + b);
                if along { Plot { lo: lot.lo + vec2(x, y0), hi: lot.lo + vec2(x + CELL, y1) } } else { Plot { lo: lot.lo + vec2(y0, x), hi: lot.lo + vec2(y1, x + CELL) } }
            };
            let (a, b) = (edge[0] * end, edge[1] * end);
            let (a1, b1) = (a + edge[2] * (0.4 + 0.6 * end), b + edge[3] * (0.4 + 0.6 * end));
            self.floor.cut(row(a1 + edge[4], b1 + edge[5]), 1);
            self.floor.cut(row(a1, b1), 2);
            if end > 0.0 {
                self.floor.cut(row(a, b), OPEN);
            }
        }
        self.stairs(lot);
        // What was built on the terraces.
        let tries = (long / 2.2) as usize;
        for _ in 0..tries {
            let x = self.d.range(from, long - from);
            let y = line[(((x - from) / CELL) as usize).min(n - 1)] + self.d.range(-330.0, 330.0);
            let c = lot.lo + if along { vec2(x, y) } else { vec2(y, x) };
            let level = self.floor.at(c);
            if level != 1 && level != 2 {
                continue;
            }
            let of: Vec<&House> = HOUSES.iter().filter(|h| h.class == Class::Small).collect();
            let h = of[self.d.below(of.len())];
            let (k, turns) = (self.d.range(0.80, 1.05), self.d.below(4));
            let p = Plot::at(c, if turns % 2 == 0 { vec2(h.wide, h.deep) } else { vec2(h.deep, h.wide) } * k);
            if self.taken.free(&p.grown(2.0)) && self.floor.even(&p.grown(2.6), level) {
                let high = k * self.d.pick(&[(0.55, 1.0), (0.8, 1.0), (1.1, 0.8), (1.4, 0.4)]);
                self.build(h, c, k, high, turns, level);
            }
        }
    }

    /// Stairs to every terrace of a rift, each from the one above; what none can lead to is lifted, or opened.
    fn stairs(&mut self, lot: &Plot) {
        for (level, to) in [(2, 1), (1, OPEN), (2, OPEN)] {
            for piece in self.pieces(lot, level) {
                if self.walls(&piece, level).is_empty() {
                    piece.iter().for_each(|&c| self.floor.level[c] = to);
                }
            }
        }
        for level in [1, 2] {
            for piece in self.pieces(lot, level) {
                let mut walls = self.walls(&piece, level);
                let first = self.d.below(walls.len().max(1)).min(walls.len());
                walls.rotate_left(first);
                // (Rather where the wall goes straight on.)
                let set: std::collections::HashSet<_> = walls.iter().copied().collect();
                walls.sort_by_key(|&(c, side)| [1, 3].iter().filter(|q| !set.contains(&(self.beside(c, side + *q), side))).count());
                let mut feet: Vec<Vec2> = Vec::new();
                for (c, side) in walls {
                    let (at, up) = (self.middle(c), turned(Vec2::X, side));
                    let foot = Plot::at(at + up * (CELL * 0.5 - 4.25), up.abs() * 8.5 + up.perp().abs() * CELL);
                    let head = Plot::at(at + up * (CELL * 0.5 + 3.0), up.abs() * 6.0 + up.perp().abs() * CELL);
                    if feet.iter().any(|f| f.distance(at) < STAIRS_APART) || !self.taken.free(&foot.grown(2.5)) || !self.taken.free(&head.grown(-0.1)) {
                        continue;
                    }
                    self.ware(STAIR, at + up * (CELL * 0.5 - 4.2), up.perp(), -DROP * level as f32);
                    self.landings.insert((self.beside(c, side), (side + 2) % 4));
                    self.taken.add(foot.grown(2.5));
                    self.taken.add(head);
                    feet.push(at);
                }
                // (No room for any: a few cells, level with their neighbours then.)
                if feet.is_empty() {
                    let to = if self.walls(&piece, level).is_empty() { OPEN } else { level - 1 };
                    piece.iter().for_each(|&c| self.floor.level[c] = to);
                }
            }
        }
    }
    /// The cells of one level in a lot, by pieces one can walk all over.
    fn pieces(&self, lot: &Plot, level: u8) -> Vec<Vec<usize>> {
        let (f, mut seen, mut out) = (&self.floor, std::collections::HashSet::new(), Vec::new());
        let [a, b] = [lot.lo, lot.hi].map(|p| ((p - f.from) / CELL).floor().as_uvec2());
        for from in (a.y as usize..=b.y as usize).flat_map(|y| (a.x as usize..=b.x as usize).map(move |x| y * f.n + x)) {
            let (mut piece, mut next) = (vec![], vec![from]);
            while let Some(c) = next.pop() {
                if f.level[c] == level && seen.insert(c) {
                    piece.push(c);
                    next.extend((0..4).map(|side| self.beside(c, side)));
                }
            }
            if !piece.is_empty() {
                out.push(piece);
            }
        }
        out
    }
    /// Where a piece lies under the next level: its cells, and on which side.
    fn walls(&self, piece: &[usize], level: u8) -> Vec<(usize, usize)> {
        piece.iter().flat_map(|&c| (0..4).map(move |side| (c, side))).filter(|&(c, side)| self.floor.level[self.beside(c, side)] == level - 1).collect()
    }
    fn beside(&self, c: usize, side: usize) -> usize {
        let out = turned(Vec2::X, side);
        (c as i64 + out.x as i64 + out.y as i64 * self.floor.n as i64) as usize
    }
    fn middle(&self, c: usize) -> Vec2 {
        self.floor.from + (vec2((c % self.floor.n) as f32, (c / self.floor.n) as f32) + 0.5) * CELL
    }

    fn ware(&mut self, kind: u8, c: Vec2, way: Vec2, lift: f32) {
        let [wide, tall] = own_size(kind);
        let seed = self.d.next() as u32;
        self.wares.push(Built { s: Square { c, half: wide * 0.5, way }, tall, lift: DECK + lift, kind, seed, zone: 0, rim: 0.0 });
    }
    /// Whether a spot of the pavement is clear.
    fn bare(&self, c: Vec2, size: f32) -> bool {
        let p = Plot::at(c, Vec2::splat(size));
        self.taken.free(&p) && self.floor.even(&p, 0)
    }

    /// Bridges from house to house. (Their doors are in their own walls: tools/ville/plancher_pied.py.)
    fn bridges(&mut self) {
        let plots: Vec<Plot> = self.taken.all.clone();
        let mut bridges = 0;
        let start = self.d.below(plots.len().max(1));
        // (From anywhere on, by leaps: if the room runs out, no part of the quarter is left without.)
        for k in 0..plots.len() {
            let own = (start + k * 7919) % plots.len();
            let p = plots[own];
            if self.floor.at(p.middle()) != 0 {
                continue;
            }
            for side in 0..4 {
                let out = turned(Vec2::X, side);
                let (deep, wide) = (p.size().dot(out.abs()) * 0.5, p.size().dot(out.perp().abs()));
                if wide < 20.0 {
                    continue;
                }
                let wall = p.middle() + out * deep;
                // A bridge to the house across the street.
                if bridges < 1400 && self.d.chance(0.07) {
                    let at = wall + out.perp() * wide * self.d.range(-0.3, 0.3);
                    let far = (2..11).find(|i| !self.taken.free(&Plot::at(at + out * (*i as f32 * 2.0), Vec2::splat(1.0))));
                    if let Some(i) = far.filter(|i| *i > 3) {
                        let gap = i as f32 * 2.0;
                        let (lift, seed) = (DECK + self.d.range(11.0, 26.0), self.d.next() as u32);
                        self.wares.push(Built { s: Square { c: at + out * gap * 0.5, half: (gap + 5.0) * 0.5, way: out }, tall: self.d.range(4.5, 6.5), lift, kind: BRIDGE, seed, zone: 0, rim: 0.0 });
                        bridges += 1;
                    }
                }
            }
        }
    }

    /// Whether a rectangle turned any way is bare pavement: `along` it `long` metres, `back` and `front` of its middle.
    fn open_at(&self, c: Vec2, along: Vec2, long: f32, back: f32, front: f32) -> bool {
        let (n, m) = ((long / 2.0).ceil() as i32, ((back + front) / 2.0).ceil() as i32);
        (0..=n).all(|i| (0..=m).all(|j| self.bare(c + along * (long * (i as f32 / n as f32 - 0.5)) + along.perp() * (-back + (back + front) * j as f32 / m as f32), 1.0)))
    }

    /// One of the little scenes, looking to `out`, if there is room for it, to pass before it and behind.
    fn scene(&mut self, c: Vec2, out: Vec2) -> bool {
        let all = SCENES.map(|s| (s, s.3));
        let (kind, long, deep, _) = self.d.pick(&all);
        let along = -out.perp();
        // (`along.perp()` looks the other way than the walls.)
        if !self.open_at(c, along, long, deep * 0.5 + 2.2, deep * 0.5 + 4.2) {
            return false;
        }
        self.ware(kind, c, along, 0.0);
        let (n, m) = ((long / 2.4).ceil(), (deep / 2.4).ceil());
        for k in 0..(n * m) as i32 {
            let at = vec2((k % n as i32) as f32 + 0.5, (k / n as i32) as f32 + 0.5) / vec2(n, m) - 0.5;
            self.taken.add(Plot::at(c + along * at.x * long + out * at.y * deep, Vec2::splat(2.4)));
        }
        true
    }

    /// Where people go about in the great streets, from where to where: the avenues, and along the houses the near side of the
    /// boulevards round the quarter, whose other side is the next one's.
    fn walks(&self) -> Vec<(Avenue, f32, f32)> {
        let own = self.avenues.iter().filter_map(|a| self.ground.chord(a.n * a.d, a.n.perp()).map(|(lo, hi)| (*a, lo, hi)));
        own.chain(self.boulevards.iter().map(|&(b, lo, hi)| (Avenue { d: b.d - b.half + WALK, half: WALK, ..b }, lo, hi))).collect()
    }

    /// A statue `tall` metres high that looks to `out`, if there is room for it and to walk round it, and no other close by.
    fn raise(&mut self, which: u8, c: Vec2, out: Vec2, tall: f32, apart: f32) -> bool {
        let kind = MALITIA + which;
        let [wide, high] = natural(kind);
        let wide = wide * tall / high;
        let near = |b: &Built, by: f32| b.s.c.distance(c) < b.s.half + wide * 0.5 + by;
        if !self.bare(c, wide + 2.4) || self.wares.iter().any(|b| b.kind >= MALITIA && near(b, apart) || b.kind == BRIDGE && near(b, 2.0) && tall > b.lift - DECK - 3.0) {
            return false;
        }
        let seed = self.d.next() as u32;
        self.wares.push(Built { s: Square { c, half: wide * 0.5, way: -out.perp() }, tall, lift: DECK, kind, seed, zone: 0, rim: 0.0 });
        self.taken.add(Plot::at(c, Vec2::splat(wide + 1.0)));
        true
    }

    /// The statues of Malitia, from a woman's height and half again to giants of forty metres: before who lands, where avenues cross, down
    /// their middle and along their walls, on the boulevards, at the head of stairs, in the old streets.
    fn statues(&mut self, places: &[Place], most: usize) {
        let from = self.wares.len();
        let of = |p: &mut Piler, some: &[u8]| some[p.d.below(some.len())];
        for q in places {
            let to = (q.view - q.stand).normalize_or(Vec2::X);
            let (which, tall) = (self.d.below(MALITIAS.len()) as u8, self.d.range(5.0, 7.5));
            // (As large as there is room for, and as near the middle of what one sees.)
            let _ = [tall, 3.8, 2.8].iter().any(|&tall| {
                [0.0, 0.2, -0.2, 0.4, -0.4, 0.65, -0.65].iter().any(|&turn| {
                    let way = to.rotate(Vec2::from_angle(turn));
                    [20.0, 16.0, 24.0, 12.0, 30.0].iter().any(|far| self.raise(which, q.stand + way * *far, -way, tall, 30.0))
                })
            });
        }
        // (Under the lowest of the skylanes, 25 m up, all but those that stand aside of them.)
        for (k, a) in self.avenues.clone().iter().enumerate() {
            for b in &self.avenues.clone()[..k] {
                let l = a.n.perp_dot(b.n);
                if l.abs() > 0.5 {
                    let c = vec2(a.d * b.n.y - b.d * a.n.y, b.d * a.n.x - a.d * b.n.x) / l;
                    let (which, tall) = (of(self, &AHEAD), self.d.range(6.5, (a.half.min(b.half) * 0.75).clamp(8.0, 21.0)));
                    self.raise(which, c, a.n.perp(), tall, 60.0);
                }
            }
        }
        for a in self.avenues.clone() {
            let Some((lo, hi)) = self.ground.chord(a.n * a.d, a.n.perp()) else { continue };
            let mut s = lo + self.d.range(60.0, 300.0);
            while s < hi - 40.0 {
                let (which, tall) = (of(self, &AHEAD), self.d.range(6.0, (a.half * 0.6).clamp(7.0, 19.0)));
                let out = a.n.perp() * if self.d.chance(0.5) { 1.0 } else { -1.0 };
                self.raise(which, a.n * a.d + a.n.perp() * s, out, tall, 45.0);
                s += self.d.range(140.0, 340.0);
            }
        }
        for (b, lo, hi) in self.boulevards.clone() {
            let mut s = lo + self.d.range(80.0, 500.0);
            while s < hi - 60.0 {
                let (which, tall) = (of(self, &AHEAD), self.d.range(6.5, 42.0));
                self.raise(which, b.n * (b.d - b.half + 23.0) + b.n.perp() * s, b.n, tall, 90.0);
                s += self.d.range(240.0, 560.0);
            }
        }
        let stairs: Vec<Square> = self.wares.iter().filter(|b| b.kind == STAIR).map(|b| b.s).collect();
        for s in stairs {
            let (up, which) = (-s.way.perp(), of(self, &AHEAD));
            for side in [-1.0, 1.0] {
                self.raise(which, s.c + up * 16.0 + s.way * 8.0 * side, up, 6.0, if side < 0.0 { 25.0 } else { 6.0 });
            }
        }
        for (a, lo, hi) in self.walks() {
            let mut s = lo + self.d.range(20.0, 160.0);
            while s < hi - 20.0 {
                let side = if self.d.chance(0.5) { 1.0 } else { -1.0 };
                let (which, tall) = (of(self, &BACKED), self.d.range(3.4, 5.2));
                self.raise(which, a.n * (a.d + side * (a.half - 3.2)) + a.n.perp() * s, -a.n * side, tall, 40.0);
                s += self.d.range(110.0, 260.0);
            }
        }
        let mut old: Vec<Vec2> = self.old.values().flatten().copied().collect();
        old.sort_by(|a, b| a.x.total_cmp(&b.x).then(a.y.total_cmp(&b.y)));
        for _ in 0..if old.is_empty() { 0 } else { old.len() / 12 } {
            if self.wares.len() - from >= most {
                break;
            }
            let c = old[self.d.below(old.len())];
            let (out, which, tall) = (turned(Vec2::X, self.d.below(4)), of(self, &BACKED), self.d.range(2.8, 4.2));
            // (Against the wall of the street on that side, if it has one.)
            if let Some(far) = (4..12).find(|i| !self.bare(c - out * *i as f32, tall * 0.9)) {
                self.raise(which, c - out * (far as f32 - 1.4), out, tall, 90.0);
            }
        }
    }

    /// Lamps, scenes and people, most of them in the old streets.
    fn life(&mut self, many: usize) {
        let mut old: Vec<Vec2> = self.old.values().flatten().copied().collect();
        old.sort_by(|a, b| a.x.total_cmp(&b.x).then(a.y.total_cmp(&b.y)));
        for k in (1..old.len()).rev() {
            let j = self.d.below(k + 1);
            old.swap(k, j);
        }
        let from = self.wares.len();
        for (k, c) in old.into_iter().enumerate() {
            if self.wares.len() - from >= many * 3 / 4 {
                break;
            }
            // (Which way the street goes: to the next of its points.)
            let at = |v: f32| (v / 64.0).floor() as i32;
            let next = (-1..2).flat_map(|y| (-1..2).map(move |x| (x, y))).filter_map(|(x, y)| self.old.get(&(at(c.x) + x, at(c.y) + y))).flatten().filter(|q| (2.0..9.0).contains(&q.distance(c))).min_by(|a, b| a.distance(c).total_cmp(&b.distance(c)));
            let Some(way) = next.map(|q| (*q - c).normalize()) else { continue };
            let side = way.perp() * if self.d.chance(0.5) { 1.0 } else { -1.0 };
            match k % 10 {
                0..=4 => {
                    // (As near the wall as leaves a way behind it.)
                    let _ = [8.0, 6.0, 4.0, 2.5].iter().any(|off| self.scene(c + side * *off, -side));
                }
                5 if self.d.chance(0.5) => {
                    if self.open_at(c, side, 14.4, 1.0, 1.0) {
                        self.ware(GANTRY, c, side, 0.0);
                        for e in [-6.5, 6.5] {
                            self.taken.add(Plot::at(c + side * e, Vec2::splat(1.6)));
                        }
                    }
                }
                5 | 6 | 7 => {
                    if let Some(p) = [7.5, 6.0, 4.5].map(|off| c + side * off).into_iter().find(|p| self.bare(*p, 2.0)) {
                        self.ware(LAMP, p, way, 0.0);
                        self.taken.add(Plot::at(p, Vec2::splat(2.0)));
                    }
                }
                _ => {
                    if self.bare(c, 9.0) {
                        let (kind, turn) = (PEOPLE[self.d.below(2)], self.d.unit() * 6.283);
                        self.ware(kind, c, Vec2::from_angle(turn), 0.0);
                    }
                }
            }
        }
        // Along the avenues: lamps in line, scenes by twos and threes on their sides, people anywhere.
        for (a, lo, hi) in self.walks() {
            let mut s = lo + 20.0;
            while s < hi - 20.0 && self.wares.len() - from < many {
                for side in [-1.0f32, 1.0] {
                    let c = a.n * (a.d + side * (a.half - 3.0)) + a.n.perp() * s;
                    if self.bare(c, 2.0) {
                        self.ware(LAMP, c, a.n.perp() * side, 0.0);
                    }
                    if a.half > 11.0 && self.d.chance(0.38) {
                        for k in 0..2 + self.d.below(2) {
                            let c = a.n * (a.d + side * (a.half - 6.8)) + a.n.perp() * (s + 10.0 + 17.0 * k as f32);
                            self.scene(c, -a.n * side);
                        }
                    }
                    let c = a.n * (a.d + side * a.half * self.d.range(0.2, 0.9)) + a.n.perp() * (s + self.d.range(6.0, 40.0));
                    if self.d.chance(0.45) && self.bare(c, 9.0) {
                        let (kind, turn) = (PEOPLE[self.d.below(2)], self.d.unit() * 6.283);
                        self.ware(kind, c, Vec2::from_angle(turn), 0.0);
                    }
                }
                s += 62.0;
            }
        }
    }
}

impl Piler {
    /// A sign with the name of the great square, if there is room for it, read by who comes along `way`. `seed`: 0 at a corner of the square.
    fn sign(&mut self, c: Vec2, way: Vec2, seed: u32) {
        let [wide, tall] = own_size(LAME);
        self.wares.push(Built { s: Square { c, half: wide * 0.5, way: way.perp() }, tall, lift: DECK, kind: LAME, seed, zone: 0, rim: 0.0 });
        self.taken.add(Plot::at(c, Vec2::splat(3.0)));
    }

    /// Signs that hover over the avenues, read by who comes along them, clear of the bridges.
    fn flyers(&mut self, most: usize) {
        // (Clear of the statues too.)
        let bridges: Vec<(Vec2, f32)> = self.wares.iter().filter(|b| b.kind == BRIDGE || b.kind >= MALITIA).map(|b| (b.s.c, if b.kind == BRIDGE { 16.0 } else { b.s.half + 6.0 })).collect();
        let mut spots: Vec<(Vec2, Vec2)> = Vec::new();
        for (a, lo, hi) in self.walks() {
            let mut s = lo + self.d.range(20.0, FLYERS_APART.1);
            while s < hi - 20.0 {
                spots.push((a.n * (a.d + a.half * self.d.range(-0.5, 0.5)) + a.n.perp() * s, a.n.rotate(Vec2::from_angle(self.d.range(-0.15, 0.15)))));
                s += self.d.range(FLYERS_APART.0, FLYERS_APART.1);
            }
        }
        // (Thinned out evenly if there is no room for all.)
        let every = spots.len().div_ceil(most.max(1)).max(1);
        for (c, way) in spots.into_iter().step_by(every) {
            if most > 0 && bridges.iter().all(|b| b.0.distance(c) > b.1) {
                let high = self.d.range(FLYERS_HIGH.0, FLYERS_HIGH.1);
                self.ware(FLYER, c, way, high);
            }
        }
    }

    /// Signs in the streets too: a little everywhere, not at each crossing. (Last of all, they move nothing that was there.)
    fn signs(&mut self, most: usize) {
        // (Where one may stand, and which way the street goes.)
        let mut spots: Vec<(Vec2, Vec2)> = Vec::new();
        let at = |v: f32| (v / 64.0).floor() as i32;
        for c in self.old.values().flatten() {
            let next = (-1..2).flat_map(|y| (-1..2).map(move |x| (x, y))).filter_map(|(x, y)| self.old.get(&(at(c.x) + x, at(c.y) + y))).flatten().filter(|q| (2.0..9.0).contains(&q.distance(*c))).min_by(|a, b| a.distance(*c).total_cmp(&b.distance(*c)));
            let Some(way) = next.map(|q| (*q - *c).normalize()) else { continue };
            spots.extend([7.0, -7.0, 5.0, -5.0, 3.5, -3.5].map(|off| (*c + way.perp() * off, way)));
        }
        for (a, lo, hi) in self.walks() {
            spots.extend((0..((hi - lo) / 40.0) as usize).flat_map(|k| [-1.0f32, 1.0].map(|side| (a.n * (a.d + side * (a.half - 5.5)) + a.n.perp() * (lo + 20.0 + 40.0 * k as f32), a.n.perp()))));
        }
        spots.sort_by(|(a, _), (b, _)| a.x.total_cmp(&b.x).then(a.y.total_cmp(&b.y)));
        for k in (1..spots.len()).rev() {
            let j = self.d.below(k + 1);
            spots.swap(k, j);
        }
        let cell = |c: Vec2| ((c.x / SIGNS_APART).floor() as i32, (c.y / SIGNS_APART).floor() as i32);
        let mut near: std::collections::HashMap<(i32, i32), Vec<Vec2>> = Default::default();
        for b in self.wares.iter().filter(|b| b.kind == LAME) {
            near.entry(cell(b.s.c)).or_default().push(b.s.c);
        }
        let mut left = most;
        for (c, way) in spots {
            let (x, y) = cell(c);
            if left == 0 {
                break;
            }
            if (-1..2).any(|i| (-1..2).any(|j| near.get(&(x + i, y + j)).is_some_and(|l| l.iter().any(|q| q.distance(c) < SIGNS_APART)))) || !self.bare(c, 3.0) {
                continue;
            }
            self.sign(c, way, 1 << 14);
            near.entry((x, y)).or_default().push(c);
            left -= 1;
        }
    }
}

/// The plates that hover here, in the language of its towers: how often each comes, and how far its quay reaches from its middle.
pub(super) const HOVER: [(u8, f32, f32); 4] = [(92, 1.0, 14.0), (89, 0.8, 15.5), (90, 0.55, 11.0), (91, 0.25, 9.6)];

/// Half of the true width of a house along a way: its square goes by its longer side.
pub(super) fn half_along(b: &Built, way: Vec2) -> f32 {
    let Some(h) = HOUSES.iter().find(|h| h.kind == b.kind) else { return b.s.half };
    b.s.half * if b.s.way.dot(way).abs() > 0.5 { h.wide } else { h.deep } / size_of(h)[0]
}

/// How wide and tall what stands on the pavement or hovers over it is.
pub(crate) fn own_size(kind: u8) -> [f32; 2] {
    match kind {
        LAMP => [4.0, 7.6],
        120 | 121 => [14.0, 2.2],
        // (As plancher_tailles.py has them.)
        123 => [13.0, 3.0],
        124 => [9.2, 4.6],
        125 => [14.2, 2.6],
        126 => [9.0, 2.6],
        GANTRY => [14.4, 7.8],
        GATE => [6.0, 33.0],
        STAIR => [20.0, 31.2],
        LAME => [2.0, 4.0],
        FLYER => [5.7, 3.2],
        129 => [9.4, 5.6],
        131 => [7.0, 6.6],
        89 => [32.0, 9.0],
        90 => [36.0, 7.6],
        91 => [21.0, 25.0],
        92 => [29.0, 7.6],
        _ => natural(kind),
    }
}

pub(super) fn plan(t: &Temper, radius: f64, n: Number) -> Quarter {
    let l = lay_out(t, radius, n);
    let rim = l.rim();
    let Layout { m, at, x, z, lots, .. } = l;
    let (ground, avenues) = (m.ground.clone(), m.avenues.clone());
    let mut d = dice(t, n, 70);

    // The sheet: over the ground and what is paved of the boulevards round it, in whole cells.
    let reach = shore;
    let paved = |p: Vec2| rim.iter().all(|&(a, b, half)| { let out = -(b - a).perp().normalize_or_zero(); out.dot(p - a) <= reach(half) });
    let (lo, hi) = ground.corners.iter().fold((Vec2::MAX, Vec2::MIN), |(a, b), c| (a.min(*c), b.max(*c)));
    let from = ((lo - 200.0) / CELL).floor() * CELL;
    // (In squares of sixteen cells, the largest it is laid in.)
    let cells = (((hi - from).max_element() + 200.0) / CELL / 16.0).ceil() as usize * 16;
    let mut floor = Floor { n: cells, from, level: vec![OPEN; cells * cells] };
    for y in 0..cells {
        let inside: Vec<bool> = (0..=cells).map(|x| [0, 1].iter().all(|j| paved(from + vec2(x as f32, (y + j) as f32) * CELL))).collect();
        for x in 0..cells {
            if inside[x] && inside[x + 1] {
                floor.level[y * cells + x] = 0;
            }
        }
    }

    // Where it ends askew, a band along the line between two quarters, or along the void.
    let zone = 0u16;
    let mut bands: Vec<Built> = Vec::new();
    for &(a, b, half) in &rim {
        let (way, out) = ((b - a).normalize_or(Vec2::X), -(b - a).perp().normalize_or_zero());
        let edge = reach(half);
        let long = a.distance(b) + 2.0 * edge;
        let many = (long / 40.0).ceil();
        let wide = long / many;
        for k in 0..many as usize {
            let c = a + way * (wide * (k as f32 + 0.5) - edge) + out * (edge - wide * 0.5);
            if paved(c) {
                let kind = if gulf(half) { QUAY } else { TILE_SMALL };
                bands.push(Built { s: Square { c, half: wide * 0.5 + 0.05, way: if kind == QUAY { -out.perp() } else { way } }, tall: DECK + 0.1, lift: 0.0, kind, seed: 0, zone, rim: 0.0 });
            }
        }
    }
    let area = ground.area();
    let size = area / 1.5e8;
    let greys = (0..(area / 5.0e5) as usize + 3).map(|k| (vec2(d.range(lo.x, hi.x), d.range(lo.y, hi.y)), (k % 3) as u8)).collect();
    let mut p = Piler { d, floor, bands, taken: Taken { all: vec![], cells: Default::default() }, avenues, boulevards: vec![], ground: ground.clone(), old: Default::default(), hearts: vec![], greys, houses: vec![], wares: vec![], isles: vec![], landings: Default::default(), coarse: size.sqrt().max(1.0) };

    p.boulevards = rim.iter().filter(|r| r.2 == BORDERS[0]).map(|&(a, b, half)| {
        let n = -(b - a).perp().normalize_or_zero();
        let (from, to) = (n.perp().dot(a), n.perp().dot(b));
        (Avenue { n, d: n.dot(a) + half, half, family: usize::from(n.x.abs() < 0.7) }, from.min(to), from.max(to))
    }).collect();

    // What is between the avenues, as boxes.
    let boxes: Vec<Plot> = lots.iter().map(|l| { let ((x0, x1), (y0, y1)) = (l.along(Vec2::X), l.along(Vec2::Y)); Plot { lo: vec2(x0, y0) + 3.0, hi: vec2(x1, y1) - 3.0 } }).collect();

    // The rifts, in the largest of the lots that go straight from avenue to avenue.
    let mut large: Vec<usize> = (0..lots.len()).filter(|&k| boxes[k].size().min_element() > 1150.0 && lots[k].area() > 0.985 * boxes[k].size().x * boxes[k].size().y * 0.98).collect();
    for k in (1..large.len()).rev() {
        let j = p.d.below(k + 1);
        large.swap(k, j);
    }
    for &k in large.iter().take(1 + (size * 1.6) as usize) {
        p.rift(&boxes[k]);
    }

    // The openings: trenches along the middle of the wide avenues, courts in the lots, more of them by a rift.
    for a in p.avenues.clone().into_iter().filter(|a| a.half > 28.0 && a.family < 2) {
        let way = a.n.perp();
        let Some((from, to)) = ground.chord(a.n * a.d, way) else { continue };
        let mut s = from + p.d.range(60.0, 300.0);
        while s < to - 200.0 {
            let long = p.d.pick(&[(80.0, 1.0), (120.0, 1.0), (160.0, 0.8)]);
            let c = p.floor.snap(a.n * a.d + way * (s + long * 0.5));
            let q = Plot::at(c, a.n.abs() * 40.0 + way.abs() * long);
            // (Not where another avenue crosses.)
            if p.avenues.iter().filter(|o| o.n.dot(a.n).abs() < 0.99).all(|o| (o.n.dot(c) - o.d).abs() > o.half + 30.0 + long * 0.5) && p.floor.even(&q, 0) && p.d.chance(0.55) {
                p.floor.cut(q, OPEN);
            }
            s += long + p.d.range(60.0, 340.0);
        }
    }
    for _ in 0..(area / 1.1e6) as usize {
        let c = p.floor.snap(vec2(p.d.range(lo.x, hi.x), p.d.range(lo.y, hi.y)));
        let by_rift = [Vec2::X, Vec2::Y, -Vec2::X, -Vec2::Y].iter().any(|o| p.floor.at(c + *o * 260.0) != 0);
        let s = p.d.pick(&[(vec2(120.0, 120.0), 1.0), (vec2(80.0, 120.0), 1.0), (vec2(120.0, 80.0), 1.0), (vec2(160.0, 40.0), 0.8), (vec2(40.0, 160.0), 0.8)]);
        let q = Plot { lo: c, hi: c + s };
        if (by_rift || p.d.chance(0.45)) && p.within(&q, 24.0) && p.floor.even(&q.grown(44.0), 0) {
            p.floor.cut(q, OPEN);
            // (Room to walk round it.)
            p.taken.add(q.grown(12.0));
        }
    }

    // The towers: a few hearts, each a crowd; then some by themselves, and houses as wide as several plots.
    let count = 2 + p.d.below(2) + (size * 1.4) as usize;
    for _ in 0..count * 8 {
        if p.hearts.len() >= count {
            break;
        }
        let c = vec2(p.d.range(lo.x, hi.x), p.d.range(lo.y, hi.y));
        if ground.inside(c, 700.0) && p.hearts.iter().all(|h| h.0.distance(c) > 3200.0) {
            p.hearts.push((c, 0.0));
        }
    }
    // At each corner of a great square, on the pavement that goes round it, a sign with its name that looks out to the next ones.
    for k in 0..rim.len() {
        let ((a, b, one), (_, c, two)) = (rim[k], rim[(k + 1) % rim.len()]);
        let [n1, n2] = [b - a, c - b].map(|w| -w.perp().normalize_or_zero());
        // (Not along a side that the edge of a province cuts in two nearly straight pieces.)
        if !gulf(one.min(two)) || n1.dot(n2) > 0.9 {
            continue;
        }
        let at = (16..160).step_by(4).find_map(|back| {
            // (Where the two lines meet that run so far from the void.)
            let (d1, d2, l) = (reach(one) - back as f32, reach(two) - back as f32, n1.perp_dot(n2));
            let c = b + vec2(d1 * n2.y - d2 * n1.y, d2 * n1.x - d1 * n2.x) / l;
            p.bare(c, 9.0).then_some(c)
        });
        if let Some(c) = at {
            p.sign(c, -(n1 + n2).normalize(), 0);
            // (Room to read it.)
            p.taken.add(Plot::at(c, Vec2::splat(14.0)));
        }
    }
    // Old streets, then the houses along the voids, before all others.
    for b in &boxes {
        for _ in 0..((b.size().x * b.size().y / 9.0e5).round() as usize).max(1) {
            p.wander(b);
        }
    }
    for &(a, b, _) in rim.iter().filter(|r| gulf(r.2)) {
        p.brink(a, b);
    }
    for k in 0..p.hearts.len() {
        let c = p.hearts[k].0;
        let great = k == 0 || p.d.chance(0.3);
        let many = if great { 24 } else { 13 };
        for i in 0..many {
            // (The highest in the middle.)
            let near = 1.0 - i as f32 / many as f32;
            let size = if great { (0.44 + 0.42 * near, 0.62 + 0.50 * near) } else { (0.38 + 0.25 * near, 0.55 + 0.32 * near) };
            p.tower(c, 90.0 + 760.0 * (1.0 - near).sqrt(), Class::Tower, size);
        }
        p.hearts[k].1 = 900.0;
    }
    // Whole blocks of houses fitted into one another, in towns of their own between the avenues.
    for b in &boxes {
        p.isles(b);
    }
    p.gates();
    for _ in 0..(area / 7.0e5) as usize {
        let c = vec2(p.d.range(lo.x, hi.x), p.d.range(lo.y, hi.y));
        p.tower(c, 60.0, Class::Great, (0.62, 1.05));
    }
    for _ in 0..(area / 9.0e5) as usize {
        let c = vec2(p.d.range(lo.x, hi.x), p.d.range(lo.y, hi.y));
        p.tower(c, 60.0, Class::Tower, (0.34, 0.62));
    }

    // The houses between all that.
    for b in &boxes {
        p.share(*b, 0);
    }

    // The floor itself. (Its cells one by one, then ever larger squares.)
    let mut tiles: Vec<Built> = Vec::new();
    let tile = |c: Vec2, wide: f32, level: u8, up: f32| Built { s: Square::new(c, wide + 0.1, Vec2::X), tall: DECK - DROP * level as f32 + up, lift: 0.0, kind: if wide > 60.0 { TILE } else { TILE_SMALL }, seed: ((c.x as i32).wrapping_mul(73_856_093) ^ (c.y as i32).wrapping_mul(19_349_663)) as u32, zone, rim: 0.0 };
    let f = &p.floor;
    for y in (0..cells).step_by(16) {
        for x in (0..cells).step_by(16) {
            let mut rest = vec![(x, y, 16usize)];
            while let Some((x, y, n)) = rest.pop() {
                let level = f.level[y * cells + x];
                if (y..y + n).all(|j| f.level[j * cells + x..j * cells + x + n].iter().all(|l| *l == level)) {
                    if level < ISLE {
                        tiles.push(tile(from + vec2(x as f32, y as f32) * CELL + n as f32 * CELL * 0.5, n as f32 * CELL, level, 0.0));
                    }
                } else {
                    let h = n / 2;
                    rest.extend([(x, y, h), (x + h, y, h), (x, y + h, h), (x + h, y + h, h)]);
                }
            }
        }
    }
    tiles.extend(&p.bands);
    // A walk with its rail along every edge that looks down. (Not where the next quarter goes on, in the middle of a boulevard.)
    let goes_on = |c: Vec2| p.boulevards.iter().any(|(b, ..)| b.n.dot(c) > b.d - CELL);
    let mut quays: Vec<Built> = Vec::new();
    for side in 0..4 {
        let out = turned(Vec2::X, side);
        let along = out.perp();
        let step = (along * CELL, out * CELL);
        let c0 = from + CELL * 0.5;
        let deep = |x: usize, y: usize| -> Option<u8> {
            let c = c0 + vec2(x as f32, y as f32) * CELL;
            let (own, next) = (f.at(c), f.at(c + step.1));
            (own < ISLE && next != ISLE && next > own && paved(c + step.1) && !goes_on(c + step.1) && !p.landings.contains(&(y * cells + x, side))).then_some(own)
        };
        let mut done = vec![false; cells * cells];
        for y in 0..cells {
            for x in 0..cells {
                if done[y * cells + x] {
                    continue;
                }
                let Some(level) = deep(x, y) else { continue };
                // (Two by two where they go on.)
                let (nx, ny) = ((x as f32 + along.x) as usize, (y as f32 + along.y) as usize);
                let two = (along.x + along.y > 0.0) && nx < cells && ny < cells && !done[ny * cells + nx] && deep(nx, ny) == Some(level) && f.at(c0 + vec2(x as f32, y as f32) * CELL - step.1) == level && f.at(c0 + vec2(nx as f32, ny as f32) * CELL - step.1) == level;
                done[y * cells + x] = true;
                let c = c0 + vec2(x as f32, y as f32) * CELL;
                let (c, wide) = if two { done[ny * cells + nx] = true; (c + step.0 * 0.5 - step.1 * 0.5, 2.0 * CELL) } else { (c, CELL) };
                quays.push(Built { s: Square { c, half: wide * 0.5, way: -out.perp() }, tall: DECK + 0.12 + 0.04 * side as f32, lift: -DROP * level as f32, kind: QUAY, seed: 0, zone, rim: 0.0 });
            }
        }
    }

    // Where one lands: in the streets, a tower before one's eyes.
    let mut places: Vec<Place> = Vec::new();
    let mut spots: Vec<Vec2> = p.old.values().flatten().copied().collect();
    spots.sort_by(|a, b| a.x.total_cmp(&b.x).then(a.y.total_cmp(&b.y)));
    // (First where the streets of the blocks cross.)
    for k in 0..p.isles.len() {
        let s = p.isles[k].0.s;
        let c = s.c - ISLE_WIDE * 0.5;
        if places.len() < 30 && p.isles.iter().filter(|o| (o.0.s.c - c).abs().max_element() < ISLE_WIDE * 0.5 + 1.0).count() > 2 && places.iter().all(|q| q.stand.distance(c) > 700.0) {
            places.push(Place { s: Square::new(c, 10.0, Vec2::X), stand: c, view: c + Vec2::X * 1000.0, fine: 1.0 });
        }
    }
    for _ in 0..4000 {
        if spots.is_empty() || places.len() >= 60 {
            break;
        }
        let c = spots[p.d.below(spots.len())];
        // (A small quarter may have no towers.)
        let (heart, away) = p.hearts.iter().map(|h| (h.0, h.0.distance(c))).min_by(|a, b| a.1.total_cmp(&b.1)).unwrap_or(((lo + hi) * 0.5, 0.0));
        if !p.bare(c, 15.0) || !ground.inside(c, 60.0) || places.iter().any(|q| q.stand.distance(c) < 400.0) {
            continue;
        }
        let to = (heart - c).normalize_or(Vec2::X);
        // (How far one sees that way before a wall.)
        let free = (1..12).take_while(|k| p.taken.free(&Plot::at(c + to * *k as f32 * 14.0, Vec2::splat(6.0)))).count() as f32 / 11.0;
        places.push(Place { s: Square::new(c, 15.0, to), stand: c, view: heart, fine: (0.25 + 0.75 * free) * (1.0 - smooth(1200.0, 5200.0, away)) });
    }
    for q in &places {
        p.taken.add(Plot::at(q.stand, Vec2::splat(9.0)));
    }

    // What is left of the room goes to the streets.
    let used = p.houses.len() + p.isles.len() + tiles.len() + quays.len();
    p.bridges();
    // (With dice of their own: what is laid out after them stays as it was, but where they stand.)
    let usual = std::mem::replace(&mut p.d, dice(t, n, 71));
    p.statues(&places, MOST_STATUES.min(SITES.saturating_sub(used + p.wares.len() + 3400)));
    p.d = usual;
    let room = SITES.saturating_sub(used + p.wares.len() + 3400);
    p.life(room.min(24_000));

    let before = p.wares.len();
    let used = used + before;
    p.signs(SITES.saturating_sub(used + 1_900));
    p.flyers(SITES.saturating_sub(used + p.wares.len() - before + 400));

    // The skylanes over the avenues, well clear of the pavement.
    let mut m = m;
    m.great = p.houses.iter().filter(|h| matches!(h.2, Class::Tower | Class::Great)).map(|h| h.0).collect();
    m.crust.clear();
    for k in 0..m.avenues.len() {
        m.streams(m.avenues[k]);
    }
    // (Over a boulevard those of one way, the next quarter has the others.)
    for &(b, from, to) in &p.boulevards {
        m.streams_from(b, from, to, &[(-1.0, 9.0), (-1.0, 19.0)]);
    }
    m.lanes.retain(|b| b.tone[3] > DECK + 25.0);
    // (Clear of all that is high, not of the towers alone.)
    m.crust = p.houses.iter().filter(|h| !matches!(h.2, Class::Tower | Class::Great)).map(|h| h.0).collect();
    m.landings();
    let plates = std::mem::take(&mut m.plates);
    pack(p, tiles, quays, plates, m.lanes, at, x, z, places, label(radius, n))
}

/// What a quarter is called: the number of its great square, four by four quarters, written "AB 1024" (26 x 26 x 10 000 of them), and
/// its own letter there, A to P. Two squares of a planet never have the same name, and those side by side nearly follow each other.
pub(super) fn label(radius: f64, n: Number) -> [u32; 2] {
    let ((f, i, j), k, m) = apart(n);
    let a = across(radius, 0) as u32;
    // (No district is eight squares wide.)
    let own = (k.div_euclid(WARD).rem_euclid(8) * 8 + m.div_euclid(WARD).rem_euclid(8)) as u32;
    let name = ((f as u32 * a + i as u32) * a + j as u32) * 64 + own;
    // shortcut: names come back past 6.76 million, on a planet of more than 12 500 km of radius; a third letter then.
    [name % 6_760_000, (k.rem_euclid(WARD) * WARD + m.rem_euclid(WARD)) as u32]
}

/// Tones of a district as the shaders have them (`floored_grey` in city_taste.wgsl): one of three greys, or the pavement.
fn told(grey: u8) -> [f32; 2] {
    [0.17 + 0.33 * grey as f32, 0.3]
}
const PAVEMENT: [f32; 2] = [0.5, 0.97];

#[allow(clippy::too_many_arguments)]
fn pack(p: Piler, tiles: Vec<Built>, quays: Vec<Built>, plates: Vec<Built>, lanes: Vec<Batch>, at: DVec3, x: DVec3, z: DVec3, places: Vec<Place>, [name, letter]: [u32; 2]) -> Quarter {
    let mut q = Quarter { at, x, z, sites: Vec::new(), batches: Vec::new(), places, roofs: Vec::new() };
    let cell = |c: Vec2, l: f32| ((c.y / l).floor() as i32, (c.x / l).floor() as i32);
    // (What is written there: on the houses their letter and their number, from 1 on; on the signs the name of the square.)
    let mut number = 1;
    let mut put = |mut list: Vec<Built>, wide: f32, far: u32, tone: [f32; 2], shown: bool| {
        list.sort_by_key(|b| cell(b.s.c, wide));
        for some in list.chunk_by(|a, b| cell(a.s.c, wide) == cell(b.s.c, wide)).flat_map(|c| c.chunks(TOGETHER)) {
            if q.sites.len() + some.len() > SITES || q.batches.len() + 1 >= BATCHES {
                return;
            }
            let (lo, hi) = some.iter().fold((Vec2::MAX, Vec2::MIN), |(a, b), s| (a.min(s.s.c), b.max(s.s.c)));
            let c = ((lo + hi) * 0.5 * 10.0).round() / 10.0;
            q.batches.push(Batch {
                at: [c.x, c.y, some.iter().map(|b| b.s.c.distance(c) + b.s.half * 1.42).fold(0.0, f32::max), some.iter().map(|b| (b.tall + b.lift).abs()).fold(0.0, f32::max)],
                what: [q.sites.len() as u32, some.len() as u32, 0, (far / 2).min(0xffff)],
                tone: match tone {
                    PAVEMENT => [tone[0], tone[1], 0.0, 0.0],
                    _ if shown => [tone[0], tone[1], number as f32, letter as f32],
                    _ => [tone[0], tone[1], name as f32, 0.0],
                },
                lane: [0.0; 4],
            });
            if shown && tone != PAVEMENT {
                number += some.iter().map(|b| numbers_of(b.kind)).sum::<u32>();
            }
            for b in some {
                if shown && b.kind >= ISLE_KINDS.0 {
                    // (From the sky, its floor and twenty-five roofs of its own.)
                    let floor = Built { kind: TILE, tall: DECK, ..*b };
                    q.roofs.push(Roof { at: b.s.c.to_array(), size: told_size(&floor), own: (TILE as u32) << 24 | b.seed >> 14, tone: PAVEMENT, tall: DECK });
                    for k in 0..25 {
                        let at = b.s.c + (vec2((k % 5) as f32, (k / 5) as f32) - 2.0) * 47.0;
                        let high = 18.0 + ((b.seed >> (k % 16)) ^ (k * 7)) as f32 % 48.0;
                        let one = Built { s: Square { c: at, half: 15.0 + ((b.seed >> (k % 13)) % 8) as f32, way: b.s.way }, kind: HOUSES[HOUSES.len() - 1].kind, tall: DECK + high, lift: 0.0, ..*b };
                        q.roofs.push(Roof { at: at.to_array(), size: told_size(&one), own: (one.kind as u32) << 24 | one.seed >> 14, tone, tall: one.tall });
                    }
                } else if shown {
                    q.roofs.push(Roof { at: b.s.c.to_array(), size: told_size(b), own: (b.kind as u32) << 24 | b.seed >> 14, tone, tall: b.tall + b.lift });
                }
                q.sites.push(told_site(b, c));
            }
        }
    };
    put(tiles, 2600.0, 60_000, PAVEMENT, true);
    for class in [Class::Tower, Class::Great, Class::Middling, Class::Small] {
        let (wide, far) = match class {
            Class::Tower => (3000.0, 1_000_000),
            Class::Great => (2400.0, 60_000),
            Class::Middling => (1000.0, 60_000),
            Class::Small => (800.0, 60_000),
        };
        for grey in 0..3 {
            put(p.houses.iter().filter(|h| h.2 == class && h.1 == grey).map(|h| h.0).collect(), wide, far, told(grey), true);
        }
    }
    // (Each by itself, as it has many numbers: a batch tells only its first.)
    for grey in 0..3 {
        put(p.isles.iter().filter(|h| h.1 == grey).map(|h| h.0).collect(), ISLE_WIDE * 0.5, 60_000, told(grey), true);
    }
    put(quays, 900.0, 7_000, PAVEMENT, false);
    put(plates, 3000.0, 9_600, told(1), false);
    let (people, things): (Vec<Built>, Vec<Built>) = p.wares.into_iter().partition(|b| PEOPLE.contains(&b.kind));
    // (The stairs of the rifts are of the matter of the floor they lead to, and seen from as far as the quays.)
    let (stairs, things): (Vec<Built>, Vec<Built>) = things.into_iter().partition(|b| b.kind == STAIR);
    put(stairs, 900.0, 7_000, PAVEMENT, false);
    // (The great statues are seen from as far as they show.)
    let (statues, things): (Vec<Built>, Vec<Built>) = things.into_iter().partition(|b| b.kind >= MALITIA);
    let (giants, statues): (Vec<Built>, Vec<Built>) = statues.into_iter().partition(|b| b.tall > 12.0);
    put(giants, 1800.0, 8_000, told(1), false);
    put(statues, 900.0, 2_600, told(1), false);
    put(things, 700.0, 2_600, told(1), false);
    put(people, 700.0, 1_100, told(0), false);
    q.batches.extend(lanes);
    q.batches.truncate(BATCHES);
    q.roofs.sort_by(|a, b| a.tall.total_cmp(&b.tall));
    q
}

fn told_size(b: &Built) -> u32 {
    let turn = (b.s.way.to_angle().rem_euclid(std::f32::consts::TAU) * 65536.0 / std::f32::consts::TAU).round() as u32 & 0xffff;
    (((b.s.half * 20.0).round().max(0.0) as u32).min(0xffff)) | turn << 16
}
/// A site as `sow_city` reads it: its place from the middle of its batch, width and height, angle and lift, kind and dice.
fn told_site(b: &Built, c: Vec2) -> [u32; 4] {
    let q = |v: f32| ((v * 10.0).round() as i32).clamp(-32768, 32767) as i16 as u16 as u32;
    let p = b.s.c - c;
    let deep = ((b.lift * 5.0).round() as i32).clamp(-32768, 32767) as i16 as u16 as u32;
    let size = told_size(b);
    [q(p.x) | q(p.y) << 16, size & 0xffff | ((b.tall * 10.0).round().max(0.0) as u32).min(0xffff) << 16, size >> 16 | deep << 16, (b.kind as u32) << 24 | b.seed >> 14]
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Every whole great square has a sign at each of its corners, and a name that no other near by has.
    #[test]
    fn squares_are_named() {
        let p = Preset::from_code("ECP-00000001").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let mut squares: std::collections::HashMap<u32, (Number, usize, std::collections::HashSet<u32>)> = Default::default();
        for (_, n) in near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 160_000.0) {
            let (land, k, m) = apart(n);
            let ward = within(land, k.div_euclid(WARD), m.div_euclid(WARD));
            let [name, letter] = label(r, n);
            assert!(name < 6_760_000);
            // (Only those at the corners of a square can have one.)
            let corner = [k, m].iter().all(|k| [0, WARD - 1].contains(&k.rem_euclid(WARD)));
            let signs = if corner { plan(&t, r, n).standing(Vec2::ZERO, 1e6).filter(|b| b.3 == LAME && b.4 == 0).count() } else { 0 };
            let s = squares.entry(name).or_insert((ward, 0, Default::default()));
            assert_eq!(s.0, ward, "two squares of one name");
            assert!(s.2.insert(letter), "two quarters of one letter");
            s.1 += signs;
        }
        let whole: Vec<usize> = squares.values().filter(|s| s.2.len() == 16).map(|s| s.1).collect();
        println!("{} whole squares, signs: {whole:?}", whole.len());
        assert!(whole.iter().filter(|s| **s == 4).count() * 10 >= whole.len() * 7 && whole.iter().all(|s| (3..=8).contains(s)));
    }

    /// Each house of a whole block has its place in the picture, and nothing else there has one.
    #[test]
    fn blocks_are_numbered() {
        let img = image::load_from_memory(include_bytes!("../../assets/plancher-numeros.png")).unwrap().into_rgba8();
        for (k, many) in ISLE_HOUSES.into_iter().enumerate() {
            let seen: std::collections::BTreeSet<u8> = (0..6400).flat_map(|c| img.get_pixel(k as u32 * 80 + c % 80, 800 + c / 80).0).filter(|v| *v > 0).collect();
            assert!(seen.into_iter().eq(1..=many as u8), "block {k}");
            assert!((0..256).all(|j| (img.get_pixel(j * 4 + 2, 880 + k as u32).0 != [0; 4]) == (j < many)), "block {k}");
        }
    }

    /// The quarters of this city: no two houses in one another, all of them on the floor, nothing past the room there is, and
    /// the floor goes nearly everywhere.
    #[test]
    fn stands_on_its_floor() {
        for code in ["ECP-00000001", "ECP-00000002"] {
            let p = Preset::from_code(code).unwrap();
            let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
            for (_, n) in near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 40_000.0).into_iter().take(6) {
                let start = std::time::Instant::now();
                let q = plan(&t, r, n);
                let took = start.elapsed();
                let l = lay_out(&t, r, n);
                let km2 = l.m.ground.area() * 1e-6;
                let mut of = [0usize; 4];
                let mut isles: Vec<(Square, u8)> = Vec::new();
                let mut houses: Vec<(Vec<Plot>, f32)> = Vec::new();
                let mut walls: Vec<[Vec2; 4]> = Vec::new();
                let mut tiles: Vec<(Square, f32)> = Vec::new();
                for (s, lift, tall, kind, _) in q.standing(Vec2::ZERO, 1e6) {
                    if let Some(h) = HOUSES.iter().find(|h| h.kind == kind) {
                        let k = s.half * 2.0 / size_of(h)[0];
                        let own = vec2(h.wide, h.deep) * k;
                        houses.push((parts(s.c, s.way, own), DECK + lift));
                        let (a, b) = (s.way * own.x * 0.5, s.way.perp() * own.y * 0.5);
                        walls.push([s.c - a - b, s.c + a - b, s.c + a + b, s.c - a + b]);
                        of[h.class as usize] += 1;
                    } else if crate::flora_city::is_isle(kind as usize) {
                        // (It is its own floor; nothing else stands there.)
                        houses.push((vec![Plot::at(s.c, Vec2::splat(s.half * 2.0))], DECK));
                        walls.push(Plot::at(s.c, Vec2::splat(s.half * 2.0)).corners());
                        tiles.push((s, DECK));
                        isles.push((s, kind));
                    } else if matches!(kind, TILE | TILE_SMALL | QUAY) {
                        tiles.push((s, tall + lift));
                    }
                }
                println!("{code}: {km2:.0} km2 in {took:?}, {} sites, {} batches, {of:?} houses, {} tiles, {} places, built {:.0} %", q.sites.len(), q.batches.len(), tiles.len(), q.places.len(), houses.iter().flat_map(|h| &h.0).map(|p| p.size().x * p.size().y).sum::<f32>() / (km2 * 1e4));
                assert!(q.sites.len() <= SITES && q.batches.len() <= BATCHES && !q.places.is_empty());
                // (By their walls, whichever way they look: how deep two are in one another along the sides of each.)
                walls.sort_by(|a, b| a[0].x.total_cmp(&b[0].x));
                for (k, a) in walls.iter().enumerate() {
                    for b in walls[k + 1..].iter().take_while(|b| b[0].x < a[0].x + 1000.0).filter(|b| (b[0] - a[0]).abs().max_element() < 1000.0) {
                        let deep = [a[1] - a[0], a[3] - a[0], b[1] - b[0], b[3] - b[0]].into_iter().map(|n| {
                            let n = n.normalize();
                            let along = |w: &[Vec2; 4]| w.iter().map(|c| n.dot(*c)).fold((f32::MAX, f32::MIN), |(l, h), v| (l.min(v), h.max(v)));
                            let (a, b) = (along(a), along(b));
                            a.1.min(b.1) - a.0.max(b.0)
                        }).fold(f32::MAX, f32::min);
                        assert!(deep < 0.3, "{code}: two houses {deep} m in one another at {} and {}", a[0], b[0]);
                    }
                }
                let under = |p: Vec2| tiles.iter().filter(|t| t.0.away(p) <= 0.01).map(|t| t.1).fold(0.0, f32::max);
                for (h, foot) in houses.iter().step_by(211) {
                    assert!((under(h[0].middle()) - foot).abs() < 0.3, "{code}: over the void at {}", h[0].middle());
                }
                // Along the voids a house stands at the brink nearly everywhere, two or three metres from it, none over it.
                let (mut along, mut built) = (0, 0);
                for (a, b, _) in l.rim().into_iter().filter(|r| gulf(r.2)) {
                    let (way, back) = ((b - a).normalize(), (b - a).perp().normalize());
                    // (From where to where each goes along the line, and how near.)
                    let near: Vec<(f32, f32)> = walls.iter().filter_map(|w| {
                        let off = w.map(|c| (c - a).dot(back)).into_iter().fold(f32::MAX, f32::min);
                        let on = w.map(|c| (c - a).dot(way));
                        let (lo, hi) = (on.into_iter().fold(f32::MAX, f32::min), on.into_iter().fold(f32::MIN, f32::max));
                        assert!(off > 0.5 || hi < 0.0 || lo > a.distance(b), "{code}: a house over the brink");
                        (off < BRINK.1 + 0.5).then_some((lo, hi))
                    }).collect();
                    for k in 0..(a.distance(b) / 10.0) as usize {
                        let x = k as f32 * 10.0;
                        along += 1;
                        built += usize::from(near.iter().any(|n| n.0 <= x && x <= n.1));
                    }
                    if let Some(n) = near.get(near.len() / 2) {
                        let d = q.dir(a + way * (n.0 + n.1) * 0.5, r);
                        println!("   brink: {:.5},{:.5}", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees());
                    }
                }
                println!("   {:.0} % of {:.1} km of brink built", built as f32 / along.max(1) as f32 * 100.0, along as f32 * 0.01);
                assert!(built * 10 >= along * 7, "{code}: the city stays back from the void");
                // The plates hover each beside a tower, its quay at the wall, in no house nor over the room there is for them.
                let highs: Vec<(Plot, f32)> = q.standing(Vec2::ZERO, 1e6).filter_map(|(s, _, tall, kind, seed)| {
                    let b = Built { s, tall, lift: 0.0, kind, seed, zone: 0, rim: 0.0 };
                    HOUSES.iter().any(|h| h.kind == kind).then(|| (Plot::at(s.c, 2.0 * vec2(half_along(&b, Vec2::X), half_along(&b, Vec2::Y))), tall))
                }).collect();
                let mut hovering = [0; 4];
                for (s, lift, kind, _) in q.plates(Vec2::ZERO, 1e6) {
                    let k = HOVER.iter().position(|h| h.0 == kind).expect("one of its own");
                    let (to, side) = (-s.way.perp(), s.way.abs() * s.half);
                    let (one, two) = (s.c + to * HOVER[k].2, s.c - to * s.half);
                    let own = Plot { lo: one.min(two) - side, hi: one.max(two) + side };
                    assert!(lift > DECK + 70.0 && !highs.iter().any(|h| h.1 > lift && h.0.meets(&own)), "{code}: a plate in a house at {}", s.c);
                    assert!(highs.iter().any(|h| h.1 > lift + 60.0 && h.0.meets(&own.grown(35.0))), "{code}: a plate by itself at {}", s.c);
                    hovering[k] += 1;
                    if hovering[k] <= 2 {
                        let at = |p: Vec2| { let d = q.dir(p, r); (d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                        let (from, c) = (at(s.c - to * 34.0 + s.way * 22.0), at(s.c));
                        println!("   plate {kind}: {code}@{:.6},{:.6},{:.0},{:.0}", from.0, from.1, lift - DECK + own_size(kind)[1] + 9.0, ((c.1 - from.1) * c.0.to_radians().cos()).atan2(c.0 - from.0).to_degrees());
                    }
                }
                let towers = highs.iter().filter(|h| h.1 > 330.0).count();
                println!("   plates {hovering:?} for {towers} towers");
                assert!(towers < 20 || (towers / 8..towers * 2).contains(&hovering.iter().sum()));
                // Every house has its number, from 1 on, and none has that of another.
                let mut told: Vec<(u32, u32)> = q.batches.iter().filter(|b| b.what[2] == 0 && b.tone[1] == told(0)[1] && { let k = (q.sites[b.what[0] as usize][3] >> 24) as u8; (ISLE_KINDS.0..=ISLE_KINDS.1).contains(&k) || HOUSES.iter().any(|h| h.kind == k) }).map(|b| {
                    let kinds = || q.sites[b.what[0] as usize..][..b.what[1] as usize].iter().map(|s| (s[3] >> 24) as u8);
                    assert!(b.what[1] == 1 || kinds().all(|k| k < ISLE_KINDS.0), "{code}: whole blocks together");
                    (b.tone[2] as u32, kinds().map(numbers_of).sum())
                }).collect();
                told.sort();
                let last = told.iter().fold(1, |next, b| { assert_eq!(b.0, next, "{code}: numbers"); next + b.1 }) - 1;
                println!("   numbers 1 to {last}");
                assert!(last as usize == houses.len() + isles.iter().map(|s| numbers_of(s.1) as usize - 1).sum::<usize>());
                // (What `labelled` and `block_labelled` in ground_city.wgsl have room for, and six digits.)
                assert!(houses.len() < 65_536 && last < 1_000_000);
                let [name, letter] = label(r, n);
                println!("   {}{} {:04} {}", (b'A' + (name / 260_000) as u8) as char, (b'A' + (name / 10_000 % 26) as u8) as char, name % 10_000, (b'A' + letter as u8) as char);
                let mut d = Dice(7);
                let (mut open, mut all) = (0, 0);
                while all < 1500 {
                    let p = vec2(d.range(-9000.0, 9000.0), d.range(-9000.0, 9000.0));
                    if l.m.ground.inside(p, 0.0) {
                        all += 1;
                        open += usize::from(under(p) == 0.0);
                    }
                }
                println!("   open {:.1} %", open as f32 / all as f32 * 100.0);
                let tell = |what: &str, p: Vec2| { let d = q.dir(p, r); println!("   {what}: {:.5},{:.5}", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                tiles.iter().filter(|t| (t.1 - DECK + DROP).abs() < 1.0).take(1).for_each(|t| tell("terrace", t.0.c));
                q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 == PEOPLE[0]).step_by(400).take(2).for_each(|b| tell("people", b.0.c));
                q.places.iter().take(3).for_each(|b| tell("place", b.stand));
                println!("   {} whole blocks, {:.0} % of the ground", isles.len(), isles.len() as f32 * ISLE_WIDE * ISLE_WIDE / km2 * 1e-4);
                isles.iter().step_by(isles.len() / 3 + 1).for_each(|s| tell("block", s.0.c));
                // (ILOT=kind POINTS="x,y,dx,dy ..." : those spots of the first such block, in metres of tools/ville/ilots/plan.py, and which way.)
                if let (Ok(k), Ok(points)) = (std::env::var("ILOT"), std::env::var("POINTS")) {
                    for (s, ..) in q.standing(Vec2::ZERO, 1e6).filter(|b| b.3.to_string() == k).take(1) {
                        for l in points.split(' ') {
                            let v: Vec<f32> = l.split(',').map(|x| x.parse().unwrap()).collect();
                            let at = |x: f32, y: f32| { let d = q.dir(s.c + s.way * (x - 120.0) - s.way.perp() * (y - 120.0), r); (d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                            let (a, b) = (at(v[0], v[1]), at(v[0] + 50.0 * v[2], v[1] + 50.0 * v[3]));
                            println!("   POINT {l}: {code}@{:.7},{:.7},ALT,{:.0}", a.0, a.1, ((b.1 - a.1) * a.0.to_radians().cos()).atan2(b.0 - a.0).to_degrees());
                        }
                    }
                }
                // To every terrace of the rifts stairs lead, from the next level to the next.
                let cell = |p: Vec2| ((p / CELL).floor().x as i32, (p / CELL).floor().y as i32);
                let mut low: std::collections::HashMap<(i32, i32), i32> = Default::default();
                for (s, tall) in tiles.iter().filter(|t| t.1 < DECK - 1.0) {
                    let (a, n) = (cell(s.c - s.half + 1.0), (s.half * 2.0 / CELL).round() as i32);
                    low.extend((0..n * n).map(|k| ((a.0 + k % n, a.1 + k / n), ((DECK - tall) / DROP).round() as i32)));
                }
                let stairs: Vec<_> = q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 == STAIR).collect();
                let mut next: Vec<(i32, i32)> = Vec::new();
                for (s, lift, ..) in &stairs {
                    let up = -s.way.perp();
                    let (foot, head) = (cell(s.c), cell(s.c + up * 8.0));
                    let level = ((DECK - lift) / DROP).round() as i32;
                    assert!(low.get(&foot) == Some(&level) && (under(s.c + up * 8.0) - DECK + DROP * (level - 1) as f32).abs() < 0.3, "{code}: stairs from {foot:?} to {head:?}");
                    next.push(foot);
                }
                let mut seen = std::collections::HashSet::new();
                while let Some(c) = next.pop() {
                    if seen.insert(c) {
                        next.extend([(1, 0), (-1, 0), (0, 1), (0, -1)].map(|d| (c.0 + d.0, c.1 + d.1)).into_iter().filter(|d| low.get(d) == Some(&low[&c])));
                    }
                }
                println!("   {} stairs to {} cells of terraces", stairs.len(), low.len());
                assert!(seen.len() == low.len(), "{code}: {} cells of terraces without stairs", low.len() - seen.len());
                // (From where to look at each scene, which way.)
                for kind in SCENES.map(|s| s.0).into_iter().chain([GANTRY, LAME, FLYER, STAIR, GATE]) {
                    let all: Vec<_> = q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 == kind).collect();
                    let Some(b) = all.get(all.len() / 2) else { continue };
                    let place = |p: Vec2| { let d = q.dir(p, r); (d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                    let (from, to) = (place(b.0.c + b.0.way.perp() * 11.0 + b.0.way * 4.0), place(b.0.c));
                    println!("   {} of {kind}: {:.6},{:.6} heading {:.0}", all.len(), from.0, from.1, ((to.1 - from.1) * to.0.to_radians().cos()).atan2(to.0 - from.0).to_degrees());
                }
                // Those that hover are over the avenues, in no house.
                let flyers: Vec<Vec2> = q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 == FLYER).map(|b| b.0.c).collect();
                assert!(flyers.len() > 20 && flyers.iter().all(|c| !houses.iter().flat_map(|h| &h.0).any(|p| p.grown(2.2).holds(*c))), "{code}: {} signs that hover", flyers.len());
                // Statues of each model, in no house nor over an opening, under the skylanes or aside of them.
                let statues: Vec<_> = q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 >= MALITIA).collect();
                for k in 0..MALITIAS.len() as u8 {
                    let own: Vec<_> = statues.iter().filter(|b| b.3 == MALITIA + k).collect();
                    let tall = own.iter().map(|b| b.2).fold(0.0, f32::max);
                    println!("   {} of {}, up to {tall:.0} m", own.len(), MALITIAS[k as usize]);
                    for low in [0.0, 12.0, 25.0] {
                        let Some(b) = own.iter().find(|b| (low..low + 12.9).contains(&b.2)) else { continue };
                        let place = |p: Vec2| { let d = q.dir(p, r); (d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                        let out = b.0.way.perp();
                        let (from, to) = (place(b.0.c + out.rotate(Vec2::from_angle(0.35)) * b.2 * 1.5), place(b.0.c));
                        println!("      {:.0} m: {code}@{:.6},{:.6},{:.1},{:.0}", b.2, from.0, from.1, (b.2 * 0.3).max(1.8), ((to.1 - from.1) * to.0.to_radians().cos()).atan2(to.0 - from.0).to_degrees());
                    }
                }
                println!("   {} places of {} with a statue in sight", q.places.iter().filter(|l| statues.iter().any(|b| b.0.c.distance(l.stand) < 32.0)).count(), q.places.len());
                assert!(statues.len() > 100 && statues.len() <= MOST_STATUES + 200, "{code}: {} statues", statues.len());
                for b in &statues {
                    let own = Plot::at(b.0.c, Vec2::splat(b.0.half * 2.0));
                    assert!(own.corners().iter().all(|c| (under(*c) - DECK).abs() < 0.3) && !houses.iter().flat_map(|h| &h.0).any(|p| p.meets(&own)), "{code}: a statue in the way at {}", b.0.c);
                }
                // Signs a little everywhere in the streets, never close together.
                let signs: Vec<Vec2> = q.standing(Vec2::ZERO, 1e6).filter(|b| b.3 == LAME).map(|b| b.0.c).collect();
                assert!(signs.len() as f32 > all as f32 * CELL * CELL / 1e6 * 5.0, "{code}: {} signs", signs.len());
                assert!(signs.iter().enumerate().all(|(k, a)| signs[..k].iter().all(|b| a.distance(*b) > SIGNS_APART - 1.0)), "{code}: signs too close");
                assert!(open * 100 < all * 9, "{code}: more holes than floor");
            }
        }
    }
}
