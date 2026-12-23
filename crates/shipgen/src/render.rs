//! Lights a ship into a sprite: its parts are laid into a height map, which gives slopes, cast
//! shadows and shaded corners; machinery, worn paint and metal come on top, under the hard
//! light of space.

use crate::kit::{Design, Mat, Op, Tex};
use crate::rng::{fbm, hash2, noise};

pub struct Quality {
    /// Height of the image in pixels, engine trails included.
    pub height: u32,
    /// Samples per pixel along each side.
    pub over: u32,
}

pub struct Image {
    pub width: u32,
    pub height: u32,
    /// Straight (not premultiplied) sRGB.
    pub rgba: Vec<u8>,
}

/// Towards the light: from the top left, over the ship.
const LIGHT: [f32; 3] = [-0.55, -0.5, 0.669];
/// Light sent back by a world somewhere to the lower right.
const BOUNCE: [f32; 3] = [0.62, 0.58, 0.528];
const VOID: f32 = -1.0;

#[derive(Clone, Copy)]
struct Texel {
    z: f32,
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

/// Tone and seams of the paint at a point, in metres: (tint, darkness of a seam).
fn plating(u: f32, v: f32, size: f32, seam: f32, key: u32) -> (f32, f32) {
    let (pw, ph) = (size, size * 1.7);
    let col = (u / pw).floor();
    let vv = v + hash2(col as i32, 7, key) * ph;
    let row = (vv / ph).floor();
    let (fu, fv) = (u - col * pw, vv - row * ph);
    let cut = hash2(col as i32, row as i32, key + 1);
    // Only some of the seams are there.
    let mut edge = if cut > 0.4 { fv } else { f32::MAX };
    if hash2(col as i32, row as i32, key + 3) > 0.45 {
        edge = edge.min(fu);
    }
    (hash2(col as i32, row as i32, key + 2) - 0.5, (1.0 - edge / seam).clamp(0.0, 1.0))
}

/// Boxes, ducts and pipes packed together: their height, 0 to 1.
fn machinery(u: f32, v: f32, s: f32, key: u32) -> f32 {
    let layer = |s: f32, k: u32| {
        let col = (u / s).floor();
        let long = 0.6 + 3.0 * hash2(col as i32, 1, k).powi(2);
        let vv = v / (s * long) + hash2(col as i32, 2, k);
        let row = vv.floor();
        let h = hash2(col as i32, row as i32, k + 1);
        let (fu, fv) = ((u / s - col - 0.5).abs() * 2.0, ((vv - row - 0.5).abs() * 2.0 - 1.0) * long + 1.0);
        if h > 0.8 {
            // A pipe.
            return (1.0 - (fu * 1.5).powi(2)).max(0.0).sqrt() * 0.7;
        }
        if fu < 0.86 && fv < 0.86 { h } else { 0.0 }
    };
    layer(s, key) * 0.6 + layer(s * 0.37, key + 5) * 0.28 + layer(s * 0.15, key + 9) * 0.12
}

/// Small access panels, sunk or raised, scattered over the armour: -1 to 1.
fn hatches(u: f32, v: f32, s: f32, key: u32) -> f32 {
    let mut out = 0.0;
    for (k, s) in [(20, s), (30, s * 0.43)] {
        let (i, j) = ((u / s).floor(), (v / s).floor());
        let h = |n: u32| hash2(i as i32, j as i32, key + k + n);
        if h(0) > 0.84 {
            let (a, b) = (0.12 + 0.3 * h(1), 0.12 + 0.34 * h(2));
            if (u / s - i - 0.5).abs() < a && (v / s - j - 0.5).abs() < b {
                out += if h(3) > 0.45 { 1.0 } else { -1.0 };
            }
        }
    }
    out
}

pub fn render(d: &Design, q: &Quality) -> Image {
    let over = q.over.max(1);
    let [x0, y0, x1, y1] = d.bounds();
    let height = q.height.max(16);
    // Pixels per metre, samples included.
    let scale = (height * over) as f32 / (y1 - y0);
    let width = (((x1 - x0) * scale / over as f32).ceil() as u32).max(8);
    let (w, h) = ((width * over) as usize, (height * over) as usize);
    let px = 1.0 / scale;
    let at = |i: usize, j: usize| [x0 + (i as f32 + 0.5) * px, y0 + (j as f32 + 0.5) * px];

    // 1. Heights and materials.
    let mut map = vec![Texel { z: VOID, part: 0, mat: 0 }; w * h];
    let boxes: Vec<[f32; 4]> = d.parts.iter().map(|p| p.bounds()).collect();
    let key = d.spec.seed;
    bands(&mut map, w, |row0, band| {
        let rows = band.len() / w;
        for (k, (p, b)) in d.parts.iter().zip(&boxes).enumerate() {
            let i0 = ((b[0] - x0) * scale).floor().max(0.0) as usize;
            let i1 = (((b[2] - x0) * scale).ceil().max(0.0) as usize).min(w);
            let j0 = (((b[1] - y0) * scale).floor().max(0.0) as usize).max(row0);
            let j1 = (((b[3] - y0) * scale).ceil().max(0.0) as usize).min(row0 + rows);
            for j in j0..j1 {
                for i in i0..i1 {
                    let t = &mut band[(j - row0) * w + i];
                    if let Some(z) = p.lay(t.z, at(i, j)) {
                        t.z = z;
                        t.mat = p.mat as u8;
                        if p.op != Op::Paint {
                            t.part = k as u16;
                        }
                    }
                }
            }
        }
        for (n, t) in band.iter_mut().enumerate() {
            if t.z < 0.0 {
                continue;
            }
            let [x, y] = at(n % w, row0 + n / w);
            match d.mats[t.mat as usize].tex {
                Tex::Mech | Tex::City => t.z += machinery(x.abs(), y, d.plate * 0.3, key) * d.plate * 0.13,
                Tex::Paint => t.z += hatches(x.abs(), y, d.plate * 0.2, key) * d.plate * 0.005,
                Tex::Plain => {}
            }
        }
    });

    // 2. Blurred heights: hollows darken, ridges wear.
    let ground: Vec<f32> = map.iter().map(|t| t.z.max(0.0)).collect();
    let b = d.beam;
    let near = blur(&ground, w, (d.plate * 0.09 * scale).max(1.5));
    let far = blur(&ground, w, d.plate * 0.7 * scale);
    let top = ground.iter().cloned().fold(0.0, f32::max);

    // 3. Light.
    let ll = (LIGHT[0] * LIGHT[0] + LIGHT[1] * LIGHT[1]).sqrt();
    let (lx, ly, climb) = (LIGHT[0] / ll, LIGHT[1] / ll, LIGHT[2] / ll);
    let sample = |i: i32, j: i32| if i < 0 || j < 0 || i >= w as i32 || j >= h as i32 { 0.0 } else { ground[j as usize * w + i as usize] };
    let glow = d.glow.map(linear);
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
            let mut c = m.color.map(linear);
            if m.emit > 0.0 {
                let e = m.emit;
                *o = [c[0], c[1], c[2], 1.0, c[0] * e, c[1] * e, c[2] * e];
                continue;
            }
            let wear = d.wear;
            let (mut metal, mut rough) = (m.metal, m.rough);
            // Large stains, streaks running aft, fine speckle: in the paint and in its gloss.
            let stain = fbm(wx / b * 2.2 + 9.0, wy / b * 1.7, key + 11);
            let streak = fbm(wx / d.plate * 5.0, wy / d.plate * 0.45, key + 13);
            let speck = fbm(wx / d.plate * 17.0, wy / d.plate * 13.0, key + 17);
            let dirt = ((stain - 0.35) * 1.4).clamp(0.0, 1.0) * 0.5 + ((streak - 0.45) * 2.6).clamp(0.0, 1.0) * 0.5;
            rough = (rough + (speck - 0.5) * 0.24 + dirt * wear * 0.25).clamp(0.12, 1.0);
            // Each plate has its own tint, and lies very slightly askew.
            let own = |k: u32| hash2(part, 3, key + k) - 0.5;
            let mut tone = 1.0;
            let mut tilt = [0.0, 0.0];
            let mut lamp = 0.0;
            match m.tex {
                Tex::Paint => {
                    let seam = (d.plate * 0.016).max(px * 0.8);
                    let show = (d.plate * 0.016 / px).min(1.0);
                    let (a, s) = plating(wx.abs(), wy, d.plate * 0.55, seam, key);
                    tone *= (1.0 + own(1) * 0.2 + a * 0.08) * (1.0 - s * 0.5 * show);
                    tilt = [own(2) * 0.05, own(3) * 0.05];
                    rough = (rough + own(4) * 0.16).clamp(0.12, 1.0);
                }
                Tex::Mech | Tex::City => {
                    let g = d.plate * 0.11;
                    let (ci, cj) = ((wx.abs() / g).floor() as i32, (wy / g).floor() as i32);
                    tone *= 0.7 + 0.6 * hash2(ci, cj, key + 6);
                    let f = d.plate * 0.022;
                    let (fi, fj) = ((wx / f).floor() as i32, (wy / f).floor() as i32);
                    if m.tex == Tex::City && hash2(fi, fj, key + 8) > 0.988 && noise(wx / d.plate, wy / d.plate, key + 7) > 0.45 {
                        lamp = 0.5;
                    }
                }
                Tex::Plain => tone *= 1.0 + own(1) * 0.08,
            }
            tone *= 1.0 + (speck - 0.5) * 0.06;
            for a in &mut c {
                *a *= tone * (1.0 - dirt * wear * 0.55);
            }
            // Bare metal where the edges are rubbed.
            if m.tex == Tex::Paint {
                let ridge = ((ground[k] - near[k]) / (d.plate * 0.05)).clamp(0.0, 1.0);
                let chip = ((speck + ridge * 0.42 * (0.4 + wear) - 0.83 + (wear - 0.45) * 0.12) * 9.0).clamp(0.0, 1.0) * (wear * 1.6).min(1.0);
                for a in &mut c {
                    *a += (0.24 - *a) * chip * 0.7;
                }
                metal += (0.9 - metal) * chip;
            }

            // Slope, from the heights around.
            let (ii, jj) = (i as i32, j as i32);
            let gx = (sample(ii + 1, jj) - sample(ii - 1, jj)) * 0.5 * scale + tilt[0];
            let gy = (sample(ii, jj + 1) - sample(ii, jj - 1)) * 0.5 * scale + tilt[1];
            let soft = 1.0 / (1.0 + (gx * gx + gy * gy).sqrt() * 0.3);
            let (nx, ny) = (-gx * soft, -gy * soft);
            let nl = 1.0 / (nx * nx + ny * ny + 1.0).sqrt();
            let n = [nx * nl, ny * nl, nl];
            let dot = |v: [f32; 3]| n[0] * v[0] + n[1] * v[1] + n[2] * v[2];
            let sun = dot(LIGHT).max(0.0);
            // The sun's reflection (GGX), the eye right above.
            let hv = (2.0 + 2.0 * LIGHT[2]).sqrt();
            let nh = (dot([LIGHT[0], LIGHT[1], LIGHT[2] + 1.0]) / hv).max(0.0);
            let a2 = rough.powi(4);
            let den = nh * nh * (a2 - 1.0) + 1.0;
            let glint = (a2 / (den * den) * 0.25).min(6.0);
            // What is reflected around: black sky, a pale world on one side.
            let mirror = [2.0 * n[2] * n[0], 2.0 * n[2] * n[1], 2.0 * n[2] * n[2] - 1.0];
            let toward = (mirror[0] * BOUNCE[0] + mirror[1] * BOUNCE[1] + mirror[2] * BOUNCE[2]).max(0.0);
            let around = 0.05 + 0.5 * toward.powf(1.5 + 5.0 * (1.0 - rough));

            // Cast shadow: up towards the light until above everything.
            let mut shade = 0.0f32;
            let z = ground[k] + px * 0.6;
            let reach = (top - z) / climb * scale;
            let mut step = 1.5f32;
            while step < reach && shade < 1.0 {
                let ray = z + step * px * climb;
                let (sx, sy) = (ii as f32 + lx * step, jj as f32 + ly * step);
                let (fx, fy) = (sx.floor(), sy.floor());
                let (u, v, i, j) = (sx - fx, sy - fy, fx as i32, fy as i32);
                let z = (sample(i, j) * (1.0 - u) + sample(i + 1, j) * u) * (1.0 - v) + (sample(i, j + 1) * (1.0 - u) + sample(i + 1, j + 1) * u) * v;
                let over_ray = z - ray;
                if over_ray > 0.0 {
                    shade = shade.max(over_ray / (step * px * 0.05 + px * 0.7));
                }
                step += 1.0 + step * 0.02;
            }
            let shade = shade.min(1.0);
            let hollow = ((near[k] - ground[k]) / (d.plate * 0.16)).clamp(0.0, 1.0) * 0.42 + ((far[k] - ground[k]) / (d.plate * 0.6)).clamp(0.0, 1.0) * 0.4;
            let open = 1.0 - hollow;
            let fill = dot(BOUNCE).max(0.0);
            let direct = sun * (1.0 - shade);
            let fresnel = 0.04 + 0.5 * (1.0 - n[2]).powi(4);
            // Glass shows the sky: a pale gradient, broken across the panes.
            let sky = if t.mat == Mat::Glass as u8 { 0.035 + 0.22 * (0.5 - mirror[1] * 0.7 - mirror[0] * 0.3 + (wy / d.plate * 0.9).sin() * 0.12).clamp(0.0, 1.0).powi(2) } else { 0.0 };
            for a in 0..3 {
                let light = direct * [2.75, 2.62, 2.42][a] * (0.6 + 0.4 * open) + open * ([0.075, 0.085, 0.11][a] + fill * [0.13, 0.17, 0.24][a]);
                let f0 = fresnel + (c[a] * 1.25 - fresnel) * metal;
                let bounce = glint * direct * 1.5 + around * open * [0.8, 0.95, 1.2][a];
                o[a] = c[a] * (1.0 - metal * 0.75) * light + f0 * bounce + sky * [0.7, 0.9, 1.15][a];
                o[4 + a] = lamp * [1.0, 0.86, 0.62][a];
            }
            o[3] = 1.0;
        }
    });

    // 4. Engine trails: light on nothing.
    for p in d.plumes.iter().filter(|p| p.len > 0.0) {
        let i0 = ((p.x - p.r * 4.0 - x0) * scale).max(0.0) as usize;
        let i1 = (((p.x + p.r * 4.0 - x0) * scale).max(0.0) as usize).min(w);
        let j0 = ((p.y - y0) * scale).max(0.0) as usize;
        for j in j0..h {
            for i in i0..i1 {
                let o = &mut lit[j * w + i];
                if o[3] > 0.0 {
                    continue;
                }
                let [x, y] = at(i, j);
                let t = (y - p.y) / p.len;
                if !(0.0..1.0).contains(&t) {
                    continue;
                }
                let r = (x - p.x) / p.r;
                // Thin and almost white at the throat, gone long before its end.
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
            blur(&src, w, (d.plate * 0.12 * scale).max(2.0))
        })
        .collect();
    let mut rgba = vec![0u8; (width * height * 4) as usize];
    let row = width as usize * 4;
    bands(&mut rgba, row, |y0, band| {
        for (n, out) in band.chunks_mut(4).enumerate() {
            let (x, y) = (n % width as usize, y0 + n / width as usize);
            let mut c = [0.0f32; 3];
            let (mut cover, mut air) = (0.0f32, [0.0f32; 3]);
            for dy in 0..over as usize {
                for dx in 0..over as usize {
                    let k = (y * over as usize + dy) * w + x * over as usize + dx;
                    let o = &lit[k];
                    cover += o[3];
                    for a in 0..3 {
                        let light = o[4 + a] + halo[a][k] * 0.55;
                        c[a] += tonemap(o[a] + light);
                        if o[3] == 0.0 {
                            air[a] += light;
                        }
                    }
                }
            }
            // Film is less vivid than paint.
            let grey = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722;
            let c = c.map(|a| grey + (a - grey) * 0.74);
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
    Image { width, height, rgba }
}

/// Film-like response (Narkowicz's fit of ACES).
fn tonemap(x: f32) -> f32 {
    let x = x * 0.5;
    (x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14)).clamp(0.0, 1.0)
}
