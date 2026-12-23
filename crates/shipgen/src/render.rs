//! Lights a ship into a sprite, at any scale and over any part of it. Its parts are laid into a
//! height map, which gives slopes, cast shadows and shaded corners; paint, metal and glass
//! then take the light of a sun, a broad soft sky, and a world below.

use crate::kit::{Design, Op, Tex};
use crate::rng::{fbm, hash2, noise};

/// What to draw, in metres (left, top, right, bottom), at how many pixels a metre.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct View {
    pub area: [f32; 4],
    pub scale: f32,
    /// Samples per pixel along each side.
    pub over: u32,
}

impl View {
    /// The whole ship.
    pub fn whole(d: &Design, scale: f32, over: u32) -> View {
        View { area: d.bounds(), scale, over }
    }

    /// The whole ship in a picture that high.
    pub fn fit(d: &Design, height: u32, over: u32) -> View {
        let b = d.bounds();
        View { area: b, scale: height as f32 / (b[3] - b[1]), over }
    }

    /// Size in pixels.
    pub fn size(&self) -> [u32; 2] {
        let [a, b, c, d] = self.area;
        [((c - a) * self.scale).round().max(1.0) as u32, ((d - b) * self.scale).round().max(1.0) as u32]
    }
}

pub struct Image {
    pub width: u32,
    pub height: u32,
    /// Straight (not premultiplied) sRGB.
    pub rgba: Vec<u8>,
}

/// Towards the sun: from the top left, high over the ship.
const LIGHT: [f32; 3] = [-0.42, -0.4, 0.815];
/// The middle of a broad soft light, and the glow of a world to the lower right.
const SOFT: [f32; 3] = [-0.12, -0.3, 0.946];
const BOUNCE: [f32; 3] = [0.66, 0.5, 0.56];
const VOID: f32 = -1.0;

#[derive(Clone, Copy)]
struct Texel {
    z: f32,
    /// Height of the glass over it, or `VOID`.
    glass: f32,
    part: u16,
    mat: u8,
}

/// Runs `f(first row, rows)` over the image, a band of rows per thread.
fn bands<T: Send>(data: &mut [T], w: usize, f: impl Fn(usize, &mut [T]) + Sync) {
    let h = data.len() / w;
    let n = std::thread::available_parallelism().map_or(4, |n| n.get()).min(data.len() / 30_000 + 1);
    let rows = h.div_ceil(n * 3).max(1);
    let jobs = std::sync::Mutex::new(data.chunks_mut(rows * w).enumerate());
    std::thread::scope(|s| {
        for _ in 0..n {
            s.spawn(|| {
                loop {
                    let job = jobs.lock().unwrap().next();
                    let Some((k, band)) = job else { return };
                    f(k * rows, band);
                }
            });
        }
    });
}

/// Box blur along the rows, turned by a quarter: twice gives a square blur, upright again.
fn blur_turn(src: &[f32], w: usize, r: usize) -> Vec<f32> {
    let h = src.len() / w;
    let mut out = vec![0.0; src.len()];
    let k = 1.0 / (2 * r + 1) as f32;
    bands(&mut out, h, |x0, band| {
        // Each output row is a column of the source.
        for (i, line) in band.chunks_mut(h).enumerate() {
            let x = x0 + i;
            let (a, b) = (x.saturating_sub(r), (x + r).min(w - 1));
            for (y, o) in line.iter_mut().enumerate() {
                *o = src[y * w + a..=y * w + b].iter().sum::<f32>() * k;
            }
        }
    });
    out
}

/// Blurs over about `r` pixels, at a reduced size when `r` is large.
fn blur(src: &[f32], w: usize, r: f32) -> Vec<f32> {
    let h = src.len() / w;
    let f = ((r / 5.0) as usize).clamp(1, 32);
    let (sw, sh) = (w.div_ceil(f), h.div_ceil(f));
    let mut small = vec![0.0; sw * sh];
    bands(&mut small, sw, |y0, band| {
        for (i, o) in band.iter_mut().enumerate() {
            let (x, y) = ((i % sw) * f, (y0 + i / sw) * f);
            let (x1, y1) = ((x + f).min(w), (y + f).min(h));
            let sum: f32 = (y..y1).map(|y| src[y * w + x..y * w + x1].iter().sum::<f32>()).sum();
            *o = sum / ((x1 - x) * (y1 - y)) as f32;
        }
    });
    let r = ((r / f as f32) as usize).max(1);
    for _ in 0..2 {
        small = blur_turn(&small, sw, r);
        small = blur_turn(&small, sh, r);
    }
    if f == 1 {
        return small;
    }
    let mut out = vec![0.0; w * h];
    bands(&mut out, w, |y0, band| {
        for (i, o) in band.iter_mut().enumerate() {
            let x = ((i % w) as f32 + 0.5) / f as f32 - 0.5;
            let y = ((y0 + i / w) as f32 + 0.5) / f as f32 - 0.5;
            let (x, y) = (x.clamp(0.0, sw as f32 - 1.0), y.clamp(0.0, sh as f32 - 1.0));
            let (xi, yi) = (x as usize, y as usize);
            let (u, v) = (x - xi as f32, y - yi as f32);
            let (xj, yj) = ((xi + 1).min(sw - 1), (yi + 1).min(sh - 1));
            let a = small[yi * sw + xi] * (1.0 - u) + small[yi * sw + xj] * u;
            let b = small[yj * sw + xi] * (1.0 - u) + small[yj * sw + xj] * u;
            *o = a * (1.0 - v) + b * v;
        }
    });
    out
}

fn linear(c: f32) -> f32 {
    c.max(0.0).powf(2.2)
}

/// Boxes, ducts and pipes packed together: their height, 0 to 1.
fn machinery(u: f32, v: f32, s: f32, key: u32) -> f32 {
    // Bundles of conduits run along it, held by clamps; a flat box here and there.
    let col = (u / s).floor();
    let fu = (u / s - col - 0.5) * 2.0;
    let kind = hash2(col as i32, 1, key);
    let n = 2.0 + (kind * 3.0).floor();
    let w = (fu * 0.5 + 0.5) * n;
    let tube = (1.0 - ((w - w.floor() - 0.5) * 2.2).powi(2)).max(0.0).sqrt() * (0.35 + 0.4 * hash2(col as i32, w.floor() as i32, key + 1));
    let vv = v / (s * 2.6) + kind * 7.0;
    let clamp = (vv - vv.floor() - 0.5).abs() * 2.0;
    if clamp < 0.09 {
        return 0.75;
    }
    let row = (vv * 0.5).floor();
    if hash2(col as i32, row as i32, key + 2) > 0.72 && fu.abs() < 0.86 && (vv * 0.5 - row - 0.5).abs() < 0.38 {
        return 1.0;
    }
    tube
}

/// Heights of the whole ship at a coarse scale, for the shadows of what is far from the part
/// being drawn.
struct Far {
    heights: Vec<f32>,
    w: usize,
    from: [f32; 2],
    scale: f32,
    top: f32,
}

impl Far {
    fn new(d: &Design) -> Far {
        let b = d.bounds();
        let scale = 900.0 / (b[3] - b[1]);
        let w = ((b[2] - b[0]) * scale).ceil().max(2.0) as usize;
        let mut heights = vec![0.0f32; w * 900];
        bands(&mut heights, w, |row0, band| {
            for (n, z) in band.iter_mut().enumerate() {
                let p = [b[0] + ((n % w) as f32 + 0.5) / scale, b[1] + ((row0 + n / w) as f32 + 0.5) / scale];
                let near = d.parts.iter().zip(&d.boxes).filter(|(q, b)| !matches!(q.op, Op::Paint | Op::Glass) && p[0] >= b[0] && p[0] <= b[2] && p[1] >= b[1] && p[1] <= b[3]);
                *z = near.fold(VOID, |z, (q, _)| q.lay(z, p).unwrap_or(z)).max(0.0);
            }
        });
        let top = heights.iter().cloned().fold(0.0, f32::max);
        Far { heights, w, from: [b[0], b[1]], scale, top }
    }

    fn at(&self, x: f32, y: f32) -> f32 {
        let (x, y) = ((x - self.from[0]) * self.scale - 0.5, (y - self.from[1]) * self.scale - 0.5);
        if x < 0.0 || y < 0.0 || x >= self.w as f32 - 1.0 || y >= 898.0 {
            return 0.0;
        }
        let (i, j) = (x as usize, y as usize);
        let (u, v) = (x - i as f32, y - j as f32);
        let h = |i: usize, j: usize| self.heights[j * self.w + i];
        (h(i, j) * (1.0 - u) + h(i + 1, j) * u) * (1.0 - v) + (h(i, j + 1) * (1.0 - u) + h(i + 1, j + 1) * u) * v
    }
}

/// Samples around a part drawn alone: enough for its hollows and near shadows.
const AROUND: f32 = 180.0;

/// Samples in the largest piece drawn at once.
const PIECE: f32 = 24.0e6;

pub fn render(d: &Design, view: &View) -> Image {
    let [width, height] = view.size();
    let samples = width as f32 * height as f32 * (view.over * view.over) as f32;
    let n = (samples / PIECE).ceil().max(1.0) as u32;
    // Large pictures are drawn in bands across the ship, one after the other.
    let step = height.div_ceil(n);
    let far = Far::new(d);
    let mut rgba = Vec::with_capacity(width as usize * height as usize * 4);
    let mut y = 0;
    while y < height {
        let h = step.min(height - y);
        rgba.extend(piece(d, &far, view, width, y, h));
        y += h;
    }
    Image { width, height, rgba }
}

/// Rows `first` to `first + rows` of the picture.
fn piece(d: &Design, away: &Far, view: &View, width: u32, first: u32, rows: u32) -> Vec<u8> {
    let over = view.over.max(1) as usize;
    // Samples per metre.
    let scale = view.scale * over as f32;
    let px = 1.0 / scale;
    let s = d.seam;
    let whole = d.bounds();
    // What is around counts too: it casts shadows and light.
    let reach = (away.top / LIGHT[2]).min(d.length * 0.09);
    let margin = (s * 32.0).max(AROUND * px).min(d.length * 0.09);
    let [x0, y0] = [view.area[0], view.area[1] + first as f32 / view.scale];
    let [x1, y1] = [x0 + width as f32 / view.scale, y0 + rows as f32 / view.scale];
    let pad = |inside: f32| ((inside.max(0.0).min(margin) * scale).ceil()) as usize;
    let (left, up, right, down) = (pad(x0 - whole[0]), pad(y0 - whole[1]), pad(whole[2] - x1), pad(whole[3] - y1));
    let (w, h) = (width as usize * over + left + right, rows as usize * over + up + down);
    let (ox, oy) = (x0 - left as f32 * px, y0 - up as f32 * px);
    let at = |i: usize, j: usize| [ox + (i as f32 + 0.5) * px, oy + (j as f32 + 0.5) * px];
    let key = d.spec.seed.wrapping_mul(31) % 9973;

    // 1. Heights and materials.
    let mut map = vec![Texel { z: VOID, glass: VOID, part: 0, mat: 0 }; w * h];
    bands(&mut map, w, |row0, band| {
        let n = band.len() / w;
        for (k, (p, b)) in d.parts.iter().zip(&d.boxes).enumerate() {
            let i0 = ((b[0] - ox) * scale).floor().max(0.0) as usize;
            let i1 = (((b[2] - ox) * scale).ceil().max(0.0) as usize).min(w);
            let j0 = (((b[1] - oy) * scale).floor().max(0.0) as usize).max(row0);
            let j1 = (((b[3] - oy) * scale).ceil().max(0.0) as usize).min(row0 + n);
            for j in j0..j1 {
                for i in i0..i1 {
                    let t = &mut band[(j - row0) * w + i];
                    if p.op == Op::Glass {
                        if let Some(z) = p.lay(VOID, at(i, j)) {
                            t.glass = z;
                        }
                        continue;
                    }
                    if let Some(z) = p.lay(t.z, at(i, j)) {
                        t.z = z;
                        t.mat = p.mat as u8;
                        if p.op != Op::Paint {
                            t.part = k as u16;
                        }
                        // A hoop over the glass.
                        if p.op == Op::Add && z > t.glass {
                            t.glass = VOID;
                        }
                    }
                }
            }
        }
        for (n, t) in band.iter_mut().enumerate() {
            if t.z >= 0.0 && d.mats[t.mat as usize].tex == Tex::Mech {
                let [x, y] = at(n % w, row0 + n / w);
                t.z += machinery(x.abs(), y, s * 9.0, key) * s * 2.2;
            }
        }
    });

    // 2. Blurred heights: hollows darken, ridges wear.
    let ground: Vec<f32> = map.iter().map(|t| t.z.max(0.0)).collect();
    let near = blur(&ground, w, (s * 3.0 * scale).max(1.5));
    let far = blur(&ground, w, (s * 26.0 * scale).max(3.0));

    // 3. Light.
    let ll = (LIGHT[0] * LIGHT[0] + LIGHT[1] * LIGHT[1]).sqrt();
    let (lx, ly, climb) = (LIGHT[0] / ll, LIGHT[1] / ll, LIGHT[2] / ll);
    let sample = |i: i32, j: i32| if i < 0 || j < 0 || i >= w as i32 || j >= h as i32 { 0.0 } else { ground[j as usize * w + i as usize] };
    let pane = |i: i32, j: i32, z: f32| if i < 0 || j < 0 || i >= w as i32 || j >= h as i32 { z } else { Some(map[j as usize * w + i as usize].glass).filter(|g| *g >= 0.0).unwrap_or(z) };
    let glow = d.glow.map(linear);
    // What a surface mirrors: the soft light, the world below, black sky; blurred if rough.
    let around = |m: [f32; 3], rough: f32| -> [f32; 3] {
        let dot = |v: [f32; 3]| (m[0] * v[0] + m[1] * v[1] + m[2] * v[2]).max(0.0);
        let tight = 26.0 * (1.0 - rough).powi(2) + 2.0;
        let soft = dot(SOFT).powf(tight) * (0.35 + 0.65 / (1.0 + rough * 2.0));
        let world = dot(BOUNCE).powf(tight * 0.5) * 0.55;
        [0.05 + soft * 0.95 + world * 0.75, 0.055 + soft * 0.97 + world * 0.9, 0.07 + soft + world * 1.15]
    };
    // Colour, coverage and the light given off, per sample.
    let mut lit = vec![[0.0f32; 7]; w * h];
    bands(&mut lit, w, |row0, band| {
        for (n, o) in band.iter_mut().enumerate() {
            let (i, j) = (n % w, row0 + n / w);
            let k = j * w + i;
            let t = map[k];
            if t.z < 0.0 {
                continue;
            }
            let m = &d.mats[t.mat as usize];
            let part = t.part as i32;
            let [wx, wy] = at(i, j);
            let (ii, jj) = (i as i32, j as i32);
            let mut c = m.color.map(linear);
            // Clouds in the paint, scuffs along the flow, grain, all in real sizes.
            let cloud = fbm(wx / (s * 70.0) + 9.0, wy / (s * 110.0), key + 11);
            let scuff = fbm(wx / (s * 2.2), wy / (s * 46.0), key + 13);
            let speck = fbm(wx / (s * 3.1), wy / (s * 4.4), key + 17);
            let wear = d.wear;
            let own = |k: u32| hash2(part, 3, key + k) - 0.5;
            let (mut metal, mut rough) = (m.metal, m.rough);
            let mut tilt = [0.0, 0.0];
            let ridge = ((ground[k] - near[k]) / (s * 0.8)).clamp(0.0, 1.0);
            match m.tex {
                Tex::Paint => {
                    let tone = 1.0 + own(1) * 0.1 + (cloud - 0.5) * 0.16 * (0.4 + wear) + (speck - 0.5) * 0.035;
                    let grime = ((cloud - 0.45) * 2.0).clamp(0.0, 1.0) * ((scuff - 0.42) * 3.0).clamp(0.0, 1.0) * wear;
                    c = c.map(|a| a * tone * (1.0 - grime * 0.4));
                    rough = (rough + own(4) * 0.12 + (cloud - 0.5) * 0.22 + (scuff - 0.5) * 0.2 * wear).clamp(0.1, 1.0);
                    tilt = [own(2) * 0.012, own(3) * 0.012];
                    // Rubbed to the metal: on the ridges, and in thin streaks.
                    let bare = ((ridge * 0.5 + speck * 0.7 + (scuff - 0.5) * 0.5 - 1.12 + wear * 0.42) * 7.0).clamp(0.0, 1.0);
                    let streak = ((scuff - 0.78 + wear * 0.1) * 9.0).clamp(0.0, 1.0) * ((cloud - 0.4) * 3.0).clamp(0.0, 1.0) * wear;
                    let bare = (bare + streak * 0.7).min(1.0);
                    c = c.map(|a| a + (0.32 - a) * bare * 0.75);
                    metal += (0.85 - metal) * bare;
                    rough += (0.34 - rough) * bare;
                }
                Tex::Metal => {
                    let tone = 1.0 + own(1) * 0.16 + (scuff - 0.5) * 0.3 + (speck - 0.5) * 0.12;
                    c = c.map(|a| a * tone);
                    rough = (rough + (scuff - 0.5) * 0.25).clamp(0.08, 1.0);
                }
                Tex::Mech => c = c.map(|a| a * (0.7 + 0.6 * hash2((wx.abs() / (s * 9.0)).floor() as i32, 4, key + 6) + (speck - 0.5) * 0.2)),
                Tex::Plain => {}
            }

            // Slope, from the heights around.
            let normal = |gx: f32, gy: f32| {
                let soft = 1.0 / (1.0 + (gx * gx + gy * gy).sqrt() * 0.25);
                let (nx, ny) = (-gx * soft, -gy * soft);
                let l = 1.0 / (nx * nx + ny * ny + 1.0).sqrt();
                [nx * l, ny * l, l]
            };
            let gx = (sample(ii + 1, jj) - sample(ii - 1, jj)) * 0.5 * scale + tilt[0];
            let gy = (sample(ii, jj + 1) - sample(ii, jj - 1)) * 0.5 * scale + tilt[1];
            let n = normal(gx, gy);
            let dot = |n: [f32; 3], v: [f32; 3]| n[0] * v[0] + n[1] * v[1] + n[2] * v[2];
            let mirror = |n: [f32; 3]| [2.0 * n[2] * n[0], 2.0 * n[2] * n[1], 2.0 * n[2] * n[2] - 1.0];
            // The sun's reflection (GGX), the eye right above.
            let hv = (2.0 + 2.0 * LIGHT[2]).sqrt();
            let glint = |n: [f32; 3], rough: f32| {
                let nh = (dot(n, [LIGHT[0], LIGHT[1], LIGHT[2] + 1.0]) / hv).max(0.0);
                let a2 = rough.powi(4).max(1e-4);
                let den = nh * nh * (a2 - 1.0) + 1.0;
                (a2 / (den * den) * 0.25).min(8.0)
            };

            // Cast shadow, softer the farther what casts it.
            let mut shade = 0.0f32;
            let z = ground[k] + px * 0.6;
            let reach = ((away.top - z) / climb).min(reach) * scale;
            let mut step = 1.5f32;
            while step < reach && shade < 1.0 {
                let ray = z + step * px * climb;
                let (sx, sy) = (ii as f32 + lx * step, jj as f32 + ly * step);
                let (fx, fy) = (sx.floor(), sy.floor());
                let (u, v, i, j) = (sx - fx, sy - fy, fx as i32, fy as i32);
                let outside = i < 0 || j < 0 || i + 1 >= w as i32 || j + 1 >= h as i32;
                let z = if outside {
                    away.at(ox + sx * px, oy + sy * px)
                } else {
                    (sample(i, j) * (1.0 - u) + sample(i + 1, j) * u) * (1.0 - v) + (sample(i, j + 1) * (1.0 - u) + sample(i + 1, j + 1) * u) * v
                };
                if z > ray {
                    // The coarse map is no sharper than its own points.
                    let blur = if outside { 2.0 / away.scale } else { 0.0 };
                    shade = shade.max((z - ray) / (step * px * 0.16 + px * 0.7 + blur));
                }
                step += 1.0 + step * 0.014;
            }
            let shade = shade.min(1.0);
            let hollow = ((near[k] - ground[k]) / (s * 3.5)).clamp(0.0, 1.0) * 0.45 + ((far[k] - ground[k]) / (s * 22.0)).clamp(0.0, 1.0) * 0.45;
            let open = 1.0 - hollow;
            let direct = dot(n, LIGHT).max(0.0) * (1.0 - shade);
            let sky = 0.4 + 0.6 * dot(n, SOFT).max(0.0);
            let world = dot(n, BOUNCE).max(0.0);
            let fresnel = 0.04 + 0.6 * (1.0 - n[2]).powi(4);
            let env = around(mirror(n), rough);
            let spot = glint(n, rough) * direct * 1.5;
            for a in 0..3 {
                let light = direct * [1.5, 1.45, 1.36][a] + open * (sky * [0.34, 0.36, 0.4][a] + world * [0.07, 0.09, 0.12][a]);
                let f0 = fresnel + (c[a] - fresnel).max(0.0) * metal;
                o[a] = c[a] * (1.0 - metal * 0.85) * light + f0 * (env[a] * open * 1.15 + spot);
            }
            if m.emit > 0.0 {
                for a in 0..3 {
                    let e = m.color[a].powf(2.2) * m.emit;
                    o[a] = e;
                    o[4 + a] = e * 0.8;
                }
            }
            // Clear glass: what is below, darker, then the sky on it.
            if t.glass >= 0.0 {
                let gx = (pane(ii + 1, jj, t.glass) - pane(ii - 1, jj, t.glass)) * 0.5 * scale;
                let gy = (pane(ii, jj + 1, t.glass) - pane(ii, jj - 1, t.glass)) * 0.5 * scale;
                let n = normal(gx, gy);
                let f = 0.05 + 0.75 * (1.0 - n[2]).powi(3);
                let env = around(mirror(n), 0.16);
                let spot = glint(n, 0.1) * dot(n, LIGHT).max(0.0);
                // Long lights of a hangar, or of a nebula, bent over the curve.
                let across = n[0] * 1.6 + wy / (s * 150.0) + 0.3;
                let bar = (1.0 - ((across - across.floor() - 0.5) * 4.6).abs()).clamp(0.0, 1.0).powf(0.6) * (0.35 + 0.65 * (1.0 - n[2]) * 2.0).min(1.0);
                for a in 0..3 {
                    o[a] = o[a] * [0.62, 0.7, 0.74][a] * (1.0 - f) + env[a] * f * 1.5 + spot * 0.12 + bar * [0.05, 0.068, 0.085][a];
                    o[4 + a] *= 0.7;
                }
            }
            o[3] = 1.0;
        }
    });

    // 4. Engine trails: light on nothing.
    for p in d.plumes.iter().filter(|p| p.len > 0.0) {
        let clamp = |v: f32, max: usize| (v * scale).clamp(0.0, max as f32) as usize;
        let (i0, i1) = (clamp(p.x - p.r * 2.5 - ox, w), clamp(p.x + p.r * 2.5 - ox, w));
        let (j0, j1) = (clamp(p.y - oy, h), clamp(p.y + p.len - oy, h));
        for j in j0..j1 {
            for i in i0..i1 {
                let o = &mut lit[j * w + i];
                if o[3] > 0.0 {
                    continue;
                }
                let [x, y] = at(i, j);
                let t = ((y - p.y) / p.len).clamp(0.0, 1.0);
                let r = (x - p.x) / p.r;
                let wide = 1.0 - t * 0.35;
                let flow = 0.8 + 0.4 * noise(r * 1.5 + p.x, y / p.r * 0.2, key + 21);
                let halo = (-(r / wide).powi(2) * 2.4).exp() * (1.0 - t).powi(3) * flow;
                let core = (-(r / (0.5 * (1.0 - t) + 0.05)).powi(2)).exp() * (1.0 - t).powi(5);
                for a in 0..3 {
                    o[4 + a] += glow[a] * halo * 0.4 + (glow[a] * 0.4 + 0.6) * core * 0.9;
                }
            }
        }
    }

    // 5. Halo around the lights, then down to the final pixels.
    let halo: Vec<Vec<f32>> = (0..3)
        .map(|a| {
            let src: Vec<f32> = lit.iter().map(|o| o[4 + a].min(3.0)).collect();
            blur(&src, w, (s * 7.0 * scale).max(2.0))
        })
        .collect();
    let mut rgba = vec![0u8; width as usize * rows as usize * 4];
    let row = width as usize * 4;
    bands(&mut rgba, row, |y0, band| {
        for (n, out) in band.chunks_mut(4).enumerate() {
            let (x, y) = (n % width as usize, y0 + n / width as usize);
            let mut c = [0.0f32; 3];
            let (mut cover, mut air) = (0.0f32, [0.0f32; 3]);
            for dy in 0..over {
                for dx in 0..over {
                    let k = (up + y * over + dy) * w + left + x * over + dx;
                    let o = &lit[k];
                    cover += o[3];
                    for a in 0..3 {
                        let light = o[4 + a] + halo[a][k] * 0.5;
                        c[a] += tonemap(o[a] + light);
                        if o[3] == 0.0 {
                            air[a] += light;
                        }
                    }
                }
            }
            // Film is less vivid than paint.
            let grey = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722;
            let c = c.map(|a| grey + (a - grey) * 0.86);
            let s = 1.0 / (over * over) as f32;
            let bright = air.iter().cloned().fold(0.0, f32::max) * s;
            let alpha = (cover * s + (1.0 - (-bright * 1.6).exp()) * (1.0 - cover * s)).clamp(0.0, 1.0);
            if alpha > 0.002 {
                for a in 0..3 {
                    // In linear light, spread over the coverage, then encoded.
                    out[a] = ((c[a] * s / alpha).min(1.0).powf(1.0 / 2.2) * 255.0 + 0.5) as u8;
                }
                out[3] = (alpha * 255.0 + 0.5) as u8;
            }
        }
    });
    rgba
}

/// Film-like response (Narkowicz's fit of ACES).
fn tonemap(x: f32) -> f32 {
    let x = x * 0.62;
    (x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)).clamp(0.0, 1.0)
}
