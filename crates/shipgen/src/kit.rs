//! What ships are modelled with: parts in metres, seen from above, nose towards -y. Each part
//! changes the height and the material of what lies under it.

use std::sync::Arc;

use crate::Spec;

pub type P = [f32; 2];

/// A body swept along the ship: between two edges, higher at its crest.
#[derive(Debug)]
pub struct Loft {
    pub y0: f32,
    pub y1: f32,
    /// Evenly spaced from `y0` to `y1`: inner edge, outer edge, height of the crest, of the edges.
    pub rows: Vec<[f32; 4]>,
    /// Where the crest is, across; how much of the width is flat; how round the sides are.
    pub crest: f32,
    pub flat: f32,
    pub round: f32,
}

impl Loft {
    fn row(&self, y: f32) -> Option<[f32; 4]> {
        let n = self.rows.len() - 1;
        let t = (y - self.y0) / (self.y1 - self.y0) * n as f32;
        if !(0.0..=n as f32).contains(&t) {
            return None;
        }
        let k = (t as usize).min(n - 1);
        let u = t - k as f32;
        Some(std::array::from_fn(|i| self.rows[k][i] * (1.0 - u) + self.rows[k + 1][i] * u))
    }

    fn height(&self, x: f32, y: f32) -> Option<f32> {
        let [a, b, top, edge] = self.row(y)?;
        if x <= a || x >= b {
            return None;
        }
        let s = (x - a) / (b - a);
        let d = if s < self.crest { (self.crest - s) / self.crest.max(1e-4) } else { (s - self.crest) / (1.0 - self.crest).max(1e-4) };
        let t = ((d - self.flat) / (1.0 - self.flat)).clamp(0.0, 1.0);
        Some(edge + (top - edge) * (1.0 - t.powf(self.round)).max(0.0).powf(1.0 / self.round.max(1.0).min(2.2)))
    }
}

#[derive(Clone, Debug)]
pub enum Shape {
    Circle(f32),
    /// Outer and inner radius.
    Ring(f32, f32),
    /// Half sizes, and how much the corners are cut.
    Box(f32, f32, f32),
    /// Points, and how far inside its edge the part really starts.
    Poly(Arc<Vec<P>>, f32),
    /// A stroke, `.1` in half width.
    Line(Arc<Vec<P>>, f32),
    /// Points evenly spread between two ends: how many, how large.
    Dots(P, P, u16, f32),
    Loft(Arc<Loft>),
}

/// How the height rises from the edge inwards, over a distance.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Profile {
    Bevel(f32),
    Round(f32),
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Op {
    /// From one height to another, where it is above what is there.
    Add,
    /// Follows what is there, that much higher (or lower), and only over it.
    Raise,
    /// Only the material.
    Paint,
    /// Clear glass over what is there.
    Glass,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Mat {
    /// The two main paints, and the light and dark trims.
    Hull,
    Second,
    Pale,
    Trim,
    Accent,
    /// Lettering.
    Mark,
    /// What shows in the seams.
    Seam,
    /// Machinery left open.
    Mech,
    /// Bare metals: gunmetal, steel, and nozzles blued by the heat.
    Gun,
    Steel,
    Heat,
    /// Cockpits.
    Cloth,
    Suit,
    Screen,
    /// Lights.
    Glow,
    Lamp,
    Red,
    Green,
    /// Solid dark lenses.
    Lens,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tex {
    Paint,
    Metal,
    Mech,
    Plain,
}

pub struct Material {
    pub color: [f32; 3],
    pub metal: f32,
    pub rough: f32,
    pub emit: f32,
    pub tex: Tex,
}

pub struct Part {
    pub shape: Shape,
    pub at: P,
    /// Clockwise, radians.
    pub angle: f32,
    /// Seen in a mirror along the keel, before being moved.
    pub flip: bool,
    pub z0: f32,
    pub z1: f32,
    /// Heights rise that much per metre along x and y (of the part's own axes).
    pub slope: P,
    pub profile: Profile,
    pub mat: Mat,
    pub op: Op,
    /// Leaves alone what is already higher than this.
    pub cap: f32,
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
        Pose { aim: 0.0, thrust: 0.5, wear: 0.4 }
    }
}

pub struct Design {
    pub spec: Spec,
    pub name: String,
    pub parts: Vec<Part>,
    /// The bounds of each part.
    pub boxes: Vec<[f32; 4]>,
    pub plumes: Vec<Plume>,
    pub mats: Vec<Material>,
    pub glow: [f32; 3],
    pub wear: f32,
    pub length: f32,
    /// Width of a seam between two panels: the fineness of the ship.
    pub seam: f32,
    pub turrets: u32,
    pub guns: u32,
    pub missiles: u32,
    pub crew: u32,
}

pub fn turn(p: P, a: f32) -> P {
    let (s, c) = a.sin_cos();
    [p[0] * c - p[1] * s, p[0] * s + p[1] * c]
}

fn segment(a: P, b: P, x: f32, y: f32) -> f32 {
    let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
    let (wx, wy) = (x - a[0], y - a[1]);
    let t = ((wx * ex + wy * ey) / (ex * ex + ey * ey).max(1e-9)).clamp(0.0, 1.0);
    let (dx, dy) = (wx - ex * t, wy - ey * t);
    dx * dx + dy * dy
}

fn poly_depth(v: &[P], x: f32, y: f32) -> f32 {
    let (mut best, mut inside) = (f32::MAX, false);
    let mut a = v[v.len() - 1];
    for &b in v {
        best = best.min(segment(a, b, x, y));
        if (a[1] > y) != (b[1] > y) && x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] {
            inside = !inside;
        }
        a = b;
    }
    if inside { best.sqrt() } else { -1.0 }
}

impl Part {
    /// A point of the ship in the part's own axes.
    pub fn local(&self, p: P) -> P {
        let q = [p[0] - self.at[0], p[1] - self.at[1]];
        let q = if self.angle == 0.0 { q } else { turn(q, -self.angle) };
        if self.flip { [-q[0], q[1]] } else { q }
    }

    /// Distance inside the edge; negative or zero outside.
    pub fn depth(&self, [x, y]: P) -> f32 {
        match &self.shape {
            Shape::Circle(r) => r - x.hypot(y),
            Shape::Ring(a, b) => {
                let r = x.hypot(y);
                (a - r).min(r - b)
            }
            Shape::Box(a, b, cut) => {
                let (dx, dy) = (a - x.abs(), b - y.abs());
                dx.min(dy).min((dx + dy - cut) * std::f32::consts::FRAC_1_SQRT_2)
            }
            Shape::Poly(v, inset) => poly_depth(v, x, y) - inset,
            Shape::Line(v, w) => w - v.windows(2).map(|s| segment(s[0], s[1], x, y)).fold(f32::MAX, f32::min).sqrt(),
            Shape::Dots(a, b, n, r) => {
                let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
                let last = (*n).max(2) as f32 - 1.0;
                let t = ((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey).max(1e-9);
                let t = (t * last).round().clamp(0.0, last) / last;
                r - (x - a[0] - ex * t).hypot(y - a[1] - ey * t)
            }
            Shape::Loft(l) => l.height(x, y).map_or(-1.0, |_| 1.0),
        }
    }

    /// The height at a point where there was `z` (negative: nothing), if this part changes it.
    pub fn lay(&self, z: f32, p: P) -> Option<f32> {
        if self.op != Op::Add && self.op != Op::Glass && (z < 0.0 || z > self.cap) {
            return None;
        }
        let q = self.local(p);
        if let (Shape::Loft(l), Op::Add) = (&self.shape, self.op) {
            return l.height(q[0], q[1]).map(|h| h + self.z0).filter(|h| *h > z);
        }
        let depth = self.depth(q);
        if depth <= 0.0 {
            return None;
        }
        if self.op == Op::Paint {
            return Some(z);
        }
        let f = match self.profile {
            Profile::Bevel(b) => (depth / b.max(1e-5)).min(1.0),
            Profile::Round(b) => {
                let t = 1.0 - (depth / b.max(1e-5)).min(1.0);
                (1.0 - t * t).sqrt()
            }
        };
        let h = self.z0 + (self.z1 - self.z0) * f + self.slope[0] * q[0] + self.slope[1] * q[1];
        match self.op {
            Op::Raise => Some((z + h).max(0.0)),
            _ => (h > z).then_some(h.max(0.0)),
        }
    }

    pub fn outline(&self) -> Vec<P> {
        let round = |r: f32| (0..32).map(move |i| turn([r, 0.0], i as f32 * std::f32::consts::TAU / 32.0));
        let own: Vec<P> = match &self.shape {
            Shape::Circle(r) | Shape::Ring(r, _) => round(*r).collect(),
            Shape::Box(a, b, c) => {
                let c = c.min(*a).min(*b);
                vec![[-a + c, -b], [a - c, -b], [*a, -b + c], [*a, b - c], [a - c, *b], [-a + c, *b], [-a, b - c], [-a, -b + c]]
            }
            Shape::Poly(v, _) => v.to_vec(),
            Shape::Dots(a, b, _, _) => vec![*a, *b],
            Shape::Line(v, w) => {
                // Both sides of the stroke, good enough for a bound and a drawing.
                let side = |i: usize, s: f32| {
                    let (a, b) = (v[i.saturating_sub(1)], v[(i + 1).min(v.len() - 1)]);
                    let l = (b[0] - a[0]).hypot(b[1] - a[1]).max(1e-6);
                    [v[i][0] - (b[1] - a[1]) / l * w * s, v[i][1] + (b[0] - a[0]) / l * w * s]
                };
                (0..v.len()).map(|i| side(i, 1.0)).chain((0..v.len()).rev().map(|i| side(i, -1.0))).collect()
            }
            Shape::Loft(l) => {
                let n = l.rows.len() - 1;
                let y = |k: usize| l.y0 + (l.y1 - l.y0) * k as f32 / n as f32;
                (0..=n).map(|k| [l.rows[k][0], y(k)]).chain((0..=n).rev().map(|k| [l.rows[k][1], y(k)])).collect()
            }
        };
        own.into_iter()
            .map(|p| if self.flip { [-p[0], p[1]] } else { p })
            .map(|p| turn(p, self.angle))
            .map(|p| [p[0] + self.at[0], p[1] + self.at[1]])
            .collect()
    }

    pub fn bounds(&self) -> [f32; 4] {
        let m = if let Shape::Line(_, w) | Shape::Dots(_, _, _, w) = self.shape { w } else { 0.0 };
        let b = self.outline().iter().fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, p| [b[0].min(p[0]), b[1].min(p[1]), b[2].max(p[0]), b[3].max(p[1])]);
        [b[0] - m, b[1] - m, b[2] + m, b[3] + m]
    }
}

impl Design {
    /// Everything drawn, engine trails included, with a margin; centred on the keel.
    pub fn bounds(&self) -> [f32; 4] {
        let mut b = self.solid();
        for p in &self.plumes {
            b[3] = b[3].max(p.y + p.len);
        }
        let m = self.length * 0.015;
        let side = b[2].max(-b[0]) + m;
        [-side, b[1] - m, side, b[3] + m]
    }

    /// The ship alone.
    pub fn solid(&self) -> [f32; 4] {
        let all = self.parts.iter().zip(&self.boxes).filter(|(p, _)| p.op == Op::Add).map(|(_, b)| *b);
        all.fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, q| [b[0].min(q[0]), b[1].min(q[1]), b[2].max(q[2]), b[3].max(q[3])])
    }
}

/// Half an outline (x from the keel, y) closed by its reflection.
pub fn both(half: &[P]) -> Vec<P> {
    half.iter().copied().chain(half.iter().rev().filter(|p| p[0] > 1e-4).map(|p| [-p[0], p[1]])).collect()
}
