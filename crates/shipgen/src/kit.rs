//! The parts ships are made of: positions in metres, nose up
//! (towards -y), heights above the lowest point of the ship.

use crate::Spec;

pub type P = [f32; 2];

#[derive(Clone, Debug)]
pub enum Shape {
    Circle(f32),
    /// Half sizes, and how much the corners are cut.
    Box(f32, f32, f32),
    /// Points, and how far inside its edge the part really starts.
    Poly(Vec<P>, f32),
}

/// How the height rises from the edge inwards.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Profile {
    Bevel(f32),
    Round(f32),
    /// Up to a share of the height over a first distance, the rest over a second one: the
    /// slopes of an armoured hull.
    Facet(f32, f32, f32),
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Op {
    /// From one height to another, where it is above what is there.
    Add,
    /// Follows what is there, that much higher (or lower), and only over it.
    Raise,
    /// Only the material.
    Paint,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Mat {
    Hull,
    Upper,
    Trim,
    Accent,
    Mark,
    /// Machinery left open.
    Dark,
    Gun,
    /// Metal blued by the heat.
    Heat,
    Glass,
    Glow,
    Lamp,
    CargoA,
    CargoB,
    CargoC,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Tex {
    /// Painted armour: fine seams, chips on the edges.
    Paint,
    /// Pipes and boxes, with a height of their own.
    Mech,
    /// The same, lived in: lit windows.
    City,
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
    pub x: f32,
    pub y: f32,
    /// Clockwise, radians.
    pub angle: f32,
    pub z0: f32,
    pub z1: f32,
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
        Pose { aim: 0.0, thrust: 0.5, wear: 0.45 }
    }
}

pub struct Design {
    pub spec: Spec,
    pub name: String,
    pub parts: Vec<Part>,
    pub plumes: Vec<Plume>,
    pub mats: Vec<Material>,
    pub glow: [f32; 3],
    pub wear: f32,
    pub length: f32,
    /// Half width of the fuselage, wings left out.
    pub beam: f32,
    /// Size of the armour plates.
    pub plate: f32,
    pub turrets: u32,
    pub guns: u32,
    pub cells: u32,
    pub craft: u32,
    pub crew: u32,
    /// Cargo, in containers.
    pub cargo: u32,
}

pub fn turn(p: P, a: f32) -> P {
    let (s, c) = a.sin_cos();
    [p[0] * c - p[1] * s, p[0] * s + p[1] * c]
}

fn poly_depth(v: &[P], x: f32, y: f32) -> f32 {
    let (mut best, mut inside) = (f32::MAX, false);
    let mut a = v[v.len() - 1];
    for &b in v {
        let (ex, ey) = (b[0] - a[0], b[1] - a[1]);
        let (wx, wy) = (x - a[0], y - a[1]);
        let t = ((wx * ex + wy * ey) / (ex * ex + ey * ey).max(1e-9)).clamp(0.0, 1.0);
        let (dx, dy) = (wx - ex * t, wy - ey * t);
        best = best.min(dx * dx + dy * dy);
        if (a[1] > y) != (b[1] > y) && x < ex * (y - a[1]) / ey + a[0] {
            inside = !inside;
        }
        a = b;
    }
    if inside { best.sqrt() } else { -1.0 }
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
            Shape::Poly(v, inset) => poly_depth(v, x, y) - inset,
        }
    }

    /// The height at a point where there was `z` (negative: nothing), if this part changes it.
    pub fn lay(&self, z: f32, p: P) -> Option<f32> {
        if self.op != Op::Add && (z < 0.0 || z > self.cap) {
            return None;
        }
        let depth = self.depth(p);
        if depth <= 0.0 {
            return None;
        }
        let f = match self.profile {
            Profile::Bevel(b) => (depth / b.max(1e-4)).min(1.0),
            Profile::Round(b) => {
                let t = 1.0 - (depth / b.max(1e-4)).min(1.0);
                (1.0 - t * t).sqrt()
            }
            Profile::Facet(a, share, b) => {
                if depth < a {
                    share * depth / a
                } else {
                    share + (1.0 - share) * ((depth - a) / b).min(1.0)
                }
            }
        };
        let h = self.z0 + (self.z1 - self.z0) * f;
        match self.op {
            Op::Add => (h > z).then_some(h),
            Op::Raise => Some((z + h).max(0.0)),
            Op::Paint => Some(z),
        }
    }

    pub fn outline(&self) -> Vec<P> {
        let own: Vec<P> = match &self.shape {
            Shape::Circle(r) => (0..24).map(|i| turn([*r, 0.0], i as f32 * std::f32::consts::TAU / 24.0)).collect(),
            Shape::Box(a, b, c) => {
                let c = c.min(*a).min(*b);
                vec![[-a + c, -b], [a - c, -b], [*a, -b + c], [*a, b - c], [a - c, *b], [-a + c, *b], [-a, b - c], [-a, -b + c]]
            }
            Shape::Poly(v, _) => v.clone(),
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
        let all = self.parts.iter().filter(|p| p.op == Op::Add).map(|p| p.bounds());
        all.fold([f32::MAX, f32::MAX, f32::MIN, f32::MIN], |b, q| [b[0].min(q[0]), b[1].min(q[1]), b[2].max(q[2]), b[3].max(q[3])])
    }
}

/// Half an outline (x from the keel, y) closed by its reflection.
pub fn both(half: &[P]) -> Vec<P> {
    half.iter().copied().chain(half.iter().rev().filter(|p| p[0] > 1e-4).map(|p| [-p[0], p[1]])).collect()
}

pub fn mirror(v: &[P]) -> Vec<P> {
    v.iter().map(|p| [-p[0], p[1]]).collect()
}

pub fn area(v: &[P]) -> f32 {
    (0..v.len()).map(|i| (v[i], v[(i + 1) % v.len()])).map(|(a, b)| a[0] * b[1] - b[0] * a[1]).sum::<f32>().abs() * 0.5
}
