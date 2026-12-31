//! What dresses the fronts of the shops. Wherever a window of a shop is found in a mesh (a stall: `STALL` in
//! recettes_neon.py) it is measured for the shader that shows the room behind it (ground_city_shops.wgsl); where one can
//! walk up to it, dice set out what a street of shops is made of: names, awnings, cables, machines, crates, tables.
//! Nothing goes where something is already, before the door, nor over the void.
//!
//! These wares have matters of their own, 44 and on. `part[1]` holds five numbers: the light (6 bits), the trade that
//! wants the thing (0: any, else its number + 1; the vertex shader drops it before another; 6 bits), the shop (6 bits,
//! `key`: the trade is drawn from it and from the house), its colour or its picture (6 bits). Their uv are metres, or 0
//! to 1 on a picture, 64 to the unit whatever the size of the house.

use glam::{Affine3A, Vec2, Vec3, vec2, vec3};

use super::dress::{Cut, Shape, Smith};
use crate::flora::Vertex;
use crate::flora_city::{CityForm, CityMesh, Make, Style, is_ware, natural};

/// Measures to the unit of uv.
const UNIT: f32 = 64.0;
/// The first of their matters.
const WARES: f32 = 44.0;
/// Longest front of one shop, metres (as in the shader).
const FRONT: f32 = 8.0;
/// Triangles added to a building at most; to one shop.
const MOST: usize = 26_000;
/// The same for the shops of the slab, few of which are near at a time.
const MOST_WARE: usize = 90_000;
const EACH: usize = 3_400;

/// What things are made of.
/// (All of them as the shader knows them, used or not.)
#[allow(dead_code)]
#[derive(Clone, Copy)]
#[repr(u8)]
enum Of {
    Paint,
    Stripes,
    Cloth,
    Card,
    Wood,
    Crate,
    Name,
    Small,
    Shutter,
    Fan,
    Bulb,
    Neon,
    Goods,
    Rubber,
    Chrome,
    Matte,
    Tile,
}
use Of::*;

const BLACK: u32 = 0;
const CREAM: u32 = 1;
const GREY: u32 = 2;
const RED: u32 = 3;
const GREEN: u32 = 4;
const YELLOW: u32 = 6;
const ORANGE: u32 = 7;
const BROWN: u32 = 10;
const BEIGE: u32 = 11;
const BUN: u32 = 12;
const LETTUCE: u32 = 13;
const MEAT: u32 = 14;
const CHEESE: u32 = 15;
const STEEL: u32 = 18;
const ALU: u32 = 19;
const OWN: u32 = 24;

/// Trades some things are for (etals.py), one more than their number.
/// Whose walls are shelves.
const SHELVED: [u32; 6] = [1, 3, 6, 12, 15, 16];
const GROCER: u32 = 1;
const BURGERS: u32 = 2;
const BARBER: u32 = 13;
const RECORDS: u32 = 15;
const COFFEE: u32 = 17;
const ROASTER: u32 = 19;
const ICES: u32 = 20;

/// A window: its corners and where they are on it (metres along and up), the frame it lies in.
struct Stall {
    corners: Vec<(u32, Vec2)>,
    /// Its lower left corner, seen from the street.
    at: Vec3,
    along: Vec3,
    out: Vec3,
    size: Vec2,
    which: u32,
    /// How far under it one stands before it.
    floor: Option<f32>,
}

/// Its size in metres: the houses of the town on a floor have their own.
fn box_of(form: CityForm, style: Style) -> [f32; 2] {
    (style == Style::Steel(Make::Floored)).then(|| super::plan::floored::sized(form as usize)).flatten().unwrap_or_else(|| natural(form))
}

fn stalls(m: &CityMesh, s: &Shape, form: CityForm, style: Style) -> Vec<Stall> {
    let [large, tall] = box_of(form, style);
    let code = |v: u32| {
        let part = m.v[v as usize].part;
        (part[0] == 42.0).then(|| (part[1] * 85.0).round() as u32).filter(|c| c / 17 == 4 && (style == Style::Racks || c % 17 < 8)).map(|c| c % 17)
    };
    let mut groups: Vec<(u32, Vec<[u32; 3]>)> = Vec::new();
    for t in m.i.chunks_exact(3) {
        let Some(which) = code(t[0]) else { continue };
        // (All those it shares a corner with become one.)
        let (mut own, rest): (Vec<_>, Vec<_>) = std::mem::take(&mut groups).into_iter().partition(|g| g.0 == which && g.1.iter().flatten().any(|v| t.contains(v)));
        groups = rest;
        let mut one = vec![[t[0], t[1], t[2]]];
        own.drain(..).for_each(|g| one.extend(g.1));
        groups.push((which, one));
    }
    let at = |v: u32| Vec3::from(m.v[v as usize].pos) * vec3(large, tall, large);
    let uv = |v: u32| Vec2::from(m.v[v as usize].uv);
    groups
        .into_iter()
        .filter_map(|(which, faces)| {
            let ways = faces.iter().filter_map(|t| {
                let (d, e, a, b) = (at(t[1]) - at(t[0]), at(t[2]) - at(t[0]), uv(t[1]) - uv(t[0]), uv(t[2]) - uv(t[0]));
                let area = a.perp_dot(b);
                (area.abs() > 1e-12).then(|| (d.cross(e).length(), (d * b.y - e * a.y) / area, (e * a.x - d * b.x) / area))
            });
            let (_, u, v) = ways.max_by(|a, b| a.0.total_cmp(&b.0))?;
            let mut corners: Vec<u32> = faces.iter().flatten().copied().collect();
            corners.sort_unstable();
            corners.dedup();
            let (low, high) = corners.iter().fold((Vec2::MAX, Vec2::MIN), |(l, h), &c| (l.min(uv(c)), h.max(uv(c))));
            let scale = vec2(u.length(), v.length());
            let first = corners[0];
            let foot = at(first) + u * (low.x - uv(first).x) + v * (low.y - uv(first).y);
            let (along, out) = (u.normalize(), Vec3::from(m.v[first as usize].normal));
            let size = (high - low) * scale;
            // (Only upright ones have a street before them.)
            let upright = out.y.abs() < 0.05 && v.normalize().y > 0.99;
            let floor = upright.then(|| {
                let under = |x: f32, z: f32| {
                    let p = foot + along * (size.x * x) + out * z;
                    s.levels(p).filter(|y| (-0.12..1.7).contains(&(foot.y - y))).fold(f32::MIN, f32::max)
                };
                // (Not the top of its sill: what lies lowest of three.)
                let y = [0.25, 0.5, 0.75].map(|x| under(x, 0.62).max(under(x, 0.80))).into_iter().fold(f32::MAX, f32::min);
                (y > f32::MIN).then_some(foot.y - y)
            });
            // (Beyond its own pavement a ware stands on the slab of the city, at its foot.)
            let floor = floor.flatten().or((upright && is_ware(form as usize) && (-0.12..1.7).contains(&foot.y)).then_some(foot.y));
            Some(Stall { corners: corners.iter().map(|&c| (c, (uv(c) - low) * scale)).collect(), at: foot, along, out, size, which, floor })
        })
        .collect()
}

/// Takes the old signs of invented letters off the wares, with their boards and the arms that hold them.
fn unboard(m: &mut CityMesh, form: CityForm) {
    let [large, tall] = natural(form);
    let at = |m: &CityMesh, v: u32| Vec3::from(m.v[v as usize].pos) * vec3(large, tall, large);
    let lettered = |v: u32| m.v[v as usize].part[0] == 42.0 && (m.v[v as usize].part[1] * 85.0).round() as u32 / 17 == 1;
    let quads: Vec<[Vec3; 5]> = m
        .i
        .chunks_exact(3)
        .filter(|q| q.iter().all(|v| lettered(*v)))
        .map(|q| {
            let p: Vec<Vec3> = q.iter().map(|v| at(m, *v)).collect();
            let n = (p[1] - p[0]).cross(p[2] - p[0]).normalize();
            let side = if n.y.abs() > 0.9 { Vec3::X } else { Vec3::Y.cross(n).normalize() };
            let up = n.cross(side);
            let to = |p: Vec3| vec3(p.dot(side), p.dot(up), p.dot(n));
            [side, up, n, p.iter().fold(Vec3::MAX, |a, p| a.min(to(*p))), p.iter().fold(Vec3::MIN, |a, p| a.max(to(*p)))]
        })
        .collect();
    let gone = |t: &[u32]| {
        quads.iter().any(|[side, up, n, low, high]| {
            let p = [0, 1, 2].map(|k| at(m, t[k])).map(|p| vec3(p.dot(*side), p.dot(*up), p.dot(*n)));
            let (a, b) = (p[0].min(p[1]).min(p[2]), p[0].max(p[1]).max(p[2]));
            // (An arm: flat, from the board to the wall.)
            let reach = if b.y - a.y < 0.06 && high.x - low.x < 0.6 { 0.55 } else { 0.03 };
            let more = vec3(reach, 0.03, 0.16);
            a.cmpge(*low - more).all() && b.cmple(*high + more).all()
        })
    };
    if !quads.is_empty() {
        let left = m.i.chunks_exact(3).filter(|t| !gone(t)).flatten().copied().collect();
        m.i = left;
    }
}

/// Tells the shader how high the storeys of each window are and how high over its floor each point is: u goes on from 256
/// times (their height - 2.4 m) / 0.2 m.
fn measured(m: &mut CityMesh, all: &[Stall]) {
    for s in all {
        let foot = s.floor.unwrap_or(0.0).clamp(0.0, 1.7);
        let foot = if foot < 0.5 { 0.0 } else { foot };
        let storey = (s.size.y / (s.size.y / 3.0).floor().max(1.0)).max(if foot > 0.0 { 3.2 } else { 0.0 });
        let k = ((storey - 2.4) / 0.2).round().clamp(0.0, 15.0);
        for (c, p) in &s.corners {
            m.v[*c as usize].uv = [(p.x + 256.0 * k) / UNIT, (p.y + foot) / UNIT];
        }
    }
}

/// The windows of all the meshes of a building measured, those of the nearest dressed.
pub fn fit(forms: &mut [CityMesh; 3], form: CityForm, style: Style) {
    if !matches!(style, Style::Racks | Style::Panes | Style::Steel(_)) {
        return;
    }
    let mut near: Vec<(Vec3, Vec3, Option<f32>)> = Vec::new();
    for (lod, m) in forms.iter_mut().enumerate() {
        if is_ware(form as usize) {
            unboard(m, form);
        }
        if !m.v.iter().any(|v| v.part[0] == 42.0) {
            continue;
        }
        let s = Shape::new(m, box_of(form, style));
        let mut all = stalls(m, &s, form, style);
        // (The coarser meshes leave out the ground: what the nearest one says holds for them.)
        let middle = |a: &Stall| a.at + a.along * (a.size.x * 0.5) + Vec3::Y * (a.size.y * 0.5);
        if lod == 0 {
            near = all.iter().map(|a| (middle(a), a.out, a.floor)).collect();
        } else {
            for a in &mut all {
                let (p, out) = (middle(a), a.out);
                let same = near.iter().filter(|n| n.1.dot(out) > 0.9 && (n.0.y - p.y).abs() < 1.2 && n.0.distance(p) < 4.0);
                a.floor = same.min_by(|a, b| a.0.distance(p).total_cmp(&b.0.distance(p))).and_then(|n| n.2);
            }
        }
        // Where nobody can stand before it, up a tower, it is no shop but a hall. (In the canyon of the racks all are.)
        if style != Style::Racks {
            for a in all.iter().filter(|a| a.floor.is_none()) {
                a.corners.iter().for_each(|(c, _)| m.v[*c as usize].part[1] = (4 * 17 + 8 + (a.which & 3)) as f32 / 85.0);
            }
            all.retain(|a| a.floor.is_some());
        }
        measured(m, &all);
        if lod == 0 {
            dress(m, &s, &all, form, style);
        }
    }
}

/// The dice of a shop.
struct Dice(u32);
impl Dice {
    fn next(&mut self) -> u32 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 17;
        self.0 ^= self.0 << 5;
        self.0
    }
    fn f(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * (self.next() >> 8) as f32 / 16_777_216.0
    }
    fn one(&mut self, chance: f32) -> bool {
        self.f(0.0, 1.0) < chance
    }
    fn of<T: Copy>(&mut self, all: &[T]) -> T {
        all[self.next() as usize % all.len()]
    }
}

/// How far along a way the mesh is first met, whichever side it shows.
fn hit(s: &Shape, from: Vec3, way: Vec3, far: f32) -> Option<f32> {
    let mut cells: Vec<usize> = (0..=far.ceil() as usize * 2).map(|k| from + way * (far * k as f32 / (far.ceil() * 2.0))).map(|p| s.cell(p.z) * s.side + s.cell(p.x)).collect();
    cells.sort_unstable();
    cells.dedup();
    let mut near = far;
    for &k in cells.iter().flat_map(|&c| &s.cells[c]) {
        let t = &s.tris[k as usize];
        let down = t.n.dot(way);
        if down.abs() < 1e-4 {
            continue;
        }
        let d = t.n.dot(t.p[0] - from) / down;
        let q = from + way * d;
        if d > 0.0 && d < near && (0..3).all(|k| (t.p[(k + 1) % 3] - t.p[k]).cross(q - t.p[k]).dot(t.n) >= -1e-4) {
            near = d;
        }
    }
    (near < far).then_some(near)
}

/// A box before a front: along it, up from its floor, out of it.
#[derive(Clone, Copy)]
struct Room {
    x: [f32; 2],
    y: [f32; 2],
    z: [f32; 2],
}

const fn room(x0: f32, x1: f32, y0: f32, y1: f32, z0: f32, z1: f32) -> Room {
    Room { x: [x0, x1], y: [y0, y1], z: [z0, z1] }
}

struct Shop<'a, 'b> {
    smith: Smith<'a>,
    s: &'b Shape,
    d: Dice,
    /// From the measures of the front to those of the house.
    front: Affine3A,
    /// Where one is at work: turned, set aside.
    here: Affine3A,
    w: f32,
    /// Its top, over the floor.
    h: f32,
    /// What is for those who pass goes no higher: the top, or a bar across a great window.
    brow: f32,
    key: u32,
    need: u32,
    /// Boxes of the house that are full.
    taken: &'b mut Vec<[Vec3; 2]>,
    /// Where the machines are that sell cans.
    vendors: &'b mut Vec<Vec3>,
    /// (On the slab one walks beyond what the mesh has of its own.)
    ware: bool,
    /// What its walls were dressed with: the rest comes over it.
    clad: Vec<Room>,
}

impl Shop<'_, '_> {
    // ---- What is free

    fn at(&self, x: f32, y: f32, z: f32) -> Vec3 {
        self.front.transform_point3(vec3(x, y, z))
    }

    fn bounds(&self, r: Room) -> [Vec3; 2] {
        let mut b = [Vec3::MAX, Vec3::MIN];
        for x in r.x {
            for y in r.y {
                for z in r.z {
                    let p = self.at(x, y, z);
                    b = [b[0].min(p), b[1].max(p)];
                }
            }
        }
        b
    }

    /// How far out of the front the first thing is that one meets, coming to it from so far. (The pillars of the
    /// pavement stand further out than the wall is looked for.)
    fn first(&self, x: f32, y: f32, far: f32) -> f32 {
        let way = -self.front.transform_vector3(Vec3::Z);
        let bare = hit(self.s, self.at(x, y, far), way, far + 0.9).map_or(-9.0, |d| far - d);
        let within = |r: [f32; 2], v: f32| r[0] <= v && v <= r[1];
        self.clad.iter().filter(|c| within(c.x, x) && within(c.y, y) && bare > c.z[0] - 0.05).fold(bare, |r, c| r.max(c.z[1]))
    }

    fn relief(&self, x: f32, y: f32) -> f32 {
        self.first(x, y, 1.10)
    }

    /// The least and the most of it over a rectangle.
    fn reliefs(&self, x: [f32; 2], y: [f32; 2]) -> [f32; 2] {
        self.firsts(x, y, 1.10)
    }

    fn firsts(&self, x: [f32; 2], y: [f32; 2], far: f32) -> [f32; 2] {
        let steps = |r: [f32; 2]| {
            let n = ((r[1] - r[0]) / 0.21).ceil().clamp(2.0, 44.0);
            (0..=n as usize).map(move |k| r[0] + 0.02 + (r[1] - r[0] - 0.04) * k as f32 / n)
        };
        let mut o = [f32::MAX, f32::MIN];
        for a in steps(x) {
            for b in steps(y) {
                let r = self.first(a, b, far);
                o = [o[0].min(r), o[1].max(r)];
            }
        }
        o
    }

    fn clear(&self, r: Room) -> bool {
        let b = self.bounds(r);
        self.taken.iter().all(|t| (b[0] + 0.01).cmpge(t[1]).any() || (b[1] - 0.01).cmple(t[0]).any()) && self.firsts(r.x, r.y, r.z[1] + 0.03)[1] <= r.z[0] + 0.02
    }

    fn take(&mut self, r: Room) -> bool {
        let free = self.clear(r);
        if free {
            self.taken.push(self.bounds(r));
        }
        free
    }

    /// A place on the wall for something that goes `out` of it: how far out the wall is there.
    fn on_wall(&mut self, x: [f32; 2], y: [f32; 2], out: f32) -> Option<f32> {
        let [least, most] = self.reliefs(x, y);
        (least > most - 0.12 && most > -0.4 && most < 0.75).then_some(most).filter(|z| self.take(room(x[0], x[1], y[0], y[1], *z, z + out)))
    }

    /// The same for a wide board, that may pass before uprights: how far out these are, and the wall behind them.
    fn over_wall(&mut self, x: [f32; 2], y: [f32; 2], out: f32) -> Option<[f32; 2]> {
        // (Panes and walls may lie deep behind uprights: then it hangs from these, if there is one in each half of it. A lone
        // pillar of the pavement is none.)
        let half = (x[1] - x[0]) * 0.5;
        let reach = [0.0, 1.0].map(|k| self.firsts([x[0] + half * k, x[0] + half * (k + 1.0)], y, 2.6)[1]);
        let most = reach.into_iter().fold(f32::MIN, f32::max);
        if (-0.4..2.2).contains(&most) && reach.iter().all(|r| most - r < 0.06) {
            let free = self.take(room(x[0], x[1], y[0], y[1], most, most + out));
            if free {
                // (Nor anything behind it.)
                let behind = self.bounds(room(x[0], x[1], y[0], y[1], most - 0.9, most));
                self.taken.push(behind);
            }
            return free.then_some([most, most - 0.10]);
        }
        let [least, most] = self.reliefs(x, y);
        (least > most - 0.36 && most > -0.4 && most < 0.75).then_some([most, least]).filter(|_| self.take(room(x[0], x[1], y[0], y[1], most, most + out)))
    }

    /// The floor there, the same all over: how high over that of the shop.
    fn ground(&self, x: [f32; 2], z: [f32; 2]) -> Option<f32> {
        let level = |x: f32, z: f32| {
            let p = self.at(x, 0.0, z);
            let y = self.s.levels(p).map(|y| y - p.y).filter(|y| (-0.70..0.12).contains(y)).fold(f32::MIN, f32::max);
            if y == f32::MIN && self.ware && (-0.70..0.12).contains(&-p.y) { -p.y } else { y }
        };
        let y = level(x[0], z[0]);
        let mid = [(x[0] + x[1]) * 0.5, (z[0] + z[1]) * 0.5];
        (y > f32::MIN && [(x[1], z[0]), (x[0], z[1]), (x[1], z[1]), (mid[0], mid[1])].iter().all(|q| (level(q.0, q.1) - y).abs() < 0.02)).then_some(y)
    }

    /// A place to stand on.
    fn stand(&mut self, x: [f32; 2], z: [f32; 2], high: f32) -> Option<f32> {
        let down = |x: f32, z: f32, y: f32| hit(self.s, self.at(x, y + high, z), -Vec3::Y, high).is_none_or(|d| high - d < 0.05);
        // (Nor in the middle of something solid, a counter say.)
        self.ground(x, z).filter(|&y| x.iter().chain(&[(x[0] + x[1]) * 0.5]).all(|&x| z.iter().all(|&z| down(x, z, y)))).filter(|y| self.take(room(x[0], x[1], y + 0.03, y + high, z[0], z[1])))
    }

    /// The first of some tries, over the front, for something so wide and so deep.
    fn somewhere(&mut self, wide: f32, z: [f32; 2], high: f32) -> Option<Vec3> {
        for _ in 0..10 {
            let (x, z0) = (self.d.f(-1.2, self.w + 1.2 - wide), self.d.f(z[0], z[1]));
            if let Some(y) = self.stand([x, x + wide], [z0, z0 + wide], high) {
                return Some(vec3(x + wide * 0.5, y, z0 + wide * 0.5));
            }
        }
        None
    }

    fn spent(&self) -> usize {
        self.smith.spent()
    }

    // ---- What things are made with

    /// Works at a place, turned about the upright, then leaning back.
    fn set(&mut self, at: Vec3, turn: f32, lean: f32) {
        self.here = self.front * Affine3A::from_translation(at) * Affine3A::from_rotation_y(turn) * Affine3A::from_rotation_x(lean);
    }

    fn corner(&mut self, p: Vec3, n: Vec3, uv: Vec2, of: Of, tint: u32) -> u32 {
        let pos = self.here.transform_point3(p) / self.smith.size;
        let normal = self.here.transform_vector3(n).normalize();
        let load = (self.smith.sky * 63.0).round() as u32 + 64 * self.need + 4096 * self.key + 262_144 * tint;
        self.smith.m.v.push(Vertex { pos: pos.to_array(), normal: normal.to_array(), part: [WARES + of as u8 as f32, load as f32], uv: (uv / UNIT).to_array() });
        self.smith.m.v.len() as u32 - 1
    }

    fn quad(&mut self, p: [Vec3; 4], uv: [Vec2; 4], of: Of, tint: u32) {
        let n = (p[1] - p[0]).cross(p[3] - p[0]).normalize();
        let k = [0, 1, 2, 3].map(|k| self.corner(p[k], n, uv[k], of, tint));
        self.smith.m.i.extend([k[0], k[1], k[2], k[0], k[2], k[3]]);
    }

    /// An upright picture that looks out: its lower left corner, how wide and high.
    fn picture(&mut self, x: f32, y: f32, z: f32, w: f32, h: f32, of: Of, tint: u32) {
        let p = [vec3(x, y, z), vec3(x + w, y, z), vec3(x + w, y + h, z), vec3(x, y + h, z)];
        self.quad(p, [Vec2::ZERO, Vec2::X, Vec2::ONE, Vec2::Y], of, tint);
    }

    /// A box, `sides`: those one sees: +x, -x, +y, -y, +z, -z as bits.
    fn slab(&mut self, r: Room, of: Of, tint: u32, sides: u32) {
        let ([a, b], [c, d], [e, f]) = (r.x, r.y, r.z);
        let (w, h, l) = (b - a, d - c, f - e);
        let faces = [
            ([vec3(b, c, f), vec3(b, c, e), vec3(b, d, e), vec3(b, d, f)], [l, h]),
            ([vec3(a, c, e), vec3(a, c, f), vec3(a, d, f), vec3(a, d, e)], [l, h]),
            ([vec3(a, d, f), vec3(b, d, f), vec3(b, d, e), vec3(a, d, e)], [w, l]),
            ([vec3(a, c, e), vec3(b, c, e), vec3(b, c, f), vec3(a, c, f)], [w, l]),
            ([vec3(a, c, f), vec3(b, c, f), vec3(b, d, f), vec3(a, d, f)], [w, h]),
            ([vec3(b, c, e), vec3(a, c, e), vec3(a, d, e), vec3(b, d, e)], [w, h]),
        ];
        for (k, (p, [u, v])) in faces.into_iter().enumerate() {
            if sides >> k & 1 == 1 {
                self.quad(p, [Vec2::ZERO, vec2(u, 0.0), vec2(u, v), vec2(0.0, v)], of, tint);
            }
        }
    }

    /// Something turned round the upright: radius and height from the foot up. Closed at its
    /// top; what is seen from below starts from a point.
    fn turned(&mut self, at: Vec3, profile: &[(f32, f32)], n: u32, of: Of, tint: u32) {
        self.shell(at, profile, n, of, tint);
        let (r, y) = profile[profile.len() - 1];
        if r > 0.005 {
            let first = self.smith.m.v.len() as u32;
            for j in 0..n {
                let (s, c) = (j as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                self.corner(at + vec3(s * r, y, c * r), Vec3::Y, vec2(s, c) * r, of, tint);
            }
            self.smith.m.i.extend((1..n - 1).flat_map(|k| [first, first + k, first + k + 1]));
        }
    }

    /// The same, open.
    fn shell(&mut self, at: Vec3, profile: &[(f32, f32)], n: u32, of: Of, tint: u32) {
        let first = self.smith.m.v.len() as u32;
        let mut long = 0.0;
        for (k, &(r, y)) in profile.iter().enumerate() {
            let (a, b) = (profile[k.saturating_sub(1)], profile[(k + 1).min(profile.len() - 1)]);
            let lean = vec2(b.1 - a.1, a.0 - b.0).normalize_or(Vec2::X);
            if k > 0 {
                long += vec2(r - a.0, y - a.1).length();
            }
            for j in 0..=n {
                let (s, c) = (j as f32 / n as f32 * std::f32::consts::TAU).sin_cos();
                self.corner(at + vec3(s * r, y, c * r), vec3(s * lean.x, lean.y, c * lean.x), vec2(j as f32 / n as f32 * r * std::f32::consts::TAU, long), of, tint);
            }
        }
        for k in 0..profile.len() as u32 - 1 {
            for j in 0..n {
                let i = first + k * (n + 1) + j;
                self.smith.m.i.extend([i, i + 1, i + n + 2, i, i + n + 2, i + n + 1]);
            }
        }
    }

    /// A round bar.
    fn bar(&mut self, a: Vec3, b: Vec3, r: f32, n: u32, of: Of, tint: u32) {
        let was = self.here;
        self.here = was * Affine3A::from_rotation_translation(glam::Quat::from_rotation_arc(Vec3::Y, (b - a).normalize()), a);
        self.turned(Vec3::ZERO, &[(r, 0.0), (r, a.distance(b))], n, of, tint);
        self.here = was;
    }

    /// What is thin: it goes away with the distance.
    fn wire(&mut self, path: &[Vec3], r: f32) {
        // (Always of the house: the vertex shader has no room to drop it.)
        for w in path.windows(2).filter(|w| w[0].distance(w[1]) > 1e-3) {
            let (a, b) = (self.here.transform_point3(w[0]), self.here.transform_point3(w[1]));
            let way = b - a;
            let side = if way.x.abs() + way.z.abs() < 0.2 * way.length() { Vec3::X } else { Vec3::Y };
            self.smith.rod(a, b, side, [r; 2], if r > 0.011 { Cut::Round } else { Cut::Flat });
        }
    }

    fn hangs(&mut self, a: Vec3, b: Vec3, sag: f32, n: usize, r: f32) -> Vec<Vec3> {
        let p: Vec<Vec3> = (0..=n).map(|k| k as f32 / n as f32).map(|t| a.lerp(b, t) - Vec3::Y * (4.0 * sag * t * (1.0 - t))).collect();
        self.wire(&p, r);
        p
    }

    /// How high the roof over a point is, if there is one not far.
    fn cover(&self, x: f32, y: f32, z: f32) -> Option<f32> {
        hit(self.s, self.at(x, y, z), Vec3::Y, 1.6).map(|d| y + d)
    }

    // ---- On the wall and over the window

    /// The name of the shop: on the wall over the window, under lamps on arms; or hung from the canopy.
    fn name(&mut self, canopy: bool) {
        let (great, top) = (self.h > 4.7, self.h - 0.2);
        let w = if great { (self.w * 0.9).clamp(1.6, 7.0) } else { (self.w * self.d.f(0.60, 0.80)).clamp(1.6, 5.4) };
        let (h, x) = (w / 8.0, (self.w - w) * 0.5);
        let tint = self.d.next() & 1;
        let lay = |o: &mut Self, y: f32, z: f32, back: f32| {
            let both = back == 0.0;
            o.set(vec3(x, y, z), 0.0, 0.0);
            o.slab(room(-0.05, w + 0.05, -0.05, h + 0.05, back, 0.13), Paint, OWN, if both { 0b111111 } else { 0b11111 });
            o.picture(0.0, 0.0, 0.134, w, h, Name, tint);
            if both {
                o.set(vec3(x + w, y, z), std::f32::consts::PI, 0.0);
                o.picture(0.0, 0.0, 0.004, w, h, Name, tint);
            }
        };
        // On the edge of a canopy, where it is low or as the dice say.
        if canopy && !great && (self.h < 3.6 || self.d.one(0.3)) {
            // (Its lip: what comes out furthest, from the lowest point of it.)
            let far = |y: f32| {
                let e = [0.1, 0.35, 0.65, 0.9].map(|t| self.first(x + w * t, y, 2.6));
                let z = e.into_iter().fold(f32::MIN, f32::max);
                if e.iter().all(|e| z - e < 0.1) { z } else { f32::MIN }
            };
            let lip = (0..18).map(|k| self.h - 0.1 + 0.05 * k as f32).map(|y| (y, far(y))).fold((0.0, 0.0), |a, b| if b.1 > a.1 + 0.03 { b } else { a });
            let (y, z) = lip;
            // (A deep canopy has its lip further out: that was its underside.)
            let open = self.cover(x + w * 0.5, y - 0.05, z + 0.12).is_none();
            if open && (0.75..2.4).contains(&z) && self.take(room(x - 0.05, x + w + 0.05, y + 0.12, y + h + 0.05, z, z + 0.14)) {
                lay(self, y, z, 0.0);
                self.set(Vec3::ZERO, 0.0, 0.0);
                for q in [x + 0.25, x + w - 0.25] {
                    self.bar(vec3(q, y + h * 0.85, z + 0.01), vec3(q, y + 0.12, z - 0.55), 0.018, 6, Paint, BLACK);
                }
                return;
            }
        }
        if canopy {
            for z in [1.15, 0.95, 0.75] {
                let y = self.h - h - 0.22;
                let Some(top) = self.cover(x + 0.3, y + h, z + 0.06).filter(|t| t - y - h < 1.0) else { continue };
                if y > 2.05 && self.take(room(x - 0.05, x + w + 0.05, y - 0.05, y + h + 0.05, z, z + 0.14)) {
                    lay(self, y, z, 0.0);
                    self.set(Vec3::ZERO, 0.0, 0.0);
                    for q in [x + 0.3, x + w - 0.3] {
                        self.bar(vec3(q, y + h + 0.04, z + 0.06), vec3(q, top + 0.03, z + 0.06), 0.012, 6, Paint, BLACK);
                    }
                    return;
                }
            }
        }
        // (Before the upper half of a great window, else over it.)
        let inside = [self.h * 0.62, self.h * 0.52, self.h * 0.70].into_iter().filter(|y| great && y + h < top);
        for y in inside.chain([self.h + 0.18, self.h + 0.45, self.h + 0.80, self.h + 1.25]) {
            if let Some([z, wall]) = self.over_wall([x - 0.05, x + w + 0.05], [y - 0.05, y + h + 0.05], 0.14) {
                lay(self, y, z, (wall - z).min(-0.001));
                self.set(Vec3::ZERO, 0.0, 0.0);
                let n = (w / 1.3).round().max(2.0) as usize;
                for k in 0..n {
                    let q = x + w * (k as f32 + 0.5) / n as f32;
                    let z = self.reliefs([q - 0.03, q + 0.03], [y + h + 0.08, y + h + 0.16])[1];
                    if !(-0.4..0.75).contains(&z) {
                        continue;
                    }
                    if !self.take(room(q - 0.10, q + 0.10, y + h + 0.06, y + h + 0.42, z, z + 0.62)) {
                        continue;
                    }
                    let t = y + h;
                    self.set(vec3(q, t, z), 0.0, 0.0);
                    self.wire(&[vec3(0.0, 0.12, 0.0), vec3(0.0, 0.34, 0.12), vec3(0.0, 0.38, 0.34), vec3(0.0, 0.30, 0.46)], 0.012);
                    self.turned(vec3(0.0, 0.18, 0.47), &[(0.03, 0.02), (0.095, 0.0), (0.085, 0.03), (0.035, 0.10), (0.025, 0.15)], 12, Paint, OWN);
                    self.turned(vec3(0.0, 0.165, 0.47), &[(0.004, 0.0), (0.035, 0.015), (0.03, 0.05)], 8, Bulb, 0);
                }
                return;
            }
        }
    }

    /// The front itself, in place of bare concrete: painted joinery, tiles, slats or plates, below the panes, on the piers beside them and
    /// over them, wherever the wall is flat there.
    fn facade(&mut self) {
        #[derive(Clone, Copy, PartialEq)]
        enum Kind { Joinery, Tiles, Slats, Plates }
        let Some(kind) = self.d.of(&[None, Some(Kind::Joinery), Some(Kind::Joinery), Some(Kind::Tiles), Some(Kind::Slats), Some(Kind::Plates), None]) else { return };
        let tint = if self.d.one(0.7) { OWN } else { self.d.of(&[GREEN, 5, 8, 9, CREAM, BLACK, RED, 21]) };
        let trim = if self.d.one(0.5) { tint } else { self.d.of(&[CREAM, BLACK, 25]) };
        let flat = |o: &Self, x: [f32; 2], y: [f32; 2]| { let [a, b] = o.firsts(x, y, 2.0); (b - a < 0.02 && (-0.3..1.6).contains(&b)).then_some(b) };
        // One piece of it, `x` wide from the wall out.
        let piece = |o: &mut Self, x: [f32; 2], y: [f32; 2], z: f32| {
            let (w, h) = (x[1] - x[0], y[1] - y[0]);
            o.set(vec3(x[0], y[0], z), 0.0, 0.0);
            let deep = match kind {
                Kind::Joinery => {
                    // (A frame, a field sunk in it, a raised panel in the field.)
                    let e = 0.085f32.min(w * 0.22).min(h * 0.22);
                    for q in [room(0.0, e, 0.0, h, 0.0, 0.045), room(w - e, w, 0.0, h, 0.0, 0.045), room(e, w - e, 0.0, e, 0.0, 0.045), room(e, w - e, h - e, h, 0.0, 0.045)] {
                        o.slab(q, Paint, tint, 0b11111);
                    }
                    o.picture(e, e, 0.012, w - 2.0 * e, h - 2.0 * e, Paint, tint);
                    if w > 0.32 && h > 0.32 {
                        o.slab(room(e * 1.7, w - e * 1.7, e * 1.7, h - e * 1.7, 0.012, 0.030), Paint, tint, 0b11111);
                    }
                    0.045
                }
                Kind::Tiles => {
                    o.slab(room(0.0, w, 0.0, h, 0.0, 0.022), Tile, tint, 0b11111);
                    0.022
                }
                Kind::Slats => {
                    o.picture(0.0, 0.0, 0.008, w, h, Paint, BLACK);
                    let n = (h / 0.11).round().max(1.0) as usize;
                    for k in 0..n {
                        let a = h * k as f32 / n as f32;
                        o.slab(room(0.0, w, a + 0.007, a + h / n as f32 - 0.007, 0.008, 0.036), Wood, BROWN, 0b11111);
                    }
                    0.036
                }
                Kind::Plates => {
                    o.slab(room(0.004, w - 0.004, 0.004, h - 0.004, 0.0, 0.026), Paint, tint, 0b11111);
                    for (a, b) in [(0.05, 0.05), (w - 0.05, 0.05), (0.05, h - 0.05), (w - 0.05, h - 0.05)] {
                        o.slab(room(a - 0.012, a + 0.012, b - 0.012, b + 0.012, 0.026, 0.034), Chrome, 0, 0b11111);
                    }
                    0.026
                }
            };
            o.clad.push(Room { x, y, z: [z, z + deep] });
            deep
        };
        // Under the panes.
        let n = (self.w / 0.95).round().max(1.0) as usize;
        for k in 0..n {
            let x = [k as f32, k as f32 + 1.0].map(|t| self.w * t / n as f32);
            let top = (3..17).map(|j| j as f32 * 0.06).take_while(|y| flat(self, x, [0.06, *y]).is_some_and(|z| z > 0.05)).last();
            if let Some((top, z)) = top.filter(|t| *t > 0.2).and_then(|t| flat(self, x, [0.06, t]).map(|z| (t, z))) {
                piece(self, [x[0] + 0.004, x[1] - 0.004], [0.05, top], z);
            }
        }
        // The piers: as high as the wall is flat, a foot and a head to each.
        for side in [-1.0f32, 1.0] {
            let mut x = if side < 0.0 { -0.06 } else { self.w + 0.06 };
            for _ in 0..4 {
                let wide = 0.46;
                let q = if side < 0.0 { [x - wide, x] } else { [x, x + wide] };
                let top = [self.brow + 0.05, 2.9, 2.5].into_iter().find_map(|t| flat(self, q, [0.06, t]).map(|z| (t, z)));
                if let Some((top, z)) = top {
                    let deep = [0.05, 0.62, top].windows(2).map(|y| piece(self, q, [y[0], y[1]], z)).fold(0.0, f32::max);
                    if kind == Kind::Joinery {
                        self.set(vec3(q[0], 0.0, z + deep), 0.0, 0.0);
                        self.slab(room(-0.015, wide + 0.015, 0.05, 0.20, 0.0, 0.03), Paint, trim, 0b11111);
                        self.slab(room(-0.02, wide + 0.02, top - 0.10, top, 0.0, 0.05), Paint, trim, 0b11111);
                        self.slab(room(0.0, wide, top - 0.17, top - 0.10, 0.0, 0.025), Paint, trim, 0b11111);
                        self.clad.push(room(q[0], q[1], top - 0.17, top, z, z + deep + 0.05));
                    }
                }
                x += side * (wide + 0.012);
            }
        }
        // Over them: boards and a cornice.
        let y = [self.h + 0.03, self.h + 0.55];
        let n = (self.w / 1.2).round().max(1.0) as usize;
        for k in 0..n {
            let x = [k as f32, k as f32 + 1.0].map(|t| self.w * t / n as f32);
            if let Some(z) = flat(self, x, y).filter(|z| *z < 0.6 && self.h < 4.7) {
                let deep = piece(self, x, y, z);
                self.set(vec3(x[0], y[1], z), 0.0, 0.0);
                for (a, b, out) in [(0.0, 0.05, 0.04), (0.05, 0.09, 0.08), (0.09, 0.12, 0.13)] {
                    self.slab(room(0.0, x[1] - x[0], a, b, 0.0, deep + out), if kind == Kind::Slats { Wood } else { Paint }, trim, 0b11111);
                }
                self.clad.push(room(x[0], x[1], y[1], y[1] + 0.12, z, z + deep + 0.13));
            }
        }
    }

    /// Striped cloth on ribs, its hem in scallops.
    fn awning(&mut self) {
        let (x0, x1) = (0.05, self.w - 0.05);
        let top = if self.brow < self.h { 3.05 } else { self.h + 0.06 };
        let great = self.h > 4.7;
        let [_, z] = self.firsts([x0, x1], [top - 0.05, top + 0.05], if great { 2.6 } else { 1.10 });
        let (reach, drop) = (self.d.f(0.95, 1.30), self.d.f(0.40, 0.60));
        let low = top - drop - 0.22;
        if !(-0.4..if great { 1.6 } else { 0.6 }).contains(&z) || low < 2.02 || !self.take(room(x0, x1, low, top + 0.05, z.max(0.44), z + reach)) {
            return;
        }
        let n = ((x1 - x0) / 1.15).round().max(2.0) as usize;
        let cloth = if self.d.one(0.7) { (Stripes, OWN) } else { (Cloth, OWN) };
        self.set(Vec3::ZERO, 0.0, 0.0);
        self.slab(room(x0, x1, top - 0.02, top + 0.08, z, z + 0.12), Paint, BLACK, 0b11111);
        let q = |x: f32, t: f32, sag: f32| vec3(x, top - drop * t - sag * (std::f32::consts::PI * t).sin(), z + 0.10 + (reach - 0.10) * t);
        for k in 0..n {
            let (a, b) = (x0 + (x1 - x0) * k as f32 / n as f32, x0 + (x1 - x0) * (k + 1) as f32 / n as f32);
            // (Between two ribs the cloth hangs a little.)
            let xs = [a, a + (b - a) * 0.33, a + (b - a) * 0.67, b];
            let sag = [0.0, 0.035, 0.035, 0.0];
            for j in 0..3 {
                for i in 0..3 {
                    let (t0, t1) = (i as f32 / 3.0, (i + 1) as f32 / 3.0);
                    let p = [q(xs[j], t1, sag[j]), q(xs[j + 1], t1, sag[j + 1]), q(xs[j + 1], t0, sag[j + 1]), q(xs[j], t0, sag[j])];
                    let uv = [vec2(xs[j], t1), vec2(xs[j + 1], t1), vec2(xs[j + 1], t0), vec2(xs[j], t0)];
                    self.quad(p, uv, cloth.0, cloth.1);
                }
                // (Its underside goes straight from the wall to the hem.)
                let p = [q(xs[j + 1], 1.0, sag[j + 1]), q(xs[j], 1.0, sag[j]), q(xs[j], 0.0, sag[j]), q(xs[j + 1], 0.0, sag[j + 1])].map(|p| p - Vec3::Y * 0.045);
                self.quad(p, [vec2(xs[j + 1], 1.0), vec2(xs[j], 1.0), vec2(xs[j], 0.0), vec2(xs[j + 1], 0.0)], cloth.0, cloth.1);
            }
            // The hem: three tongues a bay.
            let front = z + reach;
            for j in 0..3 {
                let (c, d) = (a + (b - a) * j as f32 / 3.0, a + (b - a) * (j + 1) as f32 / 3.0);
                for (side, dz) in [(1.0, 0.0), (-1.0, -0.006)] {
                    let normal = Vec3::Z * side;
                    let y = top - drop;
                    let hub = self.corner(vec3((c + d) * 0.5, y - 0.08, front + dz), normal, vec2((c + d) * 0.5, 0.08), cloth.0, cloth.1);
                    let rim: Vec<u32> = (0..=8)
                        .map(|k| {
                            let t = k as f32 / 6.0 * std::f32::consts::PI;
                            let p = match k {
                                7 => vec2(c, y),
                                8 => vec2(d, y),
                                _ => vec2((c + d) * 0.5 + (d - c) * 0.5 * t.cos(), y - 0.10 - 0.11 * t.sin()),
                            };
                            self.corner(vec3(p.x, p.y, front + dz), normal, vec2(p.x, y - p.y), cloth.0, cloth.1)
                        })
                        .collect();
                    for k in 0..8 {
                        let (e, f) = (rim[k], rim[k + 1]);
                        self.smith.m.i.extend(if side > 0.0 { [hub, f, e] } else { [hub, e, f] });
                    }
                    let (e, f) = (rim[8], rim[0]);
                    self.smith.m.i.extend(if side > 0.0 { [hub, f, e] } else { [hub, e, f] });
                }
            }
        }
        self.bar(vec3(x0, top - drop, z + reach - 0.012), vec3(x1, top - drop, z + reach - 0.012), 0.017, 8, Chrome, ALU);
        for x in [x0 + 0.02, x1 - 0.02] {
            self.bar(vec3(x, top - drop, z + reach - 0.02), vec3(x, top - drop - 0.02, z + 0.02), 0.014, 8, Chrome, ALU);
        }
    }

    /// The sign of the trade held out on an iron arm, seen from both ends of the street.
    fn flag(&mut self, x: f32) {
        let e = self.d.f(0.56, 0.74);
        for y in [2.45, self.brow + 0.25, self.brow + 0.8] {
            let z = self.relief(x, y + e + 0.10);
            if !(-0.4..0.7).contains(&z) || !self.take(room(x - 0.06, x + 0.06, y - 0.03, y + e + 0.16, z.max(self.relief(x, y + 0.3)), z + e + 0.30)) {
                continue;
            }
            self.set(vec3(x, y, z), 0.0, 0.0);
            self.slab(room(-0.035, 0.035, 0.0, e, 0.20, 0.20 + e), Paint, BLACK, 0b111111);
            let (a, b) = (0.22, 0.18 + e);
            let f = |s: f32, y: f32, z: f32| vec3(s * 0.037, y, z);
            self.quad([f(1.0, 0.02, b), f(1.0, 0.02, a), f(1.0, e - 0.02, a), f(1.0, e - 0.02, b)], [Vec2::ZERO, Vec2::X, Vec2::ONE, Vec2::Y], Small, 0);
            self.quad([f(-1.0, 0.02, a), f(-1.0, 0.02, b), f(-1.0, e - 0.02, b), f(-1.0, e - 0.02, a)], [Vec2::ZERO, Vec2::X, Vec2::ONE, Vec2::Y], Small, 0);
            self.bar(vec3(0.0, e + 0.09, 0.0), vec3(0.0, e + 0.09, e + 0.27), 0.014, 8, Paint, BLACK);
            self.slab(room(-0.03, 0.03, e - 0.18, e + 0.15, 0.0, 0.015), Paint, BLACK, 0b11111);
            for q in [0.28, 0.12 + e] {
                self.wire(&[vec3(0.0, e, q), vec3(0.0, e + 0.09, q)], 0.008);
            }
            // (A scroll under the arm.)
            let curl: Vec<Vec3> = (0..=5).map(|k| k as f32 / 5.0 * 1.57).map(|t| vec3(0.0, e - 0.12 + 0.20 * t.sin(), 0.01 + 0.17 * (1.0 - t.cos()))).collect();
            self.wire(&curl, 0.008);
            return;
        }
    }

    /// Bills as large as a door in the upper half of a great window.
    fn great_bills(&mut self) {
        for _ in 0..3 {
            let e = self.d.f(1.0, 1.9);
            let (x, y) = (self.d.f(0.1, self.w - e - 0.1), self.d.f(3.2, (self.h - e - 0.1).max(3.21)));
            if y + e > self.h {
                continue;
            }
            if let Some([z, wall]) = self.over_wall([x, x + e], [y, y + e], 0.12) {
                let tint = if self.d.one(0.3) { 0 } else { 25 + self.d.next() % 7 };
                self.set(vec3(x, y, z), 0.0, 0.0);
                self.slab(room(0.0, e, 0.0, e, wall - z, 0.10), Paint, BLACK, 0b11111);
                self.picture(0.04, 0.04, 0.104, e - 0.08, e - 0.08, Small, tint);
            }
        }
    }

    /// Lit boxes one over the other on the wall.
    fn boxes(&mut self, x: f32) {
        let (w, n) = (self.d.f(0.42, 0.62), 2 + self.d.next() as usize % 2);
        let mut y = self.d.of(&[1.05, 2.2, self.brow + 0.2]);
        for _ in 0..n {
            let h = w * self.d.f(0.96, 1.04);
            if let Some(z) = self.on_wall([x, x + w], [y, y + h], 0.17) {
                let tint = if self.d.one(0.3) { 0 } else { 25 + self.d.next() % 7 };
                self.set(vec3(x, y, z), 0.0, 0.0);
                self.slab(room(0.0, w, 0.0, h, 0.0, 0.15), Paint, BLACK, 0b11111);
                self.picture(0.02, 0.02, 0.153, w - 0.04, h - 0.04, Small, tint);
            }
            y += h + 0.05;
        }
    }

    /// Signs hung across the pavement, one behind the other, for those who walk along it.
    fn drops(&mut self) {
        let (n, e) = (2 + self.d.next() % 3, self.d.f(0.40, 0.58));
        let from = self.d.f(0.2, 0.9);
        for k in 0..n {
            let x = from + (self.w - 1.2) * k as f32 / n as f32;
            let z = self.d.f(0.45, 0.70);
            let y = self.h - e - self.d.f(0.10, 0.30);
            let Some(top) = self.cover(x, y + e, z + e * 0.5).filter(|t| t - y - e < 0.9) else { continue };
            if y < 2.1 || !self.take(room(x - 0.05, x + 0.05, y, y + e, z, z + e)) {
                continue;
            }
            let tint = if self.d.one(0.4) { 0 } else { 25 + self.d.next() % 7 };
            for (turn, dz) in [(1.0f32, e), (-1.0, 0.0)] {
                self.set(vec3(x, y, z + dz), turn * std::f32::consts::FRAC_PI_2, 0.0);
                self.picture(0.02, 0.02, 0.043, e - 0.04, e - 0.04, Small, tint);
            }
            self.set(vec3(x, y, z), 0.0, 0.0);
            self.slab(room(-0.04, 0.04, 0.0, e, 0.0, e), Paint, if tint == 0 { OWN } else { BLACK }, 0b111111);
            for q in [0.06, e - 0.06] {
                self.slab(room(-0.006, 0.006, e, top - y + 0.04, q - 0.006, q + 0.006), Paint, BLACK, 0b110011);
            }
        }
    }

    /// Tubes of light along the head of the window and down its sides.
    fn neon(&mut self) {
        let (tint, y) = (self.d.next() % 6, self.h - self.d.f(0.08, 0.14));
        let x = [0.08, self.w - 0.08];
        let z = self.reliefs(x, [y - 0.03, y + 0.03])[1].max(0.0) + 0.02;
        if z > 0.5 {
            return;
        }
        self.set(Vec3::ZERO, 0.0, 0.0);
        for k in 0..1 + self.d.next() % 2 {
            let (y, t) = (y - 0.09 * k as f32, if k == 0 { tint } else { 1 });
            if self.take(room(x[0], x[1], y - 0.015, y + 0.015, z, z + 0.04)) {
                self.slab(room(x[0], x[1], y - 0.012, y + 0.012, z + 0.01, z + 0.034), Neon, t, 0b111111);
                let n = (self.w / 1.2) as usize;
                for j in 0..=n {
                    let q = x[0] + 0.05 + (x[1] - x[0] - 0.12) * j as f32 / n as f32;
                    self.slab(room(q, q + 0.02, y - 0.02, y + 0.02, z - 0.15, z + 0.012), Paint, BLACK, 0b1111);
                }
            }
        }
        for q in x {
            let z = self.reliefs([q - 0.02, q + 0.02], [0.9, y - 0.2])[1] + 0.01;
            if (0.0..0.5).contains(&z) && self.take(room(q - 0.02, q + 0.02, 0.9, y - 0.12, z, z + 0.04)) {
                self.slab(room(q - 0.012, q + 0.012, 0.9, y - 0.12, z, z + 0.03), Neon, tint, 0b11111);
            }
        }
    }

    /// Shelves put out on the pavement, full of what the shop sells: a picture where its own walls are shelves, else boxes.
    fn rack(&mut self) {
        let (w, h, d) = (self.d.f(0.8, 1.3), self.d.f(1.25, 1.75), 0.34);
        for _ in 0..5 {
            let x = self.d.f(0.0, self.w - w);
            let z = self.reliefs([x, x + w], [0.1, h])[1].max(0.0) + 0.03;
            let Some(y) = self.stand([x, x + w], [z, z + d], h) else { continue };
            self.set(vec3(x, y, z), 0.0, 0.0);
            let of = self.d.of(&[(Wood, BROWN), (Paint, BLACK), (Paint, STEEL), (Paint, OWN)]);
            for (a, b) in [(0.0, 0.035), (w - 0.035, w)] {
                self.slab(room(a, b, 0.0, h, 0.0, d), of.0, of.1, 0b110111);
            }
            self.slab(room(0.035, w - 0.035, 0.0, h - 0.03, 0.0, 0.03), of.0, of.1, 0b110000);
            self.slab(room(-0.02, w + 0.02, h, h + 0.035, -0.01, d + 0.03), of.0, of.1, 0b111111);
            let n = (h / 0.42) as usize;
            let (u, step) = (self.d.f(0.0, 4.0 - w), (h - 0.10) / n as f32);
            for k in 0..n {
                let y = 0.10 + step * k as f32;
                self.slab(room(0.035, w - 0.035, y - 0.03, y, 0.03, d), of.0, of.1, 0b11100);
                // (What stands on it: the front of the goods, then their tops.)
                let (a, b, c, g) = (0.035, w - 0.035, d - 0.05, y + step * 0.74);
                let v = (k % 4) as f32 * 0.8;
                for need in SHELVED {
                    self.need = need;
                    self.quad([vec3(a, y, c), vec3(b, y, c), vec3(b, g, c), vec3(a, g, c)], [vec2(u, v), vec2(u + w, v), vec2(u + w, v + step * 0.74), vec2(u, v + step * 0.74)], Goods, 0);
                    self.quad([vec3(a, g, c), vec3(b, g, c), vec3(b, g, 0.03), vec3(a, g, 0.03)], [vec2(u, v + 0.10), vec2(u + w, v + 0.10), vec2(u + w, v + 0.13), vec2(u, v + 0.13)], Goods, 0);
                }
                self.need = 0;
                // (Within that picture, thus unseen where there is one.)
                let mut x = a + 0.01;
                while x < b - 0.10 {
                    let wide = self.d.f(0.12, 0.34).min(b - 0.01 - x);
                    let (of, tint) = self.d.of(&[(Card, BEIGE), (Card, BEIGE), (Paint, OWN), (Crate, RED), (Crate, 5), (Card, CREAM), (Paint, BLACK)]);
                    let high = (g - y) * self.d.f(0.45, 0.95);
                    self.slab(room(x, x + wide - 0.015, y, y + high, 0.04, c - 0.01), of, tint, 0b10111);
                    x += wide;
                }
            }
            return;
        }
    }

    /// Bills and menus stuck on the pane.
    fn cards(&mut self) {
        for _ in 0..8 + self.d.next() % 8 {
            let e = self.d.f(0.20, 0.52);
            let (x, y) = (self.d.f(0.10, self.w - e - 0.10), self.d.f(0.75, 2.0));
            if self.reliefs([x, x + e], [y, y + e])[1] < 0.03 && self.take(room(x, x + e, y, y + e, 0.03, 0.05)) {
                let tint = self.d.of(&[3, 4, 25, 26, 27, 28, 29, 30, 31]);
                self.set(vec3(x, y, 0.03), 0.0, 0.0);
                self.picture(0.0, 0.0, 0.0, e, e, Small, tint);
            }
        }
    }

    /// Papers on the wall beside it, askew, one over the other.
    fn bills(&mut self, x: f32) {
        let y = self.d.f(1.1, 1.5);
        if let Some(z) = self.on_wall([x, x + 0.8], [y, y + 0.9], 0.03) {
            for k in 0..4 {
                let (e, t) = (self.d.f(0.28, 0.46), self.d.next() % 7);
                let p = vec3(x + self.d.f(0.02, 0.75 - e), y + self.d.f(0.02, 0.85 - e), z + 0.006 + 0.004 * k as f32);
                self.set(p, 0.0, 0.0);
                self.here = self.here * Affine3A::from_rotation_z(self.d.f(-0.06, 0.06));
                self.picture(0.0, 0.0, 0.0, e, e, Small, if k == 0 { 3 } else { 25 + t });
            }
        }
    }

    /// An air conditioner on its brackets, its hose down the wall.
    fn cooler(&mut self, x: f32) {
        let (w, h, d) = (0.86, 0.60, 0.32);
        for y in [self.h + 0.25, self.h + 0.75, self.h + 1.3, self.h + 1.9, 2.35] {
            // (Not before the glass.)
            let x = if y > self.h { x } else { self.w + 0.2 };
            let Some(z) = self.on_wall([x, x + w], [y - 0.12, y + h], 0.12 + d) else { continue };
            self.set(vec3(x, y, z), 0.0, 0.0);
            self.slab(room(0.0, w, 0.0, h, 0.10, 0.10 + d), Paint, CREAM, 0b111111);
            let f = 0.10 + d;
            self.turned_out(vec3(0.33, 0.30, f), &[(0.27, 0.0), (0.27, 0.035), (0.24, 0.035)], 18, Paint, GREY);
            let e = 0.245;
            let c = vec3(0.33, 0.30, f + 0.018);
            self.quad([c + vec3(-e, -e, 0.0), c + vec3(e, -e, 0.0), c + vec3(e, e, 0.0), c + vec3(-e, e, 0.0)], [vec2(-1.0, -1.0), vec2(1.0, -1.0), vec2(1.0, 1.0), vec2(-1.0, 1.0)], Fan, GREY);
            for k in 0..5 {
                let v = 0.12 + 0.09 * k as f32;
                self.slab(room(0.65, 0.82, v, v + 0.03, f, f + 0.012), Paint, GREY, 0b11111);
            }
            for q in [0.12, w - 0.16] {
                self.slab(room(q, q + 0.04, -0.05, 0.0, 0.0, f - 0.02), Paint, BLACK, 0b111111);
                self.wire(&[vec3(q + 0.02, -0.10, 0.0), vec3(q + 0.02, -0.03, f - 0.08)], 0.010);
            }
            // (Down to the ground, or into the wall.)
            let down = (y - 0.25).min(1.6);
            self.wire(&[vec3(w - 0.10, 0.10, 0.10), vec3(w + 0.03, 0.0, 0.06), vec3(w + 0.04, -down, 0.05), vec3(w + 0.04, -down - 0.03, 0.0)], 0.018);
            return;
        }
    }

    /// Turned about the way out of the wall.
    fn turned_out(&mut self, at: Vec3, profile: &[(f32, f32)], n: u32, of: Of, tint: u32) {
        let was = self.here;
        self.here = was * Affine3A::from_translation(at) * Affine3A::from_rotation_x(std::f32::consts::FRAC_PI_2);
        self.turned(Vec3::ZERO, profile, n, of, tint);
        self.here = was;
    }

    /// Pipes up the wall, a box of wires, a meter.
    fn pipes(&mut self, x: f32) {
        let top = self.h + self.d.f(0.6, 1.6);
        let Some(z) = self.on_wall([x, x + 0.52], [0.06, top], 0.20) else { return };
        self.set(vec3(x, 0.0, z), 0.0, 0.0);
        for (q, r) in [(0.06, 0.045), (0.17, 0.028), (0.24, 0.020)] {
            let y = top - self.d.f(0.0, 0.5);
            self.wire(&[vec3(q, 0.04, 0.0), vec3(q, 0.07, 0.07), vec3(q, y - 0.06, 0.07), vec3(q, y, 0.0)], r);
        }
        for k in 0..3 {
            let y = 0.5 + k as f32 * (top - 1.0) / 2.0;
            self.slab(room(0.0, 0.28, y, y + 0.035, 0.0, 0.085), Paint, STEEL, 0b11111);
        }
        let y = self.d.f(1.2, 1.5);
        self.slab(room(0.30, 0.52, y, y + 0.34, 0.0, 0.13), Paint, GREY, 0b11111);
        self.slab(room(0.33, 0.49, y + 0.05, y + 0.20, 0.13, 0.136), Matte, BLACK, 0b11111);
        self.turned_out(vec3(0.41, y + 0.265, 0.13), &[(0.045, 0.0), (0.045, 0.03), (0.035, 0.03)], 16, Chrome, STEEL);
        self.wire(&[vec3(0.41, y + 0.33, 0.06), vec3(0.41, y + 0.50, 0.06), vec3(0.25, y + 0.62, 0.05)], 0.012);
    }

    /// A square duct that climbs from the kitchen, flanged, a hood at its end.
    fn duct(&mut self, x: f32) {
        let top = self.h + self.d.f(1.5, 2.3);
        let Some(z) = self.on_wall([x, x + 0.42], [self.h + 0.10, top], 0.42) else { return };
        self.set(vec3(x, 0.0, z), 0.0, 0.0);
        let low = self.h + 0.12;
        self.slab(room(0.03, 0.39, low, top - 0.30, 0.04, 0.38), Chrome, STEEL, 0b11111);
        let n = ((top - low) / 0.55) as usize;
        for k in 0..=n {
            let y = low + (top - 0.36 - low) * k as f32 / n.max(1) as f32;
            self.slab(room(0.0, 0.42, y, y + 0.035, 0.0, 0.41), Chrome, ALU, 0b111111);
        }
        self.slab(room(-0.02, 0.44, top - 0.30, top - 0.24, 0.0, 0.44), Chrome, STEEL, 0b111111);
        self.slab(room(0.08, 0.34, top - 0.24, top - 0.12, 0.08, 0.34), Matte, BLACK, 0b110011);
        self.slab(room(-0.02, 0.44, top - 0.12, top - 0.07, 0.0, 0.44), Chrome, STEEL, 0b111111);
        // (Down to the kitchen it takes from.)
        self.slab(room(0.06, 0.36, low - 0.10, low, -0.02, 0.30), Chrome, STEEL, 0b11011);
    }

    /// Wires from one end of the front to the other, that hang in several bows.
    fn cables(&mut self) {
        let y = self.brow - self.d.f(0.02, 0.12);
        let Some(z) = [0.10, self.w - 0.10].map(|x| self.relief(x, y)).into_iter().reduce(f32::max).filter(|z| (-0.4..0.7).contains(z)) else { return };
        self.set(vec3(0.0, y, z + 0.03), 0.0, 0.0);
        for x in [0.02, self.w - 0.20] {
            self.slab(room(x, x + 0.18, -0.09, 0.12, -0.03, 0.09), Paint, GREY, 0b111111);
        }
        for k in 0..2 + self.d.next() as usize % 3 {
            let (sag, dz) = (self.d.f(0.05, 0.34), 0.02 * k as f32);
            let end = vec3(self.w - 0.11, self.d.f(-0.05, 0.05), 0.02 + dz);
            self.hangs(vec3(0.11, -0.02, 0.02 + dz), end, sag, 6, 0.010);
        }
        // One goes on up the wall.
        let up = self.d.f(0.6, 1.4);
        self.wire(&[vec3(0.11, 0.10, 0.0), vec3(0.11, up, -0.02)], 0.012);
    }

    /// Coloured bulbs on a wire, before the front.
    fn bulbs(&mut self) {
        let y = self.brow - 0.08;
        let mut ends = [0.12, self.w - 0.12].map(|x| [1.25, 1.0, 0.8].into_iter().find_map(|z| self.cover(x, y, z).filter(|t| t - y < 0.7).map(|t| vec3(x, t, z))));
        if ends.iter().any(Option::is_none) {
            // (No canopy: from two arms on the wall.)
            let z = self.relief(0.12, y).max(self.relief(self.w - 0.12, y));
            if !(-0.4..0.6).contains(&z) || self.relief(self.w * 0.5, y - 0.1) > 0.6 {
                return;
            }
            self.set(Vec3::ZERO, 0.0, 0.0);
            ends = [0.12, self.w - 0.12].map(|x| Some(vec3(x, y + 0.05, z + 0.70)));
            for e in ends.into_iter().flatten() {
                self.bar(e, vec3(e.x, e.y, z - 0.02), 0.012, 6, Paint, BLACK);
            }
        }
        let [Some(a), Some(b)] = ends else { return };
        let sag = (self.w * 0.055).min(0.42);
        if y - sag < 2.0 {
            return;
        }
        self.set(Vec3::ZERO, 0.0, 0.0);
        let n = (self.w / 0.62).round() as usize;
        let p = self.hangs(a, b, sag, n, 0.009);
        let coloured = self.d.one(0.5);
        for q in &p[1..n] {
            let tint = if coloured { self.d.of(&[0, 2, 3, 4, 5]) } else { 0 };
            self.turned(*q - Vec3::Y * 0.055, &[(0.013, 0.0), (0.013, 0.05)], 4, Matte, BLACK);
            self.turned(*q - Vec3::Y * 0.125, &[(0.003, 0.0), (0.033, 0.024), (0.030, 0.046), (0.014, 0.072)], 7, Bulb, tint);
        }
    }

    /// The box of the rolling shutter, a few of its slats let down.
    fn shutter(&mut self) {
        let (x0, x1, y) = (0.03, self.w - 0.03, self.brow - 0.28);
        let [_, z] = self.reliefs([x0, x1], [y, self.brow - 0.02]);
        if !(-0.4..0.5).contains(&z) || y < 2.1 || !self.take(room(x0, x1, y, self.brow - 0.02, z, z + 0.26)) {
            return;
        }
        self.set(vec3(x0, y, z), 0.0, 0.0);
        let w = x1 - x0;
        self.slab(room(0.0, w, 0.0, 0.26, 0.0, 0.24), Paint, STEEL, 0b111111);
        let down = self.d.f(0.10, 0.45).min(y - 2.05);
        for k in 0..(down / 0.075) as usize {
            let v = -0.075 * (k + 1) as f32;
            self.slab(room(0.04, w - 0.04, v + 0.008, v + 0.075, 0.09, 0.125), Shutter, STEEL, 0b111100);
        }
        let v = -0.075 * ((down / 0.075) as usize) as f32;
        self.slab(room(0.03, w - 0.03, v - 0.05, v, 0.08, 0.14), Rubber, BLACK, 0b111111);
    }

    /// A lamp in its cage.
    fn lamp(&mut self, x: f32) {
        let y = 2.25;
        if let Some(z) = self.on_wall([x - 0.08, x + 0.08], [y - 0.14, y + 0.16], 0.22) {
            self.set(vec3(x, y, z), 0.0, 0.0);
            self.turned_out(Vec3::ZERO, &[(0.075, 0.0), (0.075, 0.03), (0.045, 0.05), (0.045, 0.07)], 12, Paint, BLACK);
            self.turned_out(vec3(0.0, 0.0, 0.07), &[(0.040, 0.0), (0.042, 0.06), (0.030, 0.10), (0.004, 0.115)], 8, Bulb, 0);
            for k in 0..5 {
                let (s, c) = (k as f32 / 5.0 * std::f32::consts::TAU).sin_cos();
                self.wire(&[vec3(0.052 * c, 0.052 * s, 0.05), vec3(0.052 * c, 0.052 * s, 0.13), vec3(0.0, 0.0, 0.195)], 0.004);
            }
        }
    }

    /// An eye under its dome.
    fn camera(&mut self, x: f32) {
        let y = self.h + self.d.f(0.1, 0.5);
        if let Some(z) = self.on_wall([x - 0.1, x + 0.1], [y - 0.12, y + 0.08], 0.34) {
            let turn = self.d.f(-0.6, 0.6);
            self.set(vec3(x, y, z), turn, 0.0);
            self.slab(room(-0.03, 0.03, 0.0, 0.05, -0.04, 0.18), Paint, CREAM, 0b111111);
            self.turned(vec3(0.0, -0.09, 0.20), &[(0.004, 0.0), (0.045, 0.018), (0.062, 0.055)], 16, Paint, BLACK);
            self.turned(vec3(0.0, -0.035, 0.20), &[(0.075, 0.0), (0.078, 0.05), (0.03, 0.075)], 16, Paint, CREAM);
        }
    }

    /// A dish that looks at the sky.
    fn dish(&mut self, x: f32) {
        let y = self.h + self.d.f(1.0, 1.9);
        if let Some(z) = self.on_wall([x - 0.42, x + 0.42], [y - 0.42, y + 0.42], 0.60) {
            let turn = self.d.f(-0.4, 0.4);
            self.set(vec3(x, y, z), turn, 0.0);
            self.bar(vec3(0.0, -0.20, -0.02), vec3(0.0, -0.10, 0.24), 0.02, 8, Paint, STEEL);
            self.here = self.here * Affine3A::from_translation(vec3(0.0, 0.0, 0.24)) * Affine3A::from_rotation_x(0.95);
            self.turned(Vec3::ZERO, &[(0.03, 0.0), (0.16, 0.025), (0.28, 0.075), (0.34, 0.12)], 24, Paint, CREAM);
            // (And from within.)
            self.turned(vec3(0.0, 0.006, 0.0), &[(0.34, 0.12), (0.28, 0.075), (0.16, 0.025), (0.004, 0.0)], 24, Paint, GREY);
            self.wire(&[vec3(0.0, 0.08, 0.30), vec3(0.0, 0.34, 0.02)], 0.010);
            self.turned(vec3(0.0, 0.30, 0.0), &[(0.03, 0.0), (0.03, 0.08)], 12, Paint, BLACK);
        }
    }

    /// The pole of the barber.
    fn pole(&mut self, x: f32) {
        if let Some(z) = self.on_wall([x - 0.12, x + 0.12], [1.35, 2.15], 0.30) {
            self.need = BARBER;
            self.set(vec3(x, 1.40, z + 0.16), 0.0, 0.0);
            for y in [0.02, 0.62] {
                self.turned(vec3(0.0, y, 0.0), &[(0.004, 0.0), (0.085, 0.0), (0.095, 0.02), (0.095, 0.06), (0.080, 0.08)], 16, Chrome, ALU);
                self.slab(room(-0.02, 0.02, y + 0.02, y + 0.06, -0.17, -0.08), Chrome, ALU, 0b111111);
            }
            self.turned(vec3(0.0, 0.10, 0.0), &[(0.066, 0.0), (0.066, 0.52)], 20, Stripes, RED);
            self.turned(vec3(0.0, 0.70, 0.0), &[(0.05, 0.0), (0.045, 0.03), (0.004, 0.06)], 16, Bulb, 1);
            self.need = 0;
        }
    }

    /// A burger as large as a table, on the canopy or on arms.
    fn feast(&mut self, canopy: bool) {
        let (x, r) = (self.w * self.d.of(&[0.25, 0.5, 0.75]), 0.52);
        let spot = if canopy {
            let z = 0.62;
            let p = self.at(x, 0.0, z);
            let y = self.s.levels(p).map(|y| y - p.y).filter(|y| (self.h - 0.2..self.h + 1.5).contains(y)).fold(f32::MIN, f32::max);
            (y > f32::MIN).then_some(vec3(x, y - 0.03, z))
        } else {
            None
        };
        // (A canopy slopes, and has no level to stand on: legs go down into it.)
        let spot = spot.or_else(|| {
            let z = 0.70;
            let top = self.h + 1.6;
            let p = self.at(x, top, z);
            let y = hit(self.s, p, -Vec3::Y, 1.6).map(|d| top - d)?;
            (canopy && y > self.h - 0.1).then_some(vec3(x, y, z))
        });
        let Some(p) = spot.filter(|p| self.take(room(p.x - r, p.x + r, p.y + 0.12, p.y + 1.1, p.z - r, p.z + r))) else { return };
        self.need = BURGERS;
        self.set(p, 0.0, 0.0);
        for (a, b) in [(-0.25, -0.2), (0.25, -0.2), (0.0, 0.28)] {
            self.bar(vec3(a, -0.12, b), vec3(a, 0.20, b), 0.025, 8, Paint, BLACK);
        }
        let l = |y: f32, q: &[(f32, f32)]| (vec3(0.0, 0.18 + y, 0.0), q.iter().map(|(a, b)| (a * r, b * r)).collect::<Vec<_>>());
        for ((at, q), tint) in [
            (l(0.0, &[(0.01, 0.0), (0.80, 0.0), (0.95, 0.06), (0.97, 0.22), (0.88, 0.30)]), BUN),
            (l(0.14, &[(0.90, 0.0), (1.02, 0.05), (1.03, 0.16), (0.93, 0.22)]), MEAT),
            (l(0.29, &[(0.90, 0.0), (0.96, 0.03), (0.94, 0.09)]), RED),
            (l(0.345, &[(0.92, 0.0), (0.99, 0.10), (0.96, 0.28), (0.82, 0.48), (0.55, 0.64), (0.25, 0.71), (0.004, 0.73)]), BUN),
        ] {
            self.turned(at, &q, 22, Paint, tint);
        }
        // Cheese that hangs by its corners, a leaf that sticks out.
        let c = 0.98 * r;
        for (y, tint, drop, n) in [(0.265, CHEESE, 0.13, 8usize), (0.325, LETTUCE, 0.05, 22)] {
            let hub = self.corner(vec3(0.0, 0.19 + y, 0.0), Vec3::Y, Vec2::ZERO, Paint, tint);
            let rim: Vec<u32> = (0..=n)
                .map(|k| {
                    let t = k as f32 / n as f32 * std::f32::consts::TAU;
                    let far = if k % 2 == 0 { 1.16 } else { 0.98 };
                    let p = vec3(t.sin() * c * far, 0.19 + y - if k % 2 == 0 { drop } else { 0.0 }, t.cos() * c * far);
                    self.corner(p, vec3(t.sin() * 0.7, 0.7, t.cos() * 0.7), vec2(p.x, p.z), Paint, tint)
                })
                .collect();
            for k in 0..n {
                self.smith.m.i.extend([hub, rim[k], rim[k + 1], hub, rim[k + 1], rim[k]]);
            }
        }
        for k in 0..16 {
            let (t, q) = (k as f32 * 2.4, 0.16 + 0.66 * (k as f32 / 16.0).sqrt());
            let y = 0.18 + 0.345 + r * (0.735 - 0.30 * q * q - 0.22 * q.powi(6));
            let p = vec3(t.sin() * q * r, y, t.cos() * q * r);
            self.turned(p, &[(0.004, -0.004), (0.016, 0.006), (0.004, 0.016)], 5, Matte, CREAM);
        }
        self.need = 0;
    }

    // ---- On the ground

    fn door_mat(&mut self, [a, b]: [f32; 2]) {
        if let Some(y) = self.ground([a, b], [0.50, 0.92]) {
            self.set(vec3(a, y, 0.50), 0.0, 0.0);
            self.slab(room(0.0, b - a, 0.0, 0.018, 0.0, 0.42), Rubber, BLACK, 0b11111);
        }
    }

    /// A slate that stands on its own feet.
    fn slate(&mut self) {
        let Some(p) = self.somewhere(0.66, [0.75, 1.9], 1.15) else { return };
        let turn = self.d.f(-0.6, 0.6);
        let tint = self.d.of(&[1, 2, 1, 2, 7, 8, 3]);
        for back in [0.0, std::f32::consts::PI] {
            self.set(p, turn + back, 0.0);
            self.here = self.here * Affine3A::from_translation(vec3(0.0, 0.0, 0.26)) * Affine3A::from_rotation_x(-0.23);
            self.slab(room(-0.31, 0.31, 0.08, 1.02, -0.025, 0.0), Wood, BROWN, 0b111111);
            for x in [-0.31, 0.25] {
                self.slab(room(x, x + 0.06, 0.0, 0.08, -0.025, 0.0), Wood, BROWN, 0b111011);
            }
            self.picture(-0.27, 0.22, 0.004, 0.54, 0.74, Small, tint);
        }
        self.set(p, turn, 0.0);
        self.wire(&[vec3(-0.29, 0.42, -0.16), vec3(-0.29, 0.40, 0.16)], 0.006);
        self.wire(&[vec3(0.29, 0.42, -0.16), vec3(0.29, 0.40, 0.16)], 0.006);
    }

    /// A machine that sells cans.
    fn vendor(&mut self) {
        let (w, h, d) = (0.98, 1.88, 0.74);
        let here = self.at(self.w * 0.5, 0.0, 0.0);
        if self.vendors.iter().any(|v| v.distance(here) < 11.0) {
            return;
        }
        for x in [self.w + 0.15, -w - 0.15, self.w - w - 0.05, 0.05] {
            let z = self.reliefs([x, x + w], [0.1, h])[1];
            if !(-0.4..0.6).contains(&z) {
                continue;
            }
            let Some(y) = self.stand([x, x + w], [z + 0.04, z + 0.04 + d], h) else { continue };
            self.set(vec3(x, y, z + 0.04), 0.0, 0.0);
            self.vendors.push(here);
            let snacks = self.d.next() & 1;
            let paint = [RED, 5][snacks as usize];
            for q in [0.05, w - 0.13] {
                self.slab(room(q, q + 0.08, 0.0, 0.07, 0.06, d - 0.08), Rubber, BLACK, 0b110011);
            }
            self.slab(room(0.0, w, 0.07, h, 0.0, d - 0.04), Paint, paint, 0b11111);
            self.slab(room(0.015, w - 0.015, 0.085, h - 0.015, d - 0.04, d), Paint, paint, 0b11111);
            self.picture(0.03, 0.10, d + 0.003, w - 0.06, h - 0.13, Small, 5 + snacks);
            // The flap, the slot, a handle.
            self.slab(room(0.10, 0.66, 0.14, 0.27, d, d + 0.025), Matte, BLACK, 0b11111);
            self.slab(room(0.80, 0.84, 0.75, 0.90, d, d + 0.03), Chrome, ALU, 0b11111);
            self.bar(vec3(0.71, 0.55, d + 0.05), vec3(0.71, 1.25, d + 0.05), 0.013, 8, Chrome, ALU);
            self.wire(&[vec3(0.02, h - 0.2, 0.1), vec3(-0.06, h * 0.6, 0.02), vec3(-0.05, 0.3, 0.01)], 0.012);
            return;
        }
    }

    fn cartons(&mut self) {
        let Some(p) = self.somewhere(0.80, [0.50, 0.95], 1.0) else { return };
        let mut y = 0.0;
        let wide = self.d.f(0.34, 0.48);
        for k in 0..3 {
            let (w, h, d) = (wide * self.d.f(0.72, 1.0), self.d.f(0.18, 0.34), wide * self.d.f(0.55, 0.8));
            let (a, b, t) = (self.d.f(-0.05, 0.05), self.d.f(-0.04, 0.04), self.d.f(-0.25, 0.25));
            self.set(p + vec3(a, y, b), t, 0.0);
            self.slab(room(-w * 0.5, w * 0.5, 0.0, h, -d * 0.5, d * 0.5), Card, BEIGE, 0b110111);
            // (The last one open, its flaps out.)
            if k == 2 {
                for (s, turn) in [(1.0f32, 0.0), (1.0, std::f32::consts::PI)] {
                    let was = self.here;
                    self.here = was * Affine3A::from_rotation_y(turn) * Affine3A::from_translation(vec3(0.0, h, d * 0.5)) * Affine3A::from_rotation_x(0.9);
                    self.slab(room(-w * 0.5, w * 0.5, 0.0, d * 0.45, -0.004, 0.004 * s), Card, BEIGE, 0b110100);
                    self.here = was;
                }
            }
            y += h;
        }
    }

    /// Bottles in their crates, piled up.
    fn crates(&mut self) {
        let Some(p) = self.somewhere(0.48, [0.48, 1.0], 1.35) else { return };
        let n = 2 + self.d.next() as usize % 3;
        for k in 0..n {
            let (tint, t) = (self.d.of(&[RED, YELLOW, 5, GREEN, ORANGE, GREY]), self.d.f(-0.07, 0.07));
            self.set(p + Vec3::Y * (0.275 * k as f32), t, 0.0);
            self.slab(room(-0.20, 0.20, 0.0, 0.26, -0.15, 0.15), Crate, tint, 0b110011);
            self.slab(room(-0.205, 0.205, 0.235, 0.27, -0.155, 0.155), Paint, tint, 0b110111);
            if k + 1 == n {
                for a in 0..4 {
                    for b in 0..3 {
                        let q = vec3(-0.144 + 0.096 * a as f32, 0.262, -0.09 + 0.09 * b as f32);
                        self.turned(q, &[(0.034, 0.0), (0.030, 0.02), (0.013, 0.05), (0.013, 0.075)], 6, Paint, if (a + b) % 5 == 0 { BROWN } else { GREEN });
                    }
                }
            }
        }
    }

    /// Fruit on trestles, or boxes to rummage in.
    fn bins(&mut self) {
        let w = self.d.f(1.1, 1.7);
        for _ in 0..6 {
            let x = self.d.f(0.0, (self.w - w).max(0.01));
            let Some(y) = self.stand([x, x + w], [0.50, 1.12], 1.0) else { continue };
            let need = self.d.of(&[GROCER, GROCER, RECORDS]);
            {
                self.set(vec3(x, y, 0.50), 0.0, 0.0);
                for q in [0.05, w - 0.11] {
                    for z in [0.05, 0.50] {
                        self.slab(room(q, q + 0.06, 0.0, 0.50, z, z + 0.06), Wood, BROWN, 0b110011);
                    }
                }
                self.here = self.here * Affine3A::from_translation(vec3(0.0, 0.62, 0.0)) * Affine3A::from_rotation_x(0.22);
                self.slab(room(0.0, w, 0.0, 0.03, 0.0, 0.62), Wood, BROWN, 0b111111);
                let n = (w / 0.40) as usize;
                for k in 0..n {
                    let (a, b) = (w * k as f32 / n as f32 + 0.01, w * (k + 1) as f32 / n as f32 - 0.01);
                    for r in [room(a, b, 0.03, 0.17, 0.0, 0.015), room(a, b, 0.03, 0.13, 0.60, 0.615), room(a, a + 0.015, 0.03, 0.15, 0.015, 0.60), room(b - 0.015, b, 0.03, 0.15, 0.015, 0.60)] {
                        self.slab(r, Wood, BEIGE, 0b110111);
                    }
                    if need == GROCER {
                        let (tint, r) = (self.d.of(&[RED, ORANGE, YELLOW, LETTUCE, 20]), 0.055);
                        for i in 0..3 {
                            for j in 0..5 {
                                let q = vec3(a + 0.055 + (b - a - 0.11) * i as f32 / 2.0, 0.07 + self.d.f(0.0, 0.03), 0.07 + 0.115 * j as f32);
                                self.turned(q, &[(r * 0.9, -r * 0.4), (r * 0.92, r * 0.3), (0.004, r * 0.92)], 7, Paint, tint);
                            }
                        }
                    } else {
                        for j in 0..9 {
                            let z = 0.05 + 0.058 * j as f32;
                            let tint = self.d.of(&[RED, CREAM, 5, 9, BLACK, YELLOW, 17, 21]);
                            let high = self.d.f(0.25, 0.29);
                            self.slab(room(a + 0.02, b - 0.02, 0.03, high, z, z + 0.012), Card, tint, 0b110111);
                        }
                    }
                }
            }
            self.need = 0;
            return;
        }
    }

    fn gas(&mut self) {
        let Some(p) = self.somewhere(0.62, [0.46, 0.8], 1.35) else { return };
        for (k, dx) in [-0.15f32, 0.15].into_iter().enumerate() {
            let tint = [ORANGE, 16][k];
            self.set(p + Vec3::X * dx, 0.0, 0.0);
            self.turned(Vec3::ZERO, &[(0.125, 0.0), (0.13, 0.02), (0.13, 1.0), (0.11, 1.09), (0.06, 1.15), (0.04, 1.16)], 18, Paint, tint);
            self.turned(vec3(0.0, 1.16, 0.0), &[(0.045, 0.0), (0.045, 0.10), (0.03, 0.12)], 12, Chrome, STEEL);
        }
        self.set(p, 0.0, 0.0);
        self.wire(&[vec3(-0.30, 0.7, 0.137), vec3(0.30, 0.7, 0.137)], 0.008);
        for x in [-0.31, 0.29] {
            self.slab(room(x, x + 0.02, 0.0, 0.95, -0.16, 0.14), Paint, BLACK, 0b111111);
        }
    }

    fn rubbish(&mut self) {
        let Some(p) = self.somewhere(0.62, [0.48, 0.9], 1.1) else { return };
        let t = self.d.f(-0.1, 0.1);
        self.set(p, t, 0.0);
        let tint = self.d.of(&[GREEN, GREY, BLACK, 5]);
        let (a, b) = (0.22, 0.28);
        // (Wider at its top.)
        let q = |x: f32, y: f32, z: f32| vec3(x * if y > 0.5 { b } else { a }, y, z * if y > 0.5 { b } else { a });
        for (c, d) in [((1.0, 1.0), (1.0, -1.0)), ((1.0, -1.0), (-1.0, -1.0)), ((-1.0, -1.0), (-1.0, 1.0)), ((-1.0, 1.0), (1.0, 1.0))] {
            self.quad([q(c.0, 0.06, c.1), q(d.0, 0.06, d.1), q(d.0, 0.96, d.1), q(c.0, 0.96, c.1)], [Vec2::ZERO, vec2(0.5, 0.0), vec2(0.5, 0.9), vec2(0.0, 0.9)], Paint, tint);
        }
        self.slab(room(-0.30, 0.30, 0.96, 1.0, -0.30, 0.31), Paint, tint, 0b111111);
        self.slab(room(-0.25, 0.25, 1.0, 1.035, -0.24, 0.26), Paint, tint, 0b110111);
        self.bar(vec3(-0.22, 0.90, -0.33), vec3(0.22, 0.90, -0.33), 0.016, 8, Paint, BLACK);
        for x in [-0.23, 0.17] {
            let was = self.here;
            self.here = was * Affine3A::from_translation(vec3(x, 0.10, -0.20)) * Affine3A::from_rotation_z(-std::f32::consts::FRAC_PI_2);
            self.turned(Vec3::ZERO, &[(0.09, 0.0), (0.10, 0.01), (0.10, 0.05), (0.09, 0.06)], 16, Rubber, BLACK);
            self.here = was;
        }
    }

    /// A chair of a café: a round seat, legs of bent steel, slats at its back.
    fn chair(&mut self, tint: u32) {
        self.turned(vec3(0.0, 0.44, 0.0), &[(0.19, 0.0), (0.20, 0.012), (0.19, 0.03)], 12, Paint, tint);
        for (x, z, top) in [(-0.16, 0.15, 0.44), (0.16, 0.15, 0.44), (-0.16, -0.17, 0.86), (0.16, -0.17, 0.86)] {
            self.wire(&[vec3(x * 1.12, 0.0, z * 1.15), vec3(x, 0.44, z), vec3(x, top, z - 0.05 * (top - 0.44))], 0.010);
        }
        for y in [0.60, 0.70, 0.80] {
            self.slab(room(-0.17, 0.17, y, y + 0.055, -0.205, -0.19), Paint, tint, 0b111111);
        }
    }

    /// Where one sits outside, stands to drink or looks through coats.
    fn terrace(&mut self) {
        for _ in 0..14 {
            let (x, z) = (self.d.f(-0.4, self.w - 1.3), self.d.f(0.50, 1.30));
            let Some(y) = self.stand([x, x + 1.7], [z, z + 1.1], 1.25) else { continue };
            let p = vec3(x + 0.85, y, z + 0.55);
            let turn = self.d.f(-0.2, 0.2);
            let sets = self.d.next() % 9;
            if sets > 5 {
                self.lounge(p);
                return;
            }
            if sets < 3 {
                let seat = self.d.of(&[GREEN, 8, RED, BLACK]);
                self.set(p, 0.0, 0.0);
                self.turned(vec3(0.0, 0.72, 0.0), &[(0.03, 0.0), (0.30, 0.01), (0.30, 0.03)], 18, Paint, CREAM);
                self.shell(Vec3::ZERO, &[(0.20, 0.0), (0.19, 0.02), (0.04, 0.05), (0.025, 0.10), (0.025, 0.72)], 10, Paint, BLACK);
                self.turned(vec3(0.10, 0.75, 0.08), &[(0.05, 0.0), (0.055, 0.006)], 10, Paint, CREAM);
                self.shell(vec3(0.10, 0.756, 0.08), &[(0.018, 0.0), (0.03, 0.04)], 10, Paint, CREAM);
                self.slab(room(-0.16, -0.06, 0.75, 0.87, -0.05, -0.02), Card, 8, 0b110011);
                for side in [-1.0f32, 1.0] {
                    self.set(p + vec3(0.58 * side, 0.0, 0.0), -side * std::f32::consts::FRAC_PI_2 + turn, 0.0);
                    self.chair(seat);
                }
                return;
            }
            // Barrels to stand at, mugs left on them.
            if sets == 3 {
                for side in [-0.5f32, 0.5] {
                    self.set(p + vec3(side, 0.0, 0.25 * side), turn, 0.0);
                    self.shell(Vec3::ZERO, &[(0.24, 0.0), (0.285, 0.22), (0.30, 0.42), (0.285, 0.64), (0.24, 0.86)], 16, Wood, BROWN);
                    for (y, r) in [(0.10, 0.272), (0.38, 0.306), (0.72, 0.274)] {
                        self.shell(vec3(0.0, y, 0.0), &[(r, 0.0), (r, 0.04)], 16, Matte, STEEL);
                    }
                    self.turned(vec3(0.0, 0.86, 0.0), &[(0.23, 0.0), (0.34, 0.005), (0.34, 0.035)], 18, Wood, BROWN);
                    self.shell(vec3(0.12, 0.895, 0.06), &[(0.036, 0.0), (0.042, 0.10)], 10, Paint, ORANGE);
                    self.turned(vec3(0.12, 0.995, 0.06), &[(0.043, 0.0), (0.045, 0.012)], 10, Matte, CREAM);
                }
                return;
            }
            // A table and its benches in one piece.
            if sets == 4 {
                let tint = self.d.of(&[RED, 9, YELLOW, GREEN]);
                self.set(p, 0.0, 0.0);
                self.slab(room(-0.62, 0.62, 0.70, 0.74, -0.26, 0.26), Paint, CREAM, 0b111111);
                for z in [-0.50, 0.32] {
                    self.slab(room(-0.62, 0.62, 0.42, 0.46, z, z + 0.18), Paint, tint, 0b111111);
                }
                for x in [-0.42, 0.38] {
                    self.slab(room(x, x + 0.04, 0.05, 0.70, -0.03, 0.03), Paint, BLACK, 0b110011);
                    self.slab(room(x, x + 0.04, 0.36, 0.42, -0.46, 0.46), Paint, BLACK, 0b111111);
                    self.slab(room(x, x + 0.04, 0.0, 0.05, -0.44, 0.44), Paint, BLACK, 0b110111);
                }
                self.slab(room(-0.30, 0.02, 0.74, 0.752, -0.12, 0.10), Matte, tint, 0b110111);
                self.turned(vec3(0.12, 0.74, 0.0), &[(0.032, 0.0), (0.044, 0.12), (0.047, 0.125)], 12, Paint, tint);
                self.slab(room(-0.26, -0.16, 0.752, 0.84, -0.06, 0.0), Paint, YELLOW, 0b110111);
                return;
            }
            // Coats on a rail.
            self.set(p, 0.0, 0.0);
            self.bar(vec3(-0.72, 1.20, 0.0), vec3(0.72, 1.20, 0.0), 0.014, 7, Chrome, ALU);
            for x in [-0.72, 0.72] {
                self.bar(vec3(x, 0.05, 0.0), vec3(x, 1.21, 0.0), 0.014, 7, Chrome, ALU);
                self.bar(vec3(x, 0.05, -0.25), vec3(x, 0.05, 0.25), 0.014, 7, Chrome, ALU);
            }
            let mut q = -0.64;
            while q < 0.60 {
                let (thick, long, tint) = (self.d.f(0.035, 0.06), self.d.f(0.55, 0.90), self.d.of(&[BLACK, GREY, BROWN, 5, 8, 22, BEIGE, RED]));
                let (y0, y1) = (1.12 - long, 1.12);
                // (Shoulders that slope, a hem that spreads.)
                let side = |s: f32| [vec3(q + s * thick, y0, 0.21), vec3(q + s * thick, y0, -0.21), vec3(q + s * thick * 0.6, y1 - 0.08, -0.19), vec3(q + s * thick * 0.3, y1, -0.02), vec3(q + s * thick * 0.3, y1, 0.02), vec3(q + s * thick * 0.6, y1 - 0.08, 0.19)];
                for s in [1.0f32, -1.0] {
                    let r = side(s);
                    let k = r.map(|p| self.corner(p, vec3(s, 0.1, 0.0), vec2(p.z, p.y), Cloth, tint));
                    for j in 1..5 {
                        self.smith.m.i.extend(if s > 0.0 { [k[0], k[j], k[j + 1]] } else { [k[0], k[j + 1], k[j]] });
                    }
                }
                let (r, l) = (side(1.0), side(-1.0));
                self.quad([l[0], r[0], r[5], l[5]], [Vec2::ZERO, vec2(0.05, 0.0), vec2(0.05, 0.8), vec2(0.0, 0.8)], Cloth, tint);
                self.quad([l[5], r[5], r[4], l[4]], [Vec2::ZERO, vec2(0.05, 0.0), vec2(0.05, 0.2), vec2(0.0, 0.2)], Cloth, tint);
                self.wire(&[vec3(q, 1.11, 0.0), vec3(q, 1.21, 0.0)], 0.004);
                q += thick * 2.0 + self.d.f(0.004, 0.03);
            }
            self.need = 0;
            return;
        }
    }

    /// Armchairs about a low table, under a great parasol with its lamp where there is height for it.
    fn lounge(&mut self, p: Vec3) {
        let (cloth, cushion) = (self.d.of(&[BROWN, GREEN, BEIGE, GREY, 23]), self.d.of(&[ORANGE, CREAM, 9, 25, YELLOW]));
        self.set(p, 0.0, 0.0);
        self.turned(vec3(0.0, 0.40, 0.0), &[(0.03, 0.0), (0.27, 0.01), (0.27, 0.04)], 18, Wood, BROWN);
        self.shell(Vec3::ZERO, &[(0.17, 0.0), (0.16, 0.02), (0.03, 0.05), (0.03, 0.40)], 10, Paint, BLACK);
        for (x, z) in [(-0.11, 0.07), (0.12, -0.05)] {
            self.shell(vec3(x, 0.44, z), &[(0.026, 0.0), (0.036, 0.10)], 10, Paint, CREAM);
            self.shell(vec3(x, 0.47, z), &[(0.0305, 0.0), (0.035, 0.045)], 10, Card, BEIGE);
            self.turned(vec3(x, 0.54, z), &[(0.038, 0.0), (0.034, 0.014)], 10, Paint, BLACK);
        }
        for side in [-1.0f32, 1.0] {
            self.set(p + vec3(0.58 * side, 0.0, 0.0), -side * std::f32::consts::FRAC_PI_2, 0.0);
            for x in [-0.30, 0.25] {
                for z in [-0.24, 0.20] {
                    self.slab(room(x, x + 0.05, 0.0, 0.14, z, z + 0.05), Wood, BROWN, 0b110011);
                }
            }
            self.slab(room(-0.33, 0.33, 0.14, 0.32, -0.27, 0.27), Cloth, cloth, 0b111011);
            self.slab(room(-0.23, 0.23, 0.32, 0.43, -0.16, 0.26), Cloth, cloth, 0b110111);
            for x in [-0.34, 0.23] {
                self.slab(room(x, x + 0.11, 0.30, 0.58, -0.24, 0.27), Cloth, cloth, 0b110111);
            }
            self.here = self.here * Affine3A::from_translation(vec3(0.0, 0.30, -0.16)) * Affine3A::from_rotation_x(-0.18);
            self.slab(room(-0.32, 0.32, 0.0, 0.56, -0.12, 0.02), Cloth, cloth, 0b110111);
            self.here = self.here * Affine3A::from_translation(vec3(0.03, 0.17, 0.08)) * Affine3A::from_rotation_z(0.16);
            self.slab(room(-0.17, 0.17, 0.0, 0.31, -0.05, 0.05), Cloth, cushion, 0b111111);
        }
        let r = 1.05;
        if self.take(room(p.x - r, p.x + r, p.y + 2.02, p.y + 2.62, p.z - r, p.z + r)) {
            // (It stands behind the table, towards the street.)
            self.set(p + Vec3::Z * 0.40, 0.0, 0.0);
            self.turned(Vec3::ZERO, &[(0.24, 0.0), (0.24, 0.05), (0.05, 0.08)], 14, Matte, GREY);
            self.shell(vec3(0.0, 0.08, 0.0), &[(0.022, 0.0), (0.022, 2.48)], 8, Wood, BROWN);
            self.set(p + vec3(0.0, 0.0, 0.0), 0.0, 0.0);
            self.shell(vec3(0.0, 2.06, 0.0), &[(r, 0.0), (r, 0.14), (0.55, 0.36), (0.03, 0.52)], 12, Cloth, OWN);
            self.shell(vec3(0.0, 2.05, 0.0), &[(0.03, 0.50), (0.55, 0.34), (r - 0.01, 0.12), (r - 0.01, 0.0)], 12, Cloth, OWN);
            self.set(p + Vec3::Z * 0.33, 0.0, 0.0);
            self.turned(vec3(0.0, 2.10, 0.0), &[(0.004, 0.0), (0.05, 0.02), (0.05, 0.07)], 10, Bulb, 0);
        }
    }

    /// What tells the trade from afar, as tall as a child, beside the door: a paper cup, a cone of ice, sacks and a drum. One
    /// place for them all.
    fn emblem(&mut self, end: usize, door: [f32; 2]) -> Option<Vec3> {
        let mut spot = None;
        for (x, z) in [(door[1] + 0.05, 0.50), (door[0] - 0.77, 0.50), (door[1] + 0.05, 0.95), (door[0] - 0.77, 0.95), (door[1] + 0.8, 0.60), (door[0] - 1.6, 0.60)] {
            if let Some(y) = self.stand([x, x + 0.72], [z, z + 0.72], 1.5) {
                spot = Some(vec3(x + 0.36, y, z + 0.36));
                break;
            }
        }
        let p = spot?;
        self.within(end, |o| {
            o.need = COFFEE;
            o.set(p, 0.0, 0.0);
            o.turned(Vec3::ZERO, &[(0.32, 0.0), (0.32, 0.05)], 20, Paint, BLACK);
            o.shell(vec3(0.0, 0.05, 0.0), &[(0.225, 0.0), (0.33, 1.12)], 22, Paint, CREAM);
            o.shell(vec3(0.0, 0.05, 0.0), &[(0.262, 0.34), (0.272, 0.35), (0.306, 0.76), (0.296, 0.77)], 22, Card, BEIGE);
            o.turned(vec3(0.0, 1.17, 0.0), &[(0.325, -0.02), (0.352, -0.01), (0.352, 0.03), (0.325, 0.05), (0.305, 0.14), (0.285, 0.15), (0.275, 0.13)], 22, Paint, CREAM);
            o.slab(room(-0.05, 0.05, 1.300, 1.306, 0.13, 0.17), Matte, BLACK, 0b100);
            // (The sign of the shop on its sleeve, that leans as the cup does.)
            o.set(p + vec3(0.0, 0.42, 0.284), 0.0, 0.085);
            o.picture(-0.15, 0.0, 0.0, 0.30, 0.30, Small, 0);
        });
        spot
    }

    /// The others, when there is something left for them.
    fn emblems(&mut self, end: usize, p: Vec3) {
        self.within(end, |o| {
            o.need = ICES;
            o.set(p, 0.0, 0.0);
            o.turned(Vec3::ZERO, &[(0.26, 0.0), (0.26, 0.05), (0.06, 0.08)], 18, Paint, CREAM);
            o.shell(vec3(0.0, 0.06, 0.0), &[(0.05, 0.0), (0.24, 0.72), (0.27, 0.73), (0.28, 0.82), (0.25, 0.83)], 18, Crate, BUN);
            for (y, r, tint) in [(0.94, 0.27, 17), (1.18, 0.23, CREAM), (1.38, 0.18, BROWN)] {
                o.shell(vec3(0.0, y, 0.0), &[(r * 0.8, -r * 0.62), (r, -r * 0.1), (r * 0.88, r * 0.45), (r * 0.5, r * 0.86), (0.004, r)], 16, Paint, tint);
            }
            o.bar(vec3(0.10, 1.42, 0.0), vec3(0.24, 1.72, 0.0), 0.022, 8, Paint, BUN);
        });
        self.within(end, |o| {
            o.need = ROASTER;
            for (x, z, turn, h) in [(-0.17, 0.12, 0.2, 0.52), (0.17, 0.16, 1.1, 0.44)] {
                o.set(p + vec3(x, 0.0, z), turn, 0.0);
                o.shell(Vec3::ZERO, &[(0.15, 0.0), (0.185, 0.10), (0.17, h * 0.7), (0.15, h), (0.17, h + 0.04), (0.14, h + 0.02)], 10, Cloth, BEIGE);
                o.turned(vec3(0.0, h - 0.03, 0.0), &[(0.15, 0.0), (0.08, 0.03)], 10, Matte, BROWN);
            }
            o.set(p + Vec3::Z * -0.16, 0.0, 0.0);
            for x in [-0.17, 0.14] {
                o.slab(room(x, x + 0.03, 0.0, 0.62, -0.12, 0.12), Paint, BLACK, 0b110011);
            }
            o.here = o.here * Affine3A::from_translation(vec3(0.0, 0.80, -0.16)) * Affine3A::from_rotation_x(std::f32::consts::FRAC_PI_2);
            o.turned(Vec3::ZERO, &[(0.004, 0.0), (0.20, 0.0), (0.235, 0.02), (0.235, 0.30), (0.20, 0.32), (0.07, 0.33)], 20, Chrome, 20);
            o.set(p + vec3(0.0, 1.02, -0.02), 0.0, 0.0);
            o.shell(Vec3::ZERO, &[(0.05, 0.0), (0.05, 0.10), (0.16, 0.30), (0.17, 0.32)], 16, Chrome, 20);
            o.turned(vec3(0.0, 0.26, 0.0), &[(0.14, 0.0), (0.05, 0.05)], 14, Matte, BROWN);
        });
    }

    /// Where the door is: where there is no sill before the pane; anywhere if there is none at all.
    fn door(&mut self) -> Option<[f32; 2]> {
        let n = (self.w / 0.2) as usize;
        let sill: Vec<bool> = (0..n).map(|k| self.relief(0.1 + 0.2 * k as f32, 0.28) > 0.25).collect();
        let (mut best, mut from) = ([0, 0], 0);
        for k in 0..=n {
            if k == n || sill[k] {
                if k - from > best[1] - best[0] {
                    best = [from, k];
                }
                from = k + 1;
            }
        }
        let long = (best[1] - best[0]) as f32 * 0.2;
        if (0.7..2.6).contains(&long) && sill.iter().any(|s| *s) {
            return Some(best.map(|k| k as f32 * 0.2));
        }
        if sill.iter().all(|s| *s) {
            return None;
        }
        let x = self.w * self.d.of(&[0.2, 0.5, 0.8]);
        Some([(x - 0.7).max(0.1), (x + 0.7).min(self.w - 0.1)])
    }

    /// Sets a thing out, unless it costs more than what is left: then it never was.
    fn within(&mut self, end: usize, what: impl FnOnce(&mut Self)) {
        let was = (self.smith.m.v.len(), self.smith.m.i.len(), self.taken.len(), self.clad.len());
        what(self);
        self.need = 0;
        if self.spent() > end {
            self.smith.m.v.truncate(was.0);
            self.smith.m.i.truncate(was.1);
            self.taken.truncate(was.2);
            self.clad.truncate(was.3);
        }
    }

    fn fill(&mut self, end: usize) {
        let door = self.door();
        let canopy = [0.3, 0.5, 0.7].iter().all(|x| self.cover(self.w * x, self.h - 0.35, 0.75).is_some());
        let left = self.d.one(0.5);
        let w = self.w;
        if let Some(door) = door {
            self.within(end, |o| o.door_mat(door));
        }
        let door = door.unwrap_or([0.2, w - 0.9]);
        self.within(end, Self::facade);
        self.within(end, |o| o.name(canopy));
        self.within(end, |o| o.flag(if left { 0.12 } else { w - 0.12 }));
        if !canopy || self.h > 4.7 {
            self.within(end, Self::awning);
        }
        self.within(end, Self::cards);
        if self.h > 4.7 {
            self.within(end, Self::great_bills);
        }
        let spot = self.emblem(end, door);
        // One dear thing, then all the cheap ones as the dice say, then the dear ones there is still something for.
        const DEAR: [u32; 11] = [0, 3, 5, 6, 7, 9, 12, 14, 15, 17, 18];
        // (What one would soon have seen everywhere is only before some.)
        let mut some: Vec<u32> = [(1, 0.3), (2, 0.33), (4, 0.33), (22, 0.33), (21, 0.4)].into_iter().filter(|(_, p)| self.d.one(*p)).map(|(k, _)| k).collect();
        some.extend([8, 10, 11, 13, 19, 19, 20]);
        let mut mix = |all: &[u32]| {
            let mut all = all.to_vec();
            for k in (1..all.len()).rev() {
                all.swap(k, self.d.next() as usize % (k + 1));
            }
            all
        };
        let dear = mix(&DEAR);
        // (Where one sits or hangs coats is seen from afar: before half of them.)
        let first = if dear[0] % 3 != 0 { 0 } else { dear[0] };
        let all = [&[first], &mix(&some)[..], &dear, &mix(&[0, 16, 3, 6, 7, 8, 10, 14, 19, 18, 9])].concat();
        let (start, last) = (self.spent(), end);
        for (k, what) in all.into_iter().enumerate() {
            // (After what is dearest the other emblems have their turn.)
            if k == 1 && let Some(p) = spot {
                self.emblems(last, p);
            }
            let end = if k == 0 { start + (end - start.min(end)) * 3 / 4 } else { end };
            let side = self.d.of(&[-1.1, w + 0.25, 0.1, w - 1.0]);
            let x = self.d.f(0.1, w - 1.0);
            self.within(end, |o| match what {
                0 => o.terrace(),
                1 => o.vendor(),
                2 => o.slate(),
                3 => o.crates(),
                4 => o.cartons(),
                5 => o.bins(),
                6 => o.gas(),
                7 => o.rubbish(),
                8 => o.boxes(side),
                9 => o.cooler(x),
                10 => o.pipes(if side < 0.0 { -0.65 } else { side }),
                11 => o.duct(x),
                12 => o.bulbs(),
                13 => o.shutter(),
                14 => {
                    o.lamp(-0.15);
                    o.lamp(w + 0.15);
                }
                15 => {
                    o.camera(x);
                    o.dish(x + 0.4);
                }
                16 => o.pole(side + 0.3),
                17 => o.feast(canopy),
                18 => o.cables(),
                20 => o.drops(),
                21 => o.neon(),
                22 => o.rack(),
                _ => o.bills(side),
            });
        }
    }
}

fn dress(m: &mut CityMesh, s: &Shape, all: &[Stall], form: CityForm, style: Style) {
    let size = box_of(form, style);
    let most = if is_ware(form as usize) { MOST_WARE } else { MOST };
    let bare = m.i.len() / 3;
    let open: Vec<&Stall> = all.iter().filter(|a| a.floor.is_some() && a.size.x > 2.2 && a.size.y > 1.2).collect();
    // (A sliver at the end of a window is no shop.)
    let parts = |a: &Stall| ((a.size.x - 2.2) / FRONT) as usize + 1;
    let shops: usize = open.iter().map(|a| parts(a)).sum();
    if shops == 0 {
        return;
    }
    let (mut taken, mut vendors, mut left) = (Vec::new(), Vec::new(), shops);
    let mut smith = Smith { m, size: vec3(size[0], size[1], size[0]), sky: 1.0, bare };
    // Where there are too many of them, some have all they need and the others nothing.
    let every = (shops * 600).div_ceil(most);
    left = left.div_ceil(every);
    let mut count = 0;
    // (First the way in of each of them, that stays free as far as the street; what hangs may hang over it.)
    for (pass, a) in [0, 1].into_iter().flat_map(|pass| open.iter().map(move |a| (pass, *a))) {
        for seg in 0..parts(a) {
            let x0 = seg as f32 * FRONT;
            let w = (a.size.x - x0).min(FRONT);
            count += pass;
            if pass == 1 && count % every != 0 {
                continue;
            }
            let share = (most - smith.spent()) / left.max(1);
            left = left.saturating_sub(pass);
            let floor = a.floor.expect("a floor");
            let o = a.at + a.along * x0 - Vec3::Y * floor;
            let front = Affine3A::from_mat3_translation(glam::Mat3::from_cols(a.along, Vec3::Y, a.out), o);
            let under = o + a.along * (w * 0.5) + a.out * 0.7;
            let sky = s.cells[s.cell(under.z) * s.side + s.cell(under.x)].iter().map(|k| &s.tris[*k as usize]).filter(|t| t.n.y > 0.9 && (t.p[0].y - o.y).abs() < 0.05).map(|t| t.sky).fold(0.0, f32::max);
            smith.sky = if sky > 0.0 { sky.clamp(0.25, 1.0) } else { 0.7 };
            let seed = (form as u32 + 1).wrapping_mul(0x9E37_79B1) ^ (o.x * 7.0 + o.z * 131.0 + o.y * 17.0).to_bits().wrapping_mul(0x85EB_CA6B) | 1;
            let mut shop = Shop { smith, s, d: Dice(seed), front, here: front, w, h: floor + a.size.y, brow: if floor + a.size.y > 4.7 { 3.0 } else { floor + a.size.y }, key: (a.which & 7) + 8 * seg.min(7) as u32, need: 0, taken: &mut taken, vendors: &mut vendors, ware: is_ware(form as usize), clad: Vec::new() };
            shop.d.next();
            if pass == 0 {
                let way = shop.door().map(|d| shop.bounds(room(d[0], d[1], 0.02, 2.05, 0.0, 2.4)));
                shop.taken.extend(way);
                smith = shop.smith;
                continue;
            }
            // (Some have much, others little.)
            let share = ((share as f32 * [0.55, 0.65, 1.9][(seed >> 9) as usize % 3]) as usize).min(EACH).min(most - shop.spent());
            let end = shop.spent() + share;
            shop.fill(end);
            smith = shop.smith;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{CITY_FORMS, is_built, meshes};

    /// Each front dressed within its means, nothing broken. With LOOK=style,kind,file: that mesh for a look at it.
    #[test]
    fn fronts() {
        let look = std::env::var("LOOK").ok();
        for style in [Style::Racks, Style::Panes, Style::Steel(crate::flora_city::Make::Kept)] {
            let (mut shops, mut most, mut bytes, mut spent, mut coarse) = (0, 0, 0, 0.0, [0, 0]);
            for form in CITY_FORMS.into_iter().filter(|k| is_built(*k as usize, style)) {
                let mut f = meshes(form, style);
                if super::super::dress::takes(form) {
                    super::super::dress::dress(&mut f[0], form, style);
                }
                if is_ware(form as usize) {
                    unboard(&mut f[0], form);
                }
                let (v, i) = (f[0].v.len(), f[0].i.len());
                let s = Shape::new(&f[0], natural(form));
                let all = stalls(&f[0], &s, form, style);
                let start = std::time::Instant::now();
                fit(&mut f, form, style);
                spent += start.elapsed().as_secs_f32();
                let m = &f[0];
                let more = (m.i.len() - i) / 3;
                assert!(more <= if is_ware(form as usize) { MOST_WARE } else { MOST }, "{style:?} {form:?}: {more}");
                assert!(m.i[i..].iter().all(|k| (v..m.v.len()).contains(&(*k as usize))));
                for q in &m.v[v..] {
                    assert!((Vec3::from(q.normal).length() - 1.0).abs() < 1e-3 && q.uv.iter().chain(&q.pos).all(|x| x.is_finite()), "{style:?} {form:?}");
                    assert!(q.part[0] >= 100.0 || q.part[0] < 44.0 || (q.part[0] < 61.0 && q.part[1] < 16_777_216.0 && q.part[1].fract() == 0.0));
                }
                for a in &all {
                    if a.floor.is_none() && style != Style::Racks {
                        assert!(a.corners.iter().all(|(c, _)| (76..80).contains(&((m.v[*c as usize].part[1] * 85.0).round() as u32))));
                        continue;
                    }
                    for (c, p) in &a.corners {
                        let u = m.v[*c as usize].uv[0] * UNIT;
                        assert!((u - 256.0 * (u / 256.0 + 1e-3).floor() - p.x).abs() < 0.02 || p.x > 200.0, "{style:?} {form:?}: {u} for {}", p.x);
                    }
                }
                let n = all.iter().filter(|a| a.floor.is_some()).count();
                if style != Style::Racks {
                    let kept = [1, 2].map(|k| stalls(&f[k], &Shape::new(&f[k], natural(form)), form, style).len());
                    (coarse[0], coarse[1]) = (coarse[0] + kept[0], coarse[1] + kept[1]);
                }
                if n > 0 {
                    println!("{style:?} {form:?} {}: {} windows, {n} with a floor, {more} triangles", form as usize, all.len());
                }
                (shops, most, bytes) = (shops + n, most.max(more), bytes + (m.v.len() - v) * size_of::<Vertex>() + more * 12);
                if let Some([st, k, file]) = look.as_deref().map(|l| l.split(',').collect::<Vec<_>>()).as_deref().and_then(|l| <[&str; 3]>::try_from(l).ok()) {
                    if st == format!("{style:?}") && k == format!("{form:?}") {
                        let [large, tall] = natural(form);
                        let mut o = String::new();
                        for a in all.iter().filter(|a| a.floor.is_some()) {
                            o += &format!("# {:?} {:?} {:?} {:?} {:?}\n", a.at.to_array(), a.along.to_array(), a.out.to_array(), a.size.to_array(), a.floor);
                        }
                        for q in &m.v {
                            let thin = q.part[0] >= 100.0;
                            let n = q.part[1] as u32;
                            let off = if thin { vec3((n >> 6 & 63) as f32, (n >> 12 & 63) as f32, (n >> 18) as f32) - 32.0 } else { Vec3::ZERO } * 0.004;
                            let p = Vec3::from(q.pos) * vec3(large, tall, large) + off;
                            o += &format!("v {} {} {} {} {} {} {}\n", p.x, p.y, p.z, q.part[0], q.part[1], q.uv[0] * UNIT, q.uv[1] * UNIT);
                        }
                        m.i.chunks_exact(3).for_each(|t| o += &format!("f {} {} {}\n", t[0], t[1], t[2]));
                        std::fs::write(file, o).unwrap();
                    }
                }
            }
            println!("{style:?}: {shops} fronts dressed ({coarse:?} on the coarser meshes), {most} triangles at most, {} MB, {spent:.1} s on one core", bytes >> 20);
            assert!(shops > 0 && bytes < 160 << 20);
        }
    }
}
