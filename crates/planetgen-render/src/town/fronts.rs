//! What gives the walls their depth from close by: on those that rise from a roof, a terrace or the street, storeys of
//! real windows in a second skin, then pilasters, bands and a cornice up to their top, in the language of each style.
//!
//! A house is as wide and as high as its lot says, but its storeys are always 4 m high and its bays 4 or 8 m wide, as
//! the textures draw them. So nothing here is told in the scale of the mesh: each corner names the stretch of wall it
//! belongs to, its bay and its storey, and how far it stands from there in metres; `hung_front` in ground_trees.wgsl puts
//! it in its place, and drops the bays a narrow house has no room for.

use std::collections::HashMap;

use glam::{Vec3, vec3};

use super::dress::{self, Shape};
use crate::flora::Vertex;
use crate::flora_city::{CityForm, CityMesh, Style, natural};

/// Triangles added to a building at most; those for the walls that rise from a roof.
const MOST: usize = 14_000;
const ROOFS: usize = 12_000;
/// Past this many, the walls that are left go without what is small; then without windows, pillars and bands alone.
const FINE: usize = 6_000;
const PLAIN: usize = 9_500;
/// Lots hardly ever stretch a building more than this.
const WIDEST: f32 = 1.3;
/// Matters: panes, metalwork, painted metal (`house` in ground_city_tones.wgsl).
const PANE: f32 = 36.4;
const METAL: f32 = 37.4;
const PAINT: f32 = 38.4;

/// A stretch of bare flat wall, in the metres of the mesh.
struct Run {
    /// The middle of its foot; which way it looks, how much further out it is for each metre up.
    foot: Vec3,
    n: Vec3,
    lean: f32,
    half: f32,
    high: f32,
    sky: [f32; 2],
    matter: f32,
    /// It rises out of a street: its storeys lie round the level of the deck.
    street: bool,
    /// It ends under a roof or an eave, not against something.
    topped: bool,
    /// The texture has its bays on the same lines; else its pillars go no higher than the first storeys.
    drawn: bool,
}

/// Where along the wall: in a bay, on the line between two of 8 m, at the ends of the row; and how far from there, metres.
#[derive(Clone, Copy)]
enum X {
    Bay(i32, f32),
    Line(i32, f32),
    From(f32),
    To(f32),
}
/// How high: on a line of the storeys over the first ones, at the foot, at the top, on the floor of one of the first
/// storeys, where these end.
#[derive(Clone, Copy)]
enum Y {
    Over(i32, f32),
    Foot(f32),
    Top(f32),
    Floor(i32, f32),
    End(f32),
}
use X::*;
use Y::*;

const FRONT: u8 = 1;
const RIGHT: u8 = 2;
const LEFT: u8 = 4;
const UP: u8 = 8;
const DOWN: u8 = 16;
const SIDES: u8 = RIGHT | LEFT;
const CAPS: u8 = UP | DOWN;
const ALL: u8 = 31;

struct Mason<'a> {
    m: &'a mut CityMesh,
    size: [f32; 2],
    run: &'a Run,
    /// The storey what is laid belongs to, from 1 on (0: to none); whether it is too small to be seen from 60 m.
    storey: u32,
    fine: bool,
    /// Nothing small is laid; no first storeys at all.
    plain: bool,
    bare: bool,
    /// Three first storeys rather than two.
    three: bool,
    pitch: u32,
}

impl Mason<'_> {
    /// A box on the wall, those of its faces that are asked for.
    fn brick(&mut self, x: [X; 2], y: [Y; 2], z: [f32; 2], matter: f32, faces: u8) {
        let corners: [(u8, [[usize; 3]; 4]); 5] = [
            (FRONT, [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]),
            (RIGHT, [[1, 0, 1], [1, 0, 0], [1, 1, 0], [1, 1, 1]]),
            (LEFT, [[0, 0, 0], [0, 0, 1], [0, 1, 1], [0, 1, 0]]),
            (UP, [[0, 1, 1], [1, 1, 1], [1, 1, 0], [0, 1, 0]]),
            (DOWN, [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]),
        ];
        for (way, (_, face)) in corners.into_iter().enumerate().filter(|(_, c)| faces & c.0 != 0) {
            let first = self.m.v.len() as u32;
            for [i, j, k] in face {
                self.corner(x[i], y[j], z[k], way as u32, matter);
            }
            self.m.i.extend([0, 1, 2, 0, 2, 3].map(|k| first + k));
        }
    }

    fn corner(&mut self, x: X, y: Y, z: f32, way: u32, matter: f32) {
        let r = self.run;
        let (across, bay, ox) = match x {
            Bay(k, o) | Line(k, o) => (0, k, o),
            From(o) => (1, 0, o),
            To(o) => (2, 0, o),
        };
        let line = matches!(x, Line(..));
        // (On its lines pilasters stand 8 m apart.)
        let pitch = if line { 2 } else { self.pitch };
        let (up, storey, oy) = match y {
            Over(k, o) => (0, k, o),
            Foot(o) => (1, 0, o),
            Top(o) => (2, 0, o),
            Floor(k, o) => (3, k, o),
            End(o) => (4, 0, o),
        };
        let sky = match y {
            Top(_) => r.sky[1],
            Over(k, _) if k > 0 => r.sky[0] + (r.sky[1] - r.sky[0]) * (k as f32 * 4.0 / r.high).min(1.0),
            _ => r.sky[0],
        };
        let step = |v: f32, zero: f32| ((v / 0.005).round() + zero).clamp(0.0, 4095.0) as u32;
        let turn = (r.n.z.atan2(r.n.x).rem_euclid(std::f32::consts::TAU) / std::f32::consts::TAU * 16384.0).round() as u32 & 16383;
        let lean = ((r.lean * 2048.0).round() + 512.0).clamp(0.0, 1023.0) as u32;
        let part = (sky * 63.0).round() as u32 | ((bay + 128) as u32) << 6 | ((storey + 32) as u32) << 14 | way << 20 | (self.three as u32) << 23;
        let uv = [step(ox, 1024.0) | step(z, 200.0) << 12, step(oy, 1024.0) | across << 12 | up << 14 | pitch << 17 | (self.fine as u32) << 19 | (line as u32) << 20 | (r.street as u32) << 21 | self.storey << 22];
        let [large, tall] = self.size;
        self.m.v.push(Vertex {
            pos: (r.foot / vec3(large, tall, large)).to_array(),
            normal: [(turn | lean << 14) as f32, r.half / large, r.high / tall],
            part: [300.0 + matter, part as f32],
            uv: uv.map(|u| u as f32),
        });
    }

    /// From one end of the row to the other.
    fn strip(&mut self, y: [Y; 2], z: [f32; 2], matter: f32, faces: u8) {
        self.brick([From(0.0), To(0.0)], y, z, matter, faces);
    }

    fn small(&mut self, lay: impl FnOnce(&mut Self)) {
        if !self.plain {
            self.fine = true;
            lay(self);
            self.fine = false;
        }
    }

    /// The first storeys the wall may have on the highest houses.
    fn storeys(&self) -> std::ops::Range<i32> {
        if self.bare {
            return 0..0;
        }
        0..(2 + (self.three && !self.plain) as i32).min((self.run.high * 0.35 + 0.5) as i32).max(1)
    }
    fn bays(&self) -> std::ops::Range<i32> {
        let n = ((self.run.half * WIDEST / 4.0).ceil() as i32).clamp(1, 14);
        -n..n
    }
    fn pillars(&self) -> std::ops::RangeInclusive<i32> {
        let n = ((self.run.half * WIDEST / 8.0).ceil() as i32).clamp(1, 8);
        -n..=n
    }
    /// The head of a pillar: at the top of the wall, unless it would cross windows whose places are not known.
    fn head(&self, off: f32) -> Y {
        if self.run.drawn || self.run.matter > 40.0 { Top(off) } else { End(0.0) }
    }
    /// Where what stands over the first storeys begins.
    fn foot(&self, off: f32) -> Y {
        if self.bare { Foot(0.0) } else { End(off) }
    }
    /// Lines over the first storeys, every so many of them, as far as the wall goes on the highest houses.
    fn over(&self, every: i32) -> impl Iterator<Item = i32> + use<> {
        let up = if self.run.street { -8 } else if self.bare { -2 } else { 0 };
        let most = ((self.run.high * 1.4 / 4.0) as i32).min(28);
        (up..most).filter(move |k| k.rem_euclid(every) == 0 && *k != 0)
    }

    /// A window in its bay: the wall round it `thick` metres out, the pane at the back. From `x0` to `x1`, `low` over
    /// the floor to `high` under the next.
    #[allow(clippy::too_many_arguments)]
    fn window(&mut self, k: i32, j: i32, [x0, x1]: [f32; 2], [low, high]: [f32; 2], thick: f32, wall: f32, frame: f32) {
        let y = [Floor(j, low), Floor(j + 1, -high)];
        self.brick([Bay(k, 0.0), Bay(k, x0)], y, [0.0, thick], wall, FRONT | RIGHT);
        self.brick([Bay(k, x1), Bay(k, 4.0)], y, [0.0, thick], wall, FRONT | LEFT);
        self.brick([Bay(k, x0), Bay(k, x1)], y, [0.0, 0.05], PANE, FRONT);
        if self.plain {
            let x = (x0 + x1) * 0.5;
            self.brick([Bay(k, x - 0.04), Bay(k, x + 0.04)], y, [0.05, 0.11], frame, FRONT | SIDES);
        }
        self.small(|m| {
            m.brick([Bay(k, x0), Bay(k, x0 + 0.07)], y, [0.05, 0.11], frame, FRONT | RIGHT);
            m.brick([Bay(k, x1 - 0.07), Bay(k, x1)], y, [0.05, 0.11], frame, FRONT | LEFT);
            m.brick([Bay(k, x0), Bay(k, x1)], [Floor(j, low), Floor(j, low + 0.07)], [0.05, 0.11], frame, FRONT | UP);
            m.brick([Bay(k, x0), Bay(k, x1)], [Floor(j + 1, -high - 0.07), Floor(j + 1, -high)], [0.05, 0.11], frame, FRONT);
        });
    }

    /// What is solid under and over a row of windows; what shuts it at its ends.
    fn solid(&mut self, j: i32, [low, high]: [f32; 2], thick: f32, wall: f32) {
        self.strip([Floor(j, 0.0), Floor(j, low)], [0.0, thick], wall, FRONT | UP | SIDES);
        self.strip([Floor(j + 1, -high), Floor(j + 1, 0.0)], [0.0, thick], wall, FRONT | DOWN | SIDES);
        self.brick([From(0.0), From(0.0)], [Floor(j, low), Floor(j + 1, -high)], [0.0, thick], wall, LEFT);
        self.brick([To(0.0), To(0.0)], [Floor(j, low), Floor(j + 1, -high)], [0.0, thick], wall, RIGHT);
    }

    /// Upright bars every so often along a bay.
    fn bars(&mut self, k: i32, [x0, x1]: [f32; 2], many: i32, y: [Y; 2], z: [f32; 2], matter: f32) {
        for i in 0..many {
            let x = x0 + (x1 - x0) * (i as f32 + 0.5) / many as f32;
            let half = (z[1] - z[0]) * 0.5;
            self.brick([Bay(k, x - half), Bay(k, x + half)], y, z, matter, FRONT | SIDES);
        }
    }

    // ---------------------------------------------------------------- the seven styles

    /// Stone and brown metal: calm bays between stepped pilasters, a moulding under each floor, bars of metal under the windows.
    /// (Not the bronze of the clefts: that one is lit from inside at night.)
    fn cleft(&mut self) {
        let wall = self.run.matter - 0.4;
        const T: f32 = 0.30;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            let hole = [0.85, 0.70];
            self.solid(j, hole, T, wall);
            self.strip([Floor(j + 1, -0.24), Floor(j + 1, 0.0)], [T, T + 0.12], wall, FRONT | CAPS | SIDES);
            self.strip([Floor(j + 1, -0.40), Floor(j + 1, -0.24)], [T, T + 0.06], wall, FRONT | DOWN | SIDES);
            self.strip([Floor(j, 0.77), Floor(j, 0.89)], [T, T + 0.08], wall, FRONT | CAPS | SIDES);
            for k in self.bays() {
                self.window(k, j, [0.75, 3.25], hole, T, wall, METAL);
                self.small(|m| {
                    for x in [1.55, 2.39] {
                        m.brick([Bay(k, x), Bay(k, x + 0.06)], [Floor(j, 0.85), Floor(j + 1, -0.70)], [0.05, 0.12], METAL, FRONT | SIDES);
                    }
                    m.brick([Bay(k, 0.75), Bay(k, 3.25)], [Floor(j, 2.42), Floor(j, 2.48)], [0.05, 0.10], METAL, FRONT | CAPS);
                    if j > 0 {
                        m.bars(k, [1.0, 3.0], 4, [Floor(j, 0.12), Floor(j, 0.70)], [T, T + 0.07], METAL);
                    }
                });
            }
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.42)], [0.0, T + 0.10], wall, FRONT | UP | SIDES);
        for k in self.pillars() {
            self.brick([Line(k, -0.46), Line(k, 0.46)], [Foot(0.0), self.head(-0.30)], [0.0, T + 0.18], wall, FRONT | SIDES | UP);
            self.brick([Line(k, -0.22), Line(k, 0.22)], [Foot(0.0), self.head(-0.05)], [0.0, T + 0.30], wall, FRONT | SIDES | UP);
            self.brick([Line(k, -0.56), Line(k, 0.56)], [Foot(0.0), Foot(0.55)], [0.0, T + 0.38], wall, FRONT | SIDES | UP);
        }
        for k in self.over(2) {
            self.strip([Over(k, -0.20), Over(k, 0.10)], [0.0, 0.26], wall, FRONT | CAPS | SIDES);
            self.strip([Over(k, -0.36), Over(k, -0.20)], [0.0, 0.14], wall, FRONT | DOWN | SIDES);
        }
        if self.run.topped {
            for (y0, y1, z) in [(-1.05, -0.80, 0.16), (-0.80, -0.55, 0.28), (-0.55, -0.24, 0.42)] {
                self.strip([Top(y0), Top(y1)], [0.0, z], wall, FRONT | CAPS | SIDES);
            }
        }
    }

    /// Raw concrete: a deep grid of fins and slabs that keeps the sun out, some of its boxes shut by a cast panel.
    fn carried(&mut self) {
        let wall = self.run.matter - 0.4;
        const D: f32 = 0.86;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            self.strip([Floor(j, 0.0), Floor(j + 1, 0.0)], [0.0, 0.03], wall, FRONT);
            self.strip([Floor(j + 1, -0.24), Floor(j + 1, 0.04)], [0.0, D + 0.10], wall, FRONT | CAPS | SIDES);
            for k in self.bays() {
                self.brick([Bay(k, 0.0), Bay(k, 0.13)], [Floor(j, 0.0), Floor(j + 1, -0.24)], [0.0, D], wall, FRONT | SIDES);
                self.brick([Bay(k, 3.87), Bay(k, 4.0)], [Floor(j, 0.0), Floor(j + 1, -0.24)], [0.0, D], wall, FRONT | SIDES);
                if k.rem_euclid(3) == 1 {
                    // (Shut: a panel cast in ribs, a slit over it.)
                    self.brick([Bay(k, 0.13), Bay(k, 3.87)], [Floor(j, 0.0), Floor(j + 1, -0.85)], [0.0, 0.52], wall, FRONT | UP);
                    self.bars(k, [0.23, 3.77], 6, [Floor(j, 0.12), Floor(j + 1, -0.97)], [0.52, 0.74], wall);
                    continue;
                }
                let y = [Floor(j, 0.10), Floor(j + 1, -0.42)];
                self.brick([Bay(k, 0.30), Bay(k, 3.70)], y, [0.0, 0.06], PANE, FRONT);
                for x in [0.23, 1.42, 2.51, 3.70] {
                    self.brick([Bay(k, x), Bay(k, x + 0.07)], y, [0.03, 0.14], METAL, FRONT | SIDES);
                }
                self.brick([Bay(k, 0.23), Bay(k, 3.77)], [Floor(j + 1, -0.49), Floor(j + 1, -0.42)], [0.03, 0.14], METAL, FRONT | CAPS);
                // A parapet of concrete on the storeys over the first.
                if j > 0 {
                    self.brick([Bay(k, 0.13), Bay(k, 3.87)], [Floor(j, 0.04), Floor(j, 0.92)], [D - 0.24, D - 0.10], wall, FRONT | UP);
                    self.small(|m| m.brick([Bay(k, 0.13), Bay(k, 3.87)], [Floor(j, 1.05), Floor(j, 1.10)], [D - 0.20, D - 0.14], METAL, FRONT | CAPS));
                } else {
                    self.brick([Bay(k, 0.23), Bay(k, 3.77)], [Floor(j, 0.74), Floor(j, 0.80)], [0.03, 0.12], METAL, FRONT | CAPS);
                }
            }
        }
        self.storey = 0;
        for k in self.pillars() {
            self.brick([Line(k, -0.24), Line(k, 0.24)], [self.foot(0.04), self.head(-0.55)], [0.0, 0.50], wall, FRONT | SIDES | UP);
            // (What carries the grid, and the head of the pillar.)
            self.brick([Line(k, -0.34), Line(k, 0.34)], [Top(-0.95), Top(-0.55)], [0.0, 0.66], wall, FRONT | SIDES | CAPS);
        }
        for k in self.over(2) {
            self.strip([Over(k, -0.42), Over(k, 0.08)], [0.0, 0.34], wall, FRONT | CAPS | SIDES);
        }
        if self.run.topped {
            self.strip([Top(-0.55), Top(-0.22)], [0.0, 0.80], wall, FRONT | CAPS | SIDES);
        }
    }

    /// Sheet and concrete, added to over the years, floor after floor: balconies, coolers on their brackets, a duct up the wall.
    fn racks(&mut self) {
        let wall = self.run.matter - 0.4;
        const T: f32 = 0.16;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            let hole = [0.95, 0.95];
            self.solid(j, hole, T, wall);
            self.strip([Floor(j + 1, -0.26), Floor(j + 1, 0.0)], [T, T + 0.12], wall, FRONT | CAPS | SIDES);
            for k in self.bays() {
                self.window(k, j, [0.60, 2.55], hole, T, wall, METAL);
                self.small(|m| m.brick([Bay(k, 1.54), Bay(k, 1.61)], [Floor(j, 0.95), Floor(j + 1, -0.95)], [0.05, 0.12], METAL, FRONT | SIDES));
                // A hood of sheet over the window.
                self.brick([Bay(k, 0.42), Bay(k, 2.73)], [Floor(j + 1, -0.84), Floor(j + 1, -0.79)], [T, T + 0.62], METAL, FRONT | CAPS | SIDES);
                if j > 0 && k.rem_euclid(2) == 0 {
                    self.balcony(k, j, [0.25, 3.0], T, 0.98);
                } else if j == 0 {
                    self.small(|m| {
                        m.bars(k, [0.62, 2.53], 7, [Floor(j, 1.0), Floor(j + 1, -1.0)], [T + 0.02, T + 0.045], METAL);
                        for y in [1.05, 2.0] {
                            m.brick([Bay(k, 0.55), Bay(k, 2.60)], [Floor(j, y), Floor(j, y + 0.04)], [T, T + 0.05], METAL, FRONT | CAPS);
                        }
                    });
                }
                // (One under the other, in every other bay.)
                if k.rem_euclid(2) == 1 {
                    self.cooler(k, j, 3.12, T);
                }
            }
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.30)], [0.0, T + 0.08], wall, FRONT | UP | SIDES);
        for k in self.pillars() {
            self.brick([Line(k, -0.24), Line(k, 0.24)], [Foot(0.0), self.head(-0.40)], [0.0, 0.52], PAINT, FRONT | SIDES | UP);
            // (Its flanges.)
            for i in 0..5 {
                self.brick([Line(k, -0.29), Line(k, 0.29)], [Over(i, 1.30), Over(i, 1.42)], [0.0, 0.57], METAL, FRONT | SIDES | CAPS);
            }
        }
        for k in self.over(1) {
            self.strip([Over(k, -0.18), Over(k, 0.06)], [0.0, 0.20], wall, FRONT | CAPS | SIDES);
        }
        if self.run.topped {
            self.strip([Top(-0.62), Top(-0.24)], [0.0, 0.30], wall, FRONT | CAPS | SIDES);
        }
    }

    /// A balcony before a window: its floor, a front of sheet, a rail.
    fn balcony(&mut self, k: i32, j: i32, [x0, x1]: [f32; 2], from: f32, to: f32) {
        self.brick([Bay(k, x0), Bay(k, x1)], [Floor(j, -0.10), Floor(j, 0.05)], [from, to], PAINT, FRONT | CAPS | SIDES);
        self.brick([Bay(k, x0), Bay(k, x1)], [Floor(j, 0.12), Floor(j, 0.98)], [to - 0.05, to - 0.02], PAINT, FRONT | CAPS);
        self.brick([Bay(k, x0), Bay(k, x0 + 0.03)], [Floor(j, 0.12), Floor(j, 0.98)], [from, to - 0.02], PAINT, SIDES | UP);
        self.brick([Bay(k, x1 - 0.03), Bay(k, x1)], [Floor(j, 0.12), Floor(j, 0.98)], [from, to - 0.02], PAINT, SIDES | UP);
        self.brick([Bay(k, x0 - 0.03), Bay(k, x1 + 0.03)], [Floor(j, 1.04), Floor(j, 1.10)], [to - 0.07, to], METAL, FRONT | CAPS | SIDES);
    }

    /// The outer part of a cooler on two brackets.
    fn cooler(&mut self, k: i32, j: i32, x: f32, from: f32) {
        self.brick([Bay(k, x), Bay(k, x + 0.72)], [Floor(j, 1.10), Floor(j, 1.68)], [from + 0.08, from + 0.42], PAINT, ALL);
        self.small(|m| {
            for i in 0..4 {
                let y = 1.18 + i as f32 * 0.115;
                m.brick([Bay(k, x + 0.06), Bay(k, x + 0.50)], [Floor(j, y), Floor(j, y + 0.035)], [from + 0.42, from + 0.445], METAL, FRONT | CAPS);
            }
            for a in [x + 0.08, x + 0.58] {
                m.brick([Bay(k, a), Bay(k, a + 0.05)], [Floor(j, 1.02), Floor(j, 1.10)], [from, from + 0.44], METAL, FRONT | DOWN | SIDES);
            }
            m.brick([Bay(k, x + 0.62), Bay(k, x + 0.67)], [Floor(j, 0.10), Floor(j, 1.12)], [from, from + 0.05], METAL, FRONT | SIDES);
        });
    }

    /// Works: plates between ribs, girders at each floor, a gangway along the second one, ducts under it.
    fn yards(&mut self) {
        let wall = self.run.matter - 0.4;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            // (A girder: its web, its flanges.)
            self.strip([Floor(j + 1, -0.52), Floor(j + 1, 0.0)], [0.0, 0.16], METAL, FRONT | SIDES);
            self.strip([Floor(j + 1, -0.07), Floor(j + 1, 0.0)], [0.0, 0.38], METAL, FRONT | CAPS | SIDES);
            self.strip([Floor(j + 1, -0.52), Floor(j + 1, -0.45)], [0.0, 0.38], METAL, FRONT | CAPS | SIDES);
            for k in self.bays() {
                let out = if k.rem_euclid(2) == 0 { 0.10 } else { 0.06 };
                if k.rem_euclid(2) == 0 {
                    let hole = [1.35, 1.25];
                    self.brick([Bay(k, 0.0), Bay(k, 4.0)], [Floor(j, 0.0), Floor(j, hole[0])], [0.0, out], wall, FRONT | UP | SIDES);
                    self.brick([Bay(k, 0.0), Bay(k, 4.0)], [Floor(j + 1, -hole[1]), Floor(j + 1, -0.52)], [0.0, out], wall, FRONT | DOWN | SIDES);
                    self.window(k, j, [0.55, 3.45], hole, out, wall, METAL);
                    // (A frame that stands out, bars across.)
                    self.brick([Bay(k, 0.45), Bay(k, 3.55)], [Floor(j + 1, -hole[1]), Floor(j + 1, -hole[1] + 0.08)], [out, out + 0.24], METAL, FRONT | CAPS | SIDES);
                    self.small(|m| m.bars(k, [0.55, 3.45], 3, [Floor(j, hole[0]), Floor(j + 1, -hole[1])], [0.05, 0.14], METAL));
                } else {
                    self.brick([Bay(k, 0.0), Bay(k, 4.0)], [Floor(j, 0.0), Floor(j + 1, -0.52)], [0.0, out], wall, FRONT | SIDES);
                    // A hatch, where one can stand before it.
                    if j < 2 { self.small(|m| {
                        m.brick([Bay(k, 0.85), Bay(k, 1.75)], [Floor(j, 0.80), Floor(j, 2.00)], [out, out + 0.05], PAINT, FRONT | CAPS | SIDES);
                        m.brick([Bay(k, 0.93), Bay(k, 1.67)], [Floor(j, 0.88), Floor(j, 1.92)], [out + 0.05, out + 0.08], PAINT, FRONT | CAPS | SIDES);
                        m.brick([Bay(k, 1.56), Bay(k, 1.60)], [Floor(j, 1.25), Floor(j, 1.55)], [out + 0.08, out + 0.14], METAL, FRONT | CAPS | SIDES);
                    }); }
                }
                for x in [0.0, 2.0] {
                    if x > 0.0 && k.rem_euclid(2) == 0 { continue; }
                    self.brick([Bay(k, x), Bay(k, x + 0.10)], [Floor(j, 0.0), Floor(j + 1, -0.45)], [0.0, 0.30], METAL, FRONT | SIDES);
                }
            }
        }
        if !self.bare {
            // The gangway.
            self.storey = 2;
            self.strip([Floor(1, 0.0), Floor(1, 0.05)], [0.16, 1.12], METAL, FRONT | CAPS | SIDES);
            self.strip([Floor(1, 0.05), Floor(1, 0.17)], [1.09, 1.11], METAL, FRONT | UP);
            self.strip([Floor(1, 1.05), Floor(1, 1.10)], [1.05, 1.10], METAL, FRONT | CAPS);
            self.small(|m| m.strip([Floor(1, 0.60), Floor(1, 0.63)], [1.06, 1.09], METAL, FRONT | CAPS));
            for k in self.bays() {
                for x in [0.03, 2.03] {
                    self.brick([Bay(k, x), Bay(k, x + 0.05)], [Floor(1, 0.05), Floor(1, 1.05)], [1.05, 1.10], METAL, FRONT | SIDES);
                }
                self.brick([Bay(k, 0.0), Bay(k, 0.10)], [Floor(1, -0.20), Floor(1, 0.0)], [0.16, 1.05], METAL, FRONT | DOWN | SIDES);
                self.brick([Bay(k, 0.0), Bay(k, 0.16)], [Floor(1, -0.98), Floor(1, -0.90)], [0.14, 0.62], METAL, FRONT | CAPS | SIDES);
            }
            self.storey = 1;
            self.strip([Floor(1, -0.90), Floor(1, -0.58)], [0.18, 0.56], PAINT, FRONT | CAPS | SIDES);
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.25)], [0.0, 0.34], wall, FRONT | UP | SIDES);
        for k in self.pillars() {
            self.brick([Line(k, -0.06), Line(k, 0.06)], [Foot(0.0), self.head(-0.30)], [0.0, 0.46], METAL, SIDES);
            self.brick([Line(k, -0.24), Line(k, 0.24)], [Foot(0.0), self.head(-0.30)], [0.46, 0.52], METAL, ALL);
        }
        for k in self.over(2) {
            self.strip([Over(k, -0.40), Over(k, 0.0)], [0.0, 0.10], METAL, FRONT | SIDES);
            self.strip([Over(k, -0.05), Over(k, 0.02)], [0.0, 0.30], METAL, FRONT | CAPS | SIDES);
            self.strip([Over(k, -0.42), Over(k, -0.35)], [0.0, 0.30], METAL, FRONT | CAPS | SIDES);
        }
    }

    /// Glass: caps on the joints of the panes, thin and all alike; nothing else but a canopy over the first floor.
    fn panes(&mut self) {
        let stone = self.run.matter > 31.5 && self.run.matter < 40.0;
        let wall = self.run.matter - 0.4;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            let hole = [0.28, 0.48];
            let (back, faces) = if stone { (wall, 0.14) } else { (METAL, 0.10) };
            self.solid(j, hole, faces, back);
            self.strip([Floor(j + 1, -0.05), Floor(j + 1, 0.05)], [0.0, 0.26], METAL, FRONT | CAPS | SIDES);
            for k in self.bays() {
                let y = [Floor(j, hole[0]), Floor(j + 1, -hole[1])];
                self.brick([Bay(k, 0.0), Bay(k, 4.0)], y, [0.0, 0.04], PANE, FRONT);
                for x in [0.0, 2.0] {
                    self.brick([Bay(k, x), Bay(k, x + 0.06)], [Floor(j, 0.0), Floor(j + 1, -0.05)], [0.0, 0.22], METAL, FRONT | SIDES);
                }
                self.small(|m| m.brick([Bay(k, 0.0), Bay(k, 4.0)], [Floor(j, 2.58), Floor(j, 2.63)], [0.04, 0.10], METAL, FRONT | CAPS));
            }
        }
        if !self.bare {
            self.storey = 1;
            self.strip([Floor(1, -0.42), Floor(1, -0.34)], [0.10, 1.12], METAL, FRONT | CAPS | SIDES);
            for k in self.bays() {
                self.brick([Bay(k, 0.0), Bay(k, 0.06)], [Floor(1, -0.34), Floor(1, -0.16)], [0.10, 0.98], METAL, FRONT | UP | SIDES);
            }
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.22)], [0.0, 0.30], METAL, FRONT | UP | SIDES);
        for k in self.pillars() {
            self.brick([Line(k, -0.07), Line(k, 0.07)], [Foot(0.0), self.head(-0.20)], [0.0, 0.38], METAL, FRONT | SIDES | UP);
        }
        if !stone {
            for k in self.bays() {
                for x in [0.0, 2.0] {
                    self.brick([Bay(k, x - 0.03), Bay(k, x + 0.03)], [self.foot(0.0), Top(-0.20)], [0.0, 0.16], METAL, FRONT | SIDES);
                }
            }
        }
        for k in self.over(1) {
            self.strip([Over(k, 0.0), Over(k, 0.09)], [0.0, 0.15], METAL, FRONT | CAPS | SIDES);
        }
        if self.run.topped {
            self.strip([Top(-0.40), Top(-0.20)], [0.0, 0.30], METAL, FRONT | CAPS | SIDES);
        }
    }

    /// Pale shells: wide windows, each in a frame that stands out, long thin ledges, balconies behind slender bars.
    fn shells(&mut self) {
        let wall = self.run.matter - 0.4;
        const T: f32 = 0.24;
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            let hole = [0.55, 0.60];
            self.solid(j, hole, T, wall);
            self.strip([Floor(j + 1, -0.12), Floor(j + 1, 0.0)], [T, T + 0.30], wall, FRONT | CAPS | SIDES);
            for k in self.bays() {
                let (x0, x1) = (0.45, 3.55);
                self.window(k, j, [x0, x1], hole, T, wall, METAL);
                for (a, b) in [(x0 - 0.13, x0), (x1, x1 + 0.13)] {
                    self.brick([Bay(k, a), Bay(k, b)], [Floor(j, hole[0] - 0.13), Floor(j + 1, 0.13 - hole[1])], [T, T + 0.13], wall, FRONT | SIDES);
                }
                self.brick([Bay(k, x0 - 0.13), Bay(k, x1 + 0.13)], [Floor(j, hole[0] - 0.13), Floor(j, hole[0])], [T, T + 0.13], wall, FRONT | CAPS);
                self.brick([Bay(k, x0 - 0.13), Bay(k, x1 + 0.13)], [Floor(j + 1, -hole[1]), Floor(j + 1, 0.13 - hole[1])], [T, T + 0.13], wall, FRONT | CAPS);
                self.small(|m| m.brick([Bay(k, 2.42), Bay(k, 2.47)], [Floor(j, hole[0]), Floor(j + 1, -hole[1])], [0.05, 0.11], METAL, FRONT | SIDES));
            }
        }
        if !self.bare {
            // One long balcony along the second storey.
            self.storey = 2;
            self.strip([Floor(1, -0.16), Floor(1, 0.0)], [T, 1.08], wall, FRONT | CAPS | SIDES);
            self.strip([Floor(1, 1.04), Floor(1, 1.09)], [0.98, 1.05], METAL, FRONT | CAPS | SIDES);
            for k in self.bays() {
                self.small(|m| m.bars(k, [0.0, 4.0], 16, [Floor(1, 0.0), Floor(1, 1.04)], [1.00, 1.025], METAL));
            }
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.30)], [0.0, T + 0.06], wall, FRONT | UP | SIDES);
        for k in self.pillars() {
            self.brick([Line(k, -0.17), Line(k, 0.17)], [Foot(0.0), self.head(-0.10)], [0.0, 0.62], wall, FRONT | SIDES | UP);
        }
        for k in self.over(2) {
            self.strip([Over(k, -0.10), Over(k, 0.04)], [0.0, 0.42], wall, FRONT | CAPS | SIDES);
        }
        if self.run.topped {
            self.strip([Top(-0.50), Top(-0.22)], [0.0, 0.55], wall, FRONT | CAPS | SIDES);
        }
    }

    /// Steel: long upright plates, one before the other by a hand's breadth, straps over their joints, hardly a window.
    fn steel(&mut self) {
        let wall = self.run.matter - 0.4;
        for k in self.bays() {
            let plates = [(0.02, 1.30, 0.07), (1.30, 2.70, 0.15), (2.70, 3.98, 0.07)];
            for &(x0, x1, z) in if self.bare { &[][..] } else { &plates } {
                self.brick([Bay(k, x0), Bay(k, x1)], [Foot(0.0), End(0.0)], [0.0, z], wall, FRONT | SIDES);
            }
            for j in self.storeys() {
                self.storey = j as u32 + 1;
                match k.rem_euclid(3) {
                    0 => {
                        // A slot of glass under its hood.
                        let y = [Floor(j, 1.15), Floor(j, 2.65)];
                        self.brick([Bay(k, 1.64), Bay(k, 2.36)], y, [0.15, 0.17], PANE, FRONT);
                        for x in [1.52, 2.36] {
                            self.brick([Bay(k, x), Bay(k, x + 0.12)], [Floor(j, 1.03), Floor(j, 2.77)], [0.15, 0.34], METAL, FRONT | SIDES | CAPS);
                        }
                        self.brick([Bay(k, 1.64), Bay(k, 2.36)], [Floor(j, 1.03), Floor(j, 1.15)], [0.15, 0.30], METAL, FRONT | CAPS);
                        self.brick([Bay(k, 1.64), Bay(k, 2.36)], [Floor(j, 2.65), Floor(j, 2.77)], [0.15, 0.40], METAL, FRONT | CAPS);
                    }
                    1 if j == 0 && k.rem_euclid(2) == 0 => self.small(|m| {
                        // A hatch.
                        m.brick([Bay(k, 1.62), Bay(k, 2.38)], [Floor(j, 0.70), Floor(j, 1.70)], [0.15, 0.20], PAINT, FRONT | CAPS | SIDES);
                        m.brick([Bay(k, 1.69), Bay(k, 2.31)], [Floor(j, 0.77), Floor(j, 1.63)], [0.20, 0.23], PAINT, FRONT | CAPS | SIDES);
                        m.brick([Bay(k, 2.18), Bay(k, 2.22)], [Floor(j, 1.05), Floor(j, 1.35)], [0.23, 0.28], METAL, FRONT | CAPS | SIDES);
                    }),
                    _ => {}
                }
                self.storey = 0;
            }
            // (A thin rib on the joint between two plates.)
            self.brick([Bay(k, 0.0), Bay(k, 0.05)], [Foot(0.0), Top(-0.25)], [0.0, 0.22], wall, FRONT | SIDES | UP);
        }
        // Straps over the joints, floor by floor.
        for j in self.storeys() {
            self.storey = j as u32 + 1;
            self.strip([Floor(j + 1, -0.09), Floor(j + 1, 0.09)], [0.0, 0.19], wall, FRONT | CAPS | SIDES);
        }
        self.storey = 0;
        self.strip([Foot(0.0), Foot(0.30)], [0.0, 0.26], METAL, FRONT | UP | SIDES);
        if !self.bare {
            self.strip([End(-0.14), End(0.14)], [0.0, 0.30], wall, FRONT | CAPS | SIDES);
        }
        for k in self.pillars() {
            self.brick([Line(k, -0.07), Line(k, 0.07)], [Foot(0.0), self.head(-0.25)], [0.0, 0.48], wall, SIDES);
            self.brick([Line(k, -0.26), Line(k, 0.26)], [Foot(0.0), self.head(-0.25)], [0.40, 0.48], wall, ALL);
        }
        for k in self.over(4) {
            self.strip([Over(k, -0.10), Over(k, 0.10)], [0.0, 0.18], wall, FRONT | CAPS | SIDES);
        }
    }
}

/// Which stretches of the row have the same top (and the same foot), at most a metre apart, none of them nil.
fn alike(rows: &[Option<[f32; 2]>]) -> Vec<(usize, usize, [f32; 2])> {
    let mut out: Vec<(usize, usize, [f32; 2])> = Vec::new();
    for (k, r) in rows.iter().enumerate() {
        let Some([lo, hi]) = *r else { continue };
        match out.last_mut().filter(|o| o.1 == k && (o.2[0] - lo).abs() < 0.6 && (o.2[1] - hi).abs() < 0.6) {
            Some(o) => *o = (o.0, k + 1, [o.2[0].max(lo), o.2[1].min(hi)]),
            None => out.push((k, k + 1, [lo, hi])),
        }
    }
    out
}

/// The heights an upright line at `x` along a wall lies on it, from below, those that touch made one.
fn spans(tris: &[[[f32; 2]; 3]], x: f32) -> Vec<[f32; 2]> {
    let mut out: Vec<[f32; 2]> = Vec::new();
    for t in tris {
        let mut y = [f32::MAX, f32::MIN];
        for e in 0..3 {
            let (a, b) = (t[e], t[(e + 1) % 3]);
            if (a[0] <= x) != (b[0] <= x) {
                let h = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
                y = [y[0].min(h), y[1].max(h)];
            }
        }
        if y[1] > y[0] {
            out.push(y);
        }
    }
    out.sort_by(|a, b| a[0].total_cmp(&b[0]));
    let mut joined: Vec<[f32; 2]> = Vec::new();
    for y in out {
        match joined.last_mut().filter(|j| y[0] < j[1] + 0.03) {
            Some(j) => j[1] = j[1].max(y[1]),
            None => joined.push(y),
        }
    }
    joined
}

/// The way along a wall, to the right for who looks at it.
fn along(n: Vec3) -> Vec3 {
    vec3(n.z, 0.0, -n.x).normalize()
}

/// The walls to dress, those that matter most first.
fn runs(m: &CityMesh, added: &[u32], s: &Shape, [large, tall]: [f32; 2]) -> Vec<Run> {
    // The flat walls: the triangles of each plane.
    let mut planes: HashMap<[i32; 3], Vec<u32>> = HashMap::new();
    let key = |n: Vec3, d: f32| [(n.x * 200.0).round() as i32, (n.z * 200.0).round() as i32, (d * 5.0).round() as i32];
    for (k, t) in s.tris.iter().enumerate() {
        let part = m.v[m.i[3 * k] as usize].part[0];
        if t.n.y.abs() < 0.24 && (part < 37.0 || part.floor() == 39.0 || part.floor() == 43.0) && t.n.length_squared() > 0.5 {
            planes.entry(key(t.n, t.n.dot(t.p[0]))).or_default().push(k as u32);
        }
    }
    let of_plane = |n: Vec3, p: Vec3| {
        let c = key(n, n.dot(p));
        let mut all = Vec::new();
        for a in -1..=1 { for b in -1..=1 { for d in -1..=1 {
            for &k in planes.get(&[c[0] + a, c[1] + b, c[2] + d]).into_iter().flatten() {
                let q = &s.tris[k as usize];
                if q.n.dot(n) > 0.9998 && (q.p[0] - p).dot(n).abs() < 0.02 {
                    all.push(k);
                }
            }
        } } }
        all
    };
    // What serves the roofs is there already (town/dress.rs): by squares of 4 m, corners of it.
    let mut there: HashMap<[i32; 2], Vec<Vec3>> = HashMap::new();
    let square = |p: Vec3| [(p.x / 4.0).floor() as i32, (p.z / 4.0).floor() as i32];
    let mut seen = std::collections::HashSet::new();
    for &k in added.iter().filter(|k| seen.insert(**k)) {
        let p = Vec3::from(m.v[k as usize].pos) * vec3(large, tall, large);
        there.entry(square(p)).or_default().push(p);
    }
    // How much of the sky a wall sees, where a point of it lies in a triangle.
    let light = |tris: &[u32], flat: &[[[f32; 2]; 3]], [x, y]: [f32; 2]| {
        tris.iter().zip(flat).find_map(|(&k, t)| {
            let cross = |a: [f32; 2], b: [f32; 2]| (a[0] - x) * (b[1] - y) - (a[1] - y) * (b[0] - x);
            let w = [cross(t[1], t[2]), cross(t[2], t[0]), cross(t[0], t[1])];
            let all = w[0] + w[1] + w[2];
            (all.abs() > 1e-6 && w.iter().all(|w| w / all >= 0.0)).then(|| (0..3).map(|e| m.v[m.i[3 * k as usize + e] as usize].part[1] * w[e] / all).sum::<f32>())
        })
    };
    let mut out: Vec<(f32, Run)> = Vec::new();
    // The highest roof before a wall that leaves something of it over it.
    let above = |p: Vec3, n: Vec3, top: f32| s.levels(p + n * 0.4).filter(|y| *y > p.y - 0.3 && *y < top - 2.8).reduce(f32::max);
    let mut add = |tris: &[u32], o: Vec3, n: Vec3, x0: f32, x1: f32, floor: Option<f32>, roof: f32, matter: f32| {
        let t = along(n);
        let lean = -n.y / (n.x * n.x + n.z * n.z).sqrt();
        let level = vec3(n.x, 0.0, n.z).normalize();
        let flat: Vec<[[f32; 2]; 3]> = tris.iter().map(|&k| s.tris[k as usize].p.map(|p| [(p - o).dot(t), p.y])).collect();
        let many = (((x1 - x0) / if floor.is_some() { 1.0 } else { 2.0 }).round() as usize).max(1);
        let step = (x1 - x0) / many as f32;
        let at = |x: f32, y: f32| o + t * x + level * (lean * (y - o.y)) + Vec3::Y * (y - o.y);
        // (What stands before it, by the metre along it.)
        let mut kept = vec![f32::MAX; many];
        if let Some(y0) = floor {
            let mut squares: Vec<_> = (0..many).flat_map(|k| { let c = square(at(x0 + step * (k as f32 + 0.5), y0)); (-1..=1).flat_map(move |a| (-1..=1).map(move |b| [c[0] + a, c[1] + b])) }).collect();
            squares.sort_unstable();
            squares.dedup();
            for p in squares.iter().filter_map(|c| there.get(c)).flatten() {
                let (x, z, y) = ((*p - o).dot(t), (*p - o).dot(level), p.y - y0);
                // (Cables along its foot may stay.)
                if (-0.05..1.0).contains(&z) && y > 0.65 && y < 60.0 {
                    let k = ((x - x0) / step).floor();
                    for j in [k - 0.45, k + 0.45] {
                        if j >= 0.0 && (j as usize) < many { kept[j as usize] = kept[j as usize].min(y0 + (y - 0.5).max(0.0)); }
                    }
                }
            }
        }
        let rows: Vec<Option<[f32; 2]>> = (0..many)
            .map(|k| {
                let x = x0 + step * (k as f32 + 0.5);
                let all = spans(&flat, x + 0.0137);
                let [lo, hi] = match floor {
                    Some(y) => [y, all.iter().find(|a| a[0] < y + 0.1 && a[1] > y + 0.5)?[1]],
                    None => {
                        let best = all.iter().map(|a| [a[0].max(3.0), a[1].min(260.0)]).max_by(|a, b| (a[1].min(120.0) - a[0].max(20.0)).total_cmp(&(b[1].min(120.0) - b[0].max(20.0))))?;
                        // (A roof may meet it that is no part of it.)
                        [above(at(x, best[0]), level, best[1]).unwrap_or(best[0]), best[1]]
                    }
                };
                let mut hi = hi.min(kept[k]);
                let mut y = lo + 1.2;
                let mut far = 2.0;
                while y < hi {
                    if !s.wall(at(x, y), n) {
                        hi = y - 0.6;
                        break;
                    }
                    y += far;
                    far = (far * 1.4).min(9.0);
                }
                (hi - lo > 2.8).then_some([lo, hi])
            })
            .collect();
        for (a, b, [lo, hi]) in alike(&rows) {
            let half = (b - a) as f32 * step * 0.5;
            let x = x0 + step * a as f32 + half;
            let foot = at(x, lo);
            let street = floor.is_none() && above(foot, level, hi).is_none();
            if half < 2.4 || street && (hi - lo < 14.0 || half < 5.0) {
                continue;
            }
            // (That roof has had its turn.)
            if floor.is_none() && !street && out.iter().any(|(_, r)| !r.street && r.n.dot(level) > 0.999 && (r.foot.y - lo).abs() < 0.3 && (r.foot - foot).dot(level).abs() < 0.1 && (r.foot - foot).dot(t).abs() < r.half + half) {
                continue;
            }
            // (Whether the texture has its bays where the middle of the building says.)
            let drawn = tris.iter().take(4).all(|&k| {
                let v = &m.v[m.i[3 * k as usize] as usize];
                (v.uv[0] * large - Vec3::from(v.pos).dot(t) * large).abs() < 0.05
            });
            let topped = !s.wall(at(x, hi + 0.4), n);
            let (long, y) = (half * 2.0, lo.max(1.0));
            let sky = [if !street { lo + (hi - lo).min(8.0) * 0.5 } else { 88f32.clamp(lo + 0.5, hi - 0.5) }, hi - 0.5].map(|y| {
                let some: Vec<f32> = [-0.6, -0.2, 0.2, 0.6].iter().filter_map(|k| light(tris, &flat, [x + half * k, y])).collect();
                if some.is_empty() { 0.5 } else { some.iter().sum::<f32>() / some.len() as f32 }
            });
            // (Under a roof, in the dark, nobody sees it.)
            if sky[0] < 0.03 {
                continue;
            }
            let score = match street {
                false => roof + sky[0].min(0.35) * 14.0 + long.min(50.0) / 14.0 + (hi - lo).min(20.0) / 12.0 - ((35.0 - y).max(0.0) * 2.0 + (y - 120.0).max(0.0)) / 25.0,
                true => sky[0].min(0.35) * 10.0 + long.min(60.0) / 20.0 + (hi.min(120.0) - lo.max(40.0)) / 40.0 - 100.0,
            };
            out.push((score, Run { foot, n: level, lean, half: half - 0.05, high: hi - lo, sky, matter, street, topped, drawn }));
        }
    };
    let (feet, _) = dress::sides(m, s);
    for l in dress::sorted(dress::lines(&feet[1], false)) {
        let long = l.long();
        if long < 4.5 || l.matter >= 37.0 && l.matter != 39.0 && l.matter != 43.0 {
            continue;
        }
        let n = -dress::outward(l.p[0], l.p[1]);
        let o = (l.p[0] + l.p[1]) * 0.5;
        add(&of_plane(n, o), o, n, -long * 0.5, long * 0.5, Some(o.y), l.sky, l.matter);
    }
    let area = |k: u32| { let p = s.tris[k as usize].p; 0.5 * (p[1] - p[0]).cross(p[2] - p[0]).length() };
    let mut walls: Vec<_> = planes.iter().filter(|(_, t)| t.iter().map(|&k| area(k)).sum::<f32>() > 90.0 && t.iter().any(|&k| s.tris[k as usize].p.iter().any(|p| p.y > 30.0))).map(|(k, t)| (*k, t[0])).collect();
    walls.sort_unstable();
    let mut done = std::collections::HashSet::<u32>::new();
    for (_, first) in walls {
        if done.contains(&first) {
            continue;
        }
        let t = &s.tris[first as usize];
        let all = of_plane(t.n, t.p[0]);
        done.extend(&all);
        let (o, way) = (t.p[0], along(t.n));
        let (mut lo, mut hi) = (f32::MAX, f32::MIN);
        for &k in &all {
            for q in s.tris[k as usize].p {
                let x = (q - o).dot(way);
                (lo, hi) = (lo.min(x), hi.max(x));
            }
        }
        let matter = m.v[m.i[3 * first as usize] as usize].part[0].floor();
        if all.iter().map(|&k| area(k)).sum::<f32>() > 260.0 && hi - lo > 10.0 && matter != 39.0 {
            add(&all, o, t.n, lo, hi, None, 0.0, matter);
        }
    }
    out.sort_by(|a, b| b.0.total_cmp(&a.0));
    out.into_iter().map(|r| r.1).collect()
}

/// `dressed`: how many corners of triangles there were before the roofs got their machines, which stand clear of the walls.
pub fn fit(m: &mut CityMesh, kind: CityForm, style: Style, dressed: usize) {
    let size = natural(kind);
    // (The walls are looked for in the building alone.)
    let bare = m.i.chunks_exact(3).position(|t| { let p = m.v[t[0] as usize].part[0]; (p - p.round()).abs() > 0.3 }).map_or(m.i.len(), |k| 3 * k);
    let added = m.i.split_off(bare);
    let s = Shape::new(m, size);
    let all = runs(m, &added[..dressed.saturating_sub(bare)], &s, size);
    m.i.extend(added);
    let from = m.i.len() / 3;
    for run in &all {
        let spent = m.i.len() / 3 - from;
        let most = if run.street { MOST } else { ROOFS };
        if spent + 150 > most {
            continue;
        }
        // (Only what is drawn in bays has a place for them.)
        if run.matter == 43.0 && style != Style::Panes {
            continue;
        }
        let (v, i) = (m.v.len(), m.i.len());
        let pitch = if matches!(run.matter as i32, 30 | 32) { 1 } else { 0 };
        for tier in (spent > FINE) as u8 + (spent > PLAIN) as u8..3 {
            let mut mason = Mason { m: &mut *m, size, run, storey: 0, fine: false, plain: tier > 0, bare: tier > 1, three: !matches!(style, Style::Carried | Style::Panes), pitch };
            match style {
                Style::Cleft => mason.cleft(),
                Style::Carried => mason.carried(),
                Style::Racks => mason.racks(),
                Style::Yards => mason.yards(),
                Style::Panes => mason.panes(),
                Style::Shells => mason.shells(),
                Style::Steel => mason.steel(),
            }
            if m.i.len() / 3 - from <= most {
                break;
            }
            m.v.truncate(v);
            m.i.truncate(i);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{CITY_FORMS, meshes};

    /// Within the budget, what is told stays whole in a float, and it belongs to a wall of the building.
    #[test]
    fn walls_get_fronts() {
        for style in Style::ALL {
            let (mut most, mut sum, mut many, mut bytes, mut took) = (0, 0, 0, 0, 0.0);
            for kind in CITY_FORMS.into_iter().filter(|k| dress::takes(*k) && crate::flora_city::is_built(*k as usize, style)) {
                let [mut m, ..] = meshes(kind, style);
                crate::town::rounds::smooth(&mut m, kind, style);
                dress::dress(&mut m, kind, style);
                let (v, i) = (m.v.len(), m.i.len());
                let start = std::time::Instant::now();
                let dressed = m.i.len();
                fit(&mut m, kind, style, dressed);
                took += start.elapsed().as_secs_f64() * 1e3;
                let more = (m.i.len() - i) / 3;
                (most, sum, many, bytes) = (more.max(most), sum + more, many + (more > 500) as usize, bytes + (m.v.len() - v) * size_of::<Vertex>() + more * 12);
                assert!(more <= MOST, "{style:?} {kind:?}: {more}");
                assert!(m.i[i..].iter().all(|k| (v..m.v.len()).contains(&(*k as usize))));
                for q in &m.v[v..] {
                    assert!(q.part[0] > 329.0 && [q.part[1], q.uv[0], q.uv[1], q.normal[0]].iter().all(|x| x.fract() == 0.0 && (0.0..16_777_216.0).contains(x)));
                    assert!(q.pos[0].abs() < 0.501 && q.pos[2].abs() < 0.501 && q.pos[1] > 0.0 && q.pos[1] + q.normal[2] < 1.01, "{style:?} {kind:?}: {q:?}");
                }
            }
            println!("{style:?}: {most} at most, {sum} in all, {many} dressed, {} MB, {took:.0} ms on one thread", bytes >> 20);
            assert!(many > 30);
        }
    }
}
