//! The pictures of the shops (ground_city_shops.wgsl; modelled in Blender by tools/ville/etals.py), eight trades to a set of files: the wall of
//! each, then what stands before it, cut out, then three sheets of signs for the eight. All are squeezed here into BC7, a quarter of the room on the GPU.

use std::sync::Mutex;

use planetgen_core::turns;

const SIDE: usize = 1024;
/// As in the shader.
pub const TRADES: u32 = 56;

/// Walls, what stands before, its mask, signs.
type Set = [&'static [u8]; 4];
macro_rules! sets {
    ($($k:literal)*) => { [$([include_bytes!(concat!("assets/etals-fonds-", $k, ".jpg")), include_bytes!(concat!("assets/etals-devants-", $k, ".jpg")), include_bytes!(concat!("assets/etals-masque-", $k, ".png")), include_bytes!(concat!("assets/etals-enseignes-", $k, ".jpg"))]),*] };
}
static SETS: [Set; TRADES as usize / 8] = sets!(0 1 2 3 4 5 6);

/// All of them, or, where a town has no shops, something of the same shape.
pub fn view(device: &wgpu::Device, queue: &wgpu::Queue, shops: bool) -> wgpu::TextureView {
    let squeezed = shops && device.features().contains(wgpu::Features::TEXTURE_COMPRESSION_BC);
    let side = if shops { SIDE as u32 } else { 4 };
    let tex = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("city shops"),
        size: wgpu::Extent3d { width: side, height: side, depth_or_array_layers: if shops { 2 * TRADES + 3 * SETS.len() as u32 } else { 1 } },
        // (Not below four texels, the least that BC7 knows.)
        mip_level_count: side.ilog2() - 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: if squeezed { wgpu::TextureFormat::Bc7RgbaUnorm } else { wgpu::TextureFormat::Rgba8Unorm },
        usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::COPY_DST,
        view_formats: &[],
    });
    if shops {
        let put = |layer: u32, first: Vec<[u8; 4]>| {
            let (mut texels, mut side, mut k) = (first, SIDE, 0);
            loop {
                let (bytes, row) = if squeezed { (texels_bc7(&texels, side), side * 4) } else { (texels.as_flattened().to_vec(), side * 4) };
                let to = wgpu::TexelCopyTextureInfo { mip_level: k, origin: wgpu::Origin3d { x: 0, y: 0, z: layer }, ..tex.as_image_copy() };
                let rows = if squeezed { side / 4 } else { side };
                queue.write_texture(to, &bytes, wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row as u32), rows_per_image: Some(rows as u32) }, wgpu::Extent3d { width: side as u32, height: side as u32, depth_or_array_layers: 1 });
                if side == 4 {
                    break;
                }
                (texels, side, k) = (halved(&texels, side), side / 2, k + 1);
            }
        };
        // (A picture at a time to a thread, thrown away as soon as it is up there: whole, they would take half a gigabyte.)
        let work = Mutex::new((0..SETS.len() * 3).collect::<Vec<_>>());
        std::thread::scope(|s| {
            for _ in 0..std::thread::available_parallelism().map_or(4, |n| n.get()).min(8) {
                s.spawn(|| loop {
                    let Some(job) = work.lock().expect("shops").pop() else { break };
                    let (set, what) = (job / 3, job % 3);
                    let file = SETS[set][[0, 1, 3][what]];
                    let rgb = image::load_from_memory(file).expect("shops").into_rgb8().into_raw();
                    let mask = (what == 1).then(|| image::load_from_memory(SETS[set][2]).expect("shops").into_luma8().into_raw());
                    let first = [set as u32 * 8, TRADES + set as u32 * 8, 2 * TRADES + set as u32 * 3][what];
                    for (n, one) in rgb.chunks_exact(SIDE * SIDE * 3).enumerate() {
                        let alpha = |i: usize| mask.as_ref().map_or(255, |m| m[n * SIDE * SIDE + i]);
                        put(first + n as u32, one.as_chunks::<3>().0.iter().enumerate().map(|(i, c)| [c[0], c[1], c[2], alpha(i)]).collect());
                    }
                });
            }
        });
        turns::submit(queue, device.create_command_encoder(&Default::default()).finish());
    }
    tex.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() })
}

fn halved(from: &[[u8; 4]], side: usize) -> Vec<[u8; 4]> {
    let half = side / 2;
    (0..half * half)
        .map(|i| {
            let at = i / half * 2 * side + i % half * 2;
            std::array::from_fn(|c| ((from[at][c] as u32 + from[at + 1][c] as u32 + from[at + side][c] as u32 + from[at + side + 1][c] as u32 + 2) / 4) as u8)
        })
        .collect()
}

fn texels_bc7(texels: &[[u8; 4]], side: usize) -> Vec<u8> {
    let mut out = Vec::with_capacity(side * side);
    for y in (0..side).step_by(4) {
        for x in (0..side).step_by(4) {
            let block: [[u8; 4]; 16] = std::array::from_fn(|k| texels[(y + k / 4) * side + x + k % 4]);
            out.extend_from_slice(&bc7(&block).to_le_bytes());
        }
    }
    out
}

/// How far along the line between its two ends each step of BC7 lies, in 64ths.
const STEPS: [i32; 16] = [0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64];

/// A block of BC7 in its mode 6: all sixteen texels on one line through the colours and the opacity.
fn bc7(t: &[[u8; 4]; 16]) -> u128 {
    let p = t.map(|c| c.map(|v| v as f32));
    let mean: [f32; 4] = std::array::from_fn(|c| p.iter().map(|q| q[c]).sum::<f32>() / 16.0);
    // The way they are spread the most: a few turns of the power method, begun from the spread of each colour.
    let mut cov = [[0f32; 4]; 4];
    for q in &p {
        for a in 0..4 {
            for b in 0..4 {
                cov[a][b] += (q[a] - mean[a]) * (q[b] - mean[b]);
            }
        }
    }
    let widest = (0..4).max_by(|a, b| cov[*a][*a].total_cmp(&cov[*b][*b])).unwrap();
    let mut way = cov[widest];
    for _ in 0..4 {
        let next: [f32; 4] = std::array::from_fn(|a| (0..4).map(|b| cov[a][b] * way[b]).sum());
        let long = next.iter().fold(0f32, |m, v| m.max(v.abs()));
        if long < 1e-6 {
            break;
        }
        way = next.map(|v| v / long);
    }
    let long = way.iter().map(|v| v * v).sum::<f32>().max(1e-12);
    let along = p.map(|q| (0..4).map(|c| (q[c] - mean[c]) * way[c]).sum::<f32>() / long);
    let (low, high) = along.iter().fold((f32::MAX, f32::MIN), |(l, h), v| (l.min(*v), h.max(*v)));
    let mut ends: [[f32; 4]; 2] = [low, high].map(|s| std::array::from_fn(|c| (mean[c] + way[c] * s).clamp(0.0, 255.0)));
    let mut best = (i32::MAX, 0u128);
    for turn in 0..2 {
        // (Seven bits each, and one more that the four of an end share.)
        let whole = ends.map(|e| {
            let tried = [0i32, 1].map(|low| { let q = e.map(|v| ((v - low as f32) / 2.0).round().clamp(0.0, 127.0) as i32 * 2 + low); (q.iter().zip(e).map(|(a, b)| (*a as f32 - b).powi(2)).sum::<f32>(), q) });
            if tried[0].0 < tried[1].0 { tried[0].1 } else { tried[1].1 }
        });
        let span: [i32; 4] = std::array::from_fn(|c| whole[1][c] - whole[0][c]);
        let long = span.iter().map(|v| v * v).sum::<i32>().max(1) as f32;
        let mut wrong = 0;
        let steps = t.map(|q| {
            let s = (0..4).map(|c| (q[c] as i32 - whole[0][c]) * span[c]).sum::<i32>() as f32 / long;
            let k = (s * 15.0).round().clamp(0.0, 15.0) as usize;
            wrong += (0..4).map(|c| (((64 - STEPS[k]) * whole[0][c] + STEPS[k] * whole[1][c] + 32 >> 6) - q[c] as i32).pow(2)).sum::<i32>();
            k
        });
        if wrong < best.0 {
            // (The first step has a bit less: its half of the line must be the first.)
            let turned = steps[0] > 7;
            let (a, b) = if turned { (whole[1], whole[0]) } else { (whole[0], whole[1]) };
            let (mut bits, mut at) = (1u128 << 6, 7);
            let mut put = |v: usize, n: u32| { bits |= (v as u128) << at; at += n; };
            (0..4).for_each(|c| { put(a[c] as usize >> 1, 7); put(b[c] as usize >> 1, 7); });
            put(a[0] as usize & 1, 1);
            put(b[0] as usize & 1, 1);
            for (k, s) in steps.iter().enumerate() {
                put(if turned { 15 - s } else { *s }, if k == 0 { 3 } else { 4 });
            }
            best = (wrong, bits);
        }
        if turn == 1 || wrong < 64 {
            break;
        }
        // The ends that suit those steps the best (least squares).
        let (mut aa, mut ab, mut bb, mut ax, mut bx) = (0f32, 0f32, 0f32, [0f32; 4], [0f32; 4]);
        for (q, k) in p.iter().zip(steps) {
            let b = STEPS[k] as f32 / 64.0;
            let a = 1.0 - b;
            (aa, ab, bb) = (aa + a * a, ab + a * b, bb + b * b);
            (0..4).for_each(|c| { ax[c] += a * q[c]; bx[c] += b * q[c]; });
        }
        let det = aa * bb - ab * ab;
        if det.abs() < 1e-4 {
            break;
        }
        ends = [std::array::from_fn(|c| ((ax[c] * bb - bx[c] * ab) / det).clamp(0.0, 255.0)), std::array::from_fn(|c| ((bx[c] * aa - ax[c] * ab) / det).clamp(0.0, 255.0))];
    }
    best.1
}

#[cfg(test)]
mod tests {
    use super::*;

    /// What the GPU reads in a block of mode 6.
    fn read(bits: u128) -> [[u8; 4]; 16] {
        assert_eq!(bits & 127, 64, "mode 6");
        let mut at = 7;
        let mut get = |n: u32| { let v = (bits >> at) as i32 & ((1 << n) - 1); at += n; v };
        let mut e = [[0i32; 4]; 2];
        (0..4).for_each(|c| (0..2).for_each(|k| e[k][c] = get(7) * 2));
        (0..2).for_each(|k| { let low = get(1); e[k].iter_mut().for_each(|v| *v += low); });
        std::array::from_fn(|k| { let s = STEPS[get(if k == 0 { 3 } else { 4 }) as usize]; std::array::from_fn(|c| ((64 - s) * e[0][c] + s * e[1][c] + 32 >> 6) as u8) })
    }

    /// Every file is there and whole, and what is squeezed looks like what it was.
    #[test]
    fn shops_are_sound() {
        for set in SETS {
            let all = set.map(|f| image::load_from_memory(f).expect("shops"));
            for (i, layers) in all.iter().zip([8, 8, 8, 3]) {
                assert_eq!((i.width(), i.height()), (SIDE as u32, SIDE as u32 * layers));
            }
            set.iter().for_each(|f| assert!(f.len() < 24 << 20));
        }
        let wall = image::load_from_memory(SETS[0][0]).unwrap().into_rgba8();
        let t: Vec<[u8; 4]> = wall.as_raw().as_chunks::<4>().0[..SIDE * SIDE].to_vec();
        let start = std::time::Instant::now();
        let squeezed = texels_bc7(&t, SIDE);
        let spent = start.elapsed();
        let mut wrong = 0f64;
        for (b, bits) in squeezed.as_chunks::<16>().0.iter().enumerate() {
            let (x, y) = (b % (SIDE / 4) * 4, b / (SIDE / 4) * 4);
            for (k, q) in read(u128::from_le_bytes(*bits)).iter().enumerate() {
                let was = t[(y + k / 4) * SIDE + x + k % 4];
                assert!(q[3] > 252);
                wrong += (0..3).map(|c| (q[c] as f64 - was[c] as f64).powi(2)).sum::<f64>();
            }
        }
        let loss = 10.0 * (255.0 * 255.0 / (wrong / (SIDE * SIDE * 3) as f64)).log10();
        println!("{loss:.1} dB, {spent:?} a picture");
        assert!(loss > 34.0, "{loss}");
        assert_eq!(read(bc7(&[[255, 0, 128, 255]; 16]))[5][3], 255);
    }
}
