//! What a ship is made of: a list of parts with heights, in metres, nose up (towards -y).

use crate::rng::Rng;
use crate::{Army, Class, Spec};

type P = [f32; 2];

#[derive(Clone, Debug)]
pub enum Shape {
    Circle(f32),
    /// Half sizes, and how much the corners are cut.
    Box(f32, f32, f32),
    Poly(Vec<P>),
    /// Half widths evenly spaced between `y0` and `y1`, drawn between `cut.0` and `cut.1`
    /// and `inset` metres inside the edge.
    Hull { y0: f32, y1: f32, half: std::sync::Arc<Vec<f32>>, inset: f32, cut: (f32, f32) },
}

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Profile {
    /// The height rises straight over this distance from the edge.
    Bevel(f32),
    /// ... or round.
    Round(f32),
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Op {
    Add,
    /// Digs down to `z1`.
    Carve,
    /// Only the material, where the height is between `z0` and `z1`.
    Paint,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Mat {
    Hull,
    Deck,
    Trim,
    Upper,
    Gun,
    Dark,
    Accent,
    Mark,
    Glass,
    Glow,
    CargoA,
    CargoB,
    CargoC,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tex {
    Plates,
    Planks,
    Shell,
    Smooth,
    Mech,
    Plain,
}

pub struct Material {
    pub color: [f32; 3],
    pub shine: f32,
    pub emit: f32,
    pub tex: Tex,
}

pub struct Part {
    pub shape: Shape,
    pub x: f32,
    pub y: f32,
    /// Clockwise, radians.
    pub angle: f32,
    pub z0: f32,
    pub z1: f32,
    pub profile: Profile,
    pub mat: Mat,
    pub op: Op,
}

pub struct Plume {
    pub x: f32,
    pub y: f32,
    pub r: f32,
    pub len: f32,
}

/// What can change without the ship being another one.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Pose {
    /// Turrets turned from their rest, degrees, to starboard.
    pub aim: f32,
    /// Engine power, 0 to 1.
    pub thrust: f32,
    /// Dirt and worn paint, 0 to 1.
    pub wear: f32,
}

impl Default for Pose {
    fn default() -> Self {
        Pose { aim: 0.0, thrust: 0.7, wear: 0.45 }
    }
}

pub struct Design {
    pub spec: Spec,
    pub name: String,
    pub parts: Vec<Part>,
    pub plumes: Vec<Plume>,
    pub mats: Vec<Material>,
    pub glow: [f32; 3],
    pub dirt: [f32; 3],
    pub wear: f32,
    /// Overall length and widest half width of the hull.
    pub length: f32,
    pub beam: f32,
    /// Size of the armour plates.
    pub plate: f32,
    /// Main turrets with their barrels, light guns, launch cells, craft carried.
    pub turrets: (u32, u32),
    pub light_guns: u32,
    pub cells: u32,
    pub craft: u32,
    pub crew: u32,
}

fn turn(p: P, a: f32) -> P {
    let (s, c) = a.sin_cos();
    [p[0] * c - p[1] * s, p[0] * s + p[1] * c]
}

impl Part {
    /// A point of the ship in the part's own axes.
    pub fn local(&self, p: P) -> P {
        let q = [p[0] - self.x, p[1] - self.y];
        if self.angle == 0.0 { q } else { turn(q, -self.angle) }
    }

    /// Distance inside the edge; negative or zero outside.
    pub fn depth(&self, p: P) -> f32 {
        let [x, y] = self.local(p);
        match &self.shape {
            Shape::Circle(r) => r - (x * x + y * y).sqrt(),
            Shape::Box(a, b, cut) => {
                let (dx, dy) = (a - x.abs(), b - y.abs());
                dx.min(dy).min((dx + dy - cut) * std::f32::consts::FRAC_1_SQRT_2)
            }
            Shape::Hull { y0, y1, half, inset, cut } => {
                let n = half.len() - 1;
                let t = (y - y0) / (y1 - y0) * n as f32;
                if !(0.0..n as f32).contains(&t) {
                    return -1.0;
                }
                let k = t as usize;
                let (a, b) = (half[k], half[k + 1]);
                let w = a + (b - a) * (t - k as f32);
                let slope = (b - a) * n as f32 / (y1 - y0);
                let side = (w - x.abs()) / (1.0 + slope * slope).sqrt();
                let ends = (y - (y0 + inset).max(cut.0)).min((y1 - inset).min(cut.1) - y);
                (side - inset).min(ends)
            }
            Shape::Poly(v) => {
                let (mut best, mut inside) = (f32::MAX, false);
                for i in 0..v.len() {
                    let (a, b) = (v[i], v[(i + 1) % v.len()]);
                    let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
                    let (wx, wy) = (x - a[0], y - a[1]);
                    let t = ((wx * ex + wy * ey) / (ex * ex + ey * ey).max(1e-9)).clamp(0.0, 1.0);
                    let (dx, dy) = (wx - ex * t, wy - ey * t);
                    best = best.min(dx * dx + dy * dy);
                    if (a[1] > y) != (b[1] > y) && x < ex * (y - a[1]) / ey + a[0] {
                        inside = !inside;
                    }
                }
                if inside { best.sqrt() } else { -1.0 }
            }
        }
    }

    pub fn outline(&self) -> Vec<P> {
        let own: Vec<P> = match &self.shape {
            Shape::Circle(r) => (0..32).map(|i| turn([*r, 0.0], i as f32 * std::f32::consts::TAU / 32.0)).collect(),
            Shape::Box(a, b, c) => {
                let c = c.min(*a).min(*b);
                vec![[-a + c, -b], [a - c, -b], [*a, -b + c], [*a, b - c], [a - c, *b], [-a + c, *b], [-a, b - c], [-a, -b + c]]
            }
            Shape::Poly(v) => v.clone(),
            Shape::Hull { y0, y1, half, inset, cut } => {
                let n = half.len() - 1;
                let (lo, hi) = ((y0 + inset).max(cut.0), (y1 - inset).min(cut.1));
                let side: Vec<P> = (0..=n)
                    .map(|k| [(half[k] - inset).max(0.0), y0 + (y1 - y0) * k as f32 / n as f32])
                    .filter(|p| p[1] >= lo && p[1] <= hi && p[0] > 0.0)
                    .collect();
                side.iter().copied().chain(side.iter().rev().map(|p| [-p[0], p[1]])).collect()
            }
        };
        own.into_iter().map(|p| turn(p, self.angle)).map(|p| [p[0] + self.x, p[1] + self.y]).collect()
    }

    pub fn bounds(&self) -> [f32; 4] {
        self.outline().iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])])
    }
}

impl Design {
    /// Everything drawn, engine trails included, with a margin; centred on the keel.
    pub fn bounds(&self) -> [f32; 4] {
        let mut b = self.solid();
        for p in &self.plumes {
            b[3] = b[3].max(p.y + p.len);
        }
        let m = self.length * 0.02;
        let side = b[2].max(-b[0]) + m;
        [-side, b[1] - m, side, b[3] + m]
    }

    /// The ship alone.
    pub fn solid(&self) -> [f32; 4] {
        self.parts.iter().map(|p| p.bounds()).fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, q| [b[0].min(q[0]), b[1].min(q[1]), b[2].max(q[2]), b[3].max(q[3])])
    }
}

fn rgb(h: u32) -> [f32; 3] {
    [(h >> 16 & 255) as f32 / 255.0, (h >> 8 & 255) as f32 / 255.0, (h & 255) as f32 / 255.0]
}

/// Materials in the order of `Mat`, glow and dirt.
fn palette(army: Army, r: &mut Rng) -> (Vec<Material>, [f32; 3], [f32; 3]) {
    use Tex::*;
    // Hull, deck, trim, upper works, guns, dark, accents (one drawn), marks, glow, dirt.
    let (c, accents, glow, dirt): ([u32; 7], [u32; 3], u32, u32) = match army {
        Army::Union => ([0x7d858d, 0x646c74, 0x545b63, 0x9aa1a7, 0x8b9299, 0x2b3036, 0xc2c6c9], [0x3d5f86, 0x3d5f86, 0x8a443c], 0x58b4ff, 0x3a3128),
        Army::Empire => ([0x5f656b, 0xa3885f, 0x575d64, 0x8d9296, 0x878d92, 0x26282c, 0xd9cda8], [0x7a332c, 0x9a7a3c, 0x5e303a], 0xffa14a, 0x2e2419),
        Army::Forges => ([0x6e5a4b, 0x57504a, 0x45403c, 0x7f6a56, 0x5e5a56, 0x211e1c, 0xc9b48a], [0xa8642f, 0x9a432a, 0xaa8632], 0xff6a26, 0x5a2c12),
        Army::Sylve => ([0xb9beba, 0x98a3a4, 0x72858a, 0xc8cac4, 0xadb7b5, 0x33434a, 0xc7a75c], [0x3a7d79, 0xa1854e, 0x55709a], 0x5cffe0, 0x5d5f55),
        Army::Essaim => ([0x4e4058, 0x3c3347, 0x2d2636, 0x65506e, 0x574a60, 0x17131c, 0x8f7a98], [0x6e3557, 0x55693a, 0x80452f], 0xe24dff, 0x1f2a18),
        Army::Consortium => ([0xa5a39c, 0x747574, 0x5b5e61, 0xb8b6ae, 0x96989a, 0x2c2e31, 0xc9c7bf], [0xc0943a, 0xc0943a, 0xb56a35], 0x9fd0ff, 0x40362a),
    };
    let accent = r.pick(&accents);
    // Each ship leaves the yard with a slightly different paint.
    let k = r.range(0.92, 1.07);
    let warm = r.range(-0.018, 0.018);
    let skin = if army == Army::Essaim { Shell } else if army == Army::Sylve { Smooth } else { Plates };
    let deck = match army {
        Army::Empire => Planks,
        Army::Essaim => Shell,
        Army::Sylve => Smooth,
        _ => Plates,
    };
    let m = |h: u32, tex: Tex, shine: f32| {
        let c = rgb(h);
        Material { color: [c[0] * k + warm, c[1] * k, c[2] * k - warm], shine, emit: 0.0, tex }
    };
    let gloss = if matches!(army, Army::Sylve | Army::Essaim) { 0.7 } else { 0.32 };
    let g = rgb(glow);
    let mats = vec![
        m(c[0], skin, gloss),
        m(c[1], deck, gloss * 0.5),
        m(c[2], skin, gloss),
        m(c[3], if army == Army::Essaim { Shell } else { Smooth }, gloss),
        m(c[4], if army == Army::Essaim { Shell } else { Smooth }, gloss * 1.3),
        m(c[5], Mech, 0.15),
        m(accent, skin, gloss),
        m(c[6], Plain, 0.1),
        Material { color: [0.10, 0.17, 0.24], shine: 1.8, emit: 0.0, tex: Plain },
        Material { color: [g[0] * 0.6 + 0.4, g[1] * 0.6 + 0.4, g[2] * 0.6 + 0.4], shine: 0.0, emit: 1.1, tex: Plain },
        m(accent, Mech, 0.2),
        m([0x5d7486, 0x7d6b4a, 0x6b4334, 0x9ab4ae, 0x5c3a63, 0x44708c][army as usize], Mech, 0.2),
        m([0x8a8f92, 0x56604d, 0x3f4a4a, 0xcbb98d, 0x3f4f34, 0xa34a2b][army as usize], Mech, 0.2),
    ];
    (mats, g, rgb(dirt))
}

/// Size and arms of a class: length (m), length over width, main turrets fore and aft,
/// barrels, turret size (in half widths), light guns a side, storeys, engines.
struct Plan {
    length: f32,
    slim: f32,
    fore: i32,
    aft: i32,
    barrels: i32,
    gun: f32,
    light: i32,
    tiers: i32,
    engines: i32,
}

fn plan(c: Class) -> Plan {
    let p = |length, slim, fore, aft, barrels, gun, light, tiers, engines| Plan { length, slim, fore, aft, barrels, gun, light, tiers, engines };
    match c {
        Class::Fighter => p(17.0, 4.3, 0, 0, 0, 0.0, 0, 0, 2),
        Class::Corvette => p(78.0, 4.0, 1, 0, 2, 0.42, 1, 2, 2),
        Class::Frigate => p(132.0, 5.2, 1, 1, 2, 0.44, 2, 2, 2),
        Class::Stealth => p(170.0, 5.0, 0, 0, 0, 0.0, 0, 1, 2),
        Class::Destroyer => p(195.0, 6.2, 2, 1, 2, 0.47, 3, 2, 3),
        Class::Cruiser => p(305.0, 6.0, 2, 2, 3, 0.5, 4, 3, 4),
        Class::Freighter => p(360.0, 4.4, 0, 0, 0, 0.0, 1, 2, 3),
        Class::Battleship => p(470.0, 5.2, 2, 1, 3, 0.56, 6, 4, 4),
        Class::Carrier => p(590.0, 4.3, 0, 0, 0, 0.0, 5, 3, 4),
        Class::Dreadnought => p(690.0, 4.9, 3, 2, 3, 0.5, 8, 5, 6),
    }
}

/// The outline of the hull: half widths (0 to 1) at places along it (0 nose, 1 stern).
fn outline(army: Army, class: Class, r: &mut Rng) -> (Vec<P>, bool) {
    let j = |r: &mut Rng, v: f32, d: f32| v + r.range(-d, d);
    if class == Class::Stealth && army != Army::Essaim {
        let m = r.range(0.62, 0.8);
        match army {
            // A slab with a cut bow; an arrow with shoulders; a flat dart with a tail boom.
            Army::Forges => return (vec![[0.0, 0.3], [0.1, 0.48], [0.34, 0.56], [0.42, j(r, 0.86, 0.06)], [m, 1.0], [0.9, 0.9], [1.0, 0.55]], false),
            Army::Consortium => return (vec![[0.0, 0.16], [0.06, 0.4], [0.3, 0.46], [0.5, j(r, 0.6, 0.06)], [m, 1.0], [m + 0.14, 0.95], [m + 0.17, 0.5], [1.0, 0.42]], false),
            Army::Empire => return (vec![[0.0, 0.04], [0.12, 0.4], [0.3, j(r, 0.6, 0.06)], [0.5, 0.84], [m, 1.0], [0.9, 0.8], [1.0, 0.46]], true),
            _ => {}
        }
        return (vec![[0.0, 0.03], [0.3, j(r, 0.42, 0.06)], [m, 1.0], [0.92, j(r, 0.62, 0.12)], [1.0, 0.3]], army == Army::Sylve);
    }
    match army {
        // Warships of the sea: a sharp bow, a long straight side, a rounded stern.
        Army::Union | Army::Empire => {
            let full = if army == Army::Empire { 0.08 } else { 0.0 };
            let v = vec![
                [0.0, 0.05],
                [0.03, 0.17 + full * 0.5],
                [0.13, j(r, 0.47, 0.05) + full],
                [0.27, j(r, 0.79, 0.05) + full * 0.7],
                [j(r, 0.44, 0.04), 1.0],
                [j(r, 0.66, 0.04), 1.0],
                [0.84, j(r, 0.86, 0.05)],
                [0.95, j(r, 0.66, 0.08)],
                [1.0, j(r, 0.48, 0.1)],
            ];
            (v, true)
        }
        // Blocks bolted together: every step is a corner.
        Army::Forges => {
            let nose = r.range(0.34, 0.62);
            let mut v = vec![[0.0, nose * 0.8], [0.03, nose]];
            let mut t = 0.03;
            let mut w = nose;
            while t < 0.84 {
                t += r.range(0.09, 0.2);
                v.push([t.min(0.93), w]);
                w = if t < 0.45 { (w + r.range(0.12, 0.34)).min(1.0) } else { r.range(0.7, 1.0) };
                v.push([(t + r.range(0.012, 0.03)).min(0.95), w]);
            }
            v.push([1.0, w * 0.92]);
            (v, false)
        }
        Army::Sylve => {
            let m = r.range(0.58, 0.74);
            (vec![[0.0, 0.015], [0.18, j(r, 0.2, 0.04)], [0.4, j(r, 0.52, 0.08)], [m, 1.0], [0.88, j(r, 0.62, 0.12)], [1.0, j(r, 0.24, 0.08)]], true)
        }
        Army::Essaim => {
            let neck = r.range(0.3, 0.46);
            (
                vec![[0.0, 0.05], [0.07, j(r, 0.36, 0.08)], [0.17, j(r, 0.56, 0.1)], [neck, j(r, 0.4, 0.08)], [neck + 0.22, 1.0], [0.8, j(r, 0.74, 0.1)], [0.92, j(r, 0.36, 0.08)], [1.0, 0.1]],
                true,
            )
        }
        // A cabin, a beam, an engine block.
        Army::Consortium => {
            let (a, b, c) = (r.range(0.5, 0.78), r.range(0.56, 0.74), r.range(0.84, 1.0));
            (vec![[0.0, a * 0.62], [0.035, a], [0.17, a], [0.2, b], [0.68, b], [0.715, c], [0.95, c], [1.0, c * 0.8]], false)
        }
    }
}

/// Samples an outline: through straight lines, or a monotone curve.
fn sample(pts: &[P], smooth: bool, half: f32) -> Vec<f32> {
    let n = pts.len();
    let d: Vec<f32> = (0..n - 1).map(|i| (pts[i + 1][1] - pts[i][1]) / (pts[i + 1][0] - pts[i][0]).max(1e-4)).collect();
    let m: Vec<f32> = (0..n)
        .map(|i| {
            if i == 0 {
                d[0]
            } else if i == n - 1 {
                d[n - 2]
            } else if d[i - 1] * d[i] <= 0.0 {
                0.0
            } else {
                2.0 * d[i - 1] * d[i] / (d[i - 1] + d[i])
            }
        })
        .collect();
    (0..=400)
        .map(|k| {
            let t = k as f32 / 400.0;
            let i = pts.iter().rposition(|p| p[0] <= t).unwrap_or(0).min(n - 2);
            let h = (pts[i + 1][0] - pts[i][0]).max(1e-4);
            let u = ((t - pts[i][0]) / h).clamp(0.0, 1.0);
            let (a, b) = (pts[i][1], pts[i + 1][1]);
            let w = if smooth {
                let (u2, u3) = (u * u, u * u * u);
                (2.0 * u3 - 3.0 * u2 + 1.0) * a + (u3 - 2.0 * u2 + u) * h * m[i] + (3.0 * u2 - 2.0 * u3) * b + (u3 - u2) * h * m[i + 1]
            } else {
                a + (b - a) * u
            };
            w.max(0.0) * half
        })
        .collect()
}

fn ellipse(a: f32, b: f32) -> Shape {
    Shape::Poly((0..36).map(|i| (i as f32 * std::f32::consts::TAU / 36.0).sin_cos()).map(|(s, c)| [a * s, -b * c]).collect())
}

/// A drop: round ahead, pointed aft.
fn drop(a: f32, b: f32) -> Shape {
    Shape::Poly(
        (0..36)
            .map(|i| {
                let t = i as f32 / 36.0 * std::f32::consts::TAU;
                let y = -t.cos();
                [a * t.sin() * (1.0 - 0.42 * y), b * y]
            })
            .collect(),
    )
}

/// Where parts are being added: an origin turned by an angle.
#[derive(Clone, Copy)]
struct Frame {
    x: f32,
    y: f32,
    angle: f32,
}

struct Yard {
    d: Design,
    half: std::sync::Arc<Vec<f32>>,
    /// Half the length, half the width.
    l: f32,
    b: f32,
    /// Heights of the hull's edge and of the deck.
    side: f32,
    deck: f32,
    /// Places taken on the deck: x, y, half width, half length.
    taken: Vec<[f32; 4]>,
    pose: Pose,
}

const SHIP: Frame = Frame { x: 0.0, y: 0.0, angle: 0.0 };

impl Yard {
    fn put(&mut self, f: Frame, shape: Shape, p: P, z: (f32, f32), profile: Profile, mat: Mat) {
        self.lay(f, shape, p, 0.0, z, profile, mat, Op::Add);
    }

    #[allow(clippy::too_many_arguments)]
    fn lay(&mut self, f: Frame, shape: Shape, p: P, angle: f32, z: (f32, f32), profile: Profile, mat: Mat, op: Op) {
        let q = turn(p, f.angle);
        self.d.parts.push(Part { shape, x: f.x + q[0], y: f.y + q[1], angle: f.angle + angle, z0: z.0, z1: z.1, profile, mat, op });
    }

    /// Paint on what lies between two heights.
    fn paint(&mut self, shape: Shape, p: P, z: (f32, f32), mat: Mat) {
        self.lay(SHIP, shape, p, 0.0, z, Profile::Bevel(1.0), mat, Op::Paint);
    }

    fn hull(&self, inset: f32, t0: f32, t1: f32) -> Shape {
        let y = |t: f32| (t * 2.0 - 1.0) * self.l;
        Shape::Hull { y0: -self.l, y1: self.l, half: self.half.clone(), inset, cut: (y(t0), y(t1)) }
    }

    /// Half width of the hull at a height of the drawing.
    fn width(&self, y: f32) -> f32 {
        let t = ((y + self.l) / (2.0 * self.l)).clamp(0.0, 1.0);
        self.half[(t * (self.half.len() - 1) as f32) as usize]
    }

    /// Narrowest half width over a stretch.
    fn narrow(&self, y: f32, reach: f32) -> f32 {
        (0..=8).map(|k| self.width(y - reach + reach * k as f32 / 4.0)).fold(f32::MAX, f32::min)
    }

    fn at(&self, t: f32) -> f32 {
        (t * 2.0 - 1.0) * self.l
    }

    fn free(&self, x: f32, y: f32, a: f32, b: f32) -> bool {
        self.taken.iter().all(|t| (x - t[0]).abs() > a + t[2] || (y - t[1]).abs() > b + t[3])
    }

    fn army(&self) -> Army {
        self.d.spec.army
    }

    /// A gun barrel from the mounting, pointing up the frame.
    fn barrel(&mut self, f: Frame, x: f32, from: f32, len: f32, r: f32, z: f32) {
        let round = Profile::Round(r);
        self.put(f, Shape::Box(r, len * 0.5, 0.0), [x, from - len * 0.5], (z - r, z + r), round, Mat::Gun);
        // Thicker at the root, a collar at the muzzle.
        self.put(f, Shape::Box(r * 1.45, len * 0.17, 0.0), [x, from - len * 0.15], (z - r, z + r * 1.4), Profile::Round(r * 1.45), Mat::Gun);
        self.put(f, Shape::Box(r * 1.3, r * 1.2, 0.0), [x, from - len + r], (z - r, z + r * 1.25), Profile::Round(r * 1.3), Mat::Dark);
    }

    /// A main turret `s` metres in half width. `aft`: it looks astern at rest.
    fn turret(&mut self, x: f32, y: f32, z: f32, s: f32, barrels: i32, aft: bool, r: &mut Rng) {
        let aim = self.pose.aim.to_radians();
        // Fore and aft turrets come round to the same side.
        let angle = if aft { std::f32::consts::PI - aim } else { aim };
        let f = Frame { x, y, angle };
        let foot = SHIP;
        let h = s * 0.62;
        self.put(foot, Shape::Circle(s * 1.02), [x, y], (z - s, z + s * 0.12), Profile::Bevel(s * 0.08), Mat::Trim);
        let z = z + s * 0.12;
        let gun = z + h * 0.5;
        match self.army() {
            Army::Union | Army::Empire | Army::Consortium => {
                let wide = self.army() == Army::Empire;
                let (a, back) = if wide { (0.94, 1.1) } else { (0.84, 0.98) };
                let gap = if barrels > 2 { 0.5 } else { 0.64 };
                for k in 0..barrels {
                    let u = (k as f32 - (barrels - 1) as f32 * 0.5) * gap;
                    self.barrel(f, u * s, -s * 0.6, s * r_len(barrels), s * 0.092, gun);
                }
                let body = vec![[-0.5 * s, -0.86 * s], [0.5 * s, -0.86 * s], [a * s, -0.3 * s], [a * s, 0.62 * s], [0.6 * s, back * s], [-0.6 * s, back * s], [-a * s, 0.62 * s], [-a * s, -0.3 * s]];
                self.put(f, Shape::Poly(body), [0.0, 0.0], (z, z + h), Profile::Bevel(s * 0.3), Mat::Gun);
                let roof = z + h;
                if wide {
                    // Range finder across the back.
                    self.put(f, Shape::Box(s * 1.16, s * 0.12, s * 0.05), [0.0, s * 0.66], (z, roof + s * 0.08), Profile::Bevel(s * 0.06), Mat::Gun);
                }
                self.put(f, Shape::Box(s * 0.2, s * 0.24, s * 0.06), [-s * 0.34, s * 0.2], (roof, roof + s * 0.1), Profile::Bevel(s * 0.05), Mat::Upper);
                self.put(f, Shape::Circle(s * 0.13), [s * 0.34, s * 0.3], (roof, roof + s * 0.12), Profile::Round(s * 0.13), Mat::Upper);
                self.lay(f, Shape::Box(s * 0.62, s * 0.05, 0.0), [0.0, -s * 0.22], 0.0, (z, roof + s * 0.02), Profile::Bevel(1.0), Mat::Accent, Op::Paint);
            }
            Army::Forges => {
                let n = (barrels - 1).max(1);
                for k in 0..n {
                    let u = (k as f32 - (n - 1) as f32 * 0.5) * 0.86;
                    self.barrel(f, u * s, -s * 0.6, s * 1.75, s * 0.18, gun);
                }
                self.put(f, Shape::Box(s * 0.95, s * 0.9, s * 0.24), [0.0, 0.0], (z, z + h * 1.1), Profile::Bevel(s * 0.16), Mat::Gun);
                self.put(f, Shape::Box(s * 0.6, s * 0.42, s * 0.1), [0.0, s * 0.3], (z + h, z + h * 1.4), Profile::Bevel(s * 0.1), Mat::Hull);
                self.lay(f, Shape::Box(s * 0.95, s * 0.12, 0.0), [0.0, -s * 0.55], 0.0, (z, z + h * 1.2), Profile::Bevel(1.0), Mat::Accent, Op::Paint);
            }
            Army::Sylve => {
                // One long lance between two blades.
                self.barrel(f, 0.0, -s * 0.2, s * 2.5, s * 0.1, gun);
                for m in [-1.0, 1.0] {
                    self.put(f, Shape::Poly(vec![[m * s * 0.16, -s * 2.1], [m * s * 0.36, -s * 0.8], [m * s * 0.5, s * 0.3], [m * s * 0.14, s * 0.2]]), [0.0, 0.0], (z, z + h * 0.8), Profile::Bevel(s * 0.12), Mat::Trim);
                }
                self.put(f, drop(s * 0.72, s * 1.05), [0.0, s * 0.18], (z, z + h * 1.1), Profile::Round(s * 0.7), Mat::Gun);
                self.put(f, ellipse(s * 0.1, s * 0.34), [0.0, 0.0], (z + h, z + h * 1.16), Profile::Bevel(s * 0.05), Mat::Glow);
            }
            Army::Essaim => {
                for m in [-1.0, 1.0] {
                    let claw = vec![[m * s * 0.12, -s * 2.0], [m * s * 0.5, -s * 1.2], [m * s * 0.66, -s * 0.1], [m * s * 0.26, -s * 0.1], [m * s * 0.24, -s * 1.1]];
                    self.put(f, Shape::Poly(claw), [0.0, 0.0], (z, z + h), Profile::Round(s * 0.17), Mat::Gun);
                }
                self.put(f, ellipse(s * 0.86, s * 0.95), [0.0, 0.1 * s], (z, z + h * 1.35), Profile::Round(s * 0.86), Mat::Gun);
                self.put(f, Shape::Circle(s * 0.2), [0.0, -s * 0.72], (z, z + h * 1.3), Profile::Round(s * 0.2), Mat::Glow);
            }
        }
        let _ = r;
        self.taken.push([x, y, s * 1.1, s * 1.15]);
        let n = match self.army() {
            Army::Forges => (barrels - 1).max(1),
            Army::Sylve | Army::Essaim => 1,
            _ => barrels,
        };
        self.d.turrets.0 += 1;
        self.d.turrets.1 += n as u32;
    }

    /// A light gun looking out over the side.
    fn light_gun(&mut self, x: f32, y: f32, z: f32, s: f32) {
        let out = if x > 0.0 { 1.0 } else { -1.0 };
        let rest = out * std::f32::consts::FRAC_PI_2 * 0.92;
        // Those of the engaged side follow the main guns.
        let turned = if out * self.pose.aim > 0.0 { (self.pose.aim.to_radians() - rest) * 0.35 } else { 0.0 };
        let f = Frame { x, y, angle: rest + turned };
        self.put(SHIP, Shape::Circle(s * 1.25), [x, y], (z - s, z + s * 0.2), Profile::Bevel(s * 0.2), Mat::Trim);
        for u in [-0.36, 0.36] {
            self.put(f, Shape::Box(s * 0.13, s * 0.95, 0.0), [u * s, -s * 1.35], (z, z + s * 0.75), Profile::Round(s * 0.13), Mat::Dark);
        }
        let body = if matches!(self.army(), Army::Sylve | Army::Essaim) { ellipse(s * 0.75, s * 0.95) } else { Shape::Box(s * 0.78, s * 0.85, s * 0.3) };
        self.put(f, body, [0.0, 0.0], (z, z + s * 0.95), Profile::Bevel(s * 0.35), Mat::Gun);
        self.taken.push([x, y, s * 1.4, s * 1.4]);
        self.d.light_guns += 1;
    }

    /// A row of nozzles at the stern, with their trails.
    fn engines(&mut self, count: i32, r: &mut Rng) {
        let y = self.l;
        let w = self.width(self.l * 0.985).max(self.b * 0.3);
        let count = match self.army() {
            Army::Forges => (count - 1).max(1),
            Army::Sylve | Army::Essaim => if count > 3 { 3 } else { count.min(2) },
            _ => count,
        };
        let size = (w * 0.92 / count as f32).min(self.b * 0.36);
        let big = r.chance(0.4) && count % 2 == 1;
        for k in 0..count {
            let x = (k as f32 - (count - 1) as f32 * 0.5) * (w * 1.84 / count as f32).min(size * 2.4);
            let mid = big && k == count / 2;
            let s = size * if mid { 1.0 } else { 0.84 };
            let len = s * 1.1;
            let back = y + len * 0.5;
            let z = self.side * 0.75;
            let mat = if self.army() == Army::Essaim { Mat::Hull } else { Mat::Dark };
            let bell = vec![[-s * 0.72, -len], [s * 0.72, -len], [s * 0.7, 0.0], [s * 0.92, len * 0.5], [-s * 0.92, len * 0.5], [-s * 0.7, 0.0]];
            self.put(SHIP, Shape::Poly(bell), [x, y], (0.0, z), Profile::Round(s * 0.8), mat);
            self.put(SHIP, Shape::Box(s * 0.84, len * 0.09, 0.0), [x, y - len * 0.12], (0.0, z * 1.1), Profile::Round(s * 0.8), Mat::Trim);
            self.put(SHIP, Shape::Box(s * 0.76, len * 0.09, 0.0), [x, back - len * 0.07], (0.0, z * 1.05), Profile::Round(s * 0.76), Mat::Glow);
            self.d.plumes.push(Plume { x, y: back, r: s * 0.82, len: self.pose.thrust * s * if mid { 7.5 } else { 6.0 } });
        }
    }

    /// Small things over the free deck, both sides alike.
    fn clutter(&mut self, amount: i32, t0: f32, t1: f32, r: &mut Rng) {
        let u = self.d.plate * 0.42;
        let z = self.deck;
        let organic = matches!(self.army(), Army::Sylve | Army::Essaim);
        for _ in 0..amount {
            let y = self.at(r.range(t0, t1));
            let (a, b) = (u * r.range(0.35, 1.1), u * r.range(0.4, 1.7));
            let room = self.narrow(y, b) - self.b * 0.2 - a;
            if room <= 0.0 {
                continue;
            }
            let x = if r.chance(0.22) { 0.0 } else { r.f() * room };
            if !self.free(x, y, a, b) || !self.free(-x, y, a, b) || (x > 0.0 && x < a * 1.15) {
                continue;
            }
            let kind = r.int(0, 6);
            let h = u * r.range(0.15, 0.7);
            for m in if x == 0.0 { vec![1.0] } else { vec![1.0, -1.0] } {
                let p = [x * m, y];
                if organic {
                    if kind < 4 {
                        self.put(SHIP, ellipse(a * 0.8, b), p, (z, z + h), Profile::Round(a), Mat::Hull);
                    } else {
                        self.put(SHIP, Shape::Circle(a * 0.45), p, (z, z + h * 0.5), Profile::Round(a * 0.45), if kind == 6 { Mat::Glow } else { Mat::Trim });
                    }
                    continue;
                }
                match kind {
                    0 | 1 => {
                        self.put(SHIP, Shape::Box(a, b, a * 0.2), p, (z, z + h), Profile::Bevel(a * 0.2), Mat::Upper);
                        self.put(SHIP, Shape::Box(a * 0.55, b * 0.55, 0.0), p, (z + h, z + h * 1.25), Profile::Bevel(a * 0.1), Mat::Trim);
                    }
                    2 => {
                        // A grille.
                        self.put(SHIP, Shape::Box(a, b, 0.0), p, (z, z + h * 0.4), Profile::Bevel(a * 0.1), Mat::Trim);
                        let n = (b / a * 4.0).clamp(3.0, 9.0) as i32;
                        for k in 0..n {
                            let v = (k as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                            self.lay(SHIP, Shape::Box(a * 0.76, b * 0.5 / n as f32, 0.0), [p[0], y + v * b * 0.86], 0.0, (0.0, z), Profile::Bevel(0.01), Mat::Dark, Op::Carve);
                        }
                    }
                    3 => {
                        self.put(SHIP, Shape::Circle(a * 0.8), p, (z, z + h * 0.4), Profile::Bevel(a * 0.12), Mat::Trim);
                        self.put(SHIP, Shape::Circle(a * 0.55), p, (z, z + h * 0.9), Profile::Round(a * 0.55), Mat::Upper);
                    }
                    4 => {
                        // Pipes.
                        for k in [-0.6, 0.0, 0.6] {
                            self.put(SHIP, Shape::Box(a * 0.18, b * 1.3, 0.0), [p[0] + k * a, y], (z, z + a * 0.34), Profile::Round(a * 0.18), Mat::Trim);
                        }
                    }
                    5 => self.lay(SHIP, Shape::Box(a * 0.7, a * 0.7, a * 0.2), p, 0.0, (0.0, z - u * 0.12), Profile::Bevel(u * 0.1), Mat::Dark, Op::Carve),
                    _ => self.put(SHIP, Shape::Box(a * 0.9, a * 0.45, 0.0), p, (z, z + h * 1.4), Profile::Bevel(a * 0.12), Mat::Hull),
                }
            }
            self.taken.push([x, y, a, b]);
            self.taken.push([-x, y, a, b]);
        }
    }

    /// Equipment on a storey, `a` by `l` in half sizes; the next storey covers the middle.
    fn roof(&mut self, x: f32, y: f32, a: f32, l: f32, z: f32, r: &mut Rng) {
        let u = a * 0.13;
        for _ in 0..((l / a * 16.0) as i32).min(44) {
            let (p, q) = (u * r.range(0.3, 1.0), u * r.range(0.35, 1.5));
            let (px, py) = (r.range(0.25, 1.0) * (a - p), r.range(-1.0, 1.0) * (l - q));
            // The corners are cut.
            if px + p > a * 0.72 && py.abs() + q > l - a * 0.3 {
                continue;
            }
            let kind = r.int(0, 5);
            let h = u * r.range(0.25, 0.9);
            for m in [-1.0, 1.0] {
                let at = [x + m * px, y + py];
                match kind {
                    0 | 1 => self.put(SHIP, Shape::Box(p, q, p * 0.25), at, (z, z + h), Profile::Bevel(p * 0.25), Mat::Upper),
                    2 => self.put(SHIP, Shape::Box(p, q, 0.0), at, (z, z + h * 0.5), Profile::Bevel(p * 0.2), Mat::Dark),
                    3 => self.put(SHIP, Shape::Circle(p * 0.8), at, (z, z + h), Profile::Round(p * 0.8), Mat::Trim),
                    4 => self.put(SHIP, Shape::Box(p * 0.25, q * 2.0, 0.0), at, (z, z + p * 0.4), Profile::Round(p * 0.25), Mat::Trim),
                    _ => self.lay(SHIP, Shape::Box(p * 0.6, p * 0.6, 0.0), at, 0.0, (0.0, z * 1.001), Profile::Bevel(1.0), if r.chance(0.3) { Mat::Glow } else { Mat::Dark }, Op::Paint),
                }
            }
        }
    }

    /// Hatches of a missile battery.
    fn cells(&mut self, x: f32, y: f32, nx: i32, ny: i32, s: f32) {
        let (a, b) = (nx as f32 * s, ny as f32 * s);
        if !self.free(x, y, a, b) || self.narrow(y, b) < x.abs() + a + self.b * 0.12 {
            return;
        }
        let z = self.deck;
        self.put(SHIP, Shape::Box(a * 1.08, b * 1.08, s * 0.3), [x, y], (z, z + s * 0.3), Profile::Bevel(s * 0.2), Mat::Trim);
        for i in 0..nx {
            for j in 0..ny {
                let p = [x + (i as f32 * 2.0 + 1.0) * s - a, y + (j as f32 * 2.0 + 1.0) * s - b];
                self.put(SHIP, Shape::Box(s * 0.8, s * 0.8, s * 0.16), p, (z, z + s * 0.52), Profile::Bevel(s * 0.16), Mat::Upper);
            }
        }
        self.taken.push([x, y, a * 1.1, b * 1.1]);
        self.d.cells += (nx * ny) as u32;
    }

    /// The upper works between two places of the hull, `w` metres in half width, on the
    /// deck; returns the top.
    fn castle(&mut self, x: f32, y0: f32, y1: f32, w: f32, tiers: i32, r: &mut Rng) -> f32 {
        let (yc, len) = ((y0 + y1) * 0.5, (y1 - y0) * 0.5);
        let step = self.b * 0.15;
        let mut z = self.deck;
        self.taken.push([x, yc, w * 1.02, len * 1.02]);
        match self.army() {
            Army::Sylve => {
                let mut k = 1.0;
                for i in 0..tiers.max(2) {
                    self.put(SHIP, drop(w * 0.72 * k, len * k), [x, yc + len * (1.0 - k) * 0.35], (z, z + step * 1.2), Profile::Round(w * 0.5 * k), if i % 2 == 0 { Mat::Upper } else { Mat::Deck });
                    z += step * 0.95;
                    k *= 0.68;
                }
                self.put(SHIP, drop(w * 0.2, len * 0.3), [x, yc - len * 0.1], (z - step, z + step * 0.6), Profile::Round(w * 0.2), Mat::Glass);
                for m in [-1.0, 1.0] {
                    let fin = vec![[m * w * 0.28, -len * 0.1], [m * w * 0.98, len * 0.75], [m * w * 0.86, len * 0.95], [m * w * 0.2, len * 0.45]];
                    self.put(SHIP, Shape::Poly(fin), [x, yc], (z - step, z + step * 0.4), Profile::Bevel(w * 0.12), Mat::Accent);
                }
            }
            Army::Essaim => {
                // Ribs over the spine, then the eyes.
                let n = tiers + 5;
                for k in 0..n {
                    let t = k as f32 / (n - 1) as f32;
                    let s = (t * 2.6 + 0.35).sin().abs().max(0.4);
                    self.put(SHIP, ellipse(w * 0.92 * s, len * 1.5 / n as f32), [x, y0 + (y1 - y0) * t], (z, z + step * (1.2 + 1.5 * s)), Profile::Round(w * 0.7 * s), if k % 2 == 0 { Mat::Upper } else { Mat::Hull });
                }
                z += step * 2.6;
                let eyes = tiers + 1;
                for k in 0..eyes {
                    let v = yc + len * (k as f32 / eyes as f32 * 1.2 - 0.62);
                    let e = w * r.range(0.09, 0.17);
                    for m in [-1.0, 1.0] {
                        self.put(SHIP, Shape::Circle(e), [x + m * w * 0.3, v], (z - step * 3.0, z + step * 0.3), Profile::Round(e), Mat::Glow);
                    }
                }
            }
            army => {
                let blocky = army == Army::Forges;
                let cut = if blocky { 0.06 } else { 0.34 };
                let (mut a, mut l, mut c) = (w, len, yc);
                for i in 0..tiers {
                    let mat = if i == 0 && army != Army::Consortium { Mat::Hull } else { Mat::Upper };
                    self.put(SHIP, Shape::Box(a, l, a * cut), [x, c], (z, z + step), Profile::Bevel(step * 0.22), mat);
                    z += step;
                    // Side balconies and boats along the storey.
                    let n = (l / (w * 0.42)) as i32;
                    for k in 0..n {
                        if r.chance(0.55) {
                            let v = c + l * ((k as f32 + 0.5) / n as f32 * 2.0 - 1.0) * 0.82;
                            let (p, q) = (a * r.range(0.08, 0.17), w * r.range(0.07, 0.16));
                            for m in [-1.0, 1.0] {
                                self.put(SHIP, Shape::Box(p, q, p * 0.3), [x + m * (a * 0.98 - p * 0.2), v], (z - step, z + step * r.range(-0.4, 0.25)), Profile::Bevel(p * 0.3), if r.chance(0.3) { Mat::Trim } else { Mat::Upper });
                            }
                        }
                    }
                    self.roof(x, c, a * 0.86, l * 0.92, z, r);
                    let shift = if blocky { r.range(-0.2, 0.2) } else { r.range(-0.14, 0.02) };
                    c += l * shift;
                    a *= r.range(0.68, 0.84);
                    l *= r.range(0.6, 0.76);
                }
                // The bridge, its windows, the range finder over it.
                let (bw, bl) = (a.max(w * 0.3), (l * 0.4).max(w * 0.22));
                let front = c - l * 0.5;
                let nose = vec![[-bw * 0.6, -bl], [bw * 0.6, -bl], [bw, -bl * 0.2], [bw * 0.9, bl], [-bw * 0.9, bl], [-bw, -bl * 0.2]];
                self.put(SHIP, Shape::Poly(nose.clone()), [x, front], (z - step, z + step), Profile::Bevel(bl * 0.34), Mat::Glass);
                self.put(SHIP, Shape::Poly(nose.iter().map(|p| [p[0] * 0.76, p[1] * 0.74 + bl * 0.1]).collect()), [x, front], (z, z + step * 1.25), Profile::Bevel(bl * 0.1), Mat::Upper);
                let top = z + step * 1.25;
                self.put(SHIP, Shape::Box(bw * 1.25, bl * 0.13, bl * 0.05), [x, front + bl * 0.35], (z, top + step * 0.3), Profile::Bevel(bl * 0.08), Mat::Gun);
                self.put(SHIP, Shape::Circle(bl * 0.34), [x, front + bl * 0.35], (z, top + step * 0.6), Profile::Round(bl * 0.34), Mat::Gun);
                // Stacks: radiators with a hot throat.
                let stacks = if blocky { r.int(2, 4) } else { r.int(1, 2) };
                let s = (w * if blocky { 0.17 } else { 0.24 }).min(len * 0.2);
                for k in 0..stacks {
                    let v = c + l * 0.35 + (len * 0.86 - (c - yc) - l * 0.35 - s) * ((k as f32 + 0.6) / stacks as f32).min(1.0);
                    let off = if blocky { w * 0.42 * if k % 2 == 0 { 1.0 } else { -1.0 } } else { 0.0 };
                    let zs = self.deck + step * (tiers as f32 * 0.7 + 0.9);
                    let ring = |k: f32| if blocky { Shape::Circle(s * k) } else { ellipse(s * k, s * 1.35 * k) };
                    self.put(SHIP, ring(1.25), [x + off, v], (self.deck, zs - step * 0.5), Profile::Bevel(s * 0.2), Mat::Trim);
                    self.put(SHIP, ring(1.0), [x + off, v], (self.deck, zs), Profile::Bevel(s * 0.15), Mat::Upper);
                    self.lay(SHIP, ring(0.7), [x + off, v], 0.0, (zs - step * 0.9, zs - step * 0.9), Profile::Bevel(s * 0.1), Mat::Dark, Op::Carve);
                    self.lay(SHIP, Shape::Box(s * 0.62, s * 0.07, 0.0), [x + off, v], 0.0, (0.0, zs), Profile::Bevel(1.0), if blocky { Mat::Glow } else { Mat::Trim }, Op::Paint);
                }
                // A mast and its dish.
                let (mx, my) = (x + w * r.range(-0.3, 0.3), c + l * 0.6);
                self.put(SHIP, Shape::Circle(w * 0.19), [mx, my], (z - step, z + step * 0.5), Profile::Round(w * 0.3), Mat::Mark);
                self.put(SHIP, Shape::Box(w * 0.035, w * 0.3, 0.0), [mx, my], (z, z + step * 1.3), Profile::Bevel(0.1), Mat::Dark);
                self.put(SHIP, Shape::Box(w * 0.3, w * 0.03, 0.0), [mx, my - w * 0.1], (z, z + step * 1.4), Profile::Bevel(0.1), Mat::Dark);
                z = top;
            }
        }
        z
    }

    /// Wings, side pods and spikes, under the hull's edge.
    fn sides(&mut self, r: &mut Rng) {
        let (l, b) = (self.l, self.b);
        let z = self.side;
        match self.army() {
            Army::Sylve => {
                let n = r.int(1, 2);
                for k in 0..n {
                    let y = l * (0.12 + 0.36 * k as f32) + l * r.range(-0.06, 0.06);
                    let span = b * r.range(1.0, 1.7) * (1.0 - 0.3 * k as f32);
                    let (root, back) = (l * r.range(0.2, 0.32), l * r.range(0.16, 0.36));
                    let ahead = r.chance(0.4);
                    for m in [-1.0, 1.0] {
                        // A crescent: two curves from the root to the tip.
                        let tip = [m * (b * 0.8 + span), y + if ahead { -back } else { back }];
                        let curve = |from: P, bow: f32, t: f32| {
                            let mid = [m * (b * 0.8 + span * 0.72), from[1] + bow];
                            let q = |a: f32, b: f32, c: f32| (1.0 - t) * (1.0 - t) * a + 2.0 * t * (1.0 - t) * b + t * t * c;
                            [q(from[0], mid[0], tip[0]), q(from[1], mid[1], tip[1])]
                        };
                        let bow = if ahead { [root * 0.15, root * 0.35] } else { [-root * 0.1, root * 0.1] };
                        let mut v: Vec<P> = (0..=12).map(|i| curve([m * b * 0.3, y - root * 0.5], bow[0], i as f32 / 12.0)).collect();
                        v.extend((0..12).rev().map(|i| curve([m * b * 0.3, y + root * 0.5], bow[1], i as f32 / 12.0)));
                        self.put(SHIP, Shape::Poly(v.clone()), [0.0, 0.0], (0.0, z * 0.62), Profile::Bevel(b * 0.16), Mat::Hull);
                        // An inlay along the wing.
                        let inlay: Vec<P> = v.iter().map(|p| [p[0] * 0.93, y + (p[1] - y) * 0.42 + (tip[1] - y) * 0.42 * ((p[0].abs() - b * 0.3) / (span + b * 0.5)).max(0.0)]).collect();
                        self.put(SHIP, Shape::Poly(inlay), [0.0, 0.0], (z * 0.4, z * 0.68), Profile::Bevel(b * 0.05), Mat::Accent);
                        self.put(SHIP, Shape::Circle(b * 0.055), [tip[0] * 0.97, tip[1] + (y - tip[1]) * 0.05], (0.0, z * 0.8), Profile::Round(b * 0.055), Mat::Glow);
                    }
                }
            }
            Army::Essaim => {
                let n = r.int(3, 6);
                for k in 0..n {
                    let t = 0.16 + 0.7 * (k as f32 + r.range(0.2, 0.8)) / n as f32;
                    let y = self.at(t);
                    let w = self.width(y);
                    let long = b * r.range(0.4, 1.1) * (0.6 + t * 0.6);
                    let thick = b * r.range(0.14, 0.26);
                    let sweep = r.range(0.2, 1.4) * long;
                    for m in [-1.0, 1.0] {
                        let v = vec![
                            [m * w * 0.6, -thick * 1.2],
                            [m * (w + long * 0.45), -thick * 0.7 + sweep * 0.12],
                            [m * (w + long * 0.85), sweep * 0.55],
                            [m * (w + long), sweep],
                            [m * (w + long * 0.62), sweep * 0.6 + thick * 0.4],
                            [m * (w + long * 0.3), sweep * 0.25 + thick * 0.8],
                            [m * w * 0.6, thick * 1.4],
                        ];
                        self.put(SHIP, Shape::Poly(v), [0.0, y], (0.0, z * 0.72), Profile::Round(thick * 0.8), if k % 2 == 0 { Mat::Hull } else { Mat::Accent });
                    }
                }
            }
            Army::Forges => {
                // Bolted armour, not quite the same on both sides.
                for m in [-1.0, 1.0] {
                    for _ in 0..r.int(2, 4) {
                        let y = self.at(r.range(0.25, 0.85));
                        let h = l * r.range(0.05, 0.13);
                        let w = self.narrow(y, h);
                        let a = b * r.range(0.1, 0.2);
                        self.put(SHIP, Shape::Box(a, h, a * 0.5), [m * (w + a * 0.25), y], (0.0, z * r.range(0.7, 1.15)), Profile::Bevel(a * 0.35), if r.chance(0.3) { Mat::Accent } else { Mat::Trim });
                    }
                }
            }
            Army::Consortium => {
                // Radiator panels on booms.
                let n = r.int(1, 2);
                for k in 0..n {
                    let y = self.at(0.3 + 0.24 * k as f32 + r.range(0.0, 0.1));
                    let (a, h) = (b * r.range(0.3, 0.55), l * r.range(0.09, 0.15));
                    let w = self.width(y);
                    for m in [-1.0, 1.0] {
                        self.put(SHIP, Shape::Box(b * 0.3 + a * 0.5, b * 0.06, 0.0), [m * (w + a * 0.4), y], (0.0, z * 0.6), Profile::Round(b * 0.06), Mat::Dark);
                        self.put(SHIP, Shape::Box(a, h, b * 0.05), [m * (w + a + b * 0.14), y], (0.0, z * 0.5), Profile::Bevel(b * 0.03), Mat::Trim);
                        for i in 0..4 {
                            let v = y + h * (i as f32 * 0.5 - 0.75) * 0.92;
                            self.put(SHIP, Shape::Box(a * 0.88, h * 0.19, 0.0), [m * (w + a + b * 0.14), v], (z * 0.3, z * 0.56), Profile::Bevel(b * 0.02), Mat::CargoB);
                        }
                    }
                }
            }
            army => {
                // Bulges along the waterline of the big ones, small fins at the stern.
                if r.chance(0.6) {
                    let (mid, h) = (r.range(0.5, 0.6), r.range(0.2, 0.3));
                    let out = b * r.range(0.12, 0.2);
                    let n = (self.half.len() - 1) as f32;
                    let swell = |k: usize| (1.0 - ((k as f32 / n - mid) / h).powi(4)).max(0.0).sqrt() * out;
                    let half = self.half.iter().enumerate().map(|(k, w)| if swell(k) > 0.0 { w + swell(k) } else { 0.0 }).collect();
                    let y = |t: f32| (t * 2.0 - 1.0) * l;
                    let shape = Shape::Hull { y0: -l, y1: l, half: std::sync::Arc::new(half), inset: 0.0, cut: (y(mid - h), y(mid + h)) };
                    self.put(SHIP, shape, [0.0, 0.0], (0.0, z * 0.72), Profile::Bevel(b * 0.09), Mat::Trim);
                }
                if army == Army::Union || r.chance(0.4) {
                    let y = self.at(0.86);
                    let w = self.width(y);
                    let s = b * r.range(0.25, 0.5);
                    for m in [-1.0, 1.0] {
                        let v = vec![[m * w * 0.7, -s * 1.5], [m * (w + s), s * 0.3], [m * (w + s), s], [m * w * 0.7, s * 0.8]];
                        self.put(SHIP, Shape::Poly(v), [0.0, y], (0.0, z * 0.6), Profile::Bevel(b * 0.07), Mat::Trim);
                    }
                }
            }
        }
    }

    /// The hull itself: its sides, the deck set into them, painted bands.
    fn keel(&mut self, r: &mut Rng) {
        let (b, side, deck) = (self.b, self.side, self.deck);
        let army = self.army();
        let round = matches!(army, Army::Sylve | Army::Essaim);
        let slope = if round { Profile::Round(b * 0.75) } else { Profile::Bevel(b * 0.16) };
        self.put(SHIP, self.hull(0.0, 0.0, 1.0), [0.0, 0.0], (0.0, side), slope, Mat::Hull);
        if round {
            // A raised spine rather than a flat deck.
            self.put(SHIP, self.hull(b * 0.3, 0.12, 0.95), [0.0, 0.0], (side * 0.9, deck), Profile::Bevel(b * 0.1), Mat::Deck);
            self.put(SHIP, self.hull(b * 0.36, 0.12, 0.95), [0.0, 0.0], (deck * 0.98, deck), Profile::Bevel(b * 0.01), Mat::Hull);
            return;
        }
        self.put(SHIP, self.hull(b * 0.13, 0.0, 1.0), [0.0, 0.0], (side, deck), Profile::Bevel(b * 0.02), Mat::Deck);
        let (z0, z1) = (side * 1.002, deck * 1.001);
        if army == Army::Empire {
            // Steel at both ends, planks between.
            let (bow, stern) = (r.range(0.14, 0.24), r.range(0.8, 0.88));
            self.paint(self.hull(b * 0.1, 0.0, bow), [0.0, 0.0], (z0, z1), Mat::Trim);
            self.paint(self.hull(b * 0.1, stern, 1.0), [0.0, 0.0], (z0, z1), Mat::Trim);
        }
        // Bands across the hull, a line along it.
        for _ in 0..r.int(1, 3) {
            let t = r.range(0.1, 0.9);
            self.paint(self.hull(0.0, t, t + r.range(0.006, 0.02)), [0.0, 0.0], (0.0, z1), Mat::Accent);
        }
        if army == Army::Forges || army == Army::Consortium {
            // Warning stripes at the bow.
            let y = self.at(0.07);
            let w = self.width(y);
            let s = b * 0.09;
            let n = (w / s) as i32;
            for k in -n / 2..=n / 2 {
                self.lay(SHIP, Shape::Box(s * 0.42, b * 0.13, 0.0), [k as f32 * s * 2.0 * 0.9, y], 0.6, (z0, z1), Profile::Bevel(1.0), Mat::Accent, Op::Paint);
            }
        }
        // Mooring posts all along the edge.
        let n = (self.l / b * 5.0) as i32;
        for k in 1..n {
            let y = self.at(k as f32 / n as f32);
            let x = self.width(y) - b * 0.17;
            if x > b * 0.12 {
                for m in [-1.0, 1.0] {
                    self.put(SHIP, Shape::Box(b * 0.018, b * 0.035, 0.0), [m * x, y], (deck, deck + b * 0.04), Profile::Bevel(b * 0.01), Mat::Dark);
                }
            }
        }
    }

    /// Lamps at the ends and sides.
    fn lamps(&mut self) {
        let s = self.b * 0.022;
        for t in [0.12, 0.5, 0.9] {
            let y = self.at(t);
            let x = (self.width(y) - self.b * 0.07).max(0.0);
            for m in [-1.0, 1.0] {
                self.put(SHIP, Shape::Circle(s), [m * x, y], (self.side * 0.3, self.deck + s), Profile::Round(s), Mat::Glow);
            }
        }
    }

    /// A small craft, for decks and as the fighter's silhouette.
    fn craft(&mut self, x: f32, y: f32, z: f32, s: f32, angle: f32) {
        let f = Frame { x, y, angle };
        self.put(f, Shape::Poly(vec![[0.0, -s * 0.2], [s * 0.75, s * 0.55], [s * 0.7, s * 0.8], [0.0, s * 0.6], [-s * 0.7, s * 0.8], [-s * 0.75, s * 0.55]]), [0.0, 0.0], (z, z + s * 0.16), Profile::Bevel(s * 0.1), Mat::Upper);
        self.put(f, Shape::Poly(vec![[0.0, -s], [s * 0.18, -s * 0.2], [s * 0.2, s * 0.8], [-s * 0.2, s * 0.8], [-s * 0.18, -s * 0.2]]), [0.0, 0.0], (z, z + s * 0.32), Profile::Round(s * 0.18), Mat::Hull);
        self.put(f, ellipse(s * 0.08, s * 0.2), [0.0, -s * 0.3], (z, z + s * 0.4), Profile::Round(s * 0.08), Mat::Glass);
        self.d.craft += 1;
    }

    fn warship(&mut self, p: &Plan, r: &mut Rng) {
        let (l, b) = (self.l, self.b);
        let mut lay = Rng::new(self.d.spec.seed as u64, "batteries");
        let s = b * p.gun * lay.range(0.92, 1.08);
        // The turrets leave the upper works a good third of the hull.
        let s = s.min(l * 2.0 * 0.4 / ((p.fore + p.aft) as f32 * 2.55).max(1.0));
        // Turrets need room for their swing, one behind the other.
        let pitch = s * 2.55;
        let start = self.at(lay.range(0.17, 0.21)).max(-l + s * 3.0);
        let mut aft = p.aft;
        let mut fore = p.fore;
        // Some ships carry one more ahead and one less aft, or the reverse.
        if fore > 1 && aft > 1 && lay.chance(0.3) {
            aft -= 1;
            fore += 1;
        }
        let mut y = start;
        while self.narrow(y, s) < s * 1.18 && y < 0.0 {
            y += s * 0.2;
        }
        for k in 0..fore {
            let z = self.deck + k as f32 * s * 0.42;
            if k > 0 {
                self.put(SHIP, Shape::Box(s * 1.12, s * 1.2, s * 0.4), [0.0, y], (self.deck, z), Profile::Bevel(s * 0.12), Mat::Hull);
            }
            self.turret(0.0, y, z, s, p.barrels, false, &mut lay);
            y += pitch;
        }
        let front = y - pitch * 0.42 + if fore == 0 { pitch * 0.4 } else { 0.0 };
        let mut y = self.at(0.89) - s * 0.4;
        while self.narrow(y, s) < s * 1.1 && y > l * 0.3 {
            y -= s * 0.2;
        }
        for k in 0..aft {
            let z = self.deck + k as f32 * s * 0.42;
            if k > 0 {
                self.put(SHIP, Shape::Box(s * 1.12, s * 1.2, s * 0.4), [0.0, y], (self.deck, z), Profile::Bevel(s * 0.12), Mat::Hull);
            }
            self.turret(0.0, y, z, s, p.barrels, true, &mut lay);
            y -= pitch;
        }
        let back = if aft > 0 { y + pitch * 0.42 } else { self.at(0.86) };
        let room = back - front;
        // The upper works fill what is left, in one block or two.
        let mid = (front + back) * 0.5;
        let w = (self.narrow(mid, room * 0.4) * r.range(0.46, 0.58)).max(b * 0.3);
        if room > b * 3.4 && r.chance(0.6) {
            let cut = front + room * r.range(0.52, 0.66);
            self.castle(0.0, front, cut, w, p.tiers, r);
            self.castle(0.0, cut + room * 0.05, back, w * 0.84, (p.tiers - 1).max(1), r);
        } else {
            let end = back.min(front + w * 6.5);
            self.castle(0.0, front, end, w, p.tiers, r);
            // What is left aft holds missiles.
            let g = b * 0.075;
            let mut y = end + g * 5.5;
            while y + g * 4.5 < back {
                self.cells(0.0, y, 4, 4, g);
                y += g * 10.5;
            }
        }
        // Light guns on the first storey of the big ones.
        for k in 0..p.light / 3 {
            let y = front + room * (0.12 + 0.2 * k as f32);
            for m in [-1.0, 1.0] {
                self.light_gun(m * w * 0.86, y, self.deck + b * 0.15, b * 0.05);
            }
        }
        for k in 0..p.light {
            let y = front + room * (k as f32 + 0.5) / p.light as f32;
            let g = (b * 0.1).min(room / p.light as f32 * 0.36).max(b * 0.055);
            let x = self.width(y) - g * 1.7 - b * 0.1;
            for m in [-1.0, 1.0] {
                self.light_gun(m * x, y, self.deck, g);
            }
        }
        let g = b * 0.05;
        self.cells(0.0, start - s * 2.0 - g * 5.0, 3, 4, g);
    }

    fn carrier(&mut self, p: &Plan, r: &mut Rng) {
        let (l, b) = (self.l, self.b);
        let army = self.army();
        if army == Army::Essaim {
            return self.hive(p, r);
        }
        let z = self.deck + b * 0.14;
        // The flight deck overhangs one side.
        let w = b * r.range(0.8, 0.94);
        let shift = b * r.range(0.04, 0.16);
        let sylve = army == Army::Sylve;
        let (y0, y1) = (self.at(if sylve { 0.04 } else { 0.08 }), self.at(0.95));
        let slab = match army {
            Army::Sylve => Shape::Poly(vec![[-w * 0.3, y0 * 0.72], [0.0, y0 * 0.82], [w * 0.3, y0 * 0.72], [w * 0.72, y0 * 0.2], [w * 0.8, y1 * 0.4], [w * 0.5, y1], [-w * 0.5, y1], [-w * 0.8, y1 * 0.4], [-w * 0.72, y0 * 0.2]]),
            _ => Shape::Poly(vec![[-w * 0.62, y0], [w * 0.5, y0], [w * 0.62, y0 * 0.5], [w, y0 * 0.3], [w, y1 * 0.8], [w * 0.8, y1], [-w * 0.8, y1], [-w * 1.12, y1 * 0.6], [-w * 1.12, -l * 0.12], [-w * 0.66, y0 * 0.55]]),
        };
        self.put(SHIP, slab, [-shift, 0.0], (0.0, z), Profile::Bevel(b * 0.035), if army == Army::Empire { Mat::Deck } else { Mat::Trim });
        let (y0, y1) = if sylve { (y0 * 0.7, y1 * 0.97) } else { (y0, y1) };
        self.deck = z;
        let top = (z * 0.99, z * 1.001);
        // Runway: edge lines, dashes, thresholds.
        let lean = r.pick(&[0.0, 0.0, -0.045]);
        let rx = -shift - b * 0.2;
        let half = b * if sylve { 0.2 } else { 0.32 };
        let run = (y1 - y0) * 0.45;
        let yc = (y0 + y1) * 0.5;
        for (x, w) in [(-half, 0.014), (half, 0.014)] {
            self.lay(SHIP, Shape::Box(b * w, run, 0.0), [rx + x, yc], lean, top, Profile::Bevel(1.0), Mat::Mark, Op::Paint);
        }
        for k in 0..14 {
            let v = (k as f32 + 0.5) / 14.0 * 2.0 - 1.0;
            self.lay(SHIP, Shape::Box(b * 0.012, run / 34.0, 0.0), [rx - lean * v * run, yc + v * run * 0.92], lean, top, Profile::Bevel(1.0), Mat::Mark, Op::Paint);
        }
        for e in [-1.0, 1.0] {
            for k in -3..=3 {
                self.lay(SHIP, Shape::Box(b * 0.022, b * 0.13, 0.0), [rx + k as f32 * half * 0.27 - lean * e * run, yc + e * run * 0.96], lean, top, Profile::Bevel(1.0), Mat::Accent, Op::Paint);
            }
        }
        // Catapults.
        for k in [-0.45, 0.45] {
            self.lay(SHIP, Shape::Box(b * 0.02, l * 0.17, 0.0), [rx + half * k, y0 + l * 0.27], 0.0, (0.0, z - b * 0.03), Profile::Bevel(b * 0.01), Mat::Dark, Op::Carve);
            self.lay(SHIP, Shape::Circle(b * 0.03), [rx + half * k, y0 + l * 0.44], 0.0, top, Profile::Bevel(1.0), Mat::Glow, Op::Paint);
        }
        // The island, to starboard; lifts and parked craft before and after it.
        let iw = b * 0.17;
        let ix = w * if sylve { 0.72 } else { 1.0 } - shift - iw * 1.35;
        let iy = l * r.range(-0.08, 0.16);
        let il = l * 0.17;
        self.castle(ix, iy - il, iy + il, iw, p.tiers, r);
        let lift = |yard: &mut Yard, y: f32| {
            let (a, h) = (b * 0.17, b * 0.21);
            yard.lay(SHIP, Shape::Box(a, h, 0.0), [ix - iw * 0.2, y], 0.0, (0.0, z - b * 0.05), Profile::Bevel(b * 0.01), Mat::Dark, Op::Carve);
            yard.put(SHIP, Shape::Box(a * 0.93, h * 0.93, 0.0), [ix - iw * 0.2, y], (0.0, z - b * 0.02), Profile::Bevel(b * 0.01), Mat::Deck);
            yard.taken.push([ix, y, a, h]);
        };
        lift(self, iy - il - b * 0.32);
        lift(self, iy + il + b * 0.32);
        let s = b * 0.085;
        for (from, to) in [(self.at(0.37), iy - il - b * 0.62), (iy + il + b * 0.62, self.at(0.9))] {
            let mut y = from;
            while y < to {
                if r.chance(0.8) && self.free(ix, y, s, s) {
                    self.craft(ix + iw * 0.35, y, z, s, -0.9);
                }
                if r.chance(0.55) && self.free(ix - s * 2.2, y, s, s) {
                    self.craft(ix + iw * 0.35 - s * 2.3, y, z, s, -0.9);
                }
                y += s * 2.1;
            }
        }
        for k in 0..p.light {
            let y = self.at(0.2 + 0.68 * (k as f32 + 0.5) / p.light as f32);
            let g = b * 0.06;
            for m in [-1.0, 1.0] {
                let slab = if sylve { w * if y < y0 * 0.2 { 0.4 } else { 0.7 } } else if m < 0.0 && y > -l * 0.14 && y < y1 * 0.62 { w * 1.12 } else if y > y0 * 0.3 { w } else { w * 0.6 };
                let x = m * self.width(y).max(slab - m * shift) + m * g * 0.6;
                self.put(SHIP, Shape::Box(g * 2.6, g * 2.4, g), [x - m * g, y], (0.0, self.side), Profile::Bevel(g * 0.4), Mat::Hull);
                self.light_gun(x, y, self.side, g);
            }
        }
        self.d.craft += r.int(30, 90) as u32;
        self.taken.push([rx, yc, half * 1.2, run]);
    }

    /// The swarm's carrier: two rows of glowing wells, where its craft grow.
    fn hive(&mut self, p: &Plan, r: &mut Rng) {
        let b = self.b;
        self.castle(0.0, self.at(0.1), self.at(0.86), b * 0.2, p.tiers, r);
        let z = self.deck;
        let n = r.int(5, 7);
        for k in 0..n {
            let y = self.at(0.26 + 0.56 * (k as f32 + 0.5) / n as f32);
            let w = self.narrow(y, b * 0.2);
            let s = (w * 0.27).min(b * 0.24);
            for m in [-1.0, 1.0] {
                let x = m * w * 0.62;
                self.put(SHIP, ellipse(s * 1.25, s * 1.4), [x, y], (0.0, z + s * 0.3), Profile::Round(s * 0.6), Mat::Accent);
                self.lay(SHIP, ellipse(s * 0.8, s * 0.95), [x, y], 0.0, (z * 0.6, z * 0.6), Profile::Round(s * 0.3), Mat::Dark, Op::Carve);
                self.put(SHIP, Shape::Circle(s * 0.62), [x, y], (z * 0.5, z * 0.8), Profile::Round(s * 0.62), if r.chance(0.4) { Mat::Glow } else { Mat::Hull });
                if r.chance(0.6) {
                    self.craft(x, y, z * 0.85, s * 0.72, m * 0.7);
                }
                self.taken.push([x, y, s * 1.3, s * 1.4]);
            }
        }
        self.d.craft += r.int(60, 160) as u32;
    }

    fn freighter(&mut self, p: &Plan, r: &mut Rng) {
        let b = self.b;
        let z = self.deck;
        // The bridge aft like a container ship, or ahead.
        let ahead = r.chance(0.45) || self.army() == Army::Consortium;
        let (c0, c1) = if ahead { (0.05, 0.17) } else { (0.76, 0.9) };
        let w = self.narrow(self.at((c0 + c1) * 0.5), b * 0.3) * 0.68;
        self.castle(0.0, self.at(c0), self.at(c1), w, p.tiers, r);
        let (h0, h1) = if ahead { (0.21, 0.86) } else { (0.13, 0.73) };
        let bays = r.int(4, 7);
        let kind = r.int(0, 2);
        for k in 0..bays {
            let y0 = self.at(h0 + (h1 - h0) * k as f32 / bays as f32);
            let y1 = self.at(h0 + (h1 - h0) * (k as f32 + 0.93) / bays as f32);
            let (yc, hl) = ((y0 + y1) * 0.5, (y1 - y0) * 0.5);
            let w = self.narrow(yc, hl) - b * 0.2;
            if w < b * 0.15 {
                continue;
            }
            self.taken.push([0.0, yc, w, hl]);
            if kind == 0 || matches!(self.army(), Army::Sylve | Army::Essaim) {
                // Tanks, or pods.
                let n = if w > b * 0.55 { 2 } else { 1 };
                let a = (w / n as f32).min(hl * 1.3);
                for i in 0..n {
                    let x = (i as f32 - (n - 1) as f32 * 0.5) * a * 2.0;
                    let mat = r.pick(&[Mat::Upper, Mat::Upper, Mat::Accent]);
                    self.put(SHIP, ellipse(a * 0.94, hl * 0.95), [x, yc], (z * 0.9, z + a * 0.75), Profile::Round(a.min(hl)), mat);
                    self.put(SHIP, Shape::Box(a * 0.95, hl * 0.05, 0.0), [x, yc], (z * 0.9, z + a * 0.8), Profile::Round(a), Mat::Trim);
                    self.put(SHIP, Shape::Circle(a * 0.13), [x, yc], (z, z + a * 0.86), Profile::Bevel(a * 0.04), Mat::Dark);
                }
                self.put(SHIP, Shape::Box(b * 0.03, hl, 0.0), [0.0, yc], (z, z + b * 0.16), Profile::Round(b * 0.03), Mat::Dark);
            } else {
                // Containers, stacked by hand.
                let (cw, rows) = (b * 0.105, 2);
                let n = (w / cw) as i32;
                for i in 0..n {
                    for j in 0..rows {
                        let x = (i as f32 * 2.0 + 1.0 - n as f32) * cw;
                        let h = r.int(if kind == 1 { 1 } else { 0 }, 3);
                        let y = yc + hl * (j as f32 * 2.0 + 1.0 - rows as f32) / rows as f32;
                        if h > 0 {
                            let mat = r.pick(&[Mat::CargoA, Mat::CargoB, Mat::CargoB, Mat::CargoC, Mat::CargoC, Mat::Mark]);
                            self.put(SHIP, Shape::Box(cw * 0.94, hl * 0.47, 0.0), [x, y], (z, z + h as f32 * b * 0.085), Profile::Bevel(b * 0.008), mat);
                        }
                    }
                }
                self.put(SHIP, Shape::Box(w * 1.05, b * 0.025, 0.0), [0.0, y1 + b * 0.02], (z, z + b * 0.3), Profile::Bevel(b * 0.01), Mat::Trim);
            }
        }
        for k in 0..p.light {
            let y = self.at(0.1 + 0.8 * k as f32);
            for m in [-1.0, 1.0] {
                self.light_gun(m * (self.width(y) - b * 0.18), y, z, b * 0.06);
            }
        }
    }

    fn stealth(&mut self, r: &mut Rng) {
        let (l, b) = (self.l, self.b);
        let z = self.deck;
        // Facets: a long ridge, a low cabin, closed bays.
        let ridge = vec![[0.0, -l * 0.86], [b * 0.16, -l * 0.2], [b * 0.3, l * 0.5], [b * 0.14, l * 0.86], [-b * 0.14, l * 0.86], [-b * 0.3, l * 0.5], [-b * 0.16, -l * 0.2]];
        self.put(SHIP, Shape::Poly(ridge), [0.0, 0.0], (z * 0.8, z + b * 0.2), Profile::Bevel(b * 0.26), Mat::Upper);
        let y = l * r.range(-0.3, 0.05);
        self.put(SHIP, Shape::Poly(vec![[0.0, -b * 0.62], [b * 0.13, -b * 0.2], [b * 0.1, b * 0.5], [-b * 0.1, b * 0.5], [-b * 0.13, -b * 0.2]]), [0.0, y], (z, z + b * 0.32), Profile::Bevel(b * 0.12), Mat::Glass);
        self.taken.push([0.0, 0.0, b * 0.32, l]);
        for k in 0..r.int(2, 4) {
            let v = self.at(0.52 + 0.095 * k as f32);
            for m in [-1.0, 1.0] {
                let x = self.narrow(v, l * 0.04) * 0.62;
                self.lay(SHIP, Shape::Box(b * 0.13, l * 0.036, b * 0.04), [m * x, v], 0.0, (0.0, z - b * 0.025), Profile::Bevel(b * 0.01), Mat::Dark, Op::Carve);
                self.put(SHIP, Shape::Box(b * 0.115, l * 0.032, b * 0.03), [m * x, v], (0.0, z - b * 0.004), Profile::Bevel(b * 0.01), Mat::Hull);
                self.taken.push([m * x, v, b * 0.15, l * 0.04]);
                self.d.cells += 4;
            }
        }
        let fin = self.at(0.84);
        let span = r.range(0.35, 0.8);
        for m in [-1.0, 1.0] {
            let v = vec![[m * b * 0.45, -b * 0.8], [m * b * (1.0 + span), b * 0.5], [m * b * (0.95 + span), b * 0.75], [m * b * 0.4, b * 0.45]];
            self.put(SHIP, Shape::Poly(v), [0.0, fin], (0.0, z * 0.7), Profile::Bevel(b * 0.12), Mat::Hull);
        }
    }

    fn fighter(&mut self, r: &mut Rng) {
        let (l, b) = (self.l, self.b);
        let z = self.side;
        let army = self.army();
        let span = b * r.range(2.3, 3.4);
        let sweep = l * match army {
            Army::Forges | Army::Consortium => r.range(0.0, 0.16),
            _ => r.range(0.2, 0.62) * if r.chance(0.25) { -0.8 } else { 1.0 },
        };
        let (root, tip) = (l * r.range(0.4, 0.58), l * r.range(0.07, 0.24));
        let y = l * r.range(0.14, 0.32);
        for m in [-1.0, 1.0] {
            let wing = vec![[m * b * 0.3, -root], [m * span, sweep - tip], [m * span, sweep + tip], [m * b * 0.3, root * 0.72]];
            self.put(SHIP, Shape::Poly(wing.clone()), [0.0, y], (0.0, z * 0.45), Profile::Bevel(b * 0.12), Mat::Hull);
            let band: Vec<P> = [(0.62, 0), (0.76, 0), (0.76, 3), (0.62, 3)]
                .iter()
                .map(|&(t, e)| {
                    let (p, q) = (wing[e], wing[if e == 0 { 1 } else { 2 }]);
                    [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]
                })
                .collect();
            self.paint(Shape::Poly(band), [0.0, y], (0.0, z * 0.5), Mat::Accent);
            // Guns or missiles under the wings.
            for k in 0..r.int(1, 2) {
                let t = 0.4 + 0.42 * k as f32;
                let x = m * span * t;
                let gy = y + sweep * t - root * (1.0 - t) * 0.9;
                self.put(SHIP, Shape::Box(b * 0.09, l * 0.2, b * 0.05), [x, gy + l * 0.04], (0.0, z * 0.62), Profile::Round(b * 0.09), Mat::Gun);
                self.put(SHIP, Shape::Box(b * 0.04, l * 0.16, 0.0), [x, gy - l * 0.24], (0.0, z * 0.5), Profile::Round(b * 0.04), Mat::Dark);
                self.d.light_guns += 1;
            }
            self.put(SHIP, Shape::Circle(b * 0.05), [m * span * 0.97, y + sweep], (0.0, z * 0.6), Profile::Round(b * 0.05), Mat::Glow);
            // Tail and intakes.
            let t = l * 0.18;
            self.put(SHIP, Shape::Poly(vec![[m * b * 0.3, -t], [m * b * 1.05, t * 0.6], [m * b * 1.0, t * 1.1], [m * b * 0.25, t * 0.7]]), [0.0, l * 0.78], (0.0, z * 0.9), Profile::Bevel(b * 0.08), Mat::Accent);
            self.put(SHIP, Shape::Box(b * 0.24, l * 0.32, b * 0.1), [m * b * 0.62, l * 0.24], (0.0, z * 0.95), Profile::Round(b * 0.24), Mat::Trim);
            self.put(SHIP, Shape::Box(b * 0.18, l * 0.025, 0.0), [m * b * 0.62, -l * 0.08], (0.0, z), Profile::Bevel(b * 0.05), Mat::Dark);
        }
        let top = z + b * 0.35;
        self.put(SHIP, self.hull(b * 0.22, 0.08, 0.96), [0.0, 0.0], (z * 0.8, top), Profile::Round(b * 0.5), Mat::Upper);
        let c = self.at(r.range(0.3, 0.4));
        self.put(SHIP, drop(b * 0.31, l * 0.2), [0.0, c], (z, top + b * 0.2), Profile::Bevel(b * 0.06), Mat::Trim);
        self.put(SHIP, drop(b * 0.25, l * 0.17), [0.0, c], (z, top + b * 0.42), Profile::Round(b * 0.25), Mat::Glass);
        self.put(SHIP, Shape::Box(b * 0.27, l * 0.008, 0.0), [0.0, c - l * 0.01], (z, top + b * 0.45), Profile::Round(b * 0.27), Mat::Trim);
        for k in 0..3 {
            self.put(SHIP, Shape::Box(b * 0.2, l * 0.018, 0.0), [0.0, l * (0.28 + 0.09 * k as f32)], (z, top + b * 0.05), Profile::Bevel(b * 0.02), Mat::Dark);
        }
    }
}

/// Barrel length, in half widths of the turret.
fn r_len(barrels: i32) -> f32 {
    if barrels > 2 { 1.85 } else { 1.7 }
}

fn name(army: Army, r: &mut Rng) -> String {
    let (a, b): (&[&str], &[&str]) = match army {
        Army::Union => (&["TNS"], &["Résolution", "Marianne", "Valmy", "Horizon", "Surcouf", "Aurore", "Vigilante", "Lafayette", "Constance", "Armorique", "Tempête", "Suffren"]),
        Army::Empire => (&["SMI"], &["Kronenwald", "Auguste", "Sigismond", "Couronne d'Or", "Valkyrie", "Hohenfels", "Impérator", "Sabre d'Ambre", "Ostmark", "Régalia", "Tannhäuser", "Lion Noir"]),
        Army::Forges => (&["Kra-", "Gor-", "Drox-", "Hark-", "Um-"], &["Brise-Fer", "Marteau", "Enclume", "Mâchefer", "Grondeur", "Fournaise", "Scorie", "Poing", "Broyeur"]),
        Army::Sylve => (&["Ael", "Lys", "Syl", "Nae", "Eri", "Ith"], &["andra", "ariel", "enwë", "oriane", "imé", "alune", "ithil", "ésia"]),
        Army::Essaim => (&["Xa", "Zha", "Vr", "Nyx", "Skr", "Qe"], &["'thul", "'rax", "'ikka", "ooth", "'zerai", "'mor", "ychae"]),
        Army::Consortium => (&["HCL", "HCX", "HMV"], &["Dividende", "Marge Nette", "Long-Courrier", "Actif Stable", "Atlas", "Mercure", "Plus-Value", "Contrat 88", "Fret Express"]),
    };
    let sep = if matches!(army, Army::Union | Army::Empire | Army::Consortium) { " " } else { "" };
    format!("{}{sep}{}", r.pick(a), r.pick(b))
}

pub fn build(spec: Spec, pose: &Pose) -> Design {
    let seed = spec.seed as u64 ^ (spec.army as u64) << 40 ^ (spec.class as u64) << 48;
    let stream = |n: &str| Rng::new(seed, n);
    let p = plan(spec.class);
    let mut r = stream("size");
    let length = p.length * r.range(0.9, 1.12);
    let slim = p.slim * r.range(0.92, 1.1) * [1.0, 0.98, 0.74, 1.15, 0.86, 0.9][spec.army as usize];
    let (l, b) = (length * 0.5, length / slim * 0.5);
    let (pts, smooth) = outline(spec.army, spec.class, &mut stream("outline"));
    let half = std::sync::Arc::new(sample(&pts, smooth, b));
    let (mats, glow, dirt) = palette(spec.army, &mut stream("paint"));
    let small = matches!(spec.class, Class::Fighter);
    let plate = match spec.class {
        Class::Fighter => b * 0.5,
        Class::Corvette => b * 0.36,
        Class::Frigate | Class::Stealth => b * 0.3,
        Class::Destroyer => b * 0.27,
        Class::Cruiser | Class::Freighter => b * 0.23,
        _ => b * 0.19,
    };
    let crew = (length.powf(1.35) * 0.22 * r.range(0.8, 1.25)) as u32;
    let d = Design {
        spec,
        name: name(spec.army, &mut stream("name")),
        parts: Vec::new(),
        plumes: Vec::new(),
        mats,
        glow,
        dirt,
        wear: pose.wear,
        length,
        beam: b,
        plate,
        turrets: (0, 0),
        light_guns: 0,
        cells: 0,
        craft: 0,
        crew: if small { 1 } else { crew.max(6) },
    };
    let mut y = Yard { d, half, l, b, side: b * 0.34, deck: b * 0.4, taken: Vec::new(), pose: *pose };
    y.engines(p.engines, &mut stream("engines"));
    if small {
        y.keel(&mut stream("bands"));
        y.fighter(&mut stream("fighter"));
        return y.d;
    }
    if spec.class != Class::Stealth && (spec.class != Class::Carrier || matches!(spec.army, Army::Sylve | Army::Essaim)) {
        y.sides(&mut stream("sides"));
    }
    y.keel(&mut stream("bands"));
    let mut works = stream("works");
    match spec.class {
        Class::Carrier => y.carrier(&p, &mut works),
        Class::Freighter => y.freighter(&p, &mut works),
        Class::Stealth => y.stealth(&mut works),
        _ => y.warship(&p, &mut works),
    }
    let amount = match spec.class {
        Class::Corvette => 90,
        Class::Frigate => 140,
        Class::Stealth => 14,
        Class::Carrier => 60,
        Class::Destroyer => 240,
        _ => 460,
    };
    y.clutter(amount, 0.04, 0.96, &mut stream("clutter"));
    y.lamps();
    y.d
}
