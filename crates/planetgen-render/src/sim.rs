//! The stateful atmosphere (shaders/sim.wgsl): a coarse grid on the cube faces, stepped on the
//! GPU, that remembers its own state, so weather can organise itself rather than follow a
//! script. The render layers read it as two filterable cubes (shaders/sim_view.wgsl).

use planetgen_core::{CONVEYOR_LAYERS, Conveyor};

/// Cells per cube face side.
pub const SIM_CELLS: u32 = 128;
/// Values read back for each cell (Atmosphere::read), and which one is the air's temperature
/// near the ground.
pub const FIELDS: usize = 32;
pub const GROUND_TEMPERATURE: usize = 28;
/// Longest step, hours (gravity waves must not cross a cell in one step).
const DT_MAX: f64 = 0.15;
/// Shortest worthwhile step, hours: at real-time speeds the air is stepped every ~minute.
const DT_MIN: f64 = 0.02;
/// A fresh atmosphere is run this long before it is shown, so it has settled (hours).
const SPINUP: f64 = 72.0;
/// Spin-up override, for diagnostics (0: SPINUP).
static SPINUP_OVERRIDE: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);

/// Runs fresh atmospheres this many hours before they are shown (diagnostics; 0: default).
pub fn set_spinup(hours: f64) {
    SPINUP_OVERRIDE.store(hours.to_bits(), std::sync::atomic::Ordering::Relaxed);
}

fn spinup() -> f64 {
    let v = f64::from_bits(SPINUP_OVERRIDE.load(std::sync::atomic::Ordering::Relaxed));
    if v > 0.0 { v } else { SPINUP }
}
/// How much faster than the air the sea runs during a spin-up (hence its weeks of settling
/// in a spin-up of days).
const OCEAN_SPINUP: f32 = 12.0;
/// At most this many steps a frame once running; faster simulation speeds lag behind.
const MAX_STEPS: usize = 24;
/// Further behind than this, the air does not go through all of the time in between: it is
/// taken as it is to just before the time asked, and goes on from there.
const MAX_JUMP: f64 = 48.0;
const PARAM_STRIDE: u64 = 256;
const MAX_PARAMS: u64 = 8192;

const STATE_FORMAT: wgpu::TextureFormat = wgpu::TextureFormat::Rgba32Float;
const VIEW_FORMAT: wgpu::TextureFormat = wgpu::TextureFormat::Rgba16Float;

struct Field {
    _tex: wgpu::Texture,
    view: wgpu::TextureView,
}

fn field(device: &wgpu::Device, label: &str, format: wgpu::TextureFormat) -> (Field, wgpu::Texture) {
    fields(device, label, format, 1)
}

/// `count` fields of six faces in one array (layers 6 i .. 6 i + 5).
fn fields(device: &wgpu::Device, label: &str, format: wgpu::TextureFormat, count: u32) -> (Field, wgpu::Texture) {
    let tex = device.create_texture(&wgpu::TextureDescriptor {
        label: Some(label),
        size: wgpu::Extent3d { width: SIM_CELLS, height: SIM_CELLS, depth_or_array_layers: 6 * count },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format,
        usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let view = tex.create_view(&wgpu::TextureViewDescriptor {
        dimension: Some(wgpu::TextureViewDimension::D2Array),
        ..Default::default()
    });
    (Field { _tex: tex.clone(), view }, tex)
}

/// The compiled passes of the atmosphere, the same for every one.
#[derive(Clone)]
pub struct Programs {
    init: wgpu::ComputePipeline,
    wind: wgpu::ComputePipeline,
    scalar: wgpu::ComputePipeline,
    view: wgpu::ComputePipeline,
    lag: wgpu::ComputePipeline,
    step_layout: wgpu::BindGroupLayout,
    view_layout: wgpu::BindGroupLayout,
    lag_layout: wgpu::BindGroupLayout,
    params_layout: wgpu::BindGroupLayout,
}

pub struct Atmosphere {
    programs: Programs,
    params: wgpu::Buffer,
    params_bg: wgpu::BindGroup,
    /// Bind groups by parity of the current state: init (writes state 0), wind and scalar
    /// steps from state `cur`, and the view from state `cur`.
    init_bg: wgpu::BindGroup,
    wind_bg: [wgpu::BindGroup; 2],
    scalar_bg: [wgpu::BindGroup; 2],
    view_bg: [wgpu::BindGroup; 2],
    /// The cloud trajectories' pass, by parity of the trajectories then of the state.
    lag_bg: [[wgpu::BindGroup; 2]; 2],
    lag_cur: usize,
    /// Where the air over each place was at the weather keyframes: a cube array, a cube per
    /// phase (sim_lag.wgsl).
    pub lag_view: wgpu::TextureView,
    /// The state as the render layers read it: the air, and the sea (a cube array of five, with the
    /// ground and the ribbons of the great overturning).
    pub view_a: wgpu::TextureView,
    pub view_b: wgpu::TextureView,
    /// Wind of the upper layer.
    pub view_c: wgpu::TextureView,
    /// The states (a, b, c) of each parity, for reading back.
    state_tex: [[wgpu::Texture; 3]; 2],
    /// The great overturning of the seas (planetgen_core::Conveyor), and how strong it is.
    conveyor: wgpu::Buffer,
    conveyor_strength: f32,
    cur: usize,
    /// Simulated time of the state, hours, and what it was started for.
    t: f64,
    key: String,
    /// Bumped at each restart: what was baked from the old atmosphere is stale.
    pub epoch: u64,
}

impl Programs {
    pub fn new(device: &wgpu::Device, layout0: &wgpu::BindGroupLayout, sim_src: String, view_src: String, lag_src: String) -> Self {
        let sampled = |binding| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::COMPUTE,
            ty: wgpu::BindingType::Texture {
                sample_type: wgpu::TextureSampleType::Float { filterable: false },
                view_dimension: wgpu::TextureViewDimension::D2Array,
                multisampled: false,
            },
            count: None,
        };
        let storage = |binding, format| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::COMPUTE,
            ty: wgpu::BindingType::StorageTexture {
                access: wgpu::StorageTextureAccess::WriteOnly,
                format,
                view_dimension: wgpu::TextureViewDimension::D2Array,
            },
            count: None,
        };
        let belt = |binding| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::COMPUTE,
            ty: wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None },
            count: None,
        };
        // Inputs a, b, c at 0, 1, 4; outputs at 2, 3, 5; the great overturning at 6.
        let step_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("atmosphere state"),
            entries: &[sampled(0), sampled(1), storage(2, STATE_FORMAT), storage(3, STATE_FORMAT), sampled(4), storage(5, STATE_FORMAT), belt(6)],
        });
        let view_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("atmosphere view"),
            entries: &[sampled(0), sampled(1), storage(2, VIEW_FORMAT), storage(3, VIEW_FORMAT), sampled(4), storage(5, VIEW_FORMAT), belt(6)],
        });
        let lag_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("cloud trajectories"),
            entries: &[sampled(0), sampled(1), sampled(2), storage(3, STATE_FORMAT), storage(4, VIEW_FORMAT)],
        });
        let params_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("atmosphere step"),
            entries: &[wgpu::BindGroupLayoutEntry {
                binding: 0,
                visibility: wgpu::ShaderStages::COMPUTE,
                ty: wgpu::BindingType::Buffer {
                    ty: wgpu::BufferBindingType::Uniform,
                    has_dynamic_offset: true,
                    min_binding_size: wgpu::BufferSize::new(32),
                },
                count: None,
            }],
        });
        let sim_module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("atmosphere"),
            source: wgpu::ShaderSource::Wgsl(sim_src.as_str().into()),
        });
        let view_module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("atmosphere view"),
            source: wgpu::ShaderSource::Wgsl(view_src.as_str().into()),
        });
        let lag_module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("cloud trajectories"),
            source: wgpu::ShaderSource::Wgsl(lag_src.as_str().into()),
        });
        let lag_pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("cloud trajectories"),
            bind_group_layouts: &[Some(layout0), Some(&lag_layout), Some(&params_layout)],
            ..Default::default()
        });
        let step_pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("atmosphere"),
            bind_group_layouts: &[Some(layout0), Some(&step_layout), Some(&params_layout)],
            ..Default::default()
        });
        let view_pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("atmosphere view"),
            bind_group_layouts: &[Some(layout0), Some(&view_layout)],
            ..Default::default()
        });
        let pipeline = |layout: &wgpu::PipelineLayout, module: &wgpu::ShaderModule, source: &str, entry: &str| {
            planetgen_core::pipelines::compute(device, &format!("atmosphere-{entry}"), source, module, Some(layout), entry)
        };
        let (init, wind, scalar, view, lag) = std::thread::scope(|s| {
            let init = s.spawn(|| pipeline(&step_pl, &sim_module, &sim_src, "init_main"));
            let wind = s.spawn(|| pipeline(&step_pl, &sim_module, &sim_src, "wind_main"));
            let scalar = s.spawn(|| pipeline(&step_pl, &sim_module, &sim_src, "scalar_main"));
            let view = s.spawn(|| pipeline(&view_pl, &view_module, &view_src, "view_main"));
            let lag = pipeline(&lag_pl, &lag_module, &lag_src, "lag_main");
            let done = "atmosphere pipeline";
            (init.join().expect(done), wind.join().expect(done), scalar.join().expect(done), view.join().expect(done), lag)
        });
        Programs { init, wind, scalar, view, lag, step_layout, view_layout, lag_layout, params_layout }
    }
}

impl Atmosphere {
    /// Simulated time the state has reached, hours.
    pub fn time(&self) -> f64 {
        self.t
    }

    /// Whether advancing with this key starts another planet's atmosphere: set_conveyor first.
    pub fn is_new(&self, key: &str) -> bool {
        key != self.key
    }

    /// Hands over the great overturning of the planet's seas, SIM_CELLS a side.
    pub fn set_conveyor(&mut self, queue: &wgpu::Queue, c: &Conveyor) {
        self.conveyor_strength = c.strength;
        queue.write_buffer(&self.conveyor, 0, bytemuck::cast_slice(&c.fields));
    }

    pub fn new(device: &wgpu::Device, programs: Programs) -> Self {
        let Programs { step_layout, view_layout, lag_layout, params_layout, .. } = &programs;
        // State a holds six fields: the air (layers 0..5), its clouds and ground (6..11), the
        // sea's surface (12..17), its depths (18..23), the winds' push on it and its circulation
        // (24..29), and the temperatures near the ground (30..35).
        let (a0, a0t) = fields(device, "atmosphere a0", STATE_FORMAT, 6);
        let (a1, a1t) = fields(device, "atmosphere a1", STATE_FORMAT, 6);
        let (b0, b0t) = field(device, "atmosphere b0", STATE_FORMAT);
        let (b1, b1t) = field(device, "atmosphere b1", STATE_FORMAT);
        let (c0, c0t) = field(device, "atmosphere c0", STATE_FORMAT);
        let (c1, c1t) = field(device, "atmosphere c1", STATE_FORMAT);
        // Written by the passes that have no use for some of their outputs.
        let (scratch, _) = fields(device, "atmosphere scratch", STATE_FORMAT, 6);
        let (scratch2, _) = field(device, "atmosphere scratch 2", STATE_FORMAT);
        // The air (layers 0..5), the sea (6..11), the ground (12..17) and the ribbons of the
        // great overturning (18..29).
        let (va, va_tex) = fields(device, "atmosphere view a", VIEW_FORMAT, 5);
        let (vb, vb_tex) = field(device, "atmosphere view b", VIEW_FORMAT);
        let (vc, vc_tex) = field(device, "atmosphere view c", VIEW_FORMAT);
        let (l0, _) = fields(device, "cloud trajectories a", STATE_FORMAT, 2);
        let (l1, _) = fields(device, "cloud trajectories b", STATE_FORMAT, 2);
        let (lv, lv_tex) = fields(device, "cloud trajectories view", VIEW_FORMAT, 2);
        let cube = |t: &wgpu::Texture| {
            t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::Cube), ..Default::default() })
        };
        // The great overturning of the seas, worked out on the CPU for each planet.
        // (A buffer: the passes already read as many textures as a device must allow.)
        let conveyor = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("great overturning"),
            size: (SIM_CELLS * SIM_CELLS * CONVEYOR_LAYERS * 16) as u64,
            usage: wgpu::BufferUsages::STORAGE | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        // [in a, in b, out a, out b, in c, out c]
        let group = |layout: &wgpu::BindGroupLayout, label, v: [&wgpu::TextureView; 6]| {
            let entries: Vec<wgpu::BindGroupEntry> = v
                .into_iter()
                .enumerate()
                .map(|(i, v)| wgpu::BindGroupEntry { binding: i as u32, resource: wgpu::BindingResource::TextureView(v) })
                .chain([wgpu::BindGroupEntry { binding: 6, resource: conveyor.as_entire_binding() }])
                .collect();
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some(label), layout, entries: &entries })
        };
        let (a, b, c) = ([&a0.view, &a1.view], [&b0.view, &b1.view], [&c0.view, &c1.view]);
        let (s, s2) = (&scratch.view, &scratch2.view);
        let params = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("atmosphere steps"),
            size: PARAM_STRIDE * MAX_PARAMS,
            usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        let params_bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("atmosphere steps"),
            layout: params_layout,
            entries: &[wgpu::BindGroupEntry {
                binding: 0,
                resource: wgpu::BindingResource::Buffer(wgpu::BufferBinding { buffer: &params, offset: 0, size: wgpu::BufferSize::new(32) }),
            }],
        });
        // [trajectories in, lower wind, upper wind, trajectories out, view]
        let lag_group = |li: usize, si: usize| {
            let (i, o) = if li == 0 { (&l0.view, &l1.view) } else { (&l1.view, &l0.view) };
            let v: [&wgpu::TextureView; 5] = [i, b[si], c[si], o, &lv.view];
            let entries: Vec<wgpu::BindGroupEntry> =
                (0..5).map(|i| wgpu::BindGroupEntry { binding: i as u32, resource: wgpu::BindingResource::TextureView(v[i]) }).collect();
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("cloud trajectories"), layout: lag_layout, entries: &entries })
        };
        let lag_bg = [[lag_group(0, 0), lag_group(0, 1)], [lag_group(1, 0), lag_group(1, 1)]];
        Atmosphere {
            lag_bg,
            lag_cur: 0,
            lag_view: lv_tex.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::CubeArray),
                ..Default::default()
            }),
            init_bg: group(step_layout, "atmosphere init", [a[1], b[1], a[0], b[0], c[1], c[0]]),
            // Winds: read state cur, write the winds of the other state.
            wind_bg: [
                group(step_layout, "atmosphere wind", [a[0], b[0], s, b[1], c[0], c[1]]),
                group(step_layout, "atmosphere wind", [a[1], b[1], s, b[0], c[1], c[0]]),
            ],
            // Scalars: read state cur and the new winds, write the other state.
            scalar_bg: [
                group(step_layout, "atmosphere heat", [a[0], b[1], a[1], s, c[1], s2]),
                group(step_layout, "atmosphere heat", [a[1], b[0], a[0], s, c[0], s2]),
            ],
            view_bg: [
                group(view_layout, "atmosphere view", [a[0], b[0], &va.view, &vb.view, c[0], &vc.view]),
                group(view_layout, "atmosphere view", [a[1], b[1], &va.view, &vb.view, c[1], &vc.view]),
            ],
            params,
            params_bg,
            view_a: va_tex.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::CubeArray),
                ..Default::default()
            }),
            view_b: cube(&vb_tex),
            view_c: cube(&vc_tex),
            state_tex: [[a0t, b0t, c0t], [a1t, b1t, c1t]],
            conveyor,
            programs,
            conveyor_strength: 0.0,
            cur: 0,
            t: 0.0,
            key: String::new(),
            epoch: 0,
        }
    }

    /// The current state, read back: for each cell, state a (temperature, vapour, cloud water,
    /// pressure anomaly), b (lower wind xyz, unused), c (upper wind), d (convective cloud
    /// water, cirrus ice, soil moisture, convective vigour), the sea's surface (current xyz,
    /// temperature) and depths (current xyz, upwelling), the winds' push on it (xyz) and its
    /// stream function, the temperature near the ground and the one snow lies by (2 unused).
    pub fn read(&self, device: &wgpu::Device, queue: &wgpu::Queue) -> anyhow::Result<Vec<[f32; FIELDS]>> {
        let n = SIM_CELLS;
        let row = n * 16;
        let bytes = (row * n * 36) as u64;
        let mut out = Vec::new();
        let mut halves = Vec::new();
        for (k, tex) in self.state_tex[self.cur].iter().enumerate() {
            let layers = if k == 0 { 36 } else { 6 };
            let buf = device.create_buffer(&wgpu::BufferDescriptor {
                label: Some("atmosphere readback"),
                size: bytes,
                usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
                mapped_at_creation: false,
            });
            let mut enc = device.create_command_encoder(&Default::default());
            enc.copy_texture_to_buffer(
                tex.as_image_copy(),
                wgpu::TexelCopyBufferInfo { buffer: &buf, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(n) } },
                wgpu::Extent3d { width: n, height: n, depth_or_array_layers: layers },
            );
            queue.submit([enc.finish()]);
            let slice = buf.slice(..);
            slice.map_async(wgpu::MapMode::Read, |r| r.expect("atmosphere readback"));
            device.poll(wgpu::PollType::wait_indefinitely())?;
            let v: Vec<f32> = bytemuck::cast_slice(&slice.get_mapped_range()?).to_vec();
            halves.push(v);
        }
        let f = (n * n * 6) as usize;
        for i in 0..f {
            let mut cell = [0.0f32; FIELDS];
            cell[0..4].copy_from_slice(&halves[0][i * 4..i * 4 + 4]);
            cell[4..8].copy_from_slice(&halves[1][i * 4..i * 4 + 4]);
            cell[8..12].copy_from_slice(&halves[2][i * 4..i * 4 + 4]);
            for (k, j) in [(12, i + f), (16, i + 2 * f), (20, i + 3 * f), (24, i + 4 * f), (28, i + 5 * f)] {
                cell[k..k + 4].copy_from_slice(&halves[0][j * 4..j * 4 + 4]);
            }
            out.push(cell);
        }
        Ok(out)
    }

    /// Brings the atmosphere to `hours` of simulated time, recording the steps into `encoder`
    /// (`bg0`: the render layers' data, without these views bound). A new `key` (another
    /// planet, climate or spin) or going back in time restarts it, with a spin-up; a long
    /// jump ahead, or a pace too fast to follow, carries the same weather on from there. Returns whether its state changed.
    pub fn advance(&mut self, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, bg0: &wgpu::BindGroup, key: &str, hours: f64) -> bool {
        let restart = key != self.key || hours < self.t - 1e-6;
        let mut params: Vec<[f32; 8]> = Vec::new();
        if restart {
            self.t = hours - spinup();
            self.key = key.to_string();
            self.epoch += 1;
            params.push([self.t as f32, 0.0, 0.0, 0.0, 0.0, 0.0, self.conveyor_strength, 0.0]);
        }
        // (Restarting there would show the same newborn weather over and over at the fastest
        // paces.) The sea makes up for some of the time passed over, and the clouds'
        // trajectories start anew.
        let skipped = if !restart && hours - self.t > MAX_JUMP { hours - self.t } else { 0.0 };
        if skipped > 0.0 {
            self.t = hours - DT_MAX * MAX_STEPS as f64;
            self.epoch += 1;
        }
        let remaining = hours - self.t;
        let mut steps = 0usize;
        let mut dt = 0.0;
        if remaining >= DT_MIN || (restart && remaining > 0.0) {
            let need = (remaining / DT_MAX).ceil().max(1.0) as usize;
            steps = if restart { need } else { need.min(MAX_STEPS) };
            dt = if steps == need { remaining / steps as f64 } else { DT_MAX };
        }
        // Each step also carries the clouds' trajectories, resetting a phase when it passes a
        // weather keyframe (sim_lag.wgsl).
        let key_h = crate::WEATHER_KEY_DAYS as f64 * 24.0;
        // The step that last resets each phase.
        let mut last = [None; 2];
        for i in 0..steps {
            let (t0, t1) = (self.t + dt * i as f64, self.t + dt * (i as f64 + 1.0));
            let (k0, k1) = ((t0 / key_h).floor() as i64, (t1 / key_h).floor() as i64);
            let (mut reset, since) = if k1 > k0 { ((k1.rem_euclid(2) + 1) as f32, (t1 - k1 as f64 * key_h) as f32) } else { (0.0, 0.0) };
            if skipped > 0.0 && i == 0 {
                reset = 3.0;
            }
            for (phase, last) in last.iter_mut().enumerate() {
                if reset == 3.0 || reset == (phase + 1) as f32 {
                    *last = Some(i);
                }
            }
            // The sea runs faster through a spin-up: its currents and temperatures take weeks
            // to settle.
            let ocean = if restart { OCEAN_SPINUP } else { (skipped / (DT_MAX * MAX_STEPS as f64)).clamp(1.0, OCEAN_SPINUP as f64) as f32 };
            // Its circulation is first balanced basin by basin, then finer and finer.
            let reach = if restart { (8.0 * (1.0 - 1.5 * i as f32 / steps as f32)).max(1.0) } else { 1.0 };
            params.push([t1 as f32, dt as f32, reset, since, ocean, reach, self.conveyor_strength, 0.0]);
        }
        if params.is_empty() {
            return false;
        }
        // What the trajectories were before both phases start anew is lost: a spin-up only
        // follows them from there.
        let follow = last[0].zip(last[1]).map_or(0, |(a, b)| a.min(b));
        let mut bytes = vec![0u8; params.len() * PARAM_STRIDE as usize];
        for (i, p) in params.iter().enumerate() {
            bytes[i * PARAM_STRIDE as usize..i * PARAM_STRIDE as usize + 32].copy_from_slice(bytemuck::bytes_of(p));
        }
        queue.write_buffer(&self.params, 0, &bytes);
        let groups = SIM_CELLS.div_ceil(8);
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("atmosphere"), timestamp_writes: None });
            pass.set_bind_group(0, bg0, &[]);
            let mut k = 0u32;
            if restart {
                pass.set_pipeline(&self.programs.init);
                pass.set_bind_group(1, &self.init_bg, &[]);
                pass.set_bind_group(2, &self.params_bg, &[0]);
                pass.dispatch_workgroups(groups, groups, 6);
                self.cur = 0;
                k = 1;
            }
            for i in 0..steps {
                let off = (k as u64 * PARAM_STRIDE) as u32;
                pass.set_pipeline(&self.programs.wind);
                pass.set_bind_group(1, &self.wind_bg[self.cur], &[]);
                pass.set_bind_group(2, &self.params_bg, &[off]);
                pass.dispatch_workgroups(groups, groups, 6);
                pass.set_pipeline(&self.programs.scalar);
                pass.set_bind_group(1, &self.scalar_bg[self.cur], &[]);
                pass.dispatch_workgroups(groups, groups, 6);
                self.cur = 1 - self.cur;
                if i >= follow {
                    pass.set_pipeline(&self.programs.lag);
                    pass.set_bind_group(1, &self.lag_bg[self.lag_cur][self.cur], &[]);
                    pass.dispatch_workgroups(groups, groups, 6);
                    self.lag_cur = 1 - self.lag_cur;
                }
                k += 1;
            }
            pass.set_pipeline(&self.programs.view);
            pass.set_bind_group(1, &self.view_bg[self.cur], &[]);
            pass.dispatch_workgroups(groups, groups, 6);
        }
        self.t += dt * steps as f64;
        true
    }
}

/// Saturation vapour as the shaders have it (qsat and slider_kelvin in common.wgsl).
fn qsat(t: f32) -> f32 {
    let k = if t < 0.0 {
        273.15 + 45.0 * t
    } else if t < 1.0 {
        273.15 + 30.0 * t
    } else if t < 2.0 {
        303.15 + 35.0 * (t - 1.0)
    } else {
        338.15 + 150.0 * (t - 2.0)
    };
    (0.065 * (k - 273.15)).exp().clamp(0.004, 80.0)
}

fn smoothstep(e0: f32, e1: f32, x: f32) -> f32 {
    let t = ((x - e0) / (e1 - e0)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// What the clouds of a cell take from its state, whatever the gain.
struct Sky {
    /// Area it covers on the sphere.
    w: f64,
    humid: f32,
    water: f32,
    convective: f32,
}

fn sky(cells: &[[f32; FIELDS]]) -> Vec<Sky> {
    let n = SIM_CELLS as usize;
    let one = |i: usize, c: &[f32; FIELDS]| {
        let (x, y) = (i % n, (i / n) % n);
        let a = (x as f32 + 0.5) / n as f32 * 2.0 - 1.0;
        let b = (y as f32 + 0.5) / n as f32 * 2.0 - 1.0;
        let rh = (c[1] / qsat(c[0])).clamp(0.0, 1.2);
        Sky {
            w: (1.0 + a * a + b * b).powf(-1.5) as f64,
            humid: smoothstep(0.3, 0.72, rh) * (0.95 - 0.7 * smoothstep(-8.0, 8.0, c[3])),
            water: c[2],
            convective: c[12],
        }
    };
    cells.iter().enumerate().map(|(i, c)| one(i, c)).collect()
}

/// Share of the sky the simulated clouds cover with a gain `g` (as sim_clouds in
/// common.wgsl reads them), over the cells of a state read back by `Atmosphere::read`, each
/// weighed by the area it covers on the sphere.
fn cloud_share(sky: &[Sky], g: f32) -> f32 {
    let mut sum = 0.0f64;
    let mut wsum = 0.0f64;
    for c in sky {
        let humid = c.humid * g.min(1.0);
        let la = smoothstep(0.0, 0.1, c.water * g).max(humid).clamp(0.0, 1.0);
        let ca = smoothstep(0.0, 0.3, c.convective * g);
        // Share of the texture above each kind's threshold (it spreads over about 0.1..0.9).
        let fl = ((0.72 * la - 0.1) / 0.8).clamp(0.0, 1.0);
        let fc = ((ca * 0.75 - 0.08) / 0.8).clamp(0.0, 1.0);
        sum += c.w * (1.0 - (1.0 - fl) * (1.0 - fc)) as f64;
        wsum += c.w;
    }
    (sum / wsum.max(1e-9)) as f32
}

/// The gain that leaves `coverage` of the sky under the simulated clouds, on average; None
/// when the atmosphere holds too little water for half of it.
pub fn cloud_gain(cells: &[[f32; FIELDS]], coverage: f32) -> Option<f32> {
    let (mut lo, mut hi) = (0.01f32, 200.0f32);
    let sky = sky(cells);
    let most = cloud_share(&sky, hi);
    if most < coverage * 0.5 {
        return None;
    }
    if most <= coverage {
        return Some(hi);
    }
    for _ in 0..30 {
        let mid = (lo * hi).sqrt();
        if cloud_share(&sky, mid) < coverage {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    Some((lo * hi).sqrt())
}
