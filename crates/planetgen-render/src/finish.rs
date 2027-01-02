//! The picture of the ground view, out of what it drew: air, sky and clouds (low_composite.wgsl),
//! then one picture out of the last few (low_settle.wgsl), each looking through another point of
//! its pixels: smooth edges, steady leaves and clouds, for the price of one.

use std::sync::OnceLock;

use glam::{DMat4, DVec3, DVec4};
use planetgen_core::NOISE_WGSL;
use planetgen_core::pipelines::with_cache;

use crate::finish_city::{City, Town};
use crate::finish_wild::{self, Depth, Wild};
use crate::looks::Looks;
use crate::{COMMON_WGSL, COMPOSITE_WGSL};

const CLOUDS: &str = include_str!("shaders/low_clouds.wgsl");
const LOW: &str = include_str!("shaders/low_composite.wgsl");
/// What hangs in the air near the ground: the march (ground.rs), then how the picture takes it.
const MIST: &str = include_str!("shaders/low_mist.wgsl");
const SETTLE: &str = include_str!("shaders/low_settle.wgsl");
const PICTURE: wgpu::TextureFormat = wgpu::TextureFormat::Rgba16Float;
/// Frames that make up a still picture.
const STILL: u32 = 32;
/// Frames without the view moving until all of the past is kept (settle_city), the first half of them as ever.
const REST: u32 = 24;

/// Where the camera is and looks: planet-fixed, metres.
#[derive(Clone, Copy, PartialEq)]
pub struct Sees {
    pub eye: DVec3,
    /// The view's axes, the first two times the tangents of its half-angles.
    pub right: DVec3,
    pub up: DVec3,
    pub fore: DVec3,
}

impl Sees {
    /// Clip space of positions relative to `from` (depth left out).
    fn clip(&self, from: DVec3) -> DMat4 {
        let row = |v: DVec3| {
            let v = v / v.length_squared();
            DVec4::new(v.x, v.y, v.z, v.dot(from - self.eye))
        };
        DMat4::from_cols(row(self.right), row(self.up), DVec4::ZERO, row(self.fore)).transpose()
    }
}

struct Pipes {
    composite: wgpu::RenderPipeline,
    settle: wgpu::RenderPipeline,
    /// The same for a city, all small windows and edges: slower to change its mind.
    settle_city: wgpu::RenderPipeline,
    show_city: wgpu::RenderPipeline,
    show: wgpu::RenderPipeline,
    layout: wgpu::BindGroupLayout,
    settle_layout: wgpu::BindGroupLayout,
    low: wgpu::Buffer,
    settle_u: wgpu::Buffer,
    sampler: wgpu::Sampler,
}

struct Targets {
    size: [u32; 2],
    now: wgpu::TextureView,
    past: [wgpu::TextureView; 2],
    /// Beside each, for a city, what `KEPT` keeps (else a single pixel).
    kept: [wgpu::TextureView; 2],
    city: bool,
}

#[derive(Default)]
pub struct Finish {
    pipes: OnceLock<Pipes>,
    city: City,
    wild: Wild,
    targets: Option<Targets>,
    /// The frame before: what it saw, and all else it was drawn from.
    before: Option<(Sees, Vec<u8>)>,
    /// Frames drawn, and those since anything last changed.
    tick: u32,
    still: u32,
    /// How many frames the last picture is worth.
    worth: u32,
    /// Frames since the view moved, up to REST.
    rested: u32,
    /// The clock of what moves, seconds.
    clock: f32,
    /// And that of the weather, days.
    weather: f32,
}

/// The shader of the low picture: that of the view from orbit is part of it, its first stage too.
pub(crate) fn low_text() -> String {
    let entry = "@vertex\nfn vs_fullscreen(@builtin(vertex_index) i: u32)";
    let above = COMPOSITE_WGSL.replace("\r\n", "\n");
    debug_assert!(above.contains(entry));
    format!("{NOISE_WGSL}\n{COMMON_WGSL}\n{}\n{CLOUDS}\n{LOW}", above.replace(entry, "fn vs_fullscreen(i: u32)"))
}

/// The two parts of low_mist.wgsl.
fn mist_parts() -> [String; 2] {
    let text = MIST.replace("\r\n", "\n");
    let line = format!("// {}\n", "=".repeat(64));
    let (march, picture) = text.split_once(&line).expect("two parts");
    [march.to_string(), picture.to_string()]
}

/// The march through the mist, to go after the shader of the ground: with the air of the picture.
pub(crate) fn mist_text() -> String {
    let low = LOW.replace("\r\n", "\n");
    let (from, to) = (low.find("const AIR_H"), low.find("// Light the air adds along"));
    format!("{}\n{}", &low[from.expect("the air")..to.expect("the air")], mist_parts()[0])
}

/// The picture of the worlds without cities, with it.
fn wild_text() -> String {
    let text = finish_wild::picture_text(&low_text());
    let (a, b) = ("let mist = vec4f(0.0, 0.0, 0.0, 1.0);", "let mist = mist_at(px, d);");
    debug_assert!(text.contains(a));
    format!("{}\n{}", text.replace(a, b), mist_parts()[1])
}

/// The settling of the pictures of a city: more of the past in each, and what the past may be is told
/// less narrowly far off, where a pixel holds more than one can tell.
fn settle_city() -> String {
    let mut text = SETTLE.replace("\r\n", "\n");
    for (a, b) in [
        ("select(0.06 + 0.06 * smoothstep(0.0, 8.0, moved), 0.05, sky)", "select(0.038 + 0.080 * smoothstep(0.3, 8.0, moved), max(0.045, S.up.w), sky)"),
        (" * -0.145;", " * -0.145 * (1.0 - S.right.w);"),
        ("let fresh = max(back(mid / sum), vec3f(0.0));", "let fresh = mix(max(back(mid / sum), vec3f(0.0)), c, S.right.w);"),
        ("- mean * mean, vec3f(0.0))) * 1.25;", "- mean * mean, vec3f(0.0))) * mix(1.25, 2.1, smoothstep(500.0, 5000.0, d));"),
        // What flies (its distance is below nought) is not to be looked for where it was, nor what it hid
        // before. Sparks further off, seen in one frame and not in the next, are gathered from a few of them.
        // The past holds, beside the colour, how many frames it is worth, 64 for each it still has to forget
        // a spark in, and 1024 where something flew.
        ("if (a > 0.0) { d = min(d, a * 1000.0); }", "if (a != 0.0) { d = min(d, select(abs(a), -a - 100.0, a < -90.0) * 1000.0); }\n        flies = flies || (a < 0.0 && a > -90.0);\n        spark = spark || a <= -90.0;"),
        ("    var sum = 0.0;\n", "    var sum = 0.0;\n    var flies = false;\n    var spark = false;\n"),
        ("c, S.right.w), 1.0);", "c, S.right.w), textureLoad(past, px, 0).a);"),
        ("    let mean = m1 / 9.0;\n", "    let mark = textureLoad(past, clamp(vec2i(uv * size), vec2i(0), hi), 0).a;\n    let flew = mark > 1000.0;\n    let rest = mark - select(0.0, 1024.0, flew);\n    let left = select(max(floor(rest / 64.0) - 1.0, 0.0), 14.0, spark);\n    let own = left * 64.0 + select(0.0, 1024.0, flies);\n    // (Alone, one frame is all steps and grain: a little of what is around.)\n    let alone = mix(fresh, max(back(m1 / 9.0), vec3f(0.0)), select(select(0.25, 1.0, sky), 0.35, flies));\n    if (flew != flies) { return vec4f(alone, 1.0 + own); }\n    let count = min(rest % 64.0 + 1.0, 32.0);\n    var young = fresh;\n    if (sky && count < 12.0) { young = mix(sky_around(px, hi, c), fresh, smoothstep(3.0, 12.0, count)); }\n    let mean = m1 / 9.0;\n"),
        ("mix(was, fresh, min", "mix(was, select(young, alone, flies), min"),
        // The sky that has just come into view is all grain, and would shimmer along the side one turns to:
        // for its first frames it is made of what is around, two pixels apart as its air is worked out.
        ("@fragment\nfn fs_settle", "fn sky_around(px: vec2i, hi: vec2i, c: vec3f) -> vec3f {\n    var sum = vec4f(c, 1.0) * 1e-3;\n    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {\n        let q = clamp(px + 2 * vec2i(x, y), vec2i(0), hi);\n        if (textureLoad(hdr, q, 0).a == 0.0) { sum += vec4f(textureLoad(now, q, 0).rgb, 1.0); }\n    } }\n    return sum.rgb / sum.w;\n}\n\n@fragment\nfn fs_settle"),
        ("any(uv > vec2f(1.0))) { return vec4f(select(fresh, max(back(m1 / 9.0), vec3f(0.0)), sky), 1.0); }", "any(uv > vec2f(1.0))) { return vec4f(select(fresh, sky_around(px, hi, c), sky), 1.0); }"),
        ("min(k + sways, 1.0)), vec3f(0.0)), 1.0);", "min(max(k, max(1.0 / count, select(select(0.0, 0.16, left > 0.0), 0.35, flies))) + sways, 1.0)), vec3f(0.0)), count + own);"),
        // (Of a dark sky a hundredth is much.)
        ("mean - dev * 2.6 - 0.015", "mean - dev * 2.6 - min(0.015, 0.002 + 0.10 * mean.x)"),
        ("mean + dev * 2.6 + 0.015", "mean + dev * 2.6 + min(0.015, 0.002 + 0.10 * mean.x)"),
        ("select(max(lo, mean - dev)", "select(max(lo - 0.25 * dev, mean - dev)"),
        ("select(min(up_, mean + dev)", "select(min(up_ + 0.25 * dev, mean + dev)"),
        // Lines thinner than a pixel (grooves of the roofs, ledges) are seen in one frame out of a few: told by this
        // frame alone what the past may be, they would be forgotten and found again, and blink. Once the view rests, the
        // past is no longer told anything. While it moves slowly, the darkest and the lightest seen there are kept too,
        // and fade towards those of now (`kept`: they, how far, 1: known).
        ("    let was = back(clamp(into(sharp(uv, size)), a, b));\n    // (Fresher where it moves by a good part of a pixel.)\n    let moved = length((uv - pos.xy / size) * size);\n", KEPT),
    ] {
        debug_assert!(text.contains(a));
        text = text.replace(a, b);
    }
    let entry = "@fragment\nfn fs_settle(@builtin(position) pos: vec4f) -> @location(0) vec4f {";
    debug_assert!(text.contains(entry));
    text.replace(entry, KEEPS)
}

/// The entry of the settling of a city, which keeps two pictures.
const KEEPS: &str = "@group(0) @binding(6) var known: texture_2d<f32>;
var<private> kept: vec4f = vec4f(0.0);
struct Settled { @location(0) picture: vec4f, @location(1) kept: vec4f }
@fragment
fn fs_settle(@builtin(position) pos: vec4f) -> Settled {
    let picture = settled(pos);
    return Settled(picture, kept);
}
fn settled(pos: vec4f) -> vec4f {";
const KEPT: &str = "    // (Fresher where it moves by a good part of a pixel.)
    let moved = length((uv - pos.xy / size) * size);
    var least = a;
    var most = b;
    kept = vec4f(a.x, b.x, d * 0.001, f32(!sky && !flies));
    let old = textureLoad(known, clamp(vec2i(uv * size), vec2i(0), hi), 0);
    // (What comes out from behind something else has nothing to do with what was there.)
    if (old.w > 0.5 && !flies && !sky && abs(old.z - kept.z) < 0.1 * kept.z) {
        let fades = mix(0.05, 0.15, smoothstep(0.0, 8.0, moved));
        kept = vec4f(min(a.x, mix(old.x, a.x, fades)), max(b.x, mix(old.y, b.x, fades)), kept.z, 1.0);
        // (Not at speed: the past, often moved, would draw a rim round what stands before something else.)
        let slow = smoothstep(1.5, 0.3, moved);
        least -= slow * (a.x - kept.x) * vec3f(1.0, 0.5, 0.5);
        most += slow * (kept.y - b.x) * vec3f(1.0, 0.5, 0.5);
    }
    let all = into(sharp(uv, size));
    let was = back(mix(clamp(all, least, most), all, select(2.0 * S.fore.w, 0.0, sky || flies || left > 0.0)));
";

/// Evenly spread points, -0.5 to 0.5.
fn halton(mut k: u32, base: u32) -> f32 {
    let (mut f, mut r) = (1.0, 0.0);
    while k > 0 {
        f /= base as f32;
        r += f * (k % base) as f32;
        k /= base;
    }
    r - 0.5
}

impl Finish {
    /// The point of the pixels the next frame looks through.
    pub fn jitter(&self) -> [f32; 2] {
        let k = self.tick % STILL + 1;
        [halton(k, 2), halton(k, 3)]
    }

    /// Something changed in a still view: its frames are gathered anew.
    pub fn anew(&mut self) {
        self.before = None;
        // (What was seen before counts for little, or the change would take half a second to show.)
        self.worth = self.worth.min(3);
        self.still = 0;
    }

    /// Whether a still view has not yet all its frames.
    pub fn settling(&self) -> bool {
        self.before.is_some() && self.still < STILL
    }

    /// Where a city world is drawn as from orbit, to be laid over the ground.
    pub fn over(&mut self, device: &wgpu::Device, size: [u32; 2]) -> wgpu::TextureView {
        self.city.over(device, size)
    }

    pub fn reset(&mut self) {
        self.before = None;
        self.still = 0;
        self.worth = 0;
    }

    fn compile(device: &wgpu::Device, layout0: &wgpu::BindGroupLayout, output: wgpu::TextureFormat) -> Pipes {
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::FRAGMENT, ty, count: None };
        let tex = |filterable, view_dimension| wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable }, view_dimension, multisampled: false };
        let uniform = wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None };
        let sampler = wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering);
        use wgpu::TextureViewDimension::{D2, D3};
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("low picture"),
            entries: &[wgpu::BindGroupLayoutEntry { visibility: wgpu::ShaderStages::VERTEX_FRAGMENT, ..entry(0, tex(false, D2)) }, entry(1, tex(true, D3)), entry(2, sampler), wgpu::BindGroupLayoutEntry { visibility: wgpu::ShaderStages::VERTEX_FRAGMENT, ..entry(3, uniform) }, entry(4, tex(false, D2)), entry(5, tex(false, D2)), entry(6, tex(false, D2))],
        });
        let settle_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("settle"),
            entries: &[entry(0, uniform), entry(1, tex(false, D2)), entry(2, tex(true, D2)), entry(3, tex(false, D2)), entry(4, sampler), entry(5, tex(false, D2)), entry(6, tex(false, D2))],
        });
        let text = wild_text();
        let module = |label, text: &str| device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(text.into()) });
        let make = |name: &str, text: &str, module: &wgpu::ShaderModule, layouts: &[Option<&wgpu::BindGroupLayout>], vs: &str, fs: &str, formats: &[Option<wgpu::ColorTargetState>]| {
            let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some(name), bind_group_layouts: layouts, ..Default::default() });
            with_cache(device, name, text, |cache| {
                device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                    label: Some(name),
                    layout: Some(&layout),
                    vertex: wgpu::VertexState { module, entry_point: Some(vs), compilation_options: Default::default(), buffers: &[] },
                    fragment: Some(wgpu::FragmentState { module, entry_point: Some(fs), compilation_options: Default::default(), targets: formats }),
                    primitive: Default::default(),
                    depth_stencil: None,
                    multisample: Default::default(),
                    multiview_mask: None,
                    cache,
                })
            })
        };
        let (low_m, settle_m) = (module("low picture", &text), module("settle", SETTLE));
        let calm = settle_city();
        let calm_m = module("settle city", &calm);
        let on = format!("low-show-{output:?}").to_lowercase();
        let buffer = |label, size| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        let one = [Some(PICTURE.into())];
        let two = [Some(PICTURE.into()), Some(PICTURE.into())];
        let shown = [Some(output.into())];
        Pipes {
            composite: make("low-composite", &text, &low_m, &[Some(layout0), Some(&layout)], "vs_low", "fs_low", &one),
            settle: make("low-settle", SETTLE, &settle_m, &[Some(&settle_layout)], "vs_settle", "fs_settle", &one),
            settle_city: make("low-settle-city", &calm, &calm_m, &[Some(&settle_layout)], "vs_settle", "fs_settle", &two),
            show_city: make(&format!("{on}-city"), &calm, &calm_m, &[Some(&settle_layout)], "vs_settle", "fs_show", &shown),
            show: make(&on, SETTLE, &settle_m, &[Some(&settle_layout)], "vs_settle", "fs_show", &shown),
            low: buffer("low picture", 32),
            settle_u: buffer("settle", 128),
            sampler: device.create_sampler(&wgpu::SamplerDescriptor { label: Some("settle"), mag_filter: wgpu::FilterMode::Linear, min_filter: wgpu::FilterMode::Linear, ..Default::default() }),
            layout,
            settle_layout,
        }
    }

    /// Compiles what it needs, ahead of time.
    pub fn prepare(&self, device: &wgpu::Device, layout0: &wgpu::BindGroupLayout, output: wgpu::TextureFormat) {
        self.pipes.get_or_init(|| Self::compile(device, layout0, output));
    }

    fn targets(&mut self, device: &wgpu::Device, size: [u32; 2], city: bool) {
        if self.targets.as_ref().is_some_and(|t| t.size == size && t.city == city) {
            return;
        }
        let tex = |label, size: [u32; 2]| {
            device
                .create_texture(&wgpu::TextureDescriptor {
                    label: Some(label),
                    size: wgpu::Extent3d { width: size[0], height: size[1], depth_or_array_layers: 1 },
                    mip_level_count: 1,
                    sample_count: 1,
                    dimension: wgpu::TextureDimension::D2,
                    format: PICTURE,
                    usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
                    view_formats: &[],
                })
                .create_view(&Default::default())
        };
        self.targets = Some(Targets { size, now: tex("low picture", size), past: [tex("low picture before", size), tex("low picture settled", size)], kept: [(); 2].map(|_| tex("low picture kept", if city { size } else { [1; 2] })), city });
        self.reset();
    }

    /// Draws the picture into `target`. `frame`: everything it is drawn from besides the camera
    /// (`busy`: and more that changes by itself). `town`: on a city world.
    #[allow(clippy::too_many_arguments)]
    pub fn draw(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, target: &wgpu::TextureView, output: wgpu::TextureFormat, size: [u32; 2], layout0: &wgpu::BindGroupLayout, planet_bg: &wgpu::BindGroup, hdr: &wgpu::TextureView, looks: &Looks, sees: Sees, clouds: f32, foot: f32, near: f32, frame: &[u8], busy: bool, depth: Depth, mist: Option<&wgpu::TextureView>, town: Option<Town>) {
        self.prepare(device, layout0, output);
        if town.is_some() {
            self.city.prepare(device, layout0, low_text);
        } else {
            self.wild.prepare(device);
        }
        self.targets(device, size, town.is_some());
        let jitter = self.jitter();
        let pipes = self.pipes.get().expect("compiled");
        let t = self.targets.as_ref().expect("targets");
        let same = !busy && self.before.as_ref().is_some_and(|(s, f)| *s == sees && f == frame);
        self.still = if same { (self.still + 1).min(STILL * 4) } else { 0 };
        let under = {
            let t = ((near - 0.55) / 0.40).clamp(0.0, 1.0);
            t * t * (3.0 - 2.0 * t)
        };
        queue.write_buffer(&pipes.low, 0, bytemuck::cast_slice(&[jitter[0], jitter[1], (self.tick % 64) as f32, under, clouds, foot, mist.is_some() as u32 as f32, town.is_none() as u32 as f32]));
        // (All the frames of a still count the same, what was seen on the way there for a few.)
        self.worth = (self.worth + 1).min(if same { STILL * 2 } else if town.is_some() { 26 } else { 12 });
        // (On the way to the view from orbit, which has no past, less and less is kept of it: as far as
        // the picture moves, or it would tremble.)
        let up = town.as_ref().and_then(|t| t.over.as_ref().map(|o| (o.1, t.above))).zip(self.before.as_ref()).map_or(0.0, |((o, above), (b, _))| {
            let moved = (b.eye.distance(sees.eye) / above.max(1.0) as f64 + b.fore.distance(sees.fore)) as f32 * size[0] as f32;
            ((o - 0.3) / 0.7).max(0.0) * (moved / 3.0).min(1.0)
        });
        // (Few pictures a second: each counts for more, or what passes would trail as many behind it.)
        let gone = town.as_ref().map_or(0.0, |t| (t.time - self.clock).clamp(0.0, 0.1) * 60.0);
        self.clock = town.as_ref().map_or(0.0, |t| t.time);
        let late = if same || gone <= 1.01 { 0.0 } else { (1.0 - 0.962f32.powf(gone)).min(0.12) };
        let share = (1.0 / self.worth as f32).max(up).max(late);
        // (The clouds run when the simulation is played fast: the sky keeps as much less of its past, told
        // where a still picture says so.)
        let ran = town.as_ref().map_or(0.0, |t| (t.weather - self.weather).abs() * 86400.0 * 9.0 / 3000.0 / (2.0 * sees.up.length() as f32) * size[1] as f32);
        self.weather = town.as_ref().map_or(0.0, |t| t.weather);
        let sky = if same || ran < 0.2 { 0.0 } else { (0.045 + 0.06 * ran).min(0.45) };
        let v = |v: DVec3, w: f32| [v.x as f32, v.y as f32, v.z as f32, w];
        let before = self.before.as_ref().map(|b| b.0);
        // (Not at once: what the way there left behind is cleared first.)
        let rests = before.is_some_and(|b| b.eye.distance(sees.eye) < 0.002 && (b.fore.distance(sees.fore) + b.up.distance(sees.up)) * (size[1] as f64) < 0.1);
        self.rested = if rests { (self.rested + 1).min(REST) } else { 0 };
        let m = before.unwrap_or(sees).clip(sees.eye).as_mat4().to_cols_array();
        let mut u = [0.0f32; 32];
        u[..4].copy_from_slice(&v(sees.right, share));
        u[4..8].copy_from_slice(&v(sees.up, if same { 1.0 } else { sky }));
        u[8..12].copy_from_slice(&v(sees.fore, if before.is_none() { 1.0 } else { 0.5 * (self.rested as f32 / REST as f32 * 2.0 - 1.0).max(0.0) }));
        u[12..16].copy_from_slice(&[jitter[0], jitter[1], size[0] as f32, size[1] as f32]);
        u[16..].copy_from_slice(&m);
        queue.write_buffer(&pipes.settle_u, 0, bytemuck::cast_slice(&u));

        let view = wgpu::BindingResource::TextureView;
        let bind = |layout, r: &[wgpu::BindingResource]| {
            let entries: Vec<_> = r.iter().enumerate().map(|(k, r)| wgpu::BindGroupEntry { binding: k as u32, resource: r.clone() }).collect();
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("low picture"), layout, entries: &entries })
        };
        let [a, b] = [self.tick as usize % 2, (self.tick as usize + 1) % 2];
        let (was, into) = (&t.past[a], &t.past[b]);
        let smooth = wgpu::BindingResource::Sampler(&pipes.sampler);
        let settle_bg = bind(&pipes.settle_layout, &[pipes.settle_u.as_entire_binding(), view(&t.now), view(was), view(hdr), smooth.clone(), view(&t.now), view(&t.kept[a])]);
        let show_bg = bind(&pipes.settle_layout, &[pipes.settle_u.as_entire_binding(), view(&t.now), view(was), view(hdr), smooth, view(into), view(&t.kept[a])]);
        // (The city worlds have more to it.)
        if let Some(town) = &town {
            self.city.draw(device, queue, encoder, &t.now, size, planet_bg, hdr, &looks.puffs, &looks.sampler, &pipes.low, &sees, jitter, self.tick, town);
        }
        // (And the others: what lies in the shade of what grows there.)
        let low_bg = town.is_none().then(|| {
            let [open, deep] = self.wild.draw(device, queue, encoder, size, &sees, jitter, self.tick, depth);
            bind(&pipes.layout, &[view(hdr), view(&looks.puffs), wgpu::BindingResource::Sampler(&looks.sampler), pipes.low.as_entire_binding(), view(open), view(deep), view(mist.unwrap_or(hdr))])
        });
        let mut pass = |label, to: &[&wgpu::TextureView], pipeline: &wgpu::RenderPipeline, groups: &[&wgpu::BindGroup]| {
            let to: Vec<_> = to.iter().map(|view| Some(wgpu::RenderPassColorAttachment { view, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::BLACK), store: wgpu::StoreOp::Store } })).collect();
            let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
                label: Some(label),
                color_attachments: &to,
                timestamp_writes: crate::clock::drawn(label), ..Default::default()
            });
            pass.set_pipeline(pipeline);
            for (k, g) in groups.iter().enumerate() {
                pass.set_bind_group(k as u32, *g, &[]);
            }
            pass.draw(0..3, 0..1);
        };
        if let Some(low_bg) = &low_bg {
            pass("low picture", &[&t.now], &pipes.composite, &[planet_bg, low_bg]);
        }
        if town.is_some() {
            pass("settle", &[into, &t.kept[b]], &pipes.settle_city, &[&settle_bg]);
        } else {
            pass("settle", &[into], &pipes.settle, &[&settle_bg]);
        }
        pass("show", &[target], if town.is_some() { &pipes.show_city } else { &pipes.show }, &[&show_bg]);
        self.before = Some((sees, frame.to_vec()));
        self.tick = self.tick.wrapping_add(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [SETTLE.to_string(), settle_city(), low_text(), wild_text()] {
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }

    /// A point of the ground is found again where the frame before had it.
    #[test]
    fn the_ground_is_followed() {
        let at = |x: f64| Sees { eye: DVec3::new(x, 6.4e6, 0.0), right: DVec3::X * 0.5, up: DVec3::Y * 0.4, fore: -DVec3::Z };
        let (was, now) = (at(0.0), at(3.0));
        let p = was.clip(now.eye) * DVec4::new(-3.0, 0.0, -10.0, 1.0);
        assert!((p.x / p.w).abs() < 1e-9 && p.w > 0.0);
        let p = was.clip(now.eye) * DVec4::new(2.0, 4.0, -10.0, 1.0);
        assert!((p.x / p.w - 1.0).abs() < 1e-6 && (p.y / p.w - 1.0).abs() < 1e-6);
    }
}
