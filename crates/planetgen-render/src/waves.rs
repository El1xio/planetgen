//! The waves of the ground view's sea, from the spectrum of a wind sea.
//!
//! The wind and the water it has blown over give how much energy each length of wave holds
//! (JONSWAP) and which ways they run (Hasselmann). A Fourier transform on the GPU sums them all
//! (waves.wgsl) into three square tiles, long waves, chop and wavelets, that no length is
//! counted twice in. To them is added a swell, long and regular, come from a storm far away. Only
//! the look of the water comes from here: its height leans the light and the eye, moves no shore.

use std::f64::consts::{PI, TAU};

use glam::{DVec2, DVec3};
use planetgen_core::{Preset, pipelines};

const WAVES: &str = include_str!("shaders/waves.wgsl");
const SHRINK: &str = include_str!("shaders/waves_shrink.wgsl");

const N: usize = 256;
pub const TILES: usize = 3;
/// The tiles whose height is kept too, and where the foam lay earlier: each has a second layer, after
/// the `TILES` first ones.
const DEEP: usize = 2;
/// Side of each tile, metres, and how far it is turned from the wind (so that they never repeat
/// together, nor in line).
const SIDES: [f64; TILES] = [613.0, 97.0, 17.0];
const TURNS: [f64; TILES] = [0.35, -0.61, 1.13];
/// The lengths of waves each holds: from one to the next, metres.
const LENGTHS: [f64; TILES + 1] = [1e6, 10.0, 1.6, 0.28];
/// Water the wind has blown over, metres.
const FETCH: f64 = 150_000.0;
/// After which every wave is back where it was (waves.wgsl), seconds.
const PERIOD: f32 = 512.0;
/// The moments whose crests left the foam one still sees, seconds ago (waves.wgsl).
const LINGERS: [f32; 4] = [1.6, 3.2, 5.2, 7.8];
/// The swell: length of its waves, metres, how much that varies, which way it runs from the wind.
const SWELL: f64 = 118.0;
const SWELL_BAND: f64 = 0.16;
const SWELL_TURN: f64 = 0.75;

/// What the waves of a world depend on.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Weather {
    /// Metres per second.
    wind: f64,
    /// m/s²
    gravity: f64,
}

impl Weather {
    pub fn of(p: &Preset) -> Weather {
        // (By `Preset::biota`, as `sea_state` in ground_sea.wgsl.)
        let wind = match p.biota() {
            31 => 17.0,
            8 | 14 | 15 | 24 | 29 => 5.0,
            _ => 8.0,
        };
        Weather { wind, gravity: (planetgen_core::facts(p).gravity_g * 9.81).clamp(1.0, 40.0) }
    }

    /// Pulsation of the strongest waves.
    fn peak(&self) -> f64 {
        22.0 * (self.gravity * self.gravity / (self.wind * FETCH)).cbrt()
    }

    /// Energy of the waves of a wave vector (x along the wind), m⁴.
    fn energy(&self, k: DVec2) -> f64 {
        let (g, len, wp) = (self.gravity, k.length(), self.peak());
        let w = (g * len).sqrt();
        let alpha = 0.076 * (self.wind * self.wind / (FETCH * g)).powf(0.22);
        let sigma = if w <= wp { 0.07 } else { 0.09 };
        let r = (-(w - wp).powi(2) / (2.0 * (sigma * wp).powi(2))).exp();
        let along = alpha * g * g / w.powi(5) * (-1.25 * (wp / w).powi(4)).exp() * 3.3f64.powf(r);
        let p = w / wp;
        let s = if p <= 1.0 { 6.97 * p.powf(4.06) } else { 9.77 * p.powf(-2.33 - 1.45 * (self.wind * wp / g - 1.17)) };
        let across = spread(s) * (k.y.atan2(k.x) * 0.5).cos().abs().powf(2.0 * s);
        // Per pulsation, then per wave vector.
        along * across * 0.5 * (g / len).sqrt() / len + self.swell(k)
    }

    /// The share of the swell in it: a narrow heap around its own wave.
    fn swell(&self, k: DVec2) -> f64 {
        // Height from trough to crest: a metre on a usual sea, a hand on the still waters.
        let height = 1.05 * (self.wind / 8.0).powi(2).min(2.6);
        let (at, wide) = (TAU / SWELL, TAU / SWELL * SWELL_BAND);
        let d = k - DVec2::from_angle(SWELL_TURN) * at;
        (height / 4.0).powi(2) * (-d.length_squared() / (2.0 * wide * wide)).exp() / (TAU * wide * wide)
    }

    /// How many times its usual value the crowding of a crest reaches where it breaks: as rare as
    /// the white caps are under that wind (Monahan & O'Muircheartaigh 1980).
    fn rare(&self) -> f64 {
        // (Twice as many: seen from a boat, one crest hides the empty water behind it.)
        let share = (2.0 * 3.84e-6 * self.wind.powf(3.41)).clamp(1e-6, 0.2);
        // Tail of the normal law (Abramowitz & Stegun 26.2.23).
        let t = (-2.0 * share.ln()).sqrt();
        t - (2.515517 + 0.802853 * t + 0.010328 * t * t) / (1.0 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t.powi(3))
    }
}

/// What makes cos^2s(θ/2) sum up to one over all directions.
fn spread(s: f64) -> f64 {
    if s < 0.4 { 1.0 / TAU + s * (0.220636 + s * (-0.109 + s * 0.090)) } else { (0.5 * s.sqrt() + 0.0625 / s.sqrt()) / PI.sqrt() }
}

/// Two numbers of the normal law, always the same for the same place.
fn normal_pair(at: u64) -> DVec2 {
    let mix = |mut z: u64| {
        z = z.wrapping_mul(0x9e37_79b9_7f4a_7c15);
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        ((z ^ (z >> 31)) >> 11) as f64 / (1u64 << 53) as f64
    };
    let (a, b) = (mix(2 * at + 1).max(1e-12), mix(2 * at + 2));
    DVec2::from_angle(TAU * b) * (-2.0 * a.ln()).sqrt()
}

/// The amplitudes of a tile, as waves.wgsl reads them, and the usual slope and crowding (the same
/// number: root of the mean square).
fn spectrum(weather: &Weather, tile: usize) -> (Vec<[f32; 4]>, f64) {
    let dk = TAU / SIDES[tile];
    let (low, high) = (TAU / LENGTHS[tile], TAU / LENGTHS[tile + 1]);
    let signed = |i: usize| i as f64 - if i >= N / 2 { N as f64 } else { 0.0 };
    let mut steep = 0.0;
    let one: Vec<DVec2> = (0..N * N)
        .map(|i| {
            let k = DVec2::new(signed(i % N), signed(i / N)) * dk;
            let len = k.length();
            if len < low.max(dk * 0.5) || len >= high || i % N == N / 2 || i / N == N / 2 {
                return DVec2::ZERO;
            }
            // Each wave is counted at k and, conjugate, at -k.
            let a = normal_pair((tile * N * N + i) as u64) * (weather.energy(DVec2::from_angle(TURNS[tile]).rotate(k)) * dk * dk).sqrt() * 0.5;
            steep += 2.0 * a.length_squared() * len * len;
            a
        })
        .collect();
    let all = (0..N * N)
        .map(|i| {
            let (a, b) = (one[i], one[(N - i / N) % N * N + (N - i % N) % N]);
            [a.x as f32, a.y as f32, b.x as f32, -b.y as f32]
        })
        .collect();
    (all, steep.sqrt())
}

/// Where the tiles lie on the sea: carried along as the anchor of the ground view moves, so that
/// the waves around the camera stay where they are.
#[derive(Clone, Copy)]
pub struct Laid {
    anchor: DVec3,
    /// The way the wind blows.
    along: DVec3,
    /// The anchor, from the origin of the tiles: along the wind and across, metres.
    at: DVec2,
}

impl Laid {
    pub fn new(anchor: DVec3, east: DVec3) -> Laid {
        // (Not the same waves everywhere.)
        let mut l = Laid { anchor, along: east, at: DVec2::new(anchor.x + 0.37 * anchor.z, anchor.y) * 1e6 };
        l.along = east * 0.7f64.cos() + l.across() * 0.7f64.sin();
        l
    }

    fn across(&self) -> DVec3 {
        self.along.cross(self.anchor)
    }

    /// From the origin of the tiles to a direction, for a planet of radius `r`.
    fn place(&self, dir: DVec3, r: f64) -> DVec2 {
        let q = dir / dir.dot(self.anchor) * r;
        self.at + DVec2::new(q.dot(self.along), q.dot(self.across()))
    }

    /// The same waves around `dir`, from another anchor.
    pub fn moved(&self, anchor: DVec3, dir: DVec3, r: f64) -> Laid {
        let mut l = Laid { anchor, along: (self.along - anchor * self.along.dot(anchor)).normalize(), at: DVec2::ZERO };
        l.at = self.place(dir, r) - l.place(dir, r);
        l
    }

    /// For each tile, in the frame `t1`, `t2` of the anchor: its first axis over its side, and
    /// where the anchor lies on it.
    pub fn uniforms(&self, t1: DVec3, t2: DVec3) -> [[f32; 4]; TILES] {
        std::array::from_fn(|k| {
            let turn = DVec2::from_angle(TURNS[k]);
            let axis = self.along * turn.x + self.across() * turn.y;
            let o = DVec2::new(self.at.dot(turn), self.at.dot(turn.perp())) / SIDES[k];
            [axis.dot(t1) / SIDES[k], axis.dot(t2) / SIDES[k], o.x.rem_euclid(1.0), o.y.rem_euclid(1.0)].map(|v| v as f32)
        })
    }
}

pub struct Waves {
    rows: (wgpu::ComputePipeline, wgpu::BindGroup),
    columns: (wgpu::ComputePipeline, wgpu::BindGroup),
    shrink: wgpu::ComputePipeline,
    /// From each size to the next.
    halves: Vec<wgpu::BindGroup>,
    uniforms: wgpu::Buffer,
    spectrum: wgpu::Buffer,
    steep: [f64; TILES],
    weather: Option<Weather>,
    /// The moment the tiles show.
    shown: Option<f32>,
    pub view: wgpu::TextureView,
    pub sampler: wgpu::Sampler,
}

impl Waves {
    pub fn new(device: &wgpu::Device) -> Waves {
        use wgpu::BufferUsages as U;
        let buffer = |label, size: usize, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size: size as u64, usage, mapped_at_creation: false });
        let cells = N * N * TILES * 16;
        let uniforms = buffer("waves", 16 * (2 + TILES), U::UNIFORM | U::COPY_DST);
        let spectrum = buffer("wave spectrum", cells, U::STORAGE | U::COPY_DST);
        let layers = TILES + DEEP;
        let field = buffer("wave field", N * N * layers * 16, U::STORAGE);
        let tex = device.create_texture(&wgpu::TextureDescriptor {
            label: Some("waves"),
            size: wgpu::Extent3d { width: N as u32, height: N as u32, depth_or_array_layers: layers as u32 },
            mip_level_count: N.ilog2() + 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: wgpu::TextureFormat::Rgba16Float,
            usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING,
            view_formats: &[],
        });
        let array = wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() };
        let level = |k: u32| tex.create_view(&wgpu::TextureViewDescriptor { base_mip_level: k, mip_level_count: Some(1), ..array.clone() });
        let module = |label, text: &str| device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(text.into()) });
        let (sum, half) = (module("waves", WAVES), module("waves shrink", SHRINK));
        let levels: Vec<wgpu::TextureView> = (0..tex.mip_level_count()).map(level).collect();
        let step = |entry: &str, bound: &[wgpu::BindGroupEntry]| {
            let p = pipelines::compute(device, &format!("waves-{entry}"), WAVES, &sum, None, entry);
            let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("waves"), layout: &p.get_bind_group_layout(0), entries: bound });
            (p, bg)
        };
        let bind = |binding, resource| wgpu::BindGroupEntry { binding, resource };
        let rows = step("rows", &[bind(0, uniforms.as_entire_binding()), bind(1, spectrum.as_entire_binding()), bind(2, field.as_entire_binding())]);
        let columns = step("columns", &[bind(0, uniforms.as_entire_binding()), bind(2, field.as_entire_binding()), bind(3, wgpu::BindingResource::TextureView(&levels[0]))]);
        let shrink = pipelines::compute(device, "waves-shrink", SHRINK, &half, None, "shrink");
        let halves = levels
            .windows(2)
            .map(|two| {
                device.create_bind_group(&wgpu::BindGroupDescriptor {
                    label: Some("waves shrink"),
                    layout: &shrink.get_bind_group_layout(0),
                    entries: &[bind(0, wgpu::BindingResource::TextureView(&two[0])), bind(1, wgpu::BindingResource::TextureView(&two[1]))],
                })
            })
            .collect();
        let sampler = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("waves"),
            address_mode_u: wgpu::AddressMode::Repeat,
            address_mode_v: wgpu::AddressMode::Repeat,
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            mipmap_filter: wgpu::MipmapFilterMode::Linear,
            anisotropy_clamp: 8,
            ..Default::default()
        });
        Waves { rows, columns, shrink, halves, uniforms, spectrum, steep: [1.0; TILES], weather: None, shown: None, view: tex.create_view(&array), sampler }
    }

    /// Brings the tiles to the moment `time` (seconds) of a world's sea.
    pub fn update(&mut self, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, weather: Weather, time: f32) {
        if self.weather != Some(weather) {
            for k in 0..TILES {
                let (a, steep) = spectrum(&weather, k);
                queue.write_buffer(&self.spectrum, (k * N * N * 16) as u64, bytemuck::cast_slice(&a));
                self.steep[k] = steep.max(1e-9);
            }
            self.weather = Some(weather);
            self.shown = None;
        }
        let time = time.rem_euclid(PERIOD);
        if self.shown == Some(time) {
            return;
        }
        self.shown = Some(time);
        let mut u = [[time, time - LINGERS[0], weather.gravity as f32, weather.rare() as f32]; 2 + TILES];
        u[1 + TILES] = [time - LINGERS[1], time - LINGERS[2], time - LINGERS[3], 0.0];
        let layers = (TILES + DEEP) as u32;
        for k in 0..TILES {
            u[k + 1] = [SIDES[k] as f32, (1.0 / self.steep[k]) as f32, 0.0, 0.0];
        }
        queue.write_buffer(&self.uniforms, 0, bytemuck::cast_slice(&u));
        let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("waves"), timestamp_writes: None });
        for (pipeline, bound) in [&self.rows, &self.columns] {
            pass.set_pipeline(pipeline);
            pass.set_bind_group(0, bound, &[]);
            pass.dispatch_workgroups(N as u32, layers, 1);
        }
        pass.set_pipeline(&self.shrink);
        for (k, bound) in self.halves.iter().enumerate() {
            let g = (N as u32 >> (k + 1)).div_ceil(8);
            pass.set_bind_group(0, bound, &[]);
            pass.dispatch_workgroups(g, g, layers);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [WAVES, SHRINK] {
            let m = wgsl::parse_str(text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(text));
            }
        }
    }

    /// As steep as a sea under that wind (Cox & Munk 1954: 0.003 + 0.005 U for all lengths, of
    /// which those under a hand's breadth, left out here, hold a good half).
    #[test]
    fn the_sea_is_as_steep_as_it_should() {
        let w = Weather { wind: 8.0, gravity: 9.81 };
        let steep: Vec<f64> = (0..TILES).map(|k| spectrum(&w, k).1.powi(2)).collect();
        let all: f64 = steep.iter().sum();
        assert!(all > 0.012 && all < 0.04, "{steep:?}");
        assert!((TAU * 9.81 / w.peak().powi(2)) > 30.0);
        assert!(w.rare() > Weather { wind: 13.0, gravity: 9.81 }.rare());
    }

    #[test]
    fn waves_run_with_the_wind() {
        let w = Weather { wind: 8.0, gravity: 9.81 };
        let k = w.peak().powi(2) / 9.81;
        assert!(w.energy(DVec2::new(k, 0.0)) > 100.0 * w.energy(DVec2::new(-k, 0.0)));
    }

    #[test]
    fn waves_stay_in_place_when_the_anchor_moves() {
        let r = 6.371e6;
        let a = DVec3::new(0.3, 0.5, 0.8).normalize();
        let east = DVec3::Y.cross(a).normalize();
        let from = Laid::new(a, east);
        let dir = (a + east * (2600.0 / r)).normalize();
        let to = from.moved(dir, dir, r);
        for step in [0.0, 300.0, -300.0] {
            let d = (dir + a.cross(east) * (step / r)).normalize();
            assert!((from.place(d, r) - to.place(d, r)).length() < 0.05, "{step}");
        }
    }
}
