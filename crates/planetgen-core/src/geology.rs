//! Relief simulated on the GPU: water gathers over the whole sphere, cuts valleys and leaves
//! sediment (erode.wgsl). Run once per relief, coarse grids first, then read by the relief and
//! materials passes of the planet and of its detail patches (geology.wgsl).

use crate::preset::Preset;

/// Cells per cube face of the finest grid. Fixed: the same code gives the same valleys
/// whatever the resolution the planet is drawn at.
pub const RESOLUTION: u32 = 1024;
/// Finest grid for thumbnails and previews, which could not show the last one.
const SMALL: u32 = 512;

/// Finest grid to run for fields of `resolution` texels per face.
pub fn grid(resolution: u32) -> u32 {
    if resolution <= SMALL { SMALL } else { RESOLUTION }
}

/// Grids, coarse to fine, and the iterations run on each: the great valleys settle where an
/// iteration costs next to nothing.
const LEVELS: [(u32, u32); 4] = [(128, 240), (256, 200), (512, 140), (RESOLUTION, 90)];
/// Iterations sent to the GPU at once: short enough for other programs to draw in between.
const BATCH: u32 = 30;

/// The simulated relief, as cube textures (see `finish` in erode.wgsl).
#[derive(Clone)]
pub struct SimTextures {
    pub sim: wgpu::TextureView,
    pub slope: wgpu::TextureView,
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Uniforms {
    a: [f32; 4],
    b: [f32; 4],
}

/// What the simulation depends on (a planet whose colours change keeps it).
pub fn key(p: &Preset, grid: u32) -> String {
    let mut t = p.terrain.clone();
    // Only used when drawing.
    (t.displacement, t.bump, t.detail_frequency, t.detail_strength) = (0.0, 0.0, 0.0, 0.0);
    format!("{grid} {} {:?} {:?} {}", crate::rivers::has_rivers(p), t, p.climate, crate::rivers::key(&Preset { terrain: t.clone(), ..p.clone() }))
}

pub struct Geology {
    layout: wgpu::BindGroupLayout,
    start: wgpu::ComputePipeline,
    prolong: wgpu::ComputePipeline,
    step: wgpu::ComputePipeline,
    finish: wgpu::ComputePipeline,
}

impl Geology {
    pub fn new(device: &wgpu::Device) -> Self {
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("planetgen erode"),
            source: wgpu::ShaderSource::Wgsl(concat!(include_str!("shaders/noise.wgsl"), "\n", include_str!("shaders/erode.wgsl")).into()),
        });
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty, count: None };
        let read = || wgpu::BindingType::Texture {
            sample_type: wgpu::TextureSampleType::Float { filterable: false },
            view_dimension: wgpu::TextureViewDimension::D2Array,
            multisampled: false,
        };
        let write = |format| wgpu::BindingType::StorageTexture {
            access: wgpu::StorageTextureAccess::WriteOnly,
            format,
            view_dimension: wgpu::TextureViewDimension::D2Array,
        };
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("erode"),
            entries: &[
                entry(0, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }),
                entry(1, read()),
                entry(2, read()),
                entry(3, write(wgpu::TextureFormat::Rgba32Float)),
                entry(4, read()),
                entry(5, write(wgpu::TextureFormat::Rgba16Float)),
                entry(6, write(wgpu::TextureFormat::Rgba16Float)),
            ],
        });
        let pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("erode"),
            bind_group_layouts: &[Some(&layout)],
            ..Default::default()
        });
        let pipeline = |name: &str| {
            device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
                label: Some(name),
                layout: Some(&pl),
                module: &module,
                entry_point: Some(name),
                compilation_options: Default::default(),
                cache: None,
            })
        };
        Geology { start: pipeline("start"), prolong: pipeline("prolong"), step: pipeline("step_main"), finish: pipeline("finish"), layout }
    }

    /// Runs the simulation. `relief` draws the relief before erosion into a height texture of
    /// the given size, `grid` is the finest one.
    pub fn run(&self, device: &wgpu::Device, queue: &wgpu::Queue, p: &Preset, grid: u32, relief: impl Fn(&wgpu::TextureView, u32)) -> SimTextures {
        let texture = |n: u32, format| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some("erosion"),
                size: wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 6 },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format,
                usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::TEXTURE_BINDING,
                view_formats: &[],
            })
        };
        let view = |t: &wgpu::Texture, dimension| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(dimension), ..Default::default() });
        let array = |t: &wgpu::Texture| view(t, wgpu::TextureViewDimension::D2Array);
        let sim = texture(grid, wgpu::TextureFormat::Rgba16Float);
        let slope = texture(grid, wgpu::TextureFormat::Rgba16Float);
        // Stand-ins for the outputs a pass does not write.
        let spare = [texture(1, wgpu::TextureFormat::Rgba16Float), texture(1, wgpu::TextureFormat::Rgba16Float)].map(|t| array(&t));

        let k = p.simulation();
        // Impacts keep reshaping a cratered world faster than anything wears it down.
        let cut = k * (1.0 - 0.8 * p.terrain.craters.clamp(0.0, 1.0));
        let mut before: Option<(wgpu::TextureView, wgpu::TextureView)> = None;
        for &(n, steps) in LEVELS.iter().filter(|l| l.0 <= grid) {
            let base = array(&texture(n, wgpu::TextureFormat::Rg32Float));
            relief(&base, n);
            let states = [texture(n, wgpu::TextureFormat::Rgba32Float), texture(n, wgpu::TextureFormat::Rgba32Float)].map(|t| array(&t));
            let u = Uniforms {
                a: [n as f32, p.liquid.level, if p.liquid.level > -0.4 { 1.0 } else { 0.0 }, 0.06 * cut],
                b: [0.015, 0.015, 16.0, 0.2],
            };
            let buf = device.create_buffer(&wgpu::BufferDescriptor {
                label: Some("erode"),
                size: std::mem::size_of::<Uniforms>() as u64,
                usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
                mapped_at_creation: false,
            });
            queue.write_buffer(&buf, 0, bytemuck::bytes_of(&u));
            let bind = |from: &wgpu::TextureView, to: &wgpu::TextureView, coarse: &wgpu::TextureView, out: [&wgpu::TextureView; 2]| {
                let tex = |binding, v| wgpu::BindGroupEntry { binding, resource: wgpu::BindingResource::TextureView(v) };
                device.create_bind_group(&wgpu::BindGroupDescriptor {
                    label: Some("erode"),
                    layout: &self.layout,
                    entries: &[
                        wgpu::BindGroupEntry { binding: 0, resource: buf.as_entire_binding() },
                        tex(1, &base),
                        tex(2, from),
                        tex(3, to),
                        tex(4, coarse),
                        tex(5, out[0]),
                        tex(6, out[1]),
                    ],
                })
            };
            let groups = n.div_ceil(8);
            let run = |pipeline: &wgpu::ComputePipeline, bindings: &[&wgpu::BindGroup]| {
                let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("erode") });
                {
                    let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("erode"), timestamp_writes: None });
                    pass.set_pipeline(pipeline);
                    for bg in bindings {
                        pass.set_bind_group(0, *bg, &[]);
                        pass.dispatch_workgroups(groups, groups, 6);
                    }
                }
                queue.submit([enc.finish()]);
            };
            let none = [&spare[0], &spare[1]];
            match &before {
                None => run(&self.start, &[&bind(&states[1], &states[0], &base, none)]),
                Some((h, s)) => run(&self.prolong, &[&bind(s, &states[0], h, none)]),
            }
            let swap = [bind(&states[0], &states[1], &base, none), bind(&states[1], &states[0], &base, none)];
            // Even counts: the result ends in the first state.
            let mut left = steps / 2;
            while left > 0 {
                let now = left.min(BATCH / 2);
                run(&self.step, &(0..now).flat_map(|_| [&swap[0], &swap[1]]).collect::<Vec<_>>());
                left -= now;
            }
            if n == grid {
                run(&self.finish, &[&bind(&states[0], &states[1], &base, [&array(&sim), &array(&slope)])]);
            }
            let [s0, _] = states;
            before = Some((base, s0));
        }
        SimTextures { sim: view(&sim, wgpu::TextureViewDimension::Cube), slope: view(&slope, wgpu::TextureViewDimension::Cube) }
    }
}
