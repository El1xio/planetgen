//! Lights a ship into a sprite: its parts are laid into a height map, which gives slopes, cast
//! shadows and shaded corners; plating, dirt and worn edges come on top, then the lights.

use crate::design::{Design, Op, Profile, Shape, Tex};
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
const LIGHT: [f32; 3] = [-0.52, -0.46, 0.72];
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

/// Tone and seams of the plating at a point of a part, in metres: (tint, darkness of a seam).
fn plating(u: f32, v: f32, size: f32, seam: f32, key: u32) -> (f32, f32) {
    let (pw, ph) = (size, size * 1.9);
    let col = (u / pw).floor();
    let vv = v + hash2(col as i32, 7, key) * ph;
    let row = (vv / ph).floor();
    // Some plates are split in two.
    let cut = hash2(col as i32, row as i32, key + 1);
    let (fu, fv) = (u - col * pw, vv - row * ph);
    let mut edge = fu.min(pw - fu).min(fv).min(ph - fv);
    let mut half = 0;
    if cut > 0.55 {
        edge = edge.min((fv - ph * 0.5).abs());
        half = (fv > ph * 0.5) as i32;
    } else if cut < 0.2 {
        edge = edge.min((fu - pw * 0.5).abs());
        half = (fu > pw * 0.5) as i32;
    }
    let tint = hash2(col as i32 * 2 + half, row as i32, key + 2) - 0.5;
    (tint, (1.0 - edge / seam).clamp(0.0, 1.0))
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
                    let depth = p.depth(at(i, j));
                    if depth <= 0.0 {
                        continue;
                    }
                    match p.op {
                        Op::Paint => {
                            if t.z >= p.z0 && t.z <= p.z1 {
                                t.mat = p.mat as u8;
                            }
                        }
                        op => {
                            let f = match p.profile {
                                Profile::Bevel(b) => (depth / b.max(1e-4)).min(1.0),
                                Profile::Round(b) => {
                                    let t = 1.0 - (depth / b.max(1e-4)).min(1.0);
                                    (1.0 - t * t).sqrt()
                                }
                            };
                            let z = p.z0 + (p.z1 - p.z0) * f;
                            if (op == Op::Add && z > t.z) || (op == Op::Carve && t.z > p.z1) {
                                *t = Texel { z, part: k as u16, mat: p.mat as u8 };
                            }
                        }
                    }
                }
            }
        }
    });

    // 2. Blurred heights: hollows darken, ridges wear.
    let ground: Vec<f32> = map.iter().map(|t| t.z.max(0.0)).collect();
    let b = d.beam;
    let near = blur(&ground, w, (b * 0.022 * scale).max(1.5));
    let far = blur(&ground, w, b * 0.12 * scale);
    let top = ground.iter().cloned().fold(0.0, f32::max);

    // 3. Light.
    let ll = (LIGHT[0] * LIGHT[0] + LIGHT[1] * LIGHT[1]).sqrt();
    let (lx, ly, climb) = (LIGHT[0] / ll, LIGHT[1] / ll, LIGHT[2] / ll);
    let sample = |i: i32, j: i32| if i < 0 || j < 0 || i >= w as i32 || j >= h as i32 { 0.0 } else { ground[j as usize * w + i as usize] };
    let glow = d.glow.map(linear);
    let key = d.spec.seed;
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
            let part = &d.parts[t.part as usize];
            let [mut u, v] = part.local(at(i, j));
            let mut c = m.color.map(linear);
            if m.emit > 0.0 {
                let e = m.emit;
                *o = [c[0], c[1], c[2], 1.0, c[0] * e, c[1] * e, c[2] * e];
                continue;
            }
            if matches!(part.shape, Shape::Hull { .. }) {
                u = u.abs();
            }
            // Texture.
            let seam = (d.plate * 0.035).max(px * 0.9);
            let mut tone = 1.0;
            match m.tex {
                Tex::Plates => {
                    let (a, s) = plating(u, v, d.plate, seam, key);
                    let (a2, s2) = plating(u + 3.1, v, d.plate * 0.42, seam * 0.6, key + 9);
                    tone *= 1.0 + a * 0.22 + a2 * 0.09;
                    tone *= 1.0 - s * 0.42 - s2 * 0.13;
                }
                Tex::Planks => {
                    let pw = d.plate * 0.16;
                    let col = (u / pw).floor();
                    let run = d.plate * 2.2;
                    let row = ((v / run) + hash2(col as i32, 3, key)).floor();
                    tone *= 0.93 + 0.16 * hash2(col as i32, row as i32, key + 4);
                    let e = (u - col * pw).min((col + 1.0) * pw - u);
                    // Too fine to be seen, the seams fade out rather than shimmer.
                    let show = (pw * scale / over as f32 / 3.0).min(1.0);
                    tone *= 1.0 - 0.3 * show * (1.0 - e / (pw * 0.14)).clamp(0.0, 1.0);
                    tone *= 1.0 - plating(u, v, d.plate * 1.7, seam, key + 5).1 * 0.22;
                }
                Tex::Shell => {
                    // Growth rings and veins of a living shell.
                    let warp = fbm(u / b * 3.0, v / b * 3.0, key) * 2.2;
                    let ring = ((v / b * 5.0 + u / b * 2.2 + warp) * 3.0).sin();
                    let vein = (fbm(u / b * 7.0, v / b * 4.0, key + 3) - 0.5).abs();
                    tone *= 1.0 + ring * 0.13 - (1.0 - vein * 14.0).clamp(0.0, 1.0) * 0.4;
                }
                Tex::Smooth => {
                    let (a, s) = plating(u, v, d.plate * 1.8, seam * 0.7, key);
                    tone *= (1.0 + a * 0.06) * (1.0 - s * 0.24);
                }
                Tex::Mech => {
                    let g = d.plate * 0.2;
                    tone *= 0.82 + 0.36 * hash2((u / g).floor() as i32, (v / g / 2.0).floor() as i32, key + 6);
                }
                Tex::Plain => {}
            }
            // Dirt: broad stains, and streaks running aft.
            let [wx, wy] = at(i, j);
            let stain = fbm(wx / b * 2.6 + 9.0, wy / b * 2.6, key + 11);
            let streak = noise(wx / d.plate * 3.4, wy / d.plate * 0.32, key + 13) * noise(wx / b * 4.0, wy / b * 2.0, key + 14);
            let dirt = ((stain - 0.42) * 1.5).clamp(0.0, 1.0) * 0.55 + ((streak - 0.3) * 2.2).clamp(0.0, 1.0) * 0.6;
            let grain = hash2(i as i32 / over as i32, j as i32 / over as i32, 5) - 0.5;
            tone *= 1.0 + grain * 0.035;
            let wear = d.wear;
            for (a, g) in c.iter_mut().zip(d.dirt.map(linear)) {
                *a = *a * tone * (1.0 - dirt * wear * 0.75) + g * dirt * wear * 0.3;
            }
            // Bare metal on the ridges.
            let ridge = ((ground[k] - near[k]) / (b * 0.022) - 0.12).clamp(0.0, 1.0);
            let bare = ridge * (0.12 + wear * 0.55) * (0.35 + noise(wx / d.plate * 5.0, wy / d.plate * 5.0, key + 15));
            for a in &mut c {
                *a += (0.42 - *a).max(0.0) * bare.min(0.8) * 0.6;
            }

            // Slope, from the heights around.
            let (ii, jj) = (i as i32, j as i32);
            let gx = (sample(ii + 1, jj) - sample(ii - 1, jj)) * 0.5 * scale;
            let gy = (sample(ii, jj + 1) - sample(ii, jj - 1)) * 0.5 * scale;
            let steep = (gx * gx + gy * gy).sqrt();
            let soft = 1.0 / (1.0 + steep * 0.35);
            let (nx, ny) = (-gx * soft, -gy * soft);
            let nl = 1.0 / (nx * nx + ny * ny + 1.0).sqrt();
            let n = [nx * nl, ny * nl, nl];
            let sun = (n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]).max(0.0);
            // Half-way vector to the eye, right above.
            let hv = (2.0 + 2.0 * LIGHT[2]).sqrt();
            let shine = ((n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * (LIGHT[2] + 1.0)) / hv).max(0.0).powf(26.0) * m.shine;

            // Cast shadow: up towards the light until above everything.
            let mut shade = 0.0f32;
            let z = ground[k] + b * 0.004;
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
                    shade = shade.max(over_ray / (step * px * 0.12 + b * 0.012));
                }
                step += 1.0 + step * 0.02;
            }
            let shade = shade.min(1.0);
            let hollow = ((near[k] - ground[k]) / (b * 0.05)).clamp(0.0, 1.0) * 0.4 + ((far[k] - ground[k]) / (b * 0.22)).clamp(0.0, 1.0) * 0.42;
            let ambient = (1.0 - hollow).max(0.15) * (0.55 + 0.45 * n[2]);
            let direct = sun * (1.0 - shade * 0.93);
            let sky = [0.24, 0.28, 0.36];
            let warm = [1.36, 1.3, 1.19];
            for a in 0..3 {
                o[a] = c[a] * (ambient * sky[a] + direct * warm[a] * (1.0 - hollow * 0.45)) + shine * (1.0 - shade) * 0.3;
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
                let wide = 0.85 + t * 0.9;
                let fade = (1.0 - t).powf(1.7);
                let flow = 0.72 + 0.56 * noise(r * 2.4 + p.x, y / p.r * 0.35, key + 21);
                let halo = (-(r / wide).powi(2) * 1.6).exp() * fade * flow;
                let tight = 0.55 * (1.0 - t * 1.6).max(0.0) + 0.02;
                let core = (-(r / tight).powi(2)).exp() * (1.0 - t * 1.6).max(0.0).powf(1.3) * (0.8 + 0.2 * (y / p.r * 2.6).cos());
                for a in 0..3 {
                    o[4 + a] += glow[a] * halo * 0.85 + (glow[a] * 0.4 + 0.6) * core * 0.9;
                }
            }
        }
    }

    // 5. Halo around the lights, then down to the final pixels.
    let halo: Vec<Vec<f32>> = (0..3)
        .map(|a| {
            let src: Vec<f32> = lit.iter().map(|o| o[4 + a].min(3.0)).collect();
            blur(&src, w, (b * 0.05 * scale).max(2.0))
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
                        let light = o[4 + a] + halo[a][k] * 0.75;
                        c[a] += tonemap(o[a] + light);
                        if o[3] == 0.0 {
                            air[a] += light;
                        }
                    }
                }
            }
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

/// Keeps the middle tones, rolls off the highlights.
fn tonemap(x: f32) -> f32 {
    if x < 0.6 { x } else { 0.6 + 0.4 * (1.0 - (-(x - 0.6) / 0.4).exp()) }
}
