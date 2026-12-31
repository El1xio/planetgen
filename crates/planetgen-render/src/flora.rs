//! Meshes of the plants and boulders of the ground view (ground_trees.wgsl): one unit high,
//! standing at the origin, each in a full and a far version. A world draws eight of them at
//! most, the ones its flora is made of (`slots`). Crowns and grasses are cards: squares that carry
//! a picture of a spray of leaves (looks.rs), cut out along it.

use crate::looks;

/// Position, normal, part (0 wood, 1 leaves, 2 stone, 3 flesh of a fungus, 4 its gills, 5 moss,
/// 6 blades of grass and fronds, 7 crystal, 8 steam, 9 bladders and lanterns, 10 a card of foliage)
/// and light reaching there; on the cards, which tile of looks.rs x 2 + across it, and down it.
#[repr(C)]
#[derive(Clone, Copy, Debug, Default, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Vertex {
    pub pos: [f32; 3],
    pub normal: [f32; 3],
    pub part: [f32; 2],
    pub uv: [f32; 2],
}

/// Kinds of plants a world can have: the size of the lists of ground_plants.wgsl.
pub const KINDS: usize = 8;

/// The meshes, in the order of `Flora::parts`.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Form {
    Conifer,
    Broadleaf,
    Tall,
    Acacia,
    Shrub,
    Boulder,
    Vessel,
    Mushroom,
    Cluster,
    Coral,
    Cushion,
    Reeds,
    Cypress,
    Giant,
    Stump,
    Log,
    Poplar,
    Cherry,
    Fern,
    Snag,
    Crystal,
    Palm,
    Treefern,
    Windbent,
    Column,
    Stack,
    Kelp,
    Barnacle,
    Frill,
    Mangrove,
    Spikes,
    Pagoda,
    Balloon,
    Floater,
    Lily,
    Lotus,
    Geyser,
    Terrace,
    Lantern,
    Tuft,
    Gum,
    Spinifex,
    Mound,
    Parasol,
    Olive,
    Lavender,
    Saguaro,
    Candelabra,
    Agave,
    Barrel,
    Juniper,
    Hoodoo,
    Welwitschia,
    Dome,
    Pillar,
    PineClose,
    OliveClose,
    CypressClose,
    OakClose,
    ShrubClose,
    StoneClose,
    LavenderClose,
    GrassClose,
    PineMid,
    OliveMid,
    CypressMid,
    OakMid,
    ShrubMid,
    /// Pieces of the limestone coasts, set apart from the flora (`dig`).
    Cave,
    Tunnel,
    Feather,
    Tallgrass,
    Flowers,
    Aloe,
    Baobab,
    Aspen,
    Arch,
    Needles,
    Spire,
    Ghost,
    Senecio,
    /// Cushion and Lavender, light from kilometres away too.
    Moss,
    Heather,
    /// What grows and lies underfoot (`SMALL`).
    Sward,
    Posy,
    Fernlet,
    Herbs,
    Pebble,
    /// What hangs over the edges of the terraces of the towns to come.
    Ivy,
    /// The cypresses of gardens, thin as a flame.
    Flame,
    /// What stands in the cities.
    Block,
    Setback,
    Roundtower,
    Court,
    Lamp,
    Car,
    Needle,
}

/// What is sown round the feet of whoever stands on a world, in the order of the last lists of
/// ground_plants.wgsl: grass, flowers, ferns, low leafy plants, stones.
pub const SMALL: [Form; 5] = [Form::Sward, Form::Posy, Form::Fernlet, Form::Herbs, Form::Pebble];

pub const FORMS: [Form; 97] = {
    use Form::*;
    [
        Conifer, Broadleaf, Tall, Acacia, Shrub, Boulder, Vessel, Mushroom, Cluster, Coral, Cushion, Reeds, Cypress, Giant, Stump, Log, Poplar,
        Cherry, Fern, Snag, Crystal, Palm, Treefern, Windbent, Column, Stack, Kelp, Barnacle, Frill,
        Mangrove, Spikes, Pagoda, Balloon, Floater, Lily, Lotus, Geyser, Terrace, Lantern,
        Tuft, Gum, Spinifex, Mound,
        Parasol, Olive, Lavender, Saguaro, Candelabra, Agave, Barrel, Juniper, Hoodoo, Welwitschia, Dome, Pillar,
        PineClose, OliveClose, CypressClose, OakClose, ShrubClose, StoneClose, LavenderClose, GrassClose,
        PineMid, OliveMid, CypressMid, OakMid, ShrubMid, Cave, Tunnel,
        Feather, Tallgrass, Flowers, Aloe, Baobab, Aspen, Arch, Needles, Spire, Ghost, Senecio, Moss, Heather,
        Sward, Posy, Fernlet, Herbs, Pebble, Ivy, Flame,
        Block, Setback, Roundtower, Court, Lamp, Car, Needle,
    ]
};

/// The number of the city worlds, after those of `Preset::biota` (biota() in their shaders).
pub const CITY: u32 = planetgen_core::BIOTAS.len() as u32 + 1;

/// What grows on a world, by `Preset::biota`: ground_plants.wgsl sows these eight by their
/// rank, ground_trees.wgsl colours them. The first four are the large ones, 5 the stones.
pub fn slots(biota: u32) -> [Form; KINDS] {
    use Form::*;
    match biota {
        1 => [Vessel, Broadleaf, Vessel, Coral, Shrub, Boulder, Snag, Fern],
        2 => [Conifer, Broadleaf, Tall, Snag, Shrub, Boulder, Fern, Log],
        3 => [Conifer, Broadleaf, Reeds, Snag, Shrub, Boulder, Cushion, Log],
        4 => [Poplar, Broadleaf, Acacia, Cherry, Shrub, Boulder, Fern, Log],
        5 => [Mushroom, Cluster, Mushroom, Coral, Cushion, Boulder, Snag, Log],
        6 => [Conifer, Cherry, Cherry, Broadleaf, Shrub, Boulder, Log, Fern],
        7 => [Cushion, Cushion, Fern, Snag, Shrub, Boulder, Log, Coral],
        8 => [Cypress, Reeds, Broadleaf, Snag, Shrub, Boulder, Log, Fern],
        9 => [Conifer, Broadleaf, Cherry, Acacia, Shrub, Boulder, Log, Fern],
        10 => [Conifer, Broadleaf, Giant, Tall, Shrub, Boulder, Fern, Log],
        11 => [Stump, Log, Snag, Crystal, Shrub, Boulder, Stump, Log],
        12 => [Conifer, Broadleaf, Stack, Snag, Shrub, Boulder, Fern, Log],
        13 => [Windbent, Conifer, Stack, Snag, Shrub, Boulder, Cushion, Reeds],
        14 => [Cypress, Reeds, Kelp, Broadleaf, Shrub, Boulder, Snag, Fern],
        15 => [Treefern, Broadleaf, Conifer, Snag, Shrub, Boulder, Fern, Cushion],
        16 => [Broadleaf, Windbent, Kelp, Stack, Shrub, Boulder, Reeds, Frill],
        17 => [Broadleaf, Vessel, Kelp, Frill, Shrub, Boulder, Reeds, Coral],
        18 => [Column, Windbent, Conifer, Snag, Shrub, Boulder, Cushion, Fern],
        19 => [Broadleaf, Conifer, Kelp, Palm, Shrub, Boulder, Reeds, Stack],
        20 => [Barnacle, Windbent, Acacia, Stack, Shrub, Boulder, Cushion, Barnacle],
        21 => [Palm, Broadleaf, Coral, Tall, Shrub, Boulder, Cushion, Fern],
        22 => [Palm, Broadleaf, Tall, Stack, Shrub, Boulder, Fern, Log],
        23 => [Palm, Broadleaf, Coral, Windbent, Shrub, Boulder, Fern, Log],
        24 => [Mangrove, Tall, Palm, Snag, Shrub, Boulder, Fern, Spikes],
        25 => [Tall, Broadleaf, Treefern, Stack, Shrub, Boulder, Fern, Frill],
        26 => [Broadleaf, Tall, Palm, Snag, Shrub, Boulder, Fern, Log],
        27 => [Mushroom, Pagoda, Cluster, Treefern, Cushion, Boulder, Coral, Frill],
        28 => [Broadleaf, Treefern, Balloon, Floater, Shrub, Boulder, Fern, Frill],
        29 => [Lily, Lotus, Reeds, Cypress, Shrub, Boulder, Palm, Fern],
        30 => [Tall, Treefern, Crystal, Broadleaf, Shrub, Boulder, Fern, Crystal],
        31 => [Windbent, Broadleaf, Log, Snag, Shrub, Boulder, Fern, Reeds],
        32 => [Tall, Palm, Treefern, Geyser, Shrub, Boulder, Fern, Terrace],
        33 => [Vessel, Lantern, Cluster, Treefern, Frill, Boulder, Coral, Fern],
        34 => [Acacia, Snag, Palm, Stack, Shrub, Boulder, Tuft, Log],
        35 => [Palm, Broadleaf, Acacia, Reeds, Shrub, Boulder, Tuft, Fern],
        36 => [Gum, Acacia, Mound, Snag, Shrub, Boulder, Spinifex, Log],
        37 => [Juniper, Snag, Hoodoo, Stack, Shrub, Boulder, Tuft, Agave],
        38 => [Acacia, Candelabra, Welwitschia, Snag, Shrub, Boulder, Tuft, Cushion],
        39 | 46 => [Parasol, Olive, Poplar, Broadleaf, Shrub, Boulder, Lavender, Tuft],
        40 => [Juniper, Snag, Hoodoo, Log, Shrub, Boulder, Tuft, Stump],
        41 => [Saguaro, Candelabra, Barrel, Agave, Cushion, Boulder, Tuft, Shrub],
        42 => [Juniper, Acacia, Hoodoo, Snag, Shrub, Boulder, Tuft, Agave],
        43 => [Crystal, Acacia, Candelabra, Agave, Shrub, Boulder, Tuft, Crystal],
        44 => [Pillar, Dome, Geyser, Terrace, Cushion, Boulder, Fern, Column],
        45 => [Coral, Barnacle, Frill, Acacia, Shrub, Boulder, Tuft, Cushion],
        47 => [Broadleaf, Poplar, Feather, Conifer, Shrub, Boulder, Flowers, Cushion],
        48 => [Broadleaf, Cherry, Tallgrass, Reeds, Shrub, Boulder, Flowers, Tuft],
        49 => [Acacia, Aloe, Feather, Mound, Shrub, Boulder, Tuft, Candelabra],
        50 => [Acacia, Baobab, Feather, Snag, Shrub, Boulder, Palm, Mound],
        51 => [Aspen, Conifer, Tallgrass, Aspen, Shrub, Boulder, Flowers, Fern],
        52 => [Juniper, Conifer, Feather, Arch, Shrub, Boulder, Hoodoo, Broadleaf],
        53 => [Juniper, Broadleaf, Feather, Conifer, Shrub, Boulder, Agave, Cushion],
        54 => [Juniper, Broadleaf, Feather, Needles, Shrub, Boulder, Flowers, Tuft],
        55 => [Tall, Palm, Tallgrass, Mangrove, Shrub, Boulder, Reeds, Mound],
        56 => [Olive, Aspen, Feather, Needles, Shrub, Boulder, Flowers, Cushion],
        57 => [Broadleaf, Juniper, Feather, Conifer, Shrub, Boulder, Flowers, Treefern],
        58 => [Treefern, Tall, Feather, Palm, Shrub, Boulder, Reeds, Log],
        59 | 60 => [Needles, Conifer, Feather, Needles, Shrub, Boulder, Flowers, Cushion],
        61 => [Conifer, Geyser, Feather, Terrace, Shrub, Boulder, Flowers, Cushion],
        62 => [Spire, Aspen, Feather, Snag, Shrub, Boulder, Flowers, Moss],
        63 => [Ghost, Spire, Feather, Snag, Shrub, Boulder, Flowers, Moss],
        64 => [Senecio, Olive, Feather, Aloe, Shrub, Boulder, Flowers, Moss],
        65 => [Parasol, Conifer, Feather, Snag, Shrub, Boulder, Heather, Log],
        66 => [Conifer, Aspen, Feather, Snag, Shrub, Boulder, Heather, Fern],
        CITY => [Block, Setback, Roundtower, Court, Broadleaf, Lamp, Car, Needle],
        _ => [Conifer, Broadleaf, Tall, Acacia, Shrub, Boulder, Fern, Log],
    }
}

/// The same eight at arm's length, on the world one can walk on (`Preset::biota` 46); never drawn
/// on the others.
pub fn close(biota: u32) -> [Form; KINDS] {
    use Form::*;
    if biota == planetgen_core::PROVENCE { [PineClose, OliveClose, CypressClose, OakClose, ShrubClose, StoneClose, LavenderClose, GrassClose] } else { slots(biota) }
}

/// Between the two, on the same world: sprays of leaves rather than balls.
pub fn middle(biota: u32) -> [Form; KINDS] {
    use Form::*;
    if biota == planetgen_core::PROVENCE { [PineMid, OliveMid, CypressMid, OakMid, ShrubMid, Boulder, Lavender, Tuft] } else { slots(biota) }
}

/// All the meshes in one pair of buffers.
#[derive(Default)]
pub struct Flora {
    pub vertices: Vec<Vertex>,
    pub indices: Vec<u32>,
    /// First index, index count and base vertex of form x 2 + far.
    pub parts: Vec<(u32, u32, i32)>,
    /// The same of each form between near and far: as near, with fewer leaves.
    pub between: Vec<(u32, u32, i32)>,
    /// And of each from kilometres away: a crown is one ball.
    pub distant: Vec<(u32, u32, i32)>,
    /// How far from its foot each form reaches, whichever of its meshes it is (heights).
    pub reach: Vec<f32>,
    /// How far from its foot it stands in one's way, at about eye level (heights). (Sheets of
    /// grass, which one walks through, are over 1.6: their spread.)
    pub girth: Vec<f32>,
}

type V3 = [f32; 3];
/// Not on a card.
const NONE: Vertex = Vertex { pos: [0.0; 3], normal: [0.0; 3], part: [0.0; 2], uv: [0.0; 2] };

fn add(a: V3, b: V3) -> V3 {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}
fn scale(a: V3, k: f32) -> V3 {
    a.map(|x| x * k)
}
fn norm(a: V3) -> V3 {
    let l = (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt().max(1e-6);
    a.map(|x| x / l)
}
/// 0..1, always the same for the same numbers.
fn rnd(a: u32, b: u32) -> f32 {
    let mut v = a.wrapping_mul(0x9E37_79B9) ^ b.wrapping_mul(0x85EB_CA6B).wrapping_add(0x1234_5677);
    v ^= v >> 15;
    v = v.wrapping_mul(0x2C1B_3C6D);
    v ^= v >> 12;
    v = v.wrapping_mul(0x297A_2D39);
    v ^= v >> 15;
    (v >> 8) as f32 / 16_777_216.0
}

/// Unit icosphere.
fn ico(sub: u32) -> (Vec<V3>, Vec<[u32; 3]>) {
    let t = (1.0 + 5f32.sqrt()) / 2.0;
    let mut v: Vec<V3> = [
        [-1.0, t, 0.0], [1.0, t, 0.0], [-1.0, -t, 0.0], [1.0, -t, 0.0], [0.0, -1.0, t], [0.0, 1.0, t],
        [0.0, -1.0, -t], [0.0, 1.0, -t], [t, 0.0, -1.0], [t, 0.0, 1.0], [-t, 0.0, -1.0], [-t, 0.0, 1.0],
    ]
    .map(norm)
    .to_vec();
    let mut f: Vec<[u32; 3]> = vec![
        [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
        [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
    ];
    for _ in 0..sub {
        let mut seen = std::collections::HashMap::new();
        let mut out = Vec::with_capacity(f.len() * 4);
        for [a, b, c] in f {
            let mut mid = |i: u32, j: u32| {
                *seen.entry((i.min(j), i.max(j))).or_insert_with(|| {
                    v.push(norm(add(v[i as usize], v[j as usize])));
                    v.len() as u32 - 1
                })
            };
            let (x, y, z) = (mid(a, b), mid(b, c), mid(c, a));
            out.extend([[a, x, z], [b, y, x], [c, z, y], [x, y, z]]);
        }
        f = out;
    }
    (v, f)
}

/// Leaves drawn one by one over the balls of foliage: how many to a ball, their length and width
/// (plant heights), how much they stick out, and the size left to the ball.
#[derive(Clone, Copy)]
struct Leaves {
    n: u32,
    long: f32,
    wide: f32,
    out: f32,
    heart: f32,
    /// Leaves of a crown (part 1, a little more across them) sized by the ball they are on; else
    /// those of the worlds seen up close (part 6).
    crown: bool,
}

std::thread_local! {
    /// Balls of foliage made so far.
    static BALLS: std::cell::Cell<u32> = const { std::cell::Cell::new(0) };
    /// Whether the plants are made for the middle distance: fewer leaves on simpler balls.
    static SPARE: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// Whether they are made to be seen from kilometres away.
    static BLOB: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// Whether every piece is there, but cut as simply as can be: from kilometres away too.
    static ROUGH: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// The tile of the cards of the crowns.
    static TILE: std::cell::Cell<u32> = const { std::cell::Cell::new(looks::SPRAY) };
    static DRESS: std::cell::Cell<Option<Leaves>> = const { std::cell::Cell::new(None) };
    /// Whether they are made to be seen from a few steps: wood is rounder then.
    static NEAR: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// Whether its heads of leaves are loose, sprays sticking out all round (`shrub`).
    static LOOSE: std::cell::Cell<bool> = const { std::cell::Cell::new(false) };
    /// The balls of leaves of the plant being made: middle and half-sizes (`shaded`).
    static MASS: std::cell::RefCell<Vec<(V3, V3)>> = const { std::cell::RefCell::new(Vec::new()) };
}

/// A plant with its leaves on.
fn dressed(l: Leaves, plant: impl FnOnce() -> Mesh) -> Mesh {
    DRESS.set(Some(l));
    MASS.with_borrow_mut(Vec::clear);
    let mut m = plant();
    DRESS.set(None);
    if l.crown { m.shaded(); }
    m
}

/// A tree or a bush: cards of leaves in place of smooth balls, fewer and wider from afar.
fn leafy(far: bool, tile: u32, plant: impl Fn(bool) -> Mesh) -> Mesh {
    TILE.set(tile);
    BALLS.set(0);
    // (Once for nothing, to count its balls.)
    let _ = plant(far);
    let blob = BLOB.get();
    let cards = |n: u32, long: f32, heart: f32| Leaves { n, long, wide: long, out: 0.7, heart, crown: true };
    if blob {
        let mut m = plant(true);
        if BALLS.get() == 0 {
            // Conifers: a bough stood on end has their very shape.
            let wide = m.v.iter().map(|v| v.pos[0].hypot(v.pos[2])).fold(0.0f32, f32::max) * 1.25;
            m = Mesh::default();
            for k in 0..2 {
                let (s, c) = (k as f32 * 1.571 + 0.3).sin_cos();
                m.card([0.0, 0.50, 0.0], [c * wide, 0.0, s * wide], [0.0, 0.53, 0.0], [0.0, 0.2, 0.0], [wide, 0.8, wide], 0.50, k == 1);
            }
            m.card([0.0, 0.34, 0.0], [wide * 0.85, 0.02, 0.0], [0.0, 0.05, wide * 0.85], [0.0, 0.0, 0.0], [wide, 0.5, wide], 0.42, false);
            return m;
        }
        let crown = || m.v.iter().filter(|v| v.part[0] == 1.0).map(|v| v.pos);
        let lo = crown().fold([9.0f32; 3], |a, b| [a[0].min(b[0]), a[1].min(b[1]), a[2].min(b[2])]);
        let hi = crown().fold([-9.0f32; 3], |a, b| [a[0].max(b[0]), a[1].max(b[1]), a[2].max(b[2])]);
        m = Mesh::default();
        TILE.set(looks::CROWN);
        m.head(scale(add(lo, hi), 0.5), scale(add(hi, scale(lo, -1.0)), 0.5), 77);
        return m;
    }
    let balls = BALLS.get().max(1);
    if far {
        // (Bare, but for the balls: each a few cards.)
        return dressed(cards((36 / balls).clamp(4, 13), 0.86, 0.0), || plant(true)).no_higher();
    }
    // As many leaves to each tree, however many balls make up its crown.
    let n = if SPARE.get() { (120 / balls).clamp(4, 20) } else { (360 / balls).clamp(9, 56) };
    let long = (if SPARE.get() { 10.0 } else { 17.0 } / n as f32).sqrt().clamp(0.52, 1.05);
    dressed(cards(n, long, if SPARE.get() { 0.66 } else { 0.58 }), || plant(false)).no_higher()
}

#[derive(Default)]
struct Mesh {
    v: Vec<Vertex>,
    i: Vec<u32>,
}

impl Mesh {
    /// A knobbly ball: a mass of leaves (`part` 1) or a boulder (2).
    fn ball(&mut self, at: V3, r: V3, sub: u32, knobs: f32, part: f32, seed: u32) {
        let mut r = r;
        let first = self.i.len();
        BALLS.set(BALLS.get() + (part == 1.0) as u32);
        if let Some(l) = DRESS.get().filter(|_| part == 1.0) {
            MASS.with_borrow_mut(|b| b.push((at, r)));
            if l.crown { self.sprays(at, r, l, seed) } else { self.foliage(at, r, l, seed) }
            if l.heart <= 0.0 {
                return;
            }
            // What is left behind the leaves: the dark heart of the crown.
            r = r.map(|x| x * l.heart * if LOOSE.get() { 0.66 } else { 1.0 });
        }
        let shade = match DRESS.get().filter(|_| part == 1.0) {
            Some(l) if l.crown => 0.34,
            Some(_) => 0.30,
            None => 1.0,
        };
        let (vs, fs) = ico(if part == 1.0 && DRESS.get().is_some_and(|l| l.crown) { 0 } else { rough(sub, 0) });
        let base = self.v.len() as u32;
        for (k, d) in vs.iter().enumerate() {
            let s = 1.0 + knobs * (rnd(seed, k as u32) - 0.5) * 2.0;
            let pos = add(at, [d[0] * r[0] * s, d[1] * r[1] * s, d[2] * r[2] * s]);
            let normal = norm([d[0] / r[0], d[1] / r[1], d[2] / r[2]]);
            // The undersides and the heart of the crown get little light.
            let light = (0.55 + 0.45 * d[1]).clamp(0.12, 1.0) * shade;
            self.v.push(Vertex { pos, normal, part: [part, light], ..NONE });
        }
        self.i.extend(fs.iter().flatten().map(|k| k + base));
        if DRESS.get().is_some_and(|l| l.crown) && part == 1.0 {
            // The ball before its leaves: most of those behind it are then never coloured.
            self.i[first..].rotate_right(fs.len() * 3);
            // (Seen through the leaves, not round them.)
        }
    }

    /// A cone frustum between two points.
    fn limb(&mut self, a: V3, b: V3, ra: f32, rb: f32, n: u32) {
        if n >= 5 && a[1] < 0.0 && ra >= 0.02 && !ROUGH.get() && !BLOB.get() {
            self.trunk(a, b, ra, rb);
            return;
        }
        let n = rough(n, 3);
        let base = self.v.len() as u32;
        for (p, r) in [(a, ra), (b, rb)] {
            for k in 0..n {
                let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                self.v.push(Vertex { pos: [p[0] + c * r, p[1], p[2] + s * r], normal: [c, 0.15, s], part: [0.0, 0.7], ..NONE });
            }
        }
        for k in 0..n {
            let j = (k + 1) % n;
            self.i.extend([k, j, k + n, j, j + n, k + n].map(|x| x + base));
        }
    }

    /// A trunk, seen from its foot: roots that spread over the ground and into it, then it tapers and
    /// sways a little on its way up. (Heights at the foot go by its girth, from the ground on: what is
    /// under it only fills the slopes.)
    fn trunk(&mut self, a: V3, b: V3, ra: f32, rb: f32) {
        use std::f32::consts::TAU;
        let sides = if SPARE.get() { 12 } else { 20 };
        let base = self.v.len() as u32;
        let high = b[1];
        // Height, girth, how far the roots stand out of it, light.
        let foot = [(a[1], 1.45, 1.65, 0.40), (0.0, 1.30, 1.25, 0.42), (ra * 0.30, 1.18, 0.72, 0.52), (ra * 0.85, 1.09, 0.36, 0.62), (ra * 1.8, 1.02, 0.18, 0.72), (ra * 3.4, 0.98, 0.09, 0.75)];
        let from = (ra * 3.4).min(high * 0.4);
        let end = rb / ra;
        // (That of a conifer goes up into the dark of its boughs; the others: `shaded`.)
        let lit = |y: f32| if BALLS.get() == 0 && high > 0.45 { 0.08 + 0.62 * (-(y - 0.05).max(0.0) * 11.0).exp() } else { 0.72 };
        // (Thick trunks do not spread as much more.)
        let spread = (0.034 / ra).min(1.0).powf(1.3);
        let cuts = if SPARE.get() { 4 } else { 6 };
        let up = (1..=cuts).map(|k| {
            let t = k as f32 / cuts as f32;
            let y = from + (high - from) * t;
            (y, 0.98 + (end - 0.98) * t.powf(1.25), 0.09 * (1.0 - t), lit(y))
        });
        let steps: Vec<_> = foot.iter().map(|&(y, w, r, l)| (y.min(from), w, r, f32::min(l, lit(y)))).chain(up).collect();
        let seed = (ra * 9000.0) as u32;
        // Five roots, none like the next.
        let roots = [0, 1, 2, 3, 4].map(|k| ((k as f32 + 0.62 * (rnd(seed + 17, k) - 0.5)) / 5.0 * TAU, 0.55 + 0.75 * rnd(seed + 18, k), 0.22 + 0.10 * rnd(seed + 19, k)));
        let stands = |turn: f32| {
            roots.iter().map(|&(at, long, wide)| {
                let d = ((turn - at + TAU * 1.5).rem_euclid(TAU) - TAU * 0.5) / wide;
                long * (-d * d).exp()
            }).sum::<f32>()
        };
        let radius = |j: usize, turn: f32| {
            let (y, wide, root, _) = steps[j];
            let knots = 0.035 * (turn * 3.0 + y * 31.0).sin() + 0.025 * (turn * 5.0 - y * 47.0 + 1.3).sin();
            ra * 0.68 * (wide * (1.0 + knots) + root * spread * stands(turn))
        };
        for (j, &(y, _, _, light)) in steps.iter().enumerate() {
            let t = ((y - a[1]) / (b[1] - a[1])).clamp(0.0, 1.0);
            let sway = ra * 0.27 * ((t * 6.0 + ra * 90.0).sin() + 0.25 * (t * 11.0).sin()) * (t * (1.0 - t) * 4.0);
            let at = [a[0] + (b[0] - a[0]) * t + sway, y, a[2] + (b[2] - a[2]) * t - sway * 0.6];
            let (k0, k1) = (j.saturating_sub(1), (j + 1).min(steps.len() - 1));
            for k in 0..=sides {
                let turn = (k % sides) as f32 / sides as f32 * TAU;
                let (s, c) = turn.sin_cos();
                let r = radius(j, turn);
                let bend = (radius(j, turn + 0.08) - radius(j, turn - 0.08)) / 0.16 / r;
                let rise = (radius(k0, turn) - radius(k1, turn)) / (steps[k1].0 - steps[k0].0).max(1e-4);
                let normal = norm([c + s * bend, rise.clamp(-0.5, 2.0), s - c * bend]);
                // (Darker between two roots.)
                let shut = if j < 4 { 0.72 + 0.28 * stands(turn).min(1.0) } else { 1.0 };
                self.v.push(Vertex { pos: [at[0] + c * r, y, at[2] + s * r], normal, part: [0.0, light * shut], uv: wound(k as f32 / sides as f32 * TAU * ra * 0.72, y) });
            }
        }
        for j in 0..steps.len() as u32 - 1 {
            for k in 0..sides {
                let (p, q) = (j * (sides + 1) + k, (j + 1) * (sides + 1) + k);
                self.i.extend([p, p + 1, q, p + 1, q + 1, q].map(|x| x + base));
            }
        }
    }

    /// A branch that bends on its way: out of the trunk first, then up into the leaves.
    fn arm(&mut self, a: V3, b: V3, ra: f32, rb: f32, n: u32, light: f32, seed: u32) {
        let steps = if ROUGH.get() || BLOB.get() { 1 } else if SPARE.get() { 2 } else { 4 };
        let long = (0..3).map(|k| (b[k] - a[k]).powi(2)).sum::<f32>().sqrt();
        // (Hardly down: it would come out of the trunk as a knot seen from below.)
        let bow = [(rnd(seed, 1) - 0.5) * 0.34 * long, -0.05 * long, (rnd(seed, 2) - 0.5) * 0.34 * long];
        let at = |t: f32| {
            let kink = 0.05 * long * (t * 9.0 + seed as f32).sin() * t * (1.0 - t) * 2.0;
            [0, 1, 2].map(|k| a[k] + (b[k] - a[k]) * t + bow[k] * 4.0 * t * (1.0 - t) + kink)
        };
        for k in 0..steps {
            let (t0, t1) = (k as f32 / steps as f32, (k + 1) as f32 / steps as f32);
            self.bough(at(t0), at(t1), ra + (rb - ra) * t0.sqrt(), ra + (rb - ra) * t1.sqrt(), n, 0.0, light + (0.70 - light) * (1.0 - t0) * (1.0 - t0));
        }
    }

    /// A drooping skirt of branches: a tier of a conifer.
    fn skirt(&mut self, y: f32, top: f32, r: f32, n: u32, seed: u32) {
        let r = if DRESS.get().is_some_and(|l| l.crown) {
            // Boughs all round, each a card folded along its middle, drooping towards its tip.
            let boughs = if BLOB.get() { 4 } else if n <= 6 { 4 } else if SPARE.get() { 6 } else { 11 };
            for k in 0..boughs {
                let a = |j: u32| rnd(seed * 7 + 501 + j, k);
                let (s, c) = ((k as f32 + 0.35 * a(0)) / boughs as f32 * std::f32::consts::TAU + seed as f32 * 2.4).sin_cos();
                let long = r * (0.86 + 0.62 * a(2));
                let from = y + (top - y) * 0.42 * a(3);
                let wide = long * std::f32::consts::PI / boughs as f32 * if boughs < 8 { 1.30 } else { 1.30 };
                let wide = wide.min(long * 0.75);
                let drop = long * (0.30 + 0.25 * a(4)) + (from - y) * 0.6;
                let steps = if boughs < 6 { 1 } else { 2 };
                let base = self.v.len() as u32;
                let tile = 2.0 * looks::BOUGH as f32;
                for j in 0..=steps {
                    let t = j as f32 / steps as f32;
                    let mid = [c * long * t, from - drop * t * (0.45 + 0.55 * t), s * long * t];
                    for side in [-1.0f32, 0.0, 1.0] {
                        let pos = add(mid, [-s * wide * side, -0.30 * wide * side.abs(), c * wide * side]);
                        let normal = norm([c * 0.60 - s * side * 0.45, 0.80, s * 0.60 + c * side * 0.45]);
                        self.v.push(Vertex { pos, normal, part: [10.0, 0.30 + 0.70 * t], uv: [tile + 0.5 + 0.48 * side, 0.99 - 0.98 * t] });
                    }
                }
                for j in 0..steps {
                    let q = base + j * 3;
                    self.i.extend([0, 1, 3, 1, 4, 3, 1, 2, 4, 2, 5, 4].map(|x| x + q));
                }
            }
            if BLOB.get() || n <= 6 {
                return;
            }
            // What is left behind them: the dark heart of the tree.
            r * 0.34
        } else {
            r
        };
        let deep = if DRESS.get().is_some_and(|l| l.crown) { 0.25 } else { 1.0 };
        let base = self.v.len() as u32;
        self.v.push(Vertex { pos: [0.0, top, 0.0], normal: [0.0, 1.0, 0.0], part: [1.0, 0.75 * deep], ..NONE });
        for k in 0..n {
            // Branch tips and the gaps between them.
            let tip = k % 2 == 0;
            let rr = r * if tip { 0.88 + 0.24 * rnd(seed, k) } else { 0.62 };
            let (s, c) = ((k as f32 + 0.35 * rnd(seed + 9, k)) / n as f32 * std::f32::consts::TAU).sin_cos();
            let yy = y + if tip { -0.02 } else { 0.022 };
            self.v.push(Vertex { pos: [c * rr, yy, s * rr], normal: norm([c, 0.65, s]), part: [1.0, deep * if tip { 1.0 } else { 0.35 }], ..NONE });
        }
        for k in 0..n {
            self.i.extend([base, base + 1 + (k + 1) % n, base + 1 + k]);
        }
    }
}

/// Where the bark lies on a piece of wood: round it and along it (heights). The shader tells it from
/// wood that has none by the 8 (`vs_plant`).
fn wound(round: f32, along: f32) -> [f32; 2] {
    [round, 8.0 + along]
}

/// How many sides or steps a piece is cut into: `few` at most where it is drawn roughly.
fn rough(n: u32, few: u32) -> u32 {
    if ROUGH.get() { n.min(few) } else { n }
}

/// A vector of length 1 across `d`, and the one across both.
fn across(d: V3) -> (V3, V3) {
    let a = if d[1].abs() > 0.9 { [1.0, 0.0, 0.0] } else { [0.0, 1.0, 0.0] };
    let u = norm(cross(a, d));
    (u, cross(d, u))
}

fn cross(a: V3, b: V3) -> V3 {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

impl Mesh {
    /// A branch in any direction, round whatever way it leans.
    fn bough(&mut self, a: V3, b: V3, ra: f32, rb: f32, n: u32, part: f32, light: f32) {
        let n = if NEAR.get() && part == 0.0 && n > 3 && ra >= 0.02 { n.max(9) } else { rough(n, 3) };
        let base = self.v.len() as u32;
        let way = norm(add(b, scale(a, -1.0)));
        let (u, w) = across(way);
        // (One runs a little into the next, or they would gape at the elbows.)
        let (a, b) = if part == 0.0 { (add(a, scale(way, -0.45 * ra)), add(b, scale(way, 0.45 * rb))) } else { (a, b) };
        let long = (0..3).map(|k| (b[k] - a[k]).powi(2)).sum::<f32>().sqrt();
        for (p, r, y) in [(a, ra, 0.0), (b, rb, long)] {
            for k in 0..=n {
                let (s, c) = ((k % n) as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                let normal = add(scale(u, c), scale(w, s));
                let uv = if part == 0.0 { wound(k as f32 / n as f32 * std::f32::consts::TAU * ra, a[1] + y) } else { [0.0; 2] };
                self.v.push(Vertex { pos: add(p, scale(normal, r)), normal, part: [part, light], uv });
            }
        }
        for k in 0..n {
            self.i.extend([k, k + 1, k + n + 1, k + 1, k + n + 2, k + n + 1].map(|x| x + base));
        }
    }

    /// A surface of revolution: (radius, height, part, light) from ring to ring, a little uneven.
    fn lathe(&mut self, at: V3, rings: &[(f32, f32, f32, f32)], n: u32, wobble: f32, seed: u32) {
        // (The caps of the fungi must stay round.)
        let n = rough(n, if rings.iter().any(|r| r.2 == 3.0) { 8 } else { 5 });
        // (A stem one stands beside is round.)
        let n = if NEAR.get() && n >= 6 && rings[0].2 == 0.0 { n.max(15) } else { n };
        let base = self.v.len() as u32;
        let m = rings.len();
        for (j, &(r, y, part, light)) in rings.iter().enumerate() {
            let (r0, y0, ..) = rings[j.saturating_sub(1)];
            let (r1, y1, ..) = rings[(j + 1).min(m - 1)];
            // Outwards from the profile, seen from outside as it goes up.
            let (nr, ny) = (y1 - y0, r0 - r1);
            for k in 0..n {
                let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                let q = r * (1.0 + wobble * (rnd(seed, k) - 0.5) * 2.0);
                self.v.push(Vertex { pos: add(at, [c * q, y, s * q]), normal: norm([c * nr, ny, s * nr]), part: [part, light], ..NONE });
            }
        }
        for j in 0..m as u32 - 1 {
            for k in 0..n {
                let l = (k + 1) % n;
                let (a, b) = (j * n, (j + 1) * n);
                self.i.extend([a + k, a + l, b + k, a + l, b + l, b + k].map(|x| x + base));
            }
        }
    }

    /// A blade that bends over: `seg` quads from the foot to the tip.
    fn blade(&mut self, at: V3, dir: f32, reach: f32, top: f32, droop: f32, width: f32, seg: u32) {
        let seg = rough(seg, 2);
        let base = self.v.len() as u32;
        let (s, c) = dir.sin_cos();
        for k in 0..=seg {
            let t = k as f32 / seg as f32;
            let out = reach * t;
            let y = top * t - droop * t * t;
            let w = width * (0.35 + 2.4 * t * (1.0 - t)) * if k == seg { 0.15 } else { 1.0 };
            for side in [-1.0f32, 1.0] {
                self.v.push(Vertex { pos: add(at, [c * out - s * w * side, y, s * out + c * w * side]), normal: norm([-c * 0.4, 1.0, -s * 0.4]), part: [6.0, 0.35 + 0.65 * t], ..NONE });
            }
        }
        for k in 0..seg {
            let a = base + k * 2;
            self.i.extend([a, a + 1, a + 2, a + 1, a + 3, a + 2]);
        }
    }

    /// A mushroom: stem, gills, cap.
    fn fungus(&mut self, at: V3, height: f32, cap: f32, dome: f32, n: u32, seed: u32) {
        let y = |t: f32| height * t;
        let stem = cap * 0.2;
        let brim = height - dome;
        if n <= 8 {
            // From afar: a post under a hat.
            self.lathe(at, &[(stem * 1.3, -0.06, 3.0, 0.4), (stem * 0.8, brim + dome * 0.2, 3.0, 0.4)], n, 0.0, seed);
            self.lathe(at, &[(cap, brim, 3.0, 0.75), (cap * 0.7, brim + dome * 0.7, 3.0, 1.0), (0.001, height, 3.0, 1.0)], n, 0.05, seed);
            return;
        }
        if ROUGH.get() {
            // The same colours from foot to top, in fewer rings.
            self.lathe(at, &[(stem * 1.3, -0.06, 0.0, 0.4), (stem * 0.8, brim, 0.0, 0.4)].map(|(r, y, _, l)| (r, y, 3.0, l)), 4, 0.0, seed);
            self.lathe(at, &[(cap, brim, 3.0, 0.8), (cap * 0.9, brim + dome * 0.42, 3.0, 0.95), (cap * 0.55, brim + dome * 0.82, 3.0, 1.0), (0.001, height, 3.0, 1.0)], n, 0.05, seed + 1);
            return;
        }
        self.lathe(at, &[(stem * 1.5, -0.06, 3.0, 0.35), (stem, y(0.25), 3.0, 0.55), (stem * 0.8, y(0.8), 3.0, 0.4)], n.min(16), 0.04, seed);
        self.lathe(
            at,
            &[
                (stem * 0.8, brim + dome * 0.2, 4.0, 0.2),
                (cap * 0.96, brim - dome * 0.08, 4.0, 0.5),
                (cap, brim, 3.0, 0.8),
                (cap * 0.9, brim + dome * 0.42, 3.0, 0.95),
                (cap * 0.62, brim + dome * 0.78, 3.0, 1.0),
                (cap * 0.25, brim + dome * 0.97, 3.0, 1.0),
                (0.001, brim + dome, 3.0, 1.0),
            ],
            n,
            0.05,
            seed + 1,
        );
    }

    /// Branches that fork again and again; `tip` is called at each end.
    #[allow(clippy::too_many_arguments)]
    fn fork(&mut self, at: V3, dir: V3, len: f32, r: f32, depth: u32, spread: f32, part: f32, seed: u32, tips: &mut Vec<V3>) {
        let to = add(at, scale(dir, len));
        self.bough(at, to, r, r * 0.68, if depth > 1 { 5 } else { 3 }, part, 0.75);
        if depth == 0 {
            tips.push(to);
            return;
        }
        let (u, w) = across(dir);
        let a = rnd(seed, 1) * std::f32::consts::TAU;
        for k in 0..2 {
            let (s, c) = (a + k as f32 * std::f32::consts::PI + rnd(seed, 2 + k) * 0.8).sin_cos();
            let bend = spread * (0.7 + 0.6 * rnd(seed, 5 + k));
            let d = norm(add(dir, scale(add(scale(u, c), scale(w, s)), bend)));
            self.fork(to, d, len * (0.68 + 0.16 * rnd(seed, 8 + k)), r * 0.68, depth - 1, spread, part, seed * 2 + 1 + k, tips);
        }
    }

    /// Stretched so that it stands exactly one high.
    fn no_higher(mut self) -> Self {
        let top = self.v.iter().map(|v| v.pos[1]).fold(0.0f32, f32::max);
        for v in self.v.iter_mut().filter(|_| top > 1.12) {
            v.pos[1] *= 1.12 / top;
        }
        self
    }

    /// As high as it should be.
    fn one_high(mut self) -> Self {
        let top = self.v.iter().fold(1e-3f32, |t, v| t.max(v.pos[1]));
        for v in &mut self.v {
            v.pos = scale(v.pos, 1.0 / top);
        }
        self
    }
}

/// Forks like the vessels of an eye, a tuft of leaves at the end of each.
fn vessel(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let mut tips = Vec::new();
    m.fork([0.0, -0.06, 0.0], [0.03, 1.0, 0.0], 0.34, 0.034, if far { 2 } else { 5 }, 0.62, 0.0, 3, &mut tips);
    for (k, t) in tips.iter().enumerate() {
        let r = if far { 0.17 } else { 0.06 + 0.035 * rnd(31, k as u32) };
        m.ball(*t, [r, r * 0.6, r], 0, 0.25, 1.0, 400 + k as u32);
    }
    m.one_high()
}

fn mushroom(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.fungus([0.0; 3], 1.0, 0.44, 0.3, if far { 8 } else { 22 }, 21);
    m
}

/// Mushrooms of every age, side by side.
fn cluster(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 4 } else { 9 } {
        let a = k as f32 * 2.4;
        let ring = 0.18 * (k as f32).sqrt() * 1.25;
        let h = if k == 0 { 1.0 } else { 0.3 + 0.55 * rnd(41, k) };
        m.fungus([a.cos() * ring, 0.0, a.sin() * ring], h, h * (0.2 + 0.1 * rnd(42, k)), h * 0.26, if far { 6 } else { 12 }, 60 + k * 2);
    }
    m
}

/// A fungus branching like a coral.
fn coral(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 2 } else { 5 } {
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let mut tips = Vec::new();
        m.fork([c * 0.05, -0.05, s * 0.05], norm([c * 0.5, 1.0, s * 0.5]), 0.36, 0.06, if far { 1 } else { rough(3, 2) }, 0.38, 3.0, 70 + k, &mut tips);
        if !far && !ROUGH.get() {
            for (j, t) in tips.iter().enumerate() {
                m.ball(*t, [0.035; 3], 0, 0.1, 3.0, 500 + j as u32);
            }
        }
    }
    m.one_high()
}

/// A cushion of moss, lobed, wider than it is high.
fn cushion(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let sub = if far { 1 } else { 2 };
    m.ball([0.0, 0.1, 0.0], [1.25, 0.88, 1.15], sub, 0.05, 5.0, 23);
    if !far {
        for k in 0..5 {
            let a = k as f32 * 1.35;
            let r = 0.42 + 0.3 * rnd(24, k);
            m.ball([a.cos() * 1.0, 0.05, a.sin() * 0.95], [r, r * 0.72, r], 2, 0.05, 5.0, 25 + k);
        }
    }
    m
}

fn reeds(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 9 } else { 46 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let ring = 0.62 * (k as f32 / n as f32).sqrt();
        let tall = 0.65 + 0.35 * rnd(51, k);
        m.blade([a.cos() * ring, -0.03, a.sin() * ring], a + rnd(52, k), 0.16 + 0.16 * rnd(53, k), tall * 1.12, tall * 0.14, if far { 0.055 } else { 0.014 }, if far { 1 } else { 3 });
        if !far && k % 4 == 0 {
            // Its brown spike.
            let top = [a.cos() * ring, tall, a.sin() * ring];
            m.bough([top[0], tall * 0.82, top[2]], top, 0.014, 0.012, 4, 0.0, 0.8);
        }
    }
    m
}

/// A tree of the swamps: a trunk flared at the foot, a thin crown hung with moss.
fn cypress(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 4 } else { 9 };
    m.lathe([0.0; 3], &[(0.13, -0.05, 0.0, 0.6), (0.075, 0.06, 0.0, 0.7), (0.036, 0.2, 0.0, 0.7), (0.026, 0.55, 0.0, 0.6), (0.006, 0.96, 0.0, 0.6)], n, 0.3, 61);
    for k in 0..if far { 5 } else { 17 } {
        let t = (k as f32 + 0.4) / if far { 5.0 } else { 17.0 };
        let a = k as f32 * 2.4;
        let ring = 0.21 * (1.0 - t * 0.75);
        let y = 0.42 + 0.53 * t;
        let r = (if far { 0.17 } else { 0.105 }) * (1.15 - 0.55 * t);
        let at = [a.cos() * ring, y, a.sin() * ring];
        if !far {
            m.bough([0.0, y - 0.03, 0.0], at, 0.009, 0.003, 3, 0.0, 0.6);
            m.blade([at[0], y, at[2]], a, 0.02, 0.0, 0.13 + 0.09 * rnd(62, k), 0.02, 2);
        }
        m.ball(at, [r, r * 0.42, r], if far { 0 } else { 1 }, 0.2, 1.0, 600 + k);
    }
    m
}

/// A tree of several hundred metres: buttresses, great boughs, a crown on each.
fn giant(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 16 };
    m.lathe([0.0; 3], &[(0.088, -0.04, 0.0, 0.5), (0.048, 0.035, 0.0, 0.6), (0.034, 0.12, 0.0, 0.7), (0.028, 0.45, 0.0, 0.6), (0.015, 0.82, 0.0, 0.5)], n, 0.28, 71);
    let boughs = if far { 7 } else { 15 };
    for k in 0..boughs {
        let t = (k as f32 + 0.3) / boughs as f32;
        let a = k as f32 * 2.4;
        let out = 0.33 * (1.0 - 0.72 * t * t) * (0.75 + 0.4 * rnd(72, k));
        let from = 0.4 + 0.42 * t;
        let end = [a.cos() * out, from + 0.07 + 0.05 * rnd(73, k), a.sin() * out];
        if !far {
            m.bough([0.0, from, 0.0], end, 0.013, 0.004, 5, 0.0, 0.55);
        }
        // Clumps along the outer half of the bough.
        let clumps = if far { 1 } else { 6 };
        for j in 0..clumps {
            let u = if far { 0.75 } else { 0.42 + 0.62 * j as f32 / clumps as f32 };
            let side = (rnd(74, k * 8 + j) - 0.5) * 0.17;
            let r = if far { 0.15 } else { 0.05 + 0.04 * rnd(75, k * 8 + j) };
            let at = [end[0] * u - a.sin() * side, from + (end[1] - from) * u + 0.02, end[2] * u + a.cos() * side];
            m.ball(at, [r, r * 0.52, r], if far { 0 } else { 1 }, 0.2, 1.0, 700 + k * 8 + j);
        }
    }
    m.ball([0.0, 0.92, 0.0], [0.13, 0.085, 0.13], if far { 0 } else { 2 }, 0.16, 1.0, 799);
    m
}

/// What is left standing of a trunk: broken off, with the roots showing.
fn stump(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 14 };
    m.lathe([0.0; 3], &[(0.24, -0.05, 0.0, 0.55), (0.15, 0.08, 0.0, 0.75), (0.118, 0.35, 0.0, 0.85), (0.105, 0.8, 0.0, 0.95)], n, 0.12, 81);
    // The break: splinters of every length, hollow within.
    let base = m.v.len() as u32;
    for k in 0..n {
        let (s, c) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
        let r = 0.105 * (1.0 + 0.12 * (rnd(81, k) - 0.5) * 2.0);
        m.v.push(Vertex { pos: [c * r, 0.8, s * r], normal: [c, 0.1, s], part: [0.0, 0.95], ..NONE });
        m.v.push(Vertex { pos: [c * r * 0.9, 0.82 + 0.18 * rnd(82, k), s * r * 0.9], normal: norm([c, 0.7, s]), part: [0.0, 1.0], ..NONE });
    }
    let heart = m.v.len() as u32;
    m.v.push(Vertex { pos: [0.0, 0.78, 0.0], normal: [0.0, 1.0, 0.0], part: [0.0, 0.5], ..NONE });
    for k in 0..n {
        let j = (k + 1) % n;
        m.i.extend([base + k * 2, base + j * 2, base + k * 2 + 1, base + j * 2, base + j * 2 + 1, base + k * 2 + 1, base + k * 2 + 1, base + j * 2 + 1, heart]);
    }
    if !far {
        for k in 0..3 {
            let a = k as f32 * 2.2 + 0.6;
            let y = 0.4 + 0.14 * k as f32;
            m.bough([a.cos() * 0.09, y, a.sin() * 0.09], [a.cos() * 0.24, y + 0.09, a.sin() * 0.24], 0.032, 0.022, 6, 0.0, 0.85);
        }
    }
    m.one_high()
}

/// A trunk lying on the ground, broken in lengths: one across, some nine long.
fn log(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 5 } else { 12 };
    let mut x = -4.6;
    for k in 0..if far { 2 } else { 5 } {
        let len = if far { 4.4 } else { 1.0 + 1.3 * rnd(91, k) };
        let r = 0.5 - 0.022 * (x + 4.6);
        let (z, y) = ((rnd(92, k) - 0.5) * 0.35, r * 0.82);
        let (a, b) = ([x, y, z], [x + len, y - 0.02, z + (rnd(93, k) - 0.5) * 0.2]);
        m.bough(a, b, r, r * 0.96, n, 0.0, 0.85);
        // The cut ends, where the rings show.
        for (at, d) in [(a, -1.0f32), (b, 1.0)] {
            let base = m.v.len() as u32;
            m.v.push(Vertex { pos: at, normal: [d, 0.0, 0.0], part: [0.0, 1.0], ..NONE });
            for j in 0..n {
                let (s, c) = (j as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                m.v.push(Vertex { pos: add(at, [0.0, c * r * 0.97, s * r * 0.97]), normal: [d, 0.0, 0.0], part: [0.0, 0.9], ..NONE });
            }
            for j in 0..n {
                m.i.extend([base, base + 1 + j, base + 1 + (j + 1) % n]);
            }
        }
        x += len + 0.12 + 0.3 * rnd(94, k);
    }
    m
}

/// A narrow column of leaves.
fn poplar(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.limb([0.0, -0.08, 0.0], [0.0, 0.5, 0.0], 0.02, 0.01, if far { 3 } else { 6 });
    for k in 0..if far { 3 } else { 15 } {
        let t = (k as f32 + 0.5) / if far { 3.0 } else { 15.0 };
        let a = k as f32 * 2.4;
        let wide = 0.125 * (t * std::f32::consts::PI * 0.86 + 0.35).sin().max(0.12);
        let off = if far { 0.0 } else { wide * 0.45 };
        m.ball([a.cos() * off, 0.12 + 0.8 * t, a.sin() * off], [wide, if far { 0.2 } else { 0.095 }, wide], if far { 0 } else { 1 }, 0.16, 1.0, 800 + k);
    }
    m
}

/// A cypress of gardens: leaves from the foot to the tip, widest at a third of its height.
fn flame(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.limb([0.0, -0.08, 0.0], [0.0, 0.5, 0.0], 0.012, 0.006, if far { 3 } else { 6 });
    let n = if far { 4 } else { 17 };
    for k in 0..n {
        let t = (k as f32 + 0.5) / n as f32;
        let a = k as f32 * 2.4;
        let wide = 0.072 * (t * 3.6 + 0.35).min(1.0) * (1.0 - t * t * t).max(0.10);
        let off = if far { 0.0 } else { wide * 0.22 };
        m.ball([a.cos() * off, 0.04 + 0.92 * t, a.sin() * off], [wide, if far { 0.16 } else { 0.075 }, wide], if far { 0 } else { 1 }, 0.10, 1.0, 830 + k);
    }
    m
}

/// Boughs spreading low and wide under clouds of blossom.
fn cherry(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        for k in 0..6 {
            let a = k as f32 * 1.26;
            let ring = if k == 0 { 0.0 } else { 0.42 };
            m.ball([a.cos() * ring, if k == 0 { 0.82 } else { 0.64 + 0.1 * rnd(101, k) }, a.sin() * ring], [0.34, 0.2, 0.34], 0, 0.2, 1.0, 900 + k);
        }
        m.limb([0.0, -0.08, 0.0], [0.0, 0.6, 0.0], 0.045, 0.02, 3);
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.03, 0.30, 0.0], 0.055, 0.047, 7);
    for k in 0..6 {
        let a = k as f32 * 1.05 + 0.4 * rnd(102, k);
        let (s, c) = a.sin_cos();
        let mid = [0.03 + c * 0.26, 0.5 + 0.1 * rnd(103, k), s * 0.26];
        m.arm([0.03, 0.235 + 0.008 * k as f32, 0.0], mid, 0.027, 0.015, 6, 0.6, 1370 + k);
        for j in 0..4 {
            let b = a + (j as f32 - 1.5) * 0.42;
            let out = 0.36 + 0.24 * rnd(104, k * 4 + j);
            let end = [b.cos() * out, 0.6 + 0.27 * rnd(105, k * 4 + j) * (1.2 - out), b.sin() * out];
            m.bough(mid, end, 0.013, 0.004, 3, 0.0, 0.6);
            let r = 0.12 + 0.05 * rnd(106, k * 4 + j);
            m.ball(end, [r, r * 0.62, r], 1, 0.22, 1.0, 920 + k * 4 + j);
        }
    }
    m.ball([0.0, 0.84, 0.0], [0.25, 0.14, 0.25], 1, 0.2, 1.0, 990);
    m
}

/// A rosette of fronds.
fn fern(far: bool) -> Mesh {
    if !far && !ROUGH.get() && !BLOB.get() {
        return fernlet();
    }
    let mut m = Mesh::default();
    let n = if far { 6 } else { 15 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let up = 0.75 + 0.5 * rnd(111, k);
        m.blade([0.0, -0.02, 0.0], a, 0.85 + 0.3 * rnd(112, k), up * 2.1, up * 1.75, if far { 0.2 } else { 0.11 }, if far { 2 } else { 5 });
    }
    m.one_high()
}

/// A dead tree, its bare branches still up.
fn snag(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.bough([0.0, -0.06, 0.0], [0.04, 0.55, 0.01], 0.042, 0.026, if far { 3 } else { 7 }, 0.0, 0.8);
    m.bough([0.04, 0.55, 0.01], [0.02, 1.0, 0.03], 0.026, 0.004, if far { 3 } else { 6 }, 0.0, 0.9);
    for k in 0..if far { 3 } else { 8 } {
        let t = (k as f32 + 0.5) / if far { 3.0 } else { 8.0 };
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let y = 0.36 + 0.5 * t;
        let out = 0.27 * (1.1 - 0.7 * t);
        let end = [0.03 + c * out, y + 0.13, s * out];
        m.bough([0.035, y, 0.015], end, 0.013, 0.005, 3, 0.0, 0.85);
        if !far {
            m.bough(end, add(end, [c * 0.07 - s * 0.06, 0.08, s * 0.07 + c * 0.06]), 0.005, 0.002, 3, 0.0, 0.9);
        }
    }
    m
}

/// Prisms of crystal grown from one root.
fn crystal(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 3 } else { 9 } {
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let lean = if k == 0 { 0.06 } else { 0.3 + 0.4 * rnd(121, k) };
        let d = norm([c * lean, 1.0, s * lean]);
        let len = if k == 0 { 0.84 } else { 0.32 + 0.38 * rnd(122, k) };
        let r = 0.09 + 0.06 * rnd(123, k);
        let at = [c * 0.1, -0.05, s * 0.1];
        let top = add(at, scale(d, len));
        // Six faces, each flat: their corners are not shared.
        let (u, w) = across(d);
        let ring = |a: f32| add(scale(u, a.cos()), scale(w, a.sin()));
        for j in 0..6 {
            let (a, b) = (j as f32 * std::f32::consts::FRAC_PI_3, (j + 1) as f32 * std::f32::consts::FRAC_PI_3);
            let normal = ring((a + b) * 0.5);
            let base = m.v.len() as u32;
            for (p, l) in [(add(at, scale(ring(a), r)), 0.5), (add(at, scale(ring(b), r)), 0.5), (add(top, scale(ring(a), r * 0.9)), 0.9), (add(top, scale(ring(b), r * 0.9)), 0.9)] {
                m.v.push(Vertex { pos: p, normal, part: [7.0, l], ..NONE });
            }
            m.v.push(Vertex { pos: add(top, scale(d, r * 1.3)), normal: norm(add(normal, d)), part: [7.0, 1.0], ..NONE });
            m.i.extend([0, 1, 2, 1, 3, 2, 2, 3, 4].map(|x| x + base));
        }
    }
    m.one_high()
}

impl Mesh {
    /// A feathered frond: leaflets on both sides of a rib that rises, then droops.
    #[allow(clippy::too_many_arguments)]
    fn frond(&mut self, at: V3, dir: f32, reach: f32, rise: f32, droop: f32, leaf: f32, n: u32) {
        let n = rough(n, 4);
        let (s, c) = dir.sin_cos();
        let rib = |t: f32| add(at, [c * reach * t, rise * t - droop * t * t, s * reach * t]);
        if n >= 12 && !ROUGH.get() && !BLOB.get() {
            // From nearby, the picture of one along the arc it makes, folded along its rib.
            let tile = 2.0 * looks::FROND as f32;
            let steps = if SPARE.get() { 2 } else { 4 };
            let base = self.v.len() as u32;
            for j in 0..=steps {
                let t = j as f32 / steps as f32;
                let (dx, dy) = (reach, rise - 2.0 * droop * t);
                let l = dx.hypot(dy);
                let normal = norm([-c * dy / l * 0.8, dx / l + 0.3, -s * dy / l * 0.8]);
                for side in [-1.0f32, 0.0, 1.0] {
                    let w = leaf * 1.55 * side;
                    let p = add(rib(t), [-s * w, -0.32 * w.abs(), c * w]);
                    self.v.push(Vertex { pos: p, normal, part: [10.0, 0.45 + 0.50 * t], uv: [tile + 0.5 + 0.49 * side, 0.99 - 0.98 * t] });
                }
            }
            for j in 0..steps {
                let q = base + j * 3;
                self.i.extend([0, 1, 3, 1, 4, 3, 1, 2, 4, 2, 5, 4].map(|x| x + q));
            }
            return;
        }
        for j in 0..n {
            let (t0, t1) = (j as f32 / n as f32, (j + 1) as f32 / n as f32);
            let len = leaf * ((0.2 + 0.72 * t1) * std::f32::consts::PI).sin();
            for side in [-1.0f32, 1.0] {
                let base = self.v.len() as u32;
                let tip = add(rib(t1), [c * len * 0.45 - s * side * len, -len * 0.42, s * len * 0.45 + c * side * len]);
                for (p, l) in [(rib(t0), 0.45), (rib(t1), 0.55 + 0.3 * t1), (tip, 0.7 + 0.3 * t1)] {
                    self.v.push(Vertex { pos: p, normal: norm([-s * side * 0.4, 1.0, c * side * 0.4]), part: [6.0, l], ..NONE });
                }
                self.i.extend([base, base + 1, base + 2]);
            }
        }
    }

    /// An upright prism of six flat sides with a flat, slightly tilted top.
    fn prism(&mut self, x: f32, z: f32, r: f32, top: f32, turn: f32, seed: u32) {
        let at = |k: u32| {
            let (s, c) = (turn + k as f32 * std::f32::consts::FRAC_PI_3).sin_cos();
            (x + c * r, z + s * r, top + r * 0.18 * (rnd(seed, k % 6) - 0.5))
        };
        for k in 0..6 {
            let (a, b) = (at(k), at(k + 1));
            let (s, c) = (turn + (k as f32 + 0.5) * std::f32::consts::FRAC_PI_3).sin_cos();
            let base = self.v.len() as u32;
            for (p, l) in [([a.0, -0.08, a.1], 0.4), ([b.0, -0.08, b.1], 0.4), ([a.0, a.2, a.1], 0.85), ([b.0, b.2, b.1], 0.85)] {
                self.v.push(Vertex { pos: p, normal: [c, 0.0, s], part: [2.0, l], ..NONE });
            }
            for p in [[a.0, a.2, a.1], [b.0, b.2, b.1], [x, top, z]] {
                self.v.push(Vertex { pos: p, normal: [0.0, 1.0, 0.0], part: [2.0, 1.0], ..NONE });
            }
            self.i.extend([0, 1, 2, 1, 3, 2, 4, 5, 6].map(|i| i + base));
        }
    }
}

/// A leaning trunk under a crown of fronds.
fn palm(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let seg = if far { 2 } else { 6 };
    let trunk = |t: f32| [0.2 * t * t, -0.05 + 0.85 * t, 0.02 * (t * 5.0).sin()];
    for k in 0..seg {
        let (a, b) = (k as f32 / seg as f32, (k + 1) as f32 / seg as f32);
        m.bough(trunk(a), trunk(b), 0.022 - 0.008 * a, 0.022 - 0.008 * b, if far { 3 } else { 7 }, 0.0, 0.8);
    }
    let top = trunk(1.0);
    for k in 0..if far { 9 } else { 19 } {
        let up = 0.1 + 0.32 * rnd(131, k);
        m.frond(top, k as f32 * 2.4, 0.33 + 0.08 * rnd(132, k), up, 0.42 + 0.1 * rnd(133, k), if far { 0.13 } else { 0.1 }, if far { 3 } else { 14 });
    }
    if !far {
        for k in 0..4 {
            let (s, c) = (k as f32 * 1.7).sin_cos();
            m.ball(add(top, [c * 0.026, -0.03, s * 0.026]), [0.017; 3], 0, 0.0, 0.0, 135);
        }
    }
    m.one_high()
}

/// A thick shaggy stem, a wide parasol of fronds, the dead ones hanging under it.
fn treefern(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.lathe([0.0; 3], &[(0.075, -0.05, 0.0, 0.5), (0.05, 0.2, 0.0, 0.6), (0.045, 0.6, 0.0, 0.6), (0.06, 0.76, 0.0, 0.5)], if far { 4 } else { 9 }, 0.2, 141);
    for k in 0..if far { 8 } else { 18 } {
        let up = 0.3 + 0.35 * rnd(142, k);
        m.frond([0.0, 0.74, 0.0], k as f32 * 2.4, 0.5 + 0.12 * rnd(143, k), up, up * 0.95 + 0.12, if far { 0.15 } else { 0.125 }, if far { 3 } else { 16 });
    }
    if !far {
        for k in 0..9 {
            m.frond([0.0, 0.72, 0.0], k as f32 * 2.4 + 1.0, 0.15, 0.0, 0.42, 0.05, 12);
        }
    }
    m.one_high()
}

/// A tree shaped by the wind of the sea: everything streams towards +x.
fn windbent(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let trunk = |t: f32| [0.42 * t * t, -0.06 + 0.72 * t, 0.03 * (t * 6.0).sin()];
    let seg = if far { 2 } else { 5 };
    for k in 0..seg {
        let (a, b) = (k as f32 / seg as f32, (k + 1) as f32 / seg as f32);
        m.bough(trunk(a), trunk(b), 0.045 - 0.025 * a, 0.045 - 0.025 * b, if far { 3 } else { 6 }, 0.0, 0.75);
    }
    let n = if far { 5 } else { 18 };
    for k in 0..n {
        let t = (k as f32 + 0.5) / n as f32;
        // A wedge: low to windward, high and long to leeward.
        let x = 0.05 + 0.95 * t;
        let z = (rnd(151, k) - 0.5) * 0.5 * (1.1 - 0.5 * t);
        let y = 0.6 + 0.28 * t + 0.05 * rnd(152, k);
        let r = if far { 0.24 } else { 0.11 + 0.07 * rnd(153, k) };
        if !far && k % 2 == 0 {
            m.bough(trunk(0.55 + 0.4 * t), [x, y, z], 0.014, 0.004, 3, 0.0, 0.6);
        }
        m.ball([x, y, z], [r * 1.45, r * 0.5, r], if far { 0 } else { 1 }, 0.18, 1.0, 1000 + k);
    }
    m.one_high()
}

/// Basalt organ pipes: prisms side by side, each broken off at its own height.
fn column(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let r = if far { 0.2 } else { 0.105 };
    let rings: i32 = if far { 1 } else { 3 };
    let mut k = 0;
    for i in -rings..=rings {
        for j in -rings..=rings {
            if (i + j).abs() > rings {
                continue;
            }
            k += 1;
            // Neighbours touch: a triangular lattice.
            let (x, z) = (r * 1.5 * i as f32, r * 3f32.sqrt() * (j as f32 + i as f32 * 0.5));
            let out = (x * x + z * z).sqrt() / (r * 1.75 * rings as f32);
            let top = if k == if far { 4 } else { 19 } { 1.0 } else { (1.02 - 0.55 * out * out - 0.42 * rnd(161, k)).max(0.12) };
            m.prism(x, z, r, top, 0.0, 162 + k);
        }
    }
    m
}

/// A pillar of rock the waves have cut off from the coast, a little turf on its head.
fn stack(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 7 } else { 18 };
    let mut pillar = |x: f32, z: f32, k: f32, seed: u32| {
        let ring = |r: f32, y: f32, part: f32, l: f32| (r * k, if y < 0.0 { y } else { y * k }, part, l);
        m.lathe(
            [x, 0.0, z],
            &[
                ring(0.27, -0.1, 2.0, 0.4), ring(0.2, 0.03, 2.0, 0.5), ring(0.24, 0.12, 2.0, 0.75), ring(0.2, 0.3, 2.0, 0.7), ring(0.215, 0.36, 2.0, 0.85),
                ring(0.17, 0.58, 2.0, 0.75), ring(0.185, 0.64, 2.0, 0.9), ring(0.155, 0.9, 2.0, 0.85), ring(0.155, 0.902, 5.0, 0.9), ring(0.13, 0.95, 5.0, 0.95), ring(0.07, 0.99, 5.0, 1.0), ring(0.001, 1.0, 5.0, 1.0),
            ],
            n,
            0.3,
            seed,
        );
    };
    pillar(0.0, 0.0, 1.0, 171);
    if !far {
        pillar(0.36, 0.14, 0.42, 172);
        pillar(-0.2, 0.33, 0.24, 173);
    }
    // Bitten unevenly by the sea and the rain, and leaning a little.
    for (k, v) in m.v.iter_mut().enumerate() {
        let y = v.pos[1].max(0.0);
        let cut = 1.0 + 0.2 * (rnd(174, k as u32) - 0.5);
        v.pos = [v.pos[0] * cut + 0.09 * y * y, v.pos[1] + 0.05 * (rnd(175, k as u32) - 0.5) * (1.0 - y), v.pos[2] * cut];
    }
    m
}

/// A raft of seaweed lying on the water, drawn out by the current: some sixteen across.
fn kelp(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 9 } else { 44 };
    for k in 0..n {
        let from = [-5.5 + 7.0 * rnd(181, k), 0.0, (rnd(182, k) - 0.5) * 9.0];
        let long = 4.0 + 4.0 * rnd(183, k);
        let top = 0.7 + 1.3 * rnd(184, k);
        m.blade(from, (rnd(185, k) - 0.5) * 0.7, long, top * 1.9, top * 1.9, if far { 1.0 } else { 0.3 }, if far { 2 } else { 6 });
        if !far && k % 3 == 0 {
            // The floats that hold it up.
            m.ball(add(from, [long * 0.4, top * 0.4, 0.0]), [0.22, 0.2, 0.22], 0, 0.0, 6.0, 186);
        }
    }
    m.one_high()
}

/// Shells grown side by side: cones open at the top.
fn barnacle(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 4 } else { 13 } {
        let a = k as f32 * 2.4;
        let ring = 0.34 * (k as f32).sqrt();
        let h = if k == 0 { 1.0 } else { 0.35 + 0.5 * rnd(191, k) };
        let r = h * (0.42 + 0.12 * rnd(192, k));
        let at = [a.cos() * ring, 0.0, a.sin() * ring];
        if far {
            m.lathe(at, &[(r, -0.05, 3.0, 0.8), (r * 0.45, h, 3.0, 1.0), (r * 0.1, h * 0.8, 4.0, 0.2)], 6, 0.1, 193 + k);
        } else {
            m.lathe(at, &[(r * 1.05, -0.05, 3.0, 0.75), (r * 0.85, h * 0.35, 3.0, 0.92), (r * 0.6, h * 0.8, 3.0, 1.0), (r * 0.46, h, 3.0, 1.0), (r * 0.34, h * 0.93, 4.0, 0.6), (r * 0.2, h * 0.55, 4.0, 0.12)], 12, 0.16, 193 + k);
        }
    }
    m
}

/// Broad ruffled sheets standing up from one foot, as seaweeds and lettuces do.
fn frill(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 6 } else { 20 } {
        let up = 0.7 + 0.5 * rnd(201, k);
        m.blade([0.0, -0.03, 0.0], k as f32 * 2.4, 0.3 + 0.4 * rnd(202, k), up * 1.5, up * 0.5, if far { 0.26 } else { 0.13 + 0.08 * rnd(203, k) }, if far { 2 } else { 6 });
    }
    m.one_high()
}

/// A tree on stilts: roots arching out of the trunk into the mud, a dense low crown.
fn mangrove(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if !far {
        m.limb([0.0, 0.24, 0.0], [0.02, 0.72, 0.0], 0.034, 0.018, 6);
        for k in 0..13 {
            let (s, c) = (k as f32 * 2.4).sin_cos();
            let from = 0.2 + 0.2 * rnd(211, k);
            let out = 0.2 + 0.2 * rnd(212, k);
            // Up a little, out, then straight down.
            let arch = |t: f32| [c * out * (1.0 - (1.0 - t) * (1.0 - t)), from + 0.07 * t - (from + 0.12) * t * t * t, s * out * (1.0 - (1.0 - t) * (1.0 - t))];
            for j in 0..4 {
                m.bough(arch(j as f32 / 4.0), arch((j + 1) as f32 / 4.0), 0.012, 0.011, 4, 0.0, 0.75);
            }
        }
    } else {
        for k in 0..4 {
            let (s, c) = (k as f32 * 1.57 + 0.4).sin_cos();
            m.bough([0.0, 0.36, 0.0], [c * 0.25, -0.05, s * 0.25], 0.026, 0.02, 3, 0.0, 0.6);
        }
    }
    let n = if far { 5 } else { 15 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let ring = 0.4 * (k as f32 / n as f32).sqrt();
        let r = if far { 0.27 } else { 0.14 + 0.07 * rnd(213, k) };
        let at = [a.cos() * ring, 0.8 - 0.5 * ring * ring + 0.08 * (rnd(214, k) - 0.5), a.sin() * ring];
        if !far && k % 2 == 1 {
            m.bough([0.015, 0.52, 0.0], at, 0.013, 0.005, 3, 0.0, 0.55);
        }
        m.ball(at, [r, r * 0.62, r], if far { 0 } else { 1 }, 0.2, 1.0, 1100 + k);
    }
    m.one_high()
}

/// Roots that come up out of the mud to breathe: a bed of pencils, some six across.
fn spikes(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 9 } else { 60 } {
        let a = k as f32 * 2.4;
        let ring = 3.0 * (k as f32 / if far { 9.0 } else { 60.0 }).sqrt();
        let at = [a.cos() * ring, -0.05, a.sin() * ring];
        let h = 0.4 + 0.6 * rnd(221, k);
        let r = if far { 0.13 } else { 0.07 };
        m.bough(at, [at[0] + 0.1 * (rnd(222, k) - 0.5), h, at[2]], r, r * 0.3, 3, 0.0, 0.85);
    }
    m.one_high()
}

/// Caps one above the other on a single stem, a torn veil hanging from each.
fn pagoda(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 18 };
    m.lathe([0.0; 3], &[(0.075, -0.06, 3.0, 0.4), (0.045, 0.2, 3.0, 0.5), (0.03, 0.9, 3.0, 0.5)], if far { 4 } else { 8 }, 0.06, 231);
    for (k, &(y, r)) in [(0.36f32, 0.33f32), (0.6, 0.27), (0.8, 0.2), (0.93, 0.115)].iter().enumerate() {
        let d = r * 0.36;
        let seed = 232 + k as u32;
        if far {
            m.lathe([0.0; 3], &[(r, y, 3.0, 0.8), (0.001, y + d, 3.0, 1.0)], n, 0.05, seed);
            continue;
        }
        m.lathe([0.0; 3], &[(0.035, y + d * 0.1, 4.0, 0.25), (r * 0.97, y - d * 0.1, 4.0, 0.5), (r, y, 3.0, 0.8), (r * 0.8, y + d * 0.5, 3.0, 0.95), (r * 0.4, y + d * 0.85, 3.0, 1.0), (0.001, y + d, 3.0, 1.0)], n, 0.06, seed);
        for j in 0..9u32 {
            let a = j as f32 * std::f32::consts::TAU / 9.0 + rnd(seed, j);
            let at = [a.cos() * r * 0.93, y, a.sin() * r * 0.93];
            m.blade(at, a, 0.02, 0.0, 0.05 + 0.08 * rnd(seed + 9, j), 0.022, 2);
        }
    }
    m.one_high()
}

/// Bladders of gas on a long stalk moored in the ground, tendrils hanging from them.
fn balloon(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let stalk = |t: f32| [0.035 * (t * 7.0).sin() * t, -0.05 + 0.78 * t, 0.03 * (t * 5.0 + 1.0).sin() * t];
    let seg = if far { 2 } else { 7 };
    for k in 0..seg {
        let (a, b) = (k as f32 / seg as f32, (k + 1) as f32 / seg as f32);
        m.bough(stalk(a), stalk(b), 0.013 - 0.007 * a, 0.013 - 0.007 * b, if far { 3 } else { 6 }, 0.0, 0.8);
    }
    let top = stalk(1.0);
    for (k, &(x, y, z, r)) in [(0.0f32, 0.11f32, 0.0f32, 0.12f32), (0.11, 0.02, 0.03, 0.062), (-0.08, 0.03, 0.08, 0.055), (-0.03, 0.0, -0.1, 0.05)].iter().enumerate() {
        if far && k > 1 {
            break;
        }
        m.ball(add(top, [x, y, z]), [r, r * 1.1, r], if far { u32::from(k == 0) } else { 2 }, 0.03, 9.0, 1200 + k as u32);
    }
    if !far {
        for k in 0..10 {
            let a = k as f32 * 2.4;
            let r = 0.05 + 0.08 * rnd(241, k);
            m.blade(add(top, [a.cos() * r, 0.02, a.sin() * r]), a, 0.03, 0.0, 0.12 + 0.2 * rnd(242, k), 0.008, 3);
        }
        for k in 0..5 {
            m.frond(stalk(0.25 + 0.13 * k as f32), k as f32 * 2.4, 0.1, 0.04, 0.07, 0.03, 6);
        }
    }
    m.one_high()
}

/// A garden adrift: a raft of bladders high up, with nothing under it but its tendrils.
fn floater(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 5 } else { 13 };
    for k in 0..n {
        let a = k as f32 * 2.4;
        let ring = 0.25 * (k as f32 / n as f32).sqrt();
        let r = if far { 0.12 } else { 0.06 + 0.055 * rnd(251, k) } * (1.15 - ring);
        let at = [a.cos() * ring * 1.3, 0.87 + 0.04 * rnd(252, k) - ring * 0.12, a.sin() * ring];
        m.ball(at, [r * 1.2, r * 0.75, r * 1.2], if far || k > 5 { 1 } else { 2 }, 0.04, 9.0, 1300 + k);
        if !far {
            m.blade(add(at, [0.0, -r * 0.5, 0.0]), a, 0.05, 0.0, 0.18 + 0.32 * rnd(253, k), 0.004, 4);
            // The plants it carries.
            if k % 3 == 0 {
                for j in 0..4 {
                    m.frond(add(at, [0.0, r * 0.65, 0.0]), j as f32 * 1.6 + a, 0.07, 0.05, 0.05, 0.02, 4);
                }
            }
        }
    }
    m.one_high()
}

/// A pad lying on the water, its edge turned up, one notch to the middle: some sixteen across.
fn lily(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 9 } else { 30 };
    let rings: &[(f32, f32, f32)] = if far { &[(0.0, 0.12, 0.8), (7.6, 0.16, 0.9), (8.0, 1.0, 0.6)] } else { &[(0.0, 0.10, 0.8), (3.0, 0.16, 0.9), (6.2, 0.14, 1.0), (7.6, 0.2, 0.9), (7.95, 0.62, 0.6), (8.1, 1.0, 0.45)] };
    let base = m.v.len() as u32;
    for &(r, y, light) in rings {
        for k in 0..=n {
            // The notch: a wedge left open.
            let a = 0.09 + (k as f32 / n as f32) * (std::f32::consts::TAU - 0.18);
            let (s, c) = a.sin_cos();
            let q = r * (1.0 + 0.03 * (rnd(261, k % n) - 0.5));
            m.v.push(Vertex { pos: [c * q, y, s * q], normal: norm([-c * if y > 0.5 { 0.8 } else { 0.05 }, 1.0, -s * if y > 0.5 { 0.8 } else { 0.05 }]), part: [6.0, light], ..NONE });
        }
    }
    let w = n + 1;
    for j in 0..rings.len() as u32 - 1 {
        for k in 0..n {
            let (a, b) = (base + j * w, base + (j + 1) * w);
            m.i.extend([a + k, a + k + 1, b + k, a + k + 1, b + k + 1, b + k]);
        }
    }
    m
}

/// A great flower held over the water: a stem, three crowns of petals.
fn lotus(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.bough([0.0, -0.1, 0.0], [0.03, 0.55, 0.0], 0.025, 0.02, if far { 3 } else { 6 }, 0.0, 0.7);
    for (ring, &(n, out, up)) in [(9u32, 0.42f32, 0.24f32), (8, 0.3, 0.36), (6, 0.16, 0.42)].iter().enumerate() {
        if far && ring == 1 {
            continue;
        }
        for k in 0..if far { 5 } else { n } {
            let a = k as f32 * std::f32::consts::TAU / if far { 5.0 } else { n as f32 } + ring as f32 * 0.35;
            m.blade([0.03, 0.55, 0.0], a, out, up * 1.25, up * 0.25, if far { 0.16 } else { 0.105 }, if far { 2 } else { 5 });
        }
    }
    m.one_high()
}

/// A cone of sinter, a column of water and steam above it.
fn geyser(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 18 };
    m.lathe([0.0; 3], &[(0.3, -0.03, 2.0, 0.7), (0.2, 0.012, 2.0, 0.85), (0.1, 0.05, 2.0, 0.95), (0.055, 0.1, 2.0, 1.0), (0.035, 0.09, 2.0, 0.6)], n, 0.18, 271);
    let k_max = if far { 5 } else { 15 };
    for k in 0..k_max {
        let t = (k as f32 + 0.3) / k_max as f32;
        // Narrow and fast, then billowing and leaning with the wind.
        let r = 0.026 + 0.15 * t.powf(1.5);
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let off = r * 0.55 * t;
        m.ball([c * off + 0.13 * t * t, 0.1 + 0.8 * t, s * off], [r, r * 1.15 + 0.028, r], if far { 0 } else { 1 }, 0.12, 8.0, 1400 + k);
    }
    m.one_high()
}

/// Basins of sinter stepping down, each spilling into the next: some six across.
fn terrace(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 10 } else { 20 };
    for k in 0..if far { 2 } else { 5u32 } {
        let t = k as f32 / if far { 1.0 } else { 4.0 };
        let (s, c) = (t * 4.4).sin_cos();
        let r = 3.0 - 2.3 * t;
        let y = 0.24 + 0.76 * t;
        m.lathe([c * t * 0.9, 0.0, s * t * 0.9], &[(r * 1.08, -0.05, 2.0, 0.55), (r, y * 0.8, 2.0, 0.8), (r * 1.03, y, 2.0, 1.0), (r * 0.95, y, 2.0, 1.0), (r * 0.92, y - 0.06, 2.0, 0.75), (0.001, y - 0.07, 2.0, 0.8)], n, 0.12, 281 + k);
    }
    m
}

/// Stems that arch over, a shining bulb hanging from each.
fn lantern(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 3 } else { 7 } {
        let a = k as f32 * 2.4;
        let (s, c) = a.sin_cos();
        let tall = if k == 0 { 1.0 } else { 0.55 + 0.4 * rnd(291, k) };
        let out = 0.2 + 0.16 * rnd(292, k);
        let stem = |t: f32| [c * out * t * t, tall * (1.75 * t - 0.85 * t * t) / 0.9 - 0.04, s * out * t * t];
        let seg = if far { 2 } else { 6 };
        for j in 0..seg {
            let (p, q) = (j as f32 / seg as f32, (j + 1) as f32 / seg as f32);
            m.bough(stem(p), stem(q), 0.02 - 0.013 * p, 0.02 - 0.013 * q, if far { 3 } else { 5 }, 0.0, 0.7);
        }
        let tip = stem(1.0);
        let r = 0.05 + 0.03 * rnd(293, k);
        let hang = 0.06 + 0.1 * rnd(294, k);
        if !far {
            m.bough(tip, add(tip, [0.0, -hang, 0.0]), 0.005, 0.004, 3, 0.0, 0.7);
            for j in 0..4 {
                m.blade(add(tip, [0.0, -hang - r, 0.0]), j as f32 * 1.57, 0.02, 0.0, 0.07, 0.008, 2);
            }
        }
        m.ball(add(tip, [0.0, -hang - r, 0.0]), [r, r * 1.35, r], if far { 0 } else { 1 }, 0.03, 9.0, 1500 + k);
    }
    if !far {
        for k in 0..7 {
            m.blade([0.0, -0.02, 0.0], k as f32 * 2.4 + 0.7, 0.28, 0.4, 0.24, 0.05, 4);
        }
    }
    m.one_high()
}

/// Tufts of dry grass, a few side by side.
fn tuft(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let l = fineness(far);
    TILE.set(looks::CLUMP);
    for j in 0..6 {
        let a = j as f32 * 2.4;
        let ring = if j == 0 { 0.0 } else { 0.9 + 1.5 * rnd(301, j) };
        let tall = if j == 0 { 1.0 } else { 0.55 + 0.4 * rnd(302, j) };
        m.tussock([a.cos() * ring, -0.04, a.sin() * ring], tall, tall * 0.62, [5, 3, 2, 2][l], 303 + 7 * j);
    }
    m.one_high()
}

/// A gum tree: a pale trunk that forks low, leaves in loose clumps at the ends of the boughs.
fn gum(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let mut tips = Vec::new();
    m.fork([0.0, -0.05, 0.0], norm([0.10, 1.0, 0.04]), 0.36, 0.036, if far { 2 } else { 4 }, 0.52, 0.0, 311, &mut tips);
    for (k, t) in tips.iter().enumerate() {
        let r = if far { 0.17 } else { 0.10 + 0.05 * rnd(312, k as u32) };
        m.ball(add(*t, [0.0, r * 0.2, 0.0]), [r, r * 0.6, r], if far { 0 } else { 1 }, 0.22, 1.0, 1600 + k as u32);
    }
    m.one_high()
}

/// Hummocks of spinifex: domes of needles, wider than high.
fn spinifex(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..6 {
        let a = j as f32 * 2.4 + 0.5;
        let ring = if j == 0 { 0.0 } else { 1.8 + 1.7 * rnd(321, j) };
        let r = if j == 0 { 1.0 } else { 0.5 + 0.45 * rnd(322, j) };
        let at = [a.cos() * ring, 0.0, a.sin() * ring];
        m.ball([at[0], r * 0.12, at[2]], [r * 1.05, r * 0.72, r * 1.05], if far { 0 } else { 1 }, 0.10, 5.0, 1700 + j);
        if !far {
            for k in 0..34 {
                let b = k as f32 * 2.4;
                let up = rnd(323, j * 40 + k);
                m.blade([at[0] + b.cos() * r * 0.45, r * 0.25, at[2] + b.sin() * r * 0.45], b, r * (0.95 - 0.6 * up), r * (0.25 + 0.6 * up), r * 0.12, r * 0.028, 1);
            }
        }
    }
    m.one_high()
}

/// A termite mound: buttressed spires of baked earth leaning on one another.
fn mound(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for k in 0..if far { 2 } else { 6 } {
        let a = k as f32 * 2.4;
        let ring = if k == 0 { 0.0 } else { 0.13 + 0.07 * rnd(331, k) };
        let h = if k == 0 { 1.0 } else { 0.42 + 0.42 * rnd(332, k) };
        let r = if k == 0 { 0.21 } else { 0.10 + 0.05 * rnd(333, k) };
        m.lathe(
            [a.cos() * ring, 0.0, a.sin() * ring],
            &[(r * 1.25, -0.06, 2.0, 0.5), (r, h * 0.22, 2.0, 0.65), (r * 0.82, h * 0.5, 2.0, 0.8), (r * 0.52, h * 0.8, 2.0, 0.95), (0.001, h, 2.0, 1.0)],
            if far { 5 } else { 9 },
            0.22,
            334 + k,
        );
    }
    m.one_high()
}

/// An umbrella pine: a bare trunk that forks high, under a flat dome of needles.
fn parasol(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.03, 0.82, 0.0], [0.44, 0.17, 0.44], 1, 0.12, 1.0, 341);
        m.limb([0.0, -0.08, 0.0], [0.03, 0.78, 0.0], 0.03, 0.018, 3);
        return m;
    }
    m.bough([0.0, -0.08, 0.0], [0.045, 0.34, 0.01], 0.036, 0.027, 8, 0.0, 0.8);
    m.bough([0.045, 0.34, 0.01], [0.03, 0.56, 0.0], 0.027, 0.022, 7, 0.0, 0.7);
    for k in 0..15 {
        let a = k as f32 * 2.4;
        let ring = 0.37 * ((k as f32 + 0.3) / 15.0).sqrt();
        let y = 0.90 - 0.62 * ring * ring - 0.03 * rnd(342, k);
        let at = [0.03 + a.cos() * ring, y, a.sin() * ring];
        if k % 2 == 0 {
            m.bough([0.03, 0.55, 0.0], [at[0], at[1] - 0.05, at[2]], 0.013, 0.005, 4, 0.0, 0.45);
        }
        let r = 0.125 + 0.035 * rnd(343, k);
        m.ball(at, [r, r * 0.52, r], 1, 0.16, 1.0, 1800 + k);
    }
    m
}

/// An olive tree: a hollow trunk in twisted strands, small clouds of silver leaves.
fn olive(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        for k in 0..4 {
            let a = k as f32 * 2.4;
            let ring = if k == 0 { 0.0 } else { 0.27 };
            m.ball([a.cos() * ring, 0.66 + 0.10 * rnd(351, k), a.sin() * ring], [0.34, 0.27, 0.34], 0, 0.2, 1.0, 1830 + k);
        }
        m.limb([0.0, -0.08, 0.0], [0.0, 0.5, 0.0], 0.10, 0.04, 4);
        return m;
    }
    // Strands winding round one another, parting into boughs.
    for k in 0..4 {
        let a = k as f32 * 1.571;
        let at = |t: f32| {
            let b = a + t * 2.6;
            let r = 0.075 - 0.03 * t + 0.55 * (t - 0.45).max(0.0).powf(1.3);
            [b.cos() * r, -0.06 + 0.66 * t, b.sin() * r]
        };
        for j in 0..5 {
            let t = j as f32 / 5.0;
            m.bough(at(t), at(t + 0.2), 0.062 * (1.0 - 0.72 * t), 0.062 * (1.0 - 0.72 * (t + 0.2)), 6, 0.0, 0.75);
        }
        let end = at(1.0);
        for j in 0..5 {
            let b = a + 2.6 + (j as f32 - 2.0) * 0.6;
            let out = 0.12 + 0.17 * rnd(352, k * 5 + j);
            let tip = [end[0] + b.cos() * out, end[1] + 0.02 + 0.26 * rnd(353, k * 5 + j), end[2] + b.sin() * out];
            m.bough(end, tip, 0.014, 0.005, 3, 0.0, 0.5);
            let r = 0.115 + 0.055 * rnd(354, k * 5 + j);
            m.ball(tip, [r, r * 0.78, r], 1, 0.24, 1.0, 1840 + k * 5 + j);
        }
    }
    m.one_high()
}

/// Lavender: round tufts side by side, a sheaf of flower spikes out of each.
fn lavender(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..6 {
        let a = j as f32 * 2.4;
        let ring = if j == 0 { 0.0 } else { 1.0 + 1.7 * rnd(361, j) };
        let tall = if j == 0 { 1.0 } else { 0.7 + 0.3 * rnd(362, j) };
        let at = [a.cos() * ring, 0.0, a.sin() * ring];
        if far {
            m.ball([at[0], 0.42 * tall, at[2]], [0.68 * tall, 0.55 * tall, 0.68 * tall], 0, 0.15, 5.0, 1870 + j);
            continue;
        }
        m.ball([at[0], 0.30 * tall, at[2]], [0.50 * tall, 0.36 * tall, 0.50 * tall], 1, 0.12, 5.0, 1870 + j);
        for k in 0..30 {
            let b = k as f32 * 2.4;
            let out = tall * 0.78 * ((k as f32 + 0.5) / 30.0).sqrt();
            m.blade([at[0], 0.1, at[2]], b + rnd(363, k), out, tall * (1.04 - 0.30 * (out / tall) * (out / tall)), 0.0, 0.045, 2);
        }
    }
    m.one_high()
}

/// How finely the plants of the plains are drawn: 0 by the blade, 1 in the middle distance, 2 far,
/// 3 from kilometres away.
fn fineness(far: bool) -> usize {
    if BLOB.get() { 3 } else if far { 2 } else { SPARE.get() as usize }
}

/// A sheet of grass `spread` heights wide: tussocks by the golden angle, fewer and wider from afar.
fn sheet(far: bool, tile: u32, clumps: [u32; 4], spread: f32, wide: [f32; 4], seed: u32) -> Mesh {
    let l = fineness(far);
    TILE.set(tile);
    let mut m = Mesh::default();
    for j in 0..clumps[l] {
        let a = j as f32 * 2.399_963 + 0.8 * rnd(seed, j);
        let ring = spread * ((j as f32 + 0.6 * rnd(seed + 1, j)) / clumps[l] as f32).sqrt();
        let tall = if j == 0 { 1.0 } else { 0.62 + 0.36 * rnd(seed + 2, j) };
        m.tussock([a.cos() * ring, -0.05, a.sin() * ring], tall * 1.05, wide[l] * (0.8 + 0.4 * rnd(seed + 3, j)), [3, 2, 2, 2][l], seed + 7 * j);
    }
    m.one_high()
}

/// Feather grass: thin leaves, long plumes bending over.
fn feather(far: bool) -> Mesh {
    sheet(far, looks::CLUMP, [90, 44, 16, 9], 5.2, [0.62, 0.85, 1.35, 1.8], 501)
}

/// Grass as high as a man: upright stems, seed heads on top.
fn tallgrass(far: bool) -> Mesh {
    sheet(far, looks::CLUMP, [80, 40, 14, 8], 3.6, [0.46, 0.62, 1.0, 1.35], 511)
}

/// Flowers of a meadow: leafy stems, open heads turned up.
fn flowers(far: bool) -> Mesh {
    sheet(far, looks::BLOOMS, [84, 40, 15, 9], 4.4, [0.55, 0.78, 1.2, 1.6], 521)
}

/// A tree aloe: one stem in its skirt of dead leaves, a rosette of thick ones, candles of flowers.
fn aloe(far: bool) -> Mesh {
    let l = fineness(far);
    let mut m = Mesh::default();
    m.lathe([0.0; 3], &[(0.075, -0.05, 2.0, 0.5), (0.060, 0.18, 2.0, 0.6), (0.090, 0.46, 2.0, 0.6), (0.055, 0.62, 2.0, 0.5)], [9, 6, 4, 3][l], 0.10, 531);
    for k in 0..[34, 18, 9, 6][l] {
        let t = rnd(532, k);
        let a = k as f32 * 2.399_963;
        // Out, then up: thick at the foot.
        let (s, c) = a.sin_cos();
        let base = m.v.len() as u32;
        let wide = [0.030, 0.036, 0.055, 0.075][l];
        let out = 0.34 - 0.16 * t;
        for (q, y, w) in [(0.03, 0.56 + 0.05 * t, wide), (out * 0.75, 0.55 + 0.17 * t, wide * 0.75), (out, 0.62 + 0.24 * t, 0.003)] {
            for side in [-1.0f32, 1.0] {
                m.v.push(Vertex { pos: [c * q - s * w * side, y, s * q + c * w * side], normal: norm([-c * 0.5, 1.0, -s * 0.5]), part: [0.0, 0.45 + 0.55 * q / out], ..NONE });
            }
        }
        m.i.extend([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4].map(|x| x + base));
    }
    for k in 0..[6, 5, 3, 2][l] {
        let (s, c) = (k as f32 * 2.399_963 + 0.5).sin_cos();
        let q = if k == 0 { 0.0 } else { 0.10 + 0.05 * rnd(533, k) };
        let y = if k == 0 { 1.0 } else { 0.86 + 0.10 * rnd(534, k) };
        let r = [0.024, 0.026, 0.034, 0.045][l];
        m.lathe([c * q, 0.0, s * q], &[(r * 0.3, 0.60, 5.0, 0.6), (r, y - 0.18, 5.0, 0.9), (r * 0.7, y - 0.05, 5.0, 1.0), (0.001, y, 5.0, 1.0)], [7, 5, 3, 3][l], 0.05, 535 + k);
    }
    m.one_high()
}

/// A baobab: a trunk like a tower, short boughs like roots in the air, few leaves.
fn baobab(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 14 };
    let rings = [(0.150, -0.06, 0.0, 0.5), (0.128, 0.10, 0.0, 0.7), (0.132, 0.30, 0.0, 0.8), (0.112, 0.48, 0.0, 0.8), (0.070, 0.60, 0.0, 0.7), (0.010, 0.64, 0.0, 0.6)];
    if far {
        m.lathe([0.0; 3], &[rings[0], rings[2], rings[5]], n, 0.08, 541);
    } else {
        m.lathe([0.0; 3], &rings, n, 0.12, 541);
    }
    for k in 0..if far { 4 } else { 9 } {
        let (s, c) = (k as f32 * 2.399_963).sin_cos();
        let y = 0.44 + 0.14 * rnd(542, k);
        let out = 0.24 + 0.15 * rnd(543, k);
        let elbow = [c * out * 0.62, y + 0.15, s * out * 0.62];
        let end = [c * out, 0.78 + 0.14 * rnd(544, k), s * out];
        m.bough([c * 0.06, y, s * 0.06], elbow, 0.042, 0.024, if far { 3 } else { 6 }, 0.0, 0.75);
        if far {
            m.ball(end, [0.15, 0.085, 0.15], 0, 0.2, 1.0, 2000 + k);
            continue;
        }
        m.bough(elbow, end, 0.024, 0.008, 4, 0.0, 0.75);
        for j in 0..2 {
            let b = k as f32 * 2.399_963 + (j as f32 - 0.5) * 1.3;
            let tip = add(end, [b.cos() * 0.09, 0.02 + 0.05 * rnd(545, k * 2 + j), b.sin() * 0.09]);
            m.bough(elbow, tip, 0.012, 0.004, 3, 0.0, 0.7);
            let r = 0.075 + 0.03 * rnd(546, k * 2 + j);
            m.ball(tip, [r, r * 0.6, r], 1, 0.22, 1.0, 2010 + k * 2 + j);
        }
    }
    m.one_high()
}

/// Aspens: trunks of one root, straight and white, each under a small light crown.
fn aspen(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for (j, (x, z, h)) in [(0.0f32, 0.0f32, 1.0f32), (0.24, 0.10, 0.86), (-0.09, 0.27, 0.92), (-0.22, -0.13, 0.78), (0.11, -0.25, 0.90)].into_iter().enumerate() {
        let j = j as u32;
        if far {
            m.limb([x, -0.06, z], [x, h * 0.6, z], 0.010, 0.006, 3);
            m.ball([x, h * 0.70, z], [0.105 * h, 0.27 * h, 0.105 * h], 0, 0.15, 1.0, 2050 + j);
            continue;
        }
        let bend = 0.02 * (rnd(551, j) - 0.5);
        m.bough([x, -0.06, z], [x + bend, h * 0.5, z], 0.0115 * h, 0.0085 * h, 6, 0.0, 0.95);
        m.bough([x + bend, h * 0.5, z], [x, h * 0.95, z], 0.0085 * h, 0.002, 5, 0.0, 0.8);
        for k in 0..6 {
            let t = (k as f32 + 0.5) / 6.0;
            let (s, c) = (k as f32 * 2.399_963 + j as f32).sin_cos();
            let wide = 0.095 * h * (t * 2.75 + 0.35).sin().max(0.25);
            let y = h * (0.44 + 0.51 * t);
            let at = [x + c * wide * 0.6, y, z + s * wide * 0.6];
            m.bough([x, y - 0.05 * h, z], at, 0.004, 0.0015, 3, 0.0, 0.7);
            m.ball(at, [wide, 0.062 * h, wide], 1, 0.18, 1.0, 2060 + j * 8 + k);
        }
    }
    m.one_high()
}

/// An arch: what is left of a wall of rock once the wind has gone through it. Upright sides, an
/// uneven top, a rounded opening off its middle.
fn arch(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let (seg, n) = if far { (7, 6) } else { (26, 16) };
    for j in 0..=seg {
        let (s, c) = (j as f32 / seg as f32 * std::f32::consts::PI).sin_cos();
        let s = s.max(0.0);
        // The edge of the opening, and that of the wall straight out from it.
        let inner = [-0.44 * c + 0.05, 0.60 * s.powf(0.8) - 0.08];
        let k = 1.0 / ((c.abs() / 0.92).powf(3.4) + (s / 0.98).powf(3.4)).powf(1.0 / 3.4);
        let rough = 1.0 + if far { 0.0 } else { 0.24 * (rnd(561, j / 2) - 0.5) + 0.08 * (rnd(565, j) - 0.5) };
        let outer = [-c * k * rough * if c > 0.0 { 1.12 } else { 0.94 }, (s * k * rough).max(-0.08) - 0.08 * (1.0 - s)];
        let thick = 0.12 + 0.09 * c.abs();
        for i in 0..n {
            let (v, u) = (i as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
            // A section with corners rather than a tube.
            let square = |x: f32| x.signum() * x.abs().powf(0.55);
            let bite = if far { 0.0 } else { 0.05 * (rnd(562, j * 32 + i) - 0.5) };
            let w = 0.5 + 0.5 * square(u) + bite;
            let x = inner[0] + (outer[0] - inner[0]) * w;
            let y = inner[1] + (outer[1] - inner[1]) * w;
            let out = norm([(outer[0] - inner[0]) * u, (outer[1] - inner[1]) * u, v * 0.5]);
            m.v.push(Vertex { pos: [x, y, (thick * square(v)) * (1.0 + bite * 3.0)], normal: out, part: [2.0, (0.70 + 0.30 * out[1]).clamp(0.35, 1.0)], ..NONE });
        }
    }
    for j in 0..seg {
        for k in 0..n {
            let l = (k + 1) % n;
            let (a, b) = (j * n, (j + 1) * n);
            m.i.extend([a + k, a + l, b + k, a + l, b + l, b + k]);
        }
    }
    if !far {
        // What fell from it.
        for k in 0..8 {
            let (s, c) = (k as f32 * 2.399_963).sin_cos();
            let r = 0.04 + 0.06 * rnd(563, k);
            m.ball([c * 0.7 * rnd(564, k), r * 0.3, 0.05 + s * 0.45], [r * 1.3, r * 0.8, r], 1, 0.14, 2.0, 2100 + k);
        }
    }
    m.one_high()
}

/// Blades and needles of stone, side by side, sharpened by the rain.
fn needles(far: bool) -> Mesh {
    let l = fineness(far);
    let mut m = Mesh::default();
    for k in 0..[13, 8, 5, 3][l] {
        let (s, c) = (k as f32 * 2.399_963).sin_cos();
        let ring = if k == 0 { 0.0 } else { 0.16 + 0.40 * rnd(571, k) };
        let h = if k == 0 { 1.0 } else { 0.34 + 0.58 * rnd(572, k) };
        let r = (0.10 + 0.06 * rnd(573, k)) * h.sqrt();
        let first = m.v.len();
        let rings: &[(f32, f32, f32, f32)] = &[(r * 1.5, -0.08, 2.0, 0.45), (r, h * 0.20, 2.0, 0.65), (r * 0.82, h * 0.52, 2.0, 0.85), (r * 0.46, h * 0.80, 2.0, 0.95), (0.002, h, 2.0, 1.0)];
        let few = [rings[0], rings[2], rings[4]];
        m.lathe([c * ring, 0.0, s * ring], if l < 2 { rings } else { &few }, [9, 7, 5, 4][l], 0.24, 574 + k);
        // Flattened one way: blades rather than cones.
        for v in &mut m.v[first..] {
            v.pos[2] = s * ring + (v.pos[2] - s * ring) * 0.55;
        }
    }
    m.one_high()
}

/// A spruce of the far north: a narrow spire, its boughs short and hanging.
fn spire(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        let tiers = if BLOB.get() { 3 } else { 5 };
        for k in 0..tiers {
            let t = k as f32 / tiers as f32;
            m.skirt(0.10 + 0.72 * t, (0.60 + 0.72 * t).min(1.0), 0.115 * (1.0 - 0.72 * t), 6, 580 + k);
        }
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.0, 0.94, 0.0], 0.015, 0.003, 5);
    for k in 0..12 {
        let t = k as f32 / 12.0;
        let y = 0.09 + 0.84 * t;
        let r = 0.115 * (1.0 - t).powf(0.60) * (0.78 + 0.44 * rnd(581, k)) + 0.010;
        m.skirt(y, (y + 0.15 * (1.1 - 0.5 * t)).min(1.0), r, 10, 583 + k);
    }
    m
}

/// A fir buried on its feet: snow heaped on every bough, the head bent under it.
fn ghost(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let tiers = if BLOB.get() { 2 } else if far { 4 } else { 9 };
    for k in 0..tiers {
        let t = (k as f32 + 0.5) / tiers as f32;
        let (s, c) = (k as f32 * 2.399_963).sin_cos();
        let r = 0.17 * (1.0 - t).powf(0.55) * (0.82 + 0.36 * rnd(591, k)) + 0.016;
        // (Leaning, the higher the more.)
        let x = 0.10 * t * t + 0.022 * c * (1.0 - t);
        let z = 0.022 * s * (1.0 - t);
        let y = 0.94 * t;
        let thick = if BLOB.get() { 0.30 } else if far { 0.17 } else { 0.062 };
        m.ball([x, y + 0.02, z], [r, thick * (1.1 - 0.4 * t), r], if far { 0 } else { 1 }, 0.17, 2.0, 592 + k);
        if !far && k + 1 < tiers {
            let first = m.v.len();
            m.skirt(y - 0.045, y + 0.09, r * 1.30, 10, 604 + k);
            for v in &mut m.v[first..] {
                v.pos[0] += x;
                v.pos[2] += z;
            }
        }
    }
    m.one_high()
}

/// A giant groundsel of the high mountains: a stout trunk that forks, coated in its dead leaves,
/// a rosette on every arm.
fn senecio(far: bool) -> Mesh {
    let l = fineness(far);
    let mut m = Mesh::default();
    if l >= 2 {
        // Far away: a stem, a tuft on every arm.
        m.limb([0.0, -0.06, 0.0], [0.0, 0.62, 0.0], 0.055, 0.050, 3);
        for k in 0..if l == 2 { 4 } else { 2 } {
            let (s, c) = (k as f32 * 2.399_963).sin_cos();
            let (out, y) = if k == 0 { (0.03, 0.84) } else { (0.20, 0.60 + 0.08 * k as f32) };
            let first = m.v.len();
            m.skirt(y, y + 0.16, if l == 2 { 0.17 } else { 0.24 }, 6, 611 + k);
            for v in &mut m.v[first..] {
                v.pos[0] += c * out;
                v.pos[2] += s * out;
            }
            if l == 2 {
                m.limb([0.0, 0.36, 0.0], [c * out, y + 0.02, s * out], 0.036, 0.050, 3);
            }
        }
        return m;
    }
    let n = [9, 6][l];
    m.lathe([0.0; 3], &[(0.062, -0.06, 0.0, 0.5), (0.050, 0.22, 0.0, 0.7), (0.046, 0.46, 0.0, 0.7)], n, 0.12, 611);
    for k in 0..5 {
        let (s, c) = (k as f32 * 2.399_963).sin_cos();
        let out = if k == 0 { 0.03 } else { 0.17 + 0.09 * rnd(612, k) };
        let high = if k == 0 { 0.84 } else { 0.62 + 0.18 * rnd(613, k) };
        let fork = 0.34 + 0.10 * rnd(614, k);
        let elbow = [c * out * 0.85, fork + 0.10, s * out * 0.85];
        let head = [c * out, high, s * out];
        m.bough([c * 0.02, fork, s * 0.02], elbow, 0.040, 0.038, n, 0.0, 0.65);
        // Thicker upwards: the leaves of years past.
        m.bough(elbow, head, 0.040, 0.060, n, 0.0, 0.75);
        for j in 0..[26, 14][l] {
            let t = (j as f32 + 0.5) / [26.0, 14.0][l];
            let (s, c) = (j as f32 * 2.399_963 + k as f32).sin_cos();
            let long = 0.150 * (1.0 - 0.45 * t);
            let up = 0.02 + 0.135 * t;
            let wide = [0.020, 0.028][l];
            let base = m.v.len() as u32;
            for (q, y, w) in [(0.02, 0.0, wide * 0.6), (long * 0.65, up * 0.75, wide), (long, up, 0.003)] {
                for side in [-1.0f32, 1.0] {
                    let at = [c * q - s * w * side, y, s * q + c * w * side];
                    m.v.push(Vertex { pos: add(head, at), normal: norm([c * 0.35, 1.0, s * 0.35]), part: [6.0, 0.45 + 0.55 * q / long], ..NONE });
                }
            }
            m.i.extend([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4].map(|x| x + base));
        }
    }
    m.one_high()
}

impl Mesh {
    /// A fluted stem along points, as cacti have: `ribs` ribs, closed by a dome.
    fn fluted(&mut self, path: &[V3], r: f32, ribs: u32, far: bool) {
        let far = far || ROUGH.get();
        let n = if far { ribs.min(5) } else { ribs * 2 };
        let base = self.v.len() as u32;
        let last = path.len() - 1;
        let mut rings = 0;
        for (j, &p) in path.iter().enumerate() {
            let dir = norm(add(path[(j + 1).min(last)], scale(path[j.saturating_sub(1)], -1.0)));
            // The same turn all along, so the ribs run straight.
            let u = norm(cross(dir, [0.31, 0.12, 0.94]));
            let w = cross(dir, u);
            let caps: &[(f32, f32)] = if j == last && far { &[(1.0, 0.0), (0.03, 0.8)] } else if j == last { &[(1.0, 0.0), (0.72, 0.62), (0.03, 0.95)] } else { &[(1.0, 0.0)] };
            for &(k, up) in caps {
                for i in 0..n {
                    let (s, c) = (i as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                    let deep = !far && i % 2 == 1;
                    let out = add(scale(u, c), scale(w, s));
                    let q = r * k * if deep { 0.80 } else { 1.0 };
                    let pos = add(add(p, scale(out, q)), scale(dir, r * up));
                    self.v.push(Vertex { pos, normal: norm(add(out, scale(dir, up * 1.4))), part: [5.0, if deep { 0.42 } else { 0.95 }], ..NONE });
                }
                rings += 1;
            }
        }
        for j in 0..rings - 1 {
            for k in 0..n {
                let l = (k + 1) % n;
                let (a, b) = (j * n, (j + 1) * n);
                self.i.extend([a + k, a + l, b + k, a + l, b + l, b + k].map(|x| x + base));
            }
        }
    }
}

/// A columnar cactus, its arms turned up like a candlestick's.
fn saguaro(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.fluted(&[[0.0, -0.05, 0.0], [0.0, 0.3, 0.0], [0.0, 0.68, 0.0], [0.0, 0.93, 0.0]], 0.062, 12, far);
    for k in 0..if far { 2 } else { 5 } {
        let (s, c) = (k as f32 * 2.2 + 0.4).sin_cos();
        let y = 0.34 + 0.055 * k as f32;
        let out = 0.15 + 0.06 * rnd(371, k);
        let top = 0.60 + 0.26 * rnd(372, k);
        let at = |r: f32, y: f32| [c * r, y, s * r];
        m.fluted(&[at(0.03, y), at(out * 0.7, y + 0.01), at(out, y + 0.08), at(out, top.max(y + 0.16))], 0.040, 8, far);
    }
    m.one_high()
}

/// A tree of fat stems: a short trunk, forks that all rise to one crown.
fn candelabra(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let stems = if far { 6 } else { rough(17, 9) };
    m.bough([0.0, -0.06, 0.0], [0.0, 0.30, 0.0], 0.055, 0.045, if far { 4 } else { 8 }, 0.0, 0.75);
    for k in 0..stems {
        let a = k as f32 * 2.4;
        let ring = 0.40 * ((k as f32 + 0.2) / stems as f32).sqrt();
        let top = 0.97 - 0.75 * ring * ring - 0.05 * rnd(381, k);
        let at = |r: f32, y: f32| [a.cos() * r, y, a.sin() * r];
        m.fluted(&[at(0.01, 0.27), at(ring * 0.75, 0.38 + 0.12 * (1.0 - ring)), at(ring, 0.56), at(ring * 1.04, top)], if ROUGH.get() { 0.045 } else { 0.030 }, rough(4, 3), far);
    }
    m.one_high()
}

/// A rosette of thick pointed leaves, a few to a clump.
fn agave(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..if far { 2 } else { 3 } {
        let a = j as f32 * 2.4;
        let big = if j == 0 { 1.0 } else { 0.5 + 0.2 * rnd(391, j) };
        let ring = if j == 0 { 0.0 } else { 1.15 };
        let at = [a.cos() * ring, -0.03, a.sin() * ring];
        let leaves = if far { 8 } else { rough(30, 12) };
        for k in 0..leaves {
            let t = k as f32 / leaves as f32;
            // Upright in the heart, flat outside, the tips turned up.
            m.blade(at, k as f32 * 2.4, big * (0.22 + 0.80 * t), big * (1.05 - 0.75 * t), -0.10 * big, if far { 0.16 } else if ROUGH.get() { 0.21 } else { 0.095 } * big, if far { 1 } else { 3 });
        }
    }
    m.one_high()
}

/// Barrel cacti: ribbed globes in a heap.
fn barrel(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..if far { 3 } else { 6 } {
        let a = j as f32 * 2.4;
        let ring = if j == 0 { 0.0 } else { 0.62 + 0.42 * rnd(401, j) };
        let r = if j == 0 { 0.50 } else { 0.22 + 0.16 * rnd(402, j) };
        let c = [a.cos() * ring, 0.0, a.sin() * ring];
        let at = |y: f32| [c[0], y, c[2]];
        if far || ROUGH.get() {
            m.ball(at(r * 0.85), [r, r, r], 0, 0.05, 5.0, 1900 + j);
            continue;
        }
        // Rings of a globe, fluted.
        let base = m.v.len() as u32;
        let n = 28u32;
        for i in 0..7 {
            let t = -0.7 + i as f32 * 0.378;
            for k in 0..n {
                let (s, co) = (k as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                let deep = k % 2 == 1;
                let q = r * t.cos().max(0.02) * if deep { 0.86 } else { 1.0 };
                m.v.push(Vertex { pos: add(at(r * 0.62 + r * t.sin()), [co * q, 0.0, s * q]), normal: norm([co * t.cos(), t.sin(), s * t.cos()]), part: [5.0, if deep { 0.45 } else { 1.0 }], ..NONE });
            }
        }
        for i in 0..6 {
            for k in 0..n {
                let l = (k + 1) % n;
                let (p, q) = (i * n, (i + 1) * n);
                m.i.extend([p + k, p + l, q + k, p + l, q + l, q + k].map(|x| x + base));
            }
        }
    }
    m.one_high()
}

/// A juniper: a short split trunk, dense dark clumps low to the ground.
fn juniper(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.0, 0.46, 0.0], [0.40, 0.44, 0.38], 0, 0.18, 1.0, 411);
        m.ball([0.16, 0.66, 0.05], [0.25, 0.30, 0.25], 0, 0.18, 1.0, 412);
        return m;
    }
    for k in 0..3 {
        let (s, c) = (k as f32 * 2.1).sin_cos();
        m.bough([c * 0.03, -0.06, s * 0.03], [c * 0.16, 0.42, s * 0.16], 0.045, 0.02, 5, 0.0, 0.6);
    }
    for k in 0..16 {
        let t = (k as f32 + 0.5) / 16.0;
        let a = k as f32 * 2.4;
        let ring = 0.31 * (1.0 - t * t) * (0.7 + 0.5 * rnd(413, k));
        let r = 0.19 - 0.07 * t;
        m.ball([a.cos() * ring + 0.05 * t, 0.22 + 0.68 * t, a.sin() * ring], [r, r * 0.95, r], 1, 0.20, 1.0, 1920 + k);
    }
    m
}

/// A hoodoo: a hard cap on a stem of softer beds, a smaller one beside it.
fn hoodoo(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let n = if far { 6 } else { 13 };
    let mut one = |x: f32, z: f32, k: f32, seed: u32| {
        let ring = |r: f32, y: f32, l: f32| (r * k, if y < 0.0 { y } else { y * k }, 2.0, l);
        m.lathe(
            [x, 0.0, z],
            &[
                ring(0.24, -0.1, 0.5), ring(0.17, 0.10, 0.65), ring(0.115, 0.26, 0.75), ring(0.135, 0.34, 0.85), ring(0.095, 0.44, 0.7),
                ring(0.115, 0.56, 0.85), ring(0.075, 0.70, 0.6), ring(0.080, 0.78, 0.5), ring(0.165, 0.81, 0.6), ring(0.180, 0.88, 1.0), ring(0.120, 0.97, 1.0), ring(0.001, 1.0, 1.0),
            ],
            n,
            0.17,
            seed,
        );
    };
    one(0.0, 0.0, 1.0, 421);
    if !far {
        one(0.30, 0.12, 0.66, 422);
        one(-0.17, 0.27, 0.42, 423);
    }
    m
}

/// Two leaves that never stop growing, split into ribbons, curling over the gravel.
fn welwitschia(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.lathe([0.0; 3], &[(0.42, -0.05, 0.0, 0.5), (0.50, 0.22, 0.0, 0.7), (0.30, 0.40, 0.0, 0.8), (0.001, 0.32, 0.0, 0.6)], if far { 5 } else { 12 }, 0.2, 431);
    for k in 0..if far { 8 } else { 34 } {
        let side = if k % 2 == 0 { 0.0 } else { std::f32::consts::PI };
        let a = side + (rnd(432, k) - 0.5) * 2.3;
        let up = 1.0 + 0.8 * rnd(433, k);
        m.blade([a.cos() * 0.35, 0.28, a.sin() * 0.35], a, 1.5 + 1.0 * rnd(434, k), up * 1.7, up * 1.95, if far { 0.30 } else { 0.13 }, if far { 2 } else { 6 });
    }
    m.one_high()
}

/// Stromatolites: domes of stone built layer by layer by microbes.
fn dome(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..if far { 3 } else { 7 } {
        let a = j as f32 * 2.4;
        let ring = if j == 0 { 0.0 } else { 0.75 + 0.55 * rnd(441, j) };
        let k = if j == 0 { 1.0 } else { 0.45 + 0.4 * rnd(442, j) };
        m.lathe(
            [a.cos() * ring, 0.0, a.sin() * ring],
            &[(0.34 * k, -0.06, 5.0, 0.4), (0.36 * k, 0.28 * k, 5.0, 0.6), (0.47 * k, 0.55 * k, 5.0, 0.8), (0.44 * k, 0.80 * k, 5.0, 0.95), (0.27 * k, 0.96 * k, 5.0, 1.0), (0.001, k, 5.0, 1.0)],
            if far { 6 } else { 14 },
            0.09,
            443 + j,
        );
    }
    m
}

/// Trunks without leaf or branch, the giants of the time before trees.
fn pillar(far: bool) -> Mesh {
    let mut m = Mesh::default();
    for j in 0..if far { 2 } else { 4 } {
        let a = j as f32 * 2.4 + 0.6;
        let ring = if j == 0 { 0.0 } else { 0.20 + 0.16 * rnd(451, j) };
        let k = if j == 0 { 1.0 } else { 0.35 + 0.4 * rnd(452, j) };
        m.lathe(
            [a.cos() * ring, 0.0, a.sin() * ring],
            &[(0.085 * k, -0.06, 5.0, 0.4), (0.062 * k, 0.10 * k, 5.0, 0.6), (0.056 * k, 0.45 * k, 5.0, 0.75), (0.050 * k, 0.80 * k, 5.0, 0.9), (0.034 * k, 0.95 * k, 5.0, 1.0), (0.001, k, 5.0, 1.0)],
            if far { 5 } else { 12 },
            0.10,
            453 + j,
        );
    }
    m
}

impl Mesh {
    /// A square card: its middle, its half-sides across and up, the way its light comes from
    /// (each corner turned outwards from `heart`, scaled by `r`).
    #[allow(clippy::too_many_arguments)]
    fn card(&mut self, at: V3, across: V3, up: V3, heart: V3, r: V3, light: f32, flip: bool) {
        let base = self.v.len() as u32;
        let tile = 2.0 * TILE.get() as f32;
        for (x, y) in [(-1.0f32, -1.0f32), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)] {
            let pos = add(at, add(scale(across, x), scale(up, y)));
            let out = [0, 1, 2].map(|k| (pos[k] - heart[k]) / r[k].max(1e-3));
            let normal = norm(add(norm([out[0] / r[0], out[1] / r[1], out[2] / r[2]]), [0.0, 0.25, 0.0]));
            let u = 0.5 + 0.49 * if flip { -x } else { x };
            self.v.push(Vertex { pos, normal, part: [10.0, (light * (1.0 + 0.22 * out[1])).clamp(0.12, 1.0)], uv: [tile + u, 0.5 - 0.49 * y] });
        }
        self.i.extend([0, 1, 2, 0, 2, 3].map(|x| x + base));
    }

    /// Cards of leaves through the shell of a ball, lying along it more or less.
    fn sprays(&mut self, at: V3, r: V3, l: Leaves, seed: u32) {
        let size = (r[0] + r[1] + r[2]) / 3.0;
        for k in 0..l.n {
            let a = |j: u32| rnd(seed.wrapping_mul(31).wrapping_add(j), k);
            let y = 1.0 - 2.0 * (k as f32 + 0.15 + 0.7 * a(0)) / l.n as f32;
            // (More of them on top, where one looks from.)
            let y = y + 0.22 * (1.0 - y * y);
            let (s, c) = (k as f32 * 2.399_963 + a(1)).sin_cos();
            let q = (1.0 - y * y).max(0.0).sqrt();
            let d = [c * q, y, s * q];
            // (One in nine sticks out: no crown is a ball.)
            let depth = if l.n < 5 { 0.35 } else if LOOSE.get() && a(9) < 0.34 { 0.95 + 0.42 * a(2) } else if a(9) < 0.11 { 0.96 + 0.12 * a(2) } else { 0.55 + 0.38 * a(2).sqrt() };
            let p = add(at, [d[0] * r[0] * depth, d[1] * r[1] * depth, d[2] * r[2] * depth]);
            // Facing out, askew.
            let any = [a(3) - 0.5, a(4) - 0.5, a(5) - 0.5];
            let face = norm(add(norm([d[0] / r[0], d[1] / r[1], d[2] / r[2]]), scale(any, 1.5)));
            let (u, w) = across(face);
            let (st, ct) = (a(6) * std::f32::consts::TAU).sin_cos();
            let half = l.long * (0.85 + 0.4 * a(7));
            // (As flat as the ball is.)
            let fit = |v: V3| [0, 1, 2].map(|j| v[j] * half * (0.45 * r[j] + 0.55 * size));
            let (u, w) = (fit(add(scale(u, ct), scale(w, st))), fit(add(scale(w, ct), scale(u, -st))));
            let light = (0.62 + 0.38 * d[1]) * (0.45 + 0.60 * depth.min(0.95));
            self.card(p, u, w, at, r, light, a(8) < 0.5);
        }
    }

    /// The light that finds its way through the leaves to each point: little to a trunk that goes up
    /// into its crown, less between two heads of leaves than on them. The crown as a whole stays as
    /// bright as it was.
    fn shaded(&mut self) {
        let balls = MASS.with_borrow_mut(std::mem::take);
        if balls.is_empty() {
            return;
        }
        let lo = balls.iter().fold([9.0f32; 3], |a, (c, r)| [0, 1, 2].map(|k| a[k].min(c[k] - r[k])));
        let hi = balls.iter().fold([-9.0f32; 3], |a, (c, r)| [0, 1, 2].map(|k| a[k].max(c[k] + r[k])));
        let size = (0..3).map(|k| hi[k] - lo[k]).sum::<f32>() / 3.0;
        const WAYS: u32 = 18;
        let ways: Vec<(V3, f32)> = (0..WAYS).map(|k| {
            // Most of it comes from above.
            let y = 1.0 - 1.5 * (k as f32 + 0.5) / WAYS as f32;
            let (s, c) = (k as f32 * 2.399_963).sin_cos();
            let q = (1.0 - y * y).sqrt();
            ([c * q, y, s * q], 0.45 + 0.55 * y.max(0.0))
        }).collect();
        let all: f32 = ways.iter().map(|w| w.1).sum();
        let open = |p: V3| ways.iter().map(|(d, w)| {
            // How far it goes through the balls: they lie in one another, the longest way counts most.
            let (mut sum, mut most) = (0.0f32, 0.0f32);
            for (c, r) in &balls {
                let (o, e) = ([0, 1, 2].map(|k| (p[k] - c[k]) / r[k]), [0, 1, 2].map(|k| d[k] / r[k]));
                let dot = |a: V3, b: V3| a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
                let (a, b, g) = (dot(e, e), dot(o, e), dot(o, o) - 1.0);
                let det = b * b - a * g;
                if det <= 0.0 { continue; }
                let long = ((-b + det.sqrt()) / a).max(0.0) - ((-b - det.sqrt()) / a).max(0.0);
                sum += long;
                most = most.max(long);
            }
            w * (-6.5 * (0.35 * sum + 0.65 * most) / size).exp()
        }).sum::<f32>() / all;
        let leaf = |v: &Vertex| v.part[0] == 10.0;
        // (For the wood a little higher up: the lowest sprays hang down round it.)
        let seen: Vec<f32> = self.v.iter().map(|v| open(if leaf(v) { v.pos } else { add(v.pos, [0.0, 0.05, 0.0]) })).collect();
        let (mut n, mut mean, mut was, mut is) = (0.0f32, 0.0f32, 0.0f32, 0.0f32);
        for (v, s) in self.v.iter().zip(&seen).filter(|(v, _)| leaf(v)) {
            (n, mean, was) = (n + 1.0, mean + s, was + v.part[1]);
        }
        mean /= n.max(1.0);
        for (v, s) in self.v.iter_mut().zip(&seen) {
            if v.part[0] == 0.0 {
                let t = ((s - 0.45) / 0.37).clamp(0.0, 1.0);
                v.part[1] *= 0.06 + 0.94 * t * t * (3.0 - 2.0 * t);
            } else if leaf(v) {
                v.part[1] = (v.part[1] * (0.45 + 0.55 * s / mean.max(0.05)).clamp(0.45, 1.5)).clamp(0.08, 1.0);
                is += v.part[1];
            }
        }
        let k = (was / is.max(1e-3)).clamp(0.8, 1.25);
        for v in self.v.iter_mut().filter(|v| v.part[0] == 10.0) {
            v.part[1] = (v.part[1] * k).min(1.0);
        }
    }

    /// A whole crown from kilometres away: pictures of it from every side, and from above.
    fn head(&mut self, at: V3, r: V3, seed: u32) {
        for k in 0..2 {
            let (s, c) = (k as f32 * 1.571 + rnd(seed, k)).sin_cos();
            let lean = 0.25 * (rnd(seed + 1, k) - 0.5);
            self.card(at, [c * r[0] * 1.08, lean * r[1], s * r[2] * 1.08], [-s * r[0] * 0.2, r[1] * 1.12, c * r[2] * 0.2], at, r, 0.86, k == 1);
        }
        for k in 0..2 {
            let (s, c) = (k as f32 * 2.6 + 0.4).sin_cos();
            let p = add(at, [c * r[0] * 0.16, r[1] * (0.55 - 0.40 * k as f32), s * r[2] * 0.16]);
            self.card(p, [r[0] * 0.98, 0.20 * c * r[1], 0.0], [0.0, 0.20 * s * r[1], r[2] * 0.98], at, r, 1.0 - 0.08 * k as f32, k == 0);
        }
    }

    /// A tussock: cards crossed at its foot, as high as `tall`.
    fn tussock(&mut self, at: V3, tall: f32, wide: f32, cards: u32, seed: u32) {
        let tile = 2.0 * TILE.get() as f32;
        for k in 0..cards {
            let (s, c) = ((k as f32 + 0.4 * rnd(seed, k)) / cards as f32 * std::f32::consts::PI + seed as f32).sin_cos();
            // Leaning out, or from above one would see only their edges.
            let out = tall * (0.38 + 0.25 * rnd(seed + 1, k)) * if k % 2 == 0 { 1.0 } else { -1.0 };
            let base = self.v.len() as u32;
            for (x, t) in [(-1.0f32, 0.0f32), (1.0, 0.0), (1.0, 1.0), (-1.0, 1.0)] {
                let pos = add(at, [c * wide * x - s * out * t, tall * t, s * wide * x + c * out * t]);
                self.v.push(Vertex { pos, normal: norm([c * x * 0.25 - s * 0.2, 1.0, s * x * 0.25 + c * 0.2]), part: [10.0, 0.40 + 0.60 * t], uv: [tile + 0.5 + 0.49 * x, 0.995 - 0.99 * t] });
            }
            self.i.extend([0, 1, 2, 0, 2, 3].map(|x| x + base));
        }
    }

    /// Leaves all through the shell of a ball, each a diamond of two triangles.
    fn foliage(&mut self, at: V3, r: V3, l: Leaves, seed: u32) {
        for k in 0..l.n {
            let a = |j: u32| rnd(seed.wrapping_mul(31).wrapping_add(j), k);
            // Evenly over the sphere.
            let y = 1.0 - 2.0 * (k as f32 + a(0)) / l.n as f32;
            let (s, c) = (k as f32 * 2.399_963 + a(1)).sin_cos();
            let d = [c * (1.0 - y * y).max(0.0).sqrt(), y, s * (1.0 - y * y).max(0.0).sqrt()];
            // Bunched: the crown has holes and heads.
            let depth = 0.50 + 0.58 * a(2).sqrt();
            let p = add(at, [d[0] * r[0] * depth, d[1] * r[1] * depth, d[2] * r[2] * depth]);
            let any = norm([a(3) - 0.5, a(4) - 0.5, a(5) - 0.5]);
            let dir = norm(add(scale(d, l.out), any));
            let (u, _) = across(dir);
            let side = norm(add(u, scale(cross(dir, u), (a(6) - 0.5) * 3.0)));
            let size = if l.crown { (r[0] + r[1] + r[2]) / 3.0 } else { 1.0 };
            let (long, wide) = (size * l.long * (0.7 + 0.6 * a(7)), size * l.wide * (0.7 + 0.6 * a(8)));
            // Lit as the crown is, a little as itself.
            let normal = norm(add(norm([d[0] / r[0], d[1] / r[1] + 0.25, d[2] / r[2]]), scale(cross(dir, side), 0.45)));
            let light = ((0.55 + 0.45 * d[1]) * (0.35 + 0.65 * ((depth - 0.50) / 0.58))).clamp(0.10, 1.0);
            let base = self.v.len() as u32;
            // (How far across the leaf goes with its kind: 6, more or less 0.4 at its edges.)
            for (q, s) in [(scale(dir, -0.2 * long), 0.0), (add(scale(dir, 0.35 * long), scale(side, wide)), 0.4), (scale(dir, long), 0.0), (add(scale(dir, 0.35 * long), scale(side, -wide)), -0.4)] {
                self.v.push(Vertex { pos: add(p, q), normal, part: [if l.crown { 1.1 + 0.875 * f32::abs(s) } else { 6.0 + s }, light], ..NONE });
            }
            self.i.extend([0, 1, 2, 0, 2, 3].map(|x| x + base));
        }
    }
}

fn pine_mid(far: bool) -> Mesh {
    leafy(far, looks::TUFTS, parasol)
}

fn olive_mid(far: bool) -> Mesh {
    leafy(far, looks::FINE_SPRAY, olive)
}

fn cypress_mid(far: bool) -> Mesh {
    leafy(far, looks::FINE_SPRAY, poplar)
}

fn oak_mid(far: bool) -> Mesh {
    leafy(far, looks::FINE_SPRAY, |far| broadleaf(far, false))
}

fn shrub_mid(far: bool) -> Mesh {
    leafy(far, looks::FINE_SPRAY, shrub)
}

impl Mesh {
    /// A box between two corners: its walls and its lid, each of its part (flora parts 20 and on).
    fn case(&mut self, lo: V3, hi: V3, wall: f32, lid: f32) {
        for (axis, side) in [(0, -1.0f32), (0, 1.0), (2, -1.0), (2, 1.0), (1, 1.0)] {
            let base = self.v.len() as u32;
            let (u, w) = ((axis + 1) % 3, (axis + 2) % 3);
            for (a, b) in [(0, 0), (1, 0), (1, 1), (0, 1)] {
                let mut pos = [0.0; 3];
                pos[axis] = if side > 0.0 { hi[axis] } else { lo[axis] };
                pos[u] = if a == 1 { hi[u] } else { lo[u] };
                pos[w] = if b == 1 { hi[w] } else { lo[w] };
                let mut normal = [0.0; 3];
                normal[axis] = side;
                self.v.push(Vertex { pos, normal, part: [if axis == 1 { lid } else { wall }, 1.0], ..NONE });
            }
            self.i.extend([0, 1, 2, 0, 2, 3].map(|x| x + base));
        }
    }

    /// The same, round: `sides` of them.
    fn drum(&mut self, r: [f32; 2], y: [f32; 2], sides: u32, wall: f32, lid: f32) {
        let base = self.v.len() as u32;
        for k in 0..=sides {
            let (s, c) = (k as f32 / sides as f32 * std::f32::consts::TAU).sin_cos();
            for j in 0..2 {
                self.v.push(Vertex { pos: [c * r[j], y[j], s * r[j]], normal: [c, 0.0, s], part: [wall, 1.0], ..NONE });
            }
            self.v.push(Vertex { pos: [c * r[1], y[1], s * r[1]], normal: [0.0, 1.0, 0.0], part: [lid, 1.0], ..NONE });
        }
        let top = self.v.len() as u32;
        self.v.push(Vertex { pos: [0.0, y[1], 0.0], normal: [0.0, 1.0, 0.0], part: [lid, 1.0], ..NONE });
        for k in 0..sides {
            let (a, b) = (base + k * 3, base + k * 3 + 3);
            self.i.extend([a, b, a + 1, b, b + 1, a + 1, a + 2, b + 2, top]);
        }
    }
}

/// A tower one wide and one high: storeys from one height to another, each as wide as it says.
/// (Their foot goes well into the ground, which is never quite flat.) `mast`: a needle on top.
fn tower(far: bool, storeys: &[(f32, f32, f32)], sides: u32, mast: f32) -> Mesh {
    let mut m = Mesh::default();
    let square = sides == 4;
    for (k, &(lo, hi, wide)) in storeys.iter().enumerate() {
        let (lo, r) = (if k == 0 { -0.35 } else { lo }, wide * 0.5);
        if square { m.case([-r, lo, -r], [r, hi, r], 20.0, 21.0) } else { m.drum([r, r], [lo, hi], if far { 10 } else { sides }, 20.0, 21.0) }
        if !far && square {
            // A parapet, and what stands on roofs: lifts, tanks, ducts.
            for (x, z, w, d) in [(-r, -r, 2.0 * r, 0.02), (-r, r - 0.02, 2.0 * r, 0.02), (-r, -r, 0.02, 2.0 * r), (r - 0.02, -r, 0.02, 2.0 * r)] {
                m.case([x, hi - 0.001, z], [x + w, hi + 0.008, z + d], 25.0, 25.0);
            }
        }
        if !far && k + 1 == storeys.len() && mast == 0.0 {
            for j in 0..5 {
                let a = |s: u32| rnd(811 + s, j);
                let (x, z) = ((a(0) - 0.5) * r * 1.2, (a(1) - 0.5) * r * 1.2);
                let (w, d) = (r * (0.10 + 0.22 * a(2)), r * (0.10 + 0.22 * a(3)));
                m.case([x - w, hi - 0.001, z - d], [x + w, hi + 0.012 + 0.030 * a(4), z + d], 25.0, 21.0);
            }
        }
    }
    if mast > 0.0 {
        let top = storeys[storeys.len() - 1].1;
        m.drum([0.05, 0.008], [top, 0.995], if far { 4 } else { 8 }, 25.0, 25.0);
        m.case([-0.012, 0.99, -0.012], [0.012, 1.0, 0.012], 22.0, 22.0);
    } else if !far {
        m.case([-0.004, 1.0, -0.004], [0.004, 1.035, 0.004], 25.0, 22.0);
    }
    m
}

/// Low houses round a court.
fn court(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.case([-0.5, -0.35, -0.5], [0.5, 0.92, 0.5], 20.0, 21.0);
        return m;
    }
    for (k, (lo, hi)) in [([-0.5, -0.5], [0.5, -0.18]), ([-0.5, 0.18], [0.5, 0.5]), ([-0.5, -0.18], [-0.18, 0.18]), ([0.18, -0.18], [0.5, 0.18])].into_iter().enumerate() {
        let top = [1.0, 0.86, 0.72, 0.93][k];
        m.case([lo[0], -0.35, lo[1]], [hi[0], top, hi[1]], 20.0, 21.0);
        for j in 0..3 {
            let a = |s: u32| rnd(831 + s, j + 7 * k as u32);
            let (x, z) = (lo[0] + (hi[0] - lo[0]) * (0.15 + 0.7 * a(0)), lo[1] + (hi[1] - lo[1]) * (0.2 + 0.6 * a(1)));
            m.case([x - 0.02, top - 0.01, z - 0.02], [x + 0.02, top + 0.05 + 0.06 * a(2), z + 0.02], 25.0, 21.0);
        }
    }
    m
}

/// A street lamp, its arm towards +x.
fn lamp(far: bool) -> Mesh {
    let mut m = Mesh::default();
    m.drum([0.011, 0.007], [-0.05, 0.98], if far { 3 } else { 8 }, 25.0, 25.0);
    m.case([0.0, 0.965, -0.006], [0.20, 0.98, 0.006], 25.0, 25.0);
    m.case([0.14, 0.948, -0.016], [0.23, 0.964, 0.016], 22.0, 25.0);
    m
}

/// A car, as long as it is said to be wide, heading for +x: a hull drawn from section to section,
/// its windows, its wheels.
fn car(far: bool) -> Mesh {
    let mut m = Mesh::default();
    // Along it: how high the sill, the waist and the roof stand, half as wide at the waist, at the roof.
    let cuts: &[[f32; 6]] = &[
        [-0.500, 0.085, 0.165, 0.165, 0.165, 0.150],
        [-0.475, 0.060, 0.205, 0.210, 0.195, 0.165],
        [-0.400, 0.050, 0.212, 0.232, 0.202, 0.150],
        [-0.265, 0.050, 0.210, 0.322, 0.205, 0.140],
        [-0.060, 0.050, 0.205, 0.342, 0.206, 0.142],
        [0.085, 0.050, 0.200, 0.318, 0.205, 0.138],
        [0.245, 0.050, 0.196, 0.205, 0.202, 0.150],
        [0.420, 0.055, 0.170, 0.178, 0.192, 0.150],
        [0.490, 0.075, 0.130, 0.135, 0.160, 0.125],
        [0.500, 0.090, 0.115, 0.118, 0.140, 0.110],
    ];
    let quad = |m: &mut Mesh, p: [V3; 4], part: f32| {
        let n = cross(add(p[1], scale(p[0], -1.0)), add(p[3], scale(p[0], -1.0)));
        let c = scale(add(add(p[0], p[1]), add(p[2], p[3])), 0.25);
        let out = [c[0] * 0.4, c[1] - 0.14, c[2]];
        let n = if n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0.0 { scale(n, -1.0) } else { n };
        let base = m.v.len() as u32;
        for pos in p {
            // (Rounded: the light turns from one panel to the next.)
            let round = norm([(pos[0] * 1.3).powi(3) * 4.0, (pos[1] - 0.15) * 2.2, pos[2] * 3.0]);
            m.v.push(Vertex { pos, normal: norm(add(scale(norm(n), 1.0), scale(round, 0.7))), part: [part, 1.0], ..NONE });
        }
        m.i.extend([0, 1, 2, 0, 2, 3].map(|x| x + base));
    };
    for w in cuts.windows(2).step_by(1) {
        let (a, b) = (w[0], w[1]);
        let glazed = a[3] - a[2] > 0.015 || b[3] - b[2] > 0.015;
        for side in [-1.0f32, 1.0] {
            quad(&mut m, [[a[0], a[1], a[4] * side], [b[0], b[1], b[4] * side], [b[0], b[2], b[4] * side], [a[0], a[2], a[4] * side]], 23.0);
            quad(&mut m, [[a[0], a[2], a[4] * side], [b[0], b[2], b[4] * side], [b[0], b[3], b[5] * side], [a[0], a[3], a[5] * side]], if glazed { 24.0 } else { 23.0 });
        }
        // The roof, the bonnet, and the panes before and behind.
        let steep = (b[3] - a[3]).abs() / (b[0] - a[0]) > 0.42 && (a[0] > -0.42 && b[0] < 0.3);
        quad(&mut m, [[a[0], a[3], -a[5]], [b[0], b[3], -b[5]], [b[0], b[3], b[5]], [a[0], a[3], a[5]]], if steep { 24.0 } else { 23.0 });
    }
    for (c, _) in [(cuts[0], -1.0f32), (cuts[cuts.len() - 1], 1.0)] {
        quad(&mut m, [[c[0], c[1], -c[4]], [c[0], c[1], c[4]], [c[0], c[3], c[5]], [c[0], c[3], -c[5]]], 23.0);
    }
    if !far {
        for (x, z) in [(-0.31, -0.185), (0.31, -0.185), (-0.31, 0.185), (0.31, 0.185)] {
            let out = if z > 0.0 { 1.0f32 } else { -1.0 };
            for (r, z1, part) in [(0.074f32, 0.026f32, 26.0), (0.046, 0.028, 25.0)] {
                let base = m.v.len() as u32;
                let hub = [x, 0.074, z + z1 * out];
                m.v.push(Vertex { pos: hub, normal: [0.0, 0.0, out], part: [part, 1.0], ..NONE });
                for k in 0..14 {
                    let (s, c) = (k as f32 * std::f32::consts::TAU / 14.0).sin_cos();
                    m.v.push(Vertex { pos: [x + c * r, 0.074 + s * r, hub[2]], normal: norm([c * 0.5, s * 0.5, out]), part: [part, 1.0], ..NONE });
                    m.v.push(Vertex { pos: [x + c * r, 0.074 + s * r, hub[2] - 0.05 * out], normal: [c, s, 0.0], part: [part, 0.6], ..NONE });
                }
                for k in 0..14u32 {
                    let (p, q) = (base + 1 + k * 2, base + 1 + (k + 1) % 14 * 2);
                    m.i.extend([base, p, q, p, p + 1, q, q, p + 1, q + 1]);
                }
            }
        }
    }
    m
}

/// Soft grass: a few tussocks side by side.
fn sward() -> Mesh {
    TILE.set(looks::SWARD);
    let mut m = Mesh::default();
    for j in 0..3 {
        let a = j as f32 * 2.1 + 0.4;
        let ring = if j == 0 { 0.0 } else { 0.62 };
        let tall = if j == 0 { 1.0 } else { 0.66 + 0.26 * rnd(701, j) };
        m.tussock([a.cos() * ring, -0.10, a.sin() * ring], tall * 1.1, 0.62, 3, 702 + 7 * j);
    }
    m.one_high()
}

/// Flowers among their leaves.
fn posy() -> Mesh {
    TILE.set(looks::BLOOMS);
    let mut m = Mesh::default();
    m.tussock([0.0, -0.06, 0.0], 1.06, 0.50, 3, 711);
    m.tussock([0.42, -0.06, 0.25], 0.80, 0.40, 2, 713);
    m.one_high()
}

/// Low leafy plants: cards leaning well out, and one lying over them.
fn herbs() -> Mesh {
    TILE.set(looks::HERBS);
    let mut m = Mesh::default();
    // (Well into the ground: their lowest leaves lie on it.)
    m.tussock([0.0, -0.24, 0.0], 1.22, 0.72, 4, 721);
    m.tussock([-0.55, -0.22, 0.40], 0.88, 0.56, 3, 723);
    // Leaves flat on the soil, in the shade of the others: none of it hangs in the air.
    TILE.set(looks::SPRAY);
    m.card([-0.10, 0.07, 0.08], [0.80, 0.03, 0.10], [-0.10, 0.02, 0.78], [-0.10, -0.6, 0.08], [1.0; 3], 0.52, false);
    m.one_high()
}

/// A fern: a rosette of toothed fronds, each arching over in three lengths.
fn fernlet() -> Mesh {
    let mut m = Mesh::default();
    let tile = 2.0 * looks::FROND as f32;
    for k in 0..9 {
        let (s, c) = (k as f32 * 2.399_963 + 0.5 * rnd(731, k)).sin_cos();
        let long = 1.0 + 0.45 * rnd(732, k);
        let rise = 1.15 + 0.5 * rnd(733, k);
        let base = m.v.len() as u32;
        for j in 0..=3 {
            let t = j as f32 / 3.0;
            let (out, y) = (long * (0.25 * t + 0.75 * t * t), rise * (1.55 * t - 0.95 * t * t) - 0.05);
            // Which way it faces there: up, and back towards the middle.
            let (dx, dy) = (long * (0.25 + 1.5 * t), rise * (1.55 - 1.9 * t));
            let l = dx.hypot(dy);
            let normal = norm([-c * dy / l, dx / l + 0.35, -s * dy / l]);
            for side in [-1.0f32, 1.0] {
                let w = 0.46 * long * side;
                m.v.push(Vertex { pos: [c * out - s * w, y, s * out + c * w], normal, part: [10.0, 0.42 + 0.58 * t], uv: [tile + 0.5 + 0.49 * side, 0.99 - 0.98 * t] });
            }
        }
        for j in 0..3 {
            let a = base + j * 2;
            m.i.extend([a, a + 1, a + 3, a, a + 3, a + 2]);
        }
    }
    m.one_high()
}

/// Strands that hang down a wall behind them (-z), none as long as the next: from the edge, at 1, to 0 at the lowest.
fn ivy(far: bool) -> Mesh {
    TILE.set(looks::FINE_SPRAY);
    let mut m = Mesh::default();
    let (strands, wide) = if far { (3, 0.24) } else if SPARE.get() { (5, 0.17) } else { (9, 0.125) };
    for k in 0..strands {
        let a = |j: u32| rnd(751 + j, k);
        let x = ((k as f32 + 0.5 + 0.5 * (a(0) - 0.5)) / strands as f32 - 0.5) * 0.62;
        let end = if k == strands / 2 { 0.0 } else { 0.45 * a(1) };
        let step = wide * 1.15;
        let n = ((1.0 - end) / step).ceil() as u32;
        for j in 0..n {
            let b = |i: u32| rnd(761 + i, k * 31 + j) - 0.5;
            let t = (j as f32 + 0.5) / n as f32;
            let y = 1.0 - (1.0 - end) * t;
            // (Fuller at the top, pointed at the end; its tip out, its foot against the wall.)
            let w = wide * (1.15 - 0.45 * t) * (1.0 + 0.4 * b(0));
            let (s, c) = (0.9 * b(1)).sin_cos();
            let at = [x + 0.05 * b(2), y, 0.05 + 0.05 * b(3)];
            let lean = 0.32 + 0.5 * b(4);
            m.card(at, [c * w, 0.25 * b(5) * w, s * w], [0.30 * b(6) * w, -w, lean * w], add(at, [0.0, 0.02, -0.25]), [1.0; 3], 0.62 + 0.30 * (1.0 - t), b(7) < 0.0);
        }
    }
    m.one_high()
}

/// A stone one could pick up, or sit on: worn faces, sunk in the ground.
fn pebble() -> Mesh {
    stone(3, 741)
}

/// Broken along planes, its edges worn round.
fn stone(sub: u32, seed: u32) -> Mesh {
    let mut m = Mesh::default();
    m.ball([0.0; 3], [1.0; 3], sub, 0.0, 2.0, 1);
    let cuts: Vec<(V3, f32)> = (0..13).map(|k| (norm([rnd(seed, k) - 0.5, rnd(seed + 1, k) - 0.40, rnd(seed + 2, k) - 0.5]), 0.46 + 0.30 * rnd(seed + 3, k))).collect();
    const WORN: f32 = 0.012;
    let wide = [0.95f32, 0.70, 0.80];
    let mut faces = Vec::with_capacity(m.v.len());
    for v in &mut m.v {
        let d = norm(v.pos);
        // The nearest plane, melting into the next at the edge.
        let mut sum = (-1.0f32 / WORN).exp();
        let mut face = scale(d, sum);
        for (n, h) in &cuts {
            let c = d[0] * n[0] + d[1] * n[1] + d[2] * n[2];
            if c > 0.05 {
                let w = (-(h / c) / WORN).exp();
                sum += w;
                face = add(face, scale(*n, w));
            }
        }
        let mut r = -WORN * sum.ln();
        r *= 1.0 + 0.045 * bumps(scale(d, 2.7), 15) + 0.030 * bumps(scale(d, 7.1), 16);
        v.pos = [d[0] * r * wide[0], d[1] * r * wide[1] + 0.20, d[2] * r * wide[2]];
        faces.push(norm([face[0] / wide[0], face[1] / wide[1], face[2] / wide[2]]));
    }
    m.smooth();
    for (v, f) in m.v.iter_mut().zip(faces) {
        v.normal = norm(add(scale(v.normal, 0.25), scale(f, 0.75)));
    }
    m.one_high()
}

/// A plant at arm's length: many small cards, and nothing solid behind them.
fn at_hand(tile: u32, n: u32, long: f32, plant: impl FnOnce() -> Mesh) -> Mesh {
    TILE.set(tile);
    dressed(Leaves { n, long, wide: long, out: 0.7, heart: 0.0, crown: true }, plant)
}

/// Aleppo and umbrella pines: tufts of needles.
fn pine_close(far: bool) -> Mesh {
    if far { return parasol(true); }
    at_hand(looks::TUFTS, 60, 0.46, || parasol(false))
}

fn olive_close(far: bool) -> Mesh {
    if far { return olive(true); }
    at_hand(looks::FINE_SPRAY, 34, 0.56, || olive(false))
}

fn cypress_close(far: bool) -> Mesh {
    if far { return poplar(true); }
    at_hand(looks::FINE_SPRAY, 60, 0.50, || {
        let mut m = poplar(false);
        // Their sprays all point up.
        for v in &mut m.v {
            v.normal = norm(add(v.normal, [0.0, 0.2, 0.0]));
        }
        m
    })
}

fn oak_close(far: bool) -> Mesh {
    if far { return broadleaf(true, false); }
    at_hand(looks::SPRAY, 54, 0.46, || broadleaf(false, false))
}

/// Mastic, myrtle, rosemary: small leaves on twigs that show.
fn shrub_close(far: bool) -> Mesh {
    if far { return shrub(true); }
    let mut m = dressed(Leaves { n: 530, long: 0.045, wide: 0.0125, out: 0.8, heart: 0.04, crown: false }, || shrub(false));
    for k in 0..12 {
        let (s, c) = (k as f32 * 2.4).sin_cos();
        let out = 0.18 + 0.30 * rnd(461, k);
        m.bough([c * 0.03, -0.04, s * 0.03], [c * out, 0.55 + 0.25 * rnd(462, k), s * out], 0.020, 0.006, 4, 0.0, 0.5);
    }
    m
}

/// A smooth field of numbers, for the bumps of a stone.
fn bumps(p: V3, seed: u32) -> f32 {
    let i = p.map(f32::floor);
    let f = [p[0] - i[0], p[1] - i[1], p[2] - i[2]].map(|t| t * t * (3.0 - 2.0 * t));
    let at = |x: i32, y: i32, z: i32| rnd(seed.wrapping_add((i[0] as i32 + x) as u32).wrapping_mul(7919), ((i[1] as i32 + y) as u32).wrapping_mul(104_729) ^ (i[2] as i32 + z) as u32);
    let l = |a: f32, b: f32, t: f32| a + (b - a) * t;
    let plane = |z: i32| l(l(at(0, 0, z), at(1, 0, z), f[0]), l(at(0, 1, z), at(1, 1, z), f[0]), f[1]);
    l(plane(0), plane(1), f[2]) * 2.0 - 1.0
}

/// A block of limestone: broken faces, edges a little worn.
fn stone_close(far: bool) -> Mesh {
    if far { return boulder(true); }
    let mut m = Mesh::default();
    m.ball([0.0; 3], [1.0; 3], 4, 0.0, 2.0, 1);
    // Cut by planes, then roughened.
    let cuts: Vec<(V3, f32)> = (0..11).map(|k| (norm([rnd(471, k) - 0.5, rnd(472, k) - 0.42, rnd(473, k) - 0.5]), 0.62 + 0.26 * rnd(474, k))).collect();
    for v in &mut m.v {
        let d = norm(v.pos);
        let mut r = 1.0f32;
        for (n, h) in &cuts {
            let c = d[0] * n[0] + d[1] * n[1] + d[2] * n[2];
            if c > 0.05 { r = r.min(h / c); }
        }
        r *= 1.0 + 0.055 * bumps(scale(d, 3.1), 5) + 0.030 * bumps(scale(d, 8.3), 6) + 0.014 * bumps(scale(d, 19.0), 7);
        v.pos = [d[0] * r * 0.86, d[1] * r * 0.62 + 0.24, d[2] * r * 0.70];
    }
    m.smooth();
    m.one_high()
}

impl Mesh {
    /// Normals from the triangles around each point.
    fn smooth(&mut self) {
        let mut n = vec![[0.0f32; 3]; self.v.len()];
        for t in self.i.chunks(3) {
            let [a, b, c] = [t[0], t[1], t[2]].map(|k| self.v[k as usize].pos);
            let f = cross(add(b, scale(a, -1.0)), add(c, scale(a, -1.0)));
            // Outwards, whichever way the triangle was wound.
            let out = add(a, [0.0, -0.24, 0.0]);
            let f = if f[0] * out[0] + f[1] * out[1] + f[2] * out[2] < 0.0 { scale(f, -1.0) } else { f };
            for &k in t {
                n[k as usize] = add(n[k as usize], f);
            }
        }
        for (v, n) in self.v.iter_mut().zip(n) {
            v.normal = norm(n);
        }
    }
}

/// Lavender in flower: grey leaves, and on each stalk an ear of small flowers.
fn lavender_close(far: bool) -> Mesh {
    if far { return lavender(true); }
    let mut m = Mesh::default();
    for k in 0..150 {
        let a = k as f32 * 2.399_963;
        let out = 0.62 * ((k as f32 + 0.5) / 150.0).sqrt();
        let (s, c) = a.sin_cos();
        if k % 2 == 0 {
            m.blade([c * out * 0.3, -0.02, s * out * 0.3], a + rnd(481, k), out * 0.9, 0.52 - 0.25 * out, 0.0, 0.012, 2);
        }
        let top = 1.0 - 0.42 * out * out - 0.12 * rnd(482, k);
        let tip = [c * out, top, s * out];
        let foot = [c * out * 0.25, 0.0, s * out * 0.25];
        m.blade(foot, a, out * 0.75, top * 0.80, 0.0, 0.004, 2);
        // The ear: whorls of petals.
        for j in 0..5 {
            let y = top * 0.80 + (top * 0.20) * j as f32 / 5.0;
            let w = 0.022 * (1.0 - 0.5 * (j as f32 / 5.0));
            m.ball([tip[0], y, tip[2]], [w, w * 1.1, w], 0, 0.3, 3.0, 1960 + k * 5 + j);
        }
    }
    m.one_high()
}

/// Dry grass, blade by blade, some in ear.
fn grass_close(far: bool) -> Mesh {
    if far { return tuft(true); }
    let mut m = Mesh::default();
    for j in 0..4 {
        let a = j as f32 * 2.4;
        let ring = if j == 0 { 0.0 } else { 0.45 + 0.7 * rnd(491, j) };
        let tall = if j == 0 { 1.0 } else { 0.55 + 0.4 * rnd(492, j) };
        for k in 0..46 {
            let q = k + j * 60;
            let foot = [a.cos() * ring + 0.13 * (rnd(493, q) - 0.5), -0.03, a.sin() * ring + 0.13 * (rnd(494, q) - 0.5)];
            let h = tall * (0.55 + 0.55 * rnd(495, q));
            m.blade(foot, k as f32 * 2.4 + rnd(496, q), h * (0.15 + 0.55 * rnd(497, q)), h, h * 0.35 * rnd(498, q), 0.016, 4);
        }
    }
    m.one_high()
}

fn conifer(far: bool) -> Mesh {
    let mut m = Mesh::default();
    let (tiers, n) = if BLOB.get() { (3, 6) } else if far { (5, 6) } else { (11, 14) };
    if !far {
        m.limb([0.0, -0.08, 0.0], [0.0, 0.9, 0.0], 0.022, 0.004, 5);
    }
    for k in 0..tiers {
        let t = k as f32 / tiers as f32;
        let y = 0.1 + 0.82 * t;
        let r = 0.2 * (1.0 - t).powf(0.85) + 0.015;
        m.skirt(y, (y + if BLOB.get() { 0.45 } else if far { 0.32 } else { 0.2 } * (1.1 - t * 0.6)).min(1.0), r, n, 40 + k);
    }
    m
}

fn broadleaf(far: bool, tall: bool) -> Mesh {
    let mut m = Mesh::default();
    // Forest giants of the tropics: a long trunk under a wide, layered crown.
    let (low, wide, flat) = if tall { (0.55, 0.36, 0.17) } else { (0.3, 0.36, 0.28) };
    if far {
        for k in 0..5 {
            let a = k as f32 * 2.4;
            let ring = if k == 0 { 0.0 } else { wide * 0.5 };
            let y = if k == 0 { 0.98 - flat * 0.9 } else { low + (1.0 - low) * (0.3 + 0.12 * (k % 3) as f32) };
            m.ball([a.cos() * ring, y, a.sin() * ring], [wide * 0.62, flat * 0.95, wide * 0.62], 0, 0.15, 1.0, 5 + k);
        }
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.0, low + 0.2, 0.0], if tall { 0.028 } else { 0.034 }, 0.014, 6);
    let n = 16;
    for k in 0..n {
        let a = k as f32 * 2.4;
        let t = (k as f32 + 0.5) / n as f32;
        let ring = wide * 0.72 * (t * std::f32::consts::PI * 0.85 + 0.25).sin().max(0.0);
        let y = low + 0.08 + (1.0 - low - flat * 0.75) * t;
        let r = wide * (0.3 + 0.2 * rnd(3, k));
        let at = [a.cos() * ring, y, a.sin() * ring];
        if k % 2 == 0 {
            // (The lowest leave the trunk first.)
            m.arm([0.0, low * (0.62 + 0.75 * t), 0.0], at, 0.014 - 0.005 * t, 0.004, 5, 0.42, 1300 + k);
        }
        m.ball(at, [r, flat * (0.42 + 0.25 * rnd(4, k)), r], 1, 0.16, 1.0, 100 + k);
    }
    m
}

fn acacia(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.0, 0.84, 0.0], [0.6, 0.13, 0.6], 1, 0.2, 1.0, 6);
        m.limb([0.0, -0.08, 0.0], [0.0, 0.8, 0.0], 0.03, 0.02, 3);
        return m;
    }
    m.limb([0.0, -0.08, 0.0], [0.03, 0.42, 0.0], 0.04, 0.028, 6);
    for k in 0..7 {
        let a = k as f32 * 2.4 + 0.4;
        let ring = if k == 0 { 0.05 } else { 0.24 + 0.16 * rnd(8, k) };
        let at = [a.cos() * ring, 0.8 + 0.12 * rnd(9, k), a.sin() * ring];
        m.arm([0.03, 0.38, 0.0], at, 0.018, 0.006, 5, 0.55, 1330 + k);
        m.ball(at, [0.25 + 0.08 * rnd(10, k), 0.075, 0.25 + 0.08 * rnd(11, k)], 1, 0.16, 1.0, 200 + k);
    }
    m
}

fn shrub(far: bool) -> Mesh {
    let mut m = Mesh::default();
    if far {
        m.ball([0.0, 0.42, 0.0], [0.6, 0.55, 0.6], 0, 0.2, 1.0, 7);
        return m;
    }
    // Clumps of every size at every height, on stems that show between them: no ball.
    LOOSE.set(true);
    // Large ones low, small ones at the end of their stems, a few shoots above the rest.
    for k in 0..14 {
        let a = k as f32 * 2.4 + 0.9 * rnd(14, k);
        let shoot = k % 5 == 3;
        let ring = if k == 0 { 0.06 } else if shoot { 0.10 + 0.26 * rnd(15, k) } else { 0.20 + 0.42 * rnd(15, k) };
        let y = if k == 0 { 0.52 } else if shoot { 0.74 + 0.16 * rnd(12, k) } else { 0.18 + 0.50 * rnd(12, k) * (1.35 - ring) };
        let r = if shoot { 0.085 + 0.035 * rnd(13, k) } else { 0.11 + 0.15 * rnd(13, k) * rnd(13, k) + if k < 4 { 0.05 } else { 0.0 } };
        let at = [a.cos() * ring, y, a.sin() * ring];
        // (Half of the stems are lost in the leaves.)
        if shoot || k % 2 == 0 { m.arm([a.cos() * 0.05, -0.05, a.sin() * 0.05], at, 0.022, 0.007, 4, 0.40, 1350 + k); }
        m.ball(at, [r * 1.12, r * (0.80 + 0.45 * rnd(16, k)), r], 1, 0.2, 1.0, 300 + k);
    }
    LOOSE.set(false);
    m
}

fn boulder(far: bool) -> Mesh {
    stone(if far || ROUGH.get() || BLOB.get() { 1 } else if SPARE.get() { 2 } else { 3 }, 751)
}

/// Rings of points closed into a skin; `heart`: the middle of each ring, what the normals turn from.
fn skinned(rings: &[Vec<V3>], heart: &[V3], part: impl Fn(usize) -> [f32; 2]) -> Mesh {
    let n = rings[0].len();
    let mut m = Mesh::default();
    for (k, ring) in rings.iter().enumerate() {
        m.v.extend(ring.iter().map(|&pos| Vertex { pos, normal: [0.0, 1.0, 0.0], part: part(k), ..NONE }));
    }
    for k in 0..rings.len() - 1 {
        for j in 0..n {
            let (a, b) = ((k * n + j) as u32, (k * n + (j + 1) % n) as u32);
            m.i.extend([a, b, a + n as u32, b, b + n as u32, a + n as u32]);
        }
    }
    let mut sum = vec![[0.0f32; 3]; m.v.len()];
    for t in m.i.chunks(3) {
        let [a, b, c] = [t[0], t[1], t[2]].map(|k| m.v[k as usize].pos);
        let f = cross(add(b, scale(a, -1.0)), add(c, scale(a, -1.0)));
        for &k in t {
            let out = add(m.v[k as usize].pos, scale(heart[k as usize / n], -1.0));
            let side = if f[0] * out[0] + f[1] * out[1] + f[2] * out[2] < 0.0 { -1.0 } else { 1.0 };
            sum[k as usize] = add(sum[k as usize], scale(f, side));
        }
    }
    for (v, s) in m.v.iter_mut().zip(sum) {
        let l = (s[0] * s[0] + s[1] * s[1] + s[2] * s[2]).sqrt();
        v.normal = if l > 1e-9 { scale(s, 1.0 / l) } else { [0.0, 1.0, 0.0] };
    }
    m
}

/// A sea cave, seen from inside: a vault along z from its mouth (0) into the rock, its floor under
/// the water, a small beach at the bottom. The same section as `cave_section` (ground_caves.wgsl).
fn cave(far: bool) -> Mesh {
    if far { return boulder(true); }
    const LONG: f32 = 3.0;
    let (along, round) = (64, 48);
    let (mut rings, mut heart) = (Vec::new(), Vec::new());
    let mut lit = Vec::new();
    for k in 0..=along {
        let z = -0.6 + (LONG + 0.6) * k as f32 / along as f32;
        let t = (z / LONG).clamp(0.0, 1.0);
        let shut = (1.0 - t.powi(5)).max(0.0).sqrt().max(0.02);
        let a = (0.62 - 0.22 * t + 0.10 * (z * 2.6 + 1.0).sin()) * shut;
        let c = (1.0 - 0.42 * t + 0.08 * (z * 3.7).sin()) * shut;
        let s = ((t - 0.50) / 0.40).clamp(0.0, 1.0);
        let beach = s * s * (3.0 - 2.0 * s);
        let floor = 0.50 - 0.56 * beach;
        rings.push((0..round).map(|j| {
            let (sin, cos) = (j as f32 / round as f32 * std::f32::consts::TAU).sin_cos();
            let mut p = if sin >= 0.0 {
                let r = ((cos / a).abs().powf(2.4) + (sin / c).abs().powf(2.4)).powf(-1.0 / 2.4);
                [cos * r, sin * r, z]
            } else {
                // The floor, flat between the walls.
                let x = cos.signum() * a * (cos.abs() * 1.35).min(1.0);
                [x, -floor * ((-sin) * 1.6).min(1.0), z]
            };
            let q = [p[0] * 3.1, p[1] * 3.1, z * 2.3];
            let f = 1.08 + 0.17 * bumps(q, 21) + 0.09 * bumps(scale(q, 2.7), 22) + 0.045 * bumps(scale(q, 6.5), 23);
            // (Beds stand out all along.)
            let bed = 0.035 * (p[1] * 21.0 + 3.0 * bumps([z * 1.5, 0.0, 0.0], 24)).sin() * (p[1] * 6.0).clamp(0.0, 1.0);
            p[0] *= f + bed;
            p[1] *= if p[1] > 0.0 { f } else { 1.0 + 0.25 * bumps(scale(q, 2.0), 25) };
            p
        }).collect::<Vec<V3>>());
        heart.push([0.0, 0.25 * c, z]);
        lit.push((-z.max(0.0) * 0.85).exp());
    }
    skinned(&rings, &heart, |k| [2.2, lit[k]])
}

/// A passage right through a point of rock, one high: along z from 0 to 1 (stretched to its length by
/// `stand`, ground_trees.wgsl), a little more at both ends. The same section as `cave_section`.
fn tunnel(far: bool) -> Mesh {
    if far { return boulder(true); }
    let (along, round) = (56, 48);
    let (mut rings, mut heart) = (Vec::new(), Vec::new());
    for k in 0..=along {
        let t = -0.2 + 1.4 * k as f32 / along as f32;
        let z = t * 4.0;
        let (a, c) = (0.56 + 0.07 * (t * 9.0 + 1.0).sin(), 0.96 + 0.06 * (t * 7.0).sin());
        rings.push((0..round).map(|j| {
            let (sin, cos) = (j as f32 / round as f32 * std::f32::consts::TAU).sin_cos();
            let mut p = if sin >= 0.0 {
                let r = ((cos / a).abs().powf(2.4) + (sin / c).abs().powf(2.4)).powf(-1.0 / 2.4);
                [cos * r, sin * r, t]
            } else {
                [cos.signum() * a * (cos.abs() * 1.35).min(1.0), -0.5 * ((-sin) * 1.6).min(1.0), t]
            };
            let q = [p[0] * 3.1, p[1] * 3.1, z * 2.3];
            let f = 1.08 + 0.17 * bumps(q, 41) + 0.09 * bumps(scale(q, 2.7), 42) + 0.045 * bumps(scale(q, 6.5), 43);
            let bed = 0.035 * (p[1] * 21.0 + 3.0 * bumps([z * 1.5, 0.0, 0.0], 44)).sin() * (p[1] * 6.0).clamp(0.0, 1.0);
            p[0] *= f + bed;
            if p[1] > 0.0 { p[1] *= f; }
            p
        }).collect::<Vec<V3>>());
        heart.push([0.0, 0.25, t]);
    }
    skinned(&rings, &heart, |k| {
        let t = (-0.2 + 1.4 * k as f32 / along as f32).clamp(0.0, 1.0);
        [2.3, 1.0 - 0.45 * (t * std::f32::consts::PI).sin()]
    })
}

/// What one sees of a plant from the side, then from half above: how much of the picture it covers,
/// and the light on it.
fn seen(m: &Mesh) -> [[f32; 2]; 2] {
    const N: usize = 72;
    const TURNS: usize = 4;
    let wide = m.v.iter().map(|v| v.pos[0].hypot(v.pos[2]).max(v.pos[1].abs())).fold(1e-3, f32::max) * 2.1;
    [0.15f32, 0.75].map(|up| {
        let (su, cu) = up.sin_cos();
        let (mut on, mut light) = (0.0, 0.0);
        for turn in 0..TURNS {
            let (s, c) = (turn as f32 * 0.8 + 0.2).sin_cos();
            let mut nearest = vec![(f32::MIN, 0.0f32); N * N];
            for t in m.i.chunks_exact(3) {
                let p = [0, 1, 2].map(|k| {
                    let v = &m.v[t[k] as usize];
                    let (x, d) = (c * v.pos[0] - s * v.pos[2], s * v.pos[0] + c * v.pos[2]);
                    let at = |q: f32| (q / wide + 0.5) * N as f32;
                    ([at(x), at(v.pos[1] * cu - d * su)], d * cu + v.pos[1] * su, v.part[1])
                });
                let cross = |a: [f32; 2], b: [f32; 2], q: [f32; 2]| (b[0] - a[0]) * (q[1] - a[1]) - (q[0] - a[0]) * (b[1] - a[1]);
                let area = cross(p[0].0, p[1].0, p[2].0);
                if area.abs() < 1e-9 {
                    continue;
                }
                let span = |k: usize| {
                    let (lo, hi) = p.iter().fold((f32::MAX, f32::MIN), |(lo, hi), q| (lo.min(q.0[k]), hi.max(q.0[k])));
                    lo.max(0.0) as usize..(hi.max(0.0) as usize + 1).min(N)
                };
                for y in span(1) {
                    for x in span(0) {
                        let q = [x as f32 + 0.5, y as f32 + 0.5];
                        let w = [cross(p[1].0, p[2].0, q) / area, cross(p[2].0, p[0].0, q) / area, cross(p[0].0, p[1].0, q) / area];
                        let mix = |v: [f32; 3]| w[0] * v[0] + w[1] * v[1] + w[2] * v[2];
                        let z = mix(p.map(|p| p.1));
                        if w.iter().all(|&w| w >= 0.0) && z > nearest[y * N + x].0 {
                            nearest[y * N + x] = (z, mix(p.map(|p| p.2)));
                        }
                    }
                }
            }
            for n in nearest.iter().filter(|n| n.0 > f32::MIN) {
                (on, light) = (on + 1.0, light + n.1);
            }
        }
        [on * (wide / N as f32).powi(2) / TURNS as f32, light / f32::max(on, 1.0)]
    })
}

/// A plant for kilometres away, out of its simpler meshes: the lightest that keeps its shape,
/// filled out until it covers as much of the picture as the `full` one, as bright.
fn from_afar(full: &Mesh, plant: &dyn Fn(bool) -> Mesh) -> Mesh {
    ROUGH.set(true);
    let rough = [plant(true), plant(false)];
    ROUGH.set(false);
    let [far_r, full_r] = rough;
    let want = seen(full);
    // (On the fungi the light stands for the place on the cap, hence its colour; and what floats
    // keeps the threads that hang from it: all their pieces, and as they are.)
    let whole = full.v.iter().any(|v| v.part[0] == 3.0 || (8.5..9.5).contains(&v.part[0]));
    let mut tries = if whole { vec![full_r] } else { vec![far_r, plant(true), full_r] };
    tries.sort_by_key(|m| m.i.len());
    let covers = |m: &Mesh| {
        let got = seen(m);
        (got[0][0] / want[0][0]).min(got[1][0] / want[1][0])
    };
    let Some(mut m) = tries.into_iter().find(|m| covers(m) > 0.66) else { return Mesh { v: full.v.clone(), i: full.i.clone() } };
    // (Wider, not higher: it stands one high.)
    for _ in 0..3 {
        let got = seen(&m);
        let k = ((want[0][0] / got[0][0] + (want[1][0] / got[1][0]).sqrt()) * 0.5).clamp(0.75, 1.3);
        for v in &mut m.v {
            (v.pos[0], v.pos[2]) = (v.pos[0] * k, v.pos[2] * k);
        }
    }
    if whole {
        return m;
    }
    let got = seen(&m);
    let light = ((want[0][1] + want[1][1]) / (got[0][1] + got[1][1])).clamp(0.6, 1.5);
    for v in &mut m.v {
        v.part[1] = (v.part[1] * light).min(1.0);
    }
    m
}

pub fn flora() -> Flora {
    let mut out = Flora::default();
    let meshes: Vec<[Mesh; 4]> = std::thread::scope(|s| {
        // (What they are made for is set thread by thread.)
        let at_work: Vec<_> = (0..8).map(|k| s.spawn(move || FORMS.iter().skip(k).step_by(8).map(|&form| versions(form)).collect::<Vec<_>>())).collect();
        let mut all: Vec<_> = at_work.into_iter().map(|t| t.join().expect("meshes").into_iter()).collect();
        (0..FORMS.len()).map(|n| all[n % 8].next().expect("mesh")).collect()
    });
    for versions in meshes {
        let first = out.vertices.len();
        for (k, m) in versions.into_iter().enumerate() {
            let list = match k {
                0 | 1 => &mut out.parts,
                2 => &mut out.between,
                _ => &mut out.distant,
            };
            list.push((out.indices.len() as u32, m.i.len() as u32, out.vertices.len() as i32));
            out.vertices.extend(m.v);
            out.indices.extend(m.i);
        }
        let (from, count, base) = *out.parts.iter().rev().nth(1).expect("the near mesh");
        let around = out.indices[from as usize..(from + count) as usize].iter().map(|&i| out.vertices[(i as i32 + base) as usize].pos);
        let girth = around.filter(|p| p[1] < 0.30).map(|p| p[0].hypot(p[2])).fold(0.0, f32::max);
        // (With a little room to spare, but for the sheets of grass.)
        out.girth.push(if girth < 1.5 { girth * 1.06 } else { girth });
        out.reach.push(out.vertices[first..].iter().map(|v| v.pos.iter().map(|x| x * x).sum::<f32>().sqrt()).fold(0.0, f32::max));
    }
    out
}

/// The meshes of a form: near, far, in between, and from kilometres away.
fn versions(form: Form) -> [Mesh; 4] {
    let made = [(false, false, false), (true, false, false), (false, true, false), (false, false, true)].map(|(far, spare, blob)| {
            SPARE.set(spare);
            BLOB.set(blob);
            NEAR.set(!far && !spare && !blob);
            let plant = |far: bool| match form {
                Form::Conifer => leafy(far, looks::BOUGH, conifer),
                Form::Broadleaf => leafy(far, looks::FINE_SPRAY, |far| broadleaf(far, false)),
                Form::Tall => leafy(far, looks::FINE_SPRAY, |far| broadleaf(far, true)),
                Form::Acacia => leafy(far, looks::FINE_SPRAY, acacia),
                Form::Shrub => leafy(far, looks::FINE_SPRAY, shrub),
                Form::Boulder => boulder(far),
                Form::Vessel => leafy(far, looks::FINE_SPRAY, vessel),
                Form::Mushroom => mushroom(far),
                Form::Cluster => cluster(far),
                Form::Coral => coral(far),
                Form::Cushion => cushion(far),
                Form::Reeds => reeds(far),
                Form::Cypress => leafy(far, looks::FINE_SPRAY, cypress),
                Form::Giant => leafy(far, looks::FINE_SPRAY, giant),
                Form::Stump => stump(far),
                Form::Log => log(far),
                Form::Poplar => leafy(far, looks::SPRAY, poplar),
                Form::Cherry => leafy(far, looks::SPRAY, cherry),
                Form::Fern => fern(far),
                Form::Snag => snag(far),
                Form::Crystal => crystal(far),
                Form::Palm => palm(far),
                Form::Treefern => treefern(far),
                Form::Windbent => leafy(far, looks::FINE_SPRAY, windbent),
                Form::Column => column(far),
                Form::Stack => stack(far),
                Form::Kelp => kelp(far),
                Form::Barnacle => barnacle(far),
                Form::Frill => frill(far),
                Form::Mangrove => leafy(far, looks::SPRAY, mangrove),
                Form::Spikes => spikes(far),
                Form::Pagoda => pagoda(far),
                Form::Balloon => balloon(far),
                Form::Floater => floater(far),
                Form::Lily => lily(far),
                Form::Lotus => lotus(far),
                Form::Geyser => geyser(far),
                Form::Terrace => terrace(far),
                Form::Lantern => lantern(far),
                Form::Tuft => tuft(far),
                Form::Gum => leafy(far, looks::FINE_SPRAY, gum),
                Form::Spinifex => spinifex(far),
                Form::Mound => mound(far),
                Form::Parasol => leafy(far, looks::TUFTS, parasol),
                Form::Olive => leafy(far, looks::FINE_SPRAY, olive),
                Form::Lavender => lavender(far),
                Form::Saguaro => saguaro(far),
                Form::Candelabra => candelabra(far),
                Form::Agave => agave(far),
                Form::Barrel => barrel(far),
                Form::Juniper => leafy(far, looks::FINE_SPRAY, juniper),
                Form::Hoodoo => hoodoo(far),
                Form::Welwitschia => welwitschia(far),
                Form::Dome => dome(far),
                Form::Pillar => pillar(far),
                Form::PineClose => pine_close(far),
                Form::OliveClose => olive_close(far),
                Form::CypressClose => cypress_close(far),
                Form::OakClose => oak_close(far),
                Form::ShrubClose => shrub_close(far),
                Form::StoneClose => stone_close(far),
                Form::LavenderClose => lavender_close(far),
                Form::GrassClose => grass_close(far),
                Form::PineMid => pine_mid(far),
                Form::OliveMid => olive_mid(far),
                Form::CypressMid => cypress_mid(far),
                Form::OakMid => oak_mid(far),
                Form::ShrubMid => shrub_mid(far),
                Form::Cave => cave(far),
                Form::Tunnel => tunnel(far),
                Form::Feather => feather(far),
                Form::Tallgrass => tallgrass(far),
                Form::Flowers => flowers(far),
                Form::Aloe => aloe(far),
                Form::Baobab => leafy(far, looks::FINE_SPRAY, baobab),
                Form::Aspen => leafy(far, looks::SPRAY, aspen),
                Form::Arch => arch(far),
                Form::Needles => needles(far),
                Form::Spire => leafy(far, looks::BOUGH, spire),
                Form::Ghost => leafy(far, looks::BOUGH, ghost),
                Form::Senecio => senecio(far),
                Form::Moss => cushion(far || BLOB.get()),
                Form::Heather => lavender(far || BLOB.get()),
                Form::Sward => sward(),
                Form::Posy => posy(),
                Form::Fernlet => fernlet(),
                Form::Herbs => herbs(),
                Form::Pebble => pebble(),
                Form::Ivy => ivy(far || BLOB.get()),
                Form::Flame => leafy(far, looks::FINE_SPRAY, flame),
                Form::Block => tower(far || BLOB.get(), &[(0.0, 1.0, 1.0)], 4, 0.0),
                Form::Setback => tower(far || BLOB.get(), &[(0.0, 0.16, 1.0), (0.16, 0.58, 0.80), (0.58, 0.84, 0.60), (0.84, 1.0, 0.38)], 4, 0.0),
                Form::Roundtower => tower(far || BLOB.get(), &[(0.0, 0.06, 1.0), (0.06, 0.93, 0.80), (0.93, 1.0, 0.62)], 28, 0.0),
                Form::Court => court(far || BLOB.get()),
                Form::Lamp => lamp(far || BLOB.get()),
                Form::Car => car(far || BLOB.get()),
                Form::Needle => tower(far || BLOB.get(), &[(0.0, 0.05, 1.0), (0.05, 0.70, 0.52), (0.70, 0.735, 0.74), (0.735, 0.86, 0.24)], 24, 0.45),
            };
            let mut m = plant(far);
            if blob {
                BLOB.set(false);
                let full = plant(false);
                // (As it was: it has no shape of its own for it.)
                if full.i.len() == m.i.len() {
                    m = from_afar(&full, &plant);
                }
            }
            m
        });
    BLOB.set(false);
    made
}

#[cfg(test)]
mod tests {
    /// From kilometres away the plants without a shape of their own for it are light, and cover as
    /// much of the picture as they do from nearby, as bright.
    #[test]
    fn distant_plants_are_light_and_look_the_same() {
        let f = super::flora();
        let mesh = |(first, count, base): (u32, u32, i32)| super::Mesh {
            v: f.vertices.clone(),
            i: f.indices[first as usize..(first + count) as usize].iter().map(|&k| (k as i32 + base) as u32).collect(),
        };
        // (seen() frames the plant by its vertices: those of this one alone.)
        let alone = |m: super::Mesh| {
            let v = m.i.iter().map(|&k| m.v[k as usize]).collect::<Vec<_>>();
            super::Mesh { i: (0..v.len() as u32).collect(), v }
        };
        for form in super::FORMS {
            let (full, far) = (f.parts[form as usize * 2], f.distant[form as usize]);
            // (Those of some world's flora: the others are never drawn from there.)
            if !(0..=planetgen_core::BIOTAS.len() as u32).any(|b| super::slots(b).contains(&form)) {
                continue;
            }
            assert!(far.1 <= 1100 * 3, "{form:?} has {} triangles", far.1 / 3);
            let own = [18, 20, 40, 48, 56, 72, 78, 80, 120].contains(&(far.1 / 3));
            let (a, b) = (super::seen(&alone(mesh(full))), super::seen(&alone(mesh(far))));
            // (Cards are seen here as whole squares: what is cut out of them does not show.)
            let cards = mesh(full).i.iter().any(|&k| f.vertices[k as usize].part[0] == 10.0);
            for (a, b) in a.iter().zip(&b).filter(|_| !own && !cards) {
                let (area, light) = (b[0] / a[0], b[1] / a[1]);
                assert!((0.8..1.25).contains(&area) && (0.85..1.18).contains(&light), "{form:?} {area} {light}");
            }
        }
    }

    #[test]
    fn meshes_stand_one_high() {
        let f = super::flora();
        let city = super::slots(super::CITY);
        assert_eq!(f.parts.len(), super::FORMS.len() * 2);
        for (k, &(first, count, base)) in f.parts.iter().enumerate() {
            let ys = f.indices[first as usize..(first + count) as usize].iter().map(|&i| f.vertices[(i as i32 + base) as usize].pos[1]);
            let top = ys.fold(0.0f32, f32::max);
            // (The vault of a cave swells over its one.)
            let most = if matches!(super::FORMS[k / 2], super::Form::Cave | super::Form::Tunnel) { 1.4 } else { 1.25 };
            assert!((0.7..most).contains(&top) || super::FORMS[k / 2] == super::Form::Car, "{k}: {top}");
            if k % 2 == 1 && city.contains(&super::FORMS[k / 2]) { continue; }
            // Light enough to be sown by the thousand; the far ones by the hundred thousand.
            let form = super::FORMS[k / 2];
            let most = match (k % 2 == 1, form) {
                (false, super::Form::Giant) => 16_000,
                // One or none to a hectare.
                (false, super::Form::Floater) => 4000,
                // A few dozen of them.
                (false, super::Form::Cave | super::Form::Tunnel) => 7_000,
                // At arm's length: some hundreds of them at most.
                (false, f) if super::close(planetgen_core::PROVENCE).contains(&f) => 24_000,
                (false, f) if super::middle(planetgen_core::PROVENCE).contains(&f) => 5_000,
                (false, _) => 8000,
                (true, super::Form::Floater) => 420,
                (true, f) if super::SMALL.contains(&f) => 1400,
                (true, _) => 210,
            };
            assert!(count / 3 <= most, "{form:?} far {}: {} triangles", k % 2, count / 3);
        }
    }

    #[test]
    fn forms_are_ranked_as_listed() {
        for (k, f) in super::FORMS.iter().enumerate() {
            assert_eq!(*f as usize, k);
        }
        // The usual flora keeps the meshes it always had, in their order.
        assert_eq!(super::slots(0)[..6], super::FORMS[..6]);
    }

    #[test]
    fn normals_are_sound() {
        for v in super::flora().vertices {
            let l = v.normal.iter().map(|x| x * x).sum::<f32>().sqrt();
            assert!((0.8..1.2).contains(&l), "{:?}", v);
        }
    }
}
