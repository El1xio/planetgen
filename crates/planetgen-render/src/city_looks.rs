//! Matters of the great cities, ready when they are first needed: walls, roofs, plating and pipes. Most
//! are modelled and cast in Blender (tools/ville/matieres) and come from matieres.bin, with their grain
//! from a step away. The GPU draws the others: city_looks.wgsl builds the relief of a tile,
//! city_looks_finish.wgsl weathers it and derives the light and the slopes. city_looks_shrink.wgsl makes
//! the smaller sizes of all.

use planetgen_core::{pipelines, turns};

use crate::flora_city::Style;

const DRAW: &str = include_str!("shaders/city_looks.wgsl");
const FINISH: &str = include_str!("shaders/city_looks_finish.wgsl");
const SHRINK: &str = include_str!("shaders/city_looks_shrink.wgsl");
const HALVE: &str = include_str!("shaders/city_looks_halve.wgsl");

/// "MAT2", how many; for each its tile, three lengths, three pictures (a, b, relief in grey), first row at the foot.
/// From `CLOSE` on, the grain of the matters seen from a step away: a single picture.
static CAST: &[u8] = include_bytes!("assets/matieres.bin");

/// The tiles a style has of its own, in place of the same ones there.
fn own(style: Style) -> Option<&'static [u8]> {
    match style {
        Style::Cleft => None,
        Style::Carried => Some(include_bytes!("assets/matieres-beton.bin")),
        Style::Racks => Some(include_bytes!("assets/matieres-neon.bin")),
        Style::Yards => Some(include_bytes!("assets/matieres-consortium.bin")),
        Style::Panes => Some(include_bytes!("assets/matieres-verre.bin")),
        Style::Shells => Some(include_bytes!("assets/matieres-utopie.bin")),
        Style::Steel => Some(include_bytes!("assets/matieres-acier.bin")),
    }
}

/// All those of a style.
fn cast_for(style: Style) -> Vec<(u32, [Vec<u8>; 3])> {
    let own = own(style).map_or_else(Vec::new, |f| cast(f, &[]));
    let had: Vec<u32> = own.iter().map(|c| c.0).collect();
    let signs = if style == Style::Racks { signs() } else { Vec::new() };
    // (Only these have shop windows: `STALL` in tools/ville/recettes_neon.py.)
    let shops = if matches!(style, Style::Racks | Style::Panes | Style::Steel) { shops(CLOSE + GRAINS + signs.len() as u32) } else { Vec::new() };
    own.into_iter().chain(cast(CAST, &had)).chain(signs).chain(shops).collect()
}

const CLOSE: u32 = 100;
/// Stone, concrete, metal.
const GRAINS: u32 = 3;

/// After the grains, for the racks alone: the letters of their signs, then four sheets of ads (tools/ville/enseignes.py).
fn signs() -> Vec<(u32, [Vec<u8>; 3])> {
    let read = |p: &[u8]| image::load_from_memory_with_format(p, image::ImageFormat::Png).expect("signs").into_rgba8().into_raw();
    let all = [read(include_bytes!("assets/enseignes-lettres.png")), read(include_bytes!("assets/enseignes-pubs.png"))].concat();
    all.chunks_exact((SIDE * SIDE * 4) as usize).zip(CLOSE + GRAINS..).map(|(t, k)| (k, [t.to_vec(), Vec::new(), Vec::new()])).collect()
}

/// The shops of ground_city_shops.wgsl (tools/ville/etals.py): twenty walls, twenty of what stands before them, cut out, six sheets of signs.
fn shops(first: u32) -> Vec<(u32, [Vec<u8>; 3])> {
    let read = |p: &[u8]| image::load_from_memory(p).expect("shops").into_rgba8().into_raw();
    let mut before = read(include_bytes!("assets/etals-devants.jpg"));
    let mask = image::load_from_memory(include_bytes!("assets/etals-masque.png")).expect("shops").into_luma8().into_raw();
    before.chunks_exact_mut(4).zip(mask).for_each(|(t, a)| t[3] = a);
    let all = [read(include_bytes!("assets/etals-fonds.jpg")), before, read(include_bytes!("assets/etals-enseignes.jpg"))].concat();
    all.chunks_exact((SIDE * SIDE * 4) as usize).zip(first..).map(|(t, k)| (k, [t.to_vec(), Vec::new(), Vec::new()])).collect()
}

/// The tiles that were cast, their texels; not those of `but`.
fn cast(file: &[u8], but: &[u32]) -> Vec<(u32, [Vec<u8>; 3])> {
    let word = |at: usize| u32::from_le_bytes(file[at..at + 4].try_into().unwrap());
    assert_eq!(&file[..4], b"MAT2", "matieres.bin");
    let mut at = 8;
    (0..word(4))
        .filter_map(|_| {
            let (layer, a, b, h) = (word(at), word(at + 4) as usize, word(at + 8) as usize, word(at + 12) as usize);
            let from = at + 16;
            at = from + a + b + h;
            if but.contains(&layer) {
                return None;
            }
            let texels = |p: &[u8], grey: bool| {
                if p.is_empty() {
                    return Vec::new();
                }
                let i = image::load_from_memory_with_format(p, image::ImageFormat::Png).expect("matieres.bin");
                assert_eq!((i.width(), i.height()), (SIDE, SIDE), "matieres.bin");
                if grey { i.into_luma8().into_raw() } else { i.into_rgba8().into_raw() }
            };
            // (Both at once: most of the time goes there.)
            let both = std::thread::scope(|s| {
                let first = s.spawn(|| texels(&file[from..from + a], false));
                let second = texels(&file[from + a..from + a + b], false);
                [first.join().expect("matieres.bin"), second, texels(&file[from + a + b..at], true)]
            });
            Some((layer, both))
        })
        .collect()
}

/// Texels a side of each tile, and tiles (as in the shaders).
const SIDE: u32 = 1024;
/// The last two: what hangs on the walls, what stands on the roofs (ground_city_relief.wgsl).
pub const LAYERS: u32 = 13;

/// `a`: tone (0.5: neutral), ambient occlusion, roughness, glass.
/// `b`: slope (-dh/du, -dh/dv in m/m, 0.5: flat), metal, a number of each window's own.
#[derive(Clone)]
pub struct CityLooks {
    pub a: wgpu::TextureView,
    pub b: wgpu::TextureView,
    /// Stone, concrete, metal from a step away, 2 m a side: slope, tone, roughness, all about a half.
    pub close: wgpu::TextureView,
    /// How far each place stands out: 0 a metre behind the face of the wall, 1 0.9 m before it.
    pub relief: wgpu::TextureView,
}

/// The face of the wall, in there.
const FACE: u8 = 134;

/// A picture and all its smaller sizes, each the mean of the one before.
fn shrunk(first: Vec<u8>) -> Vec<Vec<u8>> {
    let mut all = vec![first];
    let mut side = SIDE as usize;
    while side > 1 {
        let from = &all[all.len() - 1];
        let at = |x: usize, y: usize| from[y * side + x] as u32;
        let half = side / 2;
        let next = (0..half * half).map(|i| { let (x, y) = (i % half * 2, i / half * 2); ((at(x, y) + at(x + 1, y) + at(x, y + 1) + at(x + 1, y + 1) + 2) / 4) as u8 }).collect();
        all.push(next);
        side = half;
    }
    all
}

impl CityLooks {
    pub fn new(device: &wgpu::Device, queue: &wgpu::Queue, style: Style) -> CityLooks {
        Self::from(device, queue, [DRAW, FINISH, SHRINK], cast_for(style))
    }

    fn from(device: &wgpu::Device, queue: &wgpu::Queue, [draw, finish, shrink]: [&str; 3], cast: Vec<(u32, [Vec<u8>; 3])>) -> CityLooks {
        let mips = SIDE.ilog2() + 1;
        let tex = |label, layers, mips, format, usage| {
            let size = wgpu::Extent3d { width: SIDE, height: SIDE, depth_or_array_layers: layers };
            let usage = usage | wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING;
            device.create_texture(&wgpu::TextureDescriptor { label: Some(label), size, mip_level_count: mips, sample_count: 1, dimension: wgpu::TextureDimension::D2, format, usage, view_formats: &[] })
        };
        let kept = |label| tex(label, LAYERS, mips, wgpu::TextureFormat::Rgba8Unorm, wgpu::TextureUsages::COPY_SRC | wgpu::TextureUsages::COPY_DST);
        let (a, b) = (kept("city looks a"), kept("city looks b"));
        let grains = cast.iter().map(|c| c.0 + 1).max().map_or(GRAINS, |k| k.saturating_sub(CLOSE).max(GRAINS));
        let close = tex("city grain", grains, mips, wgpu::TextureFormat::Rgba8Unorm, wgpu::TextureUsages::COPY_DST);
        let array = wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() };
        let levels = |t: &wgpu::Texture| -> Vec<_> { (0..mips).map(|k| t.create_view(&wgpu::TextureViewDescriptor { base_mip_level: k, mip_level_count: Some(1), ..array.clone() })).collect() };
        let (la, lb) = (levels(&a), levels(&b));
        // The relief and the stuff of one tile, drawn over for the next.
        let work = |label, format| tex(label, 1, 1, format, wgpu::TextureUsages::empty()).create_view(&Default::default());
        let relief = work("city relief", wgpu::TextureFormat::R32Float);
        let stuff = work("city stuff", wgpu::TextureFormat::Rgba16Float);
        let marks = work("city marks", wgpu::TextureFormat::Rgba16Float);

        let program = |label: &'static str, text: &str, entry: &str| {
            let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(text.into()) });
            pipelines::compute(device, label, text, &module, None, entry)
        };
        let (draw, finish, shrink, halve) = std::thread::scope(|s| {
            let draw = s.spawn(|| program("city-looks-draw", draw, "draw"));
            let finish = s.spawn(|| program("city-looks-finish", finish, "finish"));
            let halve = s.spawn(|| program("city-looks-halve", HALVE, "halve"));
            let shrink = program("city-looks-shrink", shrink, "shrink");
            (draw.join().expect("city looks"), finish.join().expect("city looks"), shrink, halve.join().expect("city looks"))
        });
        let run = |enc: &mut wgpu::CommandEncoder, p: &wgpu::ComputePipeline, r: &[wgpu::BindingResource], n: [u32; 3]| {
            let entries: Vec<_> = r.iter().enumerate().map(|(k, r)| wgpu::BindGroupEntry { binding: k as u32, resource: r.clone() }).collect();
            let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("city looks"), layout: &p.get_bind_group_layout(0), entries: &entries });
            let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("city looks"), timestamp_writes: None });
            pass.set_pipeline(p);
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(n[0], n[1], n[2]);
        };
        let view = wgpu::BindingResource::TextureView;
        let encoder = || device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("city looks") });
        // A submission for each tile: none keeps the GPU from the screen for long.
        for layer in (0..LAYERS).filter(|l| cast.iter().all(|c| c.0 != *l)) {
            use wgpu::util::DeviceExt;
            let which = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("which city look"), contents: bytemuck::bytes_of(&[layer, 0, 0, 0]), usage: wgpu::BufferUsages::UNIFORM });
            let mut enc = encoder();
            run(&mut enc, &draw, &[view(&relief), view(&stuff), view(&marks), which.as_entire_binding()], [SIDE / 8, SIDE / 8, 1]);
            run(&mut enc, &finish, &[view(&relief), view(&stuff), view(&marks), view(&la[0]), view(&lb[0]), which.as_entire_binding()], [SIDE / 8, SIDE / 8, 1]);
            turns::submit(queue, enc.finish());
        }
        // (Those the GPU draws are taken as flat.)
        let size = wgpu::Extent3d { width: SIDE, height: SIDE, depth_or_array_layers: LAYERS };
        let relief_ = device.create_texture(&wgpu::TextureDescriptor { label: Some("city heights"), size, mip_level_count: mips, sample_count: 1, dimension: wgpu::TextureDimension::D2, format: wgpu::TextureFormat::R8Unorm, usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::COPY_DST, view_formats: &[] });
        for layer in 0..LAYERS {
            let first = cast.iter().find(|c| c.0 == layer).map_or_else(|| vec![FACE; (SIDE * SIDE) as usize], |c| c.1[2].clone());
            for (k, texels) in shrunk(first).iter().enumerate() {
                let side = SIDE >> k;
                let to = wgpu::TexelCopyTextureInfo { mip_level: k as u32, origin: wgpu::Origin3d { x: 0, y: 0, z: layer }, ..relief_.as_image_copy() };
                queue.write_texture(to, texels, wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(side), rows_per_image: Some(side) }, wgpu::Extent3d { width: side, height: side, depth_or_array_layers: 1 });
            }
        }
        for (layer, texels) in &cast {
            let (at, to) = if *layer >= CLOSE { (layer - CLOSE, [&close, &close]) } else { (*layer, [&a, &b]) };
            for (t, from) in to.into_iter().zip(texels).filter(|t| !t.1.is_empty()) {
                let to = wgpu::TexelCopyTextureInfo { origin: wgpu::Origin3d { x: 0, y: 0, z: at }, ..t.as_image_copy() };
                queue.write_texture(to, from, wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(SIDE * 4), rows_per_image: Some(SIDE) }, wgpu::Extent3d { width: SIDE, height: SIDE, depth_or_array_layers: 1 });
            }
        }
        let mut enc = encoder();
        for k in 0..mips as usize - 1 {
            let g = (SIDE >> (k + 1)).div_ceil(8);
            run(&mut enc, &shrink, &[view(&la[k]), view(&lb[k]), view(&la[k + 1]), view(&lb[k + 1])], [g, g, LAYERS]);
        }
        // (Plain means: the grain fades into its own middle grey.)
        let lc = levels(&close);
        for k in 0..mips as usize - 1 {
            let g = (SIDE >> (k + 1)).div_ceil(8);
            run(&mut enc, &halve, &[view(&lc[k]), view(&lc[k + 1])], [g, g, grains]);
        }
        turns::submit(queue, enc.finish());
        CityLooks { a: a.create_view(&array), b: b.create_view(&array), close: close.create_view(&array), relief: relief_.create_view(&array) }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [DRAW, FINISH, SHRINK, HALVE] {
            let m = wgsl::parse_str(text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(text));
            }
        }
    }

    #[test]
    fn cast_tiles_are_whole() {
        let all = cast(CAST, &[]);
        // (The shaders draw no other.)
        assert!((0..LAYERS).all(|l| [7, 8, 10].contains(&l) || all.iter().any(|c| c.0 == l)));
        for (layer, both) in all.into_iter().chain(Style::ALL.into_iter().filter_map(own).flat_map(|f| cast(f, &[]))) {
            assert!(layer < LAYERS || (CLOSE..CLOSE + GRAINS).contains(&layer));
            if layer >= CLOSE {
                let mean = |c: usize| both[0].iter().skip(c).step_by(4).map(|&v| v as f64).sum::<f64>() / (SIDE * SIDE) as f64 / 255.0;
                assert!((0..4).all(|c| (mean(c) - 0.5).abs() < 0.02), "grain {layer}");
                continue;
            }
            assert_eq!(both[2].len(), (SIDE * SIDE) as usize, "relief of {layer}");
            if layer >= LAYERS - 2 {
                continue;
            }
            // Neutral on the whole, flat on the whole, panes that let the light of a room through.
            let mean = |k: usize, c: usize| both[k].iter().skip(c).step_by(4).map(|&v| v as f64).sum::<f64>() / (SIDE * SIDE) as f64 / 255.0;
            assert!((0.42..0.58).contains(&mean(0, 0)), "tone of {layer}: {}", mean(0, 0));
            assert!((mean(1, 0) - 0.5).abs() < 0.02 && (mean(1, 1) - 0.5).abs() < 0.02, "slopes of {layer}");
        }
    }

    /// Writes a PNG as it is, not compressed: enough to look at.
    fn png(path: &std::path::Path, side: usize, rgb: &[u8]) {
        let crc = |b: &[u8]| !b.iter().fold(!0u32, |c, &x| (0..8).fold(c ^ x as u32, |c, _| (c >> 1) ^ (0xEDB8_8320 & (c & 1).wrapping_neg())));
        let mut raw = Vec::with_capacity((side * 3 + 1) * side);
        for row in rgb.chunks_exact(side * 3) {
            raw.push(0);
            raw.extend_from_slice(row);
        }
        let mut z = vec![0x78, 1];
        let n = raw.len().div_ceil(65535);
        for (k, c) in raw.chunks(65535).enumerate() {
            z.push((k + 1 == n) as u8);
            z.extend_from_slice(&(c.len() as u16).to_le_bytes());
            z.extend_from_slice(&(!(c.len() as u16)).to_le_bytes());
            z.extend_from_slice(c);
        }
        let (s1, s2) = raw.iter().fold((1u32, 0u32), |(a, b), &x| { let a = (a + x as u32) % 65521; (a, (b + a) % 65521) });
        z.extend_from_slice(&(s2 << 16 | s1).to_be_bytes());
        let mut out = b"\x89PNG\r\n\x1a\n".to_vec();
        let mut put = |kind: &[u8], data: &[u8]| {
            let all = [kind, data].concat();
            out.extend_from_slice(&(data.len() as u32).to_be_bytes());
            out.extend_from_slice(&all);
            out.extend_from_slice(&crc(&all).to_be_bytes());
        };
        let w = (side as u32).to_be_bytes();
        put(b"IHDR", &[&w[..], &w[..], &[8, 2, 0, 0, 0]].concat());
        put(b"IDAT", &z);
        put(b"IEND", &[]);
        std::fs::write(path, out).unwrap();
    }

    /// One size of a texture, all its tiles.
    fn read(gpu: &planetgen_core::Gpu, t: &wgpu::Texture, mip: u32) -> Vec<u8> {
        let side = SIDE >> mip;
        let row = (side * 4).next_multiple_of(256);
        let buf = gpu.device.create_buffer(&wgpu::BufferDescriptor { label: None, size: (row * side * LAYERS) as u64, usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ, mapped_at_creation: false });
        let mut enc = gpu.device.create_command_encoder(&Default::default());
        let to = wgpu::TexelCopyBufferInfo { buffer: &buf, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(side) } };
        enc.copy_texture_to_buffer(wgpu::TexelCopyTextureInfo { mip_level: mip, ..t.as_image_copy() }, to, wgpu::Extent3d { width: side, height: side, depth_or_array_layers: LAYERS });
        gpu.queue.submit([enc.finish()]);
        buf.slice(..).map_async(wgpu::MapMode::Read, |r| r.unwrap());
        gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        let all = buf.slice(..).get_mapped_range().unwrap().to_vec();
        all.chunks_exact(row as usize).flat_map(|r| r[..side as usize * 4].to_vec()).collect()
    }

    /// Writes to the folder CITY_OUT, for each tile, lit pictures by day and by night, 2 x 2 tiles,
    /// and the bare channels (needs a GPU). CITY_SRC: folder of the shaders, to try them without
    /// building again. CITY_STYLE: Yards... CITY_ONLY: the tiles wanted. CITY_MIP: the size.
    #[test]
    #[ignore]
    fn show_the_tiles() {
        const NAMES: [&str; 13] = ["30_piers", "31_plates", "32_stone", "33_bands", "34_roof", "35_deck", "36_shell", "37_trim", "38_machine", "39_under", "40_hull", "41_fittings", "42_roofs"];
        // Colours close to those the city gives them.
        const HUES: [[f32; 3]; 13] = [[0.62, 0.55, 0.46], [0.42, 0.40, 0.37], [0.64, 0.58, 0.50], [0.50, 0.47, 0.43], [0.50, 0.46, 0.40], [0.52, 0.48, 0.43], [0.50, 0.47, 0.44], [0.30, 0.22, 0.14], [0.34, 0.33, 0.32], [0.24, 0.23, 0.22], [0.50, 0.30, 0.16], [0.42, 0.41, 0.39], [0.42, 0.41, 0.39]];
        let env = |k| std::env::var(k).ok();
        let out = std::path::PathBuf::from(env("CITY_OUT").unwrap());
        std::fs::create_dir_all(&out).unwrap();
        let text = |name: &str, or: &str| env("CITY_SRC").map_or(or.to_string(), |d| std::fs::read_to_string(format!("{d}/{name}.wgsl")).unwrap());
        let texts = [text("city_looks", DRAW), text("city_looks_finish", FINISH), text("city_looks_shrink", SHRINK)];
        let tiles = || cast_for(Style::ALL.into_iter().find(|s| env("CITY_STYLE").is_some_and(|e| e == format!("{s:?}"))).unwrap_or(Style::Cleft));
        let gpu = planetgen_core::Gpu::headless().unwrap();
        let t0 = std::time::Instant::now();
        let wait = || gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        let l = CityLooks::from(&gpu.device, &gpu.queue, [&texts[0], &texts[1], &texts[2]], tiles());
        wait();
        let t1 = std::time::Instant::now();
        CityLooks::from(&gpu.device, &gpu.queue, [&texts[0], &texts[1], &texts[2]], tiles());
        wait();
        println!("first {:?}, again {:?}", t1 - t0, t1.elapsed());
        let mip: u32 = env("CITY_MIP").map_or(0, |m| m.parse().unwrap());
        let side = (SIDE >> mip) as usize;
        let (a, b) = (read(&gpu, l.a.texture(), mip), read(&gpu, l.b.texture(), mip));
        for (k, name) in NAMES.iter().enumerate() {
            if env("CITY_ONLY").is_some_and(|o| !o.split(',').any(|w| name.starts_with(w))) {
                continue;
            }
            let cut = k * side * side * 4..(k + 1) * side * side * 4;
            let (a, b) = (&a[cut.clone()], &b[cut]);
            let mut mean = [0f64; 8];
            for c in 0..4 {
                mean[c] = a.iter().skip(c).step_by(4).map(|&v| v as f64 / 255.0).sum::<f64>() / (side * side) as f64;
                mean[c + 4] = b.iter().skip(c).step_by(4).map(|&v| v as f64 / 255.0).sum::<f64>() / (side * side) as f64;
            }
            println!("{name}: tone {:.3} light {:.3} rough {:.3} glass {:.3} | slope {:.3} {:.3} metal {:.3}", mean[0], mean[1], mean[2], mean[3], mean[4], mean[5], mean[6]);
            let lit = |night: bool| -> Vec<u8> {
                let n = side * 2;
                let mut rgb = vec![0u8; n * n * 3];
                let unit = |v: [f32; 3]| { let l = v.iter().map(|x| x * x).sum::<f32>().sqrt(); v.map(|x| x / l) };
                let sun = unit([-0.75, 0.62, 0.62]);
                let half = unit([sun[0], sun[1], sun[2] + 1.0]);
                for y in 0..n {
                    for x in 0..n {
                        // v runs up.
                        let i = ((n - 1 - y) % side * side + x % side) * 4;
                        let f = |v: u8| v as f32 / 255.0;
                        let (tone, light, rough, glass) = (f(a[i]), f(a[i + 1]), f(a[i + 2]), f(a[i + 3]));
                        let normal = unit([(f(b[i]) - 0.5) * 2.0, (f(b[i + 1]) - 0.5) * 2.0, 1.0]);
                        let dot = |p: [f32; 3], q: [f32; 3]| p.iter().zip(q).map(|(a, b)| a * b).sum::<f32>().max(0.0);
                        let (metal, own) = (f(b[i + 2]), f(b[i + 3]));
                        let shine = 2.0 / (rough.powi(4)).max(0.002) - 1.9;
                        let gloss = dot(normal, half).powf(shine) * (shine + 2.0) * 0.12;
                        for c in 0..3 {
                            let base = HUES[k][c] * tone * 2.0 * (1.0 - glass) + 0.03 * glass;
                            let sunlight = [3.0, 2.6, 2.1][c] * if night { 0.0 } else { light.powf(0.7) };
                            let sky = [0.42, 0.50, 0.64][c] * (0.75 + 0.25 * normal[1]) * light * if night { 0.05 } else { 1.0 };
                            let spec = 0.04 * (1.0 - metal) + base * metal;
                            let mut v = base * (1.0 - 0.8 * metal) * (dot(normal, sun) * sunlight + sky) + spec * (gloss * sunlight + 1.2 * sky);
                            v += glass * sky * 0.18;
                            if night && own < 0.45 { v += glass * [1.0, 0.62, 0.28][c] * (0.4 + 1.6 * own); }
                            let v = v * 0.80;
                            let film = (v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14);
                            rgb[(y * n + x) * 3 + c] = (film.clamp(0.0, 1.0).powf(1.0 / 2.2) * 255.0) as u8;
                        }
                    }
                }
                rgb
            };
            png(&out.join(format!("{name}_day.png")), side * 2, &lit(false));
            png(&out.join(format!("{name}_night.png")), side * 2, &lit(true));
            // Tone, light, roughness, glass over slope, slope, metal, number.
            let n = side * 4;
            let mut raw = vec![0u8; n * n * 3];
            for y in 0..side * 2 {
                for x in 0..n {
                    let (from, c) = (if y < side { a } else { b }, x / side);
                    let v = from[((side - 1 - y % side) * side + x % side) * 4 + c];
                    raw[(y * n + x) * 3..][..3].fill(v);
                }
            }
            png(&out.join(format!("{name}_raw.png")), n, &raw);
        }
    }
}
