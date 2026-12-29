//! What the picture of the ground view has more on the worlds without cities (finish.rs): the light
//! that does not reach the foot of the trunks, the grass and the stones. The hollows of the cities
//! (low_occlusion.wgsl), over a few metres instead of a hundred, without what the walls send back.

use planetgen_core::pipelines;

use crate::finish::Sees;
use crate::finish_city::{OCCLUSION, bind, view};

const PICTURE: wgpu::TextureFormat = wgpu::TextureFormat::Rgba16Float;
const DEEP: u32 = 5;

/// The same search, as wide as what grows there is high.
fn hollows_text() -> String {
    let mut text = OCCLUSION.replace("\r\n", "\n");
    for (a, b) in [
        ("const WIDE: f32 = 140.0;", "fn wide_at(z: f32) -> f32 { return clamp(z * 0.16, 2.2, 45.0); }"),
        ("min(WIDE * per_m, 0.34 * C.size.y)", "min(wide_at(z) * per_m, 0.22 * C.size.y)"),
        ("d > WIDE * (", "d > wide_at(z) * ("),
        // (Two lines a pixel, each a little shorter: less grain in what stands under the trees.)
        ("const LINES: i32 = 1;", "const LINES: i32 = 2;"),
        ("const STEPS: i32 = 11;", "const STEPS: i32 = 8;"),
        // (Leaves and blades are thin, trunks are not.)
        ("let thick = 0.25 + 0.55 * d;", "let thick = 0.06 + 0.60 * d;"),
        ("let c = textureLoad(source, clamp(vec2i(to) / 2, vec2i(0), vec2i(textureDimensions(source)) - 1), 0).rgb;", "let c = vec3f(0.0);"),
    ] {
        debug_assert!(text.contains(a), "{a}");
        text = text.replace(a, b);
    }
    text
}

/// The picture of the other worlds, with it.
pub fn picture_text(low: &str) -> String {
    let mut text = low.to_string();
    for (a, b) in [
        ("let shut = mix(1.0, hollows(px, d), smoothstep(0.008, 0.070, d));", "let shut = shut_at(px, d, hdr.rgb);"),
        ("hdr.rgb * mix(1.0, shut, near)", "hdr.rgb * mix(vec3f(1.0), shut, near)"),
    ] {
        debug_assert!(text.contains(a), "{a}");
        text = text.replace(a, b);
    }
    format!("{text}\n{WILD}")
}

const WILD: &str = include_str!("shaders/low_wild.wgsl");

struct Pipes {
    deepen: wgpu::ComputePipeline,
    shrink: wgpu::ComputePipeline,
    hide: wgpu::ComputePipeline,
    calm: wgpu::ComputePipeline,
    layout: wgpu::BindGroupLayout,
    uniform: wgpu::Buffer,
    uniform_half: wgpu::Buffer,
}

struct Targets {
    size: [u32; 2],
    deeps: Vec<wgpu::TextureView>,
    deep_half: wgpu::TextureView,
    raw: wgpu::TextureView,
    facing: wgpu::TextureView,
    hidden: wgpu::TextureView,
    none: wgpu::TextureView,
    none_deep: wgpu::TextureView,
    none_a: wgpu::TextureView,
    none_b: wgpu::TextureView,
}

/// The depth of the ground pass (reversed, infinite) and its near plane, metres.
#[derive(Clone, Copy)]
pub struct Depth<'a> {
    pub view: &'a wgpu::TextureView,
    pub near: f32,
}

#[derive(Default)]
pub struct Wild {
    pipes: std::sync::OnceLock<Pipes>,
    targets: Option<Targets>,
}

impl Wild {
    fn compile(device: &wgpu::Device) -> Pipes {
        use wgpu::TextureViewDimension::D2;
        let tex = wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: false }, view_dimension: D2, multisampled: false };
        let depth = wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Depth, view_dimension: D2, multisampled: false };
        let out = |format| wgpu::BindingType::StorageTexture { access: wgpu::StorageTextureAccess::WriteOnly, format, view_dimension: D2 };
        let uniform = wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None };
        let types = [uniform, depth, tex, tex, tex, out(wgpu::TextureFormat::R32Float), out(PICTURE), out(PICTURE)];
        let entries: Vec<_> = types.iter().enumerate().map(|(k, &ty)| wgpu::BindGroupLayoutEntry { binding: k as u32, visibility: wgpu::ShaderStages::COMPUTE, ty, count: None }).collect();
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("wild hollows"), entries: &entries });
        let under = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("wild hollows"), bind_group_layouts: &[Some(&layout)], ..Default::default() });
        let text = hollows_text();
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("wild hollows"), source: wgpu::ShaderSource::Wgsl(text.as_str().into()) });
        let make = |name: &str, entry| pipelines::compute(device, name, &text, &module, Some(&under), entry);
        let numbers = || device.create_buffer(&wgpu::BufferDescriptor { label: Some("wild hollows"), size: 80, usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        Pipes { deepen: make("wild-deepen", "deepen"), shrink: make("wild-shrink", "shrink"), hide: make("wild-hide", "hide"), calm: make("wild-calm", "calm"), uniform: numbers(), uniform_half: numbers(), layout }
    }

    pub fn prepare(&self, device: &wgpu::Device) {
        self.pipes.get_or_init(|| Self::compile(device));
    }

    fn targets(&mut self, device: &wgpu::Device, size: [u32; 2]) {
        if self.targets.as_ref().is_some_and(|t| t.size == size) {
            return;
        }
        let tex = |label, [width, height]: [u32; 2], levels, format| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some(label),
                size: wgpu::Extent3d { width: width.max(1), height: height.max(1), depth_or_array_layers: 1 },
                mip_level_count: levels,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format,
                usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING,
                view_formats: &[],
            })
        };
        let level = |k, n| wgpu::TextureViewDescriptor { base_mip_level: k, mip_level_count: n, ..Default::default() };
        let half = [size[0].div_ceil(2), size[1].div_ceil(2)];
        let most = 32 - size[0].min(size[1]).max(1).leading_zeros();
        let far = wgpu::TextureFormat::R32Float;
        let deep = tex("wild distances", size, DEEP.min(most).max(2), far);
        let one = |label, size, format| tex(label, size, 1, format).create_view(&Default::default());
        self.targets = Some(Targets {
            size,
            deeps: (0..deep.mip_level_count()).map(|k| deep.create_view(&level(k, Some(1)))).collect(),
            deep_half: deep.create_view(&level(1, None)),
            raw: one("wild hollows", half, PICTURE),
            facing: one("wild facings", half, PICTURE),
            hidden: one("wild hollows calmed", half, PICTURE),
            none: one("nothing", [1, 1], PICTURE),
            none_deep: one("nothing deep", [1, 1], far),
            none_a: one("nothing out", [1, 1], PICTURE),
            none_b: one("nothing out", [1, 1], PICTURE),
        });
    }

    /// What `picture_text` reads: how much of the light comes to each place, and the distances, both at
    /// half the size of the picture.
    pub fn draw(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, size: [u32; 2], sees: &Sees, jitter: [f32; 2], tick: u32, depth: Depth) -> [&wgpu::TextureView; 2] {
        self.targets(device, size);
        let (p, t) = (self.pipes.get().expect("compiled"), self.targets.as_ref().expect("targets"));
        let half = [size[0].div_ceil(2), size[1].div_ceil(2)];
        let numbers = |[w, h]: [u32; 2], k: f32| {
            let (w, h) = (w as f32, h as f32);
            [
                [sees.right.length() as f32, sees.up.length() as f32, depth.near, (tick % 64) as f32],
                [w, h, 1.0 / w, 1.0 / h],
                [0.0; 4],
                [0.0; 4],
                [jitter[0] * k, jitter[1] * k, 0.0, 0.0],
            ]
        };
        queue.write_buffer(&p.uniform, 0, bytemuck::cast_slice(&numbers(size, 1.0)));
        queue.write_buffer(&p.uniform_half, 0, bytemuck::cast_slice(&numbers(half, 0.5)));
        let on = |w: u32, h: u32| (w.max(1).div_ceil(8), h.max(1).div_ceil(8));
        let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("wild hollows"), timestamp_writes: crate::clock::worked("wild hollows") });
        let mut run = |pipe: &wgpu::ComputePipeline, numbers: &wgpu::Buffer, r: [&wgpu::TextureView; 6], (x, y): (u32, u32)| {
            let bg = bind(device, &p.layout, &[numbers.as_entire_binding(), view(depth.view), view(r[0]), view(r[1]), view(r[2]), view(r[3]), view(r[4]), view(r[5])]);
            pass.set_pipeline(pipe);
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(x, y, 1);
        };
        run(&p.deepen, &p.uniform, [&t.none, &t.none, &t.none, &t.deeps[0], &t.none_a, &t.none_b], on(size[0], size[1]));
        for k in 1..t.deeps.len() {
            run(&p.shrink, &p.uniform, [&t.none, &t.deeps[k - 1], &t.none, &t.deeps[k], &t.none_a, &t.none_b], on(size[0] >> k, size[1] >> k));
        }
        run(&p.hide, &p.uniform_half, [&t.deep_half, &t.none, &t.none, &t.none_deep, &t.raw, &t.facing], on(half[0], half[1]));
        run(&p.calm, &p.uniform_half, [&t.deep_half, &t.raw, &t.facing, &t.none_deep, &t.hidden, &t.none_b], on(half[0], half[1]));
        [&t.hidden, &t.deep_half]
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [super::hollows_text(), super::picture_text(&crate::finish::low_text())] {
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }
}
