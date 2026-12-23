//! What a carrier is made of: ramps that go down into the hull, the gates and tunnels at their
//! end, and the great halls behind where the squadrons are kept.

use crate::mask::Mask;
use crate::paint::{Frame, Mat, Paint, Rgb};
use crate::rng::{hash, noise};

/// A ramp, along its frame: a pad open on space, a slope, then the gate and the tunnel.
#[derive(Clone, Copy)]
pub(crate) struct Ramp {
    pub f: Frame,
    pub half: f32,
    pub len: f32,
    /// Length of the hall behind.
    pub hall: f32,
}

impl Ramp {
    /// End of the pad, then of the slope, where the gate stands.
    pub fn pad(&self) -> f32 {
        self.len * 0.5
    }

    pub fn gate(&self) -> f32 {
        self.len * 0.72
    }

    pub fn mask(&self, side: f32, from: f32, to: f32) -> Mask {
        let q: Vec<_> = [(-side, from), (side, from), (side, to), (-side, to)].iter().map(|p| self.f.world(p.0, p.1)).collect();
        Mask::poly(&q)
    }

    /// Along the hall, the first bay without a skylight where a number can be read, clear of
    /// what covers the hall within `core` of the axis.
    pub fn quiet(&self, seed: u32, core: f32) -> Option<f32> {
        let k = seed ^ (self.f.y as u32) << 3;
        let at = |n: i32| self.len - 8.0 + (n as f32 + 0.57) * BAY;
        (1..(self.hall / BAY) as i32).find(|n| hash(*n, 11, k) >= 0.62 && (self.f.ang == 0.0 || self.f.world(0.0, at(*n)).0.abs() > core + 80.0)).map(at)
    }

    pub fn twin(&self) -> Ramp {
        Ramp { f: Frame { x: -self.f.x, y: self.f.y, ang: -self.f.ang }, ..*self }
    }
}

/// Between two ribs of a hall.
const BAY: f32 = 62.0;
const WARM: Rgb = [255, 222, 164];

fn times(c: Rgb, k: f32) -> Rgb {
    c.map(|v| (v as f32 * k).clamp(0.0, 255.0) as u8)
}

impl Paint {
    pub(crate) fn ramp(&mut self, r: &Ramp) {
        let m = r.mask(r.half, 0.0, r.len);
        let k = self.seed;
        let z = 1.6;
        m.each(|x, y| self.clear(x, y));
        let d = m.depth();
        let strip = self.pal.strip;
        let lip = 5;
        let wide = r.half - lip as f32;
        let (pad, gate) = (r.pad(), r.gate());
        let deep = r.len - gate;
        // The tunnel, in sections that shrink as they go away.
        let gates = [0.0, 0.3, 0.55, 0.77].map(|q| gate + deep * q);
        let section = |b: f32| gates.iter().filter(|g| b >= **g).count();
        let room = |b: f32| {
            if b < pad {
                wide
            } else if b < gate {
                wide * (1.0 - 0.1 * (b - pad) / (gate - pad))
            } else {
                let n = section(b) as f32;
                wide * (0.9 - 0.1 * (n - 1.0) - 0.05 * (b - gates[section(b) - 1]) / (deep * 0.25))
            }
        };
        // Edges of the slope's steps, bowed towards the gate.
        let bow = 34.0;
        let steps = [0.02, 0.36, 0.7].map(|q| pad + (gate - pad) * q);
        m.each(|x, y| {
            let (a, b) = r.f.local(x as f32, y as f32);
            let side = a.abs();
            let e = d.get(x, y);
            let w = room(b);
            let mut mat = Mat::Deck;
            let mut low = 1.4;
            let mut raw: Option<Rgb> = None;
            let mut v;
            let mut add: Vec<(Rgb, f32)> = Vec::new();
            if b < 15.0 {
                // The sill, striped, a line of lamps along it.
                let dark = ((a + b + 900.0) / 13.0) as i32 % 2 == 0;
                mat = if dark { Mat::Mech } else { Mat::Accent };
                low = 0.3;
                v = if e == 1 || (13.0..14.5).contains(&b) { -4.8 } else if dark { -2.6 } else { 0.6 };
            } else if e <= lip {
                low = 0.0;
                mat = Mat::Metal;
                v = [0.0, -4.8, 1.6, 0.4, -0.8, -4.2][e as usize];
            } else if side > w {
                // Side walls: they grow as the floor goes down.
                let out = (side - w) / (wide - w).max(1.0);
                mat = Mat::Mech;
                let n = if b > gate { section(b) as f32 } else { 0.0 };
                v = 0.0 + out * 1.6 - n * 0.55;
                // Lamps along the wall, one row under the coaming.
                let lamp = (b.rem_euclid(48.0) - 27.0).hypot((side - w) - (wide - w) * 0.55);
                if wide - w > 12.0 && lamp < 2.4 {
                    raw = Some(times(WARM, 1.0));
                } else if wide - w > 12.0 && lamp < 34.0 {
                    add.push((WARM, 0.7 * (1.0 - lamp / 34.0).powi(2)));
                }
                if b > r.len - 24.0 {
                    v -= 3.0 * (b - r.len + 24.0) / 24.0;
                }
                if b.rem_euclid(24.0) < 2.0 {
                    v -= 2.4;
                } else if b.rem_euclid(24.0) < 4.0 {
                    v += 0.9;
                }
                if side - w < 1.5 {
                    v = -4.6;
                }
                low = 1.4 - out;
            } else if b < gate {
                let n = steps.iter().filter(|s| b > **s + bow * (1.0 - (a / wide).powi(2)).max(0.0).sqrt()).count();
                low += n as f32 * 1.1;
                v = 0.2 - 0.75 * n as f32 + (noise(a, b, 26.0, k) - 0.5) * 1.0 + (noise(a, b, 3.0, k + 3) - 0.5) * 0.6;
                // Tyres and blasts have blackened the way in.
                v -= (1.0 - (side / 46.0).min(1.0)) * noise(a, b * 0.07, 6.0, k + 4) * 1.6;
                // Plates and their tie-downs.
                let (pa, pb) = ((a + 1000.0).rem_euclid(44.0), b.rem_euclid(58.0));
                if pa < 1.0 || pb < 1.0 {
                    v -= 1.7;
                } else if pa < 2.0 || pb < 2.0 {
                    v += 0.5;
                } else if (pa - 22.0).abs() < 1.6 && (pb - 29.0).abs() < 1.6 {
                    v -= 2.6;
                } else if hash(((a + 1000.0) / 44.0) as i32, (b / 58.0) as i32, k) > 0.86 {
                    v -= 0.6;
                }
                if b > pad {
                    // Grip bars across the slope.
                    if b.rem_euclid(9.0) < 1.0 {
                        v -= 0.9;
                    }
                }
                for s in steps {
                    let past = b - (s + bow * (1.0 - (a / wide).powi(2)).max(0.0).sqrt());
                    if past > 0.0 {
                        v -= 2.4 * (1.0 - past / 26.0).max(0.0);
                    } else if past > -4.0 && (a + 1000.0).rem_euclid(40.0) > 4.0 {
                        raw = Some(if past > -2.6 { strip.map(|c| (c as f32 * 0.6 + 102.0) as u8) } else { strip });
                    } else if past > -46.0 {
                        add.push((strip, 0.8 * (1.0 + past / 46.0).powi(2)));
                    }
                }
                // Lines: the runway's sides, a broken middle, arrows that say which way is in.
                let paint = if side > wide - 26.0 && side < wide - 22.0 {
                    0.55
                } else if side < 2.0 && b < pad - 90.0 && b.rem_euclid(34.0) < 20.0 {
                    0.5
                } else {
                    [pad - 78.0, pad - 48.0, pad - 18.0].iter().map(|q| if side < 56.0 && (0.0..11.0).contains(&(b - q + side * 0.55)) { 0.75 } else { 0.0 }).fold(0.0, f32::max)
                };
                // The ring where a craft stands before it leaves.
                let ring = (a.hypot(b - pad * 0.46) - 96.0).abs();
                let paint = if ring < 1.6 { 0.45 } else { paint };
                if paint > 0.0 && raw.is_none() && noise(a, b, 4.0, k + 8) > 0.2 {
                    raw = Some(times(strip, paint));
                }
                // The light of the hangar reaches out to the slope.
                let from = (gate - b) / 150.0;
                if from < 1.0 {
                    add.push((WARM, 0.75 * (1.0 - from).powi(2)));
                }
                let lamp = (b.rem_euclid(30.0) - 15.0).hypot(w - 9.0 - side);
                if lamp < 2.0 {
                    raw = Some([255, 250, 226]);
                } else if lamp < 17.0 {
                    add.push((strip, 0.55 * (1.0 - lamp / 17.0).powi(2)));
                }
            } else {
                let n = section(b);
                let g = gates[n - 1];
                let thick = if n == 1 { 26.0 } else { 12.0 - n as f32 };
                low += 3.0 + n as f32;
                if b - g < thick {
                    // The gate itself, then the frames of the tunnel.
                    low = if n == 1 { -0.8 } else { 1.0 };
                    let dark = ((a + b + 900.0) / 13.0) as i32 % 2 == 0;
                    mat = if n > 1 { Mat::Metal } else if dark { Mat::Mech } else { Mat::Accent };
                    let edge = b - g < 1.5 || b - g > thick - 1.5;
                    v = if edge { -4.8 } else if n > 1 { 0.6 - n as f32 * 0.7 } else if dark { -2.4 } else { 0.8 };
                    if n == 1 && !edge && (b - g - 13.0).abs() < 3.0 {
                        let green = a.abs() < 200.0 && (a + 1000.0).rem_euclid(28.0) < 14.0;
                        raw = Some(if green { [150, 255, 170] } else { [22, 30, 28] });
                    } else if n > 1 && (a + 1000.0).rem_euclid(18.0) < 5.0 && !edge {
                        raw = Some(times(WARM, 1.1 - 0.2 * n as f32));
                    }
                } else {
                    // The floor, lit from the ceiling of each section, darker every time.
                    let q = (b - g) / (deep * 0.25);
                    v = -0.3 - 0.55 * (n as f32 - 1.0) - 1.3 * q + (noise(a, b, 9.0, k) - 0.5) * 0.6;
                    if (a / w * 4.0 + 100.0).fract() < 0.04 || b.rem_euclid(16.0) < 1.0 {
                        v -= 1.0;
                    }
                    if side < 2.0 && b.rem_euclid(12.0) < 7.0 {
                        raw = Some(times(strip, 0.7 - 0.12 * n as f32));
                    }
                    let lamp = (b.rem_euclid(16.0) - 8.0).hypot(w - 8.0 - side);
                    if lamp < 2.2 {
                        raw = Some(times(WARM, 1.1 - 0.1 * n as f32));
                    } else {
                        add.push((WARM, 1.0 * (1.0 - q * 0.8).max(0.0) * (1.0 - 0.15 * n as f32) + 0.5 * (1.0 - lamp / 22.0).max(0.0).powi(2)));
                    }
                    // The roof of the hall above throws its shadow on the last steps.
                    if b > r.len - 30.0 {
                        let s = (b - r.len + 30.0) / 30.0;
                        v -= 3.0 * s;
                        add.iter_mut().for_each(|a| a.1 *= 1.0 - s);
                    }
                }
            }
            self.lay(x, y, z, mat, v, low, raw);
            for (c, p) in add {
                self.shine_at(x, y, c, p);
            }
        });
    }

    /// The roof of a hall: a ribbed vault with skylights, warm light inside.
    pub(crate) fn hall(&mut self, r: &Ramp, half: f32, z: f32) {
        let (b0, b1) = (r.len - 8.0, r.len + r.hall);
        let m = r.mask(half, b0, b1);
        let d = m.depth();
        let k = self.seed ^ (r.f.y as u32) << 3;
        let bay = BAY;
        let strip = self.pal.strip;
        let mut glows: Vec<(f32, f32)> = Vec::new();
        m.each(|x, y| {
            let (a, b) = r.f.local(x as f32, y as f32);
            let u = a / half;
            let q = b - b0;
            let n = (q / bay) as i32;
            let t = q.rem_euclid(bay);
            let e = d.get(x, y);
            let mut mat = if n % 4 == 3 { Mat::Second } else { Mat::Prime };
            let mut raw = None;
            // Round across; the front edge catches the light.
            let mut v = 1.5 - 2.9 * u * u + (noise(a, b, 14.0, k) - 0.5) * 0.9 + (noise(a * 0.4, b, 2.6, k + 1) - 0.5) * 0.5;
            if q < 20.0 {
                // The brow over the gate.
                mat = Mat::Metal;
                v = if q < 2.0 || q > 18.0 { -4.8 } else { 1.8 - 0.16 * q };
                if (6.0..10.0).contains(&q) && (a + 1000.0).rem_euclid(22.0) < 14.0 && u.abs() < 0.92 {
                    raw = Some(strip.map(|c| (c as f32 * 0.6 + 102.0) as u8));
                }
            } else if t < 9.0 {
                // Ribs.
                mat = Mat::Metal;
                v += [-4.0, 1.4, 0.8, 0.4, 0.0, -0.4, -1.0, -4.0, -2.0][t as usize];
            } else {
                for s in [0.36, 0.7] {
                    let g = (u.abs() - s) * half;
                    if (0.0..1.0).contains(&g) {
                        v -= 2.0;
                    } else if (1.0..2.0).contains(&g) {
                        v += 0.6;
                    }
                }
                let kind = hash(n, 11, k);
                if u.abs() < 0.2 && kind < 0.62 && (15.0..56.0).contains(&t) {
                    // A skylight.
                    let rim = u.abs() * half > 0.2 * half - 2.5 || !(17.0..54.0).contains(&t);
                    let bar = (a + 1000.0).rem_euclid(10.0) < 1.4 || (t - 35.0).abs() < 1.0;
                    if rim || bar {
                        (mat, v) = (Mat::Mech, if rim { -4.0 } else { -2.6 });
                    } else {
                        let f = 0.62 + 0.3 * hash((a / 10.0).floor() as i32, n * 2 + (t > 35.0) as i32, k + 2);
                        raw = Some(times(WARM, f));
                    }
                } else if (0.42..0.64).contains(&u.abs()) && hash(n, 12 + (a > 0.0) as i32, k) < 0.4 && (18.0..52.0).contains(&t) {
                    // Louvres.
                    (mat, v) = (Mat::Mech, if t as i32 % 5 < 2 { 0.6 } else { -4.2 });
                } else if hash((a / 26.0).floor() as i32, n, k + 5) > 0.8 {
                    // Access panels.
                    let (pa, pb) = ((a / 26.0).rem_euclid(1.0) * 26.0, t - 20.0);
                    if (3.0..21.0).contains(&pa) && (0.0..24.0).contains(&pb) && (pa < 4.0 || pa > 20.0 || pb < 1.0 || pb > 23.0) {
                        v -= 1.8;
                    }
                }
                if (u.abs() - 0.88).abs() < 0.012 && t as i32 % 6 < 2 {
                    v -= 1.8;
                }
            }
            if e == 1 {
                (mat, v, raw) = (mat, -4.8, None);
            } else if e == 2 && q > 20.0 {
                v += 1.4;
            }
            self.clear(x, y);
            self.lay(x, y, z, mat, v, 0.0, raw);
        });
        for n in 0..(r.hall / bay) as i32 {
            if hash(n, 11, k) < 0.62 {
                glows.push((0.0, b0 + (n as f32 + 0.57) * bay));
            }
        }
        for (a, b) in glows {
            let q = r.f.world(a, b);
            self.shine(q.0, q.1, 60.0, WARM, 0.35);
        }
    }

    /// A number painted along a frame, `k` pixels a dot, read from outside.
    pub(crate) fn stencil(&mut self, f: &Frame, b: f32, n: u32, k: f32, c: Option<Rgb>) {
        const F: [[u8; 5]; 10] = [[7, 5, 5, 5, 7], [2, 6, 2, 2, 7], [7, 1, 7, 4, 7], [7, 1, 3, 1, 7], [5, 5, 7, 1, 1], [7, 4, 7, 1, 7], [7, 4, 7, 5, 7], [7, 1, 1, 2, 2], [7, 5, 7, 5, 7], [7, 5, 7, 1, 7]];
        let text: Vec<usize> = format!("{n:02}").bytes().map(|c| (c - b'0') as usize).collect();
        let (w, h) = (7.0 * k, 5.0 * k);
        let o = f.world(0.0, b);
        let reach = (w + h) as i32;
        for y in o.1 as i32 - reach..=o.1 as i32 + reach {
            for x in o.0 as i32 - reach..=o.0 as i32 + reach {
                let (a, q) = f.local(x as f32, y as f32);
                let (i, j) = (((a + w * 0.5) / k).floor(), ((q - b + h * 0.5) / k).floor());
                if !(0.0..7.0).contains(&i) || !(0.0..5.0).contains(&j) || i == 3.0 {
                    continue;
                }
                let digit = text[(i > 3.0) as usize];
                let i = i as i32 % 4;
                // Worn like the rest.
                if F[digit][j as usize] >> (2 - i) & 1 == 1 && noise(x as f32, y as f32, 3.5, self.seed) > 0.22 {
                    if let Some(n) = self.index(x, y) {
                        let cell = &mut self.cells[n];
                        if cell.lv > -3.4 {
                            match c {
                                Some(c) => cell.raw = Some(c),
                                None => cell.mat = Mat::Mark,
                            }
                        }
                    }
                }
            }
        }
    }

    /// A craft at its true size, turned, on the deck; hidden from `under` on, along the frame.
    pub(crate) fn dock(&mut self, s: &crate::Sprite, at: (f32, f32), ang: f32, z: f32, under: Option<(Frame, f32)>) {
        let r = (s.w.max(s.h) as f32 * 0.75) as i32;
        let (sn, cs) = ang.sin_cos();
        let (cx, cy) = (s.axis as f32 + 0.5, s.h as f32 * 0.5);
        let look = |dx: f32, dy: f32| -> Option<[u8; 3]> {
            let (a, b) = (dx * cs + dy * sn + cx, -dx * sn + dy * cs + cy);
            if a < 0.0 || b < 0.0 || a >= s.w as f32 || b >= s.h as f32 {
                return None;
            }
            let q = ((b as i32 * s.w + a as i32) * 4) as usize;
            (s.rgba[q + 3] > 90).then(|| [s.rgba[q], s.rgba[q + 1], s.rgba[q + 2]])
        };
        let (px, py) = (at.0.round() as i32, at.1.round() as i32);
        // Its shadow first, then the pixels themselves, not blended: they stay as crisp as in
        // its own picture.
        for pass in 0..2 {
            for j in -r..=r {
                for i in -r..=r {
                    let (x, y) = (px + i, py + j);
                    if under.is_some_and(|(f, b)| f.local(x as f32, y as f32).1 > b) {
                        continue;
                    }
                    if pass == 0 {
                        if look(i as f32 - 5.0, j as f32 - 9.0).is_some() && self.height(x, y) < z {
                            self.shade(x, y, -2.2);
                        }
                    } else if let Some(c) = look(i as f32, j as f32) {
                        self.put(x, y, z, Mat::Metal, 0.0);
                        self.glow(x, y, c);
                    }
                }
            }
        }
    }

    /// Forgets what is painted there.
    fn clear(&mut self, x: i32, y: i32) {
        if let Some(i) = self.index(x, y) {
            self.cells[i].z = -9.0;
            self.lit[i] = [0.0; 3];
        }
    }

    pub(crate) fn lay(&mut self, x: i32, y: i32, z: f32, mat: Mat, lv: f32, low: f32, raw: Option<Rgb>) {
        self.put(x, y, z, mat, lv);
        if let Some(i) = self.index(x, y) {
            if self.cells[i].z == z {
                self.cells[i].low = low;
                self.cells[i].raw = raw;
            }
        }
    }
}
