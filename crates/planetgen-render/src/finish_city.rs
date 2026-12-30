//! What the picture of the ground view has more over a city world (finish.rs): the light its hollows
//! do not get and that its walls send one another (low_occlusion.wgsl), the haze of its streets and
//! the sky above (low_city.wgsl), what spreads of its lights (low_bloom.wgsl).

use glam::{DVec3, Vec3};
use planetgen_core::pipelines;

pub(crate) const OCCLUSION: &str = include_str!("shaders/low_occlusion.wgsl");
const BLOOM: &str = include_str!("shaders/low_bloom.wgsl");
const CITY: &str = include_str!("shaders/low_city.wgsl");
const WET: &str = include_str!("shaders/city_wet.wgsl");
const PICTURE: wgpu::TextureFormat = wgpu::TextureFormat::Rgba16Float;
/// Sizes the distances are kept in, and those of the glare.
const DEEP: u32 = 5;
const GLOWS: u32 = 7;

/// What it has to know of the city and of the view.
pub struct Town<'a> {
    /// Of the ground pass: reversed, infinite.
    pub depth: &'a wgpu::TextureView,
    /// Its near plane, metres.
    pub near: f32,
    /// Height of the eye above the deck, metres.
    pub above: f32,
    /// Planet-fixed.
    pub sun: Vec3,
    /// How much of the land is built, 0 to 1.
    pub built: f32,
    /// The clock of what moves, seconds.
    pub time: f32,
    /// That of the weather, days.
    pub weather: f32,
    /// How much dust the works of the town fill its air with, 0 to 1.
    pub dust: f32,
    /// How much of a town of neon it is, wet and rose, 0 to 1.
    pub neon: f32,
    /// The number of its style (flora_city::Style): the towns of glass and those to come have an air of their own.
    pub style: f32,
    /// Radius of the sphere its streets are laid on, metres.
    pub sphere: f64,
    /// The same view drawn as from orbit, how much of it there is, and how near the ground is without it.
    pub over: Option<(&'a wgpu::TextureView, f32, f32)>,
    /// Draws the steam and the smoke of its works over the picture, told what its air lets through and the light of it.
    pub plumes: Option<Plumes<'a>>,
}

type Plumes<'a> = &'a dyn Fn(&mut wgpu::CommandEncoder, &wgpu::TextureView, [&wgpu::TextureView; 2], crate::plumes::Sight);

/// How much a city world is drawn as from orbit at an altitude (metres): 0 to 1, all of it from there on.
/// `night`: 0 by day, 1 by night, when it is the lights one sees and not the roofs: earlier.
pub fn from_orbit(p: &planetgen_core::Preset, altitude: f64, night: f64) -> f32 {
    if !p.is_city_world() {
        return 0.0;
    }
    // (The same streets in the same places: town/map.rs. The change is short.)
    let t = ((altitude - (23_000.0 - 16_000.0 * night)) / 6_000.0).clamp(0.0, 1.0);
    (t * t * (3.0 - 2.0 * t)) as f32
}

struct Pipes {
    deepen: wgpu::ComputePipeline,
    shrink: wgpu::ComputePipeline,
    colours: wgpu::ComputePipeline,
    melt: wgpu::ComputePipeline,
    hide: wgpu::ComputePipeline,
    calm: wgpu::ComputePipeline,
    spread: [wgpu::ComputePipeline; 2],
    first: wgpu::ComputePipeline,
    down: wgpu::ComputePipeline,
    up: wgpu::ComputePipeline,
    veil: wgpu::RenderPipeline,
    city: wgpu::RenderPipeline,
    expose: wgpu::RenderPipeline,
    hollow_layout: wgpu::BindGroupLayout,
    bloom_layout: wgpu::BindGroupLayout,
    city_layout: wgpu::BindGroupLayout,
    scene_layout: wgpu::BindGroupLayout,
    /// The numbers of the picture, and of the half of it the hollows are looked for on.
    uniform: wgpu::Buffer,
    uniform_half: wgpu::Buffer,
    sampler: wgpu::Sampler,
    /// What to show instead of the picture (tests): PLANETGEN_VILLE = ao, near, facing, bounce.
    show: f32,
}

struct Targets {
    size: [u32; 2],
    deep: wgpu::TextureView,
    /// From its second size on.
    deep_half: wgpu::TextureView,
    veil: [wgpu::TextureView; 2],
    deeps: Vec<wgpu::TextureView>,
    colours: wgpu::TextureView,
    /// Each of its sizes.
    tints: Vec<wgpu::TextureView>,
    raw: wgpu::TextureView,
    facing: wgpu::TextureView,
    hidden: wgpu::TextureView,
    scene: wgpu::TextureView,
    down: Vec<wgpu::TextureView>,
    up: Vec<wgpu::TextureView>,
    /// Stand in where a pass has no use for a texture.
    none: wgpu::TextureView,
    none_deep: wgpu::TextureView,
    none_a: wgpu::TextureView,
    none_b: wgpu::TextureView,
}

#[derive(Default)]
pub struct City {
    pipes: std::sync::OnceLock<Pipes>,
    targets: Option<Targets>,
    over: Option<([u32; 2], wgpu::TextureView)>,
}

/// The shader of its picture, after that of the other worlds.
fn text(low: &str) -> String {
    // (What flies has its distance below nought.)
    let (a, b) = ("c.a > 0.0 && c.a < 3.0", "c.a != 0.0 && abs(c.a) < 3.0");
    debug_assert!(low.contains(a));
    format!("{}\n{WET}\n{CITY}", low.replace(a, b))
}

pub(crate) type Buffers<'a> = &'a [wgpu::BindingResource<'a>];

pub(crate) fn view(t: &wgpu::TextureView) -> wgpu::BindingResource<'_> {
    wgpu::BindingResource::TextureView(t)
}

pub(crate) fn bind(device: &wgpu::Device, layout: &wgpu::BindGroupLayout, r: Buffers) -> wgpu::BindGroup {
    let entries: Vec<_> = r.iter().enumerate().map(|(k, r)| wgpu::BindGroupEntry { binding: k as u32, resource: r.clone() }).collect();
    device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("city picture"), layout, entries: &entries })
}

impl City {
    fn compile(device: &wgpu::Device, layout0: &wgpu::BindGroupLayout, low: &str) -> Pipes {
        use wgpu::TextureViewDimension::{D2, D3};
        use wgpu::{ShaderStages as At, TextureSampleType::Float};
        let layout = |label, at: At, types: &[wgpu::BindingType]| {
            let entries: Vec<_> = types.iter().enumerate().map(|(k, &ty)| wgpu::BindGroupLayoutEntry { binding: k as u32, visibility: at, ty, count: None }).collect();
            device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some(label), entries: &entries })
        };
        let tex = |filterable, view_dimension| wgpu::BindingType::Texture { sample_type: Float { filterable }, view_dimension, multisampled: false };
        let depth = wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Depth, view_dimension: D2, multisampled: false };
        let out = |format| wgpu::BindingType::StorageTexture { access: wgpu::StorageTextureAccess::WriteOnly, format, view_dimension: D2 };
        let uniform = wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None };
        let sampler = wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering);
        let hollow_layout = layout("city hollows", At::COMPUTE, &[uniform, depth, tex(false, D2), tex(false, D2), tex(false, D2), out(wgpu::TextureFormat::R32Float), out(PICTURE), out(PICTURE)]);
        let bloom_layout = layout("city glare", At::COMPUTE, &[tex(true, D2), tex(true, D2), sampler, out(PICTURE)]);
        let city_layout = layout("city picture", At::VERTEX_FRAGMENT, &[tex(false, D2), tex(true, D3), sampler, uniform, uniform, tex(false, D2), tex(false, D2), tex(false, D2), tex(false, D2), tex(false, D2), tex(false, D2), tex(true, D2)]);
        let scene_layout = layout("city exposure", At::FRAGMENT, &[tex(false, D2), tex(true, D2), sampler]);

        let module = |label, text: &str| device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(text.into()) });
        let under = |layouts: &[Option<&wgpu::BindGroupLayout>]| device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("city picture"), bind_group_layouts: layouts, ..Default::default() });
        let (hollow_m, bloom_m) = (module("city hollows", OCCLUSION), module("city glare", BLOOM));
        let (hollow_l, bloom_l) = (under(&[Some(&hollow_layout)]), under(&[Some(&bloom_layout)]));
        let hollow = |name: &str, entry| pipelines::compute(device, name, OCCLUSION, &hollow_m, Some(&hollow_l), entry);
        let bloom = |name: &str, entry| pipelines::compute(device, name, BLOOM, &bloom_m, Some(&bloom_l), entry);
        let text = text(low);
        let city_m = module("city picture", &text);
        let make = |name: &str, layouts: &[Option<&wgpu::BindGroupLayout>], vs: &str, fs: &str, outs: usize| {
            let layout = under(layouts);
            pipelines::with_cache(device, name, &text, |cache| {
                device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                    label: Some(name),
                    layout: Some(&layout),
                    vertex: wgpu::VertexState { module: &city_m, entry_point: Some(vs), compilation_options: Default::default(), buffers: &[] },
                    fragment: Some(wgpu::FragmentState { module: &city_m, entry_point: Some(fs), compilation_options: Default::default(), targets: &vec![Some(PICTURE.into()); outs] }),
                    primitive: Default::default(),
                    depth_stencil: None,
                    multisample: Default::default(),
                    multiview_mask: None,
                    cache,
                })
            })
        };
        let numbers = || device.create_buffer(&wgpu::BufferDescriptor { label: Some("city picture"), size: 160, usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        Pipes {
            deepen: hollow("city-deepen", "deepen"),
            shrink: hollow("city-shrink", "shrink"),
            colours: hollow("city-colours", "colours"),
            hide: hollow("city-hide", "hide"),
            calm: hollow("city-calm", "calm"),
            melt: hollow("city-melt", "melt"),
            spread: [hollow("city-spread-near", "spread_near"), hollow("city-spread-wide", "spread_wide")],
            first: bloom("city-glare-first", "first"),
            down: bloom("city-glare-down", "down"),
            up: bloom("city-glare-up", "up"),
            veil: make("city-veil", &[Some(layout0), Some(&city_layout)], "vs_city", "fs_veil", 2),
            city: make("city-picture", &[Some(layout0), Some(&city_layout)], "vs_city", "fs_city", 1),
            expose: make("city-expose", &[Some(layout0), Some(&city_layout), Some(&scene_layout)], "vs_low", "fs_expose", 1),
            hollow_layout,
            bloom_layout,
            city_layout,
            scene_layout,
            uniform: numbers(),
            uniform_half: numbers(),
            sampler: device.create_sampler(&wgpu::SamplerDescriptor { label: Some("city glare"), mag_filter: wgpu::FilterMode::Linear, min_filter: wgpu::FilterMode::Linear, ..Default::default() }),
            show: std::env::var("PLANETGEN_VILLE").ok().and_then(|v| ["ao", "near", "facing", "bounce"].iter().position(|&n| n == v)).map_or(0.0, |k| k as f32 + 1.0),
        }
    }

    pub fn over(&mut self, device: &wgpu::Device, size: [u32; 2]) -> wgpu::TextureView {
        if let Some((_, t)) = self.over.as_ref().filter(|(s, _)| *s == size) {
            return t.clone();
        }
        let t = device
            .create_texture(&wgpu::TextureDescriptor {
                label: Some("city from orbit"),
                size: wgpu::Extent3d { width: size[0], height: size[1], depth_or_array_layers: 1 },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: PICTURE,
                usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::RENDER_ATTACHMENT,
                view_formats: &[],
            })
            .create_view(&Default::default());
        self.over = Some((size, t.clone()));
        t
    }

    fn targets(&mut self, device: &wgpu::Device, size: [u32; 2]) {
        if self.targets.as_ref().is_some_and(|t| t.size == size) {
            return;
        }
        let tex = |label, [width, height]: [u32; 2], levels, format, more| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some(label),
                size: wgpu::Extent3d { width: width.max(1), height: height.max(1), depth_or_array_layers: 1 },
                mip_level_count: levels,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format,
                usage: wgpu::TextureUsages::TEXTURE_BINDING | more,
                view_formats: &[],
            })
        };
        let made = wgpu::TextureUsages::STORAGE_BINDING;
        let whole = |t: &wgpu::Texture| t.create_view(&Default::default());
        let each = |t: &wgpu::Texture| -> Vec<_> { (0..t.mip_level_count()).map(|k| t.create_view(&wgpu::TextureViewDescriptor { base_mip_level: k, mip_level_count: Some(1), ..Default::default() })).collect() };
        // (Small pictures have fewer sizes.)
        let most = |[w, h]: [u32; 2]| 32 - w.min(h).max(1).leading_zeros();
        let half = [size[0].div_ceil(2), size[1].div_ceil(2)];
        let deep = tex("city distances", size, DEEP.min(most(size)).max(2), wgpu::TextureFormat::R32Float, made);
        let quarter = [size[0].div_ceil(4), size[1].div_ceil(4)];
        let colours = tex("city colours", quarter, DEEP.min(most(quarter)), PICTURE, made);
        let glows = GLOWS.min(most(half));
        let (down, up) = (tex("city glare", half, glows, PICTURE, made), tex("city glare spread", half, glows, PICTURE, made));
        let small = |label, format| whole(&tex(label, [1, 1], 1, format, made));
        self.targets = Some(Targets {
            size,
            deeps: each(&deep),
            deep: whole(&deep),
            deep_half: deep.create_view(&wgpu::TextureViewDescriptor { base_mip_level: 1, ..Default::default() }),
            veil: ["what comes through", "light of the air"].map(|label| whole(&tex(label, half, 1, PICTURE, wgpu::TextureUsages::RENDER_ATTACHMENT))),
            colours: whole(&colours),
            tints: each(&colours),
            raw: whole(&tex("city hollows", half, 1, PICTURE, made)),
            facing: whole(&tex("city facings", half, 1, PICTURE, made)),
            hidden: whole(&tex("city hollows calmed", half, 1, PICTURE, made)),
            scene: whole(&tex("city picture", size, 1, PICTURE, wgpu::TextureUsages::RENDER_ATTACHMENT)),
            down: each(&down),
            up: each(&up),
            none: small("nothing", PICTURE),
            none_deep: small("nothing deep", wgpu::TextureFormat::R32Float),
            none_a: small("nothing out", PICTURE),
            none_b: small("nothing out", PICTURE),
        });
    }

    /// Compiles what it needs, ahead of time.
    pub fn prepare(&self, device: &wgpu::Device, layout0: &wgpu::BindGroupLayout, low: impl FnOnce() -> String) {
        self.pipes.get_or_init(|| Self::compile(device, layout0, &low()));
    }

    /// Draws the picture of one frame into `target`. `low`: the numbers of low_composite.wgsl.
    #[allow(clippy::too_many_arguments)]
    pub fn draw(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, target: &wgpu::TextureView, size: [u32; 2], planet_bg: &wgpu::BindGroup, hdr: &wgpu::TextureView, puffs: &wgpu::TextureView, soft: &wgpu::Sampler, low: &wgpu::Buffer, sees: &crate::finish::Sees, jitter: [f32; 2], tick: u32, town: &Town) {
        self.targets(device, size);
        let (p, t) = (self.pipes.get().expect("compiled"), self.targets.as_ref().expect("targets"));
        let (tx, ty) = (sees.right.length(), sees.up.length());
        let eye = |v: DVec3| [(v.dot(sees.right) / tx) as f32, (v.dot(sees.up) / ty) as f32, v.dot(sees.fore) as f32];
        let up = sees.eye.normalize();
        let (u, s) = (eye(up), eye(town.sun.as_dvec3()));
        let (w, h) = (size[0] as f32, size[1] as f32);
        let axis = |v: DVec3| { let v = v.normalize().as_vec3(); [v.x, v.y, v.z, 0.0] };
        // (As `lattice` in ground.wgsl.)
        let here = (up * town.sphere).to_array().map(|v| v.rem_euclid(32768.0) as f32);
        let numbers: [[f32; 4]; 10] = [
            [tx as f32, ty as f32, town.near, (tick % 64) as f32],
            [w, h, 1.0 / w, 1.0 / h],
            [u[0], u[1], u[2], town.above],
            [s[0], s[1], s[2], town.sun.as_dvec3().dot(up) as f32],
            [jitter[0], jitter[1], 0.35 + 0.65 * town.built, p.show],
            [town.over.map_or(0.0, |o| o.1), town.over.map_or(0.0, |o| o.2), town.dust, town.neon],
            [here[0], here[1], here[2], town.style],
            axis(sees.right),
            axis(sees.up),
            axis(sees.fore),
        ];
        queue.write_buffer(&p.uniform, 0, bytemuck::cast_slice(&numbers));
        let half = [size[0].div_ceil(2), size[1].div_ceil(2)];
        let mut numbers = numbers;
        let (hw, hh) = (half[0] as f32, half[1] as f32);
        numbers[1] = [hw, hh, 1.0 / hw, 1.0 / hh];
        numbers[4][..2].copy_from_slice(&[jitter[0] * 0.5, jitter[1] * 0.5]);
        queue.write_buffer(&p.uniform_half, 0, bytemuck::cast_slice(&numbers));

        let linear = || wgpu::BindingResource::Sampler(&p.sampler);
        let on = |w: u32, h: u32| (w.div_ceil(8), h.div_ceil(8));
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("city hollows"), timestamp_writes: crate::clock::worked("city hollows") });
            let mut run = |pipe: &wgpu::ComputePipeline, numbers: &wgpu::Buffer, r: [&wgpu::TextureView; 6], (x, y): (u32, u32)| {
                let bg = bind(device, &p.hollow_layout, &[numbers.as_entire_binding(), view(town.depth), view(r[0]), view(r[1]), view(r[2]), view(r[3]), view(r[4]), view(r[5])]);
                pass.set_pipeline(pipe);
                pass.set_bind_group(0, &bg, &[]);
                pass.dispatch_workgroups(x, y, 1);
            };
            let all = on(size[0], size[1]);
            run(&p.deepen, &p.uniform, [&t.none, &t.none, &t.none, &t.deeps[0], &t.none_a, &t.none_b], all);
            for k in 1..t.deeps.len() {
                run(&p.shrink, &p.uniform, [&t.none, &t.deeps[k - 1], &t.none, &t.deeps[k], &t.none_a, &t.none_b], on((size[0] >> k).max(1), (size[1] >> k).max(1)));
            }
            run(&p.colours, &p.uniform, [&t.none, hdr, &t.none, &t.none_deep, &t.tints[0], &t.none_b], on(size[0].div_ceil(4), size[1].div_ceil(4)));
            for k in 1..t.tints.len() {
                run(&p.melt, &p.uniform, [&t.none, &t.tints[k - 1], &t.none, &t.none_deep, &t.tints[k], &t.none_b], on((size[0].div_ceil(4) >> k).max(1), (size[1].div_ceil(4) >> k).max(1)));
            }
            let halved = on(half[0], half[1]);
            run(&p.hide, &p.uniform_half, [&t.deep_half, &t.colours, &t.none, &t.none_deep, &t.raw, &t.facing], halved);
            run(&p.calm, &p.uniform_half, [&t.deep_half, &t.raw, &t.facing, &t.none_deep, &t.hidden, &t.none_b], halved);
            run(&p.spread[0], &p.uniform_half, [&t.deep_half, &t.hidden, &t.facing, &t.none_deep, &t.raw, &t.none_b], halved);
            run(&p.spread[1], &p.uniform_half, [&t.deep_half, &t.raw, &t.facing, &t.none_deep, &t.hidden, &t.none_b], halved);
        }
        let picture = |veil: [&wgpu::TextureView; 2]| bind(device, &p.city_layout, &[view(hdr), view(puffs), wgpu::BindingResource::Sampler(soft), low.as_entire_binding(), p.uniform.as_entire_binding(), view(&t.hidden), view(&t.facing), view(&t.deep), view(town.over.map_or(&t.none, |o| o.0)), view(veil[0]), view(veil[1]), view(&t.colours)]);
        let (veil_bg, city_bg) = (picture([&t.none; 2]), picture([&t.veil[0], &t.veil[1]]));
        let draw = |label, to: &[&wgpu::TextureView], encoder: &mut wgpu::CommandEncoder, pipe: &wgpu::RenderPipeline, group: &wgpu::BindGroup, more: Option<&wgpu::BindGroup>| {
            let on: Vec<_> = to.iter().map(|&view| Some(wgpu::RenderPassColorAttachment { view, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::BLACK), store: wgpu::StoreOp::Store } })).collect();
            let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
                label: Some(label),
                color_attachments: &on,
                timestamp_writes: crate::clock::drawn(label), ..Default::default()
            });
            pass.set_pipeline(pipe);
            pass.set_bind_group(0, planet_bg, &[]);
            pass.set_bind_group(1, group, &[]);
            if let Some(more) = more {
                pass.set_bind_group(2, more, &[]);
            }
            pass.draw(0..3, 0..1);
        };
        draw("city veil", &[&t.veil[0], &t.veil[1]], encoder, &p.veil, &veil_bg, None);
        draw("city picture", &[&t.scene], encoder, &p.city, &city_bg, None);
        if let Some(plumes) = town.plumes {
            plumes(encoder, &t.scene, [&t.veil[0], &t.veil[1]], crate::plumes::Sight { a: [town.near, town.over.map_or(0.0, |o| o.1), town.above, town.built] });
        }
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("city glare"), timestamp_writes: crate::clock::worked("city glare") });
            let mut run = |pipe: &wgpu::ComputePipeline, from: &wgpu::TextureView, over: &wgpu::TextureView, to: &wgpu::TextureView, k: usize| {
                let bg = bind(device, &p.bloom_layout, &[view(from), view(over), linear(), view(to)]);
                let (x, y) = on((size[0].div_ceil(2) >> k).max(1), (size[1].div_ceil(2) >> k).max(1));
                pass.set_pipeline(pipe);
                pass.set_bind_group(0, &bg, &[]);
                pass.dispatch_workgroups(x, y, 1);
            };
            let last = t.down.len() - 1;
            for k in 0..=last {
                run(if k == 0 { &p.first } else { &p.down }, if k == 0 { &t.scene } else { &t.down[k - 1] }, &t.none, &t.down[k], k);
            }
            for k in (0..last).rev() {
                run(&p.up, if k + 1 == last { &t.down[last] } else { &t.up[k + 1] }, &t.down[k], &t.up[k], k);
            }
        }
        let glow = if t.up.len() > 1 { &t.up[0] } else { &t.down[0] };
        let scene_bg = bind(device, &p.scene_layout, &[view(&t.scene), view(glow), linear()]);
        draw("city exposure", &[target], encoder, &p.expose, &city_bg, Some(&scene_bg));
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [super::OCCLUSION.to_string(), super::BLOOM.to_string(), super::text(&crate::finish::low_text())] {
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }
}
