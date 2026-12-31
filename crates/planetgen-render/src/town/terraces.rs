//! What stands on the roofs, near by: housings of lifts, ducts on their feet, fans under a grille, tanks on legs, roof
//! lights, cabinets, masts, seats where people live; slabs to walk on along the edges. One sort of thing to a side of a roof,
//! evenly spaced and square to it, by the walls or along the edges with room to pass before them: the middle stays free,
//! one lands there. And the bare boxes of the recipes get panels, louvres, handles and a base.
//!
//! It comes after dress.rs and keeps clear of what that has set down. Whatever is too large to shrink to a line goes whole into
//! a point of its foot (`Fades::Into`) before 125 metres.

use std::f32::consts::{PI, TAU};

use glam::{Vec2, Vec3, vec2, vec3};

use super::dress::{Cut, Fades, Line, MACHINE, Shape, Smith, TRIM, lines, outward, sides, sorted};
use crate::flora_city::{CityForm, CityMesh, Style, natural};

/// Most triangles added to a building: for the boxes that are there, then all told, then with the slabs.
const BOXES: usize = 3_600;
const THINGS: usize = 9_600;
const MOST: usize = 11_600;
/// Cast stone (tools/ville/kit.py).
const STONE: f32 = 32.0;
/// The paving of the roofs.
const PAVING: f32 = 34.0;
/// What lies still and mirrors the sky: water in the basins, glass here.
const GLASS: f32 = 43.0;
/// From the wall to what stands before it (clear of the front it gets: town/fronts.rs); from an edge to what stands along it, metres.
const OFF: f32 = 1.40;
const WALK: f32 = 2.1;

#[derive(Clone, Copy, PartialEq, Debug)]
pub(super) enum Thing {
    Lift,
    Duct,
    Pipes,
    Fans,
    Tank,
    Skylight,
    Cabinets,
    Mast,
    Table,
    Seat,
}
use Thing::*;

impl Thing {
    /// Its length along the side, its depth, its height, metres; from one to the next.
    fn room(self) -> [f32; 4] {
        match self {
            Lift => [3.4, 2.8, 3.6, 14.0],
            Duct => [9.0, 1.1, 1.3, 14.0],
            Pipes => [10.0, 1.2, 1.2, 15.0],
            Fans => [5.0, 1.7, 1.3, 9.0],
            Tank => [2.8, 2.8, 4.4, 5.6],
            Skylight => [2.6, 1.7, 1.0, 4.4],
            Cabinets => [2.7, 0.7, 1.8, 7.0],
            Mast => [1.4, 1.4, 6.0, 30.0],
            Table => [2.0, 1.9, 1.0, 5.0],
            Seat => [2.4, 0.8, 0.8, 6.0],
        }
    }
    /// How many at most to a side.
    fn most(self) -> usize {
        match self {
            Lift | Mast => 1,
            Duct | Pipes | Tank => 2,
            Skylight => 5,
            _ => 3,
        }
    }
}

/// What a style sets on its roofs, the most usual first; where people live they sit out.
fn chosen(style: Style, kind: CityForm) -> &'static [Thing] {
    use CityForm as F;
    let homes = matches!(kind, F::Slope1 | F::Slope2 | F::Slope3 | F::Slope4 | F::Slope5 | F::Slope6 | F::Hive | F::Park | F::Park2 | F::Palace);
    match style {
        Style::Cleft if homes => &[Seat, Skylight, Table, Lift, Duct],
        Style::Cleft => &[Skylight, Lift, Duct, Seat, Cabinets, Fans],
        Style::Carried if homes => &[Seat, Table, Skylight, Tank, Lift],
        Style::Carried => &[Lift, Skylight, Duct, Tank, Fans, Cabinets],
        Style::Racks if homes => &[Tank, Table, Fans, Cabinets, Mast, Duct],
        Style::Racks => &[Fans, Tank, Duct, Mast, Cabinets, Pipes],
        Style::Yards => &[Pipes, Tank, Fans, Duct, Cabinets, Mast],
        Style::Panes if homes => &[Seat, Table, Skylight, Fans],
        Style::Panes => &[Fans, Skylight, Lift, Seat, Duct],
        Style::Shells if homes => &[Table, Seat, Skylight],
        Style::Shells => &[Seat, Skylight, Table, Fans, Lift],
        Style::Steel if homes => &[Seat, Duct, Skylight, Lift],
        Style::Steel => &[Duct, Lift, Fans, Skylight, Cabinets, Mast],
    }
}

fn dice(p: Vec3, k: u32) -> f32 {
    let q = (p * 10.0).round().as_ivec3();
    let mut v = (q.x as u32).wrapping_mul(0x9E37_79B9) ^ (q.y as u32).wrapping_mul(0x85EB_CA6B) ^ (q.z as u32).wrapping_mul(0xC2B2_AE35) ^ k.wrapping_mul(0x27D4_EB2F);
    v ^= v >> 15;
    v = v.wrapping_mul(0x2C1B_3C6D);
    v ^= v >> 12;
    v = v.wrapping_mul(0x297A_2D39);
    v ^= v >> 15;
    (v >> 8) as f32 / 16_777_216.0
}

/// At work on one thing: `x` along the side, `z` away from the wall or the edge, `at` the middle of its foot.
struct Bench<'a, 'b> {
    s: &'b mut Smith<'a>,
    at: Vec3,
    x: Vec3,
    z: Vec3,
    /// Of what its plain parts are.
    body: f32,
}

impl Bench<'_, '_> {
    fn p(&self, x: f32, y: f32, z: f32) -> Vec3 {
        self.at + self.x * x + Vec3::Y * y + self.z * z
    }

    fn foot(&self) -> Fades {
        Fades::Into(self.at - Vec3::Y * 0.2)
    }

    /// A box: the middle of its foot; along, up, across. `under`: closed below too.
    fn block(&mut self, [x, y, z]: [f32; 3], [w, h, d]: [f32; 3], matter: f32, under: bool) {
        let (foot, fades) = (self.p(x, y, z), self.foot());
        self.s.cut_bar([(foot, Vec3::Y), (foot + Vec3::Y * h, Vec3::Y)], self.x, [w * 0.5, d * 0.5], Cut::Flat, matter, fades, true);
        if under {
            let first = self.s.m.v.len() as u32;
            let side = self.x.cross(Vec3::Y);
            for (a, b) in [(1.0, 1.0), (-1.0, 1.0), (-1.0, -1.0), (1.0, -1.0)] {
                self.s.put(foot, self.x * (a * w * 0.5) + side * (b * d * 0.5), -Vec3::Y, vec2(a * w, b * d) * 0.5, matter, fades);
            }
            self.s.m.i.extend([0, 1, 2, 0, 2, 3].map(|k| first + k));
        }
    }

    /// A thin bar, four sides.
    fn bar(&mut self, a: [f32; 3], b: [f32; 3], side: Vec3, half: [f32; 2]) {
        let (a, b) = (self.p(a[0], a[1], a[2]), self.p(b[0], b[1], b[2]));
        self.s.rod(a, b, side, half, Cut::Flat);
    }

    /// A stout one, closed at both ends.
    fn beam(&mut self, a: [f32; 3], b: [f32; 3], half: [f32; 2], matter: f32) {
        let (a, b, fades) = (self.p(a[0], a[1], a[2]), self.p(b[0], b[1], b[2]), self.foot());
        let (way, up) = ((b - a).normalize(), if (b - a).normalize().y.abs() > 0.9 { self.x } else { Vec3::Y });
        let half = if up == Vec3::Y { [half[1], half[0]] } else { half };
        self.s.cut_bar([(a, way), (b, way)], up, half, Cut::Flat, matter, fades, true);
        self.s.cut_bar([(b, -way), (a, -way)], up, half, Cut::Flat, matter, fades, true);
        // (The sides came twice: those of the second go.)
        let n = self.s.m.i.len();
        self.s.m.i.drain(n - 6 - 24..n - 6);
    }

    /// Round about an axis: (how far out, how far along it) from point to point.
    fn turned(&mut self, foot: [f32; 3], axis: Vec3, profile: &[(f32, f32)], n: usize, matter: f32) {
        let (o, fades) = (self.p(foot[0], foot[1], foot[2]), self.foot());
        let u = if axis.y.abs() > 0.9 { self.x } else { Vec3::Y.cross(axis).normalize() };
        let w = u.cross(axis);
        for q in profile.windows(2) {
            let ((r0, y0), (r1, y1)) = (q[0], q[1]);
            let l = vec2(r1 - r0, y1 - y0).length().max(1e-4);
            let first = self.s.m.v.len() as u32;
            for k in 0..=n {
                let (s, c) = (k as f32 / n as f32 * TAU).sin_cos();
                let out = u * c + w * s;
                let normal = (out * ((y1 - y0) / l) - axis * ((r1 - r0) / l)).normalize();
                for (r, y, v) in [(r0, y0, 0.0), (r1, y1, l)] {
                    self.s.put(o, out * r + axis * y, normal, vec2(k as f32 / n as f32 * TAU * r0.max(r1), v), matter, fades);
                }
            }
            for k in 0..n as u32 {
                let i = first + 2 * k;
                if r0 > 1e-3 { self.s.m.i.extend([i, i + 1, i + 2]); }
                if r1 > 1e-3 { self.s.m.i.extend([i + 2, i + 1, i + 3]); }
            }
        }
    }

    /// A pipe through some points, bent round its corners.
    fn pipe(&mut self, points: &[[f32; 3]], r: f32, matter: f32) {
        let p: Vec<Vec3> = points.iter().map(|q| self.p(q[0], q[1], q[2])).collect();
        let mut path = vec![p[0]];
        for k in 1..p.len() - 1 {
            let (a, b) = ((p[k - 1] - p[k]).normalize(), (p[k + 1] - p[k]).normalize());
            let bend = r * 2.2;
            for j in 0..=4 {
                let t = j as f32 / 4.0;
                path.push(p[k] + a * (bend * (1.0 - t) * (1.0 - t)) + b * (bend * t * t));
            }
        }
        path.push(p[p.len() - 1]);
        let (n, fades) = (12, self.foot());
        let first = self.s.m.v.len() as u32;
        let mut side = Vec3::ZERO;
        let mut long = 0.0;
        for k in 0..path.len() {
            let before = if k > 0 { (path[k] - path[k - 1]).normalize() } else { Vec3::ZERO };
            let after = if k + 1 < path.len() { (path[k + 1] - path[k]).normalize() } else { Vec3::ZERO };
            let way = (before + after).normalize();
            // (Carried along, never twisted.)
            side = (if k == 0 { way.any_orthonormal_vector() } else { side - way * side.dot(way) }).normalize();
            let w = way.cross(side);
            if k > 0 { long += path[k].distance(path[k - 1]); }
            for j in 0..=n {
                let (s, c) = (j as f32 / n as f32 * TAU).sin_cos();
                let o = side * c + w * s;
                self.s.put(path[k], o * r, o, vec2(long, j as f32 / n as f32 * TAU * r), matter, fades);
            }
        }
        for k in 0..path.len() as u32 - 1 {
            for j in 0..n as u32 {
                let (a, b) = (first + k * (n as u32 + 1) + j, first + (k + 1) * (n as u32 + 1) + j);
                self.s.m.i.extend([a, a + 1, b + 1, a, b + 1, b]);
            }
        }
    }

    /// A flat stretch between corners, seen from the side their order turns round.
    fn sheet(&mut self, corners: &[[f32; 3]], matter: f32) {
        let (p, fades): (Vec<Vec3>, _) = (corners.iter().map(|q| self.p(q[0], q[1], q[2])).collect(), self.foot());
        let n = (p[1] - p[0]).cross(p[2] - p[0]).normalize();
        let first = self.s.m.v.len() as u32;
        let u = (p[1] - p[0]).normalize();
        for q in &p {
            self.s.put(*q, Vec3::ZERO, n, vec2((*q - p[0]).dot(u), (*q - p[0]).dot(n.cross(u))), matter, fades);
        }
        self.s.m.i.extend((1..p.len() as u32 - 1).flat_map(|k| [first, first + k, first + k + 1]));
    }

    /// Slats before an upright panel facing `z` (1 or -1), from x0 to x1, y0 to y1, on the plane at `at`.
    fn louvre(&mut self, [x0, x1]: [f32; 2], [y0, y1]: [f32; 2], at: f32, z: f32) {
        let n = ((y1 - y0) / 0.13).floor().max(2.0) as usize;
        let lean = (Vec3::Y * 0.75 + self.z * (z * 0.65)).normalize();
        for k in 0..n {
            let y = y0 + (y1 - y0) * (k as f32 + 0.5) / n as f32;
            self.bar([x0, y, at + z * 0.022], [x1, y, at + z * 0.022], lean, [0.052, 0.008]);
        }
        for (x, w) in [(x0, 0.028), (x1, 0.028)] {
            self.bar([x, y0 - 0.03, at + z * 0.03], [x, y1 + 0.03, at + z * 0.03], self.x, [w, 0.032]);
        }
        for y in [y0 - 0.03, y1 + 0.03] {
            self.bar([x0 - 0.028, y, at + z * 0.03], [x1 + 0.028, y, at + z * 0.03], Vec3::Y, [0.028, 0.036]);
        }
    }

    fn make(&mut self, what: Thing, style: Style, r: impl Fn(u32) -> f32) {
        match what {
            Lift => self.lift(style),
            Duct => self.duct(r(1) < 0.5),
            Pipes => self.pipes(),
            Fans => self.fans(3),
            Tank => self.tank(),
            Skylight => self.skylight(),
            Cabinets => self.cabinets(),
            Mast => self.mast(),
            Table => self.table(style),
            Seat => self.seat(style),
        }
    }

    /// The housing of a lift: a door, a louvre, a slab over it that stands out, a vent.
    fn lift(&mut self, style: Style) {
        let (w, h, d) = (3.0, 2.9, 2.3);
        self.block([0.0, 0.0, 0.0], [w + 0.16, 0.16, d + 0.16], TRIM, false);
        self.block([0.0, 0.0, 0.0], [w, h, d], self.body, false);
        self.block([0.0, h, 0.0], [w + 0.44, 0.16, d + 0.44], self.body, true);
        self.block([0.0, h + 0.155, 0.0], [w + 0.30, 0.05, d + 0.30], TRIM, false);
        let f = d * 0.5;
        // The door: frame, leaf, two panels, a pull, a step, a canopy.
        let x = if style == Style::Racks || style == Style::Yards { -0.75 } else { -0.55 };
        self.block([x, 0.0, f + 0.42], [1.5, 0.14, 0.74], TRIM, false);
        self.block([x, 0.14, f + 0.01], [1.02, 2.10, 0.10], MACHINE, false);
        for side in [-0.57, 0.57] {
            self.block([x + side, 0.10, f + 0.02], [0.12, 2.16, 0.22], TRIM, false);
        }
        self.block([x, 2.24, f + 0.02], [1.26, 0.13, 0.24], TRIM, true);
        self.block([x, 2.50, f + 0.40], [1.7, 0.08, 0.86], TRIM, true);
        for (y, high) in [(0.42, 0.62), (1.26, 0.74)] {
            self.block([x, y, f + 0.05], [0.66, high, 0.06], MACHINE, true);
        }
        self.bar([x + 0.38, 0.98, f + 0.11], [x + 0.38, 1.36, f + 0.11], self.x, [0.016, 0.016]);
        self.louvre([0.55, 1.25], [1.35, 2.35], f, 1.0);
        // Joints in its sides, a grille low down on the other one.
        for side in [-1.0, 1.0] {
            let at = side * (w * 0.5 + 0.004);
            for z in [-f + 0.05, -0.05, f - 0.05] {
                self.bar([at, 0.17, z], [at, h - 0.02, z], self.z, [0.044, 0.012]);
            }
            self.bar([at, 2.12, -f], [at, 2.12, f], Vec3::Y, [0.044, 0.012]);
        }
        for y in [0.45, 0.57, 0.69, 0.81, 0.93] {
            self.bar([-w * 0.5 - 0.02, y, 0.25], [-w * 0.5 - 0.02, y, f - 0.22], Vec3::Y, [0.044, 0.020]);
        }
        // On its side: a riser that goes over the roof, and its box.
        self.pipe(&[[w * 0.5 + 0.12, 0.0, 0.3], [w * 0.5 + 0.12, h - 0.35, 0.3]], 0.055, TRIM);
        for y in [0.5, 1.6, 2.4] {
            self.bar([w * 0.5, y, 0.3], [w * 0.5 + 0.19, y, 0.3], Vec3::Y, [0.024, 0.075]);
        }
        self.block([w * 0.5 + 0.08, 0.95, -0.35], [0.18, 0.62, 0.46], MACHINE, true);
        // On its roof: a vent under a hood.
        self.turned([0.75, h + 0.19, -0.35], Vec3::Y, &[(0.24, 0.0), (0.24, 0.34)], 16, TRIM);
        self.turned([0.75, h + 0.19, -0.35], Vec3::Y, &[(0.0, 0.40), (0.36, 0.40), (0.36, 0.45), (0.0, 0.58)], 16, TRIM);
    }

    /// A duct on its feet from one hood in the roof to another; `over`: with a few steps to cross it.
    fn duct(&mut self, over: bool) {
        let half = 4.1;
        for x in [-half, half] {
            self.block([x, 0.0, 0.0], [1.02, 0.14, 1.02], TRIM, false);
            self.block([x, 0.0, 0.0], [0.80, 1.12, 0.80], MACHINE, false);
            self.block([x, 1.10, 0.0], [0.88, 0.05, 0.88], TRIM, true);
        }
        let y = 0.72;
        self.beam([-half + 0.3, y, 0.0], [half - 0.3, y, 0.0], [0.33, 0.25], MACHINE);
        // Flanges where its lengths meet, and feet under every other one.
        for k in 0..6 {
            let x = -half + 0.44 + (2.0 * half - 0.88) * k as f32 / 5.0;
            self.beam([x - 0.022, y, 0.0], [x + 0.022, y, 0.0], [0.375, 0.295], TRIM);
            if k == 1 || k == 4 || (k == 2 && !over) {
                for z in [-0.30, 0.30] {
                    self.block([x + 0.2, 0.0, z], [0.07, 0.48, 0.07], TRIM, false);
                    self.block([x + 0.2, 0.0, z], [0.20, 0.03, 0.20], TRIM, false);
                }
                self.beam([x + 0.2, 0.435, -0.42], [x + 0.2, 0.435, 0.42], [0.04, 0.034], TRIM);
            }
        }
        if !over {
            // A damper, and the box that moves it.
            self.block([0.0, 0.96, 0.0], [0.34, 0.24, 0.30], TRIM, false);
            return;
        }
        // Up on this side, along over the duct, and down where there is room: both flights side on to it.
        let (top, run) = (1.14, 0.27);
        for z in [-0.52, 0.52] {
            self.block([0.0, 0.0, z], [0.9, 0.04, 0.10], TRIM, false);
            for x in [-0.46, 0.46] {
                self.bar([x, 0.0, z], [x, top + 0.95, z], self.x, [0.024, 0.024]);
            }
            for y in [top + 0.50, top + 0.95] {
                self.bar([-0.48, y, z], [0.48, y, z], self.z, [0.022, 0.018]);
            }
        }
        self.block([0.0, top - 0.05, 0.0], [1.0, 0.05, 1.08], TRIM, true);
        for side in [-1.0, 1.0] {
            for k in 0..4 {
                let (x, y) = (side * (0.5 + run * (k as f32 + 0.5)), top - 0.228 * (k as f32 + 1.0));
                self.block([x, y - 0.035, 0.0], [run - 0.02, 0.035, 0.90], TRIM, true);
            }
            let (foot, head) = (side * (0.5 + run * 4.2), side * 0.5);
            for z in [-0.47, 0.47] {
                self.bar([foot, 0.02, z], [head, top - 0.06, z], self.z, [0.016, 0.075]);
                self.bar([foot, 0.95, z], [head, top + 0.95, z], self.z, [0.022, 0.018]);
                self.bar([foot, 0.0, z], [foot, 0.95, z], self.x, [0.022, 0.022]);
            }
        }
    }

    /// Three pipes on low trestles, out of the roof and back into it, a valve on one.
    fn pipes(&mut self) {
        for (z, r, half, y) in [(-0.38, 0.15, 4.5, 0.62), (0.02, 0.11, 4.0, 0.58), (0.34, 0.085, 4.7, 0.555)] {
            self.pipe(&[[-half, -0.05, z], [-half, y, z], [half, y, z], [half, -0.05, z]], r, if z < 0.0 { MACHINE } else { TRIM });
            for x in [-half, half] {
                self.turned([x, 0.0, z], Vec3::Y, &[(r + 0.09, 0.0), (r + 0.09, 0.035), (r, 0.035)], 12, TRIM);
            }
            for x in [-1.9, 1.3] {
                let axis = self.x;
                self.turned([x + z, y, z], axis, &[(r, -0.03), (r + 0.05, -0.03), (r + 0.05, 0.03), (r, 0.03)], 12, TRIM);
            }
        }
        for x in [-3.0, -0.4, 2.3] {
            for z in [-0.52, 0.52] {
                self.block([x, 0.0, z], [0.08, 0.46, 0.08], TRIM, false);
                self.block([x, 0.0, z], [0.24, 0.03, 0.22], TRIM, false);
            }
            self.beam([x, 0.43, -0.60], [x, 0.43, 0.60], [0.05, 0.04], TRIM);
        }
        self.turned([0.5, 0.66, 0.02], Vec3::Y, &[(0.07, 0.0), (0.07, 0.24), (0.025, 0.24), (0.025, 0.40)], 10, TRIM);
        self.turned([0.5, 1.05, 0.02], Vec3::Y, &[(0.15, 0.0), (0.19, 0.0), (0.19, 0.03), (0.15, 0.03), (0.15, 0.0)], 14, MACHINE);
        for (a, b) in [(self.x, 0.0), (self.z, 1.0)] {
            let o = if b == 0.0 { [0.17, 0.0] } else { [0.0, 0.17] };
            self.bar([0.5 - o[0], 1.065, 0.02 - o[1]], [0.5 + o[0], 1.065, 0.02 + o[1]], a.cross(Vec3::Y), [0.012, 0.012]);
        }
    }

    /// A low casing on feet, fans laid flat in its top under a grille.
    fn fans(&mut self, many: usize) {
        let (w, d) = (1.5, 1.5);
        let long = w * many as f32;
        for x in [-long * 0.5 + 0.2, 0.0, long * 0.5 - 0.2] {
            self.block([x, 0.0, 0.0], [0.14, 0.22, d + 0.10], TRIM, false);
        }
        self.block([0.0, 0.20, 0.0], [long, 0.74, d], MACHINE, true);
        self.block([0.0, 0.92, 0.0], [long + 0.08, 0.06, d + 0.08], TRIM, true);
        for k in 0..many {
            let x = -long * 0.5 + w * (k as f32 + 0.5);
            let y = 0.98;
            self.turned([x, y, 0.0], Vec3::Y, &[(0.67, 0.0), (0.64, 0.20), (0.585, 0.20), (0.585, 0.01)], 24, TRIM);
            // (Its bottom, dark under the blades.)
            self.turned([x, y + 0.012, 0.0], Vec3::Y, &[(0.585, 0.0), (0.0, 0.0)], 24, MACHINE);
            self.turned([x, y, 0.0], Vec3::Y, &[(0.13, 0.02), (0.13, 0.15), (0.0, 0.17)], 12, MACHINE);
            for b in 0..6 {
                let a = (b as f32 + 0.35 * k as f32) / 6.0 * TAU;
                let at = |r: f32, a: f32, up: f32| [x + r * a.cos(), y + up, r * a.sin()];
                self.sheet(&[at(0.12, a - 0.50, 0.05), at(0.12, a + 0.30, 0.13), at(0.56, a + 0.24, 0.135), at(0.56, a - 0.20, 0.045)], TRIM);
            }
            for q in [0.22, 0.40] {
                self.turned([x, y + 0.20, 0.0], Vec3::Y, &[(q + 0.010, 0.0), (q + 0.010, 0.014), (q - 0.010, 0.014)], 20, TRIM);
            }
            for b in 0..3 {
                let (s, c) = (b as f32 / 3.0 * PI + 0.3).sin_cos();
                self.bar([x - 0.61 * c, y + 0.208, -0.61 * s], [x + 0.61 * c, y + 0.208, 0.61 * s], Vec3::Y, [0.010, 0.010]);
            }
            for z in [-1.0, 1.0] {
                self.louvre([x - w * 0.5 + 0.14, x + w * 0.5 - 0.14], [0.36, 0.82], z * d * 0.5, z);
            }
        }
        // Its pipes go down into the roof at one end.
        for (z, r) in [(-0.25, 0.05), (0.0, 0.035)] {
            let end = long * 0.5;
            self.pipe(&[[end - 0.05, 0.5, z], [end + 0.22, 0.5, z], [end + 0.22, -0.05, z]], r, TRIM);
        }
    }

    /// Water on four legs: a drum with its hoops, a shallow lid, a ladder, a pipe down.
    fn tank(&mut self) {
        let (r, low, high) = (1.12, 1.05, 2.35);
        for (x, z) in [(-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72)] {
            self.block([x, 0.0, z], [0.12, low, 0.12], TRIM, false);
            self.block([x, 0.0, z], [0.30, 0.04, 0.30], TRIM, false);
        }
        for (a, b) in [([-0.72, -0.72], [0.72, -0.72]), ([0.72, -0.72], [0.72, 0.72]), ([0.72, 0.72], [-0.72, 0.72]), ([-0.72, 0.72], [-0.72, -0.72])] {
            let side = if a[0] == b[0] { self.x } else { self.z };
            self.bar([a[0], 0.12, a[1]], [b[0], low - 0.12, b[1]], side, [0.012, 0.028]);
            self.bar([b[0], 0.12, b[1]], [a[0], low - 0.12, a[1]], side, [0.012, 0.028]);
            self.beam([a[0], low - 0.06, a[1]], [b[0], low - 0.06, b[1]], [0.05, 0.06], TRIM);
        }
        self.turned([0.0, low, 0.0], Vec3::Y, &[(0.0, 0.0), (r + 0.04, 0.0), (r + 0.04, 0.07), (r, 0.07), (r, high), (r + 0.05, high), (r + 0.05, high + 0.05), (r * 0.55, high + 0.24), (0.22, high + 0.29), (0.22, high + 0.38), (0.0, high + 0.40)], 28, MACHINE);
        for y in [0.55, 1.15, 1.75] {
            self.turned([0.0, low + y, 0.0], Vec3::Y, &[(r, 0.0), (r + 0.025, 0.01), (r + 0.025, 0.06), (r, 0.07)], 28, TRIM);
        }
        for x in [-0.20, 0.20] {
            self.bar([x, 0.02, r + 0.20], [x, low + high + 0.10, r + 0.20], self.x, [0.012, 0.028]);
            for y in [low + 0.3, low + high - 0.2] {
                self.bar([x, y, r - 0.05], [x, y, r + 0.20], self.x, [0.008, 0.024]);
            }
        }
        for k in 1..=10 {
            let y = (low + high) * k as f32 / 10.0;
            self.bar([-0.20, y, r + 0.20], [0.20, y, r + 0.20], self.z, [0.012, 0.012]);
        }
        self.pipe(&[[0.4, low + 0.02, -0.2], [0.4, 0.34, -0.2], [r + 0.15, 0.34, -0.2], [r + 0.15, -0.05, -0.2]], 0.055, TRIM);
    }

    /// Light for the floor below: a curb, two slopes of glass between bars.
    fn skylight(&mut self) {
        let (w, d, low, high) = (1.15, 0.72, 0.36, 0.74);
        self.block([0.0, 0.0, 0.0], [2.0 * w + 0.14, 0.10, 2.0 * d + 0.14], TRIM, false);
        self.block([0.0, 0.0, 0.0], [2.0 * w, low, 2.0 * d], self.body, false);
        self.block([0.0, low - 0.04, 0.0], [2.0 * w + 0.10, 0.07, 2.0 * d + 0.10], TRIM, true);
        let y = low + 0.03;
        let (a, e) = (w - 0.04, d - 0.04);
        for z in [1.0, -1.0] {
            self.sheet(&[[-a * z, y, e * z], [a * z, y, e * z], [(a - 0.45) * z, high, 0.0], [-(a - 0.45) * z, high, 0.0]], GLASS);
            self.sheet(&[[a * z, y, e * z], [a * z, y, -e * z], [(a - 0.45) * z, high, 0.0]], GLASS);
            for k in 0..5 {
                let x = (a - 0.45) * (k as f32 / 2.0 - 1.0);
                self.bar([x, y, e * z], [x, high + 0.01, 0.0], self.x, [0.020, 0.024]);
            }
            for q in [1.0, -1.0] {
                self.bar([a * z, y, e * q], [(a - 0.45) * z, high + 0.01, 0.0], self.x, [0.024, 0.024]);
            }
        }
        self.bar([-(a - 0.45), high + 0.015, 0.0], [a - 0.45, high + 0.015, 0.0], self.z, [0.040, 0.024]);
    }

    /// Cabinets in a row on a frame, their cables in a tube.
    fn cabinets(&mut self) {
        self.block([0.0, 0.0, 0.0], [2.5, 0.10, 0.56], TRIM, false);
        for k in 0..3 {
            let x = (k as f32 - 1.0) * 0.82;
            let h = [1.55, 1.30, 1.55][k];
            self.block([x, 0.10, 0.0], [0.78, h, 0.46], MACHINE, false);
            self.block([x, 0.10 + h, 0.02], [0.82, 0.05, 0.54], TRIM, true);
            // (Two leaves, a grille at the foot, a handle.)
            for side in [-0.19, 0.19] {
                self.block([x + side, 0.46, 0.225], [0.35, h - 0.46, 0.04], MACHINE, true);
            }
            for j in 0..3 {
                self.bar([x - 0.30, 0.22 + 0.07 * j as f32, 0.24], [x + 0.30, 0.22 + 0.07 * j as f32, 0.24], Vec3::Y, [0.020, 0.012]);
            }
            self.bar([x + 0.05, 0.86, 0.262], [x + 0.05, 1.06, 0.262], self.x, [0.012, 0.016]);
        }
        self.pipe(&[[1.38, -0.05, 0.0], [1.38, 0.75, 0.0], [1.15, 0.75, 0.0]], 0.04, TRIM);
    }

    /// A mast: its foot, three stays, short arms near the top, a dish.
    fn mast(&mut self) {
        self.block([0.0, 0.0, 0.0], [0.70, 0.12, 0.70], self.body, false);
        self.turned([0.0, 0.12, 0.0], Vec3::Y, &[(0.16, 0.0), (0.16, 0.04), (0.07, 0.04), (0.06, 1.6)], 12, TRIM);
        self.bar([0.0, 1.6, 0.0], [0.0, 5.8, 0.0], self.x, [0.036, 0.036]);
        for k in 0..3 {
            let (s, c) = (k as f32 / 3.0 * TAU + 0.5).sin_cos();
            self.bar([0.62 * c, 0.02, 0.62 * s], [0.03 * c, 2.1, 0.03 * s], Vec3::Y.cross(self.z * s + self.x * c), [0.020, 0.020]);
        }
        for (y, half) in [(5.5, 0.30), (5.1, 0.38), (4.7, 0.46), (4.3, 0.54)] {
            self.bar([-half, y, 0.0], [half, y, 0.0], Vec3::Y, [0.012, 0.012]);
        }
        self.block([0.0, 1.0, 0.13], [0.28, 0.40, 0.16], MACHINE, true);
        let look = (self.z * 0.85 + Vec3::Y * 0.5).normalize();
        self.turned([0.0, 2.6, 0.10], look, &[(0.0, 0.0), (0.24, 0.05), (0.42, 0.16), (0.44, 0.17), (0.41, 0.175), (0.24, 0.075), (0.0, 0.03)], 20, MACHINE);
        let tip = look * 0.42;
        let at = [0.0, 2.6 + tip.y, 0.10 + tip.dot(self.z)];
        self.bar([0.0, 2.62, 0.13], at, self.x, [0.012, 0.012]);
        self.block([at[0], at[1] - 0.04, at[2]], [0.08, 0.08, 0.08], TRIM, true);
    }

    /// A table and its two seats.
    fn table(&mut self, style: Style) {
        let top = if matches!(style, Style::Racks | Style::Yards | Style::Steel) { TRIM } else { STONE };
        self.block([0.0, 0.70, 0.0], [1.9, 0.07, 0.80], top, true);
        for x in [-0.62, 0.62] {
            self.block([x, 0.0, 0.0], [0.10, 0.71, 0.52], TRIM, false);
            self.block([x, 0.0, 0.0], [0.16, 0.03, 0.66], TRIM, false);
        }
        for z in [-0.72, 0.72] {
            self.block([0.0, 0.40, z], [1.8, 0.06, 0.34], top, true);
            for x in [-0.66, 0.66] {
                self.block([x, 0.0, z], [0.08, 0.41, 0.26], TRIM, false);
            }
        }
    }

    /// A seat: a thick slab on two feet, or boards on a frame with a back.
    fn seat(&mut self, style: Style) {
        if matches!(style, Style::Cleft | Style::Carried | Style::Shells) {
            self.block([0.0, 0.34, 0.0], [2.3, 0.13, 0.56], STONE, true);
            for x in [-0.72, 0.72] {
                self.block([x, 0.0, 0.0], [0.26, 0.35, 0.42], self.body, false);
            }
            return;
        }
        for x in [-0.85, 0.85] {
            self.block([x, 0.0, 0.0], [0.07, 0.42, 0.50], TRIM, false);
            self.bar([x, 0.40, -0.24], [x, 0.90, -0.34], self.x, [0.035, 0.024]);
        }
        for k in 0..4 {
            self.block([0.0, 0.42, -0.18 + 0.13 * k as f32], [2.2, 0.04, 0.11], MACHINE, true);
        }
        for (y, z) in [(0.60, -0.255), (0.76, -0.285)] {
            self.bar([-1.1, y, z], [1.1, y, z], Vec3::Y, [0.060, 0.016]);
        }
    }
}

/// Where thin things are (their middles do not show from above): ladders, rails, pipes, by the metre.
struct Thin(std::collections::HashSet<(i32, i32, i32)>);

impl Thin {
    fn new(m: &CityMesh, unit: Vec3) -> Thin {
        // (Along each bar too: a rail has corners only at its ends.)
        let mut all = std::collections::HashSet::new();
        for t in m.i.chunks_exact(3).filter(|t| m.v[t[0] as usize].part[0] > 99.5) {
            let p = [0, 1, 2].map(|k| Vec3::from(m.v[t[k] as usize].pos) * unit);
            let (a, b) = if p[0].distance_squared(p[1]) > p[1].distance_squared(p[2]) { (p[0], p[1]) } else { (p[1], p[2]) };
            let n = (a.distance(b) * 1.5).ceil().max(1.0);
            all.extend((0..=n as usize).map(|k| Self::cell(a.lerp(b, k as f32 / n))));
        }
        Thin(all)
    }
    fn cell(p: Vec3) -> (i32, i32, i32) {
        ((p.x * 1.4).floor() as i32, (p.y * 0.7).floor() as i32, (p.z * 1.4).floor() as i32)
    }
    fn there(&self, p: Vec3, high: f32) -> bool {
        (0..=(high / 1.4) as usize).any(|k| self.0.contains(&Self::cell(p + Vec3::Y * (0.15 + 1.4 * k as f32))))
    }
}

/// The upright faces of a box of machines: a base, corners, then louvres and panels by turns.
fn cased(s: &mut Smith, shape: &Shape, tris: &[usize]) {
    // By plane: which way it looks, how far out it is; then its corners along it and up.
    let mut faces: std::collections::BTreeMap<(i32, i32, i32), (Vec3, f32, Vec2, Vec2, f32)> = Default::default();
    for &k in tris {
        let t = &shape.tris[k];
        if t.n.y.abs() > 0.02 {
            continue;
        }
        let n = vec3(t.n.x, 0.0, t.n.z).normalize();
        let x = Vec3::Y.cross(n);
        let out = n.dot(t.p[0]);
        let f = faces.entry(((n.x * 50.0).round() as i32, (n.z * 50.0).round() as i32, (out * 20.0).round() as i32)).or_insert((n, out, Vec2::MAX, Vec2::MIN, 0.0));
        for p in t.p {
            let q = vec2(p.dot(x), p.y);
            (f.2, f.3) = (f.2.min(q), f.3.max(q));
        }
        f.4 += 0.5 * (t.p[1] - t.p[0]).cross(t.p[2] - t.p[0]).length();
    }
    for (n, out, lo, hi, area) in faces.into_values() {
        let size = hi - lo;
        if size.x < 0.55 || size.y < 0.55 || size.x > 7.5 || size.y > 5.0 || area < 0.95 * size.x * size.y {
            continue;
        }
        let x = Vec3::Y.cross(n);
        let mut b = Bench { s: &mut *s, at: x * ((lo.x + hi.x) * 0.5) + n * out + Vec3::Y * lo.y, x, z: n, body: TRIM };
        // (Seen from outside only.)
        let (w, h) = (size.x * 0.5, size.y);
        b.bar([-w, 0.09, 0.02], [w, 0.09, 0.02], Vec3::Y, [0.09, 0.036]);
        b.bar([-w, h - 0.05, 0.016], [w, h - 0.05, 0.016], Vec3::Y, [0.05, 0.030]);
        let bays = (size.x / 1.15).round().max(1.0) as usize;
        let wide = size.x / bays as f32;
        for k in 0..=bays {
            let x = -w + wide * k as f32 + if k == 0 { 0.036 } else if k == bays { -0.036 } else { 0.0 };
            b.bar([x, 0.18, 0.012], [x, h - 0.10, 0.012], b.x, [0.034, 0.024]);
        }
        let turn = (dice(b.at, 1) * 2.0) as usize;
        for k in 0..bays {
            let (l, r) = (-w + wide * k as f32 + 0.13, -w + wide * (k + 1) as f32 - 0.13);
            if (k + turn) % 2 == 0 && size.y > 0.7 {
                // (Long ones breathe in their upper part alone.)
                b.louvre([l, r], [(h - 1.15).max(0.30), h - 0.22], 0.0, 1.0);
            } else {
                let c = (l + r) * 0.5;
                b.block([c, 0.28, 0.004], [r - l, h - 0.48, 0.05], MACHINE, true);
                b.bar([r - 0.09, h * 0.42, 0.06], [r - 0.09, h * 0.42 + 0.22, 0.06], b.x, [0.012, 0.016]);
                for y in [0.40, h - 0.36] {
                    b.bar([l + 0.02, y, 0.036], [l + 0.02, y + 0.11, 0.036], b.x, [0.020, 0.020]);
                }
            }
        }
    }
}

/// Furnishes the roofs of a building; says what stands where, and which way its front looks.
pub(super) fn fit(m: &mut CityMesh, kind: CityForm, style: Style) -> Vec<(Thing, Vec3, Vec3)> {
    let size = natural(kind);
    let unit = vec3(size[0], size[1], size[0]);
    let s = Shape::new(m, size);
    let thin = Thin::new(m, unit);
    let boxes: Vec<_> = super::greens::lumps(m, &s, |_| false)
        .into_iter()
        .filter(|l| {
            let d = l.hi - l.lo;
            let matter = m.v[m.i[3 * l.tris[0]] as usize].part[0];
            l.tris.len() < 90 && (matter == MACHINE || matter == MACHINE + 0.25) && d.x.max(d.z) < 9.0 && d.x.min(d.z) > 0.5 && (0.6..5.0).contains(&d.y) && l.lo.y > 3.0
        })
        .collect();
    let ([free, feet], roofs) = sides(m, &s);
    let bare = m.i.len() / 3;
    let mut smith = Smith { m, size: unit, sky: 1.0, bare };
    for l in &boxes {
        if smith.spent() > BOXES {
            break;
        }
        smith.sky = 0.85;
        cased(&mut smith, &s, &l.tris);
    }

    // The sides of the roofs: at the foot of a wall, then along an edge where the roof is wide enough to pass on both sides.
    let walls = sorted(lines(&feet, false)).into_iter().map(|l| (l, true));
    let edges = sorted(lines(&free, false)).into_iter().map(|l| (l, false));
    let (walls, edges): (Vec<_>, Vec<_>) = (walls.collect(), edges.collect());
    let mut all: Vec<&(Line, bool)> = Vec::new();
    for k in 0..walls.len().max(edges.len()) {
        all.extend(walls.get(k));
        all.extend(edges.get(k));
    }
    let things = chosen(style, kind);
    let mut taken: Vec<(Vec3, f32)> = Vec::new();
    let mut set = Vec::new();
    let mut on: Vec<usize> = vec![0; roofs.len()];
    let mut turn = (dice(unit, kind as u32) * things.len() as f32) as usize;
    for (l, wall) in all {
        if smith.spent() > THINGS - 900 {
            break;
        }
        let roof = &roofs[l.roof as usize];
        let (a, b) = (l.p[0], l.p[1]);
        let long = a.distance(b);
        if long < 5.0 || roof.area < 45.0 || roof.wide < if *wall { 4.5 } else { 11.0 } || on[l.roof as usize] > (roof.area / 220.0) as usize {
            continue;
        }
        let (way, n) = ((b - a).normalize(), -outward(a, b));
        // One sort of thing along it: the first there is room for.
        for j in 0..things.len() {
            let what = things[(turn + j) % things.len()];
            let [w, d, h, every] = what.room();
            let deep = if *wall { OFF + d * 0.5 } else { WALK + d * 0.5 };
            // (Never past the middle of a roof, nor in the way on a narrow one.)
            if long < w + 2.0 || roof.wide < deep + d * 0.5 + if *wall { 2.0 } else { 5.0 } {
                continue;
            }
            let clear = |c: Vec3| {
                let (nx, nz) = ((w / 0.7).ceil() as i32, ((d + 1.0) / 0.7).ceil() as i32);
                taken.iter().all(|t| t.0.distance(c) > t.1 + w * 0.5 + 1.2)
                    && (0..=nx).all(|i| (0..=nz).all(|k| {
                        let p = c + way * ((i as f32 / nx as f32 - 0.5) * (w + 0.3)) + n * ((k as f32 / nz as f32 - 0.5) * (d + 0.3) + 0.35 * k as f32 / nz as f32);
                        s.free(p, h + 0.2) && !thin.there(p, h)
                    }))
            };
            let many = (((long - 2.0 - w) / every).floor() as usize + 1).min(what.most());
            let spots = |many: usize| (0..many).map(|k| (a + b) * 0.5 + n * deep + way * ((k as f32 - (many as f32 - 1.0) * 0.5) * every)).collect::<Vec<_>>();
            let mut good: Vec<Vec3> = spots(many).into_iter().filter(|c| clear(*c)).collect();
            if good.is_empty() {
                // (Something in the middle: towards one end or the other.)
                good = [0.25, 0.75].map(|t| a.lerp(b, t) + n * deep).into_iter().filter(|c| c.distance(a.lerp(b, 0.5)) + w * 0.5 < long * 0.5 + deep - 1.0 && clear(*c)).take(1).collect();
            }
            if good.is_empty() {
                continue;
            }
            smith.sky = l.sky;
            for c in good {
                if smith.spent() > THINGS - 900 {
                    break;
                }
                let body = if l.matter < 33.0 { l.matter } else { STONE };
                Bench { s: &mut smith, at: c, x: way, z: n, body }.make(what, style, |k| dice(a + b, k));
                taken.push((c, w * 0.5));
                set.push((what, c, n));
            }
            on[l.roof as usize] += 1;
            turn += j + 1;
            break;
        }
    }

    // Slabs to walk on along the edges, inside the rail; plates where all is metal.
    let plates = matches!(style, Style::Racks | Style::Yards | Style::Steel);
    for (l, _) in &edges {
        let roof = &roofs[l.roof as usize];
        let (a, b) = (l.p[0], l.p[1]);
        let long = a.distance(b);
        if long < 8.0 || roof.wide < 8.0 || roof.area < 90.0 {
            continue;
        }
        let (way, n) = ((b - a).normalize(), -outward(a, b));
        let every = if plates { 1.5 } else { 1.0 };
        let many = ((long - 3.0) / every).floor() as usize;
        smith.sky = l.sky;
        for k in 0..many {
            if smith.spent() + 10 > MOST {
                return set;
            }
            let c = (a + b) * 0.5 + way * ((k as f32 - (many as f32 - 1.0) * 0.5) * every) + n * 1.35;
            let half = every * 0.5;
            if [-half, half].iter().all(|x| [-0.45, 0.45].iter().all(|z| s.free(c + way * *x + n * *z, 1.0) && !thin.there(c + way * *x + n * *z, 0.4))) {
                let mut b = Bench { s: &mut smith, at: c, x: way, z: n, body: STONE };
                b.block([0.0, 0.0, 0.0], [every - 0.08, if plates { 0.055 } else { 0.045 }, 0.85], if plates { TRIM } else { PAVING }, false);
            }
        }
    }
    set
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora::Vertex;
    use crate::flora_city::{CITY_FORMS, is_built, meshes};
    use crate::town::dress;

    /// Within its budget, its normals sound and on the side its faces turn, in its box; and most roofs have something.
    #[test]
    fn furnished() {
        for style in Style::ALL {
            let (mut most, mut bytes, mut some, mut of, mut took) = (0, 0, 0, 0, 0.0);
            for kind in CITY_FORMS.into_iter().filter(|k| dress::takes(*k) && is_built(*k as usize, style)) {
                let [mut m, ..] = meshes(kind, style);
                dress::dress(&mut m, kind, style);
                let (v, i) = (m.v.len(), m.i.len());
                let now = std::time::Instant::now();
                fit(&mut m, kind, style);
                took += now.elapsed().as_secs_f32();
                let [large, tall] = natural(kind);
                let more = (m.i.len() - i) / 3;
                (most, bytes, some, of) = (more.max(most), bytes + (m.v.len() - v) * size_of::<Vertex>() + more * 12, some + (more > 800) as usize, of + 1);
                assert!(more <= 12_000, "{style:?} {kind:?}: {more} triangles more");
                assert!(m.i[i..].iter().all(|k| (v..m.v.len()).contains(&(*k as usize))));
                for q in &m.v[v..] {
                    assert!((Vec3::from(q.normal).length() - 1.0).abs() < 1e-3, "{style:?} {kind:?}: normal {:?}", q.normal);
                    let out = [(q.pos[0].abs() - 0.5) * large, (q.pos[2].abs() - 0.5) * large, (q.pos[1] - 1.0) * tall - 6.0];
                    assert!(q.uv.iter().all(|x| x.is_finite()) && out.iter().all(|o| *o < 0.6), "{style:?} {kind:?}: out of its box by {out:?}");
                }
                // (Thin ones have their corners on their middle line.)
                for t in m.i[i..].chunks_exact(3).filter(|t| m.v[t[0] as usize].part[0] > 199.5) {
                    let p = [0, 1, 2].map(|k| Vec3::from(m.v[t[k] as usize].pos) * vec3(large, tall, large));
                    let n = (p[1] - p[0]).cross(p[2] - p[0]);
                    assert!(n.length() < 1e-3 || n.normalize().dot(Vec3::from(m.v[t[0] as usize].normal)) > 0.3, "{style:?} {kind:?}: a face turned the wrong way, {p:?} {:?}", m.v[t[0] as usize].normal);
                }
            }
            println!("{style:?}: {} MB, {most} at most, {some} of {of} furnished, {took:.2} s in all", bytes >> 20);
            assert!(some > 40);
        }
    }

    /// Where to go and see each sort of thing, by style: places for --lieu or for a picture of the ground.
    #[test]
    fn where_to_look() {
        use crate::town::plan::{Temper, near, plan};
        use crate::town::walls::House;
        use glam::DVec3;
        use planetgen_core::Preset;
        for (code, la, lo) in [("ECT-00000001", 23.3593f64, 176.9924f64), ("ECM-00000001", 18.8921, 163.6141), ("ECN-00000001", 24.7233, 175.0184), ("ECI-00000001", 24.4139, 176.2957), ("ECV-00000001", 24.5394, 175.7347), ("ECF-00000003", 40.2948, -58.8823), ("ECA-00000001", 24.7233, 175.0184)] {
            let p = Preset::from_code(code).unwrap();
            let (radius, t, style) = (crate::ground::radius(&p), Temper::of(&p), Style::of(&p));
            let (la, lo) = (la.to_radians(), lo.to_radians());
            let here = DVec3::new(la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos());
            let q = plan(&t, radius, near(&t, radius, here, 9_000.0)[0].1);
            let (mut told, mut looked) = (Vec::new(), std::collections::HashSet::new());
            for h in House::round(&q, here, radius, 3000.0) {
                let kind = CITY_FORMS[h.kind as usize];
                if !dress::takes(kind) || h.kind as usize == CityForm::Starport as usize || !looked.insert(h.kind) {
                    continue;
                }
                let [mut m, ..] = meshes(kind, style);
                let s = Shape::new(&m, natural(kind));
                dress::dress(&mut m, kind, style);
                for (what, at, z) in fit(&mut m, kind, style) {
                    let eye = at + z * 6.5 + z.cross(Vec3::Y) * 3.5;
                    if told.contains(&what) || !s.free(eye, 30.0) || !s.free(at, 30.0) || at.y < 45.0 || at.y > 330.0 || !crate::flora_city::is_block(h.kind as usize) {
                        continue;
                    }
                    told.push(what);
                    let (x, w) = (h.way, h.way.cross(h.dir));
                    // (No two lots are as wide nor as high.)
                    let k = 2.0 * h.half as f64 / natural(kind)[0] as f64 / radius;
                    let y = at.y as f64 * h.tall / natural(kind)[1] as f64 - 90.0;
                    let d = (h.dir + (x * eye.x as f64 + w * eye.z as f64) * k).normalize();
                    let look = x * (at - eye).x as f64 + w * (at - eye).z as f64;
                    let east = DVec3::Y.cross(d).normalize();
                    println!("{what:?} {kind:?} {y:.2} m over the deck: {code}@{:.6},{:.6},{:.1},{:.0}", d.y.asin().to_degrees(), d.x.atan2(d.z).to_degrees(), (y + 8.0).max(1.8), look.dot(east).atan2(look.dot(d.cross(east))).to_degrees().rem_euclid(360.0));
                }
            }
        }
    }
}
