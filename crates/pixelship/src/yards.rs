//! The yards. Outlines are given for the right side, from nose to stern, in shares of the
//! length; each yard has its own layouts for small ships, warships and carriers.

use crate::mask::{Mask, Pt};
use crate::paint::{Mat, Paint, Palette, Plating, Rgb, scaled};
use crate::{Class, Spec, Sprite, Yard};

// -------------------------------------------------------------------- colours

pub fn palette(y: Yard, livery: u8) -> Palette {
    let l = livery as usize % 4;
    let (prime, second, accent, mark, flame): (Rgb, Rgb, Rgb, Rgb, Rgb) = match y {
        Yard::Cinabre => [
            ([152, 48, 47], [118, 37, 41], [214, 92, 62], [228, 204, 200], [96, 214, 236]),
            ([62, 60, 68], [46, 44, 54], [186, 44, 44], [196, 60, 54], [255, 128, 84]),
            ([194, 182, 158], [160, 146, 126], [164, 48, 44], [170, 50, 46], [96, 214, 236]),
            ([76, 122, 106], [58, 96, 88], [206, 150, 72], [222, 214, 188], [150, 232, 180]),
        ][l],
        Yard::Egide => [
            ([98, 104, 112], [72, 77, 86], [204, 104, 44], [198, 202, 204], [116, 176, 255]),
            ([52, 56, 68], [38, 41, 52], [182, 40, 48], [150, 158, 170], [116, 176, 255]),
            ([72, 94, 126], [54, 70, 98], [226, 176, 66], [206, 214, 222], [116, 176, 255]),
            ([152, 134, 102], [120, 104, 80], [92, 60, 44], [222, 210, 184], [255, 164, 92]),
        ][l],
        Yard::Orfroi => [
            ([88, 90, 96], [66, 68, 76], [240, 140, 40], [246, 190, 90], [255, 176, 84]),
            ([78, 88, 102], [56, 66, 82], [54, 196, 220], [140, 232, 240], [110, 220, 255]),
            ([78, 74, 90], [58, 54, 70], [190, 70, 200], [226, 150, 232], [214, 130, 255]),
            ([58, 60, 62], [44, 45, 49], [216, 180, 76], [240, 220, 150], [255, 214, 130]),
        ][l],
        Yard::Halden => [
            ([102, 120, 136], [78, 92, 108], [196, 158, 62], [206, 208, 202], [255, 176, 100]),
            ([196, 152, 58], [92, 92, 92], [52, 52, 56], [54, 54, 58], [130, 206, 255]),
            ([138, 100, 82], [106, 80, 70], [206, 186, 150], [214, 200, 172], [255, 160, 90]),
            ([106, 112, 82], [80, 86, 66], [206, 110, 50], [212, 210, 184], [255, 190, 110]),
        ][l],
        Yard::Ferraille => [
            ([72, 124, 126], [128, 50, 46], [178, 134, 66], [206, 200, 180], [255, 170, 80]),
            ([146, 88, 56], [186, 152, 62], [84, 86, 88], [214, 204, 180], [255, 170, 80]),
            ([112, 114, 78], [190, 104, 48], [150, 154, 150], [208, 204, 184], [130, 226, 255]),
            ([98, 74, 116], [186, 176, 148], [92, 166, 122], [218, 210, 186], [190, 255, 150]),
        ][l],
        Yard::Orion | Yard::Seraphin => unreachable!("drawn by the first rules"),
    };
    let (mech, metal, glass, deck, light): (Rgb, Rgb, Rgb, Rgb, Rgb) = match y {
        Yard::Cinabre => ([62, 60, 66], [122, 120, 124], [92, 164, 186], [52, 72, 70], [150, 224, 232]),
        Yard::Egide => ([56, 58, 66], [112, 114, 120], [94, 134, 160], [54, 58, 66], [255, 176, 92]),
        Yard::Orfroi => ([54, 54, 60], [116, 114, 116], [226, 160, 62], [52, 54, 62], accent),
        Yard::Halden => ([60, 62, 66], [126, 126, 126], [202, 164, 92], [66, 68, 66], [250, 206, 120]),
        Yard::Ferraille => ([62, 58, 56], [126, 116, 108], [150, 182, 92], [70, 66, 60], [248, 190, 96]),
        Yard::Orion | Yard::Seraphin => unreachable!("drawn by the first rules"),
    };
    // Guide lights of the decks.
    let strip: Rgb = match (y, l) {
        (Yard::Cinabre, 0 | 2) => [255, 196, 84],
        (Yard::Cinabre, _) | (Yard::Egide, 1) => [255, 88, 66],
        (Yard::Egide, 3) => [255, 206, 110],
        (Yard::Egide, _) => [104, 190, 255],
        (Yard::Orfroi, _) => accent,
        (Yard::Halden, 0 | 3) => [204, 232, 70],
        (Yard::Halden, _) => [255, 196, 80],
        _ => [176, 226, 84],
    };
    Palette { strip, hot: [255, 82, 36], prime, second, accent, mark, mech, metal, glass, deck, flame, light }
}

// -------------------------------------------------------------------- armour

const SLABS: Plating = Plating { lanes: &[0.36, 0.72], plate: (26.0, 64.0), slope: -0.5, open: 0.4, gap: 4.0, second: 0.12, uneven: 0.3, round: 0.7, fittings: 1.0 };
const FACETS: Plating = Plating { lanes: &[0.3, 0.64], plate: (24.0, 58.0), slope: 0.8, open: 0.22, gap: 3.0, second: 0.3, uneven: 0.55, round: 1.0, fittings: 1.1 };
const SCALES: Plating = Plating { lanes: &[0.4], plate: (13.0, 30.0), slope: -0.8, open: 0.34, gap: 3.0, second: 0.35, uneven: 0.4, round: 1.1, fittings: 0.8 };
const GIRDERS: Plating = Plating { lanes: &[0.5], plate: (20.0, 50.0), slope: 0.0, open: 0.45, gap: 4.0, second: 0.3, uneven: 0.4, round: 0.6, fittings: 1.3 };
const SCRAP: Plating = Plating { lanes: &[0.3, 0.6, 0.85], plate: (12.0, 34.0), slope: 0.0, open: 0.36, gap: 4.0, second: 0.05, uneven: 1.1, round: 0.9, fittings: 1.5 };

/// Length of the fighters shown on the decks, drawn finer than life so that several fit.
const PARKED: f32 = 96.0;

struct Ship {
    p: Paint,
    class: Class,
    layout: u32,
    spec: Spec,
}

pub fn draw(s: &Spec, len: f32) -> Sprite {
    let key = |k: u64| (s.seed as u64) ^ (s.yard as u64 + 1) << 40 ^ (s.class as u64 + 1) << 48 ^ k << 56;
    let wobble = if s.variant == 0 { 0.0 } else { 1.0 };
    let p = Paint::new(len, key(0), key(s.variant as u64 + 1), wobble, palette(s.yard, s.livery));
    let mut b = Ship { p, class: s.class, layout: s.layout(), spec: *s };
    match s.yard {
        Yard::Egide => (b.p.cap, b.p.domes) = (Mat::Metal, false),
        _ => {}
    }
    let flat_top = s.class.carrier() && s.yard != Yard::Ferraille && b.layout == 2;
    match (s.yard, s.class) {
        _ if flat_top => b.flat_top(),
        (Yard::Cinabre, c) if c.small() => b.cinabre_small(),
        (Yard::Cinabre, c) if c.carrier() => b.cinabre_carrier(),
        (Yard::Cinabre, _) => b.cinabre(),
        (Yard::Egide, c) if c.small() => b.egide_small(),
        (Yard::Egide, c) if c.carrier() => b.egide_carrier(),
        (Yard::Egide, _) => b.egide(),
        (Yard::Orfroi, c) if c.small() => b.orfroi_small(),
        (Yard::Orfroi, c) if c.carrier() => b.orfroi_carrier(),
        (Yard::Orfroi, _) => b.orfroi(),
        (Yard::Halden, c) if c.small() => b.halden_small(),
        (Yard::Halden, c) if c.carrier() => b.halden_carrier(),
        (Yard::Halden, _) => b.halden(),
        _ => b.ferraille(),
    }
    if !s.class.small() && s.yard != Yard::Ferraille {
        b.extras();
    }
    if s.yard != Yard::Ferraille {
        b.p.mirror();
    }
    if flat_top {
        b.island();
    }
    if s.class.carrier() {
        b.parked();
    }
    b.lamps();
    b.p.finish()
}

impl Ship {
    /// 0 for the smallest warships, 1 around the cruiser, more for capital ships.
    fn tier(&self) -> f32 {
        self.p.len / 290.0
    }

    /// Radius of the light and the heavy turrets.
    fn guns(&self) -> (f32, f32) {
        let t = self.tier();
        ((2.4 + 1.5 * t).min(8.5), (3.2 + 4.2 * t).min(21.0))
    }

    /// A body on the axis.
    fn hull(&mut self, pts: &[Pt], z: f32, c: &Plating, notch: f32) -> Mask {
        let o = self.p.outline(pts);
        let o = self.p.notched(&o, notch);
        let m = Mask::sym(&o);
        self.p.armour(&m, z, c);
        m
    }

    /// A body beside the axis, its twin comes with the mirror. Closed outline.
    fn pod(&mut self, pts: &[Pt], z: f32, c: &Plating) -> Mask {
        let o = self.p.outline(pts);
        let m = Mask::poly(&o);
        self.p.armour(&m, z, c);
        m
    }

    /// Turrets on a body, `u` across it (0 to 1), from `y0` to `y1` along it, where they fit.
    fn arm(&mut self, m: &Mask, u: f32, y0: f32, y1: f32, n: i32, r: f32, barrels: i32) {
        let d = m.depth();
        let axis = m.x0 < 0 && m.x0 + m.w > 1 && u >= 0.0 && m.get(0, m.y0 + m.h / 2);
        let room = ((y1 - y0) * m.h as f32 / (r * 3.0 + 3.0)) as i32 + 1;
        let n = if self.class == Class::Corvette { (n + 1) / 2 } else { n };
        let n = n.min(room);
        let turn = self.p.minor.pick(&[0.0, 0.5, 0.9]);
        for i in 0..n {
            let t = if n > 1 { i as f32 / (n - 1) as f32 } else { 0.5 };
            let y = m.y0 as f32 + (y0 + (y1 - y0) * t) * m.h as f32;
            let Some((a, b)) = m.row(y as i32) else { continue };
            let x = if axis { u * b as f32 } else { a as f32 + u * (b - a) as f32 };
            let clear = [-1.0, 0.0, 1.0].iter().all(|k| self.p.mat((x + k * (r + 1.0)) as i32, y as i32) != Mat::Deck);
            if clear && d.get(x as i32, y as i32) as f32 >= r * 0.9 {
                let a = if x.abs() < 1.0 { 0.0 } else { turn * (0.3 + t) + self.p.minor.range(-0.15, 0.25) };
                self.p.turret(x.round(), y.round(), r, a, barrels);
            }
        }
    }

    fn plating(&self) -> &'static Plating {
        match self.spec.yard {
            Yard::Cinabre => &SLABS,
            Yard::Egide => &FACETS,
            Yard::Orfroi => &SCALES,
            Yard::Halden => &GIRDERS,
            _ => &SCRAP,
        }
    }

    /// The great carrier every yard builds its own way: one broad deck from bow to stern, the
    /// island on its right edge (added by `island` once the hull is mirrored).
    fn flat_top(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        let d = 0.085;
        let w = d + self.p.v(0.045, 0.065);
        let f = w + self.p.v(0.02, 0.06);
        let c = self.plating();
        let bow = self.p.v(0.02, 0.06);
        let m = match self.spec.yard {
            Yard::Cinabre => self.hull(&[(w - 0.02, 0.0), (w, 0.02), (w, 0.3), (w + 0.02, 0.36), (w + 0.02, 0.56), (f + 0.02, 0.68), (f + 0.02, 0.84), (d, 0.95), (0.03, 0.95)], 2.0, c, 0.7),
            Yard::Egide => self.hull(&[(d + 0.005, bow), (d + 0.03, 0.0), (w, 0.14), (w + 0.01, 0.34), (w - 0.01, 0.44), (f, 0.6), (f + 0.05, 0.82), (f + 0.01, 0.9), (d, 0.95), (0.03, 0.95)], 2.0, c, 0.4),
            Yard::Orfroi => self.hull(&[(d + 0.005, 0.04), (d + 0.02, 0.0), (w, 0.12), (w - 0.015, 0.2), (w, 0.26), (w, 0.42), (w - 0.015, 0.48), (f, 0.56), (f, 0.74), (w - 0.01, 0.8), (w, 0.88), (0.04, 0.95)], 2.0, c, 0.2),
            _ => self.hull(&[(w, 0.0), (w, 0.26), (w - 0.02, 0.28), (w - 0.02, 0.33), (w + 0.01, 0.35), (w + 0.01, 0.6), (f + 0.02, 0.64), (f + 0.02, 0.92), (0.04, 0.95)], 2.0, c, 0.8),
        };
        match self.spec.yard {
            Yard::Cinabre => self.white_bands(&m, 2.0, 0.02, 2),
            Yard::Halden => self.p.bands(&m, 2.0, l * 0.03, self.p.s(7.0), 3, 0.6, Mat::Accent),
            Yard::Orfroi => self.inlay(&m, 2.0, 0.0, 0.95),
            _ => self.edging(&m, 2.0, 0.0, 0.6),
        }
        self.p.fringe(&m, 0.4, 0.6);
        let deck = Mask::rect(-(l * d) as i32, (l * 0.03) as i32, (l * d) as i32, (l * 0.8) as i32);
        self.deck(&deck, 2.8, 3, false);
        self.arm(&m, 0.84, 0.08, 0.6, 5, sr, 2);
        self.arm(&m, 0.8, 0.72, 0.86, 2, br, 2);
        self.arm(&m, 0.35, 0.93, 0.93, 1, br * 0.8, 2);
        let out = if self.spec.yard == Yard::Orfroi { w - 0.035 } else { f - 0.02 };
        self.p.drives(l * out, l * 0.96, 2, l * 0.04, 1.0);
        self.p.drives(0.0, l * 1.0, 4, l * 0.038, 1.0);
    }

    fn island(&mut self) {
        let l = self.p.len;
        let c = self.plating();
        let (a, b) = (self.p.v(0.38, 0.46), self.p.v(0.66, 0.72));
        let m = self.pod(&[(0.08, a + 0.02), (0.1, a), (0.14, a + 0.01), (0.16, a + 0.05), (0.16, b - 0.03), (0.14, b), (0.09, b), (0.08, b - 0.02)], 4.0, c);
        let y = a + 0.09;
        self.p.bridge_at((l * 0.12).round(), l * y, l * 0.065, l * 0.12, 4.6);
        self.arm(&m, 0.5, 0.12, 0.12, 1, self.guns().1 * 0.9, 2);
        self.p.dome((l * 0.12).round(), l * (b - 0.025), l * 0.013, Mat::Mark);
        // Whatever stood there has left the deck to the island.
        self.p.pads.retain(|p| !(p.0 > l * 0.03 && p.1 > l * a - 50.0 && p.1 < l * b + 50.0));
    }

    /// One or two modules picked for this ship among those of its yard.
    fn extras(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        let c = self.plating();
        let first = self.p.major.int(0, 6);
        let second = self.p.major.int(0, 9);
        for kind in [first, second] {
            let y = self.p.v(0.42, 0.7);
            let Some(e) = self.p.edge(y * l) else { continue };
            let e = (e / l).max(0.04);
            // Too wide already, or an outrigger with nothing behind it to hold on to.
            if e > 0.24 || self.p.mat((e * 0.62 * l) as i32, (y * l) as i32) == Mat::Void {
                continue;
            }
            let i = e * 0.7;
            match kind {
                // Sponsons with a turret.
                0 => {
                    let o = self.p.v(0.035, 0.07);
                    let m = self.pod(&[(i, y - 0.05), (e + o * 0.6, y - 0.03), (e + o, y + 0.01), (e + o, y + 0.07), (e + o * 0.5, y + 0.11), (i, y + 0.12)], 1.8, c);
                    self.arm(&m, 0.72, 0.5, 0.5, 1, br * 0.85, 2);
                }
                // Swept fins.
                1 => {
                    let o = self.p.v(0.06, 0.13);
                    let d = self.p.v(0.04, 0.14);
                    self.pod(&[(i, y), (e, y + 0.01), (e + o, y + d), (e + o - 0.01, y + d + 0.05), (i, y + 0.12)], 1.2, c);
                }
                // Fins the other way.
                2 => {
                    let o = self.p.v(0.05, 0.1);
                    self.pod(&[(i, y), (e, y + 0.02), (e + o, y - 0.1), (e + o + 0.015, y - 0.06), (e + o * 0.7, y + 0.07), (i, y + 0.12)], 1.2, c);
                }
                // Missile boxes hung outside.
                3 => {
                    let n = (3.0 * self.tier()) as i32 + 2;
                    let x = (e * l + self.p.s(8.0)).round();
                    self.p.strut((i * l, y * l), (x, y * l), 4.0, 1.0);
                    self.p.missiles(x, y * l, 2, n);
                }
                // Long side guns.
                4 => {
                    let x = (e * l - 1.0).round();
                    let h = self.p.v(0.2, 0.3);
                    self.p.cannon(x, (y - h) * l, y * l, (l * 0.022).max(3.0), 1.6, Mat::Second);
                }
                // Outer tanks.
                5 | 6 => {
                    let w = self.p.s(7.0).max(2.5);
                    let x = e * l + w * 0.5;
                    self.p.strut((i * l, y * l), (x, y * l), 4.0, 1.0);
                    self.p.tank(&Mask::chamfer(x - w, (y - 0.06) * l, x + w, (y + 0.09) * l, w * 0.6), 1.4, Mat::Second, self.p.s(11.0).max(4.0) as i32);
                }
                _ => {
                    let x = (e * l * 0.8).round();
                    if let Some(a) = self.p.edge(l * 0.4) {
                        self.p.spike((a - 2.0, l * 0.4), (a + l * 0.05, l * 0.24), 1.6, 0.2);
                    }
                    if self.p.mat(x as i32, (y * l) as i32) == Mat::Prime {
                        self.p.turret(x, (y * l).round(), sr, 0.9, 2);
                    }
                }
            }
        }
    }

    /// Fighters on the deck, in the ship's own colours.
    fn parked(&mut self) {
        let spots = std::mem::take(&mut self.p.pads);
        for (i, (x, y, z)) in spots.into_iter().enumerate() {
            if self.p.minor.chance(0.2) {
                continue;
            }
            let class = if i % 5 == 4 { Class::Bombardier } else { Class::Chasseur };
            let s = Spec { class, variant: 0, ..self.spec };
            let sprite = draw(&s, if class == Class::Bombardier { PARKED * 1.12 } else { PARKED });
            self.p.park(&sprite, x as i32, y as i32, z + 0.5);
        }
    }

    /// A deck with places for the fighters in `cols` columns, on its flat part.
    fn deck(&mut self, m: &Mask, z: f32, cols: i32, both: bool) {
        // Round at the bottom of the ramp.
        let (half, mid) = (m.w as f32 * 0.5, m.x0 as f32 + m.w as f32 * 0.5 - 0.5);
        let (r, low) = (half * 0.55, (m.y0 + m.h) as f32);
        let m = Mask::from_fn(m.x0, m.y0, m.x0 + m.w - 1, m.y0 + m.h - 1, |x, y| {
            let (dx, dy) = (((x as f32 - mid).abs() - half + r).max(0.0), (y as f32 - low + r).max(0.0));
            dx.hypot(dy) <= r
        });
        self.p.deck(&m, z);
        let cols = cols.min(m.w / 84).max(1);
        let end = m.y0 as f32 + m.h as f32 * 0.52;
        let mut y = m.y0 as f32 + (m.h as f32 * 0.08).max(20.0) + PARKED * 0.6;
        while y < end {
            for c in 0..cols {
                let x = mid + (c as f32 - (cols - 1) as f32 * 0.5) * (m.w as f32 / cols as f32) * 0.94;
                self.p.pads.push((x, y, z));
                if both {
                    self.p.pads.push((-x, y, z));
                }
            }
            y += PARKED * 1.22;
        }
    }


    // ---------------------------------------------------------------- small ships

    /// Navigation lamps: red to port, green to starboard, at the outermost points of a small
    /// ship or on the bows of a carrier.
    fn lamps(&mut self) {
        let l = self.p.len;
        let r = self.p.s(1.8).max(1.4);
        for s in [-1.0f32, 1.0] {
            let c = if s < 0.0 { [255, 64, 56] } else { [84, 255, 112] };
            let rows: Vec<i32> = if self.class.small() { ((l * 0.1) as i32..(l * 0.95) as i32).collect() } else { ((l * 0.0) as i32..(l * 0.5) as i32).collect() };
            let reach = |p: &Paint, y: i32| (0..(l * 0.6) as i32).rev().find(|x| matches!(p.mat((*x as f32 * s) as i32, y), Mat::Prime | Mat::Second | Mat::Mark | Mat::Accent)).unwrap_or(0);
            let Some((x, y)) = rows.into_iter().map(|y| (reach(&self.p, y), y)).max_by_key(|q| q.0) else { continue };
            self.p.lamp((x as f32 - r * 1.5) * s, y as f32 + r, r, c);
        }
    }

    /// A wing: plates, a leading edge, flaps, a thicker root.
    fn wing(&mut self, pts: &[Pt], z: f32, c: &Plating, edge: Mat) -> Mask {
        let m = self.pod(pts, z, c);
        let (l, w) = (self.p.len, self.p.s(3.2).round().max(2.0) as i32);
        self.p.leading(&m, z, w, edge);
        let (a, b) = (self.p.v(0.24, 0.36), self.p.v(0.7, 0.88));
        self.p.flap(&m, z, a, (a + b) * 0.5 - 0.02, l * 0.05);
        self.p.flap(&m, z, (a + b) * 0.5 + 0.02, b, l * 0.045);
        let d = m.depth();
        let u = self.p.v(0.34, 0.5);
        let inset = self.p.s(6.0) as i32;
        let root = Mask::from_fn(m.x0, m.y0, m.x0 + m.w, m.y0 + m.h, |x, y| d.get(x, y) > inset && (x - m.x0) as f32 + (y - m.y0) as f32 * 0.12 < m.w as f32 * u);
        if root.area() > 150 {
            self.p.armour(&root, z + 0.7, c);
        }
        m
    }

    /// The body of a small ship: nacelles with their intakes, hull, spine, cockpit, drives.
    fn body(&mut self, nose: &[Pt], c: &Plating, x: f32, intake: f32, cockpit: (f32, f32, f32)) {
        let l = self.p.len;
        let heavy = self.class == Class::Bombardier;
        let w = if heavy { 0.058 } else { 0.05 };
        let n = self.pod(&[(x - w, intake), (x + w * 0.9, intake + 0.012), (x + w * 1.35, intake + 0.1), (x + w * 1.3, 0.76), (x + w * 0.9, 0.87), (x - w, 0.87)], 2.7, c);
        self.p.intake(x * l, intake * l, w * 1.5 * l, l * 0.07, 2.9);
        let _ = n;
        let m = self.hull(nose, 3.3, c, 0.0);
        let mut bow = m.clone();
        // A radome of another tone at the very front.
        let tip = m.y0 + (l * 0.09) as i32;
        bow.each_mut(|_, y| y < tip);
        self.p.colour(&bow, 3.3, Mat::Second);
        let (y0, h, cw) = cockpit;
        let end = self.p.v(0.8, 0.88);
        let k = self.p.v(0.03, 0.045);
        let from = y0 + h + 0.015;
        let spine = Mask::sym(&self.p.outline(&[(k * 0.6, from), (k, from + 0.04), (k * 1.1, from + 0.16), (k * 0.7, from + 0.2), (k * 0.8, end - 0.08), (k * 0.4, end)]));
        self.p.armour(&spine, 4.1, &Plating { plate: (12.0, 26.0), open: 0.5, ..*c });
        self.p.slots(0, (l * (from + 0.06)) as i32, (l * (end - 0.08)) as i32, 6, self.p.pal.light);
        self.p.canopy(l * y0, l * (y0 + h), l * cw, 5.6);
        self.p.jets(l * 0.055, l * (y0 - 0.035), 3.3);
        self.p.jets(l * (x + w * 0.4), l * 0.8, 2.7);
        self.p.engine(l * x, l * 0.965, l * w * 2.1, 1.4);
        if heavy {
            self.p.engine(0.0, l * 0.985, l * w * 1.8, 1.4);
            self.p.turret(0.0, (l * (from + 0.12)).round(), l * 0.034, 0.0, 2);
        }
    }

    /// What hangs from the wings: guns, missiles or rockets; bombers carry two kinds.
    fn stores(&mut self, m: &Mask, z: f32) {
        let l = self.p.len;
        let first = self.p.major.int(0, 2);
        let n = if self.class == Class::Bombardier { 2 } else { 1 };
        for i in 0..n {
            let u = if i == 0 { self.p.v(0.52, 0.66) } else { 0.26 };
            let x = (m.x0 as f32 + m.w as f32 * u).round();
            let col: Vec<i32> = (m.y0..m.y0 + m.h).filter(|y| m.get(x as i32, *y)).collect();
            let (Some(a), Some(b)) = (col.first(), col.last()) else { continue };
            let (a, b) = (*a as f32, *b as f32);
            match (first + i) % 3 {
                0 => self.p.gunpod(x, a - l * 0.13, b - (b - a) * 0.25, l * 0.045, z + 1.6),
                1 => {
                    for q in [-1.0, 1.0] {
                        self.p.missile((x + q * l * 0.026).round(), (a + b) * 0.5 - l * 0.02 + q * l * 0.012, l * 0.2, z + 1.5);
                    }
                }
                _ => self.p.missiles(x, (a + b) * 0.5, 2, 5),
            }
        }
    }

    fn cinabre_small(&mut self) {
        let r = self.p.v(0.3, 0.4);
        let l = self.p.len;
        let c = &Plating { gap: 2.6, open: 0.24, plate: (20.0, 44.0), ..SLABS };
        let nose: &[Pt] = &[(0.035, 0.06), (0.075, 0.1), (0.1, 0.22), (0.105, 0.42), (0.13, 0.52), (0.125, 0.7), (0.085, 0.86), (0.04, 0.91)];
        match self.layout {
            // Two armoured arms, like a pair of pincers.
            0 => {
                let a = self.p.v(0.02, 0.12);
                self.p.strut((0.0, l * 0.5), (l * r, l * 0.47), l * 0.085, 1.0);
                self.p.strut((0.0, l * 0.63), (l * r, l * 0.6), l * 0.05, 1.0);
                let arm = self.pod(&[(r - 0.075, a + 0.2), (r - 0.05, a + 0.06), (r - 0.01, a), (r + 0.045, a + 0.015), (r + 0.085, a + 0.17), (r + 0.1, 0.42), (r + 0.08, 0.66), (r + 0.02, 0.8), (r - 0.05, 0.74), (r - 0.085, 0.56)], 2.0, c);
                self.p.leading(&arm, 2.0, 3, Mat::Mark);
                self.white_bands(&arm, 2.0, 0.26, 2);
                self.p.cannon((l * (r + 0.01)).round(), l * (a - 0.12), l * (a + 0.16), l * 0.034, 2.8, Mat::Second);
                self.p.missiles((l * (r + 0.01)).round(), l * 0.54, 2, 5);
                self.p.engine(l * (r + 0.0), l * 0.85, l * 0.07, 1.2);
                self.p.fringe(&arm, 0.8, 0.5);
            }
            // Stub wings around a keel gun.
            1 => {
                let w = self.wing(&[(0.08, 0.36), (r - 0.04, 0.46), (r, 0.3), (r + 0.045, 0.28), (r + 0.075, 0.42), (r + 0.07, 0.7), (r + 0.02, 0.77), (r - 0.05, 0.71), (0.08, 0.78)], 2.0, c, Mat::Mark);
                self.white_bands(&w, 2.0, 0.42, 1);
                self.p.gunpod((l * (r + 0.035)).round(), l * 0.12, l * 0.6, l * 0.045, 3.2);
                self.p.cannon(0.0, -l * 0.08, l * 0.16, l * 0.055, 3.8, Mat::Second);
                self.pod(&[(0.1, 0.74), (0.22, 0.86), (0.23, 0.97), (0.17, 0.96), (0.1, 0.88)], 1.7, c);
                self.stores(&w, 2.0);
            }
            // Broad shoulders swept forward.
            _ => {
                let w = self.wing(&[(0.06, 0.32), (r - 0.1, 0.24), (r - 0.05, 0.04), (r - 0.01, 0.0), (r + 0.035, 0.12), (r + 0.06, 0.32), (r + 0.01, 0.5), (0.2, 0.66), (0.1, 0.78)], 2.0, c, Mat::Mark);
                self.white_bands(&w, 2.0, 0.34, 2);
                self.p.spike((l * (r - 0.01), l * 0.06), (l * (r - 0.01), -l * 0.08), 1.6, 1.8);
                self.pod(&[(0.1, 0.7), (0.25, 0.76), (0.27, 0.88), (0.18, 0.93), (0.1, 0.88)], 1.7, c);
                self.stores(&w, 2.0);
            }
        }
        self.body(nose, c, 0.088, 0.44, (0.17, 0.25, 0.115));
    }

    fn egide_small(&mut self) {
        let r = self.p.v(0.36, 0.48);
        let l = self.p.len;
        let c = &Plating { gap: 2.2, open: 0.16, plate: (22.0, 48.0), ..FACETS };
        let nose: &[Pt] = &[(0.018, 0.0), (0.036, 0.07), (0.062, 0.18), (0.08, 0.34), (0.115, 0.44), (0.125, 0.62), (0.095, 0.84), (0.045, 0.92)];
        match self.layout {
            // Swept wings, canards, twin tail.
            0 => {
                let w = self.wing(&[(0.07, 0.38), (0.15, 0.42), (r - 0.02, 0.68), (r + 0.01, 0.74), (r + 0.012, 0.87), (r - 0.05, 0.85), (r - 0.1, 0.81), (0.1, 0.83)], 2.0, c, Mat::Accent);
                let canard = self.pod(&[(0.05, 0.2), (0.17, 0.29), (0.18, 0.35), (0.15, 0.355), (0.06, 0.33)], 1.8, c);
                self.p.leading(&canard, 1.8, 2, Mat::Accent);
                self.p.missile((l * (r + 0.012)).round(), l * 0.72, l * 0.2, 2.6);
                self.stores(&w, 2.0);
                let t = self.pod(&[(0.1, 0.74), (0.135, 0.78), (0.21, 0.94), (0.2, 1.02), (0.15, 0.98), (0.1, 0.9)], 3.0, c);
                self.p.leading(&t, 3.0, 2, Mat::Accent);
            }
            // Blades reaching ahead of the cockpit.
            1 => {
                let b = self.wing(&[(0.09, 0.36), (r * 0.58, 0.28), (r * 0.68, 0.06), (r * 0.76, 0.0), (r * 0.86, 0.1), (r, 0.42), (r * 0.97, 0.56), (r * 0.8, 0.72), (0.2, 0.78), (0.1, 0.8)], 2.0, c, Mat::Accent);
                self.p.gunpod((l * r * 0.62).round(), l * 0.12, l * 0.5, l * 0.04, 3.0);
                self.stores(&b, 2.0);
                let t = self.pod(&[(0.1, 0.72), (0.19, 0.82), (0.27, 0.9), (0.24, 1.0), (0.16, 0.95), (0.1, 0.9)], 2.9, c);
                self.p.leading(&t, 2.9, 2, Mat::Accent);
            }
            // A dart, almost one wing.
            _ => {
                let w = self.wing(&[(0.04, 0.12), (0.1, 0.28), (0.18, 0.38), (r, 0.7), (r + 0.005, 0.8), (r - 0.12, 0.74), (r - 0.17, 0.9), (0.18, 0.8), (0.08, 0.9)], 2.0, c, Mat::Second);
                self.p.bands(&w, 2.0, l * 0.62, l * 0.012, 3, 0.5, Mat::Accent);
                self.stores(&w, 2.0);
                self.pod(&[(0.06, 0.5), (0.13, 0.54), (0.17, 0.66), (0.16, 0.8), (0.08, 0.84)], 2.5, c);
            }
        }
        self.body(nose, c, 0.08, 0.46, (0.15, 0.25, 0.1));
    }

    fn orfroi_small(&mut self) {
        let r = self.p.v(0.26, 0.38);
        let l = self.p.len;
        let c = &Plating { gap: 2.2, open: 0.26, plate: (14.0, 30.0), ..SCALES };
        let nose: &[Pt] = &[(0.017, 0.0), (0.028, 0.08), (0.044, 0.14), (0.045, 0.22), (0.075, 0.3), (0.085, 0.42), (0.07, 0.5), (0.1, 0.6), (0.1, 0.72), (0.07, 0.86), (0.03, 0.93)];
        match self.layout {
            // A wasp: wings turned forward at the tips.
            0 => {
                let w = self.wing(&[(0.06, 0.46), (r * 0.7, 0.42), (r * 0.94, 0.24), (r + 0.03, 0.16), (r + 0.06, 0.34), (r + 0.05, 0.56), (r - 0.02, 0.7), (r * 0.6, 0.68), (0.07, 0.76)], 2.0, c, Mat::Metal);
                self.inlay(&w, 2.0, 0.0, 1.0);
                self.p.cannon((l * (r + 0.02)).round(), l * 0.0, l * 0.36, l * 0.026, 2.9, Mat::Second);
                self.stores(&w, 2.0);
            }
            // A mantis: legs folded along the body.
            1 => {
                for i in 0..4 {
                    let (y, o) = (0.42 + i as f32 * 0.1, r * (0.72 + 0.1 * i as f32));
                    self.p.strut((l * 0.06, l * (y + 0.04)), (l * o * 0.75, l * (y - 0.02)), l * 0.022, 1.2);
                    let leg = self.pod(&[(o * 0.72, y - 0.01), (o * 0.8, y - 0.06), (o + 0.02, y - 0.15), (o + 0.035, y - 0.13), (o * 0.98, y - 0.02), (o * 0.82, y + 0.03)], 1.8, c);
                    self.p.leading(&leg, 1.8, 2, Mat::Accent);
                }
                self.p.gunpod((l * 0.15).round(), l * 0.16, l * 0.52, l * 0.04, 2.4);
                let t = self.pod(&[(0.08, 0.7), (0.18, 0.78), (0.24, 0.94), (0.2, 1.0), (0.14, 0.94), (0.08, 0.88)], 2.0, c);
                self.inlay(&t, 2.0, 0.0, 1.0);
            }
            // An arrow with its feathers behind.
            _ => {
                let w = self.wing(&[(0.05, 0.5), (0.14, 0.56), (r, 0.82), (r + 0.05, 0.98), (r + 0.01, 1.0), (r - 0.06, 0.9), (0.18, 0.84), (0.07, 0.88)], 2.0, c, Mat::Metal);
                self.inlay(&w, 2.0, 0.0, 1.0);
                let f = self.pod(&[(0.05, 0.24), (0.12, 0.34), (0.2, 0.52), (0.18, 0.56), (0.1, 0.48), (0.05, 0.44)], 1.7, c);
                self.p.leading(&f, 1.7, 2, Mat::Accent);
                self.stores(&w, 2.0);
            }
        }
        self.body(nose, c, 0.072, 0.52, (0.2, 0.22, 0.09));
        let hull = Mask::sym(&[(l * 0.05, l * 0.5), (l * 0.1, l * 0.6), (l * 0.1, l * 0.72), (l * 0.05, l * 0.88)]);
        self.inlay(&hull, 3.3, 0.0, 1.0);
    }

    fn halden_small(&mut self) {
        let r = self.p.v(0.24, 0.33);
        let l = self.p.len;
        let c = &Plating { gap: 2.6, open: 0.28, plate: (16.0, 38.0), ..GIRDERS };
        let nose: &[Pt] = &[(0.07, 0.08), (0.105, 0.12), (0.115, 0.24), (0.1, 0.3), (0.12, 0.36), (0.135, 0.44), (0.135, 0.72), (0.11, 0.8), (0.1, 0.88), (0.04, 0.9)];
        match self.layout {
            // A tug: tanks held out on girders.
            0 => {
                self.p.strut((0.0, l * 0.44), (l * r, l * 0.44), l * 0.05, 1.0);
                self.p.strut((0.0, l * 0.68), (l * r, l * 0.68), l * 0.05, 1.0);
                self.p.tank(&Mask::chamfer(l * (r - 0.065), l * 0.3, l * (r + 0.075), l * 0.82, l * 0.03), 2.0, Mat::Second, 18);
                let cage = self.pod(&[(r - 0.075, 0.4), (r + 0.09, 0.4), (r + 0.1, 0.44), (r + 0.09, 0.5), (r - 0.075, 0.5)], 2.6, c);
                self.p.leading(&cage, 2.6, 3, Mat::Accent);
                self.pod(&[(r - 0.075, 0.64), (r + 0.09, 0.64), (r + 0.1, 0.68), (r + 0.09, 0.73), (r - 0.075, 0.73)], 2.6, c);
                self.p.gunpod((l * (r + 0.01)).round(), l * 0.06, l * 0.42, l * 0.05, 3.2);
                self.p.engine((l * (r + 0.005)).round(), l * 0.9, l * 0.08, 1.2);
            }
            // Two great guns, a ship between them.
            1 => {
                let w = self.wing(&[(0.08, 0.42), (r + 0.09, 0.4), (r + 0.12, 0.46), (r + 0.12, 0.7), (r + 0.07, 0.78), (0.08, 0.78)], 2.0, c, Mat::Accent);
                self.p.cannon((l * r).round(), -l * 0.02, l * 0.56, l * 0.075, 3.4, Mat::Second);
                self.p.missiles((l * (r + 0.0)).round(), l * 0.67, 3, 3);
                self.p.fringe(&w, 1.0, 0.8);
            }
            // A forklift: arms ahead, a heavy square stern.
            _ => {
                let w = self.wing(&[(0.08, 0.34), (r - 0.05, 0.28), (r - 0.04, 0.1), (r, 0.05), (r + 0.06, 0.06), (r + 0.09, 0.12), (r + 0.1, 0.52), (r + 0.05, 0.66), (0.2, 0.72), (0.08, 0.84)], 2.0, c, Mat::Accent);
                self.p.bands(&w, 2.0, l * 0.1, l * 0.022, 3, 0.7, Mat::Accent);
                self.p.missiles((l * (r + 0.03)).round(), l * 0.32, 2, 6);
                self.stores(&w, 2.0);
            }
        }
        self.body(nose, c, 0.09, 0.5, (0.15, 0.23, 0.125));
    }

    fn ferraille_small(&mut self, s: f32) {
        let l = self.p.len;
        let r = self.p.v(0.24, 0.35);
        self.p.strut((-l * 0.26, l * 0.55), (l * 0.26, l * 0.52), l * 0.07, 1.0);
        self.p.strut((-l * 0.24, l * 0.68), (l * 0.24, l * 0.66), l * 0.04, 1.0);
        let a = self.lump(s, &[(r - 0.08, 0.24), (r - 0.02, 0.1), (r + 0.05, 0.08), (r + 0.1, 0.26), (r + 0.11, 0.56), (r + 0.06, 0.74), (r - 0.05, 0.78), (r - 0.09, 0.6)], 2.0);
        self.p.fringe(&a, 0.8, 0.6);
        let x = (s * l * (r + 0.01)).round();
        match self.layout {
            0 => {
                self.lump(-s, &[(0.13, 0.4), (0.26, 0.34), (0.34, 0.42), (0.36, 0.64), (0.27, 0.82), (0.14, 0.84)], 2.0);
                self.p.cannon((-s * l * 0.25).round(), l * 0.0, l * 0.56, l * 0.06, 3.0, Mat::Metal);
                self.p.missiles(x, l * 0.42, 2, 6);
            }
            1 => {
                let q = Mask::chamfer(l * 0.15, l * 0.26, l * 0.33, l * 0.86, l * 0.04);
                let q = if s > 0.0 { Mask::from_fn(-q.x0 - q.w, q.y0, -q.x0, q.y0 + q.h, |i, j| q.get(-i, j)) } else { q };
                self.p.tank(&q, 2.0, Mat::Accent, 16);
                self.p.strut((-s * l * 0.14, l * 0.42), (-s * l * 0.35, l * 0.42), 4.0, 2.4);
                self.p.strut((-s * l * 0.14, l * 0.7), (-s * l * 0.35, l * 0.7), 4.0, 2.4);
                self.p.gunpod(x, l * 0.0, l * 0.5, l * 0.05, 3.2);
            }
            _ => {
                let w = self.lump(-s, &[(0.08, 0.44), (0.2, 0.52), (0.42, 0.74), (0.44, 0.88), (0.36, 0.9), (0.24, 0.8), (0.1, 0.84)], 2.0);
                let e = self.p.pal;
                let _ = (w, e);
                for q in [0.2, 0.27] {
                    self.p.missile((-s * l * q).round(), l * (0.52 + q * 0.4), l * 0.22, 3.4);
                }
                self.p.gunpod(x, l * 0.02, l * 0.5, l * 0.045, 3.2);
            }
        }
        let c = &Plating { gap: 2.6, plate: (12.0, 30.0), ..SCRAP };
        self.p.intake(-l * 0.1, l * 0.4, l * 0.09, l * 0.08, 2.9);
        let m = Mask::sym(&[(l * 0.045, l * 0.08), (l * 0.09, l * 0.13), (l * 0.105, l * 0.3), (l * 0.13, l * 0.42), (l * 0.125, l * 0.74), (l * 0.07, l * 0.9)]);
        self.p.armour(&m, 3.2, c);
        self.patches(&m, 3.2, 4);
        self.p.canopy(l * 0.16, l * 0.4, l * 0.125, 5.6);
        self.p.dome(-s * (l * 0.05).round(), l * 0.48, l * 0.022, Mat::Metal);
        if self.class == Class::Bombardier {
            self.p.turret(0.0, (l * 0.58).round(), l * 0.036, 0.3, 2);
            self.p.engine((s * l * r).round(), l * 0.86, l * 0.08, 1.2);
        }
        self.p.jets(-l * 0.07, l * 0.12, 3.2);
        self.p.engine(-(l * 0.07).round(), l * 0.965, l * 0.115, 1.4);
        self.p.engine((l * 0.075).round(), l * 0.99, l * 0.095, 1.4);
    }

    // ---------------------------------------------------------------- Cinabre

    fn white_bands(&mut self, m: &Mask, z: f32, at: f32, n: i32) {
        let w = self.p.s(11.0).max(2.0);
        let y = m.y0 as f32 + m.h as f32 * at;
        self.p.bands(m, z, y, w, n, 0.5, Mat::Mark);
    }

    fn cinabre(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        match self.layout {
            // Twin keels with a trench between them.
            0 => {
                let (w, f) = (self.p.v(0.1, 0.13), self.p.v(0.19, 0.26));
                let split = self.p.v(0.0, 0.05);
                let c = self.hull(&[(0.05, 0.1), (0.07, 0.3), (0.11, 0.45), (0.12, 0.66), (0.07, 0.8), (0.03, 0.88)], 1.4, &SLABS, 0.4);
                let m = self.pod(&[(0.025, 0.02), (w * 0.95, 0.02), (w, 0.05), (w, 0.36), (w + 0.02, 0.42), (w + 0.01, 0.56), (f, 0.68), (f + 0.02, 0.8), (f - 0.04, 0.88), (0.12 + split, 0.98), (0.07 + split, 1.0), (0.055 + split, 0.74), (0.045, 0.62), (0.05, 0.42), (0.035, 0.36)], 3.0, &SLABS);
                self.white_bands(&m, 3.0, 0.12, 2);
                self.white_bands(&m, 3.0, 0.5, 2);
                self.p.fringe(&m, 0.6, 0.6);
                self.arm(&m, 0.55, 0.05, 0.34, 5, sr, 2);
                self.arm(&m, 0.5, 0.42, 0.7, 3, br, 3);
                self.p.cannon(0.0, -l * 0.06, l * 0.13, l * 0.035, 3.4, Mat::Prime);
                self.p.slots(0, (l * 0.18) as i32, (l * 0.4) as i32, 7, self.p.pal.light);
                self.p.spike((l * f, l * 0.76), (l * (f + 0.1), l * 0.74), 4.0, 0.5);
                self.p.bridge(l * 0.5, l * 0.08, l * 0.17, 4.0);
                let _ = c;
                self.p.drives(l * (f - 0.05), l * 0.93, 3, l * 0.026, 1.0);
                self.p.drives(0.0, l * 0.93, 3, l * 0.026, 1.0);
            }
            // The whole ship built around its keel gun.
            1 => {
                let g = self.p.v(0.24, 0.38);
                let w = self.p.v(0.16, 0.22);
                let wing = self.pod(&[(0.06, g + 0.08), (w - 0.03, g + 0.04), (w, g - 0.04), (w + 0.045, g - 0.03), (w + 0.05, g + 0.16), (w + 0.01, g + 0.24), (0.14, 0.86), (0.05, 0.9)], 2.2, &SLABS);
                self.p.fringe(&wing, 0.6, 0.75);
                let m = self.hull(&[(0.035, g - 0.06), (0.06, g), (0.075, g + 0.14), (0.11, g + 0.24), (0.1, 0.78), (0.06, 0.9), (0.03, 0.95)], 3.4, &SLABS, 0.6);
                self.p.cannon(0.0, -l * 0.02, l * g, l * 0.045, 3.0, Mat::Prime);
                let bars = Mask::rect(-(l * 0.05) as i32, (l * g * 0.55) as i32, (l * 0.05) as i32, (l * g * 0.8) as i32);
                self.p.bands(&bars, 3.0, l * g * 0.55, self.p.s(7.0).max(2.0), 3, 0.0, Mat::Mark);
                self.p.missiles(l * (w + 0.02), l * (g + 0.06), 3, (3.0 * self.tier()) as i32 + 1);
                self.arm(&wing, 0.5, 0.45, 0.85, 3, br, 2);
                self.arm(&m, 0.62, 0.3, 0.85, 4, sr, 2);
                self.p.bridge(l * (g + 0.16), l * 0.085, l * 0.15, 4.4);
                for i in 0..4 {
                    self.p.spike((l * 0.1, l * (0.84 + i as f32 * 0.012)), (l * (0.17 + i as f32 * 0.012), l * (0.92 + i as f32 * 0.02)), 1.6, 0.4);
                }
                self.p.drives(l * 0.1, l * 0.93, 2, l * 0.03, 1.0);
                self.p.drives(0.0, l * 0.98, 3, l * 0.028, 1.0);
            }
            // Two prongs ahead of a heavy stern.
            2 => {
                let (o, w) = (self.p.v(0.06, 0.1), self.p.v(0.14, 0.2));
                let prong = self.pod(&[(o, 0.0), (o + 0.035, 0.03), (o + 0.05, 0.2), (o + 0.055, 0.46), (o - 0.02, 0.5), (o - 0.012, 0.2)], 2.4, &SLABS);
                self.white_bands(&prong, 2.4, 0.16, 2);
                let m = self.hull(&[(0.03, 0.26), (0.05, 0.34), (o + 0.03, 0.42), (w, 0.5), (w + 0.01, 0.66), (w - 0.03, 0.7), (w - 0.02, 0.84), (0.08, 0.94), (0.03, 0.96)], 3.2, &SLABS, 0.5);
                self.p.fringe(&m, 0.6, 0.8);
                self.p.spike((l * w, l * 0.6), (l * (w + 0.08), l * 0.57), 4.0, 0.8);
                self.arm(&prong, 0.5, 0.4, 0.85, 3, sr, 2);
                self.arm(&m, 0.62, 0.4, 0.85, 3, br, 2);
                self.p.cannon(0.0, l * 0.14, l * 0.34, l * 0.03, 2.8, Mat::Metal);
                self.p.bridge(l * 0.44, l * 0.09, l * 0.16, 4.2);
                self.p.drives(0.0, l * 0.99, 5, l * 0.034, 1.0);
            }
            // A slab: a gun platform, flat ahead, heavy batteries.
            3 => {
                let w = self.p.v(0.1, 0.14);
                let f = self.p.v(0.02, 0.07);
                let m = self.hull(&[(w * 0.8, 0.0), (w, 0.03), (w, 0.3), (w + 0.015, 0.34), (w + 0.015, 0.62), (w + f, 0.74), (w + f, 0.84), (w * 0.7, 0.96), (w * 0.4, 0.97)], 3.0, &SLABS, 0.8);
                self.p.fringe(&m, 0.8, 0.8);
                self.white_bands(&m, 3.0, 0.08, 3);
                self.p.spike((l * (w + f * 0.6), l * 0.7), (l * (w + f + 0.07), l * 0.84), 2.0, 0.6);
                self.p.spike((l * (w + f * 0.6), l * 0.73), (l * (w + f + 0.05), l * 0.87), 2.0, 0.6);
                self.arm(&m, 0.0, 0.26, 0.52, 3, br * 1.1, 3);
                self.arm(&m, 0.7, 0.24, 0.8, 5, sr, 2);
                self.p.cannon(l * w * 0.5, -l * 0.05, l * 0.14, l * 0.03, 3.4, Mat::Metal);
                self.p.bridge(l * 0.6, l * 0.1, l * 0.18, 4.0);
                self.p.drives(0.0, l * 0.995, 5, l * 0.036, 1.0);
            }
            // A blade: pointed ram, armour stepping out towards the stern.
            _ => {
                let w = self.p.v(0.18, 0.27);
                let m = self.hull(&[(0.004, 0.0), (0.025, 0.08), (0.04, 0.18), (0.065, 0.22), (0.07, 0.34), (0.095, 0.4), (0.09, 0.5), (0.13, 0.6), (0.12, 0.8), (0.06, 0.92)], 3.2, &SLABS, 0.5);
                let wing = self.pod(&[(0.08, 0.44), (0.13, 0.5), (w, 0.68), (w + 0.01, 0.76), (w - 0.05, 0.83), (0.15, 0.8), (0.1, 0.9), (0.05, 0.8)], 2.0, &SLABS);
                self.p.fringe(&wing, 0.4, 0.8);
                self.p.spike((l * w, l * 0.71), (l * (w + 0.07), l * 0.67), 5.0, 0.6);
                self.white_bands(&wing, 2.0, 0.42, 1);
                self.white_bands(&m, 3.2, 0.14, 2);
                self.arm(&wing, 0.45, 0.4, 0.8, 2, br, 2);
                self.arm(&m, 0.6, 0.3, 0.88, 5, sr, 2);
                self.p.bridge(l * 0.56, l * 0.09, l * 0.17, 4.4);
                self.p.drives(l * (w - 0.08), l * 0.89, 3, l * 0.028, 1.0);
                self.p.drives(0.0, l * 0.97, 3, l * 0.032, 1.0);
            }
        }
    }

    fn cinabre_carrier(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        if self.layout == 0 {
            // Two slabs, the runway between them.
            let (d, f) = (self.p.v(0.07, 0.082), self.p.v(0.27, 0.33));
            let w = d + self.p.v(0.08, 0.1);
            self.hull(&[(d + 0.03, 0.04), (d + 0.03, 0.7), (0.05, 0.86)], 0.6, &SLABS, 0.0);
            let m = self.pod(&[(d, 0.0), (w - 0.01, 0.0), (w, 0.03), (w, 0.38), (w + 0.02, 0.44), (w + 0.03, 0.58), (f, 0.7), (f + 0.01, 0.84), (f - 0.06, 0.91), (d + 0.08, 0.99), (d + 0.03, 1.0), (d + 0.01, 0.8), (d + 0.02, 0.6), (d, 0.55)], 3.0, &SLABS);
            self.white_bands(&m, 3.0, 0.07, 2);
            self.white_bands(&m, 3.0, 0.5, 2);
            self.p.fringe(&m, 0.6, 0.7);
            let deck = Mask::rect(-(l * d) as i32, (l * 0.02) as i32, (l * d) as i32, (l * 0.56) as i32);
            self.deck(&deck, 1.4, 2, false);
            let c = self.hull(&[(0.03, 0.54), (0.09, 0.6), (0.1, 0.74), (0.06, 0.84), (0.03, 0.92)], 4.0, &SLABS, 0.3);
            self.arm(&c, 0.0, 0.62, 0.8, 1, br, 3);
            self.p.bridge(l * 0.58, l * 0.075, l * 0.13, 5.0);
            self.arm(&m, 0.5, 0.05, 0.42, 5, sr, 2);
            self.arm(&m, 0.55, 0.5, 0.8, 3, br, 3);
            self.p.spike((l * f, l * 0.78), (l * (f + 0.09), l * 0.76), 5.0, 0.5);
            self.p.drives(l * (f - 0.06), l * 0.955, 3, l * 0.03, 1.0);
            self.p.drives(0.0, l * 0.95, 3, l * 0.03, 1.0);
        } else {
            // A broad wing with a bay on each side, the hull behind.
            let (r, w) = (self.p.v(0.27, 0.32), self.p.v(0.062, 0.072));
            let wing = self.pod(&[(0.05, 0.14), (r - 0.09, 0.1), (r - 0.05, 0.16), (r + 0.09, 0.18), (r + 0.12, 0.3), (r + 0.1, 0.62), (r + 0.02, 0.7), (r - 0.1, 0.72), (0.12, 0.8), (0.05, 0.8)], 2.0, &SLABS);
            let tip = self.pod(&[(r + 0.08, 0.02), (r + 0.11, 0.0), (r + 0.13, 0.16), (r + 0.16, 0.26), (r + 0.15, 0.56), (r + 0.11, 0.68), (r + 0.09, 0.4)], 3.0, &SLABS);
            self.white_bands(&tip, 3.0, 0.12, 2);
            self.p.fringe(&tip, 0.6, 0.6);
            let bay = Mask::rect((l * (r - w * 1.0)) as i32, (l * 0.13) as i32, (l * (r + w * 1.0)) as i32, (l * 0.6) as i32);
            self.deck(&bay, 2.5, 1, true);
            let m = self.hull(&[(0.03, 0.0), (0.05, 0.05), (0.06, 0.16), (0.1, 0.26), (0.11, 0.6), (0.09, 0.72), (0.12, 0.8), (0.12, 0.92), (0.09, 0.98), (0.04, 0.98)], 3.4, &SLABS, 0.4);
            self.white_bands(&m, 3.4, 0.3, 1);
            self.arm(&m, 0.0, 0.62, 0.8, 2, br, 3);
            self.arm(&m, 0.7, 0.3, 0.7, 3, sr, 2);
            self.arm(&wing, 0.2, 0.3, 0.8, 3, sr, 2);
            self.p.bridge(l * 0.34, l * 0.09, l * 0.17, 4.4);
            self.p.drives(l * (r - 0.02), l * 0.775, 4, l * 0.03, 1.0);
            self.p.drives(l * 0.05, l * 1.02, 2, l * 0.03, 1.0);
        }
    }

    // ---------------------------------------------------------------- Égide

    fn edging(&mut self, m: &Mask, z: f32, a: f32, b: f32) {
        let (y, h) = (m.y0 as f32, m.h as f32);
        let w = self.p.s(1.7).round().max(1.0) as i32;
        self.p.trim(m, z, self.p.s(4.0) as i32 + 1, w, y + h * a, y + h * b, Mat::Accent);
    }

    fn egide(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        match self.layout {
            // Chiselled frigate: split prow, side armour standing off, stub wings with drives.
            0 => {
                let (w, s) = (self.p.v(0.07, 0.095), self.p.v(0.17, 0.23));
                let prow = self.pod(&[(0.012, 0.03), (0.028, 0.0), (0.05, 0.08), (w, 0.24), (w, 0.36), (0.02, 0.36)], 2.6, &FACETS);
                self.edging(&prow, 2.6, 0.1, 0.7);
                let m = self.hull(&[(0.02, 0.2), (w * 0.8, 0.28), (w, 0.38), (w * 0.86, 0.5), (w, 0.62), (w * 1.1, 0.72), (w * 0.95, 0.88), (0.04, 0.95)], 3.0, &FACETS, 0.4);
                let blade = self.pod(&[(w + 0.025, 0.16), (w + 0.05, 0.22), (w + 0.055, 0.4), (w + 0.025, 0.46), (w + 0.015, 0.4)], 2.2, &FACETS);
                self.p.strut((l * w * 0.8, l * 0.26), (l * (w + 0.03), l * 0.26), 4.0, 1.0);
                self.p.strut((l * w * 0.8, l * 0.38), (l * (w + 0.03), l * 0.38), 4.0, 1.0);
                for (a, b) in [(0.42, 0.0), (0.7, self.p.v(-0.02, 0.05))] {
                    let wing = self.pod(&[(w * 0.8, a), (s * 0.8 + b, a + 0.05), (s + b, a + 0.08), (s + b, a + 0.13), (s * 0.7 + b, a + 0.15), (w * 0.8, a + 0.17)], 2.2, &FACETS);
                    self.edging(&wing, 2.2, 0.0, 0.5);
                    self.arm(&wing, 0.72, 0.6, 0.6, 1, br * 0.9, 2);
                }
                self.arm(&blade, 0.5, 0.35, 0.8, 2, sr * 0.8, 1);
                self.arm(&m, 0.62, 0.12, 0.8, 6, sr, 2);
                self.arm(&m, 0.0, 0.72, 0.9, 1, br, 2);
                self.p.cannon(0.0, l * 0.03, l * 0.27, l * 0.026, 3.2, Mat::Metal);
                self.p.bridge(l * 0.45, l * 0.07, l * 0.15, 4.0);
                self.p.drives(l * 0.055, l * 0.97, 2, l * 0.036, 1.0);
                self.p.engine(l * s * 0.8, l * 0.89, l * 0.03, 1.0);
            }
            // Hammer head: turrets on four wings, a slim waist.
            1 => {
                let (h, n) = (self.p.v(0.19, 0.27), self.p.v(0.045, 0.065));
                let head = self.pod(&[(0.02, 0.1), (h * 0.5, 0.06), (h, 0.12), (h + 0.02, 0.2), (h - 0.02, 0.26), (h * 0.5, 0.25), (0.03, 0.34)], 2.2, &FACETS);
                self.edging(&head, 2.2, 0.0, 0.7);
                let tail = self.pod(&[(0.03, 0.56), (h * 0.55, 0.62), (h * 0.95, 0.58), (h, 0.64), (h * 0.95, 0.82), (h * 0.6, 0.86), (0.04, 0.86)], 2.2, &FACETS);
                self.edging(&tail, 2.2, 0.0, 0.5);
                let m = self.hull(&[(0.02, 0.0), (0.045, 0.05), (0.07, 0.2), (n + 0.01, 0.32), (n, 0.5), (0.08, 0.6), (0.09, 0.8), (0.06, 0.94)], 3.2, &FACETS, 0.5);
                self.arm(&head, 0.78, 0.45, 0.45, 1, br, 2);
                self.arm(&head, 0.4, 0.4, 0.4, 1, sr, 2);
                self.arm(&tail, 0.8, 0.4, 0.4, 1, br, 2);
                self.arm(&m, 0.0, 0.32, 0.54, 2, br * 0.9, 2);
                self.p.missiles(l * h * 0.42, l * 0.72, 3, (3.0 * self.tier()) as i32 + 1);
                self.p.fringe(&m, 0.8, 0.5);
                self.p.bridge(l * 0.1, l * 0.07, l * 0.14, 4.2);
                self.p.drives(l * h * 0.6, l * 0.91, 2, l * 0.04, 1.0);
                self.p.drives(0.0, l * 0.985, 3, l * 0.034, 1.0);
            }
            // A long wedge with stepped sides: the destroyer of the line.
            2 => {
                let w = self.p.v(0.13, 0.18);
                let side = self.pod(&[(0.03, 0.26), (w * 0.75, 0.34), (w, 0.5), (w + 0.02, 0.62), (w + 0.02, 0.8), (w - 0.03, 0.88), (0.04, 0.88)], 2.0, &FACETS);
                self.edging(&side, 2.0, 0.05, 0.6);
                self.p.fringe(&side, 0.4, 0.5);
                let m = self.hull(&[(0.015, 0.0), (0.04, 0.05), (0.06, 0.2), (0.085, 0.36), (0.075, 0.5), (0.1, 0.64), (0.09, 0.84), (0.05, 0.94)], 3.2, &FACETS, 0.7);
                self.pod(&[(w - 0.02, 0.7), (w + 0.11, 0.86), (w + 0.1, 0.96), (w + 0.05, 0.95), (w - 0.02, 0.84)], 1.4, &FACETS);
                self.arm(&side, 0.6, 0.25, 0.85, 5, br * 0.85, 2);
                self.arm(&m, 0.0, 0.14, 0.38, 3, br, 2);
                self.p.missiles(l * 0.055, l * 0.72, 2, (4.0 * self.tier()) as i32 + 2);
                self.p.bridge(l * 0.5, l * 0.085, l * 0.17, 4.2);
                self.p.drives(l * w * 0.75, l * 0.94, 2, l * 0.038, 1.0);
                self.p.drives(0.0, l * 0.985, 2, l * 0.036, 1.0);
            }
            // Raider: forward blades like mandibles around the bridge.
            _ => {
                let r = self.p.v(0.16, 0.24);
                let b = self.pod(&[(0.05, 0.36), (r * 0.62, 0.24), (r * 0.7, 0.04), (r * 0.8, 0.0), (r, 0.22), (r + 0.02, 0.5), (r * 0.86, 0.68), (0.06, 0.76)], 2.2, &FACETS);
                self.edging(&b, 2.2, 0.0, 0.6);
                let m = self.hull(&[(0.025, 0.14), (0.06, 0.2), (0.08, 0.4), (0.07, 0.56), (0.1, 0.7), (0.1, 0.84), (0.05, 0.94)], 3.2, &FACETS, 0.4);
                self.pod(&[(0.08, 0.66), (r + 0.08, 0.84), (r + 0.09, 0.95), (r, 0.93), (0.08, 0.86)], 1.6, &FACETS);
                self.arm(&b, 0.55, 0.42, 0.85, 3, br, 2);
                self.arm(&m, 0.0, 0.55, 0.8, 2, br * 0.9, 2);
                self.arm(&m, 0.7, 0.2, 0.8, 4, sr, 2);
                self.p.spike((l * r * 0.6, l * 0.24), (l * r * 0.6, l * 0.08), 3.0, 2.0);
                self.p.fringe(&b, 0.4, 0.4);
                self.p.bridge(l * 0.24, l * 0.08, l * 0.15, 4.2);
                self.p.drives(l * 0.07, l * 0.965, 2, l * 0.042, 1.0);
                self.p.engine(l * r * 0.95, l * 0.95, l * 0.036, 1.0);
            }
        }
    }

    fn egide_carrier(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        if self.layout == 0 {
            // A split wedge: the deck runs out between two armoured prows.
            let d = self.p.v(0.068, 0.08);
            let w = d + self.p.v(0.07, 0.1);
            self.hull(&[(d + 0.02, 0.12), (w, 0.4), (w, 0.86), (0.05, 0.94)], 0.8, &FACETS, 0.0);
            let m = self.pod(&[(d + 0.01, 0.04), (d + 0.03, 0.0), (d + 0.06, 0.1), (w, 0.3), (w + 0.04, 0.46), (w + 0.03, 0.6), (w + 0.07, 0.72), (w + 0.06, 0.86), (w - 0.02, 0.93), (d, 0.93)], 3.0, &FACETS);
            self.edging(&m, 3.0, 0.02, 0.5);
            let deck = Mask::poly(&[(-l * d, l * 0.06), (l * d, l * 0.06), (l * d, l * 0.58), (-l * d, l * 0.58)]);
            self.deck(&deck, 1.4, 2, false);
            let c = self.hull(&[(0.04, 0.56), (d + 0.02, 0.6), (d + 0.02, 0.86), (0.04, 0.95)], 3.8, &FACETS, 0.3);
            let wing = self.pod(&[(w, 0.68), (w + 0.17, 0.8), (w + 0.18, 0.93), (w + 0.1, 0.92), (w, 0.88)], 1.6, &FACETS);
            self.edging(&wing, 1.6, 0.0, 0.6);
            self.arm(&wing, 0.75, 0.55, 0.55, 1, br, 2);
            self.arm(&m, 0.55, 0.14, 0.92, 7, br * 0.85, 2);
            self.arm(&c, 0.0, 0.66, 0.85, 1, br, 2);
            self.p.fringe(&m, 0.4, 0.6);
            self.p.bridge(l * 0.62, l * 0.08, l * 0.14, 4.8);
            self.p.turret(l * d * 0.8, l * 0.86, sr, 0.6, 2);
            self.p.drives(l * w, l * 0.985, 3, l * 0.034, 1.0);
            self.p.drives(0.0, l * 0.995, 3, l * 0.034, 1.0);
        } else {
            // A central blade, a flight pod hung on each side.
            let r = self.p.v(0.19, 0.24);
            let d = self.p.v(0.06, 0.07);
            self.p.strut((l * 0.05, l * 0.34), (l * r, l * 0.38), l * 0.045, 1.2);
            self.p.strut((l * 0.05, l * 0.6), (l * r, l * 0.62), l * 0.05, 1.2);
            let pod = self.pod(&[(r - d - 0.01, 0.2), (r - d + 0.01, 0.16), (r + d, 0.14), (r + d + 0.05, 0.26), (r + d + 0.055, 0.7), (r + d, 0.82), (r - d, 0.82), (r - d - 0.02, 0.74)], 2.4, &FACETS);
            self.edging(&pod, 2.4, 0.0, 0.5);
            let bay = Mask::rect((l * (r - d)) as i32, (l * 0.18) as i32, (l * (r + d)) as i32, (l * 0.66) as i32);
            self.deck(&bay, 2.8, 1, true);
            self.p.fringe(&pod, 0.6, 0.6);
            let m = self.hull(&[(0.012, 0.0), (0.04, 0.06), (0.06, 0.22), (0.09, 0.34), (0.08, 0.5), (0.1, 0.64), (0.1, 0.84), (0.05, 0.94)], 3.2, &FACETS, 0.6);
            self.arm(&m, 0.0, 0.16, 0.38, 3, br, 2);
            self.arm(&m, 0.7, 0.3, 0.86, 5, sr, 2);
            self.arm(&pod, 0.88, 0.2, 0.9, 5, sr, 2);
            self.p.bridge(l * 0.48, l * 0.09, l * 0.18, 4.4);
            self.p.drives(l * r, l * 0.88, 3, l * 0.034, 1.0);
            self.p.drives(0.0, l * 0.985, 3, l * 0.038, 1.0);
        }
    }

    // ---------------------------------------------------------------- Orfroi

    /// Bright inlays: a line inside the rim, lit slots down the spine.
    fn inlay(&mut self, m: &Mask, z: f32, a: f32, b: f32) {
        let (y, h) = (m.y0 as f32, m.h as f32);
        let w = self.p.s(3.0).round().max(2.0) as i32;
        self.p.trim(m, z, self.p.s(3.0) as i32 + 1, w, y + h * a, y + h * b, Mat::Accent);
    }

    /// Fine booms reaching out sideways.
    fn ribs(&mut self, y0: f32, y1: f32, n: i32, x: f32, out: f32) {
        let l = self.p.len;
        for i in 0..n {
            let t = i as f32 / (n - 1).max(1) as f32;
            let y = l * (y0 + (y1 - y0) * t);
            let o = out * self.p.minor.range(0.7, 1.1);
            self.p.spike((l * x, y), (l * (x + o), y - l * o * 0.16), self.p.s(2.4).max(1.4), 0.6);
        }
    }

    fn orfroi(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        match self.layout {
            // The needle and its outriggers.
            0 => {
                let (w, r) = (self.p.v(0.055, 0.075), self.p.v(0.12, 0.17));
                let y = self.p.v(0.52, 0.62);
                self.p.strut((0.0, l * (y + 0.06)), (l * r, l * (y + 0.05)), l * 0.022, 1.2);
                self.p.strut((0.0, l * (y + 0.1)), (l * r, l * (y + 0.09)), l * 0.016, 1.2);
                let o = self.pod(&[(r - 0.012, y - 0.04), (r + 0.01, y - 0.06), (r + 0.03, y), (r + 0.03, y + 0.1), (r + 0.012, y + 0.17), (r - 0.012, y + 0.12)], 2.0, &SCALES);
                self.inlay(&o, 2.0, 0.1, 0.8);
                self.p.spike((l * (r + 0.012), l * (y + 0.16)), (l * (r + 0.012), l * (y + 0.24)), 1.6, 1.0);
                let m = self.hull(&[(0.004, 0.0), (0.015, 0.06), (0.024, 0.16), (0.038, 0.18), (0.044, 0.3), (0.036, 0.33), (w, 0.38), (w * 1.05, 0.5), (w * 0.75, 0.54), (w * 1.1, 0.62), (w * 1.1, 0.72), (w * 0.7, 0.77), (w, 0.83), (w, 0.92), (0.03, 0.95)], 3.0, &SCALES, 0.2);
                self.inlay(&m, 3.0, 0.2, 0.5);
                self.inlay(&m, 3.0, 0.6, 0.92);
                self.ribs(0.36, 0.5, 4, w * 0.8, 0.045);
                self.ribs(0.8, 0.9, 3, w * 0.7, 0.05);
                self.arm(&m, 0.0, 0.24, 0.36, 2, sr * 1.1, 2);
                self.arm(&m, 0.0, 0.68, 0.74, 1, br * 0.8, 2);
                self.arm(&m, 0.72, 0.42, 0.9, 4, sr * 0.9, 1);
                self.p.bridge(l * 0.45, l * 0.055, l * 0.14, 4.0);
                self.p.drives(0.0, l * 0.985, 3, l * 0.03, 1.0);
                self.p.engine(l * w, l * 0.96, l * 0.028, 1.0);
            }
            // The mace: a head, a long shaft, broad shoulders behind.
            1 => {
                let (h, n, r) = (self.p.v(0.07, 0.1), self.p.v(0.035, 0.05), self.p.v(0.15, 0.21));
                let w = self.pod(&[(0.03, 0.72), (r * 0.7, 0.72), (r * 0.85, 0.62), (r, 0.6), (r + 0.02, 0.7), (r, 0.88), (r * 0.7, 0.94), (0.03, 0.92)], 2.2, &SCALES);
                self.inlay(&w, 2.2, 0.0, 0.8);
                let m = self.hull(&[(h * 0.5, 0.0), (h, 0.03), (h, 0.11), (h * 0.6, 0.15), (n, 0.18), (n, 0.44), (n * 1.5, 0.5), (n * 1.5, 0.62), (n * 1.9, 0.7), (n * 1.9, 0.88), (0.03, 0.95)], 3.0, &SCALES, 0.4);
                self.inlay(&m, 3.0, 0.0, 0.14);
                self.inlay(&m, 3.0, 0.5, 0.9);
                self.ribs(0.22, 0.44, 6, n * 0.8, 0.035);
                self.p.slots(0, (l * 0.2) as i32, (l * 0.42) as i32, 6, self.p.pal.accent);
                self.arm(&m, 0.5, 0.075, 0.075, 1, sr, 2);
                self.arm(&w, 0.75, 0.4, 0.7, 2, br * 0.85, 2);
                self.arm(&m, 0.0, 0.5, 0.58, 1, br, 2);
                self.p.missiles(l * r * 0.5, l * 0.82, 3, (2.5 * self.tier()) as i32 + 1);
                self.p.bridge(l * 0.66, l * 0.07, l * 0.15, 4.2);
                self.p.drives(l * r * 0.8, l * 0.975, 2, l * 0.032, 1.0);
                self.p.drives(0.0, l * 0.99, 3, l * 0.03, 1.0);
            }
            // The scorpion fly: ribs along a scaled body, a crescent of drives.
            _ => {
                let (w, r) = (self.p.v(0.08, 0.11), self.p.v(0.13, 0.18));
                let c = self.pod(&[(0.04, 0.68), (r * 0.8, 0.66), (r, 0.72), (r + 0.01, 0.84), (r - 0.04, 0.93), (r - 0.05, 0.84), (0.05, 0.86)], 2.0, &SCALES);
                self.inlay(&c, 2.0, 0.0, 0.9);
                let m = self.hull(&[(0.006, 0.0), (0.025, 0.05), (0.03, 0.14), (0.05, 0.18), (0.06, 0.26), (w * 0.8, 0.3), (w * 0.86, 0.42), (w * 0.7, 0.45), (w, 0.5), (w, 0.64), (w * 0.75, 0.68), (w * 0.9, 0.76), (0.05, 0.92)], 3.0, &SCALES, 0.0);
                self.inlay(&m, 3.0, 0.3, 0.7);
                for i in 0..5 {
                    let y = 0.24 + i as f32 * 0.09;
                    self.p.spike((l * 0.05, l * (y + 0.04)), (l * (r * 0.7 + 0.012 * i as f32), l * y), self.p.s(3.0).max(1.4), 0.6);
                    self.p.spike((l * (r * 0.7 + 0.012 * i as f32), l * y), (l * (r * 0.75 + 0.012 * i as f32), l * (y - 0.03)), self.p.s(2.4).max(1.4), 0.6);
                }
                self.arm(&m, 0.0, 0.3, 0.42, 2, br * 0.8, 2);
                self.arm(&m, 0.65, 0.5, 0.8, 3, sr, 2);
                self.arm(&c, 0.7, 0.35, 0.35, 1, sr, 2);
                self.p.dome(0.0, l * 0.78, l * 0.028, Mat::Glass);
                self.p.bridge(l * 0.5, l * 0.075, l * 0.15, 4.2);
                self.p.drives(0.0, l * 0.97, 3, l * 0.034, 1.0);
                self.p.engine(l * (r - 0.03), l * 0.955, l * 0.034, 1.0);
            }
        }
    }

    fn orfroi_carrier(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        if self.layout == 0 {
            // A shaft, and two bays folded along the stern half.
            let (d, x) = (self.p.v(0.055, 0.065), self.p.v(0.15, 0.175));
            self.p.strut((0.0, l * 0.42), (l * x, l * 0.42), l * 0.03, 1.2);
            self.p.strut((0.0, l * 0.7), (l * x, l * 0.7), l * 0.03, 1.2);
            let h = self.pod(&[(x - d - 0.01, 0.3), (x - 0.02, 0.24), (x + d, 0.22), (x + d + 0.03, 0.3), (x + d + 0.04, 0.78), (x + d, 0.86), (x - d, 0.84), (x - d - 0.015, 0.78)], 2.4, &SCALES);
            self.inlay(&h, 2.4, 0.0, 1.0);
            let bay = Mask::rect((l * (x - d)) as i32, (l * 0.28) as i32, (l * (x + d)) as i32, (l * 0.72) as i32);
            self.deck(&bay, 2.8, 1, true);
            self.p.spike((l * (x + d), l * 0.24), (l * (x + d), l * 0.1), 2.6, 1.0);
            let m = self.hull(&[(0.005, 0.0), (0.02, 0.05), (0.03, 0.14), (0.05, 0.18), (0.06, 0.32), (0.07, 0.4), (0.055, 0.46), (0.075, 0.54), (0.08, 0.74), (0.06, 0.8), (0.08, 0.86), (0.04, 0.95)], 3.2, &SCALES, 0.2);
            self.inlay(&m, 3.2, 0.12, 0.42);
            self.inlay(&m, 3.2, 0.55, 0.95);
            self.ribs(0.32, 0.76, 7, x + d + 0.02, 0.05);
            self.arm(&m, 0.0, 0.22, 0.4, 2, br, 2);
            self.arm(&h, 0.9, 0.15, 0.9, 5, sr, 2);
            self.p.bridge(l * 0.52, l * 0.075, l * 0.16, 4.4);
            self.p.drives(l * x, l * 0.905, 3, l * 0.03, 1.0);
            self.p.drives(0.0, l * 0.985, 3, l * 0.032, 1.0);
        } else {
            // A tuning fork: the runway between two blades.
            let d = self.p.v(0.068, 0.08);
            let b = self.pod(&[(d + 0.005, 0.1), (d + 0.02, 0.0), (d + 0.045, 0.08), (d + 0.06, 0.26), (d + 0.05, 0.3), (d + 0.08, 0.36), (d + 0.08, 0.56), (d + 0.13, 0.66), (d + 0.12, 0.84), (d + 0.03, 0.92), (d - 0.01, 0.9), (d, 0.5)], 3.0, &SCALES);
            self.inlay(&b, 3.0, 0.05, 0.95);
            self.p.fringe(&b, 0.6, 0.4);
            self.ribs(0.36, 0.56, 5, d + 0.07, 0.07);
            self.hull(&[(d + 0.02, 0.14), (d + 0.03, 0.6), (0.06, 0.9)], 0.8, &SCALES, 0.0);
            let deck = Mask::rect(-(l * d) as i32, (l * 0.1) as i32, (l * d) as i32, (l * 0.62) as i32);
            self.deck(&deck, 1.6, 2, false);
            let m = self.hull(&[(0.03, 0.58), (d + 0.01, 0.64), (d + 0.015, 0.82), (0.03, 0.96)], 3.8, &SCALES, 0.0);
            self.inlay(&m, 3.8, 0.0, 0.9);
            self.arm(&b, 0.55, 0.28, 0.9, 6, sr * 1.1, 2);
            self.arm(&b, 0.6, 0.74, 0.8, 1, br, 2);
            self.arm(&m, 0.0, 0.8, 0.8, 1, br * 0.8, 2);
            self.p.bridge(l * 0.64, l * 0.075, l * 0.14, 4.8);
            self.p.drives(l * (d + 0.07), l * 0.93, 3, l * 0.03, 1.0);
            self.p.drives(0.0, l * 0.995, 3, l * 0.032, 1.0);
        }
    }

    // ---------------------------------------------------------------- Halden

    fn halden(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        match self.layout {
            // The gun carriage: an outsized gun, two claws holding it.
            0 => {
                let (g, r) = (self.p.v(0.34, 0.46), self.p.v(0.15, 0.21));
                let claw = self.pod(&[(0.05, g + 0.12), (r * 0.6, g + 0.04), (r * 0.7, g - 0.1), (r, g - 0.13), (r + 0.03, g), (r + 0.03, 0.72), (r - 0.03, 0.84), (0.05, 0.9)], 2.0, &GIRDERS);
                self.p.fringe(&claw, 0.6, 0.8);
                self.p.cannon(0.0, 0.0, l * (g + 0.18), l * 0.06, 3.4, Mat::Second);
                self.p.strut((l * 0.05, l * (g * 0.5)), (l * 0.05, l * (g + 0.1)), 4.0, 1.0);
                let m = self.hull(&[(0.05, g + 0.04), (0.08, g + 0.1), (0.1, 0.66), (0.12, 0.72), (0.12, 0.9), (0.08, 0.94)], 3.0, &GIRDERS, 0.4);
                self.p.bands(&claw, 2.0, l * (g - 0.08), self.p.s(6.0).max(2.0), 2, 0.6, Mat::Accent);
                self.arm(&claw, 0.68, 0.2, 0.8, 4, br * 0.9, 2);
                self.arm(&m, 0.7, 0.4, 0.8, 2, sr, 2);
                self.p.bridge(l * (g + 0.22), l * 0.1, l * 0.17, 4.2);
                self.p.drives(l * 0.05, l * 0.985, 2, l * 0.05, 1.0);
                self.p.engine(l * r * 0.85, l * 0.88, l * 0.045, 1.0);
            }
            // The hauler: tanks held in a lattice.
            1 => {
                let (w, n) = (self.p.v(0.1, 0.14), self.p.major.int(3, 5));
                let (a, b) = (0.3, 0.8);
                for i in 0..n {
                    let h = (b - a) / n as f32;
                    let y = a + h * i as f32;
                    let m = Mask::chamfer(l * 0.045, l * (y + 0.006), l * w, l * (y + h - 0.006), l * 0.012);
                    let mat = if self.p.minor.chance(0.3) { Mat::Second } else { Mat::Prime };
                    self.p.tank(&m, 2.0, mat, self.p.s(10.0) as i32);
                    self.p.strut((0.0, l * y), (l * (w + 0.03), l * y), l * 0.012, 2.6);
                }
                self.p.strut((l * (w + 0.03), l * a), (l * (w + 0.03), l * b), l * 0.014, 2.4);
                let head = self.hull(&[(0.05, 0.06), (0.09, 0.1), (0.1, 0.2), (0.14, 0.23), (0.14, 0.3), (0.05, 0.32)], 3.0, &GIRDERS, 0.0);
                let m = self.hull(&[(0.035, 0.28), (0.045, 0.5), (0.04, 0.8)], 3.0, &GIRDERS, 0.5);
                let tail = self.hull(&[(0.06, 0.77), (w + 0.05, 0.79), (w + 0.06, 0.9), (w, 0.95), (0.06, 0.95)], 3.0, &GIRDERS, 0.0);
                self.p.bands(&tail, 3.0, l * 0.81, self.p.s(5.0).max(2.0), 2, 0.4, Mat::Accent);
                self.p.cannon(0.0, -l * 0.02, l * 0.1, l * 0.04, 3.4, Mat::Metal);
                self.arm(&head, 0.7, 0.84, 0.84, 1, br * 0.8, 2);
                self.arm(&m, 0.0, 0.2, 0.75, 3, sr * 1.1, 2);
                self.arm(&tail, 0.75, 0.5, 0.5, 1, br * 0.9, 2);
                self.p.bridge(l * 0.1, l * 0.08, l * 0.14, 4.2);
                self.p.drives(l * 0.075, l * 0.995, 3, l * 0.042, 1.0);
            }
            // Twin slabs, very long, a small bridge between them.
            _ => {
                let (o, w) = (self.p.v(0.045, 0.07), self.p.v(0.085, 0.11));
                let y = self.p.v(0.5, 0.62);
                let m = self.pod(&[(o, 0.03), (o + 0.02, 0.0), (o + w - 0.02, 0.02), (o + w, 0.06), (o + w, 0.94), (o + w - 0.02, 0.96), (o, 0.96)], 2.6, &GIRDERS);
                self.p.fringe(&m, 0.6, 0.6);
                self.p.bands(&m, 2.6, l * 0.05, self.p.s(7.0).max(2.0), 3, 0.5, Mat::Accent);
                for i in 0..4 {
                    let q = Mask::chamfer(l * (o + w * 0.26), l * (0.16 + i as f32 * 0.09), l * (o + w * 0.8), l * (0.235 + i as f32 * 0.09), 2.0);
                    self.p.tank(&q, 3.4, Mat::Second, self.p.s(8.0) as i32);
                }
                self.p.strut((0.0, l * (y - 0.12)), (l * o * 1.4, l * (y - 0.12)), l * 0.03, 1.4);
                let c = self.hull(&[(0.02, y - 0.08), (o + 0.02, y), (o + 0.02, y + 0.2), (0.03, y + 0.26)], 2.8, &GIRDERS, 0.0);
                self.arm(&m, 0.55, 0.6, 0.92, 3, br, 3);
                self.arm(&c, 0.0, 0.86, 0.86, 1, sr, 2);
                self.p.cannon(l * (o * 0.55), l * 0.12, l * (y + 0.02), l * 0.026, 1.8, Mat::Metal);
                self.p.bridge(l * y, l * 0.08, l * 0.15, 4.0);
                self.p.drives(l * (o + w * 0.5), l * 1.01, 2, l * 0.044, 1.0);
            }
        }
    }

    fn halden_carrier(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        let d = self.p.v(0.068, 0.08);
        if self.layout == 0 {
            // A floating yard: runway in a lattice, gantries across.
            let w = d + self.p.v(0.07, 0.09);
            let m = self.pod(&[(d + 0.005, 0.04), (w - 0.02, 0.02), (w, 0.06), (w, 0.3), (w + 0.02, 0.34), (w + 0.02, 0.62), (w + 0.07, 0.68), (w + 0.07, 0.86), (w + 0.03, 0.92), (d, 0.92)], 2.6, &GIRDERS);
            self.p.bands(&m, 2.6, l * 0.05, self.p.s(7.0), 3, 0.6, Mat::Accent);
            self.p.fringe(&m, 0.6, 0.9);
            self.hull(&[(d + 0.02, 0.06), (d + 0.02, 0.9)], 0.6, &GIRDERS, 0.0);
            let deck = Mask::rect(-(l * d) as i32, 0, (l * d) as i32, (l * 0.62) as i32);
            self.deck(&deck, 1.4, 2, false);
            for y in [0.2, 0.42] {
                self.p.strut((0.0, l * y), (l * (w - 0.01), l * y), l * 0.022, 3.6);
            }
            for i in 0..3 {
                let q = Mask::chamfer(l * (d + 0.02), l * (0.24 + i as f32 * 0.06), l * (w - 0.012), l * (0.29 + i as f32 * 0.06), 2.0);
                self.p.tank(&q, 3.2, Mat::Second, 6);
            }
            let c = self.hull(&[(0.05, 0.6), (d + 0.02, 0.64), (d + 0.02, 0.9), (0.05, 0.95)], 3.4, &GIRDERS, 0.0);
            self.arm(&c, 0.0, 0.72, 0.9, 1, br, 3);
            self.arm(&m, 0.75, 0.12, 0.6, 5, sr, 2);
            self.arm(&m, 0.7, 0.76, 0.92, 2, br, 2);
            self.p.bridge(l * 0.64, l * 0.09, l * 0.14, 4.4);
            self.p.drives(l * w, l * 0.975, 3, l * 0.044, 1.0);
            self.p.drives(0.0, l * 1.0, 3, l * 0.04, 1.0);
        } else {
            // A spine carrying flat cradles on both sides.
            let x = d + 0.075;
            for (i, y) in [0.2, 0.46].into_iter().enumerate() {
                let h = self.pod(&[(0.05, y), (x + d, y - 0.02), (x + d + 0.03, y + 0.01), (x + d + 0.03, y + 0.2), (x + d, y + 0.235), (0.05, y + 0.23)], 1.8, &GIRDERS);
                self.p.bands(&h, 1.8, l * (y - 0.02), self.p.s(5.0), 2 - i as i32, 0.0, Mat::Accent);
                let bay = Mask::rect((l * (x - d * 0.85)) as i32, (l * (y + 0.015)) as i32, (l * (x + d * 0.95)) as i32, (l * (y + 0.21)) as i32);
                self.deck(&bay, 2.2, 1, true);
                self.p.fringe(&h, 0.4, 0.8);
            }
            let m = self.hull(&[(0.05, 0.02), (0.08, 0.06), (0.08, 0.18), (0.06, 0.22), (0.06, 0.68), (0.13, 0.72), (0.18, 0.74), (0.18, 0.9), (0.1, 0.95)], 3.0, &GIRDERS, 0.3);
            self.p.cannon(l * 0.045, -l * 0.04, l * 0.1, l * 0.025, 3.4, Mat::Metal);
            self.arm(&m, 0.0, 0.26, 0.62, 3, br * 0.9, 2);
            self.arm(&m, 0.75, 0.82, 0.9, 1, br, 3);
            self.p.bridge(l * 0.76, l * 0.1, l * 0.15, 4.4);
            self.p.dome(0.0, l * 0.09, l * 0.03, Mat::Mark);
            self.p.drives(l * 0.1, l * 1.0, 3, l * 0.044, 1.0);
        }
    }

    // ---------------------------------------------------------------- Ferraille

    /// Loud sheets of the other colour, bolted anywhere.
    fn patches(&mut self, m: &Mask, z: f32, n: i32) {
        for _ in 0..n {
            let x = m.x0 as f32 + self.p.minor.f() * m.w as f32;
            let y = m.y0 as f32 + self.p.minor.f() * m.h as f32;
            let (a, b) = (scaled(self.p.len, self.p.minor.range(6.0, 16.0)), scaled(self.p.len, self.p.minor.range(8.0, 26.0)));
            let k = self.p.minor.range(-0.3, 0.3);
            let mat = self.p.minor.pick(&[Mat::Second, Mat::Second, Mat::Second, Mat::Metal, Mat::Prime, Mat::Accent]);
            let q = Mask::poly(&[(x - a, y - b + a * k), (x + a, y - b - a * k), (x + a + b * k, y + b), (x - a + b * k, y + b * 0.9)]);
            let q = Mask::from_fn(q.x0, q.y0, q.x0 + q.w - 1, q.y0 + q.h - 1, |i, j| q.get(i, j) && m.get(i, j) && m.get(i + 1, j) && m.get(i - 1, j));
            if q.area() > 12 {
                let lv = self.p.minor.range(-0.6, 0.4);
                self.p.block(&q, z + 0.3, mat, lv);
                let (i, j) = (q.x0 + 2, q.y0 + 2);
                for (i, j) in [(i, j), (q.x0 + q.w - 3, j), (i, q.y0 + q.h - 3), (q.x0 + q.w - 3, q.y0 + q.h - 3)] {
                    if q.get(i, j) {
                        self.p.put(i, j, z + 0.3, mat, -2.8);
                    }
                }
            }
        }
    }

    /// A free body anywhere, `s` its side.
    fn lump(&mut self, s: f32, pts: &[Pt], z: f32) -> Mask {
        let o: Vec<Pt> = self.p.outline(pts).into_iter().map(|q| (q.0 * s, q.1)).collect();
        let m = Mask::poly(&o);
        self.p.armour(&m, z, &SCRAP);
        // Some of them come from a ship of the other colour, whole.
        if self.p.major.chance(0.3) {
            self.p.repaint(&m, z);
        }
        let n = (m.area() as f32 / self.p.s(46.0).powi(2)) as i32 + 1;
        self.patches(&m, z, n);
        m
    }

    fn ferraille(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        let s = if self.p.major.chance(0.5) { 1.0 } else { -1.0 };
        if self.class.small() {
            return self.ferraille_small(s);
        }
        if self.class.carrier() {
            let d = 0.075;
            if self.layout == 0 {
                // A runway stolen from somewhere, a hull welded to one side.
                let deck = Mask::rect((-s * l * 0.1 - l * d) as i32, (l * 0.02) as i32, (-s * l * 0.1 + l * d) as i32, (l * 0.78) as i32);
                let frame = Mask::rect(deck.x0 - 20, deck.y0 + 12, deck.x0 + deck.w + 19, deck.y0 + deck.h + 20);
                self.p.greeble(&frame, 1.0);
                self.deck(&deck, 1.8, 2, false);
                let m = self.lump(s, &[(-0.03, 0.12), (0.03, 0.04), (0.12, 0.08), (0.17, 0.24), (0.15, 0.44), (0.22, 0.56), (0.2, 0.84), (0.1, 0.94), (-0.03, 0.92)], 3.0);
                let t = self.lump(-s, &[(0.02, 0.76), (0.2, 0.74), (0.24, 0.84), (0.16, 0.95), (0.0, 0.94)], 3.0);
                self.p.fringe(&m, 0.4, 0.8);
                self.arm(&m, 0.72, 0.2, 0.85, 5, br * 0.9, 2);
                self.arm(&t, 0.6, 0.5, 0.5, 1, br, 3);
                self.arm(&m, 0.3, 0.14, 0.4, 2, sr, 2);
                self.p.missiles(s * l * 0.1, l * 0.4, 4, 5);
                self.p.bridge_at(s * l * 0.08, l * 0.55, l * 0.09, l * 0.16, 4.4);
                self.p.drives(s * l * 0.08, l * 0.99, 3, l * 0.05, 1.0);
                self.p.drives(-s * l * 0.12, l * 0.99, 2, l * 0.04, 1.0);
            } else {
                // A great claw closed on its two bays.
                let m = self.lump(s, &[(0.02, 0.2), (0.1, 0.02), (0.24, 0.06), (0.32, 0.26), (0.3, 0.6), (0.2, 0.84), (0.02, 0.92)], 2.4);
                let t = self.lump(-s, &[(0.0, 0.3), (0.12, 0.2), (0.26, 0.28), (0.24, 0.72), (0.14, 0.88), (0.0, 0.9)], 2.4);
                for (x, a, b) in [(s * 0.17, 0.1, 0.52), (-s * 0.14, 0.27, 0.64)] {
                    let q = Mask::rect((l * (x - d)) as i32, (l * a) as i32, (l * (x + d)) as i32, (l * b) as i32);
                    self.deck(&q, 2.9, 1, false);
                }
                self.p.fringe(&m, 0.4, 0.7);
                self.p.bridge_at(s * l * 0.02, l * 0.52, l * 0.1, l * 0.17, 4.4);
                self.arm(&m, 0.85, 0.2, 0.8, 4, sr, 2);
                self.arm(&m, 0.5, 0.74, 0.86, 1, br, 3);
                self.arm(&t, 0.3, 0.75, 0.9, 1, br, 2);
                self.p.cannon(0.0, l * 0.06, l * 0.4, l * 0.035, 3.4, Mat::Metal);
                self.p.drives(s * l * 0.12, l * 0.96, 3, l * 0.05, 1.0);
                self.p.drives(-s * l * 0.08, l * 0.95, 2, l * 0.05, 1.0);
            }
            return;
        }
        match self.layout {
            // A slab hull, unrelated pods bolted to its sides.
            0 => {
                let w = self.p.v(0.09, 0.13);
                for (k, a) in [(s, 0.2), (-s, 0.42), (s, 0.6)] {
                    let y = a + self.p.major.range(-0.05, 0.05);
                    let o = self.p.major.range(0.06, 0.12);
                    let h = self.p.major.range(0.14, 0.26);
                    let m = self.lump(k, &[(w * 0.6, y + 0.02), (w + o * 0.7, y), (w + o, y + h * 0.3), (w + o * 0.9, y + h * 0.9), (w * 0.6, y + h)], 2.0);
                    self.arm(&m, if k > 0.0 { 0.66 } else { 0.34 }, 0.4, 0.4, 1, br * 0.9, 2);
                }
                let m = self.lump(1.0, &[(-w * 0.5, 0.05), (w * 0.2, 0.0), (w * 0.8, 0.06), (w, 0.3), (w * 0.9, 0.6), (w * 1.1, 0.86), (w * 0.5, 0.94), (-w * 0.8, 0.94), (-w, 0.7), (-w * 0.86, 0.4), (-w, 0.2)], 3.0);
                self.p.fringe(&m, 0.4, 0.8);
                self.arm(&m, 0.5, 0.12, 0.42, 3, br, 2);
                self.p.missiles(-s * l * w * 0.4, l * 0.76, 3, 3);
                self.p.bridge_at(s * l * w * 0.15, l * 0.5, l * 0.09, l * 0.16, 4.2);
                self.p.drives(s * l * 0.02, l * 1.0, 4, l * 0.045, 1.0);
            }
            // The hook: a curved arm around nothing.
            1 => {
                let r = self.p.v(0.24, 0.32);
                let m = self.lump(s, &[(-r * 0.3, 0.34), (-r * 0.1, 0.1), (r * 0.4, 0.0), (r * 0.95, 0.12), (r, 0.3), (r * 0.72, 0.36), (r * 0.6, 0.2), (r * 0.3, 0.18), (r * 0.16, 0.36), (r * 0.2, 0.52), (r * 0.6, 0.6), (r * 0.9, 0.7), (r * 0.8, 0.88), (r * 0.2, 0.94), (-r * 0.36, 0.84), (-r * 0.42, 0.56)], 2.6);
                self.p.fringe(&m, 0.4, 0.8);
                self.p.cannon(s * l * r * 0.86, l * 0.2, l * 0.74, l * 0.04, 2.2, Mat::Metal);
                self.arm(&m, 0.3, 0.4, 0.85, 3, br, 2);
                self.arm(&m, 0.75, 0.14, 0.14, 1, br, 3);
                self.p.tank(&Mask::chamfer(-s * l * r * 0.1 - l * 0.03, l * 0.2, -s * l * r * 0.1 + l * 0.03, l * 0.4, 3.0), 3.4, Mat::Accent, self.p.s(12.0) as i32);
                self.p.bridge_at(s * l * r * 0.14, l * 0.64, l * 0.09, l * 0.17, 4.2);
                self.p.drives(s * l * r * 0.1, l * 0.99, 4, l * 0.048, 1.0);
            }
            // Two halves of different ships.
            _ => {
                let (a, b) = (self.p.v(0.13, 0.19), self.p.v(0.1, 0.15));
                let m = self.lump(s, &[(0.0, 0.16), (0.03, 0.0), (a * 0.7, 0.03), (a, 0.2), (a * 0.9, 0.5), (a * 1.2, 0.64), (a * 1.1, 0.86), (a * 0.5, 0.95), (0.0, 0.93)], 2.8);
                self.p.strut((0.0, l * 0.44), (-s * l * b, l * 0.44), l * 0.04, 1.4);
                self.p.strut((0.0, l * 0.62), (-s * l * b, l * 0.6), l * 0.05, 1.4);
                let t = self.lump(-s, &[(0.04, 0.34), (b * 0.7, 0.24), (b, 0.34), (b * 1.15, 0.6), (b, 0.82), (0.05, 0.86)], 2.4);
                self.p.cannon(-s * l * b * 0.72, l * 0.02, l * 0.36, l * 0.045, 2.6, Mat::Metal);
                self.p.fringe(&m, 0.4, 0.8);
                self.arm(&m, 0.5, 0.12, 0.5, 3, br, 2);
                self.arm(&m, 0.7, 0.72, 0.85, 1, br, 3);
                self.arm(&t, 0.5, 0.4, 0.8, 2, sr * 1.1, 2);
                self.p.bridge_at(s * l * a * 0.35, l * 0.56, l * 0.085, l * 0.16, 4.2);
                self.p.drives(s * l * a * 0.45, l * 1.0, 3, l * 0.045, 1.0);
                self.p.engine(-s * l * b * 0.6, l * 0.9, l * 0.055, 1.0);
            }
        }
    }
}
