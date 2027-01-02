//! The plan of the city worlds. The planet is parted into quarters some twelve kilometres wide
//! (the ground nearest to each of a scatter of points), every one planned by itself, in metres on
//! its own plane: avenues that run for kilometres, squares and landmarks where they meet, clusters
//! of towers, then the crust of megablocks that fills all the rest. A quarter depends on its number
//! and on nothing else: it is the same whenever one comes back, and is worked out on any thread.
//!
//! What it makes goes to the GPU as `sites`, sixty-four to a batch (ground_city_sow.wgsl draws them).

pub(super) mod floored;
pub mod seek;

use glam::{DVec3, Vec2, vec2};
use planetgen_core::Preset;

use crate::flora_city::Style;

/// The deck, metres above the floor of the canyons: the level the city lives on.
pub const DECK: f32 = 90.0;
/// Most sites and batches of a quarter.
pub const SITES: usize = 76_000;
pub const BATCHES: usize = 7_000;
/// Sites in a batch.
pub const TOGETHER: usize = 64;

// Kinds (flora_city::CityForm).
const COURT: u8 = 0;
const TERRACE: u8 = 1;
const WORKS: u8 = 2;
const VAULTS: u8 = 3;
const DECO: u8 = 4;
const TWIN: u8 = 5;
const FIN: u8 = 6;
const ARCH: u8 = 7;
const NEEDLE: u8 = 8;
const LANTERN: u8 = 9;
const STRATA: u8 = 10;
const SHELL: u8 = 11;
const ASSEMBLY: u8 = 12;
const NAVE: u8 = 13;
const BRIDGE: u8 = 17;
const PLAZA: u8 = 20;
const CASCADE: u8 = 21;
const LEDGE: u8 = 22;
const STEPS: u8 = 23;
/// Towers as wide as three or four blocks.
const MASSES: [u8; 10] = [46, 47, 48, 49, 84, 85, 86, 87, 105, 106];
const PADS: u8 = 50;
const HANGARS: u8 = 51;
const TANKS: u8 = 52;
/// Homes in steps; all six stand for one another (`vary`), 53, 54 and 95 to 98.
const SLOPE: u8 = 53;
const SLOPE2: u8 = 54;
const PARK: u8 = 55;
const WATCH: u8 = 56;
const POWER: u8 = 57;
const STACKS: u8 = 58;
const BELFRY: u8 = 59;
const HIVE: u8 = 60;
const PALACE: u8 = 61;
const ARENA: u8 = 62;
const PARK2: u8 = 63;
const STARPORT: u8 = 88;
/// The slab at the feet of the towers of affairs (`slab`): great tiles, a plain one and one with a basin, a small one, the walk
/// along its edge. Then what is set on it.
const TILE: u8 = 115;
const TILE_LOW: u8 = 116;
const TILE_SMALL: u8 = 117;
const QUAY: u8 = 118;
const FOOTBRIDGE: u8 = 119;
const PODIUMS: [u8; 2] = [120, 121];
const SHOPS: [u8; 3] = [122, 123, 124];
const MONUMENTS: [u8; 4] = [125, 126, 127, 128];
const BENCH: u8 = 129;
const KIOSK: u8 = 130;
const STATION: u8 = 131;
/// Between two floors of it: a wall, a stair, seats in steps, each `UNIT` long.
const LEVEL_WALL: u8 = 132;
const LEVEL_STAIR: u8 = 133;
const LEVEL_SEATS: u8 = 134;
const UNIT: f32 = 40.0;
/// Share of the slab that lies higher or lower than the rest, at most, where the towers leave room for it.
const UNEVEN: f32 = 0.30;
/// Share of the centres of affairs that have one, of those not laid out in rings (these never do): half of all.
const SLABS: f32 = 0.56;
/// Those that hover beside the towers: with cut corners, two in one, a small hexagon, a great disc, a long rectangle, a
/// small round one.
pub(super) const PLATES: [u8; 6] = [89, 90, 91, 92, 93, 94];

/// What a piece of the city lives on: what stands there, how high, how close, and the hue of its roofs
/// (city_trade.wgsl, in the same order).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Trade {
    /// Of all sorts, as most of the city was before it had trades.
    Mixed = 0,
    /// Nothing but great towers, shoulder to shoulder.
    Affairs = 1,
    /// Nothing but megablocks, and mountains of homes.
    Homes = 2,
    Industry = 3,
    /// Landing pads, hangars, freight.
    Port = 4,
    /// The seat of power: a palace, belfries, roofs all of one height.
    Seat = 5,
    /// Homes in steps, of cells made in a works, close together on the megablocks.
    Slopes = 6,
    Gardens = 7,
    /// Arenas, halls, towers of middling height.
    Games = 8,
}
const TRADES: [Trade; 9] = [Trade::Mixed, Trade::Affairs, Trade::Homes, Trade::Industry, Trade::Port, Trade::Seat, Trade::Slopes, Trade::Gardens, Trade::Games];

impl Trade {
    /// What stands alone in it: kind, how many to a square kilometre, its height over the usual.
    fn alone(self) -> &'static [(u8, f32, f32)] {
        match self {
            Trade::Homes => &[(HIVE, 1.1, 1.05), (STRATA, 0.55, 0.95), (CASCADE, 0.55, 1.05), (MASSES[1], 0.35, 0.78)],
            Trade::Industry => &[(POWER, 0.6, 1.0), (STACKS, 2.4, 0.95)],
            Trade::Port => &[(WATCH, 0.9, 1.0)],
            Trade::Seat => &[(PALACE, 0.55, 1.0), (BELFRY, 1.5, 1.0)],
            Trade::Slopes => &[(HIVE, 0.22, 0.85), (CASCADE, 0.26, 0.80)],
            Trade::Gardens => &[(BELFRY, 0.16, 0.65), (HIVE, 0.22, 0.85), (ARENA, 0.10, 0.9)],
            Trade::Games => &[(ARENA, 0.32, 1.0), (LANTERN, 1.6, 0.62), (ARCH, 0.9, 0.7)],
            _ => &[],
        }
    }
    /// Whether towers of the common kinds may stand in it.
    fn tall(self) -> bool {
        matches!(self, Trade::Mixed | Trade::Affairs | Trade::Games)
    }
}

fn natural(kind: u8) -> [f32; 2] {
    crate::flora_city::natural(crate::flora_city::CITY_FORMS[kind as usize])
}
/// A megablock of the crust (the squares are not of them).
fn is_block(kind: u8) -> bool {
    kind != PLAZA && crate::flora_city::is_block(kind as usize)
}
/// Blocks of the towns of glass one knows again at every corner, and that go with nothing: dishes, a flying saucer, a heap
/// of boxes, a snail, a star, a ring, round fields, a sunflower, basins, shells, a dome of glass, tents. No longer built.
const ODD: [u8; 12] = [31, 34, 35, 64, 65, 66, 70, 71, 72, 73, 74, 75];
/// Those that may stand for a kind in a style: itself, then its cousins.
fn cousins(kind: u8, style: Style) -> impl Iterator<Item = u8> {
    (0..crate::flora_city::CITY_KINDS as u8).filter(move |&k| crate::flora_city::cousin(k as usize) == kind as usize && !(style == Style::Panes && ODD.contains(&k)) && crate::flora_city::is_built(k as usize, style))
}

/// What a world asks of its city.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Temper {
    seed: u64,
    style: Style,
    /// How many towers, and how high (1: as on most).
    towers: f32,
    /// Chance that a quarter is laid out in rings, in a honeycomb.
    rings: f32,
    comb: f32,
    /// Share of the districts given to gardens in terraces.
    garden: f32,
    /// How many squares and landmarks.
    squares: f32,
    marks: f32,
    /// Height of the crust.
    crust: f32,
    /// Share of its blocks that are lone towers (0: as on most), and how high most of these go.
    lone: f32,
    spire: f32,
    /// Where every roof stops outside of the centres of affairs, metres (infinite: nowhere).
    roofline: f32,
    /// Whether anything may grow in it.
    green: bool,
    /// Whether the great rings and axes cross it: not where its towns stand apart.
    giants: bool,
    /// How often each trade.
    trades: [f32; 9],
    /// The towers of affairs are not strewn over the city: they fill whole quarters, few and far between.
    /// Chance that a ward has one, and that it takes two quarters side by side (`core`).
    cores: [f32; 2],
    /// Nor are the works: they stand together, whole quarters side by side, a great way from the next. Chance that a ward
    /// has such a land of works (`forge`).
    forges: f32,
    /// Whether it stands on one floor (`floored`): plain avenues, no trades, no giants.
    floor: bool,
}

impl Temper {
    pub fn of(p: &Preset) -> Temper {
        let c = &p.city;
        let usual = Temper {
            seed: p.seed as u64,
            style: Style::of(p),
            towers: 0.55 + 0.6 * c.density,
            rings: 0.22,
            comb: 0.06,
            garden: 0.12 + 0.4 * c.greenery,
            squares: 1.0 + c.greenery,
            marks: 0.35 + 0.65 * c.monuments,
            crust: 0.94 + 0.08 * c.density,
            lone: 0.0,
            spire: 0.0,
            roofline: f32::INFINITY,
            green: false,
            giants: c.coverage >= 0.999 || c.oceans >= 0.999,
            trades: [0.12, 0.05 + 0.13 * c.density, 0.21, 0.15, 0.08, 0.04 + 0.05 * c.monuments, 0.12, 0.05 + 0.12 * c.greenery, 0.06],
            cores: [0.0; 2],
            forges: 0.0,
            floor: false,
        };
        let mut t = match p.code.get(..3).unwrap_or("") {
            // The seat of a power: rings round its great halls.
            "ECC" => Temper { trades: [0.08, 0.18, 0.16, 0.09, 0.07, 0.25, 0.08, 0.10, 0.06], rings: 0.55, marks: 1.5, squares: 1.6, ..usual },
            // The hive.
            "ECR" => Temper { trades: [0.10, 0.14, 0.32, 0.16, 0.05, 0.02, 0.18, 0.01, 0.06], rings: 0.05, comb: 0.95, towers: 1.7, squares: 0.6, crust: 1.08, ..usual },
            "ECI" => Temper { trades: [0.06, 0.09, 0.15, 0.42, 0.13, 0.03, 0.10, 0.01, 0.03], towers: 0.7, marks: 0.3, squares: 0.5, rings: 0.08, garden: 0.02, ..usual },
            "ECN" => Temper { trades: [0.10, 0.20, 0.23, 0.14, 0.07, 0.03, 0.17, 0.02, 0.11], towers: 1.45, ..usual },
            "ECJ" => Temper { trades: [0.07, 0.09, 0.22, 0.03, 0.05, 0.08, 0.09, 0.35, 0.05], garden: 0.72, towers: 0.6, squares: 2.6, rings: 0.4, crust: 0.88, ..usual },
            // Of glass: a low, even town, and its towers in the centres of affairs alone.
            "ECV" => Temper { trades: [0.12, 0.33, 0.15, 0.11, 0.07, 0.05, 0.06, 0.08, 0.09], towers: 2.3, roofline: 125.0, garden: 0.10, marks: 0.45, squares: 1.3, rings: 0.10, crust: 0.88, ..usual },
            // To come: a low town under a few colossi.
            "ECF" => Temper { trades: [0.12, 0.11, 0.21, 0.09, 0.08, 0.09, 0.08, 0.20, 0.08], towers: 0.85, lone: 0.004, spire: 180.0, garden: 0.42, marks: 1.3, squares: 2.2, rings: 0.34, crust: 0.90, ..usual },
            // Of steel: broad low decks, blind towers standing far apart or in dark knots.
            "ECA" | "ACM" | "ACA" | "ACB" | "ACF" => Temper { trades: [0.11, 0.21, 0.17, 0.25, 0.10, 0.05, 0.07, 0.01, 0.05], towers: 1.6, lone: 0.050, spire: 400.0, garden: 0.03, marks: 0.5, squares: 0.9, rings: 0.12, crust: 0.88, ..usual },
            _ => usual,
        };
        // Quarters of gardens, parks, for those worlds alone that ask for green (`city.greenery`): hardly any do.
        t.trades[Trade::Gardens as usize] = if c.greenery > 0.0 { t.trades[Trade::Gardens as usize].max(0.12) * (c.greenery / 0.3).min(1.0) } else { 0.0 };
        // Towers of affairs: from how often a world wants them, how many wards have their centre. No lot has
        // them outside of these.
        let port = t.trades[Trade::Port as usize] / t.trades.iter().sum::<f32>() * PORTS;
        let affairs = std::mem::take(&mut t.trades[Trade::Affairs as usize]) / t.trades.iter().sum::<f32>().max(0.01);
        t.cores = [(0.42 + 1.6 * affairs).min(0.95), ((affairs - 0.12) * 2.2).clamp(0.0, 0.7)];
        // The works: from how often a world wants them, how many wards have their land of them; no lot elsewhere. Those that
        // want few have very few.
        let all = t.trades.iter().sum::<f32>().max(0.01);
        let works = std::mem::take(&mut t.trades[Trade::Industry as usize]) / all;
        t.forges = (0.03 + 2.2 * works * works).min(0.60);
        // Fewer ports, whatever share the others have now.
        t.trades[Trade::Port as usize] = 0.0;
        t.trades[Trade::Port as usize] = port / (1.0 - port) * t.trades.iter().sum::<f32>();
        t.green = c.greenery > 0.0;
        if t.style == Style::Steel(crate::flora_city::Make::Floored) {
            let mut trades = [0.0; 9];
            trades[Trade::Mixed as usize] = 1.0;
            t = Temper { floor: true, trades, cores: [0.0; 2], forges: 0.0, rings: 0.0, comb: 0.0, giants: false, ..t };
        }
        t
    }
}

impl Temper {
    /// Whether towers of the common kinds may stand among a trade.
    fn rises(&self, trade: Trade) -> bool {
        if self.roofline.is_finite() { trade == Trade::Affairs } else { trade.tall() }
    }
    /// How many of `MASSES` its style has.
    fn masses(&self) -> usize {
        if self.style.has_more() { 10 } else if self.style.borrows() { 4 } else { 8 }
    }
    /// Up to where a throw means each trade but the last (`plan_thrown` in city_plan.wgsl).
    fn upto(&self) -> [f32; 8] {
        let sum: f32 = self.trades.iter().sum();
        let mut at = 0.0;
        std::array::from_fn(|k| { at += self.trades[k] / sum; at })
    }
}
/// Whether a quarter is of a land of works: three quarters by two, side by side in their ward, and nearly all of it
/// industry. (`plan_forge` in city_plan.wgsl.)
fn forge(t: &Temper, n: Number) -> bool {
    let (land, k, m) = apart(n);
    let ward = within(land, k.div_euclid(WARD), m.div_euclid(WARD));
    let ([any, way], [i, j]) = (throw(t, ward, 45), throw(t, ward, 46));
    let (wide, deep) = if way < 0.5 { (3, 2) } else { (2, 3) };
    let of = |x: f32, long: i32| (x * (WARD + 1 - long) as f32) as i32;
    let (k, m) = (k.rem_euclid(WARD) - of(i, wide), m.rem_euclid(WARD) - of(j, deep));
    any < t.forges && (0..wide).contains(&k) && (0..deep).contains(&m)
}
/// Whether a quarter has a centre of affairs, a few lots of towers in its middle (`Maker::central`): one of the
/// four in the middle of a ward, or two of them. (`plan_core` in city_plan.wgsl.)
fn core(t: &Temper, n: Number) -> bool {
    let (land, k, m) = apart(n);
    let ward = within(land, k.div_euclid(WARD), m.div_euclid(WARD));
    let ([any, two], [i, j]) = (throw(t, ward, 43), throw(t, ward, 44));
    let own = |x: f32| 1 + i32::from(x >= 0.5);
    let (k, m) = (k.rem_euclid(WARD), m.rem_euclid(WARD));
    !forge(t, n) && any < t.cores[0] && m == own(j) && (k == own(i) || two < t.cores[1] && k == 3 - own(i))
}
/// Whether the towers of a centre of affairs stand on a slab one walks on, in place of blocks and the void between them.
fn slabbed(t: &Temper, n: Number) -> bool {
    t.style.has_slab() && core(t, n) && throw(t, n, 47)[0] < SLABS
}
fn meant(upto: &[f32; 8], x: f32) -> Trade {
    TRADES[upto.iter().position(|&u| x < u).unwrap_or(8)]
}
/// The trades of a quarter: that of six lots in ten, of a quarter of them, of the others. Its neighbours
/// lean the same way: half the time its own is that of its ward. (`plan_leaning` in city_plan.wgsl.)
pub fn leaning(t: &Temper, n: Number) -> [Trade; 3] {
    let upto = t.upto();
    let (land, k, m) = apart(n);
    let ([same, own], [second, third]) = (throw(t, n, 41), throw(t, n, 42));
    let own = if same < 0.45 { throw(t, within(land, k.div_euclid(WARD), m.div_euclid(WARD)), 40)[0] } else { own };
    let lean = [own, second, third].map(|x| meant(&upto, x));
    if forge(t, n) { [Trade::Industry, Trade::Industry, lean[2]] } else { lean }
}
/// The dice of one lot of a quarter, its trade thrown already.
fn lot_dice(t: &Temper, n: Number, piece: usize) -> (Trade, Dice) {
    let mut d = dice(t, n, 1000 + piece as u64);
    let lean = leaning(t, n);
    let one = d.unit();
    let trade = if (5000..10_000).contains(&piece) {
        // (Round places are not like what lies around them.)
        [if t.green { Trade::Gardens } else { Trade::Mixed }, Trade::Seat, Trade::Games, Trade::Mixed][((one * 4.0) as usize).min(3)]
    } else {
        lean[if one < 0.60 { 0 } else if one < 0.84 { 1 } else { 2 }]
    };
    (trade, d)
}

/// The dice of a quarter (splitmix64).
struct Dice(u64);
impl Dice {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    fn unit(&mut self) -> f32 {
        (self.next() >> 40) as f32 / (1u64 << 24) as f32
    }
    fn range(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.unit()
    }
    fn chance(&mut self, p: f32) -> bool {
        self.unit() < p
    }
    fn below(&mut self, n: usize) -> usize {
        (self.next() % n.max(1) as u64) as usize
    }
    fn pick<T: Copy>(&mut self, of: &[(T, f32)]) -> T {
        let mut t = self.unit() * of.iter().map(|x| x.1).sum::<f32>();
        for &(x, w) in of {
            if t < w {
                return x;
            }
            t -= w;
        }
        of[of.len() - 1].0
    }
}

// ---------------------------------------------------------------- shapes

/// A square on the ground: its middle, half its side, and the way its x axis points.
#[derive(Clone, Copy, Debug)]
pub struct Square {
    pub c: Vec2,
    pub half: f32,
    pub way: Vec2,
}

impl Square {
    fn new(c: Vec2, wide: f32, way: Vec2) -> Square {
        Square { c, half: wide * 0.5, way }
    }
    /// How far it reaches from its middle along `n`.
    fn span(&self, n: Vec2) -> f32 {
        self.half * (self.way.dot(n).abs() + self.way.perp_dot(n).abs())
    }
    fn meets(&self, o: &Square, gap: f32) -> bool {
        let d = o.c - self.c;
        if d.length_squared() > ((self.half + o.half) * 1.4143 + gap).powi(2) {
            return false;
        }
        [self.way, self.way.perp(), o.way, o.way.perp()].iter().all(|&n| d.dot(n).abs() < self.span(n) + o.span(n) + gap)
    }
    /// From its edge to a point, 0 inside.
    pub fn away(&self, p: Vec2) -> f32 {
        let d = p - self.c;
        let q = vec2(d.dot(self.way).abs(), d.perp_dot(self.way).abs()) - self.half;
        q.max(Vec2::ZERO).length()
    }
}

/// An avenue, straight from one side of the quarter to the other.
#[derive(Clone, Copy, Debug)]
struct Avenue {
    n: Vec2,
    d: f32,
    half: f32,
    /// Which way it runs among the others: they cross at other heights.
    family: usize,
}
impl Avenue {
    /// Whether it runs along a side of its ground with less than `MERGED` between them, or over it.
    fn beside(&self, a: Vec2, b: Vec2) -> bool {
        let gap = (self.n.dot((a + b) * 0.5) - self.d).abs() - self.half;
        self.n.dot((b - a).normalize_or_zero()).abs() < ASKEW as f32 && gap < MERGED
    }
    fn meets(&self, s: &Square, gap: f32) -> bool {
        (self.n.dot(s.c) - self.d).abs() < self.half + s.span(self.n) + gap
    }
}

/// A convex piece of ground: inside of every edge, n . p < d.
#[derive(Clone, Debug)]
struct Lot {
    corners: Vec<Vec2>,
}
#[derive(PartialEq)]
enum Side {
    In,
    Cut,
    Out,
}
impl Lot {
    fn edges(&self) -> impl Iterator<Item = (Vec2, f32)> + '_ {
        (0..self.corners.len()).map(|k| {
            let (a, b) = (self.corners[k], self.corners[(k + 1) % self.corners.len()]);
            let n = -(b - a).perp().normalize_or_zero();
            (n, n.dot(a))
        })
    }
    /// The part of it where n . p < d.
    fn clip(&self, n: Vec2, d: f32) -> Option<Lot> {
        let mut out = Vec::new();
        for k in 0..self.corners.len() {
            let (a, b) = (self.corners[k], self.corners[(k + 1) % self.corners.len()]);
            let (x, y) = (n.dot(a) - d, n.dot(b) - d);
            if x <= 0.0 {
                out.push(a);
            }
            if (x < 0.0) != (y < 0.0) && x != y {
                out.push(a + (b - a) * (x / (x - y)));
            }
        }
        out.dedup_by(|a, b| a.distance(*b) < 0.05);
        (out.len() >= 3).then_some(Lot { corners: out })
    }
    fn area(&self) -> f32 {
        (0..self.corners.len()).map(|k| self.corners[k].perp_dot(self.corners[(k + 1) % self.corners.len()])).sum::<f32>() * 0.5
    }
    fn middle(&self) -> Vec2 {
        self.corners.iter().sum::<Vec2>() / self.corners.len() as f32
    }
    fn side(&self, s: &Square) -> Side {
        let mut side = Side::In;
        for (n, d) in self.edges() {
            let (at, span) = (n.dot(s.c) - d, s.span(n));
            if at - span >= 0.0 {
                return Side::Out;
            }
            if at + span > 0.0 {
                side = Side::Cut;
            }
        }
        side
    }
    fn inside(&self, p: Vec2, by: f32) -> bool {
        self.edges().all(|(n, d)| n.dot(p) < d - by)
    }
    /// How far it goes along `n`, from and to.
    fn along(&self, n: Vec2) -> (f32, f32) {
        self.corners.iter().fold((f32::MAX, f32::MIN), |(a, b), c| (a.min(n.dot(*c)), b.max(n.dot(*c))))
    }
    /// Where a line p + way t is inside, from and to.
    fn chord(&self, p: Vec2, way: Vec2) -> Option<(f32, f32)> {
        let (mut a, mut b) = (-1e6f32, 1e6f32);
        for (n, d) in self.edges() {
            let (k, at) = (n.dot(way), d - n.dot(p));
            if k.abs() < 1e-6 {
                if at < 0.0 {
                    return None;
                }
            } else if k > 0.0 {
                b = b.min(at / k);
            } else {
                a = a.max(at / k);
            }
        }
        (b > a).then_some((a, b))
    }
}

/// A round place, with rings of blocks of its own; `well`: half the width of the pit in its middle, 0 if
/// there is none.
#[derive(Clone, Copy, Debug)]
struct Round {
    c: Vec2,
    r: f32,
    well: f32,
}

/// A great cleft in the crust: a long pit without a floor.
#[derive(Clone, Copy, Debug)]
struct Cleft {
    c: Vec2,
    way: Vec2,
    half: Vec2,
}

/// How deep the streams go down the streets, metres over the floor: avenues (by family), then the
/// lesser streets. The bridges leave them room.
const BELOW: [[f32; 4]; 3] = [[-64.0, -205.0, -470.0, -980.0], [-92.0, -240.0, -540.0, -1120.0], [-120.0, -290.0, -620.0, -1300.0]];
const STREETS: [f32; 4] = [22.0, -150.0, -375.0, -800.0];

// ---------------------------------------------------------------- what is built

#[derive(Clone, Copy, Debug)]
struct Built {
    s: Square,
    tall: f32,
    lift: f32,
    kind: u8,
    seed: u32,
    zone: u16,
    /// The pit it stands on the rim of, metres across.
    rim: f32,
}

/// A square of the city, and where the finest view from it lies.
#[derive(Clone, Copy, Debug)]
pub struct Place {
    pub s: Square,
    /// Where to stand on it, and what to look at.
    pub stand: Vec2,
    pub view: Vec2,
    /// How fine that view is, 0 to 1.
    pub fine: f32,
}

/// A part of the slab higher or lower than the rest, square to its tiles; `up`: metres (in fifths, as `lift` is told).
#[derive(Clone, Copy, Debug)]
struct Level {
    lo: Vec2,
    hi: Vec2,
    up: f32,
}
impl Level {
    /// Whether a square is wholly in it, or wholly out of it, this far from its edge.
    fn clear_of(&self, s: &Square, by: f32) -> bool {
        let r = vec2(s.span(Vec2::X), s.span(Vec2::Y));
        self.holds(s, by) || (s.c + r + by).cmple(self.lo).any() || (s.c - r - by).cmpge(self.hi).any()
    }
    fn holds(&self, s: &Square, by: f32) -> bool {
        let r = vec2(s.span(Vec2::X), s.span(Vec2::Y));
        (s.c - r - by).cmpge(self.lo).all() && (s.c + r + by).cmple(self.hi).all()
    }
}
/// How much higher than the deck the slab is at a place.
fn up_at(levels: &[Level], p: Vec2) -> f32 {
    levels.iter().find(|l| p.cmpgt(l.lo).all() && p.cmplt(l.hi).all()).map_or(0.0, |l| l.up)
}

/// Sixty-four sites, a stretch of a skylane, or what stands on a square.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable, Debug, Default)]
pub struct Batch {
    /// Its middle, how far it reaches from there, how high.
    pub at: [f32; 4],
    /// First site and how many (first place of the stretch and places round the whole ring, 0: it is
    /// straight), then what it is: 0 sites, 1 a skylane, 2 a square; how far it is drawn, metres.
    pub what: [u32; 4],
    /// Tone of the district. (Where the lane begins, its length, its height over the floor.)
    pub tone: [f32; 4],
    /// (Way, curvature, pace over the space between two, that space. Of sites: how far their smoke goes, metres.)
    pub lane: [f32; 4],
}

pub struct Quarter {
    /// The middle of its plane, and the axes.
    pub at: DVec3,
    pub x: DVec3,
    pub z: DVec3,
    pub sites: Vec<[u32; 4]>,
    pub batches: Vec<Batch>,
    pub places: Vec<Place>,
    /// Its buildings as the map from above has them (town/map.rs).
    pub roofs: Vec<Roof>,
}

/// A building seen from straight above.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Roof {
    pub at: [f32; 2],
    /// Width and angle, as in a site; then its kind and number.
    pub size: u32,
    pub own: u32,
    pub tone: [f32; 2],
    pub tall: f32,
}

impl Quarter {
    /// The point of its plane under a direction, metres.
    pub fn local(&self, dir: DVec3, radius: f64) -> Vec2 {
        let k = radius / dir.dot(self.at);
        vec2((dir.dot(self.x) * k) as f32, (dir.dot(self.z) * k) as f32)
    }
    pub fn dir(&self, p: Vec2, radius: f64) -> DVec3 {
        (self.at + (self.x * p.x as f64 + self.z * p.y as f64) / radius).normalize()
    }
    /// All that is put up within `reach` of a point: its square, how high it hangs, its height, kind and dice.
    pub(super) fn sown(&self, p: Vec2, reach: f32) -> impl Iterator<Item = (Square, f32, f32, u8, u32)> + '_ {
        self.batches.iter().filter(move |b| b.what[2] == 0 && vec2(b.at[0], b.at[1]).distance(p) < b.at[2] + reach).flat_map(move |b| {
            let o = vec2(b.at[0], b.at[1]);
            self.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().filter_map(move |s| {
                let c = o + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1;
                let q = Square { c, half: (s[1] & 0xffff) as f32 * 0.05, way: Vec2::from_angle((s[2] & 0xffff) as f32 * std::f32::consts::TAU / 65536.0) };
                (q.away(p) <= reach).then_some((q, (s[2] >> 16) as i16 as f32 * 0.2, (s[1] >> 16) as f32 * 0.1, (s[3] >> 24) as u8, s[3] & 0x3ffff))
            })
        })
    }
    /// The buildings within `reach` of a point: their square, height and kind.
    pub fn round(&self, p: Vec2, reach: f32) -> impl Iterator<Item = (Square, f32, u8)> + '_ {
        self.standing(p, reach).filter(|h| !matches!(h.3, BRIDGE | LEDGE | STEPS)).map(|(s, _, tall, kind, _)| (s, tall, kind))
    }
    /// The same with what joins them and hangs on them; how high it hangs before the height, its dice last.
    pub fn standing(&self, p: Vec2, reach: f32) -> impl Iterator<Item = (Square, f32, f32, u8, u32)> + '_ {
        self.sown(p, reach).filter(|h| !PLATES.contains(&h.3))
    }
    /// The plates that hover within `reach` of a point: their square, how high they hang, kind and dice.
    pub fn plates(&self, p: Vec2, reach: f32) -> impl Iterator<Item = (Square, f32, u8, u32)> + '_ {
        self.sown(p, reach).filter(|h| PLATES.contains(&h.3)).map(|(s, lift, _, kind, own)| (s, lift, kind, own))
    }
}

// ---------------------------------------------------------------- the quarters

/// Cube face, then place on it.
pub type Number = (u8, i32, i32);

fn faces() -> [(DVec3, DVec3, DVec3); 6] {
    [
        (DVec3::X, DVec3::Y, DVec3::Z),
        (-DVec3::X, DVec3::Z, DVec3::Y),
        (DVec3::Y, DVec3::Z, DVec3::X),
        (-DVec3::Y, DVec3::X, DVec3::Z),
        (DVec3::Z, DVec3::X, DVec3::Y),
        (-DVec3::Z, DVec3::Y, DVec3::X),
    ]
}

/// How far apart the points are that districts, then provinces lie round, metres; and the salt of their dice.
const SIZES: [(f64, u64); 2] = [(150_000.0, 12), (520_000.0, 13)];

fn across(radius: f64, level: usize) -> i32 {
    (radius * std::f64::consts::FRAC_PI_2 / SIZES[level].0).round().max(4.0) as i32
}

fn dice(t: &Temper, (f, i, j): Number, salt: u64) -> Dice {
    let mut d = Dice(t.seed.wrapping_mul(0x2545_F491_4F6C_DD1D) ^ ((f as u64) << 60) ^ ((i as u64 & 0xff_ffff) << 32) ^ (j as u64 & 0xff_ffff) ^ salt.wrapping_mul(0x9E6C_63D0_876A_9A47));
    d.next();
    d
}

/// Two numbers, 0 to 1, that belong to a number and a salt (below 4096): one throw, where a whole hand of
/// dice would cost the look from orbit too much.
fn throw(t: &Temper, (f, i, j): Number, salt: u64) -> [f32; 2] {
    let mut z = t.seed.wrapping_mul(0x2545_F491_4F6C_DD1D) ^ (f as u64) << 60 ^ (i as u64 & 0xff_ffff) << 32 ^ (j as u64 & 0xff_ffff) ^ salt.wrapping_mul(0x9E37_79B9) << 24;
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^= z >> 31;
    [z >> 40, z >> 8 & 0xff_ffff].map(|v| v as f32 / 16_777_216.0)
}

// ---------------------------------------------------------------- what shows from space
//
// The ground belongs to the district whose middle is nearest. Each district is laid out its own way: lines
// across it a dozen kilometres apart, lots between them, the quarters; every fourth of these lines is a
// boulevard that runs straight for a hundred kilometres. The greater what it parts, the wider: those between
// two districts, two provinces show from far out in space, and quarters, wards (four by four of them),
// districts and provinces have each a tint of their own. The look from orbit works out the same from the
// same numbers (city_plan.wgsl): whatever changes here has to change there.

/// Half the width of what parts two quarters, two wards, two districts, two provinces.
const BORDERS: [f32; 4] = [55.0, 190.0, 230.0, 480.0];
/// The same in the city on a floor, whose houses go up to the brink: a boulevard, paved, then the voids alone.
const BRINKS: [f32; 4] = [55.0, 65.0, 65.0, 150.0];
fn borders(t: &Temper) -> [f32; 4] {
    if t.floor { BRINKS } else { BORDERS }
}
/// Quarters along the side of a ward.
const WARD: i32 = 4;
/// In the city on a floor, an avenue that would leave less than this between itself and the boulevard round its quarter is
/// one with it: a row of houses at most would stand between two great streets. (`plan_merged` in city_plan.wgsl.)
const MERGED: f32 = 130.0;
/// From how much its avenues are turned from its sides, radians, they cut across the boulevards more than they run along them.
const ASKEW: f64 = 0.05;

/// The point a district (level 0) or a province (1) lies round.
fn site(t: &Temper, radius: f64, level: usize, n: Number) -> DVec3 {
    let [r, s] = throw(t, n, SIZES[level].1);
    let (up, a, b) = faces()[n.0 as usize];
    let cell = std::f64::consts::FRAC_PI_2 / across(radius, level) as f64;
    let at = |k: i32, r: f32| (-std::f64::consts::FRAC_PI_4 + (k as f64 + 0.5 + r as f64) * cell).tan();
    let (u, v) = (at(n.1, 0.60 * r - 0.30), at(n.2, 0.60 * s - 0.30));
    (up + a * u + b * v).normalize()
}

/// Those whose point lies within `reach` metres of a direction, nearest first.
fn around(t: &Temper, radius: f64, level: usize, dir: DVec3, reach: f64) -> Vec<(f64, Number)> {
    let n = across(radius, level);
    let cell = std::f64::consts::FRAC_PI_2 / n as f64;
    let wide = (reach / SIZES[level].0 * 1.5).ceil() as i32 + 1;
    let mut out = Vec::new();
    for (f, (up, a, b)) in faces().into_iter().enumerate() {
        let w = dir.dot(up);
        if w < 0.3 {
            continue;
        }
        let place = |x: f64| (((x / w).atan() + std::f64::consts::FRAC_PI_4) / cell).floor() as i32;
        let (i, j) = (place(dir.dot(a)), place(dir.dot(b)));
        for i in (i - wide).max(0)..=(i + wide).min(n - 1) {
            for j in (j - wide).max(0)..=(j + wide).min(n - 1) {
                let id = (f as u8, i, j);
                let away = site(t, radius, level, id).distance(dir) * radius;
                if away < reach {
                    out.push((away, id));
                }
            }
        }
    }
    out.sort_by(|a, b| a.0.total_cmp(&b.0));
    out
}

fn nearest(t: &Temper, radius: f64, level: usize, dir: DVec3) -> Number {
    around(t, radius, level, dir, SIZES[level].0 * 1.7)[0].1
}

/// A district: its plane, the way it is laid out, how far apart its lines are, metres.
struct Land {
    n: Number,
    at: DVec3,
    x: DVec3,
    z: DVec3,
    step: [f64; 2],
}

/// The number of a quarter: that of its district, then its line and its row there.
fn within(n: Number, k: i32, m: i32) -> Number {
    (n.0, n.1 << 8 | (k + 128), n.2 << 8 | (m + 128))
}
/// The other way: its district, its line and its row.
fn apart(n: Number) -> (Number, i32, i32) {
    ((n.0, n.1 >> 8, n.2 >> 8), (n.1 & 255) - 128, (n.2 & 255) - 128)
}

impl Land {
    fn of(t: &Temper, radius: f64, n: Number) -> Land {
        let at = site(t, radius, 0, n);
        let ([turn, wide], [long, _]) = (throw(t, n, 31), throw(t, n, 32));
        let e = if at.y.abs() > 0.9 { DVec3::X } else { DVec3::Y }.cross(at).normalize();
        let (s, c) = (turn as f64 * std::f64::consts::TAU).sin_cos();
        let x = e * c + e.cross(at) * s;
        Land { n, at, x, z: x.cross(at), step: [wide, long].map(|r| (10_500.0 + 3500.0 * r) as f64) }
    }
    /// Where a line runs, and a row of the wards along it.
    fn line(&self, t: &Temper, k: i32) -> f64 {
        (k as f64 + 0.36 * (throw(t, within(self.n, k, 0), 33)[0] as f64 - 0.5)) * self.step[0]
    }
    fn row(&self, t: &Temper, k: i32, m: i32) -> f64 {
        let c = k.div_euclid(WARD);
        let off = throw(t, within(self.n, c, 0), 34)[0] as f64 * WARD as f64;
        (m as f64 + off + 0.36 * (throw(t, within(self.n, c, m), 35)[0] as f64 - 0.5)) * self.step[1]
    }
    /// The sides of a quarter: from line to line, from row to row.
    fn lot(&self, t: &Temper, k: i32, m: i32) -> [f64; 4] {
        [self.line(t, k), self.line(t, k + 1), self.row(t, k, m), self.row(t, k, m + 1)]
    }
    fn dir(&self, radius: f64, p: [f64; 2]) -> DVec3 {
        (self.at + (self.x * p[0] + self.z * p[1]) / radius).normalize()
    }
    fn local(&self, radius: f64, dir: DVec3) -> [f64; 2] {
        let k = radius / dir.dot(self.at);
        [dir.dot(self.x) * k, dir.dot(self.z) * k]
    }
    /// The lot a point of its plane lies in.
    fn find(&self, t: &Temper, p: [f64; 2]) -> (i32, i32) {
        let mut k = (p[0] / self.step[0]).floor() as i32 - 1;
        while self.line(t, k + 1) <= p[0] {
            k += 1;
        }
        let off = throw(t, within(self.n, k.div_euclid(WARD), 0), 34)[0] as f64 * WARD as f64;
        let mut m = (p[1] / self.step[1] - off).floor() as i32 - 1;
        while self.row(t, k, m + 1) <= p[1] {
            m += 1;
        }
        (k, m)
    }
    /// The districts around it, their middles, and half of what parts them from it.
    fn beside(&self, t: &Temper, radius: f64) -> Vec<(DVec3, f32)> {
        let home = nearest(t, radius, 1, self.at);
        around(t, radius, 0, self.at, SIZES[0].0 * 2.6).into_iter().filter(|o| o.1 != self.n).map(|o| {
            let at = site(t, radius, 0, o.1);
            (at, if nearest(t, radius, 1, at) != home { borders(t)[3] } else { borders(t)[2] })
        }).collect()
    }
}

/// The middle of a quarter.
pub fn middle(t: &Temper, radius: f64, n: Number) -> DVec3 {
    let (land, k, m) = apart(n);
    let land = Land::of(t, radius, land);
    let [a, b, c, d] = land.lot(t, k, m);
    land.dir(radius, [(a + b) * 0.5, (c + d) * 0.5])
}

/// The quarters whose middle lies within `reach` metres of a direction, nearest first.
pub fn near(t: &Temper, radius: f64, dir: DVec3, reach: f64) -> Vec<(f64, Number)> {
    let mut out = Vec::new();
    for (_, n) in around(t, radius, 0, dir, reach + SIZES[0].0 * 1.05) {
        let land = Land::of(t, radius, n);
        // What it has of the plane, so as to leave out the lots that lie in others.
        let mut all = Lot { corners: [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)].map(|(x, y)| vec2(x, y) * 200_000.0).to_vec() };
        for (other, half) in land.beside(t, radius) {
            let k = land.at - other;
            let (a, b, c) = (k.dot(land.x) / radius, k.dot(land.z) / radius, k.dot(land.at));
            let l = a.hypot(b);
            if let Some(g) = all.clip(vec2((-a / l) as f32, (-b / l) as f32), (c / l) as f32 - half) {
                all = g;
            }
        }
        let p = land.local(radius, dir);
        let from = (((p[0] - reach) / land.step[0]).floor() as i32 - 1).max(-120);
        let to = (((p[0] + reach) / land.step[0]).ceil() as i32 + 1).min(120);
        for k in from..=to {
            let (x0, x1) = (land.line(t, k), land.line(t, k + 1));
            let strip = all.clip(vec2(1.0, 0.0), x1 as f32).and_then(|l| l.clip(vec2(-1.0, 0.0), -x0 as f32));
            let Some(strip) = strip else { continue };
            let (lo, hi) = strip.along(vec2(0.0, 1.0));
            let (lo, hi) = ((lo as f64).max(p[1] - reach), (hi as f64).min(p[1] + reach));
            if lo >= hi {
                continue;
            }
            let mut m = land.find(t, [(x0 + x1) * 0.5, lo]).1;
            let mut y0 = land.row(t, k, m);
            while y0 < hi {
                let y1 = land.row(t, k, m + 1);
                let away = land.dir(radius, [(x0 + x1) * 0.5, (y0 + y1) * 0.5]).distance(dir) * radius;
                let piece = strip.clip(vec2(0.0, 1.0), y1 as f32).and_then(|l| l.clip(vec2(0.0, -1.0), -y0 as f32));
                // (A sliver is not worth a plan: it goes with the boulevard.)
                if away < reach && piece.is_some_and(|l| l.area() > 1.0e6) {
                    out.push((away, within(n, k, m)));
                }
                (y0, m) = (y1, m + 1);
            }
        }
    }
    out.sort_by(|a, b| a.0.total_cmp(&b.0));
    out
}

/// The quarter a direction lies in.
pub fn owner(t: &Temper, radius: f64, dir: DVec3) -> Number {
    let land = Land::of(t, radius, nearest(t, radius, 0, dir));
    let (k, m) = land.find(t, land.local(radius, dir));
    within(land.n, k, m)
}

/// What a province shares with those around it, light and hue, -1 to 1: whole lands of a kind, seen from space.
/// (`plan_realm` in city_plan.wgsl.)
fn realm(t: &Temper, d: DVec3) -> [f32; 2] {
    let s = t.seed.wrapping_mul(0x2545_F491_4F6C_DD1D);
    let s = [0, 16, 32, 48].map(|k| (s >> k & 0xffff) as f64 / 65536.0 * std::f64::consts::TAU);
    let w = |x: f64, y: f64, z: f64, s: f64| (d.dot(DVec3::new(x, y, z)) + s).sin();
    [w(3.5, 2.5, -3.0, s[0]) + w(-2.9, 5.3, 3.7, s[1]), w(2.4, -3.3, 3.1, s[2]) + w(5.1, 2.2, -4.4, s[3])].map(|x| 0.5 * x as f32)
}

/// What the roofs of a quarter are tinted: little from one to the next, plainly from province to province, whose
/// colours show from space.
pub fn tint(t: &Temper, radius: f64, n: Number) -> [f32; 3] {
    let (land, k, m) = apart(n);
    let province = nearest(t, radius, 1, site(t, radius, 0, land));
    let of = |level: u64, n: Number| { let [a, b] = throw(t, n, 20 + level); [a, b - 0.5] };
    let [q, w, a, b] = [of(0, n), of(1, within(land, k.div_euclid(WARD), m.div_euclid(WARD))), of(2, land), of(3, province)];
    let realm = realm(t, site(t, radius, 1, province));
    let light = (0.87 + 0.26 * q[0]) * (0.84 + 0.32 * w[0]) * (0.94 + 0.12 * a[0]) * (0.92 + 0.16 * b[0] + 0.24 * realm[0]);
    let warm = 0.10 * q[1] + 0.14 * w[1] + 0.06 * a[1] + 0.14 * b[1] + 0.24 * realm[1];
    // (The towns of glass are of one colour.)
    let warm = if t.style == Style::Panes { 0.2 * warm } else { warm };
    [light * (1.0 + warm), light, light * (1.0 - warm)]
}

/// What the look from orbit needs to work out the same quarters: where its dice start; districts across a
/// face, shares of rings and combs, provinces across a face.
pub fn numbers(t: &Temper, radius: f64) -> ([u32; 4], [f32; 4], [[f32; 4]; 3]) {
    let u = t.upto();
    let s = t.seed.wrapping_mul(0x2545_F491_4F6C_DD1D);
    ([s as u32, (s >> 32) as u32, 0, 0], [across(radius, 0) as f32, t.rings, t.comb, across(radius, 1) as f32], [[u[0], u[1], u[2], u[3]], [u[4], u[5], u[6], u[7]], [t.cores[0], t.cores[1], t.forges, 0.0]])
}

/// Lines of the table of the giants: eight hubs, sixteen axes of two lines, their number.
pub const GIANTS: usize = 41;
/// Where the great wheels of rings lie and the axes between them (`giants_of` in city_tint.wgsl, which says how
/// wide they are): the houses, the map and the look from orbit all read this one table.
pub fn giants(t: &Temper) -> [[f32; 4]; GIANTS] {
    const HUBS: usize = 8;
    let line = |v: DVec3, w: f64| [v.x as f32, v.y as f32, v.z as f32, w as f32];
    let mut out = [[0.0; 4]; GIANTS];
    if t.floor {
        return out;
    }
    let first = throw(t, (7, 0, 0), 60)[0] as f64 * std::f64::consts::TAU;
    let hubs: [DVec3; HUBS] = std::array::from_fn(|i| {
        let ([up, round], [wide, _]) = (throw(t, (7, i as i32, 0), 61), throw(t, (7, i as i32, 0), 62));
        // (Evenly over the globe, each a little off its place.)
        let y = (1.0 - (2.0 * i as f64 + 1.0) / HUBS as f64 + 0.16 * (up as f64 - 0.5)).clamp(-0.97, 0.97);
        let (s, c) = (first + i as f64 * 2.399_963_2 + 0.5 * (round as f64 - 0.5)).sin_cos();
        let d = DVec3::new((1.0 - y * y).sqrt() * c, y, (1.0 - y * y).sqrt() * s);
        out[i] = line(d, 0.16 + 0.26 * wide as f64);
        d
    });
    // An axis from each to those that are not too far.
    let mut many = 0;
    for i in 0..HUBS {
        for j in i + 1..HUBS {
            if hubs[i].dot(hubs[j]) > 0.10 && many < 16 {
                let middle = (hubs[i] + hubs[j]).normalize();
                out[HUBS + 2 * many] = line(hubs[i].cross(hubs[j]).normalize(), 0.0);
                out[HUBS + 2 * many + 1] = line(middle, middle.dot(hubs[i]));
                many += 1;
            }
        }
    }
    out[GIANTS - 1][0] = many as f32;
    out
}

/// Whether a direction lies in the wall of towers that stands along the canyons of a giant, on the side of its band,
/// or in the crown round the pit of a hub. (`giants_of` in city_tint.wgsl has the same widths.)
fn wall(table: &[[f32; 4]; GIANTS], radius: f64, d: DVec3) -> bool {
    /// Half the widths of a band (outer ring, inner ones, axis), of its canyons; pit and disc of a hub.
    const OUTER: f64 = 27_000.0; const INNER: f64 = 16_000.0; const AXIS: f64 = 17_500.0; const CANYON: f64 = 600.0;
    const HEART: [f64; 2] = [2_500.0, 70_000.0];
    /// How deep the wall of towers is, and that round the pit of a hub.
    const DEEP: f64 = 4_000.0;
    const CROWN: f64 = 12_000.0;
    let line = |k: usize| DVec3::new(table[k][0] as f64, table[k][1] as f64, table[k][2] as f64);
    let edge = |x: f64, half: f64| (half - CANYON - DEEP..half - CANYON).contains(&x.abs());
    let mut heart = false;
    for i in 0..8 {
        let (x, r) = (line(i).distance(d) * radius, table[i][3] as f64 * radius);
        if edge(x - r, OUTER) || edge(x - 0.70 * r, INNER) || edge(x - 0.40 * r, INNER) || (HEART[0]..CROWN).contains(&x) {
            return true;
        }
        heart |= x < HEART[1];
    }
    !heart && (0..table[GIANTS - 1][0] as usize).any(|i| edge(line(8 + 2 * i).dot(d) * radius, AXIS) && line(9 + 2 * i).dot(d) > table[9 + 2 * i][3] as f64)
}

/// The number of a lot among the avenues: how many of each way lie before it.
fn plot(avenues: &[Avenue], p: Vec2) -> usize {
    let before = |f: usize| avenues.iter().filter(|a| a.family == f && a.d < a.n.dot(p)).count();
    10_000 + (before(0) * 64 + before(1)) * 64 + before(2)
}

// ---------------------------------------------------------------- planning one

/// What a district is made of.
#[derive(Clone, Copy, Debug)]
struct Zone {
    trade: Trade,
    /// The least and most its blocks stand, metres; share of them that are lone towers.
    least: f32,
    most: f32,
    lone: f32,
    kinds: [(u8, f32); 4],
    /// Height of its roofs over the usual, how much they differ.
    high: f32,
    rough: f32,
    /// Wide of its rows of blocks, metres.
    grain: f32,
    tone: [f32; 2],
}

impl Zone {
    /// Its tone as the shaders have it: its trade before the point of the first number.
    fn told(&self) -> [f32; 2] {
        [self.trade as u8 as f32 + self.tone[0].min(0.999), self.tone[1]]
    }
}

struct Maker {
    t: Temper,
    n: Number,
    d: Dice,
    ground: Lot,
    avenues: Vec<Avenue>,
    rounds: Vec<Round>,
    zones: Vec<Zone>,
    /// Towers, landmarks and squares, and the clear ground round them; then the crust.
    great: Vec<Built>,
    crust: Vec<Built>,
    /// Which of the great ones stand in each cell of 512 metres.
    cells: Vec<Vec<u16>>,
    /// Round the squares the roofs stay low.
    low: Vec<(Vec2, f32)>,
    lanes: Vec<Batch>,
    /// From the squares to what they look at: no tower of the crust comes between.
    sights: Vec<(Vec2, Vec2)>,
    clefts: Vec<Cleft>,
    /// Steps between squares.
    steps: Vec<Built>,
    /// What hovers beside the towers.
    plates: Vec<Built>,
    /// What is set on the slab of a centre of affairs.
    wares: Vec<Built>,
    /// Streets inside the districts wide enough for a stream: from, to.
    streets: Vec<(Vec2, Vec2)>,
    /// Of a ringed quarter: its hub, rings and spokes (Layout).
    web: Option<(Vec2, Vec<(f32, f32)>, Vec<(f32, f32)>)>,
    /// The clusters: the towers of affairs crowd higher towards them.
    hearts: Vec<(Vec2, f32)>,
    /// Of a centre of affairs: the middle its towers rise towards, seen from afar as one mountain.
    summit: Option<Vec2>,
    /// Whether it has such a centre (`core`).
    core: bool,
}

/// How far from the middle of its quarter the lots of a centre of affairs lie, and how wide its rings are at
/// most. (The same in `plan_lines`, city_plan.wgsl.)
const CENTRE: f32 = 2300.0;
const CENTRE_RING: f32 = 2700.0;
/// How much of its plot a tower of affairs takes: the rest is the air round it.
const AIRY: f32 = 0.80;
/// Share of the ports of before that are left, and metres from one starport to the next in a quarter.
const PORTS: f32 = 0.54;
const PORTS_APART: f32 = 6500.0;
const WIDE: f32 = 32_768.0;
const CELL: f32 = 512.0;
const CELLS: usize = (WIDE / CELL) as usize;

fn cells_of(c: Vec2, reach: f32) -> impl Iterator<Item = usize> {
    let at = |v: f32| (((v + WIDE * 0.5) / CELL).floor() as i32).clamp(0, CELLS as i32 - 1) as usize;
    let (x0, x1, y0, y1) = (at(c.x - reach), at(c.x + reach), at(c.y - reach), at(c.y + reach));
    (y0..=y1).flat_map(move |y| (x0..=x1).map(move |x| y * CELLS + x))
}

/// Metres kept clear round what stands by itself.
fn moat(kind: u8) -> f32 {
    match kind {
        PLAZA => 9.0,
        SHELL | ASSEMBLY | NAVE | PALACE | ARENA => 34.0,
        STARPORT => 26.0,
        _ => 13.0,
    }
}

impl Maker {
    fn free(&self, s: &Square, gap: f32, but: Option<usize>) -> bool {
        cells_of(s.c, s.half * 1.42 + 60.0 + gap).all(|k| self.cells[k].iter().all(|&g| {
            let o = &self.great[g as usize];
            but == Some(g as usize) || !o.s.meets(s, moat(o.kind) + gap)
        }))
    }

    fn raise(&mut self, s: Square, tall: f32, kind: u8) {
        let k = self.great.len() as u16;
        for c in cells_of(s.c, s.half * 1.42 + 60.0) {
            self.cells[c].push(k);
        }
        let seed = self.d.next() as u32;
        self.great.push(Built { s, tall, lift: 0.0, kind, seed, zone: 0, rim: 0.0 });
    }

    /// Whether a disc would cut the edge of a round place, or stand over its well.
    fn blocked(&self, c: Vec2, reach: f32) -> bool {
        self.rounds.iter().any(|r| { let d = r.c.distance(c); (d - r.r).abs() < reach || r.well > 0.0 && d < r.r })
    }

    /// A kind, or one of those that may stand for it.
    fn cousin(&mut self, kind: u8) -> u8 {
        let n = self.d.below(cousins(kind, self.t.style).count());
        cousins(kind, self.t.style).nth(n).unwrap_or(kind)
    }

    /// The number of the piece of ground a point lies in (`plot`, `Layout::sectors`), and its trade.
    fn piece_at(&self, p: Vec2) -> usize {
        if let Some(k) = self.rounds.iter().position(|r| r.c.distance(p) < r.r) {
            return 5000 + k;
        }
        let Some((hub, rings, spokes)) = &self.web else { return plot(&self.avenues, p) };
        let to = p - *hub;
        let i = rings.iter().take_while(|r| r.0 < to.length()).count();
        let from = if i == 0 { 0.0 } else { rings[i - 1].0 };
        let first = spokes[0].0;
        let a = (to.to_angle() - first).rem_euclid(std::f32::consts::TAU);
        let k = spokes.iter().filter(|s| s.1 <= from + 1.0 && s.0 - first <= a).count();
        100 * i + k.max(1) - 1
    }
    fn trade_at(&self, p: Vec2) -> Trade {
        self.lot_dice(self.piece_at(p)).0
    }
    fn lot_dice(&self, piece: usize) -> (Trade, Dice) {
        let (trade, d) = lot_dice(&self.t, self.n, piece);
        (if self.central(piece) { Trade::Affairs } else { trade }, d)
    }
    /// Whether a lot is of the centre of affairs of its quarter: those whose middle, between the avenues of the
    /// first two families, is close to that of the quarter, or within the first rings. (`plan_lines` in
    /// city_plan.wgsl.)
    fn central(&self, piece: usize) -> bool {
        if !self.core || (5000..10_000).contains(&piece) {
            return false;
        }
        if let Some((_, rings, _)) = &self.web {
            return rings.get(piece / 100).is_some_and(|r| r.0 < CENTRE_RING);
        }
        let of = piece - 10_000;
        let middle = |family: usize, k: usize| {
            let mut own = self.avenues.iter().filter(|a| a.family == family).skip(k.checked_sub(1)?);
            let (a, b) = (own.next()?, own.next()?);
            Some((a.n, (a.d + b.d) * 0.5))
        };
        let (Some((_, a)), Some((n, b))) = (middle(0, of / 4096), middle(1, of / 64 % 64)) else { return false };
        vec2(a, (b - a * n.x) / n.y).length() < CENTRE
    }

    /// How high a block of a district stands.
    fn high(&self, z: &Zone, kind: u8, k: f32) -> f32 {
        (natural(kind)[1] * self.t.crust * k).clamp(z.least, z.most)
    }

    /// A lone tower in the place of a block `side` wide, if the dice and the district want one: the higher the
    /// closer to a cluster where there are nothing but towers.
    fn spire(&mut self, z: &Zone, c: Vec2, side: f32, odd: f32) -> Option<(u8, f32)> {
        if z.trade == Trade::Affairs {
            if odd < 1.0 - z.lone || side < 72.0 {
                return None;
            }
            let side = side * AIRY;
            let near = self.hearts.iter().map(|h| 1.0 - smooth(250.0, 2600.0, h.0.distance(c))).fold(0.0, f32::max);
            let wave = 0.5 + 0.5 * (c.x * 0.0031 + z.tone[0] * 9.0).sin() * (c.y * 0.0027 + z.tone[1] * 9.0).sin();
            let mass = self.d.below(self.t.masses());
            let kind = self.d.pick(&[(DECO, 1.5), (TWIN, 1.4), (FIN, 1.1), (ARCH, 0.8), (LANTERN, 0.8), (CASCADE, if side > 120.0 { 0.5 } else { 0.0 }), (MASSES[mass], if side > 170.0 { 2.0 } else { 0.0 })]);
            let kind = self.cousin(kind);
            let [w, h] = natural(kind);
            let u = self.d.unit();
            let tall = h * (side / w).powf(1.2) * (0.42 + 0.30 * u + 0.30 * u * u * u) * (0.62 + 0.62 * near.max(0.75 * wave));
            let dome = self.summit.map_or(0.0, |s| 1.0 - smooth(200.0, 3000.0, s.distance(c)));
            return Some((kind, (tall * (0.80 + 1.20 * dome)).clamp(210.0 + 260.0 * dome, (side * (9.0 + 3.5 * dome)).min(1350.0 + 700.0 * dome))));
        }
        if z.lone <= 0.0 || self.t.roofline.is_finite() {
            return None;
        }
        // (On the worlds that ask for many, by districts and by kilometres.)
        let most = if self.t.lone > 0.0 { let w = (c.x * 0.0021 + z.tone[0] * 9.0).sin() * (c.y * 0.0018 + z.tone[1] * 9.0).sin(); 1.0 - (self.t.lone * z.lone * (0.9 + 0.7 * z.tone[1] + 1.1 * w)).max(0.0) } else { 1.0 - 0.019 * z.lone };
        if odd <= most || side <= if self.t.lone > 0.0 { 46.0 } else { 62.0 } {
            return None;
        }
        let kind = self.d.pick(&[(ARCH, 1.0), (CASCADE, 1.4), (LANTERN, 0.8), (STRATA, 0.7), (TWIN, 0.8), (DECO, 0.6)]);
        let kind = self.cousin(kind);
        let tall = if self.d.chance(0.62) { self.d.range(130.0, 215.0) } else { self.d.range(215.0, 400.0) };
        let tall = if self.t.spire > 0.0 { let u = self.d.unit(); 125.0 + (tall - 125.0) * 0.4 + self.t.spire * u * u } else { tall };
        Some((kind, tall))
    }

    /// Squares on the four sides of what stands alone, and where to look from them.
    fn forecourts(&mut self, own: usize, way: Vec2, places: &mut Vec<Place>) {
        let Built { s, kind, .. } = self.great[own];
        for q in 0..4 {
            let out = turned(way, q);
            let wide = self.d.range(118.0, 150.0);
            let p = Square::new(s.c + out * (s.half + moat(kind) + wide * 0.5 + 8.0), wide, way);
            if self.ground.inside(p.c, wide) && self.free(&p, 0.0, Some(own)) && !self.avenues.iter().any(|a| a.meets(&p, 3.0)) && !self.blocked(p.c, wide * 0.75) {
                self.raise(p, DECK, PLAZA);
                self.low.push((p.c, 300.0));
                places.push(Place { s: p, stand: gate(&p, out), view: p.c + out * 3000.0, fine: 0.12 });
            }
        }
    }

    /// Puts a tower up near a point if there is room for it, clear of the avenues.
    fn tower(&mut self, near: Vec2, loose: f32, kind: u8, tall: f32, way: Vec2) -> Option<Square> {
        let kind = self.cousin(kind);
        let [w, h] = natural(kind);
        // (Some are stout; the widest are wide enough.)
        let girth = if MASSES.contains(&kind) || (WATCH..=ARENA).contains(&kind) { self.d.range(0.88, 1.12) } else { self.d.pick(&[(1.0, 1.0), (1.25, 0.5), (0.85, 0.4), (1.55, 0.25)]) };
        let wide = w * (tall / h).powf(0.7).clamp(0.62, 1.9) * if kind == NEEDLE { 1.0 } else { girth };
        for k in 0..14 {
            let c = near + Vec2::from_angle(self.d.unit() * 6.283) * loose * (k as f32 / 6.0) * self.d.unit().sqrt();
            let s = Square::new(c, wide, turned(way, self.d.below(4)));
            // (Thin ones rise from a square.)
            let court = matches!(kind, NEEDLE | STRATA).then(|| Square::new(c, (wide * 1.25).max(104.0), way));
            let foot = court.unwrap_or(s);
            if !self.ground.inside(c, foot.half * 1.42 + 40.0) || self.avenues.iter().any(|a| a.meets(&foot, 6.0)) || !self.free(&foot, 12.0, None) {
                continue;
            }
            if self.blocked(c, foot.half * 1.42 + 20.0) {
                continue;
            }
            // (Every quarter has its own: no tower of affairs among the homes.)
            let trade = self.trade_at(c);
            if trade != Trade::Affairs && tall > self.t.roofline {
                continue;
            }
            if !self.t.rises(trade) && !trade.alone().iter().any(|a| a.0 == kind || a.0 as usize == crate::flora_city::cousin(kind as usize)) || trade == Trade::Games && tall > 760.0 {
                continue;
            }
            if let Some(q) = court {
                self.raise(q, DECK, PLAZA);
            }
            self.raise(s, tall, kind);
            return Some(s);
        }
        None
    }

    /// A square, its roofs low all round, and what one sees from it.
    fn square(&mut self, near: Vec2, loose: f32, way: Vec2, view: Vec2, high: f32) -> Option<Place> {
        for k in 0..16 {
            let c = near + Vec2::from_angle(self.d.unit() * 6.283) * loose * (k as f32 / 8.0) * self.d.unit().sqrt();
            let s = Square::new(c, self.d.range(108.0, 142.0), way);
            if !self.ground.inside(c, s.half * 1.42 + 30.0) || self.avenues.iter().any(|a| a.meets(&s, 3.0)) || !self.free(&s, 6.0, None) || self.blocked(c, s.half * 1.5 + 10.0) {
                continue;
            }
            self.raise(s, DECK, PLAZA);
            self.low.push((c, 420.0));
            let to = (view - c).normalize_or(way);
            for _ in 0..self.d.pick(&[(0, 0.5), (1, 1.0), (2, 0.8), (3, 0.3)]) {
                self.beside(&s, to);
            }
            let fine = self.sight(&s, view, high);
            return Some(Place { s, stand: gate(&s, to), view, fine });
        }
        None
    }

    /// How fine the view of a cluster is from a square, 0 to 1; what lies between is kept low.
    fn sight(&mut self, s: &Square, view: Vec2, high: f32) -> f32 {
        let to = (view - s.c).normalize_or(s.way);
        let away = view.distance(s.c);
        // (Neither so close that one looks up at it, nor lost in the haze; nor from a corner, nor with
        // something else in the way.)
        let up = high / away;
        let out = (0..4).map(|k| turned(s.way, k).dot(to)).fold(0.0, f32::max);
        let shut = self.great.iter().any(|b| b.kind != PLAZA && { let d = b.s.c - s.c; let l = d.length(); l < away * 0.8 && b.tall > 0.45 * l && d.dot(to) > 0.86 * l });
        let fine = smooth(0.80, 0.94, out) * if shut { 0.3 } else { 1.0 } * smooth(0.16, 0.36, up) * (1.0 - smooth(0.75, 1.2, up)) * (1.0 - smooth(3200.0, 5200.0, away));
        if fine > 0.3 {
            self.sights.push((s.c, view));
        }
        fine
    }

    /// A smaller square joined to another by steps, a few metres higher or lower: their gates meet.
    /// (Not on the side one looks out of.)
    fn beside(&mut self, s: &Square, to: Vec2) {
        let side = self.d.below(4);
        let out = turned(s.way, side);
        if out.dot(to) > 0.6 {
            return;
        }
        let wide = self.d.range(58.0, 92.0);
        let (mine, own) = (self.d.below(4), GATES[side]);
        // Its axis is such that its gate `mine` looks back at the first one.
        let way = turned(-out, 4 - mine);
        let along = out.perp();
        let at = |way: Vec2, g: Vec2, w: f32| (way * g.x + way.perp() * g.y).dot(along) * w;
        // (The mesh of a square stops a little short of its box: they are drawn together to touch.)
        const SHORT: f32 = 0.967;
        let c = s.c + out * (s.half + wide * 0.5) * SHORT + along * (at(s.way, own, s.half * 2.0) - at(way, GATES[mine], wide));
        let p = Square::new(c, wide, way);
        let first = self.great.iter().position(|g| g.s.c == s.c);
        if !self.ground.inside(c, wide * 0.75) || self.avenues.iter().any(|a| a.meets(&p, 3.0)) || !self.free(&p, 2.0, first) || self.blocked(c, wide * 0.75) {
            return;
        }
        let up = self.d.pick(&[(-3.0f32, 1.0), (-4.5, 0.6), (3.0, 0.8)]);
        self.raise(p, DECK + up, PLAZA);
        self.low.push((c, 260.0));
        // The steps stand on the lower one, their head at the edge of the other.
        let (edge, wide) = (s.c + out * s.half * SHORT + along * at(s.way, own, s.half * 2.0), 11.5);
        let down = if up < 0.0 { out } else { -out };
        let seed = self.d.next() as u32;
        self.steps.push(Built { s: Square { c: edge + down * wide * 0.2, half: wide * 0.5, way: -down.perp() }, tall: up.abs(), lift: DECK + up.min(0.0), kind: STEPS, seed, zone: 0, rim: 0.0 });
    }

    /// Lays a block of the crust, broken into smaller ones where something is in its way.
    fn lay(&mut self, b: Built, within: &Lot, round: Option<usize>) {
        let mut cut = false;
        for lot in [within, &self.ground] {
            match lot.side(&b.s) {
                Side::Out => return,
                Side::Cut => cut = true,
                Side::In => {}
            }
        }
        for a in &self.avenues {
            if a.meets(&b.s, 0.0) {
                if (a.n.dot(b.s.c) - a.d).abs() + b.s.span(a.n) < a.half {
                    return;
                }
                cut = true;
            }
        }
        for (k, r) in self.rounds.iter().enumerate() {
            let (away, span) = (r.c.distance(b.s.c), b.s.half * 1.42);
            if round == Some(k) {
                // (Not over its well.)
                if r.well > 0.0 && away - b.s.span((b.s.c - r.c).normalize_or(Vec2::X)) < r.well - 1.0 {
                    return;
                }
                continue;
            }
            if away + span < r.r {
                return;
            }
            if away - span < r.r && r.c.distance(b.s.c) - b.s.span((b.s.c - r.c).normalize_or(Vec2::X)) < r.r {
                cut = true;
            }
        }
        cut |= !self.free(&b.s, 0.0, None);
        if !cut {
            let mut b = b;
            if !is_block(b.kind) && (self.low.iter().any(|(c, r)| c.distance(b.s.c) < r + b.s.half) || self.sights.iter().any(|&(p, q)| { let t = ((b.s.c - p).dot(q - p) / (q - p).length_squared()).clamp(0.0, 1.0); (p + (q - p) * t).distance(b.s.c) < b.s.half + 70.0 + 60.0 * t })) {
                (b.kind, b.tall) = (self.zones[b.zone as usize].kinds[0].0, 84.0);
            }
            for (c, r) in self.low.iter().filter(|_| is_block(b.kind)) {
                let away = (c.distance(b.s.c) - b.s.half) / r;
                if away < 1.0 {
                    b.tall = b.tall.min(80.0 + 22.0 * away.max(0.0)) * (0.90 + 0.10 * away.max(0.0));
                }
            }
            self.crust.push(b);
            return;
        }
        if b.s.half < 24.0 {
            return;
        }
        let half = b.s.half * 0.5;
        let z = self.zones[b.zone as usize];
        for k in 0..4 {
            let o = vec2(if k & 1 == 0 { -half } else { half }, if k & 2 == 0 { -half } else { half });
            let c = b.s.c + b.s.way * o.x + b.s.way.perp() * o.y;
            let kind = if self.d.chance(0.45) { b.kind } else if z.trade == Trade::Mixed { self.d.pick(&[(TERRACE, 1.0), (WORKS, 1.0), (COURT, 0.5), (VAULTS, 0.2)]) } else { self.d.pick(&z.kinds) };
            let s = Square { c, half: half - 0.8, way: turned(b.s.way, self.d.below(4)) };
            let tall = if is_block(kind) && !is_block(b.kind) { self.high(&z, kind, z.high) } else { b.tall * if is_block(kind) { 1.0 } else { 0.55 } } * self.d.range(0.62, 1.0);
            let seed = self.d.next() as u32;
            self.lay(Built { s, tall, kind, seed, ..b }, within, round);
        }
    }

    /// Gives each block of the crust its face: that of its kind or of a cousin, by the taste of its district, and
    /// never one that stands next to it already.
    fn vary(&mut self) {
        let style = self.t.style;
        let mut near: std::collections::HashMap<(i32, i32), Vec<(Vec2, u8)>> = Default::default();
        let cell = |c: Vec2| ((c.x / 256.0).floor() as i32, (c.y / 256.0).floor() as i32);
        for k in 0..self.crust.len() {
            let Built { s, kind, zone, .. } = self.crust[k];
            let kind = if kind == SLOPE2 { SLOPE } else { kind };
            if kind > VAULTS && kind != SLOPE {
                continue;
            }
            // (Two of the four are more to its taste; now and then one of another trade slips in.)
            let taste = |n: usize| if (n + zone as usize * 7 + zone as usize / 3 + kind as usize) % 4 < 2 { 1.0 } else { 0.45 };
            let mut left: Vec<(u8, f32)> = cousins(kind, style).enumerate().map(|(n, k)| (k, taste(n))).collect();
            let other = if self.zones[zone as usize].trade == Trade::Mixed { 0.11 } else { 0.015 };
            // (The furthest from its like wins below: strangers would win everywhere among the homes in steps, few as they are.)
            let strange = kind != SLOPE || self.d.chance(0.16);
            left.extend((0..=VAULTS).filter(|&o| o != kind && strange).flat_map(|k| cousins(k, style)).map(|k| (k, other)));
            let (x, y) = cell(s.c);
            let around: Vec<(Vec2, u8)> = (-1..=1).flat_map(|i| (-1..=1).map(move |j| (x + i, y + j))).filter_map(|c| near.get(&c)).flatten().copied().collect();
            // The furthest from its like among a few draws.
            let away = |kind: u8| around.iter().filter(|o| o.1 == kind).map(|o| o.0.distance(s.c)).fold(f32::MAX, f32::min);
            let mut best = (kind, -1.0);
            for _ in 0..8 {
                let one = self.d.pick(&left);
                left.retain(|l| l.0 != one);
                if away(one) > best.1 {
                    best = (one, away(one));
                }
                if left.is_empty() || best.1 > s.half * 5.5 {
                    break;
                }
            }
            self.crust[k].kind = best.0;
            if kind == SLOPE {
                // (On a narrow plot they are low: drawn out, their terraces pile up like beads.)
                self.crust[k].tall = self.crust[k].tall.min((s.half * 1.9).max(34.0));
            }
            near.entry((x, y)).or_default().push((s.c, best.0));
        }
    }

    /// The district of a piece of ground, by its number there: the same in the whole plan and in its
    /// sketch.
    fn zone(&mut self, piece: usize) -> usize {
        let t = self.t;
        let (trade, mut d) = self.lot_dice(piece);
        let d = &mut d;
        let tone = [d.range(0.0, 1.0), d.range(0.0, 1.0)];
        let what = d.pick(&[(1, t.garden), (2, 0.22), (3, (0.78 - t.garden).max(0.05))]);
        let usual = Zone { trade, least: 56.0, most: 152.0, lone: 0.0, kinds: [(COURT, 1.0); 4], high: 1.0, rough: 0.1, grain: 110.0, tone };
        let zone = match trade {
            // (The feet of the towers, and what is left between them.)
            Trade::Affairs => Zone { kinds: [(COURT, 1.0), (VAULTS, 0.35), (TERRACE, 0.30), (COURT, 0.1)], high: d.range(0.74, 0.92), rough: 0.10, grain: d.range(162.0, 200.0), lone: 0.74, ..usual },
            Trade::Homes => Zone { kinds: [(TERRACE, 1.0), (COURT, 0.42), (TERRACE, 0.3), (COURT, 0.1)], high: d.range(1.45, 1.95), rough: 0.17, grain: d.range(168.0, 214.0), least: 105.0, most: 270.0, ..usual },
            Trade::Industry => Zone { kinds: [(WORKS, 1.0), (TANKS, 1.0), (VAULTS, 0.08), (HANGARS, 0.08)], high: d.range(0.78, 0.98), rough: 0.16, grain: d.range(82.0, 124.0), most: 120.0, ..usual },
            Trade::Port => Zone { kinds: [(PADS, 1.0), (HANGARS, 0.62), (WORKS, 0.07), (TANKS, 0.07)], high: d.range(0.92, 1.05), rough: 0.05, grain: d.range(122.0, 158.0), least: 46.0, most: 96.0, ..usual },
            Trade::Seat => Zone { kinds: [(COURT, 1.0), (VAULTS, 0.22), (COURT, 0.5), if t.green { (PARK2, 0.16) } else { (TERRACE, 0.10) }], high: d.range(0.94, 1.02), rough: 0.02, grain: d.range(118.0, 146.0), most: 108.0, ..usual },
            Trade::Slopes => Zone { kinds: [(SLOPE, 1.0), (SLOPE2, 0.8), (SLOPE, 0.4), (SLOPE2, 0.4)], high: d.range(1.0, 1.26), rough: 0.15, grain: d.range(122.0, 158.0), least: 60.0, most: 130.0, ..usual },
            Trade::Gardens => Zone { kinds: [(PARK, 1.0), (PARK2, 1.0), (TERRACE, 0.17), (PARK2, 0.1)], high: d.range(0.96, 1.04), rough: 0.03, grain: d.range(112.0, 168.0), most: 118.0, ..usual },
            Trade::Games => Zone { kinds: [(VAULTS, 1.0), (COURT, 0.7), (VAULTS, 0.25), (TERRACE, 0.2)], high: d.range(0.78, 0.98), rough: 0.12, grain: d.range(104.0, 142.0), lone: 1.6, ..usual },
            Trade::Mixed => match what {
            // Terraces.
            1 => Zone { lone: 1.0, kinds: [(TERRACE, 1.0), (COURT, 0.30), (VAULTS, 0.05), (WORKS, 0.06)], high: d.range(0.80, 1.02), rough: 0.13, grain: d.range(92.0, 130.0), ..usual },
            // Monumental.
            2 => Zone { lone: 1.0, kinds: [(COURT, 1.0), (TERRACE, 0.55), (VAULTS, 0.38), (WORKS, 0.05)], high: d.range(0.96, 1.16), rough: 0.05, grain: d.range(110.0, 158.0), ..usual },
            _ => Zone { lone: 1.0, kinds: [(COURT, 0.9), (TERRACE, 0.8), (WORKS, 0.55), (VAULTS, 0.20)], high: d.range(0.84, 1.10), rough: 0.12, grain: d.range(84.0, 134.0), ..usual },
            },
        };
        let mut zone = zone;
        if t.roofline.is_finite() {
            zone.most = zone.most.min(t.roofline);
            if trade == Trade::Homes {
                (zone.high, zone.least) = (zone.high * 0.72, 70.0);
            }
        }
        self.zones.push(zone);
        self.zones.len() - 1
    }

    /// Fills a lot: rows of blocks, in superblocks of every size, along `way`.
    fn fill(&mut self, lot: &Lot, way: Vec2, zone: usize, round: Option<usize>) {
        let (x0, x1) = lot.along(way);
        let (y0, y1) = lot.along(way.perp());
        self.split(lot, way, [x0, y0, x1, y1], zone, round, 0);
    }

    fn split(&mut self, lot: &Lot, way: Vec2, [x0, y0, x1, y1]: [f32; 4], zone: usize, round: Option<usize>, depth: u32) {
        let (w, h) = (x1 - x0, y1 - y0);
        let most = [430.0, 560.0, 720.0][self.d.below(3)];
        // Wholly outside?
        let c = way * (x0 + x1) * 0.5 + way.perp() * (y0 + y1) * 0.5;
        for (n, d) in lot.edges() {
            if n.dot(c) - 0.5 * (w * way.dot(n).abs() + h * way.perp().dot(n).abs()) > d {
                return;
            }
        }
        if w.max(h) > most && depth < 12 {
            let long = w > h;
            let l = w.max(h);
            if self.cleave(lot, way, [x0, y0, x1, y1], zone, round, depth) {
                return;
            }
            let street = if l > 1500.0 { self.d.range(26.0, 34.0) } else if l > 800.0 { self.d.range(17.0, 24.0) } else { self.d.range(10.0, 16.0) };
            let at = l * self.d.range(0.36, 0.64);
            if street > 16.0 && round.is_none() {
                let p = |x: f32, y: f32| way * x + way.perp() * y;
                self.streets.push(if long { (p(x0 + at, y0), p(x0 + at, y1)) } else { (p(x0, y0 + at), p(x1, y0 + at)) });
            }
            if long {
                self.split(lot, way, [x0, y0, x0 + at - street * 0.5, y1], zone, round, depth + 1);
                self.split(lot, way, [x0 + at + street * 0.5, y0, x1, y1], zone, round, depth + 1);
            } else {
                self.split(lot, way, [x0, y0, x1, y0 + at - street * 0.5], zone, round, depth + 1);
                self.split(lot, way, [x0, y0 + at + street * 0.5, x1, y1], zone, round, depth + 1);
            }
            return;
        }
        self.superblock(lot, way, [x0, y0, x1, y1], zone, round);
    }

    /// The lots of a centre of affairs that stand on a slab: all of it but those a round place cuts into.
    fn slab_lots(&self, lots: &[Lot]) -> Vec<Lot> {
        if self.web.is_some() || !slabbed(&self.t, self.n) {
            return Vec::new();
        }
        let whole = |l: &Lot| {
            self.central(plot(&self.avenues, l.middle()))
                && l.area() > 60_000.0
                && self.rounds.iter().all(|r| l.side(&Square::new(r.c, r.r * 2.0, Vec2::X)) == Side::Out)
        };
        lots.iter().filter(|l| whole(l)).cloned().collect()
    }

    /// Clears a lot for its slab, before its towers: the slab is all one square, those of the city go. (Their number
    /// in the cells stays: they are only set out of the way.)
    fn clear(&mut self, lot: &Lot) {
        for b in self.great.iter_mut().filter(|b| b.kind == PLAZA && lot.inside(b.s.c, 0.0)) {
            b.s = Square { c: Vec2::splat(1e6), half: 0.0, way: Vec2::X };
        }
        self.low.retain(|(c, _)| !lot.inside(*c, 0.0));
        self.steps.retain(|b| !lot.inside(b.s.c, 0.0));
    }

    /// Lays the slab of a lot whose towers stand, the crust from `first` on: its blocks go, a floor takes their place from
    /// edge to edge, level with the deck; a walk along the void; a podium with doors round the foot of each tower; and in
    /// what is left monuments far apart, shops, places to sit. `lots`: all that have one (footbridges go from each to the
    /// next, over the avenues); `stands`: where people land, kept clear.
    fn slab(&mut self, lot: &Lot, lots: &[Lot], first: usize, zone: usize, stands: &[Vec2]) {
        const TILE_WIDE: f32 = 80.0;
        const WALK: f32 = 40.0;
        let zone = zone as u16;
        let d = &mut dice(&self.t, self.n, 20_000 + plot(&self.avenues, lot.middle()) as u64);
        let own = self.crust.split_off(first);
        self.crust.extend(own.into_iter().filter(|b| !is_block(b.kind) && b.kind != PLAZA && b.s.half > 26.0 && stands.iter().all(|p| b.s.away(*p) > 45.0)));
        // (Round a landmark the void stays, with a walk of its own along it.)
        let moats: Vec<Square> = self.great.iter().filter(|b| matches!(b.kind, STARPORT | SHELL | ASSEMBLY | NAVE | PALACE | ARENA)).map(|b| Square { half: b.s.half + 12.0, ..b.s }).filter(|s| lot.side(s) != Side::Out).collect();
        let towers: Vec<Square> = self.great.iter().filter(|b| !moats.iter().any(|m| m.c == b.s.c)).chain(&self.crust[first..]).map(|b| b.s).filter(|s| s.half > 0.0 && lot.side(s) != Side::Out).collect();

        // Where footbridges land on each edge, the middle of the avenue between; laid from one side alone.
        let edges: Vec<(Vec2, Vec2)> = (0..lot.corners.len()).map(|k| (lot.corners[k], lot.corners[(k + 1) % lot.corners.len()])).collect();
        let mut mouths: Vec<Square> = Vec::new();
        for (e, &(a, b)) in edges.iter().enumerate() {
            let (long, way) = (a.distance(b), (b - a).normalize_or(Vec2::X));
            let out = -way.perp();
            if long < 60.0 {
                continue;
            }
            let across = self.avenues.iter().find(|v| v.n.dot(out).abs() > 0.9999 && ((v.n.dot(a) - v.d).abs() - v.half).abs() < 0.5).map(|v| 2.0 * v.half);
            let mut stops: Vec<(f32, f32)> = Vec::new();
            if let Some(gap) = across {
                // (Both sides must find the same places: they go by the line of the avenue, not by the corner of a lot.)
                let line = if way.x + way.y > 0.0 { way } else { -way };
                let wide = gap + 6.0;
                let (lo, hi) = (line.dot(a).min(line.dot(b)), line.dot(a).max(line.dot(b)));
                for k in (lo / 230.0).ceil() as i32..=(hi / 230.0).floor() as i32 {
                    let at = k as f32 * 230.0;
                    let p = a + line * (at - line.dot(a));
                    if at - lo < 50.0 || hi - at < 50.0 || !lots.iter().any(|l| l.inside(p + out * (gap + 25.0), 20.0)) || moats.iter().any(|m| m.meets(&Square::new(p + out * gap * 0.5, gap + 90.0, way), 0.0)) {
                        continue;
                    }
                    stops.push((p.distance(a), wide * 0.27));
                    mouths.push(Square::new(p - out * 20.0, 40.0, way));
                    if out.x + out.y > 0.0 {
                        self.wares.push(Built { s: Square::new(p + out * gap * 0.5, wide, out), tall: natural(FOOTBRIDGE)[1], lift: DECK - 6.0, kind: FOOTBRIDGE, seed: d.next() as u32, zone, rim: 0.0 });
                    }
                }
            }
            // The walk along it, open where they land. (Those of two edges meet at a corner, one a little higher.)
            stops.sort_by(|x, y| x.0.total_cmp(&y.0));
            stops.push((long, 0.0));
            let high = DECK + 0.2 + 0.1 * (e % 5) as f32;
            let mut from = 0.0;
            for (at, open) in stops {
                let room = at - open * 0.5 - from;
                let n = (room / WALK).round().max(1.0);
                let wide = room / n;
                for k in 0..n as usize {
                    let s = Square { c: a + way * (from + wide * (k as f32 + 0.5)) - out * wide * 0.5, half: wide * 0.5, way: -out.perp() };
                    // (Over a sharp corner it would stand out into the void.)
                    if wide > 6.0 && !moats.iter().any(|m| m.meets(&s, 0.0)) && lot.edges().all(|(n, q)| n.dot(s.c) + s.span(n) < q + 0.6) {
                        self.crust.push(Built { s, tall: high, lift: 0.0, kind: QUAY, seed: d.next() as u32, zone, rim: 0.0 });
                    }
                }
                if open > 0.0 {
                    self.crust.push(Built { s: Square { c: a + way * at - out * WALK * 0.5, half: WALK * 0.5, way }, tall: DECK + 0.1, lift: 0.0, kind: TILE_SMALL, seed: d.next() as u32, zone, rim: 0.0 });
                }
                from = at + open * 0.5;
            }
        }

        for m in &moats {
            let n = (m.half * 2.0 / WALK).round() as usize + 1;
            let wide = m.half * 2.0 / (n - 1) as f32;
            for q in 0..4 {
                // (Each side goes on past its corner, a hair higher than the next.)
                let out = turned(m.way, q);
                for k in 0..n {
                    let s = Square { c: m.c + out * (m.half + wide * 0.5) + out.perp() * (wide * (k as f32 + 0.5) - m.half), half: wide * 0.5, way: out.perp() };
                    if lot.side(&s) == Side::In {
                        self.crust.push(Built { s, tall: DECK + 0.7 + 0.1 * (q % 2) as f32, lift: 0.0, kind: QUAY, seed: d.next() as u32, zone, rim: 0.0 });
                    }
                }
            }
        }

        // The podiums: as wide as the next one leaves room for.
        let mut feet: Vec<Square> = Vec::new();
        let podiums = self.wares.len();
        for (k, s) in towers.iter().enumerate() {
            let wider = |by: f32| Square { half: s.half + by, ..*s };
            let fits = |by: &f32| lot.side(&wider(by + 2.0)) == Side::In && towers.iter().enumerate().all(|(o, t)| o == k || !t.meets(&wider(*by), 3.0)) && feet.iter().chain(&mouths).all(|f| !f.meets(&wider(*by), 2.0));
            let Some(by) = [s.half * 0.24, 11.0, 7.0].into_iter().map(|b| b.clamp(7.0, 22.0)).find(|b| fits(b)) else {
                feet.push(*s);
                continue;
            };
            let foot = wider(by);
            let kind = PODIUMS[usize::from(foot.half > 68.0)];
            self.wares.push(Built { s: Square { way: turned(s.way, d.below(4)), ..foot }, tall: natural(kind)[1] * d.range(0.9, 1.1), lift: DECK, kind, seed: d.next() as u32, zone, rim: 0.0 });
            feet.push(foot);
        }

        // The middles of the great tiles, square to the avenues.
        let ((x0, x1), (y0, y1)) = (lot.along(Vec2::X), lot.along(Vec2::Y));
        let mut cells: Vec<Vec2> = Vec::new();
        for j in 0..((y1 - y0) / TILE_WIDE).ceil() as i32 {
            for i in 0..((x1 - x0) / TILE_WIDE).ceil() as i32 {
                cells.push(vec2(x0, y0) + (vec2(i as f32, j as f32) + 0.5) * TILE_WIDE);
            }
        }
        // Some of it two or three metres higher or lower.
        let still: Vec<Square> = mouths.iter().copied().chain(moats.iter().map(|m| Square { half: m.half + WALK + 1.0, ..*m })).chain(stands.iter().map(|p| Square::new(*p, 60.0, Vec2::X))).collect();
        let levels = self.levels(lot, vec2(x0, y0), &feet, &still);
        for b in &mut self.wares[podiums..] {
            b.lift += up_at(&levels, b.s.c);
        }
        let steps = self.edges_of(&levels, zone);

        // What is set on them.
        let mut taken: Vec<(Square, u8)> = Vec::new();
        let free = |s: &Square, taken: &[(Square, u8)]| {
            lot.side(&Square { half: s.half + 9.0, ..*s }) == Side::In
                && feet.iter().chain(&mouths).all(|f| !f.meets(s, 7.0))
                && moats.iter().all(|m| !m.meets(s, 12.0))
                && stands.iter().all(|p| s.away(*p) > 24.0)
                && taken.iter().all(|t| !t.0.meets(s, 6.0))
                && steps.iter().all(|t| !t.meets(s, 0.9))
        };
        let mut order: Vec<Vec2> = cells.iter().flat_map(|c| [*c, *c + TILE_WIDE * 0.5]).collect();
        for k in (1..order.len()).rev() {
            order.swap(k, d.below(k + 1));
        }
        let turn = d.below(MONUMENTS.len());
        let mut many = 0;
        for c in order {
            let kind = MONUMENTS[(turn + many) % MONUMENTS.len()];
            let size = d.range(0.95, 1.25);
            let s = Square::new(c, natural(kind)[0] * size, turned(Vec2::X, d.below(4)));
            if taken.iter().all(|t| t.0.c.distance(c) > 340.0) && free(&s, &taken) {
                taken.push((s, kind));
                many += 1;
            }
        }
        // Here and there a basin, or steps down, in the floor itself: a tile of it, nothing on it.
        for &c in &cells {
            let s = Square::new(c, TILE_WIDE, turned(Vec2::X, d.below(4)));
            if d.chance(0.16) && free(&s, &taken) {
                taken.push((s, TILE_LOW));
            }
        }
        // Then shops wherever a street of them fits, and in what they leave places to sit, coffee, ways down.
        let mut spots: Vec<Vec2> = cells.iter().flat_map(|c| (0..4).map(|k| *c + vec2((k & 1) as f32, (k >> 1) as f32) * 40.0)).collect();
        for k in (1..spots.len()).rev() {
            spots.swap(k, d.below(k + 1));
        }
        for &c in &spots {
            let kind = SHOPS[d.below(SHOPS.len())];
            let s = Square::new(c, natural(kind)[0], turned(Vec2::X, d.below(4)));
            if d.chance(0.8) && free(&s, &taken) {
                taken.push((s, kind));
            }
        }
        for &c in &spots {
            for k in 0..4 {
                let c = c + vec2((k & 1) as f32, (k >> 1) as f32) * 20.0;
                let kind = d.pick(&[(BENCH, 0.62), (KIOSK, 0.30), (STATION, 0.05), (0, 0.03)]);
                let way = turned(Vec2::X, d.below(4));
                if kind > 0 && free(&Square::new(c, natural(kind)[0], way), &taken) {
                    taken.push((Square::new(c, natural(kind)[0], way), kind));
                }
            }
        }

        // The floor itself: small tiles where the edge cuts the great ones, the walk covers what these leave.
        for c in cells {
            let low = taken.iter().find(|t| t.1 == TILE_LOW && t.0.c == c);
            let whole = Square::new(c, TILE_WIDE + 0.04, low.map_or(turned(Vec2::X, d.below(4)), |t| t.0.way));
            let kind = if low.is_some() { TILE_LOW } else { TILE };
            let mut rest = vec![(whole, kind)];
            // (Split by whole metres: places are told to a decimetre, a hair more would open a joint now and then.)
            while let Some((s, kind)) = rest.pop() {
                let side = lot.side(&s);
                let up = up_at(&levels, s.c + 1.0);
                match if side == Side::In && (moats.iter().any(|m| m.meets(&s, 0.0)) || !levels.iter().all(|l| l.clear_of(&s, -0.1))) { Side::Cut } else { side } {
                    Side::In => self.crust.push(Built { s, tall: DECK + up, lift: 0.0, kind, seed: d.next() as u32, zone, rim: 0.0 }),
                    Side::Cut if s.half > 15.0 => rest.extend((0..4).map(|k| (Square { c: s.c + vec2(if k & 1 == 0 { -1.0 } else { 1.0 }, if k & 2 == 0 { -1.0 } else { 1.0 }) * (s.half * 0.5).round(), half: s.half * 0.5, way: s.way }, TILE_SMALL))),
                    _ => {}
                }
            }
        }
        // (Each of a steel of its own.)
        let own_seed = |c: Vec2| Dice(((c.x as i64 as u64) << 32) ^ c.y as i64 as u64).next() as u32;
        self.wares.extend(taken.into_iter().filter(|t| t.1 != TILE_LOW).map(|(s, kind)| Built { s, tall: natural(kind)[1] * s.half * 2.0 / natural(kind)[0], lift: DECK + up_at(&levels, s.c), kind, seed: own_seed(s.c), zone, rim: 0.0 }));
    }

    /// The parts of a lot's slab that lie higher or lower, on lines `UNIT` apart from `from` on. None cuts the foot of a tower, nor
    /// comes near what must stay level with the deck (`still`: footbridges, moats, where people land) or the walk along the void.
    fn levels(&self, lot: &Lot, from: Vec2, feet: &[Square], still: &[Square]) -> Vec<Level> {
        // (Dice of its own: the towers and the podiums stay as they were.)
        let d = &mut dice(&self.t, self.n, 30_000 + plot(&self.avenues, lot.middle()) as u64);
        let ((x0, x1), (y0, y1)) = (lot.along(Vec2::X), lot.along(Vec2::Y));
        let (nx, ny) = (((x1 - x0) / UNIT) as usize, ((y1 - y0) / UNIT) as usize);
        let mut out: Vec<Level> = Vec::new();
        let mut left = lot.area() * UNEVEN;
        // The great ones first, then small ones in what they leave.
        for (long, deep, tries) in [(8, 6, 60), (6, 5, 80), (6, 4, 80), (5, 3, 100), (4, 3, 100), (4, 2, 100), (3, 2, 100), (2, 2, 60)] {
            for _ in 0..tries {
                let (w, h) = if d.chance(0.5) { (long, deep) } else { (deep, long) };
                let at = vec2(d.below(nx.max(1)) as f32, d.below(ny.max(1)) as f32) * UNIT;
                let size = vec2(w as f32, h as f32) * UNIT;
                let up = d.pick(&[(2.0, 1.0), (2.4, 1.0), (2.8, 1.0)]) * if d.chance(0.5) { 1.0 } else { -1.0 };
                let l = Level { lo: from + at, hi: from + at + size, up };
                let whole = [l.lo, l.hi, vec2(l.lo.x, l.hi.y), vec2(l.hi.x, l.lo.y)].iter().all(|p| lot.inside(*p, 52.0));
                // (Room for a stair and to go round it.)
                let apart = |o: &Level| (o.lo - 30.0).cmpge(l.hi).any() || (o.hi + 30.0).cmple(l.lo).any();
                if size.x * size.y <= left && whole && out.iter().all(apart) && feet.iter().all(|f| l.clear_of(f, 10.0)) && still.iter().all(|s| l.clear_of(s, 10.0) && !l.holds(s, 0.0)) {
                    left -= size.x * size.y;
                    out.push(l);
                }
            }
        }
        out
    }

    /// Closes them: on each side a stair at least, else walls and seats. Gives what must stay free before and on these.
    fn edges_of(&mut self, levels: &[Level], zone: u16) -> Vec<Square> {
        let mut out = Vec::new();
        for l in levels {
            let d = &mut Dice(((l.lo.x as i64 as u64) << 32) ^ l.lo.y as i64 as u64);
            let (mid, half) = ((l.lo + l.hi) * 0.5, (l.hi - l.lo) * 0.5);
            for q in 0..4 {
                let side = turned(Vec2::X, q);
                let along = side.perp();
                let (reach, n) = (half.dot(side.abs()), (half.dot(along.abs()) * 2.0 / UNIT).round() as usize);
                // (One looks down on a sunk place from its seats.)
                let (low, seats) = if l.up > 0.0 { (side, 0.12) } else { (-side, 0.40) };
                let stair = d.below(n);
                for k in 0..n {
                    let c = mid + side * reach + along * UNIT * (k as f32 + 0.5 - n as f32 * 0.5);
                    let kind = if k == stair || d.chance(0.12) { LEVEL_STAIR } else if d.chance(seats) { LEVEL_SEATS } else { LEVEL_WALL };
                    let s = Square::new(c, UNIT, -low.perp());
                    self.wares.push(Built { s, tall: natural(kind)[1] * l.up.abs() / 2.4, lift: DECK + l.up.min(0.0), kind, seed: d.next() as u32, zone, rim: 0.0 });
                    // (A stair goes out seven metres; one gets to it.)
                    let wide = if kind == LEVEL_WALL { UNIT / 8.0 } else { UNIT / 2.0 };
                    let m = (UNIT / wide) as usize;
                    out.extend((0..m).map(|j| Square::new(c + along * wide * (j as f32 + 0.5 - m as f32 * 0.5) + low * (wide * 0.5 - 3.0), wide, side)));
                }
            }
        }
        out
    }

    /// Opens a great cleft in the middle of a large piece of ground, now and then.
    fn cleave(&mut self, lot: &Lot, way: Vec2, [x0, y0, x1, y1]: [f32; 4], zone: usize, round: Option<usize>, depth: u32) -> bool {
        let (w, h) = (x1 - x0, y1 - y0);
        if self.clefts.len() >= 3 || w.min(h) < 620.0 || !self.d.chance(0.10) {
            return false;
        }
        let long = w > h;
        let half = vec2((w.max(h) * self.d.range(0.30, 0.40)).min(900.0), (w.min(h) * self.d.range(0.13, 0.22)).clamp(95.0, 190.0));
        let c = (vec2(x0, y0) + vec2(x1, y1)) * 0.5 + vec2(self.d.range(-0.04, 0.04) * w, self.d.range(-0.08, 0.08) * h);
        let r = if long { half } else { vec2(half.y, half.x) };
        let p = |x: f32, y: f32| way * x + way.perp() * y;
        let middle = p(c.x, c.y);
        // Whole, and nothing over it.
        let n = (half.x / half.y).ceil() as i32;
        let along = if long { way } else { way.perp() };
        let clear = (-n..=n).all(|k| {
            let s = Square::new(middle + along * k as f32 * half.x / n as f32, half.y * 2.4, way);
            lot.side(&s) == Side::In && self.ground.side(&s) == Side::In && self.free(&s, 0.0, None) && self.rounds.iter().all(|r| r.c.distance(s.c) > r.r + s.half * 1.5)
        });
        if !clear {
            return false;
        }
        self.clefts.push(Cleft { c: middle, way: along, half });
        for part in [[x0, y0, c.x - r.x, y1], [c.x + r.x, y0, x1, y1], [c.x - r.x, y0, c.x + r.x, c.y - r.y], [c.x - r.x, c.y + r.y, c.x + r.x, y1]] {
            self.split(lot, way, part, zone, round, depth + 1);
        }
        true
    }

    fn superblock(&mut self, lot: &Lot, way: Vec2, [x0, y0, x1, y1]: [f32; 4], zone: usize, round: Option<usize>) {
        let z = self.zones[zone];
        let (w, h) = (x1 - x0, y1 - y0);
        if w.min(h) < 26.0 {
            return;
        }
        // Rows along its long side, mostly.
        let turn = (h > w) != self.d.chance(0.22);
        let (long, deep) = if turn { (h, w) } else { (w, h) };
        // One kind leads, two others break it.
        let main = self.d.pick(&z.kinds);
        let other = |d: &mut Dice, not: u8| (0..8).map(|_| d.pick(&z.kinds.map(|(k, w)| (k, w.max(0.05).sqrt())))).find(|&k| k != not).unwrap_or((not + 1) % 4);
        let second = other(&mut self.d, main);
        // (The vaults are what one knows again first: seldom the third.)
        let mixed = z.trade == Trade::Mixed;
        let third = if mixed { [COURT, TERRACE, WORKS, VAULTS].into_iter().find(|&k| k != main && k != second).unwrap_or(second) } else { z.kinds[0].0 };
        // (As even as its district is.)
        let base = z.high * (1.0 + (self.d.pick(&[(1.0, 1.0), (0.86, 0.5), (0.74, 0.3), (1.14, 0.5), (1.30, 0.22)]) * self.d.range(0.95, 1.05) - 1.0) * (z.rough * 10.0).min(1.0));
        let quarter = self.d.below(4);
        let fused = self.d.chance(0.55);
        let grain = z.grain * self.d.pick(&[(1.0, 1.0), (0.72, 0.35), (1.3, 0.35)]);
        let rows = (deep / grain).round().max(1.0) as usize;
        let mut sides: Vec<f32> = (0..rows).map(|_| self.d.range(0.72, 1.28) * self.d.pick(&[(1.0, 2.0), (0.58, 1.0), (1.75, 0.55)])).collect();
        let sum: f32 = sides.iter().sum();
        // Whole numbers of blocks to a row, and all rows within the superblock.
        let lane = if fused { 0.0 } else { 7.0 };
        let room = deep - lane * (rows - 1) as f32;
        let mut count: Vec<f32> = sides.iter().map(|s| (long / (s / sum * room)).round().max(1.0)).collect();
        loop {
            sides = count.iter().map(|n| long / n).collect();
            if sides.iter().sum::<f32>() <= room + 0.01 || sides.iter().all(|&s| s < 20.0) {
                break;
            }
            let k = (0..rows).max_by(|&a, &b| sides[a].total_cmp(&sides[b])).expect("rows");
            count[k] += 1.0;
        }
        let gap = (deep - sides.iter().sum::<f32>()) / rows.max(2).saturating_sub(1) as f32;
        let mut at = if rows == 1 { (deep - sides[0]) * 0.5 } else { 0.0 };
        let mut before: Vec<(f32, u8)> = Vec::new();
        for (side, n) in sides.iter().zip(&count) {
            let row_high = self.d.range(1.0 - z.rough, 1.0 + z.rough);
            let mut row: Vec<(f32, u8)> = Vec::new();
            for k in 0..*n as usize {
                let (u, v) = ((k as f32 + 0.5) * side, at + side * 0.5);
                let p = if turn { vec2(x0 + v, y0 + u) } else { vec2(x0 + u, y0 + v) };
                let c = way * p.x + way.perp() * p.y;
                // Never three alike side by side.
                let mut kind = self.d.pick(&[(main, 0.56), (second, 0.26), (third, 0.18)]);
                let alike = |kind: u8| row.last().is_some_and(|r| r.1 == kind) as u32 + before.iter().any(|b| (b.0 - u).abs() < side * 0.6 && b.1 == kind) as u32 * 2 + (row.len() > 1 && row[row.len() - 2].1 == kind) as u32;
                if alike(kind) > if mixed { 1 } else { 3 } {
                    kind = [main, second, third].into_iter().min_by_key(|&k| alike(k)).expect("three");
                }
                row.push((u, kind));
                // Here and there a shaft of light, or a lone tower out of the crust.
                let odd = self.d.unit();
                if odd < 0.030 && *side < 150.0 {
                    continue;
                }
                if let Some((kind, tall)) = self.spire(&z, c, *side, odd) {
                    let s = Square { c, half: side * 0.5 * if z.trade == Trade::Affairs { AIRY } else { 1.0 } - 3.0, way: turned(way, self.d.below(4)) };
                    let seed = self.d.next() as u32;
                    self.lay(Built { s, tall, lift: 0.0, kind, seed, zone: zone as u16, rim: 0.0 }, lot, round);
                    continue;
                }
                let slit = if fused && !self.d.chance(0.12) { 0.12 } else { self.d.range(3.0, 7.0) };
                let step = self.d.pick(&[(0.0, 2.2), (-0.10, 1.0), (0.10, 1.0), (-0.30, 0.45), (0.28, 0.45), (0.50, 0.14)]);
                let tall = self.high(&z, kind, base * row_high * (1.0 + step * z.rough * 8.0_f32.min(0.9 / z.rough) * if mixed { 0.8 } else { 0.8 * (z.rough * 8.0).min(1.0) }));
                let turns = quarter + usize::from(self.d.chance(0.5)) * self.d.below(4);
                let s = Square { c, half: side * 0.5 - slit * 0.5, way: turned(way, turns) };
                let seed = self.d.next() as u32;
                self.lay(Built { s, tall, lift: 0.0, kind, seed, zone: zone as u16, rim: 0.0 }, lot, round);
            }
            at += side + gap;
            before = row;
        }
    }

    /// Rows of blocks bent round a point, from r0 to r1 and from one angle to another.
    #[allow(clippy::too_many_arguments)]
    fn bend(&mut self, lot: &Lot, c: Vec2, r0: f32, r1: f32, a0: f32, a1: f32, zone: usize, round: Option<usize>) {
        let z = self.zones[zone];
        let mut r = r0;
        let mut k = 0;
        while r < r1 - 45.0 {
            let mut deep = z.grain * self.d.range(0.72, 1.28);
            if r1 - (r + deep) < 50.0 {
                deep = (r1 - r).min(150.0);
            }
            let kind = self.d.pick(&z.kinds);
            let mut last = [9u8; 2];
            let high = z.high * self.d.range(1.0 - z.rough, 1.0 + z.rough);
            // Cut by lanes into runs, wider ones further out.
            let runs = ((a1 - a0) * r / 520.0).round().max(1.0);
            let quarter = self.d.below(4);
            for q in 0..runs as usize {
                let lane = 11.0 / r;
                let (b0, b1) = (a0 + (a1 - a0) * q as f32 / runs + lane * 0.5, a0 + (a1 - a0) * (q + 1) as f32 / runs - lane * 0.5);
                // (They touch by their inner corners.)
                let pitch = 2.0 * (deep * 0.5 / r).atan();
                let n = ((b1 - b0) / pitch).floor();
                if n < 1.0 {
                    continue;
                }
                let pitch = (b1 - b0) / n;
                for i in 0..n as usize {
                    let a = b0 + pitch * (i as f32 + 0.5);
                    let out = Vec2::from_angle(a);
                    let mut kind = if self.d.chance(0.6) { kind } else { self.d.pick(&z.kinds) };
                    if last == [kind; 2] && z.trade == Trade::Mixed {
                        kind = (kind + 1 + self.d.below(2) as u8) % 3;
                    }
                    last = [last[1], kind];
                    if self.d.chance(0.025) {
                        continue;
                    }
                    let turns = if z.trade == Trade::Mixed { quarter } else { self.d.below(4) };
                    let mut s = Square { c: c + out * (r + deep * 0.5), half: deep * 0.5 - 0.1, way: turned(out, turns) };
                    let step = 1.0 + (self.d.pick(&[(1.0, 2.2), (0.92, 1.0), (1.08, 1.0), (0.76, 0.4), (1.24, 0.4), (1.40, 0.12)]) - 1.0) * (z.rough * 10.0).min(1.0);
                    let mut tall = self.high(&z, kind, high * step);
                    let odd = if z.trade == Trade::Affairs { self.d.unit() } else { 0.0 };
                    if let Some(one) = self.spire(&z, s.c, deep, odd) {
                        (kind, tall) = one;
                        s.half = s.half * if z.trade == Trade::Affairs { AIRY } else { 1.0 } - 3.0;
                    }
                    let seed = self.d.next() as u32;
                    self.lay(Built { s, tall, lift: 0.0, kind, seed, zone: zone as u16, rim: 0.0 }, lot, round);
                }
            }
            k += 1;
            // (Their outer corners stand out of the ring.)
            r += deep + deep * deep / (8.0 * (r + deep)) + if k % 3 == 0 { self.d.range(18.0, 28.0) } else { self.d.range(5.0, 12.0) };
        }
    }

    /// A cluster: a great tower, others lower and lower round it, all of a few families.
    fn cluster(&mut self, c: Vec2, size: usize, high: f32, way: Vec2) -> Option<(Vec2, f32)> {
        const FAMILIES: [(u8, [(u8, f32); 4]); 7] = [
            (DECO, [(DECO, 3.0), (TWIN, 1.6), (ARCH, 1.2), (NEEDLE, 0.5)]),
            (FIN, [(FIN, 3.0), (NEEDLE, 1.0), (TWIN, 1.2), (ARCH, 0.7)]),
            (TWIN, [(TWIN, 3.0), (LANTERN, 1.7), (STRATA, 0.9), (CASCADE, 0.6)]),
            (DECO, [(CASCADE, 2.6), (DECO, 1.4), (ARCH, 1.2), (LANTERN, 0.6)]),
            (LANTERN, [(LANTERN, 2.0), (STRATA, 1.4), (FIN, 1.4), (TWIN, 0.8)]),
            (FIN, [(ARCH, 2.6), (FIN, 2.0), (CASCADE, 1.0), (DECO, 0.5)]),
            (DECO, [(FIN, 2.0), (DECO, 2.0), (NEEDLE, 0.8), (STRATA, 0.5)]),
        ];
        let (first, family) = FAMILIES[self.d.below(FAMILIES.len())];
        let first = if high > 1000.0 && first == LANTERN { FIN } else { first };
        let main = self.tower(c, 260.0, first, high, way)?;
        let turn = self.d.unit() * 6.283;
        // At its foot, now and then, whole quarters piled up: as wide as three or four blocks.
        for _ in 0..self.d.pick(&[(0, 0.8), (1, 1.0), (2, if high > 1000.0 { 0.8 } else { 0.2 })]) {
            let a = turn + self.d.range(-2.2, 2.2);
            let tall = (high * self.d.range(0.34, 0.62)).clamp(300.0, 1250.0);
            let kind = MASSES[self.d.below(self.t.masses())];
            let far = main.half * 1.42 + self.d.range(260.0, 420.0);
            self.tower(main.c + Vec2::from_angle(a) * far, 170.0, kind, tall, way);
        }
        for k in 0..size {
            // Mostly drawn out one way: a cluster has a front.
            let far = main.half * 1.3 + 95.0 + 190.0 * (k as f32).sqrt() * self.d.range(0.6, 1.3);
            let a = turn + self.d.range(-1.0, 1.0) * self.d.range(0.4, 1.0) * 1.9 + if self.d.chance(0.35) { 3.1416 } else { 0.0 };
            let kind = self.d.pick(&family);
            let share = self.d.range(0.26, 0.74) * (1.0 - 0.5 * (k as f32 / size.max(1) as f32)) * if k == 0 { 1.2 } else { 1.0 };
            let tall = (high * share).clamp(reach(kind)[0], reach(kind)[1]) * self.d.range(0.92, 1.08);
            self.tower(main.c + Vec2::from_angle(a) * far, 120.0, kind, tall, way);
        }
        Some((main.c, high))
    }

    /// A skylane: a stream of flying cars along a line, bent if `curve` is not 0; `lift` over the floor.
    fn lane(&mut self, from: Vec2, way: Vec2, long: f32, curve: f32, lift: f32, whole: bool) {
        self.slide(from, way, long, curve, lift, 0.0, whole);
    }

    /// The same, going down (or up) by `fall` a metre.
    #[allow(clippy::too_many_arguments)]
    fn slide(&mut self, from: Vec2, way: Vec2, long: f32, curve: f32, lift: f32, fall: f32, whole: bool) {
        let space = self.d.range(25.0, 42.0);
        let pace = self.d.range(38.0, 64.0) / space;
        let (count, space) = if whole { let n = (long / space).round(); (n as u32, long / n) } else { (0, space) };
        let places = (long / space).floor() as usize;
        for first in (0..places.max(1)).step_by(TOGETHER) {
            let n = TOGETHER.min(places - first);
            let at = |s: f32| from + if curve == 0.0 { way * s } else { way * ((curve * s).sin() / curve) + way.perp() * ((1.0 - (curve * s).cos()) / curve) };
            let (a, b) = (first as f32 * space, (first + n) as f32 * space);
            let c = (at(a) + at(b)) * 0.5;
            self.lanes.push(Batch {
                at: [c.x, c.y, ((b - a) * 0.5).min(if curve == 0.0 { f32::MAX } else { 2.0 / curve.abs() }) + 60.0, lift.abs().max((lift + fall * long).abs()) + 30.0],
                what: [first as u32, count, 1, (if lift < 0.0 && fall == 0.0 { 4_000 } else { 9_000 }) / 2 | (((fall * 8192.0) as i32) << 16) as u32],
                tone: [from.x, from.y, if whole { 0.0 } else { long }, lift],
                lane: [way.to_angle(), curve, pace, space],
            });
        }
    }

    /// The streams over an avenue, kept clear of all that stands in the way.
    fn streams(&mut self, a: Avenue) {
        if let Some((from, to)) = self.ground.chord(a.n * a.d, a.n.perp()) {
            self.streams_from(a, from, to, &[(1.0, 9.0), (-1.0, 9.0), (1.0, 19.0), (-1.0, 19.0)]);
        }
    }
    /// The same from one place of it to another, on those of its lines: which way each goes, how far from the middle.
    fn streams_from(&mut self, a: Avenue, from: f32, to: f32, lines: &[(f32, f32)]) {
        let (p, way) = (a.n * a.d, a.n.perp());
        let grand = a.half > 38.0;
        // (Avenues that cross have levels of their own.)
        const LEVELS: [[f32; 4]; 3] = [[36.0, 138.0, 285.0, 560.0], [52.0, 176.0, 350.0, 660.0], [44.0, 212.0, 430.0, 720.0]];
        for (k, &lift) in LEVELS[a.family % 3].iter().chain(&BELOW[a.family % 3]).enumerate() {
            if !self.d.chance([0.55, 0.95, 0.75, 0.40, 0.9, 0.8, 0.6, 0.45][k] * if grand || k > 3 { 1.0 } else { 0.72 }) {
                continue;
            }
            for &(sign, off) in lines {
                if off > 10.0 && !(grand && self.d.chance(0.6)) {
                    continue;
                }
                let line = p + a.n * off * sign;
                self.stream(line, way, from, to, lift, sign, 900.0);
            }
        }
    }

    /// One of them, from one to another place of a line, in as many pieces as what stands there leaves.
    #[allow(clippy::too_many_arguments)]
    fn stream(&mut self, line: Vec2, way: Vec2, from: f32, to: f32, lift: f32, sign: f32, least: f32) {
        let n = way.perp();
        let mut shut: Vec<(f32, f32)> = self.great.iter().filter(|b| b.tall + 25.0 > lift && n.dot(b.s.c - line).abs() < b.s.span(n) + 14.0).map(|b| {
            let at = way.dot(b.s.c - line);
            (at - b.s.span(way) - 60.0, at + b.s.span(way) + 60.0)
        }).collect();
        shut.push((to, to));
        shut.sort_by(|x, y| x.0.total_cmp(&y.0));
        let mut at = from;
        for (x, y) in shut {
            let x = x.min(to);
            if x - at > least {
                let long = x - at;
                if sign > 0.0 { self.lane(line + way * at, way, long, 0.0, lift, false) } else { self.lane(line + way * x, -way, long, 0.0, lift, false) }
            }
            at = at.max(y);
        }
    }

    /// Streams along the lesser streets, most of them far down, and in the wells.
    fn depths(&mut self) {
        for (a, b) in std::mem::take(&mut self.streets) {
            let long = a.distance(b);
            let way = (b - a) / long.max(1.0);
            let Some((x, y)) = self.ground.chord(a, way) else { continue };
            let (from, to) = (x.max(0.0) + 40.0, y.min(long) - 40.0);
            for (k, &lift) in STREETS.iter().enumerate() {
                if self.d.chance([0.10, 0.34, 0.26, 0.18][k]) {
                    let sign = if self.d.chance(0.5) { 1.0 } else { -1.0 };
                    self.stream(a, way, from, to, lift, sign, 420.0);
                }
            }
        }
        for c in self.clefts.clone() {
            for lift in [30.0f32, -70.0, -190.0, -330.0, -600.0, -1050.0] {
                for off in [-0.62f32, -0.2, 0.25, 0.66] {
                    if self.d.chance(0.55) {
                        let line = c.c + c.way.perp() * c.half.y * off;
                        let way = if off < 0.0 { c.way } else { -c.way };
                        let lift = lift * self.d.range(0.85, 1.15);
                        self.lane(line - way * (c.half.x - 12.0), way, 2.0 * c.half.x - 24.0, 0.0, lift, false);
                    }
                }
            }
        }
        for r in self.rounds.clone().into_iter().filter(|r| r.well > 0.0) {
            // Down on one side and up on the other, round and round; and rings that hang there.
            for (share, sign) in [(0.60f32, 1.0f32), (0.78, -1.0)] {
                let q = r.well * share;
                let turns = (1500.0 / (0.11 * 6.2831853 * q)).min(14.0);
                let long = turns * 6.2831853 * q;
                let a = self.d.unit() * 6.283;
                let (from, fall) = if sign > 0.0 { (140.0, -0.11) } else { (140.0 - 0.11 * long, 0.11) };
                let o = Vec2::from_angle(a);
                self.slide(r.c + o * q, o.perp() * sign, long, sign / q, from, fall, false);
            }
            for lift in [-58.0f32, -230.0, -520.0, -1000.0] {
                let q = r.well * self.d.range(0.86, 0.91);
                let sign = if self.d.chance(0.5) { 1.0 } else { -1.0 };
                let lift = lift * self.d.range(0.9, 1.1);
                self.lane(r.c + vec2(q, 0.0), vec2(0.0, sign), 6.2831853 * q, sign / q, lift, true);
            }
        }
    }

    /// A ledge on the wall of a building: its back to the wall, its deck six metres over its foot.
    fn ledge(&mut self, b: &Built, way: Vec2, off: Vec2, wide: f32, lift: f32, stout: f32) -> Built {
        let k = wide / natural(LEDGE)[0];
        let seed = self.d.next() as u32;
        let tall = natural(LEDGE)[1] * k * stout;
        Built { s: Square { c: b.s.c + way * (b.s.half + wide * 0.5 - 0.2) + off, half: wide * 0.5, way: -way.perp() }, tall, lift: lift - tall * 0.5, kind: LEDGE, seed, zone: b.zone, rim: 0.0 }
    }

    /// Plates that hover beside the great towers, for ships to set down on and shuttles to go over from: a few, never
    /// in the way of a stream or of another tower. The last of all to be laid out: nothing else changes for them.
    fn landings(&mut self) {
        const LEAST: f32 = 330.0;
        /// From a tower that has some to the next, metres.
        const APART: f32 = 300.0;
        let alone = |b: &&Built| b.kind != PLAZA && b.kind != STARPORT && !is_block(b.kind) && b.lift == 0.0;
        let mut hosts: Vec<Built> = self.great.iter().chain(&self.crust).filter(alone).filter(|b| b.tall >= LEAST).copied().collect();
        hosts.sort_by(|a, b| b.tall.total_cmp(&a.tall));
        let tall: Vec<Built> = self.great.iter().chain(&self.crust).filter(|b| b.lift == 0.0 && b.tall > 110.0).copied().collect();
        let mut taken: Vec<Vec2> = Vec::new();
        for h in hosts {
            if taken.iter().any(|t| t.distance(h.s.c) < APART) || !self.d.chance(0.8) {
                continue;
            }
            let many = self.d.pick(&[(1, 1.0), (2, if h.tall > 480.0 { 0.45 } else { 0.0 }), (3, if h.tall > 800.0 { 0.3 } else { 0.0 })]);
            let near: Vec<Built> = tall.iter().filter(|b| b.s.c.distance(h.s.c) < 220.0 + 1.42 * (h.s.half + b.s.half) && b.s.c != h.s.c).copied().collect();
            let first = self.plates.len();
            for _ in 0..many {
                for _ in 0..24 {
                    let kind = if self.t.floor { self.d.pick(&floored::HOVER.map(|p| (p.0, p.1))) } else { self.d.pick(&[(PLATES[0], 0.8), (PLATES[1], 0.35), (PLATES[2], 0.7), (PLATES[3], 1.0), (PLATES[4], 1.0), (PLATES[5], 0.7)]) };
                    let [wide, high] = if self.t.floor { floored::own_size(kind) } else { natural(kind) };
                    let out = turned(h.s.way, self.d.below(4));
                    let c = if let Some(&(.., quay)) = floored::HOVER.iter().find(|p| self.t.floor && p.0 == kind) {
                        // (Its quay well off the wall, a few lengths of a speeder: these towers are slabs, and narrow upwards.)
                        h.s.c + out * (floored::half_along(&h, out) + quay + self.d.range(16.0, 34.0)) + out.perp() * floored::half_along(&h, out.perp()) * self.d.range(-0.25, 0.25)
                    } else {
                        h.s.c + out * (h.s.half + wide * 0.5 + self.d.range(6.0, 26.0)) + out.perp() * h.s.half * self.d.range(-0.55, 0.55)
                    };
                    let lift = (h.tall * self.d.range(0.30, 0.74)).clamp(165.0, 1300.0);
                    let s = Square { c, half: wide * 0.5, way: -out.perp() };
                    if !self.ground.inside(c, wide)
                        || near.iter().any(|b| b.tall + 30.0 > lift && b.s.meets(&s, 16.0))
                        || self.plates[first..].iter().any(|p| (p.lift - lift).abs() < 60.0)
                        || self.plates[..first].iter().any(|p| (p.lift - lift).abs() < 60.0 && p.s.meets(&s, 40.0))
                        || self.crossed(c, wide * 0.71 + 16.0, lift - 14.0, lift + high + 14.0)
                    {
                        continue;
                    }
                    let seed = self.d.next() as u32;
                    self.plates.push(Built { s, tall: high, lift, kind, seed, zone: h.zone, rim: 0.0 });
                    break;
                }
            }
            if self.plates.len() > first {
                taken.push(h.s.c);
            }
        }
    }

    /// Whether a stream goes by within `reach` of a point between two heights.
    fn crossed(&self, c: Vec2, reach: f32, low: f32, high: f32) -> bool {
        self.lanes.iter().filter(|l| vec2(l.at[0], l.at[1]).distance(c) < l.at[2] + reach).any(|l| {
            let ([x, y, _, lift], [turn, curve, _, space]) = (l.tone, l.lane);
            // (What goes up or down is kept away from at any height.)
            if l.what[3] >> 16 == 0 && !(low..=high).contains(&lift) {
                return false;
            }
            let (from, way) = (vec2(x, y), Vec2::from_angle(turn));
            if curve != 0.0 {
                return ((from + way.perp() / curve).distance(c) - 1.0 / curve.abs()).abs() < reach;
            }
            let at = way.dot(c - from).clamp(l.what[0] as f32 * space, (l.what[0] as usize + TOGETHER) as f32 * space);
            (from + way * at).distance(c) < reach
        })
    }

    /// Bridges from wall to wall over the streets, more and more seldom down into the depths, and
    /// galleries along the walls that face an open pit.
    fn bridges(&mut self) {
        // Which blocks touch each cell of 128 metres.
        const N: usize = 256;
        let mut cells: Vec<Vec<u32>> = vec![Vec::new(); N * N];
        let at = |v: f32| (((v + WIDE * 0.5) / 128.0) as usize).min(N - 1);
        let first = self.great.len();
        let all: Vec<Built> = self.great.iter().chain(&self.crust).copied().collect();
        for (k, b) in all.iter().enumerate() {
            let r = b.s.half * 1.42;
            for y in at(b.s.c.y - r)..=at(b.s.c.y + r) {
                for x in at(b.s.c.x - r)..=at(b.s.c.x + r) {
                    cells[y * N + x].push(k as u32);
                }
            }
        }
        // The great pits have a gallery all round at a level or two.
        let ledges: Vec<[f32; 2]> = (0..self.rounds.len() + self.clefts.len()).map(|_| [self.d.range(45.0, 170.0), self.d.range(420.0, 1000.0)]).collect();
        let mut out = Vec::new();
        let mut rims: Vec<(usize, f32)> = Vec::new();
        for (k, b) in all.iter().enumerate() {
            if b.s.half < 24.0 {
                continue;
            }
            for face in 0..4 {
                let way = turned(b.s.way, face);
                // (Off the wall by a little, so as not to meet it.)
                let from = b.s.c + way * b.s.half + way.perp() * b.s.half * self.d.range(-0.6, 0.6);
                let mut met = None;
                'far: for step in 0..15 {
                    let p = from + way * (step as f32 * 8.0 + 4.0);
                    for &o in &cells[at(p.y) * N + at(p.x)] {
                        if o as usize != k && all[o as usize].s.away(p) <= 0.0 {
                            met = Some((o as usize, step));
                            break 'far;
                        }
                    }
                }
                if met.is_some_and(|m| m.1 == 0) {
                    continue;
                }
                let zone = b.zone;
                // The great pits.
                let mut pit = 0.0f32;
                let mut which = 0;
                if met.is_none() {
                    let p = from + way * 60.0;
                    for (i, r) in self.rounds.iter().enumerate().filter(|(_, r)| r.well > 0.0 && r.c.distance(p) < r.well) {
                        (pit, which) = (2.0 * r.well, i);
                    }
                    for (i, c) in self.clefts.iter().enumerate() {
                        let q = p - c.c;
                        if q.dot(c.way).abs() < c.half.x && q.dot(c.way.perp()).abs() < c.half.y {
                            (pit, which) = (2.0 * c.half.y + 0.25 * c.half.x, self.rounds.len() + i);
                        }
                    }
                    if pit > 0.0 && k >= first {
                        rims.push((k - first, pit));
                    }
                }
                // Galleries: along the wall, half in it.
                if pit > 0.0 {
                    for depth in ledges[which] {
                        if self.d.chance(0.8) {
                            let n = (b.s.half / 36.0).round().max(1.0);
                            let wide = 2.0 * b.s.half / n;
                            for i in 0..n as usize {
                                out.push(self.ledge(b, way, way.perp() * (wide * (i as f32 + 0.5) - b.s.half), wide * 0.98, 60.0 - depth, 0.6));
                            }
                        }
                    }
                    // Else what people have built out over the void: a great landing now and then, a few small
                    // ones close together, and long walls of windows between.
                    let mut depth = self.d.range(30.0, 260.0);
                    while depth < 1900.0 {
                        let many = self.d.pick(&[(0, 1.0), (1, 1.0), (2, 0.4), (3, 0.35)]);
                        let great = many == 1 && self.d.chance(0.55);
                        for _ in 0..many {
                            let wide = if great { self.d.range(46.0, 92.0) } else { self.d.range(13.0, 34.0) }.min(b.s.half * 1.9);
                            let off = way.perp() * (b.s.half - wide * 0.5).max(0.0) * self.d.range(-1.0, 1.0);
                            let (at, stout) = (60.0 - depth - self.d.range(0.0, 34.0), self.d.range(0.6, 1.5));
                            out.push(self.ledge(b, way, off, wide, at, stout));
                        }
                        depth += self.d.range(70.0, 210.0) + 0.16 * depth;
                    }
                }
                let mut depth = self.d.range(4.0, 40.0);
                while depth < 1500.0 {
                    let often = if pit > 0.0 { 0.0 } else { 0.02 };
                    if self.d.chance(often) {
                        let wide = (b.s.half * self.d.range(0.4, 1.0)).clamp(18.0, 52.0);
                        let off = way.perp() * (b.s.half - wide * 0.5).max(0.0) * self.d.range(-1.0, 1.0);
                        // (In a street no deeper than it leaves room for.)
                        if met.is_none_or(|m| m.1 as f32 * 8.0 > wide * 0.8) {
                            out.push(self.ledge(b, way, off, wide, 46.0 - depth, 1.0));
                        }
                    }
                    depth = depth * self.d.range(1.12, 1.5) + self.d.range(9.0, 26.0);
                }
                let Some((o, _)) = met else { continue };
                let o = &all[o];
                // (Square to one another, both of a good size.)
                if o.s.half < 22.0 || way.dot(o.s.way).abs().max(way.perp_dot(o.s.way).abs()) < 0.9995 {
                    continue;
                }
                let gap = way.dot(o.s.c - from) - o.s.half;
                if !(5.0..=118.0).contains(&gap) {
                    continue;
                }
                let wide = gap + 3.0;
                let mut lift = b.tall.min(o.tall).min(100.0) * 0.72 - 11.0 - self.d.range(0.0, 20.0);
                let mut often = 0.085;
                while lift > -1700.0 {
                    if self.d.chance(often) {
                        let tall = (9.0 * (gap / 40.0).powf(0.5)).clamp(4.5, 13.0) * self.d.range(0.8, 1.2);
                        // Below the streams or over them, not in their way.
                        let mut at = lift;
                        if gap > 13.0 {
                            for l in BELOW.iter().flatten().chain(&STREETS).chain(&[36.0, 44.0, 52.0]) {
                                if at < l + 9.0 && at + tall > l - 9.0 {
                                    at = l - 10.0 - tall;
                                }
                            }
                        }
                        let along = way.perp() * self.d.range(-0.35, 0.35) * b.s.half.min(o.s.half);
                        let c = b.s.c + way * (b.s.half + gap * 0.5) + (way.perp() * way.perp().dot(from - b.s.c)) * 0.6 + along * 0.4;
                        // (It must still meet the other wall.)
                        if way.perp().dot(o.s.c - c).abs() < o.s.half - 3.0 {
                            let seed = self.d.next() as u32;
                            out.push(Built { s: Square { c, half: wide * 0.5, way }, tall, lift: at, kind: BRIDGE, seed, zone, rim: 0.0 });
                        }
                    }
                    let deep = 60.0 - lift;
                    lift -= deep * self.d.range(0.12, 0.42) + self.d.range(12.0, 30.0);
                    often = 0.052;
                }
            }
        }
        for (k, pit) in rims {
            self.crust[k].rim = self.crust[k].rim.max(pit);
        }
        self.crust.extend(out);
    }
}

/// The gates of a square, shares of its width, on the sides its x axis points to, then its z axis...
const GATES: [Vec2; 4] = [vec2(0.468, 0.027), vec2(-0.09, 0.468), vec2(-0.468, 0.105), vec2(-0.09, -0.468)];

/// Where to stand on a square to look one way: in the gate of its balustrade on that side, clear of
/// what is built on it (the mesh of the Plaza, whose sides differ).
fn gate(s: &Square, to: Vec2) -> Vec2 {
    let k = (0..4).max_by(|&i, &j| turned(s.way, i).dot(to).total_cmp(&turned(s.way, j).dot(to))).unwrap_or(0);
    let p = GATES[k] * s.half * 2.0;
    s.c + s.way * p.x + s.way.perp() * p.y
}

fn turned(way: Vec2, quarters: usize) -> Vec2 {
    match quarters % 4 {
        0 => way,
        1 => way.perp(),
        2 => -way,
        _ => -way.perp(),
    }
}

fn smooth(a: f32, b: f32, x: f32) -> f32 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// The least and most a family stands, metres.
fn reach(kind: u8) -> [f32; 2] {
    match kind {
        DECO => [420.0, 2300.0],
        TWIN => [380.0, 1500.0],
        FIN => [420.0, 2000.0],
        ARCH => [260.0, 760.0],
        NEEDLE => [520.0, 2100.0],
        LANTERN => [330.0, 900.0],
        STRATA => [210.0, 470.0],
        46..=49 | 84..=87 | 105 | 106 => [300.0, 1250.0],
        WATCH => [200.0, 330.0],
        POWER => [95.0, 145.0],
        STACKS => [115.0, 185.0],
        BELFRY => [210.0, 460.0],
        HIVE => [230.0, 350.0],
        PALACE => [160.0, 220.0],
        ARENA => [80.0, 105.0],
        _ => [200.0, 440.0],
    }
}

/// The great lines of a quarter: its ground, avenues or rings, landmarks, lots and round places.
struct Layout {
    m: Maker,
    at: DVec3,
    x: DVec3,
    z: DVec3,
    ringed: bool,
    comb: bool,
    hub: Vec2,
    rings: Vec<(f32, f32)>,
    /// Angle, and how far from the hub each begins.
    spokes: Vec<(f32, f32)>,
    lots: Vec<Lot>,
    places: Vec<Place>,
    marks: Vec<(Vec2, f32)>,
    /// Its sides, n . p < d, and half the width of the avenue beyond.
    sides: Vec<(Vec2, f32, f32)>,
}

/// A piece of a ringed quarter: from one ring to the next, from one spoke to the next; its number.
struct Sector {
    r: [f32; 2],
    a: [f32; 2],
    piece: usize,
}

impl Layout {
    /// Its sides one by one: from, to, half the avenue beyond.
    fn rim(&self) -> Vec<(Vec2, Vec2, f32)> {
        let g = &self.m.ground.corners;
        (0..g.len()).map(|k| {
            let (a, b) = (g[k], g[(k + 1) % g.len()]);
            let away = |s: &(Vec2, f32, f32)| (s.0.dot(a) - s.1).abs().max((s.0.dot(b) - s.1).abs());
            let half = self.sides.iter().filter(|s| away(s) < 1.0).map(|s| s.2).fold(BORDERS[0], f32::max);
            (a, b, half)
        }).collect()
    }
    fn sectors(&self) -> Vec<Sector> {
        let outer = self.m.ground.corners.iter().map(|c| c.distance(self.hub)).fold(0.0, f32::max);
        let mut out = Vec::new();
        let mut from = (0.0, 0.0);
        for (i, ring) in self.rings.iter().copied().chain([(outer.max(self.rings[self.rings.len() - 1].0 + 100.0), 0.0)]).enumerate() {
            let cuts: Vec<f32> = self.spokes.iter().filter(|s| s.1 <= from.0 + 1.0).map(|s| s.0).collect();
            for (k, &a0) in cuts.iter().enumerate() {
                let a1 = if k + 1 < cuts.len() { cuts[k + 1] } else { cuts[0] + 6.2831853 };
                // (In the inmost ring the spokes would meet.)
                let inmost = from.0 == 0.0;
                let half = if inmost { 0.06 } else { 24.0 / (from.0 + from.1) };
                let r0 = if inmost { self.m.rounds.first().filter(|r| r.well > 0.0).map_or(230.0, |r| r.well + 1.0) } else { from.0 + from.1 };
                out.push(Sector { r: [r0, ring.0 - ring.1], a: [a0 + half, a1 - half], piece: 100 * i + k });
            }
            from = ring;
            if ring.0 > outer {
                break;
            }
        }
        out
    }
}

fn lay_out(t: &Temper, radius: f64, n: Number) -> Layout {
    let (land, k, m) = apart(n);
    let land = Land::of(t, radius, land);
    let [x0, x1, y0, y1] = land.lot(t, k, m);
    let at = land.dir(radius, [(x0 + x1) * 0.5, (y0 + y1) * 0.5]);
    let mut d = dice(t, n, 2);
    // Its axes along its sides; one in five was there before them, at a slant.
    let e = (land.x - at * land.x.dot(at)).normalize();
    let turn = (d.unit() as f64 - 0.8).max(0.0) * 7.0;
    let (s, c) = turn.sin_cos();
    let x = e * c + e.cross(at) * s;
    let z = x.cross(at);
    let half = WIDE * 0.5 - 200.0;
    let mut ground = Lot { corners: vec![vec2(-half, -half), vec2(half, -half), vec2(half, half), vec2(-half, half)] };
    let mut sides = Vec::new();
    // The side of a plane through the middle of the planet: dir . k > 0, dir = at + (x p.x + z p.y) / R.
    let mut part = |k: DVec3, half: f32| {
        let (a, b, c) = (k.dot(x) / radius, k.dot(z) / radius, k.dot(at));
        let l = a.hypot(b);
        // (Each has half of what parts them.)
        let side = (vec2((-a / l) as f32, (-b / l) as f32), (c / l) as f32 - half, half);
        if let Some(g) = ground.clip(side.0, side.1) {
            ground = g;
            sides.push(side);
        }
    };
    let wide = |k: i32| borders(t)[usize::from(k.rem_euclid(WARD) == 0)];
    // How far its ground goes each way from its middle, along each of its axes.
    let spans = [(x1 - x0, k), (y1 - y0, m)].map(|(long, k)| [k, k + 1].map(|k| long as f32 * 0.5 - wide(k)));
    part(land.x - land.at * (x0 / radius), wide(k));
    part(land.at * (x1 / radius) - land.x, wide(k + 1));
    part(land.z - land.at * (y0 / radius), wide(m));
    part(land.at * (y1 / radius) - land.z, wide(m + 1));
    for (other, half) in land.beside(t, radius) {
        part(land.at - other, half);
    }
    let layout = d.unit();
    let mut m = Maker { t: *t, n, d, ground, avenues: vec![], rounds: vec![], zones: vec![], great: vec![], crust: vec![], cells: vec![Vec::new(); CELLS * CELLS], low: vec![], lanes: vec![], sights: vec![], clefts: vec![], steps: vec![], plates: vec![], wares: vec![], streets: vec![], web: None, hearts: vec![], summit: None, core: core(t, n) };
    let mut places = Vec::new();
    let mut marks: Vec<(Vec2, f32)> = Vec::new();
    let ringed = layout < t.rings;
    let comb = !ringed && layout < t.rings + t.comb;
    let hub = vec2(m.d.range(-1800.0, 1800.0), m.d.range(-1800.0, 1800.0));
    let mut rings = Vec::new();
    let mut spokes: Vec<(f32, f32)> = Vec::new();
    if ringed {
        // Rings round a hub, and spokes that double further out.
        let mut r = m.d.range(620.0, 760.0);
        while r < 15_000.0 {
            let half = m.d.pick(&[(20.0, 1.0), (28.0, 1.0), (38.0, 0.4)]);
            rings.push((r, half));
            r += m.d.range(720.0, 1900.0);
        }
        let n = 6 + m.d.below(4);
        let turn = m.d.unit() * 6.283;
        for k in 0..n * 4 {
            let from = if k % 4 == 0 { 0.0 } else if k % 4 == 2 { rings[2.min(rings.len() - 1)].0 } else { rings[5.min(rings.len() - 1)].0 };
            spokes.push((turn + 6.2831853 * k as f32 / (n * 4) as f32, from));
        }
        m.web = Some((hub, rings.clone(), spokes.clone()));
    } else {
        let families = if comb { 3 } else { 2 };
        let step = if comb { m.d.range(1500.0, 2100.0) } else { 0.0 };
        for f in 0..families {
            let n = Vec2::from_angle(if comb { f as f32 * std::f32::consts::FRAC_PI_3 } else { f as f32 * std::f32::consts::FRAC_PI_2 });
            let mut d = if comb { -10.0 * step + if f == 1 { 0.5 * step } else { 0.0 } } else { -half + m.d.range(0.0, 1500.0) };
            while d < half {
                let w = if comb { m.d.range(24.0, 34.0) } else { m.d.pick(&[(22.0, 1.0), (29.0, 1.0), (40.0, 0.5), (50.0, 0.22)]) };
                // (Its dice are thrown all the same: the others stay where they are.)
                let merged = t.floor && turn < ASKEW && (d + w + MERGED > spans[f][1] || d - w - MERGED < -spans[f][0]);
                if !merged {
                    m.avenues.push(Avenue { n, d, half: w, family: f });
                }
                d += if comb { step } else { m.d.range(1050.0, 2900.0) };
            }
        }
        // (Nor along the edge of a district, which lies as it may.)
        // shortcut: city_plan.wgsl leaves these out, one quarter in a hundred or so; to do there too if its lots are seen to change colour from orbit.
        if t.floor {
            let edges: Vec<(Vec2, Vec2)> = (0..m.ground.corners.len()).map(|k| (m.ground.corners[k], m.ground.corners[(k + 1) % m.ground.corners.len()])).collect();
            m.avenues.retain(|v| !edges.iter().any(|&(a, b)| v.beside(a, b) && m.ground.chord(v.n * v.d, v.n.perp()).is_none_or(|(from, to)| a.distance(b) > 0.5 * (to - from))));
        }
        // Here and there one at a slant.
        if !comb && m.d.chance(0.55) {
            let n = Vec2::from_angle(m.d.pick(&[(0.46, 1.0), (0.785, 0.7), (1.11, 1.0), (2.03, 1.0), (2.68, 1.0)]));
            let d = m.d.range(-3500.0, 3500.0);
            m.avenues.push(Avenue { n, d, half: 34.0, family: 2 });
        }
    }

    // Landmarks: at the hub, or where two avenues meet, so that they lead there.
    let mark = |m: &mut Maker, c: Vec2, way: Vec2, marks: &mut Vec<(Vec2, f32)>, places: &mut Vec<Place>, kind: u8| {
        let k = m.d.range(0.85, 1.15);
        let [w, h] = natural(kind);
        let s = Square::new(c, w * k, way);
        if !m.ground.inside(c, s.half * 1.42 + 260.0) || !m.free(&s, 260.0, None) {
            return;
        }
        let own = m.great.len();
        m.raise(s, h * k, kind);
        marks.push((c, h * k));
        // Squares at its feet, out along the avenues.
        m.forecourts(own, way, places);
    };
    let high = if t.roofline.is_finite() { 0.0 } else { 1.0 };
    let kinds = [(SHELL, 1.0), (NAVE, 0.55 * high), (ASSEMBLY, 0.6 * high)];
    // (Some rings lie round a well.)
    if ringed && m.d.chance(0.4) {
        let well = m.d.range(260.0, 450.0);
        m.rounds.push(Round { c: hub, r: well, well });
    } else if ringed {
        let kind = m.d.pick(&kinds);
        let way = Vec2::from_angle(spokes[0].0);
        mark(&mut m, hub, way, &mut marks, &mut places, kind);
    } else {
        let crossings: Vec<(Vec2, Vec2)> = m.avenues.iter().filter(|a| a.family == 0).flat_map(|a| m.avenues.iter().filter(|b| b.family == 1).map(move |b| {
            let det = a.n.perp_dot(b.n);
            (vec2(a.d * b.n.y - b.d * a.n.y, a.n.x * b.d - b.n.x * a.d) / det, a.n)
        })).filter(|(p, _)| m.ground.inside(*p, 700.0)).collect();
        let wanted = 1.6 * t.marks;
        let count = wanted.floor() as usize + usize::from(m.d.chance(wanted.fract()));
        for _ in 0..count {
            if crossings.is_empty() {
                break;
            }
            let (p, way) = crossings[m.d.below(crossings.len())];
            if marks.iter().all(|o| o.0.distance(p) > 3500.0) {
                let kind = m.d.pick(&kinds);
                mark(&mut m, p, way, &mut marks, &mut places, kind);
            }
        }
    }

    // Round places inside the lots, before the towers: these keep off their rim.
    let mut lots = vec![Lot { corners: m.ground.corners.clone() }];
    for a in &m.avenues {
        lots = lots.iter().flat_map(|l| [l.clip(a.n, a.d - a.half), l.clip(-a.n, -a.d - a.half)]).flatten().filter(|l| l.area() > 9_000.0).collect();
    }
    if !ringed {
        let mut wells = 0;
        for l in &lots {
            let c = l.middle();
            let r = l.edges().map(|(n, d)| d - n.dot(c)).fold(f32::MAX, f32::min) - 26.0;
            // (Far from one another: seen from high up they would look stamped.)
            if r > 480.0 && marks.iter().all(|o| o.0.distance(c) > r + 700.0) && m.rounds.iter().all(|o| o.c.distance(c) > 4200.0) {
                if wells < 2 && m.d.chance(0.10) {
                    // A well, walled in by rings of blocks.
                    let well = m.d.range(110.0, 460.0).min(r - 260.0);
                    m.rounds.push(Round { c, r: (well + m.d.range(230.0, 420.0)).min(r), well });
                    wells += 1;
                } else if m.d.chance(0.05) {
                    let r = r.min(m.d.range(560.0, 1250.0));
                    m.rounds.push(Round { c, r, well: 0.0 });
                }
            }
        }
    }
    Layout { m, at, x, z, ringed, comb, hub, rings, spokes, lots, places, marks, sides }
}

/// A quarter seen from so high up that its blocks no longer show: triangles, each corner with the
/// tone of its district.
pub struct Sketch {
    pub at: DVec3,
    pub x: DVec3,
    pub z: DVec3,
    /// Its whole ground first (`ground` of them), then its lots, then its wells.
    pub corners: Vec<Stroke>,
    pub ground: usize,
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable, Debug)]
pub struct Stroke {
    pub at: [f32; 2],
    /// Tone of the district; -1: none, the dark between the buildings; below -1.5, an avenue: -2 less half
    /// its width in kilometres, then how far from its middle the corner lies, metres.
    pub tone: [f32; 2],
}

pub fn sketch(t: &Temper, radius: f64, n: Number) -> Sketch {
    let mut l = lay_out(t, radius, n);
    let (mut corners, mut streets) = (Vec::new(), Vec::new());
    let mut fan = |lot: &Lot, tone: [f32; 2]| {
        for k in 1..lot.corners.len().saturating_sub(1) {
            corners.extend([lot.corners[0], lot.corners[k], lot.corners[k + 1]].map(|c| Stroke { at: c.to_array(), tone }));
        }
    };
    let dark = [-1.0; 2];
    // (Over the half avenue round it too: no seam between two of them.)
    let rim = l.rim();
    let reach = |k: usize| rim[k].2.max(rim[(k + rim.len() - 1) % rim.len()].2) + 36.0;
    let whole = Lot { corners: l.m.ground.corners.iter().enumerate().map(|(k, c)| *c + c.normalize_or_zero() * reach(k)).collect() };
    fan(&whole, dark);
    if l.ringed {
        for s in l.sectors() {
            let zone = l.m.zone(s.piece);
            let tone = l.m.zones[zone].told();
            // (Under the streets round it too: those are drawn over it, their edges soft.)
            let s = Sector { r: [(s.r[0] - 45.0).max(0.0), s.r[1] + 45.0], a: [s.a[0] - 60.0 / s.r[1], s.a[1] + 60.0 / s.r[1]], piece: s.piece };
            let steps = (((s.a[1] - s.a[0]) * s.r[1] / 700.0).ceil() as usize).clamp(1, 24);
            for k in 0..steps {
                let a = [0, 1].map(|q| Vec2::from_angle(s.a[0] + (s.a[1] - s.a[0]) * (k + q) as f32 / steps as f32));
                let mut piece = Some(Lot { corners: vec![l.hub + a[0] * s.r[0], l.hub + a[0] * s.r[1], l.hub + a[1] * s.r[1], l.hub + a[1] * s.r[0]] });
                for (n, d) in l.m.ground.edges() {
                    piece = piece.and_then(|p| p.clip(n, d));
                }
                if let Some(p) = piece {
                    fan(&p, tone);
                }
            }
        }
    } else {
        for lot in &l.lots {
            let m = lot.middle();
            let zone = l.m.zone(plot(&l.m.avenues, m));
            let r = lot.edges().map(|(n, d)| d - n.dot(m)).fold(f32::MAX, f32::min).max(30.0);
            fan(&Lot { corners: lot.corners.iter().map(|c| m + (*c - m) * (1.0 + 55.0 / r)).collect() }, l.m.zones[zone].told());
        }
    }
    let mut line = |a: Vec2, b: Vec2, half: f32, sides: [f32; 2]| {
        const SOFT: f32 = 110.0;
        let n = (b - a).perp().normalize_or_zero();
        let [p, q, r, s] = [(a, sides[0]), (b, sides[0]), (b, sides[1]), (a, sides[1])].map(|(c, k)| Stroke { at: (c + n * (half + SOFT) * k).to_array(), tone: [-2.0 - half * 0.001, (half + SOFT) * k] });
        streets.extend([p, q, r, p, r, s]);
    };
    for a in &l.m.avenues {
        if let Some((from, to)) = l.m.ground.chord(a.n * a.d, a.n.perp()) {
            line(a.n * a.d + a.n.perp() * from, a.n * a.d + a.n.perp() * to, a.half, [-1.0, 1.0]);
        }
    }
    for &(a, from) in &l.spokes {
        let way = Vec2::from_angle(a);
        if let Some((_, to)) = l.m.ground.chord(l.hub, way).filter(|c| c.1 > from.max(300.0)) {
            line(l.hub + way * from.max(300.0), l.hub + way * to, 24.0, [-1.0, 1.0]);
        }
    }
    for &(r, half) in &l.rings {
        for k in 0..72 {
            let [a, b] = [k, k + 1].map(|k| l.hub + Vec2::from_angle(k as f32 * 0.087_266_46) * r);
            if l.m.ground.inside((a + b) * 0.5, -r * 0.044) {
                line(a, b, half, [-1.0, 1.0]);
            }
        }
    }
    // (Half of the avenue between two quarters is each one's.)
    for &(a, b, half) in &rim {
        let out = -(b - a).perp().normalize_or_zero() * half;
        line(a + out, b + out, half, [0.0, 1.0]);
    }
    corners.extend(streets);
    let mut fan = |lot: &Lot, tone: [f32; 2]| {
        for k in 1..lot.corners.len().saturating_sub(1) {
            corners.extend([lot.corners[0], lot.corners[k], lot.corners[k + 1]].map(|c| Stroke { at: c.to_array(), tone }));
        }
    };
    let disc = |c: Vec2, r: f32| Lot { corners: (0..16).map(|k| c + Vec2::from_angle(k as f32 * 0.3926991) * r).collect() };
    for k in 0..l.m.rounds.len() {
        let r = l.m.rounds[k];
        if r.well > 0.0 {
            fan(&disc(r.c, r.well), dark);
        } else {
            let zone = l.m.zone(5000 + k);
            fan(&disc(r.c, r.r), dark);
            fan(&disc(r.c, r.r - 26.0), l.m.zones[zone].told());
        }
    }
    Sketch { at: l.at, x: l.x, z: l.z, corners, ground: (whole.corners.len() - 2) * 3 }
}

/// Plans a quarter.
pub fn plan(t: &Temper, radius: f64, n: Number) -> Quarter {
    if t.floor {
        return floored::plan(t, radius, n);
    }
    let l = lay_out(t, radius, n);
    let rim = l.rim();
    let sectors = if l.ringed { l.sectors() } else { Vec::new() };
    let Layout { mut m, at, x, z, ringed, comb, hub, rings, spokes, lots, mut places, marks, .. } = l;
    // The way things stand at a point.
    let way_at = |p: Vec2| if ringed { (p - hub).normalize_or(Vec2::X) } else { Vec2::X };

    // The starports, before all else: they want the most ground.
    let [side, tall] = natural(STARPORT);
    let mut ports: Vec<Vec2> = Vec::new();
    let spots: Vec<Vec2> = if ringed { (0..60).map(|_| vec2(m.d.range(-6500.0, 6500.0), m.d.range(-6500.0, 6500.0))).collect() } else { lots.iter().map(|l| l.middle()).collect() };
    for c in spots {
        let s = Square::new(c, side, turned(way_at(c), m.d.below(4)));
        let own = [vec2(0.0, 0.0), vec2(0.8, 0.0), vec2(-0.8, 0.0), vec2(0.0, 0.8), vec2(0.0, -0.8)].iter().all(|o| m.trade_at(c + *o * s.half) == Trade::Port);
        if own && m.ground.side(&s) == Side::In && !m.avenues.iter().any(|a| a.meets(&s, 12.0)) && m.free(&s, 40.0, None) && !m.blocked(c, s.half * 1.42 + 20.0) && marks.iter().all(|k| k.0.distance(c) > 1100.0) && ports.iter().all(|p| p.distance(c) > PORTS_APART) {
            m.raise(s, tall, STARPORT);
            ports.push(c);
        }
    }

    // Clusters, the greatest first, with empty kilometres between them.
    let size = (m.ground.area() / 2.2e8).min(1.3);
    let mut clusters: Vec<(Vec2, f32)> = Vec::new();
    let corners = m.ground.corners.clone();
    let (lo, hi) = corners.iter().fold((corners[0], corners[0]), |(a, b), c| (a.min(*c), b.max(*c)));
    // A centre of affairs has its summit: the greatest tower of all, near the middle, a crowd at its feet.
    if m.core {
        // (The middle of its lots.)
        let own: Vec<(Vec2, f32)> = lots.iter().map(|l| (l.middle(), l.area())).filter(|l| m.trade_at(l.0) == Trade::Affairs).collect();
        let middle = if ringed { hub } else { own.iter().map(|l| l.0 * l.1).sum::<Vec2>() / own.iter().map(|l| l.1).sum::<f32>().max(1.0) };
        m.summit = Some(middle);
        for k in 0..32 {
            let p = middle + Vec2::from_angle(m.d.unit() * 6.283) * 60.0 * k as f32;
            if !m.ground.inside(p, 420.0) || m.trade_at(p) != Trade::Affairs || marks.iter().any(|c| c.0.distance(p) < 800.0) {
                continue;
            }
            let tall = m.d.range(2150.0, 2500.0);
            if let Some(c) = m.cluster(p, 11, tall, way_at(p)) {
                m.summit = Some(c.0);
                clusters.push(c);
                break;
            }
        }
    }
    // First one before each well: from its other rim one looks at it over the void.
    let mut across: Vec<(Round, Vec2, f32)> = Vec::new();
    for r in m.rounds.clone().into_iter().filter(|r| r.well > 0.0) {
        let turn = if ringed { spokes[0].0 } else { 0.0 };
        for k in 0..8 {
            let far = r.well + m.d.range(1100.0, 1900.0);
            let to = Vec2::from_angle(turn + (k % 4) as f32 * std::f32::consts::FRAC_PI_2 + m.d.range(-0.22, 0.22));
            let p = r.c + to * far;
            if !m.ground.inside(p, 420.0) || clusters.iter().any(|c| c.0.distance(p) < 3000.0) || marks.iter().any(|c| c.0.distance(p) < 1000.0) {
                continue;
            }
            let (tall, n) = (m.d.range(0.40, 0.62) * (far + r.well), 8 + m.d.below(7));
            if let Some(c) = m.cluster(p, n, tall.clamp(850.0, 2100.0), way_at(p)) {
                clusters.push(c);
                across.push((r, c.0, c.1));
                break;
            }
        }
    }
    // (Where the towers are at home: as many as there is ground for them, closer together there.)
    let mut share = [0.0f32; 9];
    for _ in 0..400 {
        let p = vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y));
        if m.ground.inside(p, 0.0) {
            share[m.trade_at(p) as usize] += 1.0;
        }
    }
    let all = share.iter().sum::<f32>().max(1.0);
    let crowd = if t.roofline.is_finite() { 0.0 } else { share[Trade::Mixed as usize] };
    let crowd = (crowd + 2.6 * share[Trade::Affairs as usize] + if t.roofline.is_finite() { 0.0 } else { 0.5 * share[Trade::Games as usize] }) / all;
    for (many, apart, high, around) in [(1.05, 7000.0, (1500.0, 2400.0), (11, 9)), (2.1, 4700.0, (850.0, 1400.0), (7, 6)), (1.9, 3700.0, (460.0, 760.0), (3, 3))] {
        let many = many * t.towers * size * crowd;
        let count = many.floor() as usize + usize::from(m.d.chance(many.fract()));
        for _ in 0..count {
            for _ in 0..60 {
                let p = vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y));
                let trade = m.trade_at(p);
                let apart = apart * if trade == Trade::Affairs { 0.42 } else { 1.0 };
                if !t.rises(trade) || trade == Trade::Games && high.0 > 700.0 || !m.ground.inside(p, 420.0) || clusters.iter().any(|c| c.0.distance(p) < apart) || marks.iter().any(|c| c.0.distance(p) < 1500.0) {
                    continue;
                }
                let tall = m.d.range(high.0, high.1) * (0.85 + 0.15 * t.towers);
                let n = around.0 + m.d.below(around.1);
                if let Some(c) = m.cluster(p, n, tall.min(2500.0), way_at(p)) {
                    clusters.push(c);
                }
                break;
            }
        }
    }
    // One in the middle of each cell of the hive, and of some round places.
    if comb {
        for l in &lots {
            let c = l.middle();
            if l.corners.len() >= 5 && l.area() > 1.2e6 && m.ground.inside(c, 500.0) && m.d.chance(0.6) {
                let tall = m.d.range(420.0, 1100.0);
                if let Some(c) = m.cluster(c, 3, tall, Vec2::X) {
                    clusters.push(c);
                }
            }
        }
    }
    for k in (0..m.rounds.len()).filter(|&k| m.rounds[k].well == 0.0).collect::<Vec<_>>() {
        let c = m.rounds[k].c;
        let own = match m.trade_at(c) {
            Trade::Seat if m.rounds[k].r > 600.0 => PALACE,
            Trade::Games if m.rounds[k].r > 560.0 => ARENA,
            Trade::Mixed => 0,
            _ => BELFRY,
        };
        let kind = m.d.pick(&[(SHELL, 1.0), (STRATA, 1.0), (CASCADE, 0.6), (LANTERN, 1.0)]);
        if own > 0 {
            m.tower(c, 20.0, own, natural(own)[1].min(t.roofline), Vec2::X);
        } else if kind == SHELL && m.rounds[k].r > 640.0 {
            let s = Square::new(c, 380.0, Vec2::X);
            if m.free(&s, 20.0, None) {
                m.raise(s, 70.0, SHELL);
            }
        } else {
            let tall = m.d.range(reach(kind.max(ARCH))[0], reach(kind.max(ARCH))[1]);
            m.tower(c, 60.0, if kind == SHELL { STRATA } else { kind }, tall.min(620.0).min(t.roofline), Vec2::X);
        }
    }
    m.hearts = clusters.clone();
    // What each trade has of its own.
    let km = (hi - lo).x * (hi - lo).y * 1e-6;
    let mut wonders: Vec<(Vec2, f32)> = Vec::new();
    for trade in TRADES.into_iter().filter(|&t| share[t as usize] > 0.0) {
        // (Under a roofline only what would not look crushed by it.)
        for &(kind, often, k) in trade.alone().iter().filter(|a| natural(a.0)[1] < 2.2 * t.roofline) {
            for _ in 0..(often * km) as usize {
                let p = vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y));
                if m.trade_at(p) != trade || !m.ground.inside(p, 60.0) {
                    continue;
                }
                let tall = (natural(kind)[1] * k * m.d.range(0.84, 1.16)).min(t.roofline);
                let own = m.great.len();
                // (None twice near itself.)
                if wonders.iter().any(|w| w.0.distance(p) < 420.0) {
                    continue;
                }
                if let Some(s) = m.tower(p, 260.0, kind, tall, way_at(p)) {
                    wonders.push((s.c, tall));
                    if kind == PALACE {
                        m.forecourts(own, way_at(p), &mut places);
                    }
                }
            }
        }
    }
    // Lone needles, and lower towers strewn over the crust, thicker here than there.
    let lone = (2.6 * t.towers * size) as usize;
    for _ in 0..lone {
        let p = vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y));
        if clusters.iter().all(|c| c.0.distance(p) > 2600.0) {
            let (kind, tall) = m.d.pick(&[((NEEDLE, 1000.0), 2.0), ((NEEDLE, 640.0), 2.0), ((FIN, 900.0), 1.0), ((DECO, 760.0), 0.7)]);
            let tall = tall * m.d.range(0.8, 1.35);
            m.tower(p, 160.0, kind, tall, way_at(p));
        }
    }
    // (Most keep to the foot of the clusters: the rest stays open.)
    let strewn = (46.0 * t.towers * size) as usize;
    let mut knots: Vec<Vec2> = clusters.iter().map(|c| c.0).collect();
    knots.extend((0..3).map(|_| vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y))));
    for _ in 0..strewn {
        let p = if m.d.chance(0.8) {
            let k = knots[m.d.below(knots.len())];
            let a = Vec2::from_angle(m.d.unit() * 6.283);
            k + a * 1700.0 * m.d.unit()
        } else {
            vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y))
        };
        let mass = MASSES[m.d.below(t.masses())];
        let kind = m.d.pick(&[(ARCH, 1.2), (CASCADE, 1.6), (STRATA, 0.8), (LANTERN, 0.8), (TWIN, 0.4), (DECO, 0.35), (mass, 1.7)]);
        let [a, b] = reach(kind);
        let u = m.d.unit();
        let tall = a + (b - a) * 0.40 * u * u * u;
        m.tower(p, 90.0, kind, tall, way_at(p));
    }

    // Squares: where the clusters are best seen from, and a few anywhere.
    let mut sights = clusters.clone();
    sights.sort_by(|a, b| b.1.total_cmp(&a.1));
    // (What stands alone in its quarter is worth a look too.)
    sights.extend(wonders.iter().step_by((wonders.len() / 24).max(1)));
    if sights.is_empty() && t.roofline.is_finite() {
        sights.push(((lo + hi) * 0.5, t.roofline));
    }
    for &(c, high) in &sights {
        let n = (if high > 900.0 { 2.0 } else { 1.0 } * t.squares).round() as usize;
        for _ in 0..n {
            // (Facing it, or nearly: one looks out of a gate.)
            let way = way_at(c);
            let a = turned(way, m.d.below(4)).rotate(Vec2::from_angle(m.d.range(-0.3, 0.3)));
            let p = c + a * (high * m.d.range(1.9, 2.7)).clamp(1000.0, 3200.0);
            let way = way_at(p);
            let Some(place) = m.square(p, 200.0, way, c, high) else { continue };
            // Another group further off, to one side: one is there already, or it is built.
            let to = (c - place.s.c).normalize_or(way);
            let beside = |q: Vec2| { let d = q - place.s.c; (4200.0..9000.0).contains(&d.length()) && (0.90..0.992).contains(&(d.normalize_or(to).dot(to))) };
            if place.fine > 0.6 && high > 500.0 && !clusters.iter().any(|o| beside(o.0)) {
                for _ in 0..6 {
                    let side = if m.d.chance(0.5) { 1.0 } else { -1.0 };
                    let q = place.s.c + to.rotate(Vec2::from_angle(side * m.d.range(0.17, 0.42))) * m.d.range(4800.0, 7600.0);
                    if m.ground.inside(q, 420.0) && clusters.iter().all(|o| o.0.distance(q) > 2400.0) && marks.iter().all(|o| o.0.distance(q) > 1200.0) {
                        let (tall, n) = (m.d.range(900.0, 1700.0), 6 + m.d.below(6));
                        if let Some(o) = m.cluster(q, n, tall, way_at(q)) {
                            clusters.push(o);
                            break;
                        }
                    }
                }
            }
            places.push(place);
        }
    }
    // One on the rim of each well, facing what rises beyond it.
    for r in m.rounds.clone().into_iter().filter(|r| r.well > 0.0) {
        let own = across.iter().find(|a| a.0.c == r.c).map(|a| (a.1, a.2));
        let Some((far, high)) = own.or_else(|| sights.iter().copied().max_by(|a, b| (a.1 / a.0.distance(r.c).max(900.0)).total_cmp(&(b.1 / b.0.distance(r.c).max(900.0))))) else { continue };
        for k in 0..2 {
            let away = (r.c - far).normalize_or(Vec2::X).to_angle();
            let out = Vec2::from_angle(away + if k == 0 { m.d.range(-0.10, 0.10) } else { m.d.range(1.2, 2.6) * if m.d.chance(0.5) { 1.0 } else { -1.0 } });
            let wide = m.d.range(108.0, 132.0);
            let s = Square::new(r.c + out * (r.well + wide * 0.5 + 0.5), wide, out);
            if m.free(&s, 4.0, None) && m.ground.inside(s.c, wide) && m.avenues.iter().all(|a| !a.meets(&s, 0.0)) {
                m.raise(s, DECK, PLAZA);
                m.low.push((s.c, 260.0));
                let own = m.great.len() - 1;
                m.great[own].rim = 2.0 * r.well;
                let view = if k == 0 { far } else { r.c };
                let fine = if k == 0 { m.sight(&s, far, high) } else { 0.4 };
                // (Over a well is the finest of all.)
                places.push(Place { s, stand: gate(&s, -out), view, fine: fine * if k == 0 { 1.15 } else { 1.0 } });
            }
        }
    }
    for _ in 0..(14.0 * t.squares * size) as usize {
        let p = vec2(m.d.range(lo.x, hi.x), m.d.range(lo.y, hi.y));
        let way = way_at(p);
        if let Some(&(c, high)) = sights.iter().max_by(|a, b| (a.1 / a.0.distance(p).max(900.0)).total_cmp(&(b.1 / b.0.distance(p).max(900.0)))) {
            places.extend(m.square(p, 300.0, way, c, high));
        }
    }

    // The crust.
    if ringed {
        let whole = m.ground.clone();
        for s in &sectors {
            let zone = m.zone(s.piece);
            m.bend(&whole, hub, s.r[0], s.r[1], s.a[0], s.a[1], zone, None);
        }
    } else {
        let slabs = m.slab_lots(&lots);
        for l in &slabs {
            m.clear(l);
        }
        let stands: Vec<Vec2> = places.iter().map(|p| p.stand).collect();
        for l in &lots {
            let c = l.middle();
            let zone = m.zone(plot(&m.avenues, c));
            if slabs.iter().any(|s| s.inside(c, 0.0)) {
                // (Square to its avenues, without streets or clefts of its own.)
                let (first, streets, clefts) = (m.crust.len(), m.streets.len(), m.clefts.len());
                m.fill(l, Vec2::X, zone, None);
                m.streets.truncate(streets);
                m.clefts.truncate(clefts);
                m.slab(l, &slabs, first, zone, &stands);
                continue;
            }
            // Along an avenue; some districts were there before it, at a slant.
            let mut way = Vec2::X;
            if comb {
                way = Vec2::from_angle(m.d.below(3) as f32 * std::f32::consts::FRAC_PI_3 + std::f32::consts::FRAC_PI_2);
            } else if l.corners.len() != 4 && m.d.chance(0.5) {
                let k = m.d.below(l.corners.len());
                way = (l.corners[(k + 1) % l.corners.len()] - l.corners[k]).normalize_or(Vec2::X);
            } else if m.d.chance(0.16) {
                way = Vec2::from_angle(m.d.range(0.25, 1.3));
            }
            m.fill(l, way, zone, None);
            if let Some(k) = m.rounds.iter().position(|r| r.c.distance(c) < 1.0) {
                let r = m.rounds[k];
                let zone = m.zone(5000 + k);
                let n = 4 + m.d.below(4);
                let turn = m.d.unit();
                let ring = r.r * m.d.range(0.52, 0.64);
                let parts = if r.well > 0.0 { vec![(r.well + 0.5, r.r - 12.0)] } else { vec![(70.0, ring - 14.0), (ring + 14.0, r.r - 18.0)] };
                for (r0, r1) in parts {
                    for q in 0..n {
                        let a = turn + 6.2831853 * q as f32 / n as f32;
                        let g = 12.0 / r0.max(180.0);
                        m.bend(l, r.c, r0, r1, a + g, a + 6.2831853 / n as f32 - g, zone, Some(k));
                    }
                }
            }
        }
    }
    m.great.retain(|b| b.s.half > 0.0);
    m.vary();
    m.bridges();

    // The skylanes.
    for k in 0..m.avenues.len() {
        m.streams(m.avenues[k]);
    }
    m.depths();
    // Over the boulevards on its side, streams of their own.
    for &(a, b, half) in rim.iter().filter(|r| r.2 > 60.0) {
        let (way, out) = ((b - a).normalize_or(Vec2::X), -(b - a).perp().normalize_or_zero());
        for (k, lift) in [64.0, 150.0, 300.0, -120.0, -330.0].into_iter().enumerate() {
            for (j, off) in [0.22f32, 0.50, 0.80].into_iter().enumerate() {
                if m.d.chance(if half > 200.0 { 0.75 } else { 0.55 }) {
                    m.stream(a + out * half * off, way, 0.0, a.distance(b), lift, if (k + j) % 2 == 0 { 1.0 } else { -1.0 }, 900.0);
                }
            }
        }
    }
    if ringed {
        for &(a, from) in &spokes {
            let way = Vec2::from_angle(a);
            let Some((_, to)) = m.ground.chord(hub, way) else { continue };
            let from = from.max(rings[0].0);
            if to - from < 1200.0 {
                continue;
            }
            for lift in [142.0, 330.0] {
                for (sign, off) in [(1.0f32, 9.0f32), (-1.0, 9.0)] {
                    let line = hub + way.perp() * off * sign;
                    let clear = m.great.iter().all(|b| b.tall + 25.0 < lift || way.dot(b.s.c - line) < from || (way.perp_dot(b.s.c - line)).abs() > b.s.half * 1.42 + 14.0);
                    if clear && m.d.chance(0.8) {
                        if sign > 0.0 { m.lane(line + way * from, way, to - from, 0.0, lift, false) } else { m.lane(line + way * to, -way, to - from, 0.0, lift, false) }
                    }
                }
            }
        }
        for &(r, _) in &rings {
            // (Whole rings only.)
            if !(0..48).all(|k| m.ground.inside(hub + Vec2::from_angle(k as f32 * 0.1309) * r, 40.0)) {
                continue;
            }
            for (lift, off, sign) in [(182.0, 8.0, 1.0f32), (182.0, -8.0, -1.0), (410.0, 6.0, 1.0)] {
                let r = r + off;
                if m.great.iter().any(|b| b.tall + 25.0 > lift && (b.s.c.distance(hub) - r).abs() < b.s.half * 1.42 + 12.0) {
                    continue;
                }
                m.lane(hub + vec2(r, 0.0), vec2(0.0, sign), 6.2831853 * r, sign / r, lift, true);
            }
        }
    }

    // Along the great rings and axes they stand in a wall: twice as high and more, the great towers less so. (Not the
    // chimneys: nothing makes them that high.)
    if t.giants {
        let table = giants(t);
        for b in m.great.iter_mut().chain(&mut m.crust) {
            if b.lift == 0.0 && (b.tall > t.roofline || t.roofline.is_infinite()) && !matches!(b.kind, PLAZA | STARPORT | BRIDGE | POWER | STACKS | TILE..=QUAY) && !crate::flora_city::is_small(b.kind as usize) && wall(&table, radius, (at + (x * b.s.c.x as f64 + z * b.s.c.y as f64) / radius).normalize()) {
                b.tall = (b.tall + 1.3 * b.tall.min(500.0)).min(b.tall.max(2500.0));
            }
        }
    }
    m.landings();

    pack(m, at, x, z, places)
}

/// Sorts what was built into batches of neighbours.
fn pack(mut m: Maker, at: DVec3, x: DVec3, z: DVec3, places: Vec<Place>) -> Quarter {
    let mut sites: Vec<[u32; 4]> = Vec::with_capacity(m.crust.len() + m.great.len());
    let mut batches: Vec<Batch> = Vec::new();
    let mut roofs: Vec<Roof> = Vec::with_capacity(m.crust.len());
    let part = m.crust.partition_point(|b| b.lift == 0.0);
    let mut bridges = m.crust.split_off(part);
    let cell = |c: Vec2, l: f32| ((c.y / l).floor() as i32, (c.x / l).floor() as i32);
    // (Those of about the same depth together.)
    bridges.sort_by_key(|b| (b.lift < -260.0, cell(b.s.c, 1100.0)));
    let mut put = |list: &[Built], wide: f32, far: u32| {
        let mut k = 0;
        while k < list.len() {
            let mut n = 1;
            let (mut lo, mut hi) = (list[k].s.c, list[k].s.c);
            while k + n < list.len() && n < TOGETHER {
                let b = &list[k + n];
                let (l, h) = (lo.min(b.s.c), hi.max(b.s.c));
                if b.zone != list[k].zone || (h - l).max_element() > wide {
                    break;
                }
                (lo, hi) = (l, h);
                n += 1;
            }
            if sites.len() + n > SITES {
                return;
            }
            let c = ((lo + hi) * 0.5 * 10.0).round() / 10.0;
            let some = &list[k..k + n];
            let tone = m.zones.get(some[0].zone as usize).map_or([0.5; 2], |z| z.told());
            batches.push(Batch {
                at: [c.x, c.y, some.iter().map(|b| b.s.c.distance(c) + b.s.half * 1.42).fold(0.0, f32::max), some.iter().map(|b| (b.tall + b.lift).abs()).fold(0.0, f32::max)],
                what: [sites.len() as u32, n as u32, 0, (far / 2).min(0xffff)],
                tone: [tone[0], tone[1], 0.0, 0.0],
                lane: [if some.iter().any(|b| matches!(b.kind, POWER | STACKS)) { crate::plumes::TRAIL } else { 0.0 }, 0.0, 0.0, 0.0],
            });
            for b in some {
                let q = |v: f32| ((v * 10.0).round() as i32).clamp(-32768, 32767) as i16 as u16 as u32;
                let r = |v: f32| ((v * 10.0).round().max(0.0) as u32).min(0xffff);
                let deep = ((b.lift * 5.0).round() as i32).clamp(-32768, 32767) as i16 as u16 as u32;
                let p = b.s.c - c;
                let turn = (b.s.way.to_angle().rem_euclid(std::f32::consts::TAU) * 65536.0 / std::f32::consts::TAU).round() as u32 & 0xffff;
                if b.lift == 0.0 {
                    roofs.push(Roof { at: b.s.c.to_array(), size: r(b.s.half * 2.0) | turn << 16, own: (b.kind as u32) << 24 | b.seed >> 14, tone, tall: b.tall });
                }
                sites.push([q(p.x) | q(p.y) << 16, r(b.s.half * 2.0) | r(b.tall) << 16, turn | deep << 16, (b.kind as u32) << 24 | ((b.rim / 20.0) as u32).min(63) << 18 | b.seed >> 14]);
            }
            k += n;
        }
    };
    let (mut squares, mut towers): (Vec<Built>, Vec<Built>) = m.great.iter().partition(|b| b.kind == PLAZA);
    towers.sort_by_key(|b| cell(b.s.c, 3000.0));
    squares.sort_by_key(|b| cell(b.s.c, 3000.0));
    put(&towers, 3200.0, 1_000_000);
    put(&m.crust, 1100.0, 60_000);
    put(&squares, 3000.0, 60_000);
    let deep = bridges.split_off(bridges.partition_point(|b| b.lift >= -260.0));
    put(&bridges, 1200.0, 6_000);
    put(&deep, 1200.0, 3_000);
    m.steps.sort_by_key(|b| cell(b.s.c, 3000.0));
    put(&m.steps, 3000.0, 2_000);
    m.plates.sort_by_key(|b| (b.zone, cell(b.s.c, 3000.0)));
    put(&m.plates, 3000.0, 9_600);
    m.wares.sort_by_key(|b| (b.zone, cell(b.s.c, 700.0)));
    put(&m.wares, 900.0, 18_000);
    // What stands on the squares.
    for b in &squares {
        batches.push(Batch { at: [b.s.c.x, b.s.c.y, b.s.half * 1.5, DECK + 30.0], what: [b.seed, 0, 2, 900], tone: [b.s.half * 2.0, b.s.way.to_angle(), b.tall, 0.0], lane: [0.0; 4] });
    }
    batches.extend_from_slice(&m.lanes);
    batches.truncate(BATCHES);
    // (The lowest first: towers stand over their squares.)
    roofs.sort_by(|a, b| a.tall.total_cmp(&b.tall));
    Quarter { at, x, z, sites, batches, places, roofs }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn some() -> Vec<Quarter> {
        ["ECT-00000001", "ECC-00000001", "ECR-00000001", "ECI-00000002"].iter().flat_map(|c| {
            let p = Preset::from_code(c).unwrap();
            let r = crate::ground::radius(&p);
            let t = Temper::of(&p);
            // (And the nearest centre of affairs.)
            let all = near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 120_000.0);
            let heart = all.iter().find(|n| core(&t, n.1)).expect("a centre of affairs");
            [plan(&t, r, all[0].1), plan(&t, r, heart.1)]
        }).collect()
    }

    #[test]
    fn quarters_hold_and_stay_the_same() {
        let p = Preset::from_code("ECT-00000001").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let mut sum = 0;
        let start = std::time::Instant::now();
        let all = near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 40_000.0);
        for (_, n) in &all {
            let q = plan(&t, r, *n);
            assert!(q.sites.len() < SITES && q.batches.len() < BATCHES, "{} sites, {} batches", q.sites.len(), q.batches.len());
            sum += q.sites.len();
        }
        println!("{} quarters, {} sites each, {:?} each", all.len(), sum / all.len(), start.elapsed() / all.len() as u32);
        let start = std::time::Instant::now();
        let n: usize = all.iter().map(|(_, n)| sketch(&t, r, *n).corners.len()).sum();
        println!("sketches: {} corners each, {:?} each", n / all.len(), start.elapsed() / all.len() as u32);
        // How much of its ground the roofs cover, between the avenues.
        for (_, n) in all.iter().take(5) {
            let q = plan(&t, r, *n);
            let roofs: f32 = q.roofs.iter().map(|b| ((b.size & 0xffff) as f32 * 0.1).powi(2)).sum();
            let s = sketch(&t, r, *n);
            let area = |want: bool| -> f32 { s.corners.chunks(3).filter(|c| if want { c[0].tone[0] >= 0.0 } else { c[0].tone[0] == -1.0 }).map(|c| { let [a, b, c] = [0, 1, 2].map(|k| Vec2::from(c[k].at)); (b - a).perp_dot(c - a).abs() * 0.5 }).sum() };
            println!("cover {:.3} of the lots, lots {:.3} of the ground", roofs / area(true), area(true) / area(false));
        }
        let (a, b) = (plan(&t, r, all[0].1), plan(&t, r, all[0].1));
        assert_eq!(a.sites, b.sites);
    }

    /// In the city on a floor no avenue runs along a boulevard with next to nothing between them.
    #[test]
    fn avenues_keep_off_boulevards() {
        let p = Preset::from_code("ECP-00000002").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let mut merged = 0;
        for (_, n) in near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 250_000.0) {
            let (l, old) = (lay_out(&t, r, n), lay_out(&Temper { floor: false, ..t }, r, n));
            assert!(l.m.avenues.iter().filter(|a| a.family == 0).count() > 0 && l.m.avenues.iter().filter(|a| a.family == 1).count() > 0);
            merged += usize::from(old.m.avenues.len() > l.m.avenues.len());
            for (a, b, half) in l.rim().into_iter().filter(|s| s.0.distance(s.1) > 9000.0) {
                assert!(!l.m.avenues.iter().any(|v| v.family < 2 && v.beside(a, b)), "{n:?}: an avenue by a boulevard of {half}");
            }
        }
        println!("{merged} quarters had one");
        assert!(merged > 0);
    }

    /// How large the quarters come out, and whether their middles lie where the look from orbit has them.
    #[test]
    #[ignore]
    fn sizes() {
        let p = Preset::from_code("ECR-00000001").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let mut out: Vec<(f32, f32, usize, usize)> = near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 150_000.0).iter().map(|n| {
            let q = plan(&t, r, n.1);
            let l = lay_out(&t, r, n.1);
            let far = l.m.ground.corners.iter().map(|c| c.abs().max_element()).fold(0.0, f32::max);
            (l.m.ground.area() / 1e6, far, q.sites.len(), q.batches.len())
        }).collect();
        out.sort_by(|a, b| a.0.total_cmp(&b.0));
        let n = out.len();
        println!("{n} quarters, areas {:?}", [0, n / 10, n / 2, n * 9 / 10, n * 99 / 100, n - 1].map(|k| out[k]));
        println!("cut by the square: {}, most sites {}, batches {}", out.iter().filter(|o| o.1 > 16_180.0).count(), out.iter().map(|o| o.2).max().unwrap(), out.iter().map(|o| o.3).max().unwrap());
    }

    /// Nothing stands in anything else (but the thin towers on their square), nor in the way of a skylane.
    #[test]
    fn nothing_intersects() {
        for q in some() {
            let all: Vec<_> = q.batches.iter().filter(|b| b.what[2] == 0).flat_map(|b| q.round(vec2(b.at[0], b.at[1]), 0.0).take(0).chain({
                let o = vec2(b.at[0], b.at[1]);
                q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().map(move |s| (Square { c: o + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1, half: (s[1] & 0xffff) as f32 * 0.05, way: Vec2::from_angle((s[2] & 0xffff) as f32 * std::f32::consts::TAU / 65536.0) }, (s[1] >> 16) as f32 * 0.1, (s[3] >> 24) as u8)).collect::<Vec<_>>()
            })).filter(|b| !matches!(b.2, BRIDGE | LEDGE | STEPS) && !PLATES.contains(&b.2)).collect();
            let mut cells: std::collections::HashMap<(i32, i32), Vec<usize>> = Default::default();
            for (k, b) in all.iter().enumerate() {
                cells.entry(((b.0.c.x / 256.0).floor() as i32, (b.0.c.y / 256.0).floor() as i32)).or_default().push(k);
            }
            let mut wrong = 0;
            for (k, b) in all.iter().enumerate() {
                let (x, y) = ((b.0.c.x / 256.0).floor() as i32, (b.0.c.y / 256.0).floor() as i32);
                for o in (-2..=2).flat_map(|i| (-2..=2).map(move |j| (x + i, y + j))).filter_map(|c| cells.get(&c)).flatten() {
                    if *o > k && b.0.meets(&all[*o].0, -1.0) && !(matches!(b.2, NEEDLE | STRATA | PLAZA) && matches!(all[*o].2, NEEDLE | STRATA | PLAZA)) {
                        wrong += 1;
                    }
                }
            }
            println!("{} bridges of {} sites, {} batches, {} places, {} towers, {wrong} meet", q.sites.len() - all.len(), q.sites.len(), q.batches.len(), q.places.len(), all.iter().filter(|b| !is_block(b.2) && b.2 != PLAZA).count());
            let count = |k: u8| all.iter().filter(|b| b.2 == k).count();
            println!("of each kind: {:?}", (0..crate::flora_city::CITY_KINDS as u8).map(count).collect::<Vec<_>>());
            assert_eq!(wrong, 0);
            // One lands on a square.
            for p in &q.places {
                assert!(q.round(p.stand, 0.0).any(|b| b.2 == PLAZA) && !q.round(p.stand, 0.5).any(|b| b.2 != PLAZA && b.1 > DECK), "{p:?}");
            }
        }
    }

    /// Half of the centres of affairs of the steel worlds stand on a slab, and no other world has one. It is whole: from any place
    /// on it, away from its edge, there is floor under one's feet; nothing on it stands in a tower or in another thing, and one gets
    /// from lot to lot. With AT=code (and NEAR): where they are, for a look at them.
    #[test]
    fn slabs_hold() {
        let at = std::env::var("AT").ok();
        let [la, lo] = std::env::var("NEAR").map_or([12.0, 18.4], |s| [0, 1].map(|k| s.split(',').nth(k).unwrap().parse::<f64>().unwrap())).map(f64::to_radians);
        for code in at.as_deref().map_or(vec!["ECA-00000001", "ECV-00000001", "ECT-00000001"], |c| vec![c]) {
            let p = Preset::from_code(code).unwrap();
            let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
            let all: Vec<Number> = near(&t, r, DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()), 220_000.0).into_iter().map(|n| n.1).filter(|n| core(&t, *n)).collect();
            let (mut with, mut looked) = (0, 0);
            for n in &all {
                let l = lay_out(&t, r, *n);
                if !slabbed(&t, *n) || l.ringed {
                    continue;
                }
                with += 1;
                if looked == 6 {
                    continue;
                }
                looked += 1;
                let q = plan(&t, r, *n);
                let all: Vec<(Square, f32, u8)> = q.batches.iter().filter(|b| b.what[2] == 0).flat_map(|b| {
                    let o = vec2(b.at[0], b.at[1]);
                    q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().map(move |s| (Square { c: o + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1, half: (s[1] & 0xffff) as f32 * 0.05, way: Vec2::from_angle((s[2] & 0xffff) as f32 * std::f32::consts::TAU / 65536.0) }, (s[1] >> 16) as f32 * 0.1, (s[3] >> 24) as u8))
                }).collect();
                let floor: Vec<_> = all.iter().filter(|b| crate::flora_city::is_slab(b.2 as usize)).collect();
                let wares: Vec<_> = all.iter().filter(|b| crate::flora_city::is_ware(b.2 as usize)).collect();
                let towers: Vec<_> = all.iter().filter(|b| !is_block(b.2) && b.2 != PLAZA && !crate::flora_city::is_small(b.2 as usize)).collect();
                let slabs = l.m.slab_lots(&l.lots);
                for (k, lot) in slabs.iter().enumerate() {
                    let mut d = dice(&t, *n, 900 + k as u64);
                    let ((x0, x1), (y0, y1)) = (lot.along(Vec2::X), lot.along(Vec2::Y));
                    for p in (0..400).map(|_| vec2(d.range(x0, x1), d.range(y0, y1))).filter(|p| lot.inside(*p, 30.0) && !l.m.great.iter().any(|b| b.kind != PLAZA && b.s.away(*p) < 13.0)) {
                        assert!(floor.iter().any(|b| b.0.away(p) <= 0.0), "{code}: a hole at {p}");
                    }
                }
                // Between two floors, as far apart as it is told: the pieces of an edge.
                let (edges, wares): (Vec<&(Square, f32, u8)>, Vec<_>) = wares.into_iter().partition(|b| b.2 >= LEVEL_WALL);
                let floor_at = |p: Vec2| floor.iter().filter(|b| b.0.away(p) <= 0.0).map(|b| b.1).fold(0.0, f32::max);
                for b in &edges {
                    let up = -b.0.way.perp();
                    let rise = floor_at(b.0.c + up * 2.0) - floor_at(b.0.c - up * 2.0);
                    assert!((1.9..2.9).contains(&rise) && (rise - b.1 * 0.5).abs() < 0.11, "{code}: {} of {} m, {rise} m from floor to floor", b.2, b.1);
                    assert!(!towers.iter().any(|o| o.0.meets(&Square { half: 3.0, ..b.0 }, 0.0)), "{code}: an edge in a tower");
                }
                assert!(edges.iter().any(|b| b.2 == LEVEL_STAIR));
                for (k, b) in wares.iter().enumerate() {
                    assert!(PODIUMS.contains(&b.2) || b.2 == FOOTBRIDGE || !towers.iter().any(|o| o.0.meets(&b.0, 0.0)), "{code}: {} in a tower", b.2);
                    // (A footbridge is far narrower than its square: its landings are kept clear.)
                    assert!(b.2 == FOOTBRIDGE || !wares[..k].iter().any(|o| o.2 != FOOTBRIDGE && o.0.meets(&b.0, -0.2)), "{code}: {} in another", b.2);
                }
                let count = |k: u8| all.iter().filter(|b| b.2 == k).count();
                let deg = |p: Vec2| { let d = q.dir(p, r); format!("{:.5},{:.5}", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
                println!("{code}: {} lots, {} of them on a slab, of each kind {:?}, {} sites", l.lots.iter().filter(|o| l.m.central(plot(&l.m.avenues, o.middle()))).count(), slabs.len(), (TILE..=LEVEL_SEATS).map(count).collect::<Vec<_>>(), q.sites.len());
                for kind in MONUMENTS.into_iter().chain(SHOPS).chain([FOOTBRIDGE, QUAY, LEVEL_WALL, LEVEL_STAIR, LEVEL_SEATS]) {
                    if let Some(b) = all.iter().filter(|b| b.2 == kind).min_by(|a, b| a.0.c.length().total_cmp(&b.0.c.length())) {
                        println!("  {kind} {code}@{}", deg(b.0.c));
                    }
                }
            }
            println!("{code}: {with} centres of {} on a slab", all.len());
            if t.style.has_slab() {
                assert!((0.35..0.65).contains(&(with as f32 / all.len() as f32)), "{code}: {with} of {}", all.len());
            } else {
                assert_eq!(with, 0);
            }
        }
    }

    /// In the towns of glass nothing goes over the roofline but the towers of a centre of affairs, and the ports.
    #[test]
    fn glass_keeps_its_roofline() {
        let p = Preset::from_code("ECV-00000001").unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let (mut low, mut high) = (0, 0);
        for (_, n) in near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 40_000.0) {
            let q = plan(&t, r, n);
            let over = q.roofs.iter().filter(|b| (b.own >> 24) as u8 != STARPORT && b.tall > t.roofline + 0.1).count();
            assert!(q.roofs.len() < 1000 || !q.places.is_empty(), "{n:?}");
            if core(&t, n) { high += over } else { low += over }
        }
        assert!(low == 0 && high > 0, "{low} {high}");
    }

    /// The plates that hover: some on every world, few of them, each beside a tower and clear of all the rest. With
    /// AT=code (and NEAR): where they are, for a look at them.
    #[test]
    fn plates_hover_beside_towers() {
        let at = std::env::var("AT").ok();
        let [la, lo] = std::env::var("NEAR").map_or([12.0, 18.4], |s| [0, 1].map(|k| s.split(',').nth(k).unwrap().parse::<f64>().unwrap())).map(f64::to_radians);
        for code in at.as_deref().map_or(vec!["ECT-00000001", "ECC-00000001", "ECR-00000001", "ECI-00000002", "ECN-00000001", "ECM-00000001", "ECV-00000001", "ECF-00000001", "ECA-00000001"], |c| vec![c]) {
            let p = Preset::from_code(code).unwrap();
            let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
            let (mut plates, mut quarters, mut talls, mut most) = (0, 0, 0, [0, 0]);
            for (_, n) in near(&t, r, DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()), 20_000.0) {
                let q = plan(&t, r, n);
                let all: Vec<(Square, f32, f32, u8)> = q.batches.iter().filter(|b| b.what[2] == 0).flat_map(|b| {
                    let o = vec2(b.at[0], b.at[1]);
                    q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().map(move |s| (Square { c: o + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1, half: (s[1] & 0xffff) as f32 * 0.05, way: Vec2::from_angle((s[2] & 0xffff) as f32 * std::f32::consts::TAU / 65536.0) }, (s[1] >> 16) as f32 * 0.1, (s[2] >> 16) as i16 as f32 * 0.2, (s[3] >> 24) as u8))
                }).collect();
                let own: Vec<_> = all.iter().filter(|b| PLATES.contains(&b.3)).collect();
                for (k, (s, tall, lift, _)) in own.iter().enumerate() {
                    assert!(*lift > 160.0);
                    let round: Vec<_> = all.iter().filter(|b| b.2 == 0.0 && b.1 > *lift).collect();
                    assert!(!round.iter().any(|b| b.0.meets(s, 4.0)), "{code}: in a tower");
                    assert!(round.iter().any(|b| b.0.meets(s, 30.0)), "{code}: by itself");
                    assert!(!own[..k].iter().any(|b| b.0.meets(s, 5.0) && (b.2 - lift).abs() < tall + 20.0), "{code}: in another");
                    if at.is_some() {
                        // (From 110 m off, over its edge, the tower behind.)
                        let (from, to) = (q.dir(s.c + s.way.perp() * 95.0 + s.way * 60.0, r), q.dir(s.c, r));
                        let e = DVec3::Y.cross(from).normalize();
                        let heading = (to - from).dot(e).atan2((to - from).dot(from.cross(e))).to_degrees();
                        println!("{code}@{:.6},{:.6},{:.0},{heading:.0}: {:.0} m wide", from.y.asin().to_degrees(), from.x.atan2(from.z).to_degrees(), lift - DECK + 42.0, s.half * 2.0);
                    }
                }
                plates += own.len();
                quarters += 1;
                talls += all.iter().filter(|b| b.2 == 0.0 && b.1 > 330.0).count();
                most = [most[0].max(q.sites.len()), most[1].max(q.batches.len())];
            }
            println!("{code}: {plates} plates in {quarters} quarters, for {talls} towers over 330 m; most sites {}, batches {}", most[0], most[1]);
            assert!(at.is_some() || plates > quarters && plates < talls, "{code}: {plates}");
        }
    }

    /// Views of the works, from upwind and a little aside, those with the most smoke round them first: CODE@latitude,longitude,
    /// altitude,heading (AT=code, NEAR=latitude,longitude; look with --lean 80).
    #[test]
    #[ignore]
    fn works() {
        let code = std::env::var("AT").unwrap_or("ECI-00000002".into());
        let p = Preset::from_code(&code).unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let [la, lo] = std::env::var("NEAR").map_or([12.0, 18.4], |s| [0, 1].map(|k| s.split(',').nth(k).unwrap().parse::<f64>().unwrap())).map(f64::to_radians);
        let (mut all, mut quarters) = (Vec::new(), 0);
        for (_, n) in near(&t, r, DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()), 40_000.0) {
            let q = plan(&t, r, n);
            quarters += 1;
            for b in q.batches.iter().filter(|b| b.what[2] == 0) {
                for s in &q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize] {
                    let c = vec2(b.at[0], b.at[1]) + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1;
                    if matches!((s[3] >> 24) as u8, POWER | STACKS) {
                        all.push(((s[3] >> 24) as u8, q.dir(c, r)));
                    }
                }
            }
        }
        let round = |d: DVec3| all.iter().filter(|o| o.1.distance(d) * r < 2500.0).count();
        let mut best: Vec<_> = all.iter().filter(|o| o.0 == POWER).map(|o| (round(o.1), o.1)).collect();
        best.sort_by_key(|b| std::cmp::Reverse(b.0));
        println!("{code}: {} power plants, {} stacks in {quarters} quarters", best.len(), all.len() - best.len());
        for (n, d) in best.into_iter().take(3) {
            let (e, wind) = (DVec3::Y.cross(d).normalize(), -DVec3::new(0.8, 0.1, 0.6));
            let wind = (wind - d * wind.dot(d)).normalize();
            let from = (d + (wind.cross(d) * 1300.0 + wind * 250.0) / r).normalize();
            let heading = (d - from).dot(e).atan2((d - from).dot(d.cross(e))).to_degrees();
            println!("  {code}@{:.5},{:.5},420,{heading:.0}: {n} round it", from.y.asin().to_degrees(), from.x.atan2(from.z).to_degrees());
        }
    }

    /// The middle of a large piece of each trade, for a look at it: CODE@latitude,longitude,altitude
    /// (around NEAR, latitude,longitude).
    #[test]
    #[ignore]
    fn trades() {
        let code = std::env::var("AT").unwrap_or("ECT-00000001".into());
        let p = Preset::from_code(&code).unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let [la, lo] = std::env::var("NEAR").map_or([12.0, 18.4], |s| [0, 1].map(|k| s.split(',').nth(k).unwrap().parse::<f64>().unwrap())).map(f64::to_radians);
        let all = near(&t, r, DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()), 70_000.0);
        for trade in TRADES {
            // As much as there can be of the same all round.
            let best = all.iter().filter(|n| if trade == Trade::Affairs { core(&t, n.1) } else { leaning(&t, n.1)[0] == trade }).filter_map(|&(_, n)| {
                let l = lay_out(&t, r, n);
                let mut d = dice(&t, n, 999);
                (0..60).map(|_| vec2(d.range(-4500.0, 4500.0), d.range(-4500.0, 4500.0))).filter(|p| l.m.ground.inside(*p, 800.0)).map(|p| ((0..64).filter(|k| l.m.trade_at(p + Vec2::from_angle(*k as f32 * 2.4) * 280.0 * (*k as f32).sqrt()) == trade).count(), p)).max_by_key(|x| x.0).map(|(s, p)| (s, (l.at + (l.x * p.x as f64 + l.z * p.y as f64) / r).normalize()))
            }).max_by_key(|x| x.0);
            if trade == Trade::Port {
                // (Its starports, and the control towers around, with the radius of the world.)
                for &(_, n) in &all {
                    let q = plan(&t, r, n);
                    for b in q.batches.iter().filter(|b| b.what[2] == 0) {
                        for s in q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().filter(|s| matches!((s[3] >> 24) as u8, STARPORT | WATCH)) {
                            let c = vec2(b.at[0], b.at[1]) + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1;
                            let d = q.dir(c, r);
                            println!("{} {code}@{:.5},{:.5} {r}", if (s[3] >> 24) as u8 == STARPORT { "Starport" } else { "Watch" }, d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees());
                        }
                    }
                }
            }
            if let Some((s, d)) = best {
                println!("{trade:?} {code}@{:.4},{:.4} {s}/64", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees());
            }
        }
    }

    /// How much of the ground each trade has, how many starports there are, and how many towers rise over
    /// 600 metres, for all the styles.
    #[test]
    #[ignore]
    fn shares() {
        for code in ["ECT-00000001", "ECN-00000001", "ECM-00000001", "ECI-00000002", "ECV-00000001", "ECF-00000001", "ECA-00000001", "ECC-00000001", "ECR-00000001"] {
            let Ok(p) = Preset::from_code(code) else { continue };
            let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
            let all = near(&t, r, DVec3::new(0.3, 0.2, 0.9).normalize(), 110_000.0);
            let (mut share, mut ports, mut most, mut batches, mut places) = ([0.0f32; 9], 0, 0, 0, Vec::new());
            let (mut km, mut talls) = (0.0, 0);
            for &(_, n) in &all {
                let l = lay_out(&t, r, n);
                km += l.m.ground.area() * 1e-6;
                let mut d = dice(&t, n, 998);
                for _ in 0..200 {
                    let p = vec2(d.range(-7000.0, 7000.0), d.range(-7000.0, 7000.0));
                    if l.m.ground.inside(p, 0.0) {
                        share[l.m.trade_at(p) as usize] += 1.0;
                    }
                }
                let q = plan(&t, r, n);
                most = most.max(q.sites.len());
                batches = batches.max(q.batches.len());
                places.push(q.places.len());
                for b in q.batches.iter().filter(|b| b.what[2] == 0) {
                    for s in &q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize] {
                        ports += usize::from((s[3] >> 24) as u8 == STARPORT);
                        talls += usize::from((s[1] >> 16) as f32 * 0.1 > 600.0);
                    }
                }
            }
            let sum: f32 = share.iter().sum();
            places.sort();
            println!("{code}: {} quarters, trades {:?} %, starports {:.1} per 10 000 km2, over 600 m {:.0} per 1000 km2, most sites {most}, batches {batches}, places {} at least {}", all.len(), share.map(|s| (s / sum * 100.0).round()), ports as f32 / km * 1e4, talls as f32 / km * 1e3, places[places.len() / 2], places[0]);
        }
    }

    /// Where the wells are round a place, for a look at them.
    #[test]
    #[ignore]
    fn wells() {
        let v: Vec<String> = std::env::var("AT").unwrap_or("ECT-00000001,24.076,175.956".into()).split(',').map(|s| s.to_string()).collect();
        let p = Preset::from_code(&v[0]).unwrap();
        let (r, t) = (crate::ground::radius(&p), Temper::of(&p));
        let (la, lo) = (v[1].parse::<f64>().unwrap().to_radians(), v[2].parse::<f64>().unwrap().to_radians());
        let dir = DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos());
        for (_, n) in near(&t, r, dir, 25_000.0) {
            let q = plan(&t, r, n);
            let deg = |p: Vec2| { let d = q.dir(p, r); format!("{:.4},{:.4}", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees()) };
            for b in q.batches.iter().filter(|b| b.what[2] == 1 && (b.what[3] as i32) >> 16 != 0 && b.what[0] == 0) {
                println!("well {} ({:.0} m), {:.0} m away", deg(vec2(b.at[0], b.at[1])), 1.0 / b.lane[1], q.dir(vec2(b.at[0], b.at[1]), r).distance(dir) * r);
            }
            // Where to stand to look at some steps, from below, and which way that is.
            for b in q.batches.iter().filter(|b| b.what[2] == 0) {
                for s in q.sites[b.what[0] as usize..(b.what[0] + b.what[1]) as usize].iter().filter(|s| (s[3] >> 24) as u8 == STEPS) {
                    let c = vec2(b.at[0], b.at[1]) + vec2(s[0] as i16 as f32, (s[0] >> 16) as i16 as f32) * 0.1;
                    let up = -Vec2::from_angle((s[2] & 0xffff) as f32 * std::f32::consts::TAU / 65536.0).perp();
                    let (from, to) = (q.dir(c - up * 17.0 + up.perp() * 5.0, r), q.dir(c, r));
                    let e = DVec3::Y.cross(from).normalize();
                    let w = to - from;
                    println!("steps {},1.8,{:.0}, {:.0} m away", deg(c - up * 17.0 + up.perp() * 5.0), w.dot(e).atan2(w.dot(from.cross(e))).to_degrees(), from.distance(dir) * r);
                }
            }
            for s in q.places.iter().filter(|s| s.fine > 0.8) {
                println!("place {} fine {:.2}, {:.0} m away", deg(s.stand), s.fine, q.dir(s.stand, r).distance(dir) * r);
            }
        }
    }
}
