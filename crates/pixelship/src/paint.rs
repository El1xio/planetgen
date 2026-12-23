//! The painter: armour plates laid over dark machinery, then the fittings, pixel by pixel.
//! Every pixel keeps a material, a height and a shade; the colours come last, from ramps of a
//! few steps, once the high parts have thrown their shadow on the low ones.

use crate::mask::{Depth, Mask, Pt};
use crate::rng::{Rng, hash, noise};

pub type Rgb = [u8; 3];

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u8)]
pub enum Mat {
    Void,
    /// Armour, its second tone, the colour of the yard, painted marks.
    Prime,
    Second,
    Accent,
    Mark,
    /// Dark machinery, bare metal, glass, flight deck.
    Mech,
    Metal,
    Glass,
    Deck,
}
const MATS: usize = 9;

#[derive(Clone, Copy, Debug)]
pub struct Palette {
    pub prime: Rgb,
    pub second: Rgb,
    pub accent: Rgb,
    pub mark: Rgb,
    pub mech: Rgb,
    pub metal: Rgb,
    pub glass: Rgb,
    pub deck: Rgb,
    pub flame: Rgb,
    pub light: Rgb,
}

#[derive(Clone, Copy)]
struct Cell {
    mat: Mat,
    z: f32,
    lv: f32,
    raw: Option<Rgb>,
}

#[derive(Clone, Copy, Debug)]
pub struct Engine {
    pub x: f32,
    pub y: f32,
    pub w: f32,
}

/// How a yard cuts its armour.
#[derive(Clone, Copy)]
pub struct Plating {
    /// Where the lengthwise cuts run, as a share of the half width.
    pub lanes: &'static [f32],
    /// Length of a plate in pixels, on a 300 pixel ship.
    pub plate: (f32, f32),
    /// Slope of the crosswise cuts: 0 straight, 1 a chevron at 45°.
    pub slope: f32,
    /// Chance that a cut opens on the machinery, and how wide.
    pub open: f32,
    pub gap: f32,
    /// Chance of a plate in the second tone; how far the plates differ.
    pub second: f32,
    pub uneven: f32,
    /// Roundness of the body.
    pub round: f32,
    /// Small fittings per plate area.
    pub fittings: f32,
}

pub struct Paint {
    ox: i32,
    oy: i32,
    pub w: i32,
    pub h: i32,
    cells: Vec<Cell>,
    /// Shape of the ship; the same for all its variants.
    pub major: Rng,
    /// Small differences and details.
    pub minor: Rng,
    pub wobble: f32,
    pub engines: Vec<Engine>,
    pub len: f32,
    /// Manners of the bridge: material of its cap, sensor domes, a smooth shape.
    pub cap: Mat,
    pub domes: bool,
    pub sleek: bool,
    /// Places for fighters on the decks.
    pub pads: Vec<(f32, f32, f32)>,
    pub pal: Palette,
    seed: u32,
}

impl Paint {
    pub fn new(len: f32, major: u64, minor: u64, wobble: f32, pal: Palette) -> Self {
        let r = (len * 0.75) as i32 + 30;
        let top = (len * 0.15) as i32 + 12;
        let (w, h) = (2 * r + 1, (len * 1.3) as i32 + 2 * top);
        Paint {
            ox: r,
            oy: top,
            w,
            h,
            cells: vec![Cell { mat: Mat::Void, z: -99.0, lv: 0.0, raw: None }; (w * h) as usize],
            major: Rng::new(major),
            minor: Rng::new(minor),
            wobble,
            engines: Vec::new(),
            len,
            pads: Vec::new(),
            cap: Mat::Mark,
            domes: true,
            sleek: false,
            pal,
            seed: minor as u32 ^ (minor >> 32) as u32,
        }
    }

    #[inline]
    fn at(&self, x: i32, y: i32) -> Option<usize> {
        let (i, j) = (x + self.ox, y + self.oy);
        (i >= 0 && j >= 0 && i < self.w && j < self.h).then(|| (j * self.w + i) as usize)
    }

    #[inline]
    pub fn put(&mut self, x: i32, y: i32, z: f32, mat: Mat, lv: f32) {
        if let Some(i) = self.at(x, y) {
            if z >= self.cells[i].z {
                self.cells[i] = Cell { mat, z, lv, raw: None };
            }
        }
    }

    pub fn glow(&mut self, x: i32, y: i32, c: Rgb) {
        if let Some(i) = self.at(x, y) {
            if self.cells[i].mat != Mat::Void {
                self.cells[i].raw = Some(c);
            }
        }
    }

    fn shade(&mut self, x: i32, y: i32, d: f32) {
        if let Some(i) = self.at(x, y) {
            self.cells[i].lv += d;
        }
    }

    pub fn mat(&self, x: i32, y: i32) -> Mat {
        self.at(x, y).map_or(Mat::Void, |i| self.cells[i].mat)
    }

    pub fn height(&self, x: i32, y: i32) -> f32 {
        self.at(x, y).map_or(-99.0, |i| self.cells[i].z)
    }

    /// Outermost pixel of the ship on a row, to the right of the axis.
    pub fn edge(&self, y: f32) -> Option<f32> {
        (0..=self.ox).rev().find(|x| matches!(self.mat(*x, y as i32), Mat::Prime | Mat::Second | Mat::Mark)).map(|x| x as f32)
    }

    /// A length given for a 300 pixel ship.
    pub fn s(&self, v: f32) -> f32 {
        scaled(self.len, v)
    }

    /// A proportion of the ship: drawn by its shape, nudged by its variant.
    pub fn v(&mut self, a: f32, b: f32) -> f32 {
        let m = self.major.range(a, b);
        let e = (b - a) * 0.5 * self.wobble;
        m + self.minor.range(-e, e)
    }

    /// Outline given in shares of the length, brought to pixels and nudged by the variant.
    pub fn outline(&mut self, p: &[Pt]) -> Vec<Pt> {
        let (l, k) = (self.len, self.wobble);
        p.iter()
            .map(|q| {
                let a = self.minor.range(-0.07, 0.07) * k;
                let b = self.minor.range(-0.007, 0.007) * k;
                (q.0 * l * (1.0 + a), (q.1 + b) * l)
            })
            .collect()
    }

    /// Notches and steps along the long straight edges.
    pub fn notched(&mut self, p: &[Pt], much: f32) -> Vec<Pt> {
        let mut out = vec![p[0]];
        for s in p.windows(2) {
            let (a, b) = (s[0], s[1]);
            let (dx, dy) = (b.0 - a.0, b.1 - a.1);
            let len = dx.hypot(dy);
            let unit = self.s(26.0).max(9.0);
            if dy > unit * 1.5 && dy > dx.abs() * 2.0 && self.major.chance(much) {
                let n = ((len / unit / 3.0) as i32).clamp(1, 3);
                for i in 0..n {
                    let t0 = (i as f32 + self.major.range(0.15, 0.4)) / n as f32;
                    let t1 = t0 + (unit * self.major.range(0.6, 1.3) / len).min(0.5 / n as f32);
                    let d = scaled(self.len, self.major.pick(&[-3.5, -5.0, 3.0])).round().min(a.0.min(b.0) * 0.4);
                    let q = |t: f32, o: f32| (a.0 + dx * t + o, a.1 + dy * t);
                    let c = d.abs() / len;
                    out.extend([q(t0, 0.0), q(t0 + c, d), q(t1, d), q(t1 + c, 0.0)]);
                }
            }
            out.push(b);
        }
        out
    }

    // ---------------------------------------------------------------- surfaces

    /// Dark machinery: boxes, pipes, a few live lamps.
    pub fn greeble(&mut self, m: &Mask, z: f32) {
        let k = self.seed;
        m.each(|x, y| {
            let edge = !(m.get(x - 1, y) && m.get(x + 1, y) && m.get(x, y - 1) && m.get(x, y + 1));
            self.put(x, y, z, Mat::Mech, if edge { -4.5 } else { -2.4 + hash(x, y, k) * 0.9 });
        });
        let area = m.area() as f32;
        let spot = |p: &mut Paint| (m.x0 + (p.minor.f() * m.w as f32) as i32, m.y0 + (p.minor.f() * m.h as f32) as i32);
        for _ in 0..(m.w * m.h / 13) {
            let (x, y) = spot(self);
            let (w, h) = (self.minor.int(1, 5), self.minor.int(1, 5));
            let l = self.minor.pick(&[-1.6, -0.6, 0.2, 0.9]);
            for j in 0..=h {
                for i in 0..=w {
                    let (a, b) = (x + i, y + j);
                    if m.get(a, b) && m.get(a + 1, b) && m.get(a - 1, b) && self.mat(a, b) == Mat::Mech && self.height(a, b) == z {
                        let v = if i == w || j == h { -3.6 } else if j == 0 { l + 1.0 } else { l };
                        self.put(a, b, z, Mat::Mech, v);
                    }
                }
            }
        }
        for _ in 0..(m.w * m.h / 260) {
            let (x, y) = spot(self);
            let (n, across) = (self.minor.int(6, 26), self.minor.chance(0.3));
            for i in 0..n {
                let (a, b) = if across { (x + i, y) } else { (x, y + i) };
                if !m.get(a, b) || self.height(a, b) != z {
                    break;
                }
                let v = if i % 6 == 5 { -0.4 } else { 1.7 };
                self.put(a, b, z, Mat::Mech, v);
                let (c, d) = if across { (a, b + 1) } else { (a + 1, b) };
                if m.get(c, d) && self.height(c, d) == z {
                    self.put(c, d, z, Mat::Mech, -3.6);
                }
            }
        }
        for _ in 0..(area / 75.0) as i32 {
            let (x, y) = spot(self);
            if m.get(x, y) && self.height(x, y) == z {
                let c = self.minor.pick(&[self.pal.light, self.pal.light, [208, 152, 84], [176, 190, 196], [80, 120, 150]]);
                let f = self.minor.range(0.45, 0.95);
                self.glow(x, y, c.map(|v| (v as f32 * f) as u8));
            }
        }
    }

    /// One plain bevelled piece.
    pub fn block(&mut self, m: &Mask, z: f32, mat: Mat, lv: f32) {
        let d = m.depth();
        let k = self.seed;
        m.each(|x, y| {
            let v = bevel(&d, x, y).unwrap_or_else(|| (noise(x as f32, y as f32, 5.0, k) - 0.5) * 0.6);
            self.put(x, y, z, mat, v + if d.get(x, y) > 1 { lv } else { 0.0 });
        });
    }

    /// Armour cut into plates over the machinery of a body. `axis`: the body straddles the
    /// axis and its cuts mirror themselves.
    pub fn armour(&mut self, m: &Mask, z: f32, c: &Plating) {
        self.greeble(m, z - 1.6);
        let axis = m.get(0, m.y0 + m.h / 2) || (m.x0 < 0 && m.x0 + m.w > 1 && (m.x0 + m.w / 2).abs() <= 2);
        // Extents of the rows, smoothed so the lengthwise cuts do not copy every notch.
        let rows: Vec<Option<(i32, i32)>> = (0..m.h).map(|j| m.row(m.y0 + j)).collect();
        let ext: Vec<(f32, f32)> = (0..m.h)
            .map(|j| {
                let (mut a, mut b, mut n) = (0.0, 0.0, 0.0);
                for r in (j - 7).max(0)..=(j + 7).min(m.h - 1) {
                    if let Some((l, r)) = rows[r as usize] {
                        (a, b, n) = (a + l as f32, b + r as f32, n + 1.0);
                    }
                }
                if n > 0.0 { (a / n, b / n) } else { (0.0, 0.0) }
            })
            .collect();
        let across = |x: i32, y: i32| {
            let e = ext[(y - m.y0).clamp(0, m.h - 1) as usize];
            if axis { x.abs() as f32 / e.1.max(1.0) } else { (x as f32 - e.0) / (e.1 - e.0).max(1.0) }
        };
        let half = |y: i32| {
            let e = ext[(y - m.y0).clamp(0, m.h - 1) as usize];
            if axis { e.1.max(1.0) } else { (e.1 - e.0).max(1.0) }
        };
        let gap = self.s(c.gap).round().max(1.0);
        let hi_lane = self.s(c.plate.1).max(11.0) * 1.3;
        // Lanes too narrow to hold a plate are dropped.
        let wide = ext.iter().map(|e| if axis { e.1 } else { e.1 - e.0 }).fold(0.0, f32::max);
        let mut lanes: Vec<(f32, f32)> = Vec::new();
        for l in c.lanes {
            let l = l + self.minor.range(-0.04, 0.04);
            let last = lanes.last().map_or(0.0, |v| v.0);
            if (l - last) * wide > 5.0 && (1.0 - l) * wide > 4.0 {
                let g = if self.minor.chance(c.open) { gap } else { 0.0 };
                lanes.push((l, g));
            }
        }
        // The lengthwise cuts step sideways here and there, at 45°.
        let jogs: Vec<Vec<f32>> = lanes
            .iter()
            .map(|_| {
                let (mut v, mut o, mut to) = (Vec::with_capacity(m.h as usize), 0.0f32, 0.0f32);
                let mut left = self.minor.range(hi_lane * 0.3, hi_lane);
                for _ in 0..m.h {
                    left -= 1.0;
                    if left < 0.0 {
                        to = if to == 0.0 { self.minor.pick(&[-1.0, 1.0]) * (wide * self.minor.range(0.07, 0.16)).max(2.0).round() } else { 0.0 };
                        left = self.minor.range(hi_lane * 0.4, hi_lane * 1.2);
                    }
                    o += (to - o).clamp(-1.0, 1.0);
                    v.push(o);
                }
                v
            })
            .collect();
        // Each lane has its own crosswise cuts, some shared with its neighbour.
        let (lo, hi) = (self.s(c.plate.0).max(7.0), self.s(c.plate.1).max(11.0));
        let reach = m.h as f32 + wide * c.slope.abs() * 2.0;
        let mut cuts: Vec<Vec<(f32, f32, f32)>> = Vec::new();
        for i in 0..=lanes.len() {
            let mut v: Vec<(f32, f32, f32)> = Vec::new();
            let mut y = m.y0 as f32 - wide * c.slope.abs() + self.minor.range(lo * 0.4, hi);
            while y < m.y0 as f32 + reach {
                let same = i > 0 && self.minor.chance(0.45);
                let near = if same { cuts[i - 1].iter().map(|c: &(f32, f32, f32)| *c).min_by(|a, b| (a.0 - y).abs().total_cmp(&(b.0 - y).abs())) } else { None };
                let cut = match near {
                    Some(n) if (n.0 - y).abs() < lo && v.last().is_none_or(|l| n.0 - l.0 > lo * 0.6) => n,
                    _ => {
                        let s = if self.minor.chance(0.72) { c.slope } else { 0.0 };
                        (y, s, if self.minor.chance(c.open) { gap } else { 0.0 })
                    }
                };
                v.push(cut);
                y = cut.0 + self.minor.range(lo, hi);
            }
            cuts.push(v);
        }
        let w = m.w + 2;
        let idx = |x: i32, y: i32| ((y - m.y0 + 1) * w + x - m.x0 + 1) as usize;
        let mut lab = vec![0i32; (w * (m.h + 2)) as usize];
        m.each(|x, y| {
            let (u, hw) = (across(x, y), half(y));
            let mut lane = 0;
            for ((l, g), jog) in lanes.iter().zip(&jogs) {
                let d = (u - l) * hw - jog[(y - m.y0) as usize];
                if *g > 0.0 && d.abs() < g * 0.5 {
                    return;
                }
                if d > 0.0 {
                    lane += 1;
                }
            }
            let side = if axis { x.abs() as f32 } else { (x - m.x0) as f32 };
            let mut row = 0;
            for (cy, s, g) in &cuts[lane] {
                let d = y as f32 - (cy + s * side);
                if *g > 0.0 && d.abs() < g * 0.5 {
                    return;
                }
                if d > 0.0 {
                    row += 1;
                }
            }
            lab[idx(x, y)] = 1 + lane as i32 * 512 + row;
        });
        // Bites out of the rim show the machinery.
        for _ in 0..(m.h as f32 / self.s(60.0) * c.open) as i32 {
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let Some((l, r)) = m.row(y) else { continue };
            let (bw, bh) = (scaled(self.len, self.minor.range(2.0, 5.0)) as i32, scaled(self.len, self.minor.range(6.0, 20.0)) as i32);
            if (r - l) < bw * 5 {
                continue;
            }
            for j in 0..bh {
                if let Some((l, r)) = m.row(y + j) {
                    for i in 0..bw - (j == 0 || j == bh - 1) as i32 {
                        for x in if axis { [l + i, r - i] } else { [r - i, r - i] } {
                            lab[idx(x, y + j)] = 0;
                        }
                    }
                }
            }
        }
        // Wells inside the plates do too.
        let inside = m.depth();
        for _ in 0..(m.area() as f32 / self.s(46.0).powi(2) * c.open * 2.2) as i32 {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let (a, b) = (scaled(self.len, self.minor.range(2.0, 6.0)) as i32, scaled(self.len, self.minor.range(5.0, 16.0)) as i32);
            if a < 1 || inside.get(x, y) < a + 4 {
                continue;
            }
            for j in -b..=b {
                for i in -a..=a {
                    let cut = i.abs() - a + j.abs() - b + a.min(b) / 2 + 1;
                    if cut <= 0 && inside.get(x + i, y + j) > 3 {
                        lab[idx(x + i, y + j)] = 0;
                        if axis {
                            lab[idx(-x - i, y + j)] = 0;
                        }
                    }
                }
            }
        }
        // Dark seams: against the outside and the machinery, then once between two plates.
        let mut deep: Vec<i32> = vec![0; lab.len()];
        m.each(|x, y| {
            let l = lab[idx(x, y)];
            if l == 0 {
                return;
            }
            let n = |a: i32, b: i32| lab[idx(a, b)];
            let out = [n(x - 1, y), n(x + 1, y), n(x, y - 1), n(x, y + 1)].contains(&0);
            let inner = if x < 0 && axis { n(x - 1, y) } else { n(x + 1, y) };
            let seam = inner != l || n(x, y + 1) != l;
            deep[idx(x, y)] = if out || seam { 0 } else { 9999 };
        });
        crate::mask::relax(&mut deep, w, m.h + 2);
        let mut depth = Mask::new(m.x0, m.y0, m.w, m.h);
        m.each(|x, y| depth.set(x, y, deep[idx(x, y)] > 0));
        let depth = depth.depth();
        let k = self.seed;
        let mid = m.y0 as f32 + m.h as f32 * 0.5;
        m.each(|x, y| {
            let l = lab[idx(x, y)];
            if l == 0 {
                return;
            }
            let u = across(x, y).clamp(0.0, 1.0);
            let u = if axis { u } else { (u * 2.0 - 1.0).abs() };
            let tone = (hash(l, 7, k) - 0.5) * 2.0 * c.uneven;
            let mat = if hash(l, 3, k) < c.second { Mat::Second } else { Mat::Prime };
            let d = deep[idx(x, y)];
            let body = c.round * (0.55 - 1.5 * u * u) - (y as f32 - mid) / m.h as f32 * 0.7;
            let v = if d == 0 {
                -4.6
            } else if d == 1 {
                // Lit from the front.
                let up = deep[idx(x, y - 1)] == 0;
                let down = deep[idx(x, y + 1)] == 0;
                body + tone + if up { 1.9 } else if down { -1.1 } else { 0.7 }
            } else {
                let grain = (noise(x as f32, y as f32, 7.0, k) - 0.5) * 1.1 + (noise(x as f32, y as f32, 2.4, k + 1) - 0.5) * 0.7;
                body + tone + grain
            };
            self.put(x, y, z, mat, v);
        });
        self.fittings(m, &depth, z, c.fittings);
        self.appliques(m, &depth, z);
    }

    /// Smaller plates bolted on top of the large ones.
    fn appliques(&mut self, m: &Mask, d: &Depth, z: f32) {
        for _ in 0..(m.area() as f32 / self.s(30.0).powi(2)) as i32 {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let r = d.get(x, y);
            if r < 5 || self.height(x, y) != z {
                continue;
            }
            let a = (r - 2).min(scaled(self.len, self.minor.range(4.0, 11.0)) as i32) as f32;
            let b = a * self.minor.range(0.8, 2.2);
            let (x, y, t) = (x as f32, y as f32, self.minor.range(0.3, 0.9));
            let q = match self.minor.int(0, 2) {
                0 => Mask::chamfer(x - a, y - b, x + a, y + b, a * t),
                1 => Mask::poly(&[(x - a * t, y - b), (x + a * t, y - b), (x + a, y + b * 0.5), (x + a * 0.5, y + b), (x - a * 0.5, y + b), (x - a, y + b * 0.5)]),
                _ => Mask::poly(&[(x - a, y - b), (x + a, y - b * t), (x + a, y + b), (x - a, y + b * t)]),
            };
            let mut fits = true;
            q.each(|i, j| fits &= d.get(i, j) > 1 && self.height(i, j) == z);
            if !fits || q.area() < 24 {
                continue;
            }
            let second = self.minor.chance(0.3);
            self.block(&q, z + 0.7, if second { Mat::Second } else { Mat::Prime }, 0.35);
            // The body's own shading carries on under it.
            let e = q.depth();
            if a > 4.0 {
                let kind = self.minor.int(0, 3);
                q.each(|i, j| {
                    let k = e.get(i, j);
                    if (kind == 0 && k == 4) || (kind == 1 && k > 2 && (j - q.y0) % 4 == 0) || (kind == 2 && k > 3 && (i - q.x0 - q.w / 2).abs() < 1) {
                        self.shade(i, j, -2.2);
                    }
                });
            }
        }
    }

    /// Panel lines, hatches, vents and rivets, where the plates leave room.
    fn fittings(&mut self, m: &Mask, d: &Depth, z: f32, much: f32) {
        let mut used = Mask::new(m.x0, m.y0, m.w, m.h);
        let n = (m.area() as f32 / 70.0 * much) as i32;
        for _ in 0..n {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let r = d.get(x, y);
            if r < 3 || used.get(x, y) || self.height(x, y) != z {
                continue;
            }
            let big = r.min(self.s(9.0) as i32 + 2);
            let line = |p: &mut Paint, x: i32, y: i32| {
                if d.get(x, y) > 1 && p.height(x, y) == z {
                    p.shade(x, y, -2.2);
                    if d.get(x, y + 1) > 1 {
                        p.shade(x, y + 1, 0.5);
                    }
                }
            };
            match self.minor.int(0, 9) {
                // A line with a 45° jog, from edge to edge.
                0..=3 => {
                    let (jog, at) = (self.minor.int(-4, 4), self.minor.int(1, 8));
                    let long = self.minor.chance(0.65);
                    for dir in [-1, 1] {
                        let mut o = 0;
                        for i in 0..60 {
                            if dir > 0 && i > at && o != jog {
                                o += jog.signum();
                            }
                            let (a, b) = if long { (x + o, y + dir * i) } else { (x + dir * i, y + o) };
                            if d.get(a, b) < 2 || used.get(a, b) {
                                break;
                            }
                            line(self, a, b);
                            used.set(a, b, true);
                        }
                    }
                }
                // An access hatch with cut corners.
                4 | 5 if big >= 4 => {
                    let (a, b) = (self.minor.int(2, big - 1), self.minor.int(2, big - 1));
                    let cut = a.min(b) / 2;
                    let lit = self.minor.pick(&[0.0, 0.5, -0.5]);
                    for j in -b..=b {
                        for i in -a..=a {
                            let c = i.abs() - a + j.abs() - b + cut;
                            if c > 0 || used.get(x + i, y + j) {
                                continue;
                            }
                            if i.abs() == a || j.abs() == b || c == 0 {
                                line(self, x + i, y + j);
                            } else {
                                self.shade(x + i, y + j, lit);
                            }
                        }
                    }
                    for j in -b - 1..=b + 1 {
                        for i in -a - 1..=a + 1 {
                            used.set(x + i, y + j, true);
                        }
                    }
                }
                // A grille.
                6 | 7 if big >= 3 => {
                    let (a, rows) = (self.minor.int(1, big - 1).min(4), self.minor.int(2, big.max(2)).min(5));
                    for j in 0..rows {
                        for i in -a..=a {
                            if d.get(x + i, y + j * 2) > 1 && !used.get(x + i, y + j * 2) {
                                self.shade(x + i, y + j * 2, -3.4);
                                self.shade(x + i, y + j * 2 + 1, 0.4);
                            }
                            used.set(x + i, y + j * 2, true);
                            used.set(x + i, y + j * 2 + 1, true);
                        }
                    }
                }
                // Rivets.
                8 => {
                    for i in 0..self.minor.int(2, 5) {
                        if d.get(x, y + i * 2) > 2 {
                            self.shade(x, y + i * 2, -2.6);
                        }
                    }
                }
                _ => {
                    if self.minor.chance(0.35) {
                        let c = self.pal.light;
                        self.shade(x - 1, y, -3.0);
                        self.shade(x + 1, y, -3.0);
                        self.glow(x, y, c);
                    } else {
                        self.shade(x, y, -3.0);
                        self.shade(x + 1, y, -3.0);
                    }
                }
            }
        }
    }

    // ---------------------------------------------------------------- marks

    fn painted(&mut self, x: i32, y: i32, to: Mat, z: f32) {
        if let Some(i) = self.at(x, y) {
            let c = &mut self.cells[i];
            if matches!(c.mat, Mat::Prime | Mat::Second) && c.lv > -3.0 && (c.z - z).abs() < 0.01 {
                c.mat = to;
            }
        }
    }

    /// Bands across a mask, slanted; `n` of them, `w` wide.
    pub fn bands(&mut self, m: &Mask, z: f32, y: f32, w: f32, n: i32, slope: f32, mat: Mat) {
        let mid = if m.get(0, m.y0 + m.h / 2) { 0 } else { m.x0 };
        m.each(|x, j| {
            let t = j as f32 - y - (x - mid).abs() as f32 * slope;
            let i = (t / (w * 1.7)).floor();
            if i >= 0.0 && i < n as f32 && t - i * w * 1.7 < w {
                self.painted(x, j, mat, z);
            }
        });
    }

    /// A line following the rim at `d` pixels, between two heights.
    pub fn trim(&mut self, m: &Mask, z: f32, d: i32, wide: i32, y0: f32, y1: f32, mat: Mat) {
        let e = m.depth();
        m.each(|x, y| {
            if y as f32 >= y0 && y as f32 <= y1 && (d..d + wide).contains(&e.get(x, y)) {
                self.painted(x, y, mat, z);
            }
        });
    }

    /// The armour of a body in the second tone.
    pub fn repaint(&mut self, m: &Mask, z: f32) {
        m.each(|x, y| {
            if let Some(i) = self.at(x, y) {
                if self.cells[i].mat == Mat::Prime && (0.0..1.0).contains(&(self.cells[i].z - z)) {
                    self.cells[i].mat = Mat::Second;
                }
            }
        });
    }

    /// Lit slots along the axis or a side.
    pub fn slots(&mut self, x: i32, y0: i32, y1: i32, step: i32, c: Rgb) {
        for y in (y0..=y1).step_by(step.max(2) as usize) {
            for i in 0..2 {
                self.glow(x, y + i, c);
            }
            self.shade(x, y - 1, -3.0);
            self.shade(x, y + 2, -3.0);
        }
    }

    // ---------------------------------------------------------------- fittings

    fn bar(&mut self, a: Pt, b: Pt, w: f32, z: f32, mat: Mat, lv: f32) {
        let (dx, dy) = (b.0 - a.0, b.1 - a.1);
        let l = dx.hypot(dy).max(0.01);
        let (ux, uy) = (dx / l, dy / l);
        let pad = w as i32 + 2;
        let m = Mask::from_fn(a.0.min(b.0) as i32 - pad, a.1.min(b.1) as i32 - pad, a.0.max(b.0) as i32 + pad, a.1.max(b.1) as i32 + pad, |x, y| {
            let (px, py) = (x as f32 - a.0, y as f32 - a.1);
            let (t, s) = (px * ux + py * uy, (px * uy - py * ux).abs());
            t >= -0.5 && t <= l + 0.5 && s <= w * 0.5
        });
        m.each(|x, y| {
            let (px, py) = (x as f32 - a.0, y as f32 - a.1);
            let s = (px * uy - py * ux).abs();
            let v = if w > 2.0 && s > w * 0.5 - 1.0 { -4.0 } else { lv + if s < 0.6 { 1.2 } else { 0.0 } };
            self.put(x, y, z, mat, v);
        });
    }

    /// Antennas and spikes.
    pub fn spike(&mut self, a: Pt, b: Pt, w: f32, z: f32) {
        self.bar(a, b, w, z, Mat::Metal, -1.6);
    }

    /// A beam between two bodies.
    pub fn strut(&mut self, a: Pt, b: Pt, w: f32, z: f32) {
        self.bar(a, b, w, z, Mat::Mech, 0.8);
        let n = ((b.0 - a.0).hypot(b.1 - a.1) / 4.0) as i32;
        for i in 1..n {
            let t = i as f32 / n as f32;
            let (x, y) = (a.0 + (b.0 - a.0) * t, a.1 + (b.1 - a.1) * t);
            for j in -(w as i32) / 2 + 1..(w as i32 + 1) / 2 {
                let (i, j) = if (b.0 - a.0).abs() > (b.1 - a.1).abs() { (x as i32, y as i32 + j) } else { (x as i32 + j, y as i32) };
                if self.height(i, j) == z {
                    self.shade(i, j, -2.0);
                }
            }
        }
    }

    /// A turret aimed at `ang` (0 ahead, positive to the right).
    pub fn turret(&mut self, x: f32, y: f32, r: f32, ang: f32, barrels: i32) {
        let z = self.height(x as i32, y as i32).max(0.0) + 0.6;
        let ring = if r < 3.6 { Mask::disc(x, y, r + 0.8, r + 0.8) } else { Mask::disc(x, y, r + 1.6, r + 1.6) };
        ring.each(|i, j| {
            let d = ((i as f32 - x).powi(2) + (j as f32 - y).powi(2)).sqrt();
            let v = if d > r + 0.9 { -4.6 } else if d > r - 0.3 { if (i + j) & 1 == 0 { 0.8 } else { -1.6 } } else { -3.0 };
            self.put(i, j, z, Mat::Mech, v);
        });
        let (s, c) = ang.sin_cos();
        let to = |a: f32, b: f32| (x + a * c - b * s, y + a * s + b * c);
        // Forward is -y.
        let gap = if r > 5.0 { 3.0 } else { 2.0 };
        for b in 0..barrels {
            let o = (b as f32 - (barrels - 1) as f32 * 0.5) * gap;
            let tip = -r * 1.9;
            self.bar(to(o, 0.0), to(o, tip), 3.0, z + 0.8, Mat::Metal, 0.6);
            let (tx, ty) = to(o, tip + 0.5);
            self.put(tx.round() as i32, ty.round() as i32, z + 0.9, Mat::Metal, -2.5);
        }
        let k = r * 0.72;
        let body: Vec<Pt> = [(-k * 0.6, -k), (k * 0.6, -k), (k, -k * 0.2), (k * 0.8, k), (-k * 0.8, k), (-k, -k * 0.2)].iter().map(|p| to(p.0, p.1)).collect();
        self.block(&Mask::poly(&body), z + 1.4, if r > 4.4 { Mat::Second } else { Mat::Metal }, if r > 4.4 { 1.3 } else { 0.2 });
        if r > 5.0 {
            let (a, b) = to(0.0, k * 0.35);
            self.put(a.round() as i32, b.round() as i32, z + 1.5, Mat::Prime, -3.0);
        }
    }

    /// A long gun along the ship: segments of barrel, coils, a muzzle.
    pub fn cannon(&mut self, x: f32, y0: f32, y1: f32, w: f32, z: f32, mat: Mat) {
        // Bare barrel, then its jacket in two or three steps, rings, a muzzle brake.
        let long = y1 - y0;
        let steps = self.minor.int(2, 3);
        let from = self.minor.range(0.22, 0.42);
        let every = scaled(self.len, self.minor.range(9.0, 15.0)).max(5.0) as i32;
        let brake = (w * 1.3).max(4.0) as i32;
        let slot = self.minor.chance(0.6);
        for y in y0 as i32..=y1 as i32 {
            let j = y - y0 as i32;
            let t = j as f32 / long;
            let step = if t < from { 0.0 } else { ((t - from) / (1.0 - from) * steps as f32).floor() + 1.0 };
            let muzzle = j < brake;
            let ring = !muzzle && j % every < 2;
            let hw = if muzzle { w * 0.42 + 0.6 } else { w * (0.27 + 0.23 * step / steps as f32) + if ring { 1.0 } else { 0.0 } }.max(1.0);
            let m = if step == 0.0 || ring || muzzle { Mat::Metal } else { mat };
            let e = hw.round() as i32;
            for i in -e..=e {
                let u = i as f32 / (e as f32).max(1.0);
                let v = if i.abs() == e && e > 1 {
                    -4.4
                } else if muzzle && (j == brake - 1 || (j > 1 && j % 3 == 2)) {
                    -3.4
                } else if ring && j % every == 1 || j == 0 {
                    -2.4
                } else {
                    1.9 - 3.2 * u * u - if step > 0.0 && slot && i == 0 && j % every > 3 { 3.4 } else { 0.0 } + if ring { 0.7 } else { 0.0 }
                };
                self.put((x + i as f32).round() as i32, y, z, m, v);
            }
        }
        let c = self.pal.light;
        for j in 0..(w * 0.5).max(2.0) as i32 {
            self.glow(x.round() as i32, y0 as i32 + j, c);
        }
    }

    /// A box of missile tubes.
    pub fn missiles(&mut self, x: f32, y: f32, cols: i32, rows: i32) {
        let z = self.height(x as i32, y as i32).max(0.0) + 0.7;
        let (x0, y0) = (x.round() as i32 - cols * 3 / 2, y.round() as i32 - rows * 3 / 2);
        self.block(&Mask::rect(x0 - 2, y0 - 2, x0 + cols * 3, y0 + rows * 3), z, Mat::Metal, -1.0);
        for j in 0..rows {
            for i in 0..cols {
                let (a, b) = (x0 + i * 3, y0 + j * 3);
                self.put(a, b, z, Mat::Accent, 2.0);
                self.put(a + 1, b, z, Mat::Accent, 0.6);
                self.put(a, b + 1, z, Mat::Accent, -1.5);
                self.put(a + 1, b + 1, z, Mat::Accent, -2.2);
                for q in [(a - 1, b), (a - 1, b + 1), (a, b - 1), (a + 1, b - 1), (a - 1, b - 1)] {
                    self.put(q.0, q.1, z, Mat::Mech, -4.0);
                }
            }
        }
    }

    /// Radiator fins standing out of a side, `out` pixels long.
    pub fn fins(&mut self, x: f32, y: f32, out: f32, h: f32, z: f32) {
        let mut j = 0;
        while (j as f32) < h {
            let m = Mask::rect(x as i32, y as i32 + j, (x + out) as i32, y as i32 + j + 2);
            m.each(|a, b| {
                let v = if b == m.y0 { 0.6 } else if b == m.y0 + 1 { -1.6 } else { -4.0 };
                self.put(a, b, z, Mat::Metal, v - if a == (x + out) as i32 { 1.0 } else { 0.0 });
            });
            j += 4;
        }
        self.bar((x + out * 0.5, y), (x + out * 0.5, y + h), 3.0, z + 0.1, Mat::Mech, 0.0);
    }

    pub fn dome(&mut self, x: f32, y: f32, r: f32, mat: Mat) {
        let z = self.height(x as i32, y as i32).max(0.0) + 1.0;
        Mask::disc(x, y, r + 1.0, r + 1.0).each(|i, j| {
            let (a, b) = ((i as f32 - x) / r, (j as f32 - y) / r);
            let d = a.hypot(b);
            let v = if d > 1.04 { -4.8 } else { 2.2 - 2.6 * (a * a + (b + 0.35).powi(2)) };
            let seam = r > 4.0 && d <= 1.0 && (d - 0.62).abs() < 0.09;
            self.put(i, j, z, mat, v - if seam { 1.6 } else { 0.0 });
        });
    }

    /// A pressure tank or container, rounded across.
    pub fn tank(&mut self, m: &Mask, z: f32, mat: Mat, ribs: i32) {
        let d = m.depth();
        m.each(|x, y| {
            let (l, r) = m.row(y).unwrap_or((x, x));
            let u = (x - l) as f32 / (r - l).max(1) as f32 * 2.0 - 1.0;
            let rib = ribs > 2 && (y - m.y0) % ribs == 0;
            let v = if d.get(x, y) == 1 { -4.6 } else { 1.7 - 3.4 * u * u - if rib { 2.4 } else { 0.0 } + if ribs > 2 && (y - m.y0) % ribs == 1 { 0.8 } else { 0.0 } };
            self.put(x, y, z, mat, v);
        });
    }

    /// The bridge: stepped tower, lit windows ahead.
    pub fn bridge(&mut self, y: f32, w: f32, h: f32, z: f32) {
        self.bridge_at(0.0, y, w, h, z);
    }

    pub fn bridge_at(&mut self, x: f32, y: f32, w: f32, h: f32, z: f32) {
        let base = Mask::poly(&[(x - w * 0.6, y + h * 0.12), (x - w * 0.3, y - h * 0.08), (x + w * 0.3, y - h * 0.08), (x + w * 0.6, y + h * 0.12), (x + w * 0.6, y + h * 0.86), (x + w * 0.35, y + h * 1.08), (x - w * 0.35, y + h * 1.08), (x - w * 0.6, y + h * 0.86)]);
        if self.sleek {
            // An almond of glass in a ring.
            let ring = Mask::disc(x, y + h * 0.46, w * 0.42, h * 0.52);
            self.block(&ring, z + 1.0, Mat::Second, 0.2);
            let eye = Mask::disc(x, y + h * 0.42, w * 0.22, h * 0.34);
            let d = eye.depth();
            eye.each(|i, j| {
                let t = (j as f32 - y) / h;
                let v = if d.get(i, j) == 1 { -4.4 } else { 1.8 - 6.0 * (t - 0.12) + if d.get(i, j) == 2 { 0.8 } else { 0.0 } - if i == x as i32 { 1.4 } else { 0.0 } };
                self.put(i, j, z + 2.0, Mat::Glass, v);
            });
            return;
        }
        self.greeble(&base, z);
        // Lower storey, with lit ports down its sides.
        let kind = self.major.int(0, 2);
        let k = [0.46, 0.36, 0.44][kind as usize];
        let low = Mask::chamfer(x - w * k, y + h * 0.08, x + w * k, y + h * 0.95, w * 0.2);
        self.block(&low, z + 1.0, Mat::Prime, 0.1);
        let side = (w * k) as i32 - 2;
        if side > 3 {
            for j in (y + h * 0.36) as i32..(y + h * 0.8) as i32 {
                if j % 3 == 0 {
                    for q in [-side, side] {
                        self.glow(x as i32 + q, j, self.pal.light);
                    }
                }
            }
        }
        // The tower: a wedge or a cross, darker, stepping up aft.
        let a = w * 0.27;
        let top = match kind {
            0 => Mask::chamfer(x - a, y, x + a, y + h * 0.62, a * 0.6),
            1 => Mask::poly(&[(x - a * 0.5, y - h * 0.02), (x + a * 0.5, y - h * 0.02), (x + a * 0.7, y + h * 0.16), (x + a * 1.9, y + h * 0.26), (x + a * 1.9, y + h * 0.4), (x + a * 0.7, y + h * 0.46), (x + a * 0.6, y + h * 0.7), (x - a * 0.6, y + h * 0.7), (x - a * 0.7, y + h * 0.46), (x - a * 1.9, y + h * 0.4), (x - a * 1.9, y + h * 0.26), (x - a * 0.7, y + h * 0.16)]),
            _ => Mask::poly(&[(x - a * 0.35, y - h * 0.02), (x + a * 0.35, y - h * 0.02), (x + a * 1.1, y + h * 0.3), (x + a * 0.8, y + h * 0.6), (x - a * 0.8, y + h * 0.6), (x - a * 1.1, y + h * 0.3)]),
        };
        self.block(&top, z + 2.0, Mat::Second, 0.5);
        // Windows follow the front edge of the tower.
        let d = top.depth();
        let mut n = 0;
        top.each(|i, j| {
            if d.get(i, j) == 2 && d.get(i, j - 1) == 1 && (j as f32) < y + h * 0.34 {
                self.put(i, j, z + 2.1, Mat::Glass, if (i - x as i32).abs() % 3 == 2 { -2.0 } else { 3.4 });
                n += 1;
            }
        });
        // The white cap of the command post, then hatches and a mast behind it.
        let c = (a * 0.62).max(1.6);
        let cap = Mask::chamfer(x - c, y + h * 0.17, x + c, y + h * 0.17 + (h * 0.2).max(4.0), c * 0.5);
        self.block(&cap, z + 3.0, self.cap, if self.cap == Mat::Mark { -0.4 } else { 1.0 });
        let yy = (y + h * 0.17) as i32 + 1;
        for i in -((c - 1.0) as i32)..=(c - 1.0) as i32 {
            self.put(x as i32 + i, yy + 1, z + 3.1, Mat::Glass, -3.0);
        }
        let mut j = (y + h * 0.45) as i32;
        while (j as f32) < y + h * 0.9 {
            let e = (a * 0.35) as i32;
            for i in -e..=e {
                self.put(x as i32 + i, j, z + 2.1, Mat::Mech, -3.0);
                self.put(x as i32 + i, j + 1, z + 2.1, if i == 0 { Mat::Mark } else { Mat::Metal }, 0.6);
            }
            j += 3 + (h / 22.0) as i32;
        }
        if w > 14.0 && self.domes && kind != 2 {
            let r = (w * 0.08).max(2.0);
            self.dome(x + w * k * 0.72, y + h * 0.8, r, Mat::Mark);
            if x == 0.0 {
                self.dome(x - w * k * 0.72, y + h * 0.8, r, Mat::Mark);
            }
        }
    }

    /// The canopy of a small ship.
    pub fn canopy(&mut self, y0: f32, y1: f32, w: f32, z: f32) {
        let h = y1 - y0;
        let p = [(w * 0.12, y0), (w * 0.4, y0 + h * 0.22), (w * 0.5, y0 + h * 0.5), (w * 0.38, y0 + h * 0.85), (w * 0.18, y1)];
        let m = Mask::sym(&p);
        let d = m.depth();
        m.each(|x, y| {
            let t = (y as f32 - y0) / h;
            let v = if d.get(x, y) == 1 { -4.4 } else { 2.8 - 5.0 * t - if x == 0 && w > 7.0 { 1.5 } else { 0.0 } + if t < 0.35 && x.abs() == 1 { 1.8 } else { 0.0 } };
            let frame = h > 11.0 && d.get(x, y) > 1 && y == (y0 + h * 0.52) as i32;
            self.put(x, y, z, if frame { Mat::Metal } else { Mat::Glass }, if frame { -0.5 } else { v });
        });
    }

    /// Nozzle of a drive, its mouth at `y`.
    pub fn engine(&mut self, x: f32, y: f32, w: f32, z: f32) {
        let h = (w * 1.15).max(4.0);
        let m = Mask::poly(&[(x - w * 0.36, y - h), (x + w * 0.36, y - h), (x + w * 0.52, y - h * 0.3), (x + w * 0.42, y), (x - w * 0.42, y), (x - w * 0.52, y - h * 0.3)]);
        let d = m.depth();
        // Its housing runs up under the hull.
        self.greeble(&Mask::rect((x - w * 0.55).round() as i32, (y - h * 3.4) as i32, (x + w * 0.55).round() as i32, (y - h * 0.8) as i32), z - 0.7);
        m.each(|i, j| {
            let u = (i as f32 - x) / (w * 0.5);
            let ring = (j - (y - h) as i32) % 3 == 0;
            let v = if d.get(i, j) == 1 { -4.4 } else { 0.1 - 2.4 * u * u - if ring { 2.0 } else { 0.0 } };
            self.put(i, j, z, Mat::Metal, v);
        });
        let c = self.pal.flame;
        for i in (x - w * 0.3).ceil() as i32..=(x + w * 0.3).floor() as i32 {
            self.glow(i, y as i32, c.map(|v| (v as f32 * 0.85) as u8));
        }
        self.engines.push(Engine { x, y, w });
    }

    /// Drives side by side centred on `x`.
    pub fn drives(&mut self, x: f32, y: f32, n: i32, w: f32, z: f32) {
        let w = w.max(3.0);
        for i in 0..n {
            let o = (i as f32 - (n - 1) as f32 * 0.5) * (w + 1.0);
            // On the axis, only the right half: the ship is mirrored.
            if x != 0.0 || o >= 0.0 {
                self.engine(x + o, y - o.abs() * 0.25, w, z);
            }
        }
    }

    /// A flight deck: dark plating, lit edges, a centre line, arrows.
    pub fn deck(&mut self, m: &Mask, z: f32) {
        let d = m.depth();
        let k = self.seed;
        let mid = m.x0 + m.w / 2;
        // Nothing bolted on the armour below may stick out through the deck.
        m.each(|x, y| {
            if let Some(i) = self.at(x, y) {
                if self.cells[i].z < z + 0.45 {
                    self.cells[i].z = -9.0;
                }
            }
        });
        m.each(|x, y| {
            let e = d.get(x, y);
            let j = y - m.y0;
            let side = (x - mid).abs();
            let mut v = -0.6 + (noise(x as f32, y as f32, 6.0, k) - 0.5) * 1.2 + (0.5 - j as f32 / m.h as f32) * 1.4;
            if j % 9 == 0 || (side % 7 == 6 && e > 2) {
                v -= 1.1;
            }
            if e == 1 {
                v = -4.8;
            } else if e == 2 {
                v = if j % 4 < 2 { 1.6 } else { -2.6 };
            }
            self.put(x, y, z, Mat::Deck, v);
        });
        let light = self.pal.light;
        for y in m.y0 + 4..m.y0 + m.h - 4 {
            let j = y - m.y0;
            if j % 12 < 6 {
                self.put(mid, y, z, Mat::Mark, -1.0);
            }
            if j % 8 == 0 {
                if let Some((l, r)) = m.row(y) {
                    self.glow(l + 3, y, light);
                    self.glow(r - 3, y, light);
                }
            }
        }
        let a = (m.w / 2 - 6).min(7);
        if a > 1 {
            for n in 0..3 {
                for i in 0..=a {
                    for x in [mid - i, mid + i] {
                        self.put(x, m.y0 + 7 + n * 5 + i, z, Mat::Accent, 0.3);
                        self.put(x, m.y0 + 8 + n * 5 + i, z, Mat::Accent, -0.6);
                    }
                }
            }
        }
    }

    /// A drawn sprite set down on the deck, with its shadow.
    pub fn park(&mut self, s: &crate::Sprite, x: i32, y: i32, z: f32) {
        let (cx, cy) = (s.axis, s.h / 2);
        let solid = |i: i32, j: i32| i >= 0 && j >= 0 && i < s.w && j < s.h && s.rgba[((j * s.w + i) * 4 + 3) as usize] > 0;
        for j in 0..s.h + 3 {
            for i in 0..s.w + 2 {
                let (a, b) = (x + i - cx, y + j - cy);
                if solid(i, j) {
                    let q = ((j * s.w + i) * 4) as usize;
                    self.put(a, b, z, Mat::Metal, 0.0);
                    self.glow(a, b, [s.rgba[q], s.rgba[q + 1], s.rgba[q + 2]]);
                } else if solid(i - 1, j - 2) || solid(i, j - 2) || solid(i - 1, j) {
                    self.shade(a, b, -2.0);
                }
            }
        }
    }

    /// Small machinery along the outside of a body: boxes, fins, antennas.
    pub fn fringe(&mut self, m: &Mask, z: f32, much: f32) {
        let mut y = m.y0 as f32 + m.h as f32 * 0.08;
        let end = m.y0 as f32 + m.h as f32 * 0.94;
        while y < end {
            let h = scaled(self.len, self.minor.range(5.0, 22.0)).max(3.0);
            if self.minor.chance(much) {
                if let (Some(a), Some(b)) = (m.row(y as i32), m.row((y + h) as i32)) {
                    let x = a.1.min(b.1) as f32;
                    let out = (a.1 - b.1).abs() as f32 + scaled(self.len, self.minor.range(2.0, 5.5)).max(1.5);
                    if out < self.s(16.0) + 2.0 {
                        match self.minor.int(0, 3) {
                            0 => self.fins(x, y, out, h, z),
                            1 | 2 => {
                                let q = Mask::chamfer(x - 2.0, y, x + out, y + h, 2.0);
                                self.greeble(&q, z);
                            }
                            _ => {
                                for i in 0..self.minor.int(1, 3) {
                                    let l = scaled(self.len, self.minor.range(5.0, 12.0));
                                    self.spike((x, y + i as f32 * 3.0), (x + l * 0.8, y + l + i as f32 * 3.0), 1.4, z);
                                }
                            }
                        }
                    }
                }
            }
            y += h + scaled(self.len, self.minor.range(2.0, 14.0));
        }
    }

    /// Copies the right side onto the left. What is painted next may break the symmetry.
    pub fn mirror(&mut self) {
        for y in 0..self.h {
            for x in 1..=self.ox {
                self.cells[(y * self.w + self.ox - x) as usize] = self.cells[(y * self.w + self.ox + x) as usize];
            }
        }
        let twins: Vec<Engine> = self.engines.iter().filter(|e| e.x.abs() > 0.5).map(|e| Engine { x: -e.x, ..*e }).collect();
        self.engines.extend(twins);
    }

    // ---------------------------------------------------------------- colours

    pub fn finish(self) -> crate::Sprite {
        let p = &self.pal;
        let ramps: [[Rgb; STEPS]; MATS] = [[0; 3], p.prime, p.second, p.accent, p.mark, p.mech, p.metal, p.glass, p.deck].map(ramp);
        let (mut x0, mut y0, mut x1, mut y1) = (self.w, self.h, 0, 0);
        for y in 0..self.h {
            for x in 0..self.w {
                if self.cells[(y * self.w + x) as usize].mat != Mat::Void {
                    (x0, y0, x1, y1) = (x0.min(x), y0.min(y), x1.max(x), y1.max(y));
                }
            }
        }
        if x1 < x0 {
            (x0, y0, x1, y1) = (self.ox, self.oy, self.ox, self.oy);
        }
        let (w, h) = (x1 - x0 + 1, y1 - y0 + 1);
        let mut rgba = vec![0u8; (w * h * 4) as usize];
        let z = |x: i32, y: i32| if x >= 0 && y >= 0 && x < self.w && y < self.h { self.cells[(y * self.w + x) as usize].z } else { -99.0 };
        for y in y0..=y1 {
            for x in x0..=x1 {
                let c = self.cells[(y * self.w + x) as usize];
                if c.mat == Mat::Void {
                    continue;
                }
                let col = c.raw.unwrap_or_else(|| {
                    // The light comes from ahead: shadows fall towards the stern.
                    let mut dark = 0.0f32;
                    for (i, j, f) in [(0, -1, 1.0), (0, -2, 0.8), (0, -3, 0.5), (-1, 0, 0.55), (1, 0, 0.55), (-1, -1, 0.7), (1, -1, 0.7), (-2, -1, 0.35), (2, -1, 0.35)] {
                        let up = z(x + i, y + j) - c.z;
                        dark = dark.max((up * 0.75).clamp(0.0, 2.2) * f);
                    }
                    let xx = (x - self.ox).abs();
                    let dither = [[-0.07, 0.03], [0.07, -0.03]][(y & 1) as usize][(xx & 1) as usize];
                    let v = c.lv - dark + dither;
                    ramps[c.mat as usize][((v + 5.0).round() as i32).clamp(0, STEPS as i32 - 1) as usize]
                });
                let q = (((y - y0) * w + x - x0) * 4) as usize;
                rgba[q..q + 4].copy_from_slice(&[col[0], col[1], col[2], 255]);
            }
        }
        let engines = self.engines.iter().map(|e| Engine { x: e.x + (self.ox - x0) as f32, y: e.y + (self.oy - y0) as f32, w: e.w }).collect();
        crate::Sprite { w, h, axis: self.ox - x0, rgba, engines, flame: p.flame }
    }
}

/// Shade of an edge pixel or the one next to it; nothing further in.
fn bevel(d: &Depth, x: i32, y: i32) -> Option<f32> {
    match d.get(x, y) {
        0 | 1 => Some(-4.6),
        2 => Some(if d.get(x, y - 1) == 1 { 1.9 } else if d.get(x, y + 1) == 1 { -1.2 } else { 0.7 }),
        _ => None,
    }
}

const STEPS: usize = 11;

/// Eleven steps around a colour: cold and dense in the shade, pale and warm in the light.
fn ramp(c: Rgb) -> [Rgb; STEPS] {
    std::array::from_fn(|i| {
        let t = (i as f32 - 5.0) / 5.0;
        let c = c.map(|v| v as f32);
        let grey = c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
        let v: [f32; 3] = if t < 0.0 {
            let k = (1.0 + t * 0.86).powf(1.15);
            let cold = [grey * 0.55, grey * 0.62, grey * 0.95];
            std::array::from_fn(|j| (c[j] + (cold[j] - c[j]) * -t * 0.32) * k)
        } else {
            let warm = [255.0, 246.0, 226.0];
            std::array::from_fn(|j| c[j] * (1.0 + t * 0.55) + (warm[j] - c[j]) * t * 0.36)
        };
        v.map(|v| v.clamp(0.0, 255.0) as u8)
    })
}

/// A size given for a 300 pixel ship, on another one.
pub fn scaled(len: f32, v: f32) -> f32 {
    v * (len / 300.0).powf(0.55)
}
