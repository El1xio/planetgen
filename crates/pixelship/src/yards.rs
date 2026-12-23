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

pub(crate) struct Ship {
    pub(crate) p: Paint,
    pub(crate) class: Class,
    pub(crate) layout: u32,
    pub(crate) spec: Spec,
    /// Where the number goes, once the ship is mirrored.
    pub(crate) number_at: Option<(f32, f32)>,
    /// How its large bodies are painted.
    pub(crate) scheme: i32,
    pub(crate) ramps: Vec<crate::hangars::Ramp>,
}

pub fn draw(s: &Spec, len: f32) -> Sprite {
    let key = |k: u64| (s.seed as u64) ^ (s.yard as u64 + 1) << 40 ^ (s.class as u64 + 1) << 48 ^ k << 56;
    let wobble = if s.variant == 0 { 0.0 } else { 1.0 };
    if s.class.carrier() && s.rules > 4 {
        return crate::carriers::draw(s, len, key(0), key(s.variant as u64 + 1));
    }
    let (major, minor, pal) = (key(0), key(s.variant as u64 + 1), palette(s.yard, s.livery));
    let giant = s.class.carrier() && s.rules > 3;
    let p = if giant {
        let half = if s.class == Class::Porteur { 1640 } else { 1330 };
        Paint::sized(len, 1500.0, [half, 170, len as i32 + 420], major, minor, wobble, pal)
    } else {
        Paint::new(len, major, minor, wobble, pal)
    };
    let mut b = Ship { p, class: s.class, layout: s.layout(), spec: *s, number_at: None, scheme: 0, ramps: Vec::new() };
    b.p.camo = matches!(s.yard, Yard::Egide | Yard::Halden);
    b.scheme = b.p.major.int(0, 3);
    match s.yard {
        Yard::Egide => (b.p.cap, b.p.domes) = (Mat::Metal, false),
        _ => {}
    }
    match (s.yard, s.class) {
        _ if giant => b.carrier4(),
        (_, c) if c.carrier() => b.carrier3(),
        (Yard::Cinabre, c) if c.small() => b.cinabre_small(),
        (Yard::Cinabre, _) => b.cinabre(),
        (Yard::Egide, c) if c.small() => b.egide_small(),
        (Yard::Egide, _) => b.egide(),
        (Yard::Orfroi, c) if c.small() => b.orfroi_small(),
        (Yard::Orfroi, _) => b.orfroi(),
        (Yard::Halden, c) if c.small() => b.halden_small(),
        (Yard::Halden, _) => b.halden(),
        _ => b.ferraille(),
    }
    if !s.class.small() && !s.class.carrier() && s.yard != Yard::Ferraille {
        b.extras();
    }
    if s.yard != Yard::Ferraille {
        b.p.mirror();
    }
    if giant {
        b.crew4();
    } else if s.class.carrier() {
        b.parked3();
    }
    b.lamps();
    if let Some((x, y)) = b.number_at {
        let n = 10 + s.seed.wrapping_mul(37) % 89;
        for side in [-1.0f32, 1.0] {
            // Centred on its place, upright on both sides.
            b.p.number((x * side) as i32 - 3, y as i32, n, 1, Mat::Mark);
        }
    }
    b.p.finish()
}

impl Ship {
    /// A sheet and the manners of a yard, to paint a part of something larger.
    pub(crate) fn workshop(p: Paint, spec: &Spec) -> Ship {
        let mut b = Ship { p, class: spec.class, layout: 0, spec: *spec, number_at: None, scheme: 3, ramps: Vec::new() };
        if spec.yard == Yard::Egide {
            (b.p.cap, b.p.domes) = (Mat::Metal, false);
        }
        b
    }

    /// 0 for the smallest warships, 1 around the cruiser, more for capital ships.
    pub(crate) fn tier(&self) -> f32 {
        self.p.grain / 290.0
    }

    /// Radius of the light and the heavy turrets.
    pub(crate) fn guns(&self) -> (f32, f32) {
        let t = self.tier();
        ((2.4 + 1.5 * t).min(8.5), (3.2 + 4.2 * t).min(21.0))
    }

    /// A body on the axis.
    pub(crate) fn hull(&mut self, pts: &[Pt], z: f32, c: &Plating, notch: f32) -> Mask {
        let o = self.p.outline(pts);
        let o = self.p.notched(&o, notch);
        let m = Mask::sym(&o);
        self.p.armour(&m, z, c);
        self.livery(&m, z);
        m
    }

    /// Large fields of colour, the same way on all the bodies of a ship.
    pub(crate) fn livery(&mut self, m: &Mask, z: f32) {
        if self.spec.yard == Yard::Ferraille || self.class.small() || m.h < 120 {
            return;
        }
        let (y, h) = (m.y0 as f32, m.h as f32);
        let w = self.p.s(7.0);
        let accent = if self.spec.yard == Yard::Cinabre { Mat::Mark } else { Mat::Accent };
        match self.scheme {
            // A dark bow behind a band.
            0 => {
                self.p.bands(m, z, y - h, h * 1.2, 1, 0.5, Mat::Second);
                self.p.bands(m, z, y + h * 0.215, w, 1, 0.5, accent);
            }
            // A dark stern.
            1 => {
                self.p.bands(m, z, y + h * 0.74, h, 1, -0.5, Mat::Second);
                self.p.bands(m, z, y + h * 0.7, w, 1, -0.5, accent);
            }
            // Chevrons amidships.
            2 => {
                self.p.bands(m, z, y + h * 0.42, w * 3.0, 1, 0.7, Mat::Second);
                self.p.bands(m, z, y + h * 0.42 + w * 4.2, w, 2, 0.7, accent);
            }
            _ => {}
        }
    }

    /// A body beside the axis, its twin comes with the mirror. Closed outline.
    pub(crate) fn pod(&mut self, pts: &[Pt], z: f32, c: &Plating) -> Mask {
        let o = self.p.outline(pts);
        let m = Mask::poly(&o);
        self.p.armour(&m, z, c);
        self.livery(&m, z);
        m
    }

    /// Turrets on a body, `u` across it (0 to 1), from `y0` to `y1` along it, where they fit.
    pub(crate) fn arm(&mut self, m: &Mask, u: f32, y0: f32, y1: f32, n: i32, r: f32, barrels: i32) {
        let d = m.depth();
        let axis = m.x0 < 0 && m.x0 + m.w > 1 && m.get(0, m.y0 + m.h / 2);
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

    pub(crate) fn plating(&self) -> &'static Plating {
        match self.spec.yard {
            Yard::Cinabre => &SLABS,
            Yard::Egide => &FACETS,
            Yard::Orfroi => &SCALES,
            Yard::Halden => &GIRDERS,
            _ => &SCRAP,
        }
    }

    /// One or two modules picked for this ship among those of its yard.
    pub(crate) fn extras(&mut self) {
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

    // ---------------------------------------------------------------- small ships

    /// Navigation lamps: red to port, green to starboard, at the outermost points of a small
    /// ship or on the bows of a carrier.
    pub(crate) fn lamps(&mut self) {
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

    // ---------------------------------------------------------------- Cinabre

    pub(crate) fn white_bands(&mut self, m: &Mask, z: f32, at: f32, n: i32) {
        let w = self.p.s(11.0).max(2.0);
        let y = m.y0 as f32 + m.h as f32 * at;
        self.p.bands(m, z, y, w, n, 0.5, Mat::Mark);
    }

    pub(crate) fn cinabre(&mut self) {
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
                self.p.cannon(0.0, -l * 0.06, l * 0.13, l * 0.035, 5.2, Mat::Prime);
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
                self.p.cannon(l * w * 0.5, -l * 0.05, l * 0.14, l * 0.03, 5.2, Mat::Metal);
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

    // ---------------------------------------------------------------- Égide

    pub(crate) fn edging(&mut self, m: &Mask, z: f32, a: f32, b: f32) {
        let (y, h) = (m.y0 as f32, m.h as f32);
        let w = self.p.s(1.7).round().max(1.0) as i32;
        self.p.trim(m, z, self.p.s(4.0) as i32 + 1, w, y + h * a, y + h * b, Mat::Accent);
    }

    pub(crate) fn egide(&mut self) {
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
                self.p.cannon(0.0, l * 0.03, l * 0.27, l * 0.026, 5.2, Mat::Metal);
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

    // ---------------------------------------------------------------- Orfroi

    /// Bright inlays: a line inside the rim, lit slots down the spine.
    pub(crate) fn inlay(&mut self, m: &Mask, z: f32, a: f32, b: f32) {
        let (y, h) = (m.y0 as f32, m.h as f32);
        let w = self.p.s(3.0).round().max(2.0) as i32;
        self.p.trim(m, z, self.p.s(3.0) as i32 + 1, w, y + h * a, y + h * b, Mat::Accent);
    }

    /// Fine booms reaching out sideways.
    pub(crate) fn ribs(&mut self, y0: f32, y1: f32, n: i32, x: f32, out: f32) {
        let l = self.p.len;
        for i in 0..n {
            let t = i as f32 / (n - 1).max(1) as f32;
            let y = l * (y0 + (y1 - y0) * t);
            let o = out * self.p.minor.range(0.7, 1.1);
            self.p.spike((l * x, y), (l * (x + o), y - l * o * 0.16), self.p.s(2.4).max(1.4), 0.6);
        }
    }

    pub(crate) fn orfroi(&mut self) {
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

    // ---------------------------------------------------------------- Halden

    pub(crate) fn halden(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        match self.layout {
            // The gun carriage: an outsized gun, two claws holding it.
            0 => {
                let (g, r) = (self.p.v(0.34, 0.46), self.p.v(0.15, 0.21));
                let claw = self.pod(&[(0.05, g + 0.12), (r * 0.6, g + 0.04), (r * 0.7, g - 0.1), (r, g - 0.13), (r + 0.03, g), (r + 0.03, 0.72), (r - 0.03, 0.84), (0.05, 0.9)], 2.0, &GIRDERS);
                self.p.fringe(&claw, 0.6, 0.8);
                self.p.cannon(0.0, 0.0, l * (g + 0.18), l * 0.06, 5.2, Mat::Second);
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

    // ---------------------------------------------------------------- Ferraille

    /// Loud sheets of the other colour, bolted anywhere.
    pub(crate) fn patches(&mut self, m: &Mask, z: f32, n: i32) {
        for _ in 0..n {
            let x = m.x0 as f32 + self.p.minor.f() * m.w as f32;
            let y = m.y0 as f32 + self.p.minor.f() * m.h as f32;
            let (a, b) = (scaled(self.p.grain, self.p.minor.range(6.0, 16.0)), scaled(self.p.grain, self.p.minor.range(8.0, 26.0)));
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
    pub(crate) fn lump(&mut self, s: f32, pts: &[Pt], z: f32) -> Mask {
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

    pub(crate) fn ferraille(&mut self) {
        let l = self.p.len;
        let (sr, br) = self.guns();
        let s = if self.p.major.chance(0.5) { 1.0 } else { -1.0 };
        if self.class.small() {
            return self.ferraille_small(s);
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
