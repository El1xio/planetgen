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
    /// Guide lights of the decks, glow of the launch tubes.
    pub strip: Rgb,
    pub hot: Rgb,
}

#[derive(Clone, Copy)]
pub(crate) struct Cell {
    pub(crate) mat: Mat,
    pub(crate) z: f32,
    pub(crate) lv: f32,
    /// How much deeper than `z` it lies, for the shadows only: the floor of a bay.
    pub(crate) low: f32,
    pub(crate) raw: Option<Rgb>,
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

/// A direction on the sheet: `local` gives the distance across and along it.
#[derive(Clone, Copy)]
pub(crate) struct Frame {
    pub x: f32,
    pub y: f32,
    /// Where it opens: 0 ahead, positive to the right.
    pub ang: f32,
}

impl Frame {
    /// Across, and in from the mouth.
    pub fn local(&self, x: f32, y: f32) -> (f32, f32) {
        let (s, c) = self.ang.sin_cos();
        let (dx, dy) = (x - self.x, y - self.y);
        (dx * c + dy * s, -dx * s + dy * c)
    }

    pub fn world(&self, across: f32, along: f32) -> Pt {
        let (s, c) = self.ang.sin_cos();
        (self.x + across * c - along * s, self.y + across * s + along * c)
    }
}

pub struct Paint {
    ox: i32,
    oy: i32,
    pub w: i32,
    pub h: i32,
    pub(crate) cells: Vec<Cell>,
    /// Coloured light received by every pixel.
    pub(crate) lit: Vec<[f32; 3]>,
    /// Shape of the ship; the same for all its variants.
    pub major: Rng,
    /// Small differences and details.
    pub minor: Rng,
    pub wobble: f32,
    pub engines: Vec<Engine>,
    pub len: f32,
    /// Length of the ship whose size of plates and fittings it has: a giant is not made of
    /// giant plates.
    pub grain: f32,
    /// Manners of the bridge: material of its cap, sensor domes.
    pub cap: Mat,
    pub domes: bool,
    /// Splinter camouflage on the skins of aircraft.
    pub camo: bool,
    /// Machinery only where the plates let it show: for the giants, whose rules came later.
    pub thrifty: bool,
    /// Places for fighters on the decks.
    /// Fighters set down.
    pub aboard: u32,
    pub pads: Vec<(f32, f32, f32, f32)>,
    pub pal: Palette,
    pub(crate) seed: u32,
}

impl Paint {
    pub fn new(len: f32, major: u64, minor: u64, wobble: f32, pal: Palette) -> Self {
        let r = (len * if len > 300.0 { 0.58 } else { 0.72 }) as i32 + 30;
        let top = (len * 0.15) as i32 + 12;
        Paint::sized(len, len, [r, top, (len * 1.12) as i32 + 2 * top], major, minor, wobble, pal)
    }

    /// On a sheet reaching `half` pixels to each side, `top` above the nose, `h` high in all.
    pub fn sized(len: f32, grain: f32, [half, top, h]: [i32; 3], major: u64, minor: u64, wobble: f32, pal: Palette) -> Self {
        let r = half;
        let w = 2 * r + 1;
        Paint {
            ox: r,
            oy: top,
            w,
            h,
            cells: vec![Cell { mat: Mat::Void, z: -99.0, lv: 0.0, low: 0.0, raw: None }; (w * h) as usize],
            major: Rng::new(major),
            minor: Rng::new(minor),
            wobble,
            lit: vec![[0.0; 3]; (w * h) as usize],
            engines: Vec::new(),
            len,
            grain,
            aboard: 0,
            pads: Vec::new(),
            cap: Mat::Mark,
            domes: true,
            camo: false,
            thrifty: false,
            pal,
            seed: minor as u32 ^ (minor >> 32) as u32,
        }
    }

    /// A window on a larger ship: corner and size, in the coordinates of the ship.
    pub(crate) fn window([x, y, w, h]: [i32; 4], grain: f32, seed: u64, pal: Palette) -> Self {
        let mut p = Paint::sized(grain, grain, [0, 0, 1], seed, seed ^ 0x5bd1_e995, 0.0, pal);
        p.thrifty = true;
        (p.ox, p.oy, p.w, p.h) = (-x, -y, w, h);
        p.cells = vec![p.cells[0]; w as usize * h as usize];
        p.lit = vec![[0.0; 3]; w as usize * h as usize];
        p
    }

    #[inline]
    pub(crate) fn at(&self, x: i32, y: i32) -> Option<usize> {
        let (i, j) = (x + self.ox, y + self.oy);
        (i >= 0 && j >= 0 && i < self.w && j < self.h).then(|| (j * self.w + i) as usize)
    }

    #[inline]
    pub fn put(&mut self, x: i32, y: i32, z: f32, mat: Mat, lv: f32) {
        if let Some(i) = self.at(x, y) {
            if z >= self.cells[i].z {
                // What is laid well above does not keep the light that fell below it.
                if z > self.cells[i].z + 1.0 {
                    self.lit[i] = [0.0; 3];
                }
                self.cells[i] = Cell { mat, z, lv, low: 0.0, raw: None };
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

    pub(crate) fn shade(&mut self, x: i32, y: i32, d: f32) {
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

    /// Height of the tallest thing under a round fitting, so that it stands on it whole.
    pub(crate) fn seat(&self, x: f32, y: f32, r: f32) -> f32 {
        let mut z = self.height(x as i32, y as i32).max(0.0);
        for k in 0..16 {
            let (s, c) = (k as f32 * std::f32::consts::TAU / 16.0).sin_cos();
            for r in [r, r * 0.5] {
                z = z.max(self.height((x + c * r) as i32, (y + s * r) as i32));
            }
        }
        z
    }

    /// Outermost pixel of the ship on a row, to the right of the axis.
    pub fn edge(&self, y: f32) -> Option<f32> {
        (0..=self.ox).rev().find(|x| matches!(self.mat(*x, y as i32), Mat::Prime | Mat::Second | Mat::Mark)).map(|x| x as f32)
    }

    /// A length given for a 300 pixel ship.
    pub fn s(&self, v: f32) -> f32 {
        scaled(self.grain, v)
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
                    let d = scaled(self.grain, self.major.pick(&[-3.5, -5.0, 3.0])).round().min(a.0.min(b.0) * 0.4);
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

    /// Dark machinery: boxes, fans, thick pipes, a few live lamps.
    pub fn greeble(&mut self, m: &Mask, z: f32) {
        let k = self.seed;
        m.each(|x, y| {
            let edge = !(m.get(x - 1, y) && m.get(x + 1, y) && m.get(x, y - 1) && m.get(x, y + 1));
            self.put(x, y, z, Mat::Mech, if edge { -4.8 } else { -2.8 + hash(x, y, k) * 0.7 });
        });
        let g = self.s(1.0).clamp(1.0, 2.6);
        let area = m.area() as f32;
        let whole = (m.w * m.h) as f32;
        let spot = |p: &mut Paint| (m.x0 + (p.minor.f() * m.w as f32) as i32, m.y0 + (p.minor.f() * m.h as f32) as i32);
        let cell = |p: &mut Paint, a: i32, b: i32, v: f32| {
            if m.get(a, b) && m.get(a + 1, b) && m.get(a - 1, b) && m.get(a, b + 1) && m.get(a, b - 1) && p.height(a, b) == z {
                p.put(a, b, z, Mat::Mech, v);
            }
        };
        let boxes = |p: &mut Paint, n: i32, lo: f32, hi: f32| {
            for _ in 0..n {
                let (x, y) = spot(p);
                if !m.get(x, y) {
                    continue;
                }
                let (w, h) = (p.minor.range(lo, hi) as i32, p.minor.range(lo, hi) as i32);
                let l = p.minor.pick(&[-1.9, -0.9, 0.0, 0.6]);
                let kind = if w.min(h) >= 5 { p.minor.int(0, 4) } else { 0 };
                let r = w.min(h) as f32 * 0.5;
                for j in 0..=h {
                    for i in 0..=w {
                        let v = if i == w || j == h {
                            -4.4
                        } else if j == 0 {
                            l + 1.5
                        } else if i == 0 {
                            l + 0.7
                        } else {
                            l - j as f32 / h as f32
                                + match kind {
                                    1 if j % 2 == 0 && i > 1 && i < w - 1 => -1.8,
                                    2 => {
                                        // A fan in its duct.
                                        let (dx, dy) = (i as f32 - w as f32 * 0.5, j as f32 - h as f32 * 0.5);
                                        let d = dx.hypot(dy);
                                        if d > r - 0.6 { 0.0 } else if d > r - 1.7 { -2.6 } else if d < 1.2 { 1.6 } else if (dy.atan2(dx) * 1.6).sin() > 0.1 { 0.4 } else { -2.0 }
                                    }
                                    3 if (i + j) % 5 == 0 => 1.0,
                                    _ => 0.0,
                                }
                        };
                        cell(p, x + i, y + j, v);
                    }
                }
            }
        };
        boxes(self, (whole / (52.0 * g * g)) as i32, 4.0 * g, 10.0 * g);
        boxes(self, (whole / 24.0) as i32, 1.0, 4.0);
        // Pipes with a bend, round in section.
        for _ in 0..(whole / (300.0 * g)) as i32 {
            let (mut x, mut y) = spot(self);
            let t = self.minor.range(1.0, 1.7 * g).round() as i32;
            let l = self.minor.range(-0.4, 1.2);
            let mut across = self.minor.chance(0.35);
            for leg in 0..2 {
                let n = self.minor.range(5.0 * g, 22.0 * g) as i32;
                for i in 0..n {
                    let (a, b) = if across { (x + i, y) } else { (x, y + i) };
                    if !m.get(a, b) || self.height(a, b) != z {
                        break;
                    }
                    for q in -1..=t {
                        let v = if q == t { -4.0 } else if q < 0 { -3.4 } else { l + 1.3 - 1.7 * q as f32 / t.max(2) as f32 - if i % (7 * t) == 0 { 1.8 } else { 0.0 } };
                        let (c, d) = if across { (a, b + q) } else { (a + q, b) };
                        cell(self, c, d, v);
                    }
                }
                if leg == 0 {
                    if across { x += n } else { y += n }
                    across = !across;
                }
            }
        }
        for _ in 0..(area / (95.0 * g)) as i32 {
            let (x, y) = spot(self);
            if m.get(x, y) && self.height(x, y) == z {
                let c = self.minor.pick(&[self.pal.light, self.pal.light, self.pal.strip, [176, 190, 196], [80, 120, 150]]);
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
        if !self.thrifty {
            self.greeble(m, z - 1.6);
        }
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
            let (bw, bh) = (scaled(self.grain, self.minor.range(2.0, 5.0)) as i32, scaled(self.grain, self.minor.range(6.0, 20.0)) as i32);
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
            let (a, b) = (scaled(self.grain, self.minor.range(2.0, 6.0)) as i32, scaled(self.grain, self.minor.range(5.0, 16.0)) as i32);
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
        if self.thrifty {
            let bare = Mask::from_fn(m.x0, m.y0, m.x0 + m.w - 1, m.y0 + m.h - 1, |x, y| m.get(x, y) && lab[idx(x, y)] == 0);
            self.greeble(&bare, z - 1.6);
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
        let fine = self.grain > 300.0;
        let mid = m.y0 as f32 + m.h as f32 * 0.5;
        // The body rolls over towards its rim, over this many pixels.
        let roll = (self.s(15.0) * c.round.max(0.6)).max(4.0).min(wide * 0.4);
        let up = (roll * 0.5) as i32 + 1;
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
            let e = 1.0 - (inside.get(x, y) as f32 / roll).min(1.0);
            // Bright where it turns to the front, dark on the flanks and the stern.
            let front = if e > 0.0 && !m.get(x, y - up) { 1.0 } else { -1.0 };
            let body = c.round * (0.45 - 1.0 * u * u) - (y as f32 - mid) / m.h as f32 * 0.6 + front * e * e * 1.5;
            let v = if d == 0 {
                -4.6
            } else if d == 1 {
                // Lit from the front.
                let up = deep[idx(x, y - 1)] == 0;
                let down = deep[idx(x, y + 1)] == 0;
                body + tone + if up { 1.9 } else if down { -1.1 } else { 0.7 } + if fine && hash(x.abs() / 2, y / 2, k + 9) > 0.93 { 1.3 } else { 0.0 }
            } else {
                let step = if d == 2 && fine { if deep[idx(x, y - 1)] == 1 { 0.7 } else if deep[idx(x, y + 1)] == 1 { -0.5 } else { 0.0 } } else { 0.0 };
                let streak = if fine { (noise(x.abs() as f32, y as f32 * 0.09, 3.0, k + 5) - 0.5) * 0.9 } else { 0.0 };
                let grain = step + streak + (noise(x as f32, y as f32, 7.0, k) - 0.5) * 1.1 + (noise(x as f32, y as f32, 2.4, k + 1) - 0.5) * 0.7;
                body + tone + grain
            };
            self.put(x, y, z, mat, v);
        });
        self.fittings(m, &depth, z, c.fittings);
        self.appliques(m, &depth, z);
        if fine && m.area() as f32 > self.s(60.0).powi(2) {
            self.casemates(m, &inside, z, c);
        }
    }

    /// Raised blocks with plates of their own, on the largest bodies.
    pub(crate) fn casemates(&mut self, m: &Mask, d: &Depth, z: f32, c: &Plating) {
        let small = Plating { lanes: &[0.5], plate: (c.plate.0 * 0.45, c.plate.1 * 0.45), open: c.open * 0.6, gap: c.gap * 0.5, ..*c };
        for _ in 0..(m.area() as f32 / self.s(36.0).powi(2)) as i32 {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let a = scaled(self.grain, self.minor.range(9.0, 17.0)).min(d.get(x, y) as f32 - self.s(7.0));
            if a < self.s(8.0) {
                continue;
            }
            let b = a * self.minor.range(1.2, 2.6);
            // On the axis or well off it: the mirror would cut it otherwise.
            let x = if m.x0 < 0 && m.x0 + m.w > 1 && (x.abs() as f32) < a + 3.0 { 0 } else { x };
            let (x, y, t) = (x as f32, y as f32, self.minor.range(0.45, 0.85));
            let q = match self.minor.int(0, 2) {
                0 => Mask::chamfer(x - a, y - b, x + a, y + b, a * 0.5),
                1 => Mask::poly(&[(x - a * t, y - b), (x + a * t, y - b), (x + a, y - b * 0.4), (x + a, y + b * 0.7), (x + a * 0.6, y + b), (x - a * 0.6, y + b), (x - a, y + b * 0.7), (x - a, y - b * 0.4)]),
                _ => Mask::poly(&[(x - a * 0.4, y - b), (x + a * 0.8, y - b), (x + a, y - b * 0.7), (x + a, y + b * 0.4), (x + a * 0.5, y + b), (x - a * 0.7, y + b), (x - a, y + b * 0.6), (x - a, y - b * 0.3)]),
            };
            let mut fits = true;
            q.each(|i, j| fits &= d.get(i, j) > 3 && self.height(i, j) <= z + 0.8 && self.at(i, j).is_some_and(|n| self.cells[n].low == 0.0));
            if fits && self.minor.chance(0.55) {
                self.module(x, y, a, b.min(a * 1.8), z + 1.2);
            } else if fits {
                self.armour(&q, z + 1.7, &small);
            }
        }
    }

    /// A piece of equipment on its bed plate, half sizes `a` by `b`.
    pub(crate) fn module(&mut self, x: f32, y: f32, a: f32, b: f32, z: f32) {
        let bed = Mask::chamfer(x - a, y - b, x + a, y + b, a * 0.35);
        self.block(&bed, z, Mat::Second, -0.6);
        let (light, strip, hot) = (self.pal.light, self.pal.strip, self.pal.hot);
        let (ia, ib) = (a - 3.0, b - 3.0);
        match self.minor.int(0, 6) {
            // Launch cells, some of them open.
            0 => {
                let c = (a * 0.42).clamp(5.0, 11.0);
                let (n, m) = ((ia * 2.0 / c) as i32, (ib * 2.0 / c) as i32);
                for j in 0..m {
                    for i in 0..n {
                        let (p, q) = (x + (i as f32 - (n - 1) as f32 * 0.5) * c, y + (j as f32 - (m - 1) as f32 * 0.5) * c);
                        let open = self.minor.chance(0.2);
                        let lid = Mask::rect((p - c * 0.42) as i32, (q - c * 0.42) as i32, (p + c * 0.34) as i32, (q + c * 0.34) as i32);
                        self.block(&lid, z + 0.4, if open { Mat::Mech } else { Mat::Prime }, if open { -2.2 } else { 0.3 });
                        if open {
                            Mask::disc(p, q, c * 0.18, c * 0.18).each(|u, v| self.put(u, v, z + 0.5, Mat::Accent, 1.0));
                        }
                    }
                }
            }
            // Radiators: hot slots between the fins.
            1 => {
                for j in (y - ib) as i32..=(y + ib) as i32 {
                    for i in (x - ia) as i32..=(x + ia) as i32 {
                        let q = (j - (y - ib) as i32) % 5;
                        self.put(i, j, z + 0.4, Mat::Metal, [0.8, -0.6, -1.6, -4.4, -4.4][q as usize]);
                        if q == 3 && (i - x as i32).abs() as f32 % 9.0 > 0.5 {
                            self.glow(i, j, hot.map(|c| (c as f32 * 0.55) as u8));
                        }
                    }
                }
                self.shine(x, y, a * 1.3, hot, 0.22);
            }
            // A shield emitter: rings around a bright core.
            2 => {
                let r = ia.min(ib);
                Mask::disc(x, y, r, r).each(|i, j| {
                    let (dx, dy) = (i as f32 - x, j as f32 - y);
                    let d = dx.hypot(dy) / r;
                    let (mat, v) = if d > 0.94 {
                        (Mat::Mech, -4.6)
                    } else if d > 0.74 {
                        (Mat::Metal, 0.4 - 1.8 * dy / r)
                    } else if d > 0.66 {
                        (Mat::Mech, -4.6)
                    } else if d > 0.42 {
                        (Mat::Metal, if ((dy.atan2(dx) * 3.82) as i32) % 2 == 0 { 0.6 } else { -2.4 })
                    } else {
                        (Mat::Mech, -4.0)
                    };
                    self.put(i, j, z + 0.6, mat, v);
                    if d < 0.36 {
                        let q = 1.0 - d / 0.36;
                        self.glow(i, j, light.map(|c| (c as f32 * (0.55 + 0.45 * q) + (255.0 - c as f32) * (q - 0.4).max(0.0)).min(255.0) as u8));
                    }
                });
                self.shine(x, y, r * 1.7, light, 0.6);
            }
            // A cargo hatch, striped all round.
            3 => {
                let m = Mask::rect((x - ia) as i32, (y - ib) as i32, (x + ia) as i32, (y + ib) as i32);
                let d = m.depth();
                m.each(|i, j| {
                    let e = d.get(i, j);
                    let (mat, v) = if e == 1 || e == 5 {
                        (Mat::Mech, -4.2)
                    } else if e < 5 {
                        if (i + j).rem_euclid(8) < 4 { (Mat::Accent, 0.4) } else { (Mat::Mech, -1.8) }
                    } else {
                        let beam = (j - y as i32).abs() < 2 || (i - x as i32).abs() < 1;
                        (Mat::Second, if beam { -2.6 } else { 0.5 - (j as f32 - y) / b })
                    };
                    self.put(i, j, z + 0.4, mat, v);
                });
            }
            // Fans of the reactor vents.
            4 => {
                let r = ia.min(ib * 0.48);
                for s in [-1.0, 1.0] {
                    self.fan(x, y + s * (ib - r), r - 1.0, z + 0.5);
                }
            }
            // Antenna farm.
            5 => {
                for k in 0..4 {
                    let q = y - ib + ib * 2.0 * (k as f32 + 0.5) / 4.0;
                    let r = ia * [0.9, 0.6, 0.8, 0.45][k as usize];
                    self.bar((x - r, q), (x + r, q), 2.0, z + 0.7, Mat::Metal, 0.2);
                    self.glow((x + r) as i32, q as i32, strip);
                    self.glow((x - r) as i32, q as i32, strip);
                }
                self.bar((x, y - ib), (x, y + ib), 3.0, z + 0.9, Mat::Metal, 0.4);
            }
            // Tanks side by side.
            _ => {
                let w = (ia * 0.62).max(3.0);
                for s in [-1.0, 1.0] {
                    let q = x + s * ia * 0.5;
                    self.tank(&Mask::chamfer(q - w * 0.7, y - ib, q + w * 0.7, y + ib, w * 0.5), z + 0.6, Mat::Metal, (ib * 0.7).max(4.0) as i32);
                }
            }
        }
    }

    /// Smaller plates bolted on top of the large ones.
    pub(crate) fn appliques(&mut self, m: &Mask, d: &Depth, z: f32) {
        for _ in 0..(m.area() as f32 / self.s(30.0).powi(2)) as i32 {
            let x = m.x0 + (self.minor.f() * m.w as f32) as i32;
            let y = m.y0 + (self.minor.f() * m.h as f32) as i32;
            let r = d.get(x, y);
            if r < 5 || self.height(x, y) != z {
                continue;
            }
            let a = (r - 2).min(scaled(self.grain, self.minor.range(4.0, 11.0)) as i32) as f32;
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
    pub(crate) fn fittings(&mut self, m: &Mask, d: &Depth, z: f32, much: f32) {
        let mut used = Mask::new(m.x0, m.y0, m.w, m.h);
        let fine = self.grain > 300.0;
        let reach = self.s(70.0) as i32;
        let n = (m.area() as f32 / 80.0 * much) as i32;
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
            match self.minor.int(0, 10) {
                // A line with a 45° jog, from edge to edge.
                0..=3 => {
                    let (jog, at) = (self.minor.int(-4, 4), self.minor.int(1, 8));
                    let long = self.minor.chance(0.65);
                    for dir in [-1, 1] {
                        let mut o = 0;
                        for i in 0..reach {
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
                // A row of portholes.
                9 if fine => {
                    let c = self.pal.light;
                    let across = self.minor.chance(0.3);
                    for i in 0..self.minor.int(4, 14) {
                        let (a, b) = if across { (x + i * 3, y) } else { (x, y + i * 3) };
                        if d.get(a, b) < 3 || used.get(a, b) || self.height(a, b) != z {
                            break;
                        }
                        self.shade(a, b - 1, -2.6);
                        self.shade(a + 1, b, -1.2);
                        if self.minor.chance(0.8) {
                            self.glow(a, b, c);
                        } else {
                            self.shade(a, b, -3.0);
                        }
                        used.set(a, b, true);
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

    pub(crate) fn painted(&mut self, x: i32, y: i32, to: Mat, z: f32) {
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
                if self.cells[i].mat == Mat::Prime && (0.0..3.9).contains(&(self.cells[i].z - z)) {
                    self.cells[i].mat = Mat::Second;
                }
            }
        });
    }

    /// Paints the armour of a body where `ask` says so.
    pub(crate) fn colour_all(&mut self, m: &Mask, z: f32, ask: impl Fn(f32, f32) -> bool, mat: Mat) {
        m.each(|x, y| {
            if ask(x as f32, y as f32) {
                self.painted(x, y, mat, z);
            }
        });
    }

    /// Two rows of lit windows inside the rim of a storey.
    pub(crate) fn windows(&mut self, m: &Mask, z: f32) {
        let d = m.depth();
        let light = self.pal.light;
        m.each(|x, y| {
            let e = d.get(x, y);
            if self.height(x, y) != z || !(e == 7 || e == 8 || e == 14) {
                return;
            }
            let on = (x.abs() + y) % 7 < 4 && hash(x.abs() / 7, y / 7, self.seed) < 0.8;
            if on {
                self.glow(x, y, light);
            } else {
                self.put(x, y, z, Mat::Mech, -3.6);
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

    pub(crate) fn bar(&mut self, a: Pt, b: Pt, w: f32, z: f32, mat: Mat, lv: f32) {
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
        // Thinner in two steps, a lamp at the tip.
        let w = w.max(self.s(w * 0.9));
        let at = |t: f32| (a.0 + (b.0 - a.0) * t, a.1 + (b.1 - a.1) * t);
        self.bar(a, at(0.42), w + 1.0, z, Mat::Metal, -1.2);
        self.bar(at(0.4), at(0.75), w, z, Mat::Metal, -1.6);
        self.bar(at(0.72), b, (w - 1.0).max(1.2), z, Mat::Metal, -2.0);
        self.glow(b.0.round() as i32, b.1.round() as i32, self.pal.light);
    }

    /// A beam between two bodies.
    pub fn strut(&mut self, a: Pt, b: Pt, w: f32, z: f32) {
        let w = w.max(self.s(4.0));
        self.bar(a, b, w, z, Mat::Mech, 0.8);
        let n = ((b.0 - a.0).hypot(b.1 - a.1) / self.s(4.0).max(4.0)) as i32;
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
        let z = self.seat(x, y, r) + 0.6;
        let big = r > 5.5;
        let rim = if big { r * 0.22 + 2.0 } else { 1.6 };
        Mask::disc(x, y, r + rim, r + rim).each(|i, j| {
            let (dx, dy) = (i as f32 - x, j as f32 - y);
            let d = dx.hypot(dy);
            let turn = (dy.atan2(dx) / std::f32::consts::TAU + 1.0) * 24.0;
            let (mat, v) = if d > r + rim - 0.8 {
                (Mat::Mech, -4.8)
            } else if big && d > r + 0.4 {
                // Collar of bare metal, lit from the front, bolted.
                (Mat::Metal, -0.6 - 1.7 * dy / d + if turn.fract() < 0.3 { -1.5 } else { 0.0 })
            } else if d > r - 0.6 {
                (Mat::Mech, if big { -4.6 } else if (i + j) & 1 == 0 { 0.8 } else { -1.6 })
            } else if big && d > r * 0.82 {
                (Mat::Mech, if turn as i32 % 2 == 0 { 0.6 } else { -2.6 })
            } else {
                (Mat::Mech, -3.4)
            };
            self.put(i, j, z, mat, v);
        });
        let (s, c) = ang.sin_cos();
        let to = |a: f32, b: f32| (x + a * c - b * s, y + a * s + b * c);
        // Forward is -y.
        let bw = (r * 0.34).max(3.0);
        let gap = if big { bw + 1.0 } else { 2.0 };
        for b in 0..barrels {
            let o = (b as f32 - (barrels - 1) as f32 * 0.5) * gap;
            let tip = -r * if big { 2.15 } else { 1.9 };
            self.bar(to(o, 0.0), to(o, tip), bw, z + 0.8, Mat::Metal, 0.4);
            if big {
                self.bar(to(o, -r * 0.6), to(o, -r * 1.25), bw + 1.6, z + 0.9, Mat::Metal, -0.5);
                self.bar(to(o, tip + bw * 0.9), to(o, tip), bw + 1.0, z + 0.9, Mat::Metal, 0.9);
            }
            let (tx, ty) = to(o, tip + 0.5);
            self.put(tx.round() as i32, ty.round() as i32, z + 1.0, Mat::Mech, -4.0);
        }
        let k = r * 0.76;
        let shape = |k: f32, q: &[Pt]| Mask::poly(&q.iter().map(|p| to(p.0 * k, p.1 * k)).collect::<Vec<Pt>>());
        let body = [(-0.55, -1.0), (0.55, -1.0), (1.0, -0.35), (1.0, 0.35), (0.7, 1.0), (-0.7, 1.0), (-1.0, 0.35), (-1.0, -0.35)];
        self.block(&shape(k, &body), z + 1.4, if r > 4.4 { Mat::Second } else { Mat::Metal }, if r > 4.4 { 1.2 } else { 0.2 });
        if big {
            // Roof plate, cheeks, hatch and sight.
            self.block(&shape(k, &[(-0.42, -0.72), (0.42, -0.72), (0.55, 0.2), (0.36, 0.62), (-0.36, 0.62), (-0.55, 0.2)]), z + 1.9, Mat::Prime, 0.8);
            for q in [-0.8f32, 0.8] {
                let (a, b) = to(q * k, k * 0.1);
                self.block(&Mask::disc(a, b, r * 0.14, r * 0.2), z + 2.0, Mat::Metal, 0.0);
            }
            let (a, b) = to(0.0, k * 0.22);
            Mask::disc(a, b, r * 0.15, r * 0.15).each(|i, j| self.put(i, j, z + 2.2, Mat::Mech, -3.2));
            let (a, b) = to(k * 0.22, -k * 0.42);
            self.put(a.round() as i32, b.round() as i32, z + 2.2, Mat::Glass, 4.0);
        }
    }

    /// A long gun along the ship: segments of barrel, coils, a muzzle.
    pub fn cannon(&mut self, x: f32, y0: f32, y1: f32, w: f32, z: f32, mat: Mat) {
        // Bare barrel, then its jacket in two or three steps, rings, a muzzle brake.
        let long = y1 - y0;
        let steps = self.minor.int(2, 3);
        let from = self.minor.range(0.22, 0.42);
        let every = scaled(self.grain, self.minor.range(9.0, 15.0)).max(5.0) as i32;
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
                let v = if e > 5 && !muzzle && !ring && i.abs() == e * 3 / 5 { v - 1.8 } else { v };
                self.put((x + i as f32).round() as i32, y, z, m, v);
            }
        }
        let c = self.pal.light;
        for j in 0..(w * 0.5).max(2.0) as i32 {
            self.glow(x.round() as i32, y0 as i32 + j, c);
        }
    }

    /// A box of missile tubes, `cols` by `rows` for a small ship; the tubes grow with the ship.
    pub fn missiles(&mut self, x: f32, y: f32, cols: i32, rows: i32) {
        let z = self.seat(x, y, self.s(9.0)) + 0.7;
        let c = self.s(3.6).round().clamp(4.0, 9.0) as i32;
        let rows = ((rows * 3) / c).max(2);
        let (w, h) = (cols * c, rows * c);
        let (x0, y0) = (x.round() as i32 - w / 2, y.round() as i32 - h / 2);
        let e = c / 2 + 1;
        self.block(&Mask::chamfer((x0 - e) as f32, (y0 - e) as f32, (x0 + w + e - 1) as f32, (y0 + h + e - 1) as f32, e as f32), z, Mat::Second, 0.3);
        self.block(&Mask::rect(x0 - 1, y0 - 1, x0 + w, y0 + h), z + 0.1, Mat::Mech, -1.6);
        let r = c as f32 * 0.5 - 0.7;
        for j in 0..rows {
            for i in 0..cols {
                let (a, b) = ((x0 + i * c) as f32 + r, (y0 + j * c) as f32 + r);
                Mask::disc(a, b, r, r).each(|p, q| {
                    let (dx, dy) = (p as f32 - a, q as f32 - b);
                    let d = dx.hypot(dy) / r;
                    let v = if d > 0.86 && r > 1.8 { -3.8 } else { 1.4 - 2.4 * (dx * 0.5 + dy) / r };
                    self.put(p, q, z + 0.2, if d > 0.86 { Mat::Mech } else { Mat::Accent }, v);
                });
            }
        }
    }

    /// Radiator fins standing out of a side, `out` pixels long.
    pub fn fins(&mut self, x: f32, y: f32, out: f32, h: f32, z: f32) {
        let mut j = 0;
        let t = self.s(3.0).round().max(3.0) as i32;
        while (j as f32) < h {
            let m = Mask::rect(x as i32, y as i32 + j, (x + out) as i32, y as i32 + j + t - 1);
            m.each(|a, b| {
                let v = if b == m.y0 { 0.6 } else if b == m.y0 + t - 1 { -4.2 } else { -0.8 - (b - m.y0) as f32 / t as f32 };
                self.put(a, b, z, Mat::Metal, v - if a == (x + out) as i32 { 1.0 } else { 0.0 });
            });
            j += t + 1;
        }
        self.bar((x + out * 0.5, y), (x + out * 0.5, y + h), 3.0, z + 0.1, Mat::Mech, 0.0);
    }

    pub fn dome(&mut self, x: f32, y: f32, r: f32, mat: Mat) {
        let z = self.seat(x, y, r) + 1.0;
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
        self.greeble(&base, z);
        let kind = self.major.int(0, 2);
        let light = self.pal.light;
        // Storeys, each smaller and higher, set back towards the stern; windows all along
        // their front edge, ports down their flanks.
        let tall = if w > 40.0 { 5 } else if w > 22.0 { 4 } else { 3 };
        for i in 0..tall {
            let t = i as f32 / (tall - 1) as f32;
            let a = w * (0.47 - 0.24 * t);
            let (top, low) = (y + h * (0.02 + 0.12 * t), y + h * (0.98 - 0.40 * t));
            let m = match (kind + i) % 3 {
                0 => Mask::chamfer(x - a, top, x + a, low, a * 0.55),
                1 => Mask::poly(&[(x - a * 0.4, top), (x + a * 0.4, top), (x + a, top + (low - top) * 0.3), (x + a, low - (low - top) * 0.16), (x + a * 0.6, low), (x - a * 0.6, low), (x - a, low - (low - top) * 0.16), (x - a, top + (low - top) * 0.3)]),
                _ => {
                    let q = a * 0.72;
                    let c = top + (low - top) * 0.24;
                    let e = top + (low - top) * 0.56;
                    Mask::poly(&[(x - q * 0.7, top), (x + q * 0.7, top), (x + q, c), (x + a * 1.12, c + 2.0), (x + a * 1.12, e), (x + q, e + 3.0), (x + q * 0.8, low), (x - q * 0.8, low), (x - q, e + 3.0), (x - a * 1.12, e), (x - a * 1.12, c + 2.0), (x - q, c)])
                }
            };
            let zz = z + 1.0 + i as f32 * 0.9;
            self.block(&m, zz, if i % 2 == 0 { Mat::Prime } else { Mat::Second }, 0.1 + 0.35 * t);
            let d = m.depth();
            let glass = if w > 30.0 { 3 } else { 2 };
            m.each(|p, q| {
                let k = d.get(p, q);
                let ahead = (q as f32) < top + (low - top) * 0.36;
                if ahead && k > 1 && k <= glass && d.get(p, q - glass) < k - glass + 2 && !m.get(p, q - glass) {
                    let pane = (p - x as i32).abs() % 4 == 3;
                    self.put(p, q, zz + 0.05, Mat::Glass, if pane { -3.0 } else if k == 2 { 4.0 } else { 1.2 });
                } else if !ahead && k == 3 && (q - m.y0) % 4 == 0 && (p as f32 - x).abs() > a * 0.6 && (q as f32) < low - 3.0 {
                    self.glow(p, q, light);
                } else if k == 5 && w > 30.0 {
                    self.shade(p, q, -1.6);
                }
            });
        }
        let zz = z + 1.0 + tall as f32 * 0.9;
        // The command post, with its visor.
        let c = (w * 0.13).max(1.6);
        let (cy, ch) = (y + h * 0.18, (h * 0.17).max(4.0));
        let cap = Mask::chamfer(x - c, cy, x + c, cy + ch, c * 0.6);
        self.block(&cap, zz, self.cap, if self.cap == Mat::Mark { -0.3 } else { 1.0 });
        let e = cap.depth();
        cap.each(|p, q| {
            let j = q as f32 - cy;
            if e.get(p, q) > 1 && j > ch * 0.2 && j < ch * 0.42 {
                self.put(p, q, zz + 0.1, Mat::Glass, if e.get(p, q - 1) < 2 { 3.4 } else { -1.8 });
            } else if w > 34.0 && e.get(p, q) == 4 {
                self.shade(p, q, -1.4);
            }
        });
        // Vents down the back.
        let n = (w * 0.11) as i32;
        let mut j = (y + h * 0.42) as i32;
        let step = (h / 24.0).round().max(3.0) as i32;
        while (j as f32) < y + h * 0.92 {
            for i in -n..=n {
                for q in 0..step - 1 {
                    self.put(x as i32 + i, j + q, zz - 0.4, Mat::Metal, if i.abs() == n { -3.6 } else { -0.8 - 2.0 * q as f32 / step as f32 });
                }
                self.put(x as i32 + i, j + step - 1, zz - 0.4, Mat::Mech, -4.2);
            }
            self.glow(x as i32, j, light);
            j += step;
        }
        if w > 14.0 && self.domes && kind != 2 {
            let r = (w * 0.075).max(2.0);
            for s in if x == 0.0 { vec![-1.0, 1.0] } else { vec![1.0] } {
                self.dome(x + s * w * 0.32, y + h * 0.82, r, Mat::Mark);
            }
        }
        if w > 24.0 {
            for s in [-1.0, 1.0] {
                let q = (x + s * w * 0.56, y + h * 0.5);
                self.spike(q, (q.0 + s * w * 0.2, q.1 - h * 0.22), 1.2, zz);
            }
            self.shine(x, cy + ch * 0.3, w * 0.5, light, 0.35);
        }
    }

    /// Nozzle of a drive, its mouth at `y`.
    pub fn engine(&mut self, x: f32, y: f32, w: f32, z: f32) {
        let h = (w * 1.1).max(4.0);
        // Its housing runs up under the hull.
        self.greeble(&Mask::chamfer(x - w * 0.58, y - h * 2.1, x + w * 0.58, y - h * 0.8, w * 0.2), z - 0.7);
        let m = Mask::poly(&[(x - w * 0.34, y - h), (x + w * 0.34, y - h), (x + w * 0.52, y - h * 0.45), (x + w * 0.46, y), (x - w * 0.46, y), (x - w * 0.52, y - h * 0.45)]);
        let d = m.depth();
        let petals = (w / 5.0).round().clamp(3.0, 9.0);
        m.each(|i, j| {
            let u = (i as f32 - x) / (w * 0.5);
            let t = 1.0 - (y - j as f32) / h;
            // Petals foreshorten towards the flanks.
            let turn = (u.clamp(-1.0, 1.0).asin() / std::f32::consts::PI + 0.5) * petals;
            let v = if d.get(i, j) == 1 {
                -4.6
            } else if w < 9.0 {
                0.1 - 2.4 * u * u - if (j - (y - h) as i32) % 3 == 0 { 2.0 } else { 0.0 }
            } else if t < 0.3 {
                // Throat with its rings.
                -1.6 - 2.0 * u * u + if (t * 20.0) as i32 % 2 == 0 { 1.2 } else { 0.0 }
            } else if (t - 0.52).abs() < 0.05 {
                1.8 - 2.6 * u * u
            } else {
                let edge = turn.fract();
                0.7 - 2.6 * u * u - t * 0.9 + if edge < 1.6 * petals / w { -2.6 } else if edge < 3.2 * petals / w { 1.0 } else { 0.0 }
            };
            self.put(i, j, z, Mat::Metal, v);
            // Heat colours the last of the petals.
            if t > 0.8 && w >= 9.0 {
                self.shine_at(i, j, self.pal.flame, (t - 0.8) * 1.8 * (1.0 - u * u));
            }
        });
        let c = self.pal.flame;
        for q in 0..(w * 0.07).max(1.0) as i32 {
            for i in (x - w * 0.36).ceil() as i32..=(x + w * 0.36).floor() as i32 {
                self.glow(i, y as i32 - q, c.map(|v| (v as f32 * (0.95 - 0.25 * q as f32)).max(0.0) as u8));
            }
        }
        self.engines.push(Engine { x, y, w });
    }

    /// A gun in its own fairing, the barrel from `y0`.
    pub fn gunpod(&mut self, x: f32, y0: f32, y1: f32, w: f32, z: f32) {
        let mid = y0 + (y1 - y0) * 0.46;
        self.cannon(x, y0, mid + w, (w * 0.62).max(3.0), z - 0.3, Mat::Metal);
        let m = Mask::poly(&[(x - w * 0.34, mid), (x + w * 0.34, mid), (x + w * 0.56, mid + w * 0.6), (x + w * 0.56, y1 - w * 0.9), (x + w * 0.26, y1), (x - w * 0.26, y1), (x - w * 0.56, y1 - w * 0.9), (x - w * 0.56, mid + w * 0.6)]);
        self.tank(&m, z, Mat::Prime, (w * 2.2).max(6.0) as i32);
        let e = (w * 0.24) as i32;
        for j in 0..3 {
            for i in -e..=e {
                let y = (y1 - w * 1.4) as i32 + j * 2;
                self.put(x as i32 + i, y, z, Mat::Mech, -4.4);
            }
        }
    }

    /// A missile on its pylon.
    pub fn missile(&mut self, x: f32, y: f32, len: f32, z: f32) {
        let w = (len * 0.15).max(3.0);
        let (y0, y1) = (y - len * 0.5, y + len * 0.5);
        for (a, b, o) in [(y1 - len * 0.2, y1, 1.3), (y0 + len * 0.32, y0 + len * 0.46, 1.05)] {
            let q = Mask::poly(&[(x - w * 0.3, a), (x + w * 0.3, a), (x + w * o, b - len * 0.05), (x + w * o, b), (x - w * o, b), (x - w * o, b - len * 0.05)]);
            self.block(&q, z, Mat::Metal, -0.6);
        }
        let m = Mask::poly(&[(x - 0.6, y0), (x + 0.6, y0), (x + w * 0.5, y0 + len * 0.14), (x + w * 0.5, y1), (x - w * 0.5, y1), (x - w * 0.5, y0 + len * 0.14)]);
        m.each(|i, j| {
            let u = (i as f32 - x) / (w * 0.5);
            let t = (j as f32 - y0) / len;
            let ring = [0.2, 0.62].iter().any(|r| (t - r).abs() * len < 0.6);
            let mat = if t < 0.18 { Mat::Accent } else { Mat::Mark };
            self.put(i, j, z + 0.3, mat, if u.abs() > 0.99 { -4.2 } else { 0.8 - 2.6 * u * u - if ring { 2.4 } else { 0.0 } - if t > 0.94 { 3.0 } else { 0.0 } });
        });
    }

    /// One hatch of a bomb bay, a warhead showing.
    pub(crate) fn missiles_at(&mut self, x: f32, y: f32) {
        let z = self.height(x as i32, y as i32) + 0.2;
        let r = self.s(3.0).max(2.0);
        Mask::disc(x, y, r, r).each(|i, j| {
            let d = (i as f32 - x).hypot(j as f32 - y) / r;
            self.put(i, j, z, if d > 0.75 { Mat::Mech } else { Mat::Accent }, if d > 0.75 { -4.4 } else { 1.0 - 2.4 * (j as f32 - y) / r });
        });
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

    /// Coloured light around a point, on whatever is already painted there.
    pub fn shine(&mut self, x: f32, y: f32, r: f32, c: Rgb, power: f32) {
        for j in (y - r) as i32..=(y + r) as i32 {
            for i in (x - r) as i32..=(x + r) as i32 {
                let d = (i as f32 - x).hypot(j as f32 - y) / r;
                if d < 1.0 {
                    self.shine_at(i, j, c, power * (1.0 - d) * (1.0 - d));
                }
            }
        }
    }

    pub fn shine_at(&mut self, x: i32, y: i32, c: Rgb, power: f32) {
        if let Some(i) = self.at(x, y) {
            for k in 0..3 {
                self.lit[i][k] += c[k] as f32 / 255.0 * power;
            }
        }
    }

    /// A lamp: its bulb and its halo.
    pub fn lamp(&mut self, x: f32, y: f32, r: f32, c: Rgb) {
        Mask::disc(x, y, r, r).each(|i, j| {
            let z = self.height(i, j).max(0.0) + 0.5;
            self.put(i, j, z, Mat::Metal, 0.0);
            let k = 1.0 - (i as f32 - x).hypot(j as f32 - y) / (r + 0.6);
            self.glow(i, j, c.map(|v| (v as f32 + (255.0 - v as f32) * k * 0.7) as u8));
        });
        self.shine(x, y, r * 7.0 + 4.0, c, 0.9);
    }

    /// A flight deck sunk in the hull, along `f`: flat from its mouth, open on space, then
    /// down by steps under the hull. Each step has a lit edge that throws its light on the
    /// plates before it, and the last one opens on the hangar. A launch tube runs down the
    /// middle. `h` its length, `half` its half width.
    pub(crate) fn deck(&mut self, m: &Mask, z: f32, f: &Frame, h: f32, half: f32) {
        let k = self.seed;
        let g = self.s(1.0).clamp(0.8, 1.9) * (half / 60.0).clamp(0.6, 1.3);
        // The bay is cut out of whatever was there.
        m.each(|x, y| {
            if let Some(i) = self.at(x, y) {
                self.cells[i].z = -9.0;
                self.lit[i] = [0.0; 3];
            }
        });
        let d = m.depth();
        let lip = (g * 2.6).round().max(2.0) as i32;
        let flat = 0.62;
        let steps = 3;
        let fall = |t: f32| ((t - flat) / (1.0 - flat)).clamp(0.0, 1.0);
        let wide = half - lip as f32;
        // The ramp narrows as it goes away.
        let room = |t: f32| wide * (1.0 - 0.3 * fall(t).powf(0.8));
        let bow = half * 0.42;
        // Where a step breaks at a distance from the middle: an arc, deepest in the middle.
        let edge = |n: usize, u: f32| h * (flat + 0.02 + (0.3 / steps as f32) * n as f32) + bow * (1.0 - u * u).max(0.0).sqrt();
        let mouth = h * 0.93;
        let (strip, hot) = (self.pal.strip, self.pal.hot);
        let tube = (half * 0.13).max(2.0);
        let (tube0, tube1) = (h * 0.05, h * 0.56);
        let seg = (half / 3.2).max(9.0);
        let reach = 24.0 * g;
        let thick = (2.2 * g).max(2.0);
        let light = |p: &mut Paint, x: i32, y: i32, c: Rgb, v: f32| p.shine_at(x, y, c, v);
        m.each(|x, y| {
            let (fx, fy) = f.local(x as f32, y as f32);
            let t = fy / h;
            let e = d.get(x, y);
            let r = room(t);
            let u = fx / wide;
            let mut mat = Mat::Deck;
            let mut low = 1.6;
            let mut raw = None;
            let mut v;
            let mut add: Vec<(Rgb, f32)> = Vec::new();
            // The rim, except at the mouth.
            let rim = e <= lip && fy > lip as f32 * 1.5;
            if rim {
                low = 0.0;
                mat = Mat::Metal;
                v = if e == 1 { -4.8 } else if e == lip { -3.0 } else { 0.9 };
            } else if fy < lip as f32 * 1.5 {
                // The sill of the mouth, striped.
                mat = if ((fx + half) / (5.0 * g)) as i32 % 2 == 0 { Mat::Accent } else { Mat::Metal };
                low = 0.6;
                v = if e == 1 { -4.8 } else { 0.4 };
            } else if fx.abs() > r {
                let out = (fx.abs() - r) / (wide - r).max(1.0);
                v = -1.4 - 2.2 * fall(t) + out * 1.6;
                if fy.rem_euclid(7.0 * g) < 1.0 {
                    v -= 2.0;
                }
                if fx.abs() - r < 1.0 {
                    v = -4.6;
                }
                low = 1.6 - out;
            } else {
                let n = (0..steps).filter(|n| fy > edge(*n, u)).count();
                low += n as f32 * 1.2;
                v = 0.0 - 1.05 * n as f32 + (noise(fx, fy, 9.0 * g, k) - 0.5) * 1.0 + (noise(fx, fy, 2.2, k + 3) - 0.5) * 0.5;
                // Long plates, their seams meeting far away.
                let lane = (half / 5.0).max(6.0);
                let seam = (fx * wide / r / lane).rem_euclid(1.0) * lane;
                if seam < 1.0 {
                    v -= 1.6;
                } else if seam < 2.0 {
                    v += 0.5;
                }
                let row = fy.rem_euclid(26.0 * g);
                if row < 1.0 {
                    v -= 1.4;
                } else if row < 2.0 {
                    v += 0.5;
                }
                for q in 0..steps {
                    let past = fy - edge(q, u);
                    if past > 0.0 {
                        v -= 2.6 * (1.0 - past / (15.0 * g)).max(0.0);
                    } else if -past < reach && u.abs() < 0.97 {
                        // Lit edge, in segments, and its light on the plates before it.
                        let before = -past;
                        let gap = ((fx + seg * 0.5).rem_euclid(seg) - seg * 0.5).abs() < 1.4 * g;
                        let slant = (1.0 - u * u).sqrt().max(0.25);
                        if before * slant < thick && !gap {
                            let core = before * slant < thick * 0.6;
                            raw = Some(strip.map(|v| if core { (v as f32 * 0.6 + 102.0) as u8 } else { v }));
                        } else {
                            add.push((strip, 0.75 * (1.0 - before / reach).powi(2) * if gap { 0.25 } else { 1.0 }));
                        }
                    }
                }
                // Painted dashes, edge lamps.
                let side = (fx.abs() - half * 0.3).abs();
                if t < flat && side < 0.6 && (fy / (7.0 * g)) as i32 % 3 != 2 {
                    raw = Some(strip.map(|c| (c as f32 * 0.42) as u8));
                }
                let lamp = (fy.rem_euclid(16.0 * g) - 8.0 * g).hypot(r - 3.0 * g - fx.abs());
                if t < 0.9 && lamp < 0.9 {
                    raw = Some([255, 250, 226]);
                } else if t < 0.9 && lamp < 8.0 * g {
                    add.push((strip, 0.5 * (1.0 - lamp / (8.0 * g)).powi(2)));
                }
                // The launch tube, red hot at its breech.
                if fy > tube0 && fy < tube1 && fx.abs() < tube + 2.0 {
                    let q = (fy - tube0) / (tube1 - tube0);
                    let i = tube + 2.0 - fx.abs();
                    (mat, v, raw) = if i < 1.0 {
                        (Mat::Mech, -4.6, None)
                    } else if i < 2.0 {
                        (Mat::Metal, 1.4, None)
                    } else if q > 0.95 {
                        (Mat::Mech, 0.0, Some(hot.map(|c| (c as f32 * 0.7 + 76.0) as u8)))
                    } else if (fx.abs() - tube * 0.45).abs() < 0.6 && q > 0.1 {
                        (Mat::Mech, 0.0, Some(hot.map(|c| (c as f32 * (0.16 + 0.84 * q * q)) as u8)))
                    } else {
                        add.push((hot, 1.5 * q.powi(4)));
                        (Mat::Mech, -2.6 - 1.2 * q, None)
                    };
                }
                let breech = fx.hypot(fy - tube1) / (tube * 3.4);
                if breech < 1.0 {
                    add.push((hot, 0.5 * (1.0 - breech).powi(2)));
                }
                // The hangar at the bottom, and its glow up the ramp.
                if fy > mouth {
                    let q = (fy - mouth) / (h * 0.07);
                    let bar = (fy - mouth).rem_euclid(4.0 * g) < 1.0 || (fx / (r / 2.5)).abs().fract() < 0.12;
                    let b = if bar { 0.2 } else { 0.35 + 0.65 * q };
                    raw = Some(hot.map(|c| (c as f32 * b + 60.0 * (q - 0.6).max(0.0)).min(255.0) as u8));
                } else if fy > mouth - h * 0.13 {
                    let q = 1.0 - (mouth - fy) / (h * 0.13);
                    add.push((hot, 0.8 * q * q));
                }
            }
            self.put(x, y, z, mat, v);
            if let Some(i) = self.at(x, y) {
                if self.cells[i].z == z {
                    self.cells[i].low = low;
                    self.cells[i].raw = raw;
                }
            }
            for (c, v) in add {
                light(self, x, y, c, v);
            }
        });
    }

    /// A parking apron on the hull: deck plates, a painted rim, bays marked out.
    pub(crate) fn apron(&mut self, m: &Mask, z: f32, f: &Frame, pitch: f32) {
        let d = m.depth();
        let k = self.seed;
        let c = self.pal.strip;
        m.each(|x, y| {
            let (fx, fy) = f.local(x as f32, y as f32);
            let e = d.get(x, y);
            let v = if e == 1 { -4.6 } else { -0.4 + (noise(fx, fy, 7.0, k) - 0.5) * 0.9 - if fy.rem_euclid(9.0) < 1.0 { 0.9 } else { 0.0 } };
            self.put(x, y, z, if e == 2 { Mat::Metal } else { Mat::Deck }, v);
            if e > 2 && fy.rem_euclid(pitch) < 1.0 && fx.abs() > 4.0 {
                self.glow(x, y, c.map(|v| (v as f32 * 0.5) as u8));
            }
        });
    }

    /// A drawn sprite, reduced and turned, set down on the deck with its shadow. `s` has been
    /// halved already until it is no more than a few times larger.
    pub(crate) fn park(&mut self, s: &crate::Sprite, x: f32, y: f32, len: f32, ang: f32, z: f32) {
        let k = s.h as f32 / len;
        let r = (len * 0.62) as i32 + 2;
        let (sn, cs) = ang.sin_cos();
        let (cx, cy) = (s.axis as f32 + 0.5, s.h as f32 * 0.5);
        let look = |dx: f32, dy: f32| -> Option<[f32; 3]> {
            let (a, b) = ((dx * cs + dy * sn) * k + cx, (-dx * sn + dy * cs) * k + cy);
            if a < 0.0 || b < 0.0 || a >= s.w as f32 || b >= s.h as f32 {
                return None;
            }
            let q = ((b as i32 * s.w + a as i32) * 4) as usize;
            (s.rgba[q + 3] > 90).then(|| [s.rgba[q] as f32, s.rgba[q + 1] as f32, s.rgba[q + 2] as f32])
        };
        let (px, py) = (x.round() as i32, y.round() as i32);
        for j in -r..=r {
            for i in -r..=r {
                let (mut n, mut sum) = (0, [0.0f32; 3]);
                for (a, b) in [(-0.33, -0.33), (0.0, -0.33), (0.33, -0.33), (-0.33, 0.0), (0.0, 0.0), (0.33, 0.0), (-0.33, 0.33), (0.0, 0.33), (0.33, 0.33)] {
                    if let Some(c) = look(i as f32 + a, j as f32 + b) {
                        n += 1;
                        (0..3).for_each(|q| sum[q] += c[q]);
                    }
                }
                if n >= 4 {
                    self.put(px + i, py + j, z, Mat::Metal, 0.0);
                    self.glow(px + i, py + j, sum.map(|v| (v / n as f32 * 1.22).min(255.0) as u8));
                } else if look(i as f32 - 1.6, j as f32 - 2.4).is_some() || n > 0 {
                    self.shade(px + i, py + j, -1.8);
                }
            }
        }
    }

    /// Small machinery along the outside of a body: boxes, fins, antennas.
    pub fn fringe(&mut self, m: &Mask, z: f32, much: f32) {
        let mut y = m.y0 as f32 + m.h as f32 * 0.08;
        let end = m.y0 as f32 + m.h as f32 * 0.94;
        while y < end {
            let h = scaled(self.grain, self.minor.range(5.0, 22.0)).max(3.0);
            if self.minor.chance(much) {
                if let (Some(a), Some(b)) = (m.row(y as i32), m.row((y + h) as i32)) {
                    let x = a.1.min(b.1) as f32;
                    let out = (a.1 - b.1).abs() as f32 + scaled(self.grain, self.minor.range(2.0, 5.5)).max(1.5);
                    if out < self.s(16.0) + 2.0 {
                        match self.minor.int(0, 3) {
                            0 => self.fins(x, y, out, h, z),
                            1 | 2 => {
                                let q = Mask::chamfer(x - 2.0, y, x + out, y + h, 2.0);
                                self.greeble(&q, z);
                            }
                            _ => {
                                for i in 0..self.minor.int(1, 3) {
                                    let l = scaled(self.grain, self.minor.range(5.0, 12.0));
                                    self.spike((x, y + i as f32 * 3.0), (x + l * 0.8, y + l + i as f32 * 3.0), 1.4, z);
                                }
                            }
                        }
                    }
                }
            }
            y += h + scaled(self.grain, self.minor.range(2.0, 14.0));
        }
    }

    /// Copies the right side onto the left. What is painted next may break the symmetry.
    pub fn mirror(&mut self) {
        for y in 0..self.h {
            for x in 1..=self.ox {
                let (a, b) = ((y * self.w + self.ox - x) as usize, (y * self.w + self.ox + x) as usize);
                self.cells[a] = self.cells[b];
                self.lit[a] = self.lit[b];
            }
        }
        let twins: Vec<Engine> = self.engines.iter().filter(|e| e.x.abs() > 0.5).map(|e| Engine { x: -e.x, ..*e }).collect();
        self.engines.extend(twins);
    }

    // ---------------------------------------------------------------- colours

    pub fn finish(self) -> crate::Sprite {
        self.finish_at().0
    }

    /// The sprite, and where its corner lies on the ship.
    pub(crate) fn finish_at(self) -> (crate::Sprite, i32, i32) {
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
            // Nothing painted: one empty pixel.
            (x0, y0, x1, y1) = (0, 0, 0, 0);
        }
        let (w, h) = (x1 - x0 + 1, y1 - y0 + 1);
        let mut rgba = vec![0u8; (w * h * 4) as usize];
        let z = |x: i32, y: i32| if x >= 0 && y >= 0 && x < self.w && y < self.h { { let c = &self.cells[(y * self.w + x) as usize]; c.z - c.low } } else { -99.0 };
        let reach = (self.s(3.4).round() as i32).clamp(3, 8);
        let row = |y: i32, out: &mut [u8]| {
            for x in x0..=x1 {
                let c = self.cells[(y * self.w + x) as usize];
                if c.mat == Mat::Void {
                    continue;
                }
                let col = c.raw.unwrap_or_else(|| {
                    // The light comes from ahead: shadows fall towards the stern, longer from
                    // what stands higher.
                    let own = c.z - c.low;
                    let mut dark = 0.0f32;
                    for k in 1..=reach {
                        let f = 1.0 - (k - 1) as f32 / reach as f32;
                        for (i, g) in [(0, 1.0), (k / 2 + 1, 0.8), (-k / 2 - 1, 0.8)] {
                            dark = dark.max(((z(x + i, y - k) - own) * 0.7).clamp(0.0, 2.3) * f * g);
                        }
                        if k <= reach / 2 + 1 {
                            for i in [-k, k] {
                                dark = dark.max(((z(x + i, y) - own) * 0.6).clamp(0.0, 1.7) * f * 0.75);
                            }
                        }
                    }
                    let xx = (x - self.ox).abs();
                    let dither = [[-0.06, 0.03], [0.06, -0.03]][(y & 1) as usize][(xx & 1) as usize];
                    let v = c.lv - dark + dither;
                    ramps[c.mat as usize][((v * 2.0 + 10.0).round() as i32).clamp(0, STEPS as i32 - 1) as usize]
                });
                let l = self.lit[(y * self.w + x) as usize];
                let col: Rgb = if l == [0.0; 3] {
                    col
                } else {
                    // Few steps of light too.
                    std::array::from_fn(|k| {
                        let a = (l[k].min(1.8) * 14.0).round() / 14.0;
                        (col[k] as f32 * (1.0 + 1.5 * a) + 52.0 * a).min(255.0) as u8
                    })
                };
                let q = ((x - x0) * 4) as usize;
                out[q..q + 4].copy_from_slice(&[col[0], col[1], col[2], 255]);
            }
        };
        // The giants are shared among a few threads.
        let hands = if h > 2000 { 6 } else { 1 };
        let band = (h as usize).div_ceil(hands);
        std::thread::scope(|scope| {
            for (n, part) in rgba.chunks_mut(band * w as usize * 4).enumerate() {
                let row = &row;
                let mut work = move || {
                    for (j, out) in part.chunks_mut(w as usize * 4).enumerate() {
                        row(y0 + (n * band + j) as i32, out);
                    }
                };
                if hands == 1 { work() } else { drop(scope.spawn(work)) }
            }
        });
        let engines = self.engines.iter().map(|e| Engine { x: e.x + (self.ox - x0) as f32, y: e.y + (self.oy - y0) as f32, w: e.w }).collect();
        (crate::Sprite { w, h, axis: self.ox - x0, rgba, engines, flame: p.flame, craft: self.aboard }, x0 - self.ox, y0 - self.oy)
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

const STEPS: usize = 21;

/// Twenty-one steps around a colour: cold and dense in the shade, pale and warm in the light.
fn ramp(c: Rgb) -> [Rgb; STEPS] {
    std::array::from_fn(|i| {
        let t = (i as f32 - 10.0) / 10.0;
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
