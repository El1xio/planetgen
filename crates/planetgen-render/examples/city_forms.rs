//! Draws the meshes of the cities to PNG files, to judge them without the planet.
//! cargo run --release -p planetgen-render --example city_forms -- "kind=0 lod=0 yaw=30 pitch=35 dist=200 mode=lit o=a.png" ...
//! kind: 0-23, `all` in a row, or `town` (a district). mode: lit, ao, uv, normal, back (faces seen
//! from behind in magenta), clay. Also at=x,y,z (looked at, metres), size, sun=yaw,height, fov.

use glam::{Mat4, Vec3, vec3};
use planetgen_render::flora_city::{CityForm, Style, meshes, natural};
use wgpu::util::DeviceExt;

const SHADER: &str = r#"
struct U { view: mat4x4f, light: mat4x4f, eye: vec4f, sun: vec4f, more: vec4f }
@group(0) @binding(0) var<uniform> u: U;
@group(0) @binding(1) var shadow: texture_depth_2d;
@group(0) @binding(2) var cmp: sampler_comparison;
struct In { @location(0) pos: vec3f, @location(1) normal: vec3f, @location(2) part: vec2f, @location(3) uv: vec2f,
    @location(4) at: vec4f, @location(5) look: vec4f }
struct Out { @builtin(position) clip: vec4f, @location(0) w: vec3f, @location(1) n: vec3f, @location(2) part: vec2f, @location(3) uv: vec2f,
    @location(4) tint: f32 }
fn place(i: In) -> array<vec3f, 2> {
    let s = sin(i.look.x); let c = cos(i.look.x);
    let p = i.pos * vec3f(i.at.w, i.look.y, i.at.w);
    return array<vec3f, 2>(vec3f(c * p.x + s * p.z, p.y, -s * p.x + c * p.z) + i.at.xyz, vec3f(c * i.normal.x + s * i.normal.z, i.normal.y, -s * i.normal.x + c * i.normal.z));
}
@vertex fn vs(i: In) -> Out {
    var o: Out;
    let q = place(i);
    o.w = q[0]; o.n = q[1]; o.part = i.part; o.tint = i.look.z;
    let wall = (i.part.x < 33.5) || abs(i.part.x - 39.0) < 0.5;
    o.uv = i.uv * vec2f(i.at.w, select(i.at.w, i.look.y, wall));
    o.clip = u.view * vec4f(o.w, 1.0);
    return o;
}
@vertex fn thrown(i: In) -> @builtin(position) vec4f { return u.light * vec4f(place(i)[0], 1.0); }
fn h2(p: vec2f) -> f32 { return fract(sin(dot(floor(p), vec2f(12.98, 78.23))) * 43758.5); }
fn noise(p: vec2f) -> f32 {
    let f = fract(p); let k = f * f * (3.0 - 2.0 * f);
    return mix(mix(h2(p), h2(p + vec2f(1.0, 0.0)), k.x), mix(h2(p + vec2f(0.0, 1.0)), h2(p + 1.0), k.x), k.y);
}
// 1 within a stripe [a, b] of a period, softened by the pixel.
fn band(x: f32, period: f32, a: f32, b: f32) -> f32 {
    let w = fwidth(x) / period;
    let f = fract(x / period);
    let s = smoothstep(a / period - w, a / period + w, f) * (1.0 - smoothstep(b / period - w, b / period + w, f));
    return mix(s, (b - a) / period, smoothstep(0.25, 0.7, w));
}
fn matter(m: f32, uv: vec2f) -> vec4f {
    let grime = 0.75 + 0.35 * noise(uv * 0.11) + 0.15 * (noise(uv * vec2f(1.3, 0.12)) - 0.5);
    var c = vec3f(0.42, 0.385, 0.34);
    var g = 0.0;
    if (m < 30.5) { g = band(uv.x, 3.0, 0.9, 2.1) * band(uv.y, 4.0, 0.6, 3.6); }
    else if (m < 31.5) { c = vec3f(0.36, 0.345, 0.32); g = band(uv.y, 8.0, 5.0, 6.4) * band(uv.x, 4.0, 0.3, 3.7); c *= 1.0 - 0.35 * band(uv.x, 8.0, 0.0, 0.15) - 0.3 * band(uv.y, 4.0, 0.0, 0.12); c *= 0.9 + 0.2 * h2(uv / 8.0); }
    else if (m < 32.5) { c = vec3f(0.47, 0.435, 0.385); c *= 1.0 - 0.3 * max(band(uv.y, 4.0, 0.0, 0.1), band(uv.x + 4.0 * floor(uv.y / 4.0) * 0.5, 8.0, 0.0, 0.1)); }
    else if (m < 33.5) { g = band(uv.y, 4.0, 1.2, 3.0) * band(uv.x, 2.0, 0.15, 1.85); }
    else if (m < 34.5) { c = vec3f(0.40, 0.375, 0.335); c *= 0.86 + 0.28 * h2(uv / vec2f(6.0, 4.0)); c *= 1.0 - 0.35 * max(band(uv.x, 6.0, 0.0, 0.12), band(uv.y, 4.0, 0.0, 0.12)); }
    else if (m < 35.5) { c = vec3f(0.52, 0.485, 0.43); c *= 1.0 - 0.2 * max(band(uv.x, 6.0, 0.0, 0.1), band(uv.y, 6.0, 0.0, 0.1)); }
    else if (m < 36.5) { c = vec3f(0.45, 0.425, 0.39); c *= 0.92 + 0.16 * h2(uv / vec2f(5.0, 10.0)); c *= 1.0 - 0.35 * max(band(uv.x, 5.0, 0.0, 0.14), band(uv.y, 10.0, 0.0, 0.14)); }
    else if (m < 37.5) { c = vec3f(0.19, 0.165, 0.14); }
    else if (m < 38.5) { c = vec3f(0.27, 0.255, 0.235) * (1.0 - 0.5 * band(uv.y, 1.0, 0.0, 0.4)); }
    else if (m < 39.5) { c = vec3f(0.25, 0.235, 0.22) * (0.8 + 0.4 * h2(uv / 4.0)); }
    else if (m < 40.5) { c = vec3f(0.42, 0.20, 0.13); }
    else if (m > 42.5) { return vec4f(0.012, 0.028, 0.034, 1.0); }
    else if (m > 41.5) { return vec4f(1.6, 2.6, 4.0, -1.0); }
    else { return vec4f(4.0, 3.4, 2.4, -1.0); }
    return vec4f(mix(c * grime, vec3f(0.055, 0.06, 0.07), g), g);
}
fn sky(d: vec3f) -> vec3f { return mix(vec3f(0.62, 0.68, 0.74), vec3f(0.25, 0.38, 0.62), smoothstep(0.0, 0.6, d.y)); }
@fragment fn fs(i: Out, @builtin(front_facing) front: bool) -> @location(0) vec4f {
    let v = normalize(u.eye.xyz - i.w);
    var n = normalize(i.n);
    let mode = u.more.x;
    if (mode == 4.0) { return vec4f(select(vec3f(1.0, 0.0, 1.0), vec3f(0.3 + 0.5 * abs(n.y)), front), 1.0); }
    if (mode == 3.0) { return vec4f(pow(n * 0.5 + 0.5, vec3f(2.2)), 1.0); }
    if (mode == 1.0) { return vec4f(vec3f(pow(i.part.y, 2.2)), 1.0); }
    let id = i.part.x - 30.0;
    if (mode == 2.0) {
        let k = (floor(i.uv.x / 4.0) + floor(i.uv.y / 4.0)) % 2.0;
        let t = vec3f(fract(id * 0.37 + 0.2), fract(id * 0.61 + 0.5), fract(id * 0.83 + 0.1));
        let first = step(fract(i.uv.x / 16.0), 0.25) * step(fract(i.uv.y / 16.0), 0.25);
        return vec4f(mix(t, vec3f(1.0), 0.3) * mix(0.35, 0.9, abs(k)) * mix(1.0, 0.3, first) , 1.0);
    }
    var a = vec4f(0.45, 0.45, 0.45, 0.0);
    if (mode != 5.0) { a = matter(i.part.x, i.uv); }
    if (a.w < 0.0) { return vec4f(a.rgb, 1.0); }
    let s = u.sun.xyz;
    let q = u.light * vec4f(i.w + n * u.more.y, 1.0);
    var lit = 0.0;
    for (var x = -1; x < 2; x++) { for (var y = -1; y < 2; y++) {
        lit += textureSampleCompareLevel(shadow, cmp, vec2f(q.x * 0.5 + 0.5, 0.5 - q.y * 0.5) + vec2f(f32(x), f32(y)) / 4096.0, q.z) / 9.0;
    } }
    let nl = max(dot(n, s), 0.0);
    let around = mix(vec3f(0.20, 0.17, 0.14), vec3f(0.42, 0.50, 0.62), n.y * 0.5 + 0.5) * 0.85;
    var c = a.rgb * i.tint * (vec3f(3.1, 2.75, 2.25) * nl * lit * mix(1.0, i.part.y, 0.15) + around * i.part.y);
    let h = normalize(s + v);
    let rough = mix(38.0, 220.0, a.w);
    c += vec3f(1.0, 0.9, 0.75) * pow(max(dot(n, h), 0.0), rough) * nl * lit * (0.25 + a.w);
    c += sky(reflect(-v, n)) * i.part.y * (0.05 + 0.75 * a.w) * pow(1.0 - max(dot(n, v), 0.0), 3.0) * 0.6;
    // Air.
    let d = distance(u.eye.xyz, i.w);
    let thick = (1.0 - exp(-d * u.more.z)) * exp(-max(i.w.y, 0.0) / 1200.0);
    c = mix(c, vec3f(0.60, 0.64, 0.68), thick);
    return vec4f(c / (1.0 + c * 0.35), 1.0);
}
"#;

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct U {
    view: [f32; 16],
    light: [f32; 16],
    eye: [f32; 4],
    sun: [f32; 4],
    more: [f32; 4],
}

/// at xyz + wide; yaw, tall, tint.
type Instance = [f32; 8];

fn one(kind: CityForm, at: Vec3, yaw: f32, grow: f32, tint: f32) -> Instance {
    let [w, t] = natural(kind);
    [at.x, at.y, at.z, w * grow, yaw, t * grow, tint, 0.0]
}

/// A PNG without a library: stored, not packed.
fn png(path: &str, w: u32, h: u32, rgb: &[u8]) -> std::io::Result<()> {
    let crc = |b: &[u8]| !b.iter().fold(!0u32, |c, &x| (0..8).fold(c ^ x as u32, |c, _| if c & 1 == 1 { 0xEDB8_8320 ^ (c >> 1) } else { c >> 1 }));
    let mut out = vec![0x89, b'P', b'N', b'G', 13, 10, 26, 10];
    let mut chunk = |tag: &[u8], body: &[u8]| {
        out.extend((body.len() as u32).to_be_bytes());
        let all = [tag, body].concat();
        out.extend(&all);
        out.extend(crc(&all).to_be_bytes());
    };
    chunk(b"IHDR", &[&w.to_be_bytes()[..], &h.to_be_bytes()[..], &[8, 2, 0, 0, 0]].concat());
    let raw: Vec<u8> = rgb.chunks((w * 3) as usize).flat_map(|r| std::iter::once(0).chain(r.iter().copied())).collect();
    let mut z = vec![0x78, 1];
    let n = raw.chunks(65535).count();
    for (k, c) in raw.chunks(65535).enumerate() {
        z.push((k + 1 == n) as u8);
        z.extend((c.len() as u16).to_le_bytes());
        z.extend((!(c.len() as u16)).to_le_bytes());
        z.extend(c);
    }
    let (a, b) = raw.iter().fold((1u32, 0u32), |(a, b), &x| { let a = (a + x as u32) % 65521; (a, (a + b) % 65521) });
    z.extend((b << 16 | a).to_be_bytes());
    chunk(b"IDAT", &z);
    chunk(b"IEND", &[]);
    std::fs::write(path, out)
}

fn rnd(a: u32, b: u32) -> f32 {
    let mut v = a.wrapping_mul(0x9E37_79B9) ^ b.wrapping_mul(0x85EB_CA6B).wrapping_add(0x1234_5677);
    v ^= v >> 15;
    v = v.wrapping_mul(0x2C1B_3C6D);
    v ^= v >> 12;
    (v >> 8) as f32 / 16_777_216.0
}

/// A district: two clusters of towers and the landmarks out of a crust of blocks, a plaza, lanes of ships.
fn town() -> Vec<(CityForm, Instance)> {
    use CityForm::*;
    const CELL: f32 = 116.0;
    let mut out = Vec::new();
    let at = |x: f32, z: f32| vec3(x * CELL, 0.0, z * CELL);
    let tall = [
        (Deco, 0.0, -5.0, 0.3), (Twin, 2.0, -4.0, 1.2), (Lantern, -2.0, -4.0, 0.7), (Arch, 1.0, -2.0, 2.2), (Needle, 0.0, -3.0, 0.4), (Strata, 4.0, -3.0, 0.9), (Fin, 3.0, -7.0, 2.6), (Cascade, -4.5, -2.5, 1.57),
        (Fin, -9.0, -14.0, 0.2), (Deco, -7.0, -15.0, 2.0), (Twin, -10.0, -16.0, 0.6), (Lantern, 9.0, -13.0, 1.9), (Needle, -8.0, -13.0, 1.0), (Deco, 12.0, -17.0, 4.1), (Arch, 10.0, -15.0, 0.4), (Needle, 11.0, -16.0, 0.4), (Strata, -13.0, -9.0, 2.0),
        (Shell, 7.0, -6.5, 0.6), (Nave, -10.0, -5.5, 0.35), (Assembly, 2.0, -15.0, 0.4),
    ];
    for &(kind, x, z, yaw) in &tall {
        out.push((kind, one(kind, at(x, z), yaw, 1.0, 1.0)));
    }
    for x in -18i32..=18 {
        for z in -26i32..=6 {
            let p = at(x as f32, z as f32);
            if tall.iter().any(|t| p.distance(at(t.1, t.2)) < natural(t.0)[0] * if natural(t.0)[0] > 300.0 { 0.5 } else { 0.36 } + 36.0) {
                continue;
            }
            let r = |k: u32| rnd((x + 500) as u32 * 1000 + (z + 500) as u32, k);
            let plaza = (x, z) == (0, 0) || (x, z) == (-3, -8) || (x, z) == (5, -10);
            let kind = if plaza { Plaza } else { [Court, Terrace, Works, Vaults][(r(0) * 4.0) as usize % 4] };
            let mut i = one(kind, p, (r(1) * 4.0).floor() * std::f32::consts::FRAC_PI_2, 0.9, 0.88 + 0.24 * r(2));
            i[5] *= if plaza { 1.111 } else { 1.06 + 0.42 * r(3) };
            out.push((kind, i));
            if r(5) < 0.3 {
                out.push((Bridge, one(Bridge, p + vec3(CELL * 0.5, 58.0 + 18.0 * r(6), 40.0 * r(7) - 20.0), 0.0, 1.0, 1.0)));
            }
        }
    }
    for (lane, (from, way, y)) in [(vec3(-700.0, 0.0, 60.0), vec3(1.0, 0.0, -0.28), 150.0f32), (vec3(-600.0, 0.0, -160.0), vec3(1.0, 0.0, 0.1), 210.0), (vec3(230.0, 0.0, 500.0), vec3(-0.12, 0.0, -1.0), 180.0)].into_iter().enumerate() {
        for i in 0..70u32 {
            let r = |k: u32| rnd(i * 7 + lane as u32 * 1000, k);
            let kind = if r(0) < 0.12 { Barge } else { Speeder };
            let p = from + way.normalize() * (i as f32 * 21.0 + 12.0 * r(1)) + vec3(0.0, y + 6.0 * r(2) + 14.0 * (i % 2) as f32, 9.0 * r(3));
            let turn = if i % 2 == 0 { 0.0 } else { std::f32::consts::PI };
            out.push((kind, one(kind, p, (-way.z).atan2(way.x) + turn, 1.0, 0.5 + r(4))));
        }
    }
    out
}

fn main() -> anyhow::Result<()> {
    let gpu = planetgen_core::Gpu::headless()?;
    let (device, queue) = (&gpu.device, &gpu.queue);
    let begun = std::time::Instant::now();
    let style = Style::ALL.into_iter().find(|s| std::env::args().any(|a| a == format!("{s:?}").to_lowercase())).unwrap_or(Style::Cleft);
    let all = planetgen_render::flora_city::all(style).map(Option::unwrap_or_default).collect::<Vec<_>>();
    println!("all 24 kinds: {:.0} ms", begun.elapsed().as_secs_f32() * 1e3);
    if std::env::args().any(|a| a == "stats") {
        for &kind in &CityForm::ALL {
            let begun = std::time::Instant::now();
            let m = meshes(kind, style);
            let ms = begun.elapsed().as_secs_f32() * 1e3;
            println!("{:9} triangles {:6} {:5} {:4}  vertices {:6} {:5} {:4}  {ms:.0} ms", format!("{kind:?}"), m[0].i.len() / 3, m[1].i.len() / 3, m[2].i.len() / 3, m[0].v.len(), m[1].v.len(), m[2].v.len());
        }
    }
    let shader = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: None, source: wgpu::ShaderSource::Wgsl(SHADER.into()) });
    let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
        label: None,
        entries: &[
            wgpu::BindGroupLayoutEntry { binding: 0, visibility: wgpu::ShaderStages::VERTEX_FRAGMENT, ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }, count: None },
            wgpu::BindGroupLayoutEntry { binding: 1, visibility: wgpu::ShaderStages::FRAGMENT, ty: wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Depth, view_dimension: wgpu::TextureViewDimension::D2, multisampled: false }, count: None },
            wgpu::BindGroupLayoutEntry { binding: 2, visibility: wgpu::ShaderStages::FRAGMENT, ty: wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Comparison), count: None },
        ],
    });
    let pipe_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: None, bind_group_layouts: &[Some(&layout)], ..Default::default() });
    let vertex = wgpu::vertex_attr_array![0 => Float32x3, 1 => Float32x3, 2 => Float32x2, 3 => Float32x2];
    let instance = wgpu::vertex_attr_array![4 => Float32x4, 5 => Float32x4];
    let pipeline = |entry: &str, color: bool, samples: u32| {
        let buffers = [
            Some(wgpu::VertexBufferLayout { array_stride: 40, step_mode: wgpu::VertexStepMode::Vertex, attributes: &vertex }),
            Some(wgpu::VertexBufferLayout { array_stride: 32, step_mode: wgpu::VertexStepMode::Instance, attributes: &instance }),
        ];
        let targets = [Some(wgpu::ColorTargetState::from(wgpu::TextureFormat::Rgba8UnormSrgb))];
        device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
            label: None,
            layout: Some(&pipe_layout),
            vertex: wgpu::VertexState { module: &shader, entry_point: Some(entry), compilation_options: Default::default(), buffers: &buffers },
            primitive: Default::default(),
            depth_stencil: Some(wgpu::DepthStencilState { format: wgpu::TextureFormat::Depth32Float, depth_write_enabled: Some(true), depth_compare: Some(wgpu::CompareFunction::LessEqual), stencil: Default::default(), bias: if color { Default::default() } else { wgpu::DepthBiasState { constant: 2, slope_scale: 2.0, clamp: 0.0 } } }),
            multisample: wgpu::MultisampleState { count: samples, ..Default::default() },
            fragment: color.then(|| wgpu::FragmentState { module: &shader, entry_point: Some("fs"), compilation_options: Default::default(), targets: &targets }),
            multiview_mask: None,
            cache: None,
        })
    };
    let (draw, cast) = (pipeline("vs", true, 4), pipeline("thrown", false, 1));
    let texture = |w: u32, h: u32, samples: u32, format: wgpu::TextureFormat| {
        device.create_texture(&wgpu::TextureDescriptor {
            label: None,
            size: wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 },
            mip_level_count: 1,
            sample_count: samples,
            dimension: wgpu::TextureDimension::D2,
            format,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | if samples == 1 { wgpu::TextureUsages::COPY_SRC | wgpu::TextureUsages::TEXTURE_BINDING } else { wgpu::TextureUsages::empty() },
            view_formats: &[],
        })
    };
    let shadow = texture(4096, 4096, 1, wgpu::TextureFormat::Depth32Float).create_view(&Default::default());
    let sampler = device.create_sampler(&wgpu::SamplerDescriptor { compare: Some(wgpu::CompareFunction::LessEqual), mag_filter: wgpu::FilterMode::Linear, min_filter: wgpu::FilterMode::Linear, ..Default::default() });

    for spec in std::env::args().skip(1).filter(|a| a.contains('=')) {
        let get = |k: &str| spec.split_whitespace().find_map(|t| t.strip_prefix(k).and_then(|t| t.strip_prefix('=')).map(str::to_string));
        let num = |k: &str, d: f32| get(k).and_then(|v| v.parse().ok()).unwrap_or(d);
        let list = |k: &str, d: Vec3| get(k).map_or(d, |v| { let v: Vec<f32> = v.split(',').map(|x| x.parse().unwrap_or(0.0)).collect(); vec3(v[0], *v.get(1).unwrap_or(&0.0), *v.get(2).unwrap_or(&0.0)) });
        let kind = get("kind").unwrap_or("0".into());
        let mut things: Vec<(CityForm, usize, Instance)> = Vec::new();
        let lod = num("lod", 0.0) as usize;
        let (mut middle, mut reach) = (Vec3::ZERO, 2600.0f32);
        if kind == "town" {
            things = town().into_iter().map(|(k, i)| (k, if get("lod").is_some() { lod } else { let d = vec3(i[0], 0.0, i[2] - 300.0).length() / if i[3] > 118.0 { 2.0 } else { 1.0 }; if d < 750.0 { 0 } else if d < 1900.0 { 1 } else { 2 } }, i)).collect();

        } else {
            let f = CityForm::ALL[kind.parse::<usize>()?];
            let [w, t] = natural(f);
            middle = vec3(0.0, t * 0.5, 0.0);
            reach = (w * 0.71).hypot(t * 0.5);
            if get("lods").is_some() {
                // The three side by side.
                for l in 0..3 {
                    things.push((f, l, one(f, vec3((l as f32 - 1.0) * w * 1.25, 0.0, 0.0), num("turn", 0.0).to_radians(), 1.0, 1.0)));
                }
                reach = (w * 2.1).hypot(t * 0.5);
            } else {
                things.push((f, lod, one(f, Vec3::ZERO, 0.0, 1.0, 1.0)));
            }
        }
        let middle_shade = middle;
        middle = list("at", middle);
        let size = num("size", 1000.0) as u32;
        let height = num("high", size as f32) as u32;
        let (yaw, pitch, fov) = (num("yaw", 30.0).to_radians(), num("pitch", 25.0).to_radians(), num("fov", 35.0).to_radians());
        let dist = num("dist", reach / (fov * 0.5).sin() * 1.02);
        let from = vec3(yaw.sin() * pitch.cos(), pitch.sin(), yaw.cos() * pitch.cos());
        let eye = get("eye").map_or(middle + from * dist, |_| list("eye", Vec3::ZERO));
        let sun_at = list("sun", vec3(-50.0, 38.0, 0.0)) * std::f32::consts::PI / 180.0;
        let sun_yaw = sun_at.x + yaw;
        let sun = vec3(sun_yaw.sin() * sun_at.y.cos(), sun_at.y.sin(), sun_yaw.cos() * sun_at.y.cos());
        let (centre, reach) = if kind == "town" { (vec3(0.0, 300.0, -900.0), 2200.0) } else { (middle_shade, reach * 1.02) };
        let light = Mat4::orthographic_rh(-reach, reach, -reach, reach, 0.0, reach * 2.0) * Mat4::look_at_rh(centre + sun * reach, centre, Vec3::Y);
        let far = (eye - centre).length() + reach * 2.0;
        let near = num("near", ((eye - centre).length() - reach * 1.5).max(0.02 * dist).max(1.0));
        let view = Mat4::perspective_rh(fov, size as f32 / height as f32, near, far) * Mat4::look_at_rh(eye, middle, Vec3::Y);
        let mode = ["lit", "ao", "uv", "normal", "back", "clay"].iter().position(|m| Some(*m) == get("mode").as_deref()).unwrap_or(0) as f32;
        let u = U { view: view.to_cols_array(), light: light.to_cols_array(), eye: eye.extend(0.0).into(), sun: sun.extend(0.0).into(), more: [mode, reach * 0.0012, if kind == "town" { 0.00016 } else { 0.0 }, 0.0] };
        let ub = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytemuck::bytes_of(&u), usage: wgpu::BufferUsages::UNIFORM });
        let group = |view: &wgpu::TextureView| {
            device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: None,
                layout: &layout,
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: ub.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(view) },
                    wgpu::BindGroupEntry { binding: 2, resource: wgpu::BindingResource::Sampler(&sampler) },
                ],
            })
        };
        let none = texture(1, 1, 1, wgpu::TextureFormat::Depth32Float).create_view(&Default::default());
        let (blind, seeing) = (group(&none), group(&shadow));
        things.sort_by_key(|t| (t.0 as u32, t.1));
        let mut draws = Vec::new();
        let mut k = 0;
        while k < things.len() {
            let n = things[k..].iter().take_while(|t| (t.0, t.1) == (things[k].0, things[k].1)).count();
            let m = &all[things[k].0 as usize][things[k].1];
            let list: Vec<Instance> = things[k..k + n].iter().map(|t| t.2).collect();
            let buffer = |bytes: &[u8], usage| device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: None, contents: bytes, usage });
            draws.push((buffer(bytemuck::cast_slice(&m.v), wgpu::BufferUsages::VERTEX), buffer(bytemuck::cast_slice(&m.i), wgpu::BufferUsages::INDEX), buffer(bytemuck::cast_slice(&list), wgpu::BufferUsages::VERTEX), m.i.len() as u32, n as u32));
            k += n;
        }
        let (ms, out, depth) = (texture(size, height, 4, wgpu::TextureFormat::Rgba8UnormSrgb), texture(size, height, 1, wgpu::TextureFormat::Rgba8UnormSrgb), texture(size, height, 4, wgpu::TextureFormat::Depth32Float));
        let views = [&ms, &out, &depth].map(|t| t.create_view(&Default::default()));
        let stride = (size * 4).next_multiple_of(256);
        let read = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: (stride * height) as u64, usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ, mapped_at_creation: false });
        let mut e = device.create_command_encoder(&Default::default());
        for pass in 0..2 {
            let clear = wgpu::Color { r: 0.46, g: 0.54, b: 0.62, a: 1.0 };
            let colour = [Some(wgpu::RenderPassColorAttachment { view: &views[0], depth_slice: None, resolve_target: Some(&views[1]), ops: wgpu::Operations { load: wgpu::LoadOp::Clear(clear), store: wgpu::StoreOp::Store } })];
            let mut p = e.begin_render_pass(&wgpu::RenderPassDescriptor {
                label: None,
                color_attachments: if pass == 0 { &[] } else { &colour },
                depth_stencil_attachment: Some(wgpu::RenderPassDepthStencilAttachment { view: if pass == 0 { &shadow } else { &views[2] }, depth_ops: Some(wgpu::Operations { load: wgpu::LoadOp::Clear(1.0), store: wgpu::StoreOp::Store }), stencil_ops: None }),
                ..Default::default()
            });
            p.set_pipeline(if pass == 0 { &cast } else { &draw });
            p.set_bind_group(0, if pass == 0 { &blind } else { &seeing }, &[]);
            for (v, i, l, count, n) in &draws {
                p.set_vertex_buffer(0, v.slice(..));
                p.set_vertex_buffer(1, l.slice(..));
                p.set_index_buffer(i.slice(..), wgpu::IndexFormat::Uint32);
                p.draw_indexed(0..*count, 0, 0..*n);
            }
        }
        e.copy_texture_to_buffer(out.as_image_copy(), wgpu::TexelCopyBufferInfo { buffer: &read, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(stride), rows_per_image: None } }, wgpu::Extent3d { width: size, height, depth_or_array_layers: 1 });
        queue.submit([e.finish()]);
        read.slice(..).map_async(wgpu::MapMode::Read, |r| r.expect("map"));
        device.poll(wgpu::PollType::wait_indefinitely())?;
        let data = read.slice(..).get_mapped_range()?;
        let rgb: Vec<u8> = data.chunks(stride as usize).flat_map(|r| r[..(size * 4) as usize].chunks(4).flat_map(|p| [p[0], p[1], p[2]]).collect::<Vec<_>>()).collect();
        let path = get("o").unwrap_or("form.png".into());
        png(&path, size, height, &rgb)?;
        println!("{path}");
    }
    Ok(())
}
