//! The city seen from above, on two sheets: the roofs of the quarters around the camera one by one,
//! then further out no more than their great lines. The ground far from a low flight and the look
//! from orbit are both painted with it (city_map.wgsl, city_mapped.wgsl): the same streets stand in
//! the same place from space down to the pavement.

use std::collections::HashMap;
use std::sync::mpsc;

use glam::DVec3;
use planetgen_core::Preset;

use crate::flora_city::Style;

use super::plan::{self, Number, Roof, Sketch, Stroke, Temper};

const MAP: &str = concat!(include_str!("../shaders/city_taste.wgsl"), include_str!("../shaders/city_trade.wgsl"), include_str!("../shaders/city_roofs.wgsl"), include_str!("../shaders/city_map.wgsl"));
/// What the look from orbit shares with it (lib.rs, `planet_city_text`).
pub const TASTE: &str = include_str!("../shaders/city_taste.wgsl");
pub const ROOFS: &str = concat!(include_str!("../shaders/city_trade.wgsl"), include_str!("../shaders/city_roofs.wgsl"));
/// Side of a sheet, texels, and their half-widths, metres: 17 metres a texel, then four times that. (Further out
/// the look from orbit works the plan out by itself: city_plan.wgsl.)
const SIDE: u32 = 4096;
pub const HALF: [f64; 2] = [35_000.0, 140_000.0];
/// Colours (as they are) and heights.
const COLOURS: wgpu::TextureFormat = wgpu::TextureFormat::Rgba8UnormSrgb;
const HEIGHTS: wgpu::TextureFormat = wgpu::TextureFormat::R8Unorm;
/// Quarters on a sheet at most, and bytes from one to the next in their buffer.
const MOST: usize = 1600;
const STRIDE: u64 = 256;
/// How far the camera may wander before the sheets are drawn anew, share of their half-width.
const LOOSE: f64 = 0.12;

/// What the shaders that read the sheets know of them (`Chart` in city_mapped.wgsl).
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct ChartU {
    /// The middle of the sheets, planet-fixed; how much of them is there, 0 to 1.
    middle: [f32; 4],
    /// Their axes, over their half-width in radians.
    x: [f32; 4],
    y: [f32; 4],
    /// Half-width of the second sheet over that of the first; metres a texel of the first; radius of
    /// the planet, metres; how the world is built: 1 all over, 0 its land, -1 in places.
    more: [f32; 4],
    /// Its colours; the style it is built in, its greenery, nothing.
    rock: [f32; 4],
    beach: [f32; 4],
    trop: [f32; 4],
    /// The mean of its roofs (w: how much of a lot they cover), and what brings them and the fields from orbit to one hue.
    mean: [f32; 4],
    accord: [f32; 4],
    gain: [f32; 4],
    /// Its plan (plan::numbers).
    plan: [f32; 4],
    dice: [u32; 4],
    giants: [[f32; 4]; plan::GIANTS],
    trades: [[f32; 4]; 3],
}

/// The mean of the roofs of a style (city_roofs.wgsl, over all its houses and districts).
fn roofs_mean(p: &Preset) -> [f32; 3] {
    let c = &p.city;
    let [rock, beach, trop] = [c.color, c.color2, c.accent].map(|c| c.linear());
    let bare = match Style::of(p) {
        Style::Carried => [0.2441, 0.2363, 0.2198],
        Style::Racks => [0.1027, 0.0887, 0.0866],
        Style::Yards => [0.1590, 0.1210, 0.0890],
        Style::Panes => {
            // (`panes_hue`, city_taste.wgsl.)
            let g = rock[0] * 0.30 + rock[1] * 0.55 + rock[2] * 0.15;
            rock.map(|c| 0.122 * (0.55 + 0.45 * c / g.max(1e-3)))
        }
        Style::Shells => [0.2246, 0.2293, 0.1854],
        // (`steel_roof`, city_taste.wgsl.)
        // (`floored_grey`, city_taste.wgsl: the mean of its three greys, and the pavement between.)
        Style::Steel(crate::flora_city::Make::Floored) => rock.map(|c| 0.855 * c),
        Style::Steel(_) => rock.map(|c| 1.139 * c),
        Style::Cleft => {
            // (Of the means of its numbers, near enough.)
            let c = [0, 1, 2].map(|k| { let a = rock[k] + (beach[k] - rock[k]) * 0.23; (a + (trop[k] - a) * 0.053) * 0.99 });
            let g = c[0] * 0.30 + c[1] * 0.55 + c[2] * 0.15;
            let loud = (c.iter().fold(0.0f32, |a, &b| a.max(b)) - c.iter().fold(9.0f32, |a, &b| a.min(b))) / g.max(1e-3);
            let t = ((loud - 0.35) / 0.95).clamp(0.0, 1.0);
            let t = t * t * (3.0 - 2.0 * t) * 0.75;
            [0, 1, 2].map(|k| (c[k] + (g * [1.06, 1.0, 0.90][k] - c[k]) * t) * [0.72, 0.73, 0.74][k])
        }
    };
    let green = if Style::of(p).number() > 6 { 0.0 } else { 0.50 * c.greenery };
    [0, 1, 2].map(|k| bare[k] + ([0.062, 0.078, 0.032][k] - bare[k]) * green)
}

/// How much of a lot its roofs cover, seen from so far that they are not drawn one by one: measured, so that
/// a place is as light at 340 km as at 160.
fn covered(p: &Preset) -> f32 {
    match Style::of(p) {
        Style::Cleft => 0.57,
        Style::Panes => 0.64,
        Style::Racks => 0.67,
        Style::Yards => 0.69,
        _ => 0.72,
    }
}

/// The numbers of the city itself, the same wherever one looks from.
fn numbers(p: &Preset, radius: f64) -> ChartU {
    let c = &p.city;
    let four = |c: [f32; 3], w: f32| [c[0], c[1], c[2], w];
    let mean = roofs_mean(p);
    // What the fields from orbit are painted (city.wgsl), on the whole.
    let (main, dark) = (c.color.linear(), c.color2.linear());
    let fields = [0, 1, 2].map(|k| (main[k] + dark[k]) * 0.5 * 0.80);
    let light = |c: [f32; 3]| c[0] * 0.30 + c[1] * 0.55 + c[2] * 0.15;
    // (Half the way each: a planet keeps its colour from afar, its houses theirs from the street.)
    let accord = [0, 1, 2].map(|k| ((fields[k] / light(fields).max(1e-3)) / (mean[k] / light(mean).max(1e-3)).max(1e-3)).powf(0.5).clamp(0.70, 1.40));
    let gain = [0, 1, 2].map(|k| (mean[k] * accord[k] * 0.74 / fields[k].max(1e-3)).clamp(0.4, 2.2));
    let (dice, plan, trades) = plan::numbers(&Temper::of(p), radius);
    ChartU {
        more: [(HALF[1] / HALF[0]) as f32, (2.0 * HALF[0] / SIDE as f64) as f32, radius as f32, if c.oceans >= 0.999 { 1.0 } else if c.coverage < 0.999 { -1.0 } else { 0.0 }],
        rock: four(main, Style::of(p).number() as f32),
        beach: four(dark, c.greenery),
        trop: four(c.accent.linear(), 0.0),
        mean: four(mean, covered(p)),
        accord: four(accord, 0.0),
        gain: four(gain, 0.0),
        plan,
        dice,
        giants: plan::giants(&Temper::of(p)),
        trades,
        ..bytemuck::Zeroable::zeroed()
    }
}

/// The same city from so far that it has no map: its numbers alone.
pub struct Afar {
    of: ChartU,
    bg: wgpu::BindGroup,
}

impl Afar {
    pub fn of(kept: &mut Option<Afar>, device: &wgpu::Device, queue: &wgpu::Queue, p: &Preset) -> wgpu::BindGroup {
        use wgpu::util::DeviceExt;
        let now = numbers(p, crate::ground::radius(p));
        if let Some(a) = kept.as_ref().filter(|a| bytemuck::bytes_of(&a.of) == bytemuck::bytes_of(&now)) {
            return a.bg.clone();
        }
        let chart = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("city chart"), contents: bytemuck::bytes_of(&now), usage: wgpu::BufferUsages::UNIFORM });
        let none = |format, bytes: &[u8]| device.create_texture_with_data(queue, &wgpu::TextureDescriptor { label: Some("no city map"), size: wgpu::Extent3d { width: 1, height: 1, depth_or_array_layers: 2 }, mip_level_count: 1, sample_count: 1, dimension: wgpu::TextureDimension::D2, format, usage: wgpu::TextureUsages::TEXTURE_BINDING, view_formats: &[] }, Default::default(), bytes);
        let bg = bind(device, &chart, &none(COLOURS, &[0; 8]), &none(HEIGHTS, &[0; 2]), &device.create_sampler(&Default::default()));
        *kept = Some(Afar { of: now, bg: bg.clone() });
        bg
    }
}

fn bind(device: &wgpu::Device, chart: &wgpu::Buffer, colours: &wgpu::Texture, heights: &wgpu::Texture, sampler: &wgpu::Sampler) -> wgpu::BindGroup {
    let whole = |t: &wgpu::Texture| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() });
    device.create_bind_group(&wgpu::BindGroupDescriptor {
        label: Some("city map"),
        layout: &Map::layout(device),
        entries: &[
            wgpu::BindGroupEntry { binding: 0, resource: chart.as_entire_binding() },
            wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&whole(colours)) },
            wgpu::BindGroupEntry { binding: 2, resource: wgpu::BindingResource::TextureView(&whole(heights)) },
            wgpu::BindGroupEntry { binding: 3, resource: wgpu::BindingResource::Sampler(sampler) },
        ],
    })
}

struct Sheet {
    colours: wgpu::Texture,
    heights: wgpu::Texture,
}

pub struct Map {
    paint_roofs: wgpu::RenderPipeline,
    paint_strokes: wgpu::RenderPipeline,
    shrink: [wgpu::RenderPipeline; 2],
    quarters: wgpu::Buffer,
    quarters_bg: wgpu::BindGroup,
    shrink_layout: wgpu::BindGroupLayout,
    sampler: wgpu::Sampler,
    sheets: Sheet,
    /// The city's own numbers.
    own: ChartU,
    chart: wgpu::Buffer,
    pub bg: wgpu::BindGroup,
    /// Where the sheets were last drawn round, their axes, and of what.
    middle: Option<[DVec3; 3]>,
    drawn: (usize, usize),
    since: u32,
    /// The great lines of the quarters around: first corner, how many, and those of the ground alone, in
    /// a buffer of their own.
    sketches: HashMap<Number, (DVec3, DVec3, DVec3, [u32; 3])>,
    strokes: wgpu::Buffer,
    used: u32,
    asked: Option<mpsc::Receiver<Vec<(Number, Option<Sketch>)>>>,
}

/// Room for corners of sketches.
const CORNERS: u32 = 4_000_000;

fn on(view: &wgpu::TextureView) -> Option<wgpu::RenderPassColorAttachment<'_>> {
    Some(wgpu::RenderPassColorAttachment { view, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::TRANSPARENT), store: wgpu::StoreOp::Store } })
}

/// A quarter's roofs on the GPU.
pub struct Roofs {
    pub buffer: wgpu::Buffer,
    pub count: u32,
}

impl Map {
    pub fn new(device: &wgpu::Device, p: &Preset, radius: f64) -> Map {
        use wgpu::{BufferUsages as U, ShaderStages as At};
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("city map"), source: wgpu::ShaderSource::Wgsl(MAP.into()) });
        let entry = |binding, visibility, ty| wgpu::BindGroupLayoutEntry { binding, visibility, ty, count: None };
        let uniform = |has_dynamic_offset| wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset, min_binding_size: None };
        let array = |dimension| wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: true }, view_dimension: dimension, multisampled: false };
        let quarter_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("city map quarter"), entries: &[wgpu::BindGroupLayoutEntry { ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: true, min_binding_size: wgpu::BufferSize::new(112) }, ..entry(0, At::VERTEX_FRAGMENT, uniform(true)) }] });
        let shrink_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("city map shrunk"), entries: &[entry(1, At::FRAGMENT, array(wgpu::TextureViewDimension::D2)), entry(2, At::FRAGMENT, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering))] });
        let blend = wgpu::BlendState { color: wgpu::BlendComponent { src_factor: wgpu::BlendFactor::SrcAlpha, dst_factor: wgpu::BlendFactor::OneMinusSrcAlpha, operation: wgpu::BlendOperation::Add }, alpha: wgpu::BlendComponent::OVER };
        let both = [Some(wgpu::ColorTargetState { format: COLOURS, blend: Some(blend), write_mask: wgpu::ColorWrites::ALL }), Some(wgpu::ColorTargetState { format: HEIGHTS, blend: Some(blend), write_mask: wgpu::ColorWrites::ALL })];
        let make = |name: &str, layout: &wgpu::BindGroupLayout, vs: &str, fs: &str, buffers: &[Option<wgpu::VertexBufferLayout>], targets: &[Option<wgpu::ColorTargetState>]| {
            let pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some(name), bind_group_layouts: &[Some(layout)], ..Default::default() });
            planetgen_core::pipelines::with_cache(device, name, MAP, |cache| {
                device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                    label: Some(name),
                    layout: Some(&pl),
                    vertex: wgpu::VertexState { module: &module, entry_point: Some(vs), compilation_options: Default::default(), buffers },
                    fragment: Some(wgpu::FragmentState { module: &module, entry_point: Some(fs), compilation_options: Default::default(), targets }),
                    primitive: Default::default(),
                    depth_stencil: None,
                    multisample: Default::default(),
                    multiview_mask: None,
                    cache,
                })
            })
        };
        let roof = wgpu::VertexBufferLayout { array_stride: size_of::<Roof>() as u64, step_mode: wgpu::VertexStepMode::Instance, attributes: &wgpu::vertex_attr_array![0 => Float32x2, 1 => Uint32, 2 => Uint32, 3 => Float32x2, 4 => Float32] };
        let stroke = wgpu::VertexBufferLayout { array_stride: size_of::<Stroke>() as u64, step_mode: wgpu::VertexStepMode::Vertex, attributes: &wgpu::vertex_attr_array![0 => Float32x2, 1 => Float32x2] };
        let buffer = |label, size, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage: usage | U::COPY_DST, mapped_at_creation: false });
        let quarters = buffer("city map quarters", (2 * MOST) as u64 * STRIDE, U::UNIFORM);
        let one = wgpu::BufferBinding { buffer: &quarters, offset: 0, size: wgpu::BufferSize::new(112) };
        let quarters_bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("city map quarter"), layout: &quarter_layout, entries: &[wgpu::BindGroupEntry { binding: 0, resource: wgpu::BindingResource::Buffer(one) }] });
        let sheet = |label, format| device.create_texture(&wgpu::TextureDescriptor {
            label: Some(label),
            size: wgpu::Extent3d { width: SIDE, height: SIDE, depth_or_array_layers: 2 },
            mip_level_count: SIDE.ilog2() - 3,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
            view_formats: &[],
        });
        let sheets = Sheet { colours: sheet("city map", COLOURS), heights: sheet("city map heights", HEIGHTS) };
        let sampler = device.create_sampler(&wgpu::SamplerDescriptor { label: Some("city map"), mag_filter: wgpu::FilterMode::Linear, min_filter: wgpu::FilterMode::Linear, mipmap_filter: wgpu::MipmapFilterMode::Linear, anisotropy_clamp: 8, ..Default::default() });
        // (Known before the first sheet is drawn: the look from orbit asks for its plan.)
        let own = numbers(p, radius);
        let chart = wgpu::util::DeviceExt::create_buffer_init(device, &wgpu::util::BufferInitDescriptor { label: Some("city chart"), contents: bytemuck::bytes_of(&own), usage: U::UNIFORM | U::COPY_DST });
        let bg = bind(device, &chart, &sheets.colours, &sheets.heights, &sampler);
        Map {
            paint_roofs: make("city-map-roofs", &quarter_layout, "vs_roof", "fs_roof", &[Some(roof)], &both),
            paint_strokes: make("city-map-lines", &quarter_layout, "vs_stroke", "fs_stroke", &[Some(stroke)], &both),
            shrink: [make("city-map-shrink", &shrink_layout, "vs_all", "fs_shrink", &[], &[Some(COLOURS.into())]), make("city-map-shrink-heights", &shrink_layout, "vs_all", "fs_shrink", &[], &[Some(HEIGHTS.into())])],
            quarters,
            quarters_bg,
            shrink_layout,
            sampler,
            sheets,
            own,
            chart,
            bg,
            middle: None,
            drawn: (0, 0),
            since: 0,
            sketches: HashMap::new(),
            strokes: buffer("city map lines", CORNERS as u64 * size_of::<Stroke>() as u64, U::VERTEX),
            used: 0,
            asked: None,
        }
    }

    /// The tint of a quarter, and what brings its roofs to the hue the city has from afar.
    pub fn tint(&self, of: [f32; 3]) -> [f32; 3] {
        [0, 1, 2].map(|k| of[k] * self.own.accord[k])
    }

    /// What the shaders that read the sheets are given (group of its own).
    pub fn layout(device: &wgpu::Device) -> wgpu::BindGroupLayout {
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::FRAGMENT, ty, count: None };
        let array = wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: true }, view_dimension: wgpu::TextureViewDimension::D2Array, multisampled: false };
        device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("city map"),
            entries: &[entry(0, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }), entry(1, array), entry(2, array), entry(3, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering))],
        })
    }

    /// Works out the great lines of the quarters around, `now`: at once. True while some are missing.
    pub fn update(&mut self, queue: &wgpu::Queue, t: &Temper, radius: f64, dir: DVec3, now: bool) -> bool {
        if let Some(rx) = &self.asked {
            if let Ok(all) = if now { rx.recv().map_err(|_| mpsc::TryRecvError::Disconnected) } else { rx.try_recv() } {
                for (n, s) in all {
                    match s {
                        Some(s) => self.keep(queue, n, &s),
                        // Its drawing failed: left blank rather than asked for again and again.
                        None => drop(self.sketches.insert(n, (DVec3::ZERO, DVec3::ZERO, DVec3::ZERO, [0; 3]))),
                    }
                }
                self.asked = None;
            }
        }
        if self.asked.is_some() {
            return true;
        }
        let reach = HALF[1] * 1.25;
        let missing: Vec<Number> = plan::near(t, radius, dir, reach).into_iter().map(|n| n.1).filter(|n| !self.sketches.contains_key(n)).collect();
        // (A few at the edge can wait for more.)
        if missing.len() < if now { 1 } else { 40 } {
            return false;
        }
        if self.used as usize + missing.len() * 2600 > CORNERS as usize {
            self.sketches.clear();
            self.used = 0;
            return self.update(queue, t, radius, dir, now);
        }
        let (tx, rx) = mpsc::channel();
        let t = *t;
        std::thread::spawn(move || {
            let _ = tx.send(missing.into_iter().map(|n| (n, std::panic::catch_unwind(|| plan::sketch(&t, radius, n)).ok())).collect());
        });
        self.asked = Some(rx);
        if now { self.update(queue, &t, radius, dir, true) } else { true }
    }

    fn keep(&mut self, queue: &wgpu::Queue, n: Number, s: &Sketch) {
        let count = s.corners.len() as u32;
        if self.used + count > CORNERS {
            return;
        }
        queue.write_buffer(&self.strokes, self.used as u64 * size_of::<Stroke>() as u64, bytemuck::cast_slice(&s.corners));
        self.sketches.insert(n, (s.at, s.x, s.z, [self.used, count, s.ground as u32]));
        self.used += count;
    }

    /// Draws the sheets anew where they no longer do. `held`: the quarters whose roofs are known.
    pub fn draw(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, p: &Preset, radius: f64, dir: DVec3, held: &[(Number, DVec3, DVec3, DVec3, &Roofs)]) {
        self.since += 1;
        let near = self.middle.is_some_and(|m| m[0].distance(dir) * radius < HALF[0] * LOOSE);
        let now = (held.len(), self.sketches.len());
        // (While quarters come in one by one, now and then.)
        if near && (self.drawn == now || self.since < 20) || held.is_empty() {
            return;
        }
        // (Quarters that come in go onto the same sheets, and sheets drawn further on move by whole
        // texels of both of them: what is seen already keeps its grain.)
        let step = 2.0 * HALF[1] / SIDE as f64;
        let [dir, e, n] = match self.middle {
            Some(m) if near => m,
            Some([m, e, n]) if m.dot(dir) > 0.999 => {
                let along = |t: DVec3| (dir.dot(t) / dir.dot(m) * radius / step).round() * step / radius;
                let to = (m + e * along(e) + n * along(n)).normalize();
                let e = (e - to * e.dot(to)).normalize();
                [to, e, to.cross(e)]
            }
            _ => {
                let e = if dir.y.abs() > 0.99 { DVec3::X } else { DVec3::Y }.cross(dir).normalize();
                [dir, e, dir.cross(e)]
            }
        };
        (self.middle, self.drawn, self.since) = (Some([dir, e, n]), now, 0);
        let t = Temper::of(p);
        let mut numbers: Vec<u8> = vec![0; 2 * MOST * STRIDE as usize];
        let place = |k: usize, half: f64, (at, x, z): (DVec3, DVec3, DVec3), tint: [f32; 3], numbers: &mut Vec<u8>| {
            let line = |t: DVec3, s: f64, w: f64| [(at.dot(t) * s) as f32, (x.dot(t) / radius * s) as f32, (z.dot(t) / radius * s) as f32, w as f32];
            let s = radius / half;
            let q: [[f32; 4]; 7] = [line(e, s, 2.0 * half / SIDE as f64), line(n, s, 0.0), line(dir, 1.0, 0.0), self.own.rock, self.own.beach, self.own.trop, [tint[0], tint[1], tint[2], self.own.mean[3]]];
            numbers[k * STRIDE as usize..k * STRIDE as usize + 112].copy_from_slice(bytemuck::bytes_of(&q));
        };
        // What goes on each sheet: the lines of a quarter, or its roofs over the dark.
        let mut work: [Vec<(u32, Result<&Roofs, (u32, u32)>)>; 2] = Default::default();
        for (sheet, &half) in HALF.iter().enumerate() {
            let mut k = sheet * MOST;
            let end = k + MOST;
            for (n, &(at, x, z, [first, count, ground])) in &self.sketches {
                if k >= end || at.distance(dir) * radius > half * 1.42 + 20_000.0 {
                    continue;
                }
                place(k, half, (at, x, z), self.tint(plan::tint(&t, radius, *n)), &mut numbers);
                match held.iter().find(|h| h.0 == *n) {
                    // (Its ground alone, then its roofs.)
                    Some(h) => {
                        work[sheet].push((k as u32, Err((first, ground))));
                        work[sheet].push((k as u32, Ok(h.4)));
                    }
                    None => work[sheet].push((k as u32, Err((first, count)))),
                }
                k += 1;
            }
        }
        queue.write_buffer(&self.quarters, 0, &numbers);
        let one = |t: &wgpu::Texture, layer: u32, mip: u32| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2), base_array_layer: layer, array_layer_count: Some(1), base_mip_level: mip, mip_level_count: Some(1), ..Default::default() });
        for (sheet, work) in work.iter().enumerate() {
            let (a, b) = (one(&self.sheets.colours, sheet as u32, 0), one(&self.sheets.heights, sheet as u32, 0));
            {
                let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor { label: Some("city map"), color_attachments: &[on(&a), on(&b)], timestamp_writes: crate::clock::drawn("city map"), ..Default::default() });
                pass.set_pipeline(&self.paint_strokes);
                pass.set_vertex_buffer(0, self.strokes.slice(..));
                for (k, w) in work {
                    if let Err((first, count)) = w {
                        pass.set_bind_group(0, &self.quarters_bg, &[*k * STRIDE as u32]);
                        pass.draw(*first..*first + *count, 0..1);
                    }
                }
                pass.set_pipeline(&self.paint_roofs);
                for (k, w) in work {
                    if let Ok(r) = w {
                        pass.set_bind_group(0, &self.quarters_bg, &[*k * STRIDE as u32]);
                        pass.set_vertex_buffer(0, r.buffer.slice(..));
                        pass.draw(0..6, 0..r.count);
                    }
                }
            }
            for (t, pipe) in [(&self.sheets.colours, &self.shrink[0]), (&self.sheets.heights, &self.shrink[1])] {
                for mip in 1..t.mip_level_count() {
                    let (from, to) = (one(t, sheet as u32, mip - 1), one(t, sheet as u32, mip));
                    let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("city map shrunk"), layout: &self.shrink_layout, entries: &[wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&from) }, wgpu::BindGroupEntry { binding: 2, resource: wgpu::BindingResource::Sampler(&self.sampler) }] });
                    let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor { label: Some("city map shrunk"), color_attachments: &[on(&to)], timestamp_writes: crate::clock::drawn("city map shrunk"), ..Default::default() });
                    pass.set_pipeline(pipe);
                    pass.set_bind_group(0, &bg, &[]);
                    pass.draw(0..3, 0..1);
                }
            }
        }
        let k = radius / HALF[0];
        let v = |v: DVec3, w: f64| [v.x as f32, v.y as f32, v.z as f32, w as f32];
        let chart = ChartU { middle: v(dir, 1.0), x: v(e * k, 0.0), y: v(n * k, 0.0), ..self.own };
        queue.write_buffer(&self.chart, 0, bytemuck::bytes_of(&chart));
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn the_map_shader_is_valid() {
        use wgpu::naga::{front::wgsl, valid};
        let m = wgsl::parse_str(super::MAP).unwrap_or_else(|e| panic!("{}", e.emit_to_string(super::MAP)));
        valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m).unwrap_or_else(|e| panic!("{}", e.emit_to_string(super::MAP)));
    }
}
