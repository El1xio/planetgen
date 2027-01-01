//! World maps: the planet's fields unrolled onto a Mercator or equirectangular grid.
//!
//! Large maps are rendered by tiles (the GPU limits a texture to 8192 texels a side) and
//! assembled on the CPU. The detail a map can show is the detail of the generated fields:
//! about four texels of the cube face per map pixel around the equator, so a map 4 × the face
//! resolution wide shows everything there is.

use crate::generate::PlanetTextures;
use crate::preset::Preset;

const SHADER: &str = include_str!("shaders/map.wgsl");
const TILE: u32 = 2048;
/// Mercator maps stop at this latitude (the projection runs to infinity at the poles).
pub const MERCATOR_MAX_LAT: f32 = 82.0;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Projection {
    Mercator,
    Equirectangular,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum MapMode {
    /// The planet's own colours, with hillshading.
    Satellite,
    /// Altitudes and depths in hypsometric tints.
    Relief,
    /// Tectonic plates and their boundaries (red converging, blue parting, yellow sliding).
    Plates,
}

pub struct MapImage {
    pub width: u32,
    pub height: u32,
    /// sRGB, 8 bits per channel, rows top to bottom.
    pub rgba: Vec<u8>,
}

/// Surface statistics, measured on the generated fields.
#[derive(Clone, Copy, Debug, Default)]
pub struct MapStats {
    /// Shares of the surface: liquid, ice and snow, bare or covered land.
    pub liquid: f32,
    pub ice: f32,
    pub land: f32,
    /// Lowest and highest raw heights, relative to the sea level.
    pub lowest: f32,
    pub highest: f32,
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct MapUniforms {
    v: [[f32; 4]; 4],
}

pub struct MapMaker {
    image: wgpu::ComputePipeline,
    stats: wgpu::ComputePipeline,
    image_bgl: wgpu::BindGroupLayout,
    stats_bgl: wgpu::BindGroupLayout,
    lin: wgpu::Sampler,
    near: wgpu::Sampler,
}

impl Projection {
    /// Height of a map of this width.
    pub fn height_for(self, width: u32) -> u32 {
        let h = match self {
            Projection::Equirectangular => width as f32 / 2.0,
            Projection::Mercator => width as f32 * mercator_extent() / std::f32::consts::PI,
        };
        (h.round() as u32).max(2) & !1
    }
}

fn mercator_extent() -> f32 {
    (std::f32::consts::FRAC_PI_4 + MERCATOR_MAX_LAT.to_radians() / 2.0).tan().ln()
}

impl MapMaker {
    pub fn new(device: &wgpu::Device) -> Self {
        let tex = |binding, filterable| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::COMPUTE,
            ty: wgpu::BindingType::Texture {
                sample_type: wgpu::TextureSampleType::Float { filterable },
                view_dimension: wgpu::TextureViewDimension::Cube,
                multisampled: false,
            },
            count: None,
        };
        let layout = |format| {
            device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
                label: Some("map"),
                entries: &[
                    wgpu::BindGroupLayoutEntry {
                        binding: 0,
                        visibility: wgpu::ShaderStages::COMPUTE,
                        ty: wgpu::BindingType::Buffer {
                            ty: wgpu::BufferBindingType::Uniform,
                            has_dynamic_offset: false,
                            min_binding_size: None,
                        },
                        count: None,
                    },
                    tex(1, true),
                    tex(2, true),
                    tex(3, false),
                    wgpu::BindGroupLayoutEntry {
                        binding: 4,
                        visibility: wgpu::ShaderStages::COMPUTE,
                        ty: wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering),
                        count: None,
                    },
                    wgpu::BindGroupLayoutEntry {
                        binding: 5,
                        visibility: wgpu::ShaderStages::COMPUTE,
                        ty: wgpu::BindingType::Sampler(wgpu::SamplerBindingType::NonFiltering),
                        count: None,
                    },
                    wgpu::BindGroupLayoutEntry {
                        binding: 6,
                        visibility: wgpu::ShaderStages::COMPUTE,
                        ty: wgpu::BindingType::StorageTexture {
                            access: wgpu::StorageTextureAccess::WriteOnly,
                            format,
                            view_dimension: wgpu::TextureViewDimension::D2,
                        },
                        count: None,
                    },
                ],
            })
        };
        let pipeline = |fmt_name: &str, bgl: &wgpu::BindGroupLayout, entry: &str| {
            let source = SHADER.replace("OUT_FORMAT", fmt_name);
            let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
                label: Some("planetgen map"),
                source: wgpu::ShaderSource::Wgsl(source.as_str().into()),
            });
            let pl = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
                label: Some("map"),
                bind_group_layouts: &[Some(bgl)],
                ..Default::default()
            });
            crate::pipelines::compute(device, entry, &source, &module, Some(&pl), entry)
        };
        let image_bgl = layout(wgpu::TextureFormat::Rgba8Unorm);
        let stats_bgl = layout(wgpu::TextureFormat::Rgba32Float);
        let (image, stats) = std::thread::scope(|s| {
            let image = s.spawn(|| pipeline("rgba8unorm", &image_bgl, "map_main"));
            let stats = pipeline("rgba32float", &stats_bgl, "stats_main");
            (image.join().expect("map pipeline"), stats)
        });
        let lin = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("map linear"),
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            ..Default::default()
        });
        let near = device.create_sampler(&wgpu::SamplerDescriptor { label: Some("map nearest"), ..Default::default() });
        MapMaker { image, stats, image_bgl, stats_bgl, lin, near }
    }

    #[allow(clippy::too_many_arguments)]
    fn run(
        &self,
        device: &wgpu::Device,
        queue: &wgpu::Queue,
        planet: &PlanetTextures,
        uniforms: MapUniforms,
        stats: bool,
        tw: u32,
        th: u32,
    ) -> anyhow::Result<Vec<u8>> {
        let format = if stats { wgpu::TextureFormat::Rgba32Float } else { wgpu::TextureFormat::Rgba8Unorm };
        let target = device.create_texture(&wgpu::TextureDescriptor {
            label: Some("map tile"),
            size: wgpu::Extent3d { width: tw, height: th, depth_or_array_layers: 1 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format,
            usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
            view_formats: &[],
        });
        let ubuf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("map uniforms"),
            size: std::mem::size_of::<MapUniforms>() as u64,
            usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        queue.write_buffer(&ubuf, 0, bytemuck::bytes_of(&uniforms));
        let height_cube = planet.height.create_view(&wgpu::TextureViewDescriptor {
            dimension: Some(wgpu::TextureViewDimension::Cube),
            ..Default::default()
        });
        let tv = target.create_view(&Default::default());
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("map"),
            layout: if stats { &self.stats_bgl } else { &self.image_bgl },
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: ubuf.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&planet.albedo_cube) },
                wgpu::BindGroupEntry { binding: 2, resource: wgpu::BindingResource::TextureView(&planet.material_cube) },
                wgpu::BindGroupEntry { binding: 3, resource: wgpu::BindingResource::TextureView(&height_cube) },
                wgpu::BindGroupEntry { binding: 4, resource: wgpu::BindingResource::Sampler(&self.lin) },
                wgpu::BindGroupEntry { binding: 5, resource: wgpu::BindingResource::Sampler(&self.near) },
                wgpu::BindGroupEntry { binding: 6, resource: wgpu::BindingResource::TextureView(&tv) },
            ],
        });
        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("map") });
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("map"), timestamp_writes: None });
            pass.set_pipeline(if stats { &self.stats } else { &self.image });
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(tw.div_ceil(8), th.div_ceil(8), 1);
        }
        queue.submit([encoder.finish()]);
        crate::read_texture(device, queue, &target)
    }

    fn uniforms(preset: &Preset, planet: &PlanetTextures, tile: [u32; 4], full: [u32; 2], proj: Projection, mode: MapMode, grid: bool) -> MapUniforms {
        let t = &preset.terrain;
        MapUniforms {
            v: [
                tile.map(|x| x as f32),
                [
                    full[0] as f32,
                    full[1] as f32,
                    if proj == Projection::Mercator { 0.0 } else { 1.0 },
                    match mode {
                        MapMode::Satellite => 0.0,
                        MapMode::Relief => 1.0,
                        MapMode::Plates => 2.0,
                    },
                ],
                [preset.liquid.level, if grid { 1.0 } else { 0.0 }, mercator_extent(), planet.resolution as f32],
                [
                    (t.displacement * t.bump).clamp(0.01, 0.3),
                    if preset.liquid.level > -0.4 { 1.0 } else { 0.0 },
                    if preset.gas.enabled { 0.0 } else { preset.liquid.emission },
                    // City worlds keep the colour of their lights where the plate motion was.
                    if preset.city.coverage > 0.0 && !preset.gas.enabled && preset.liquid.emission <= 0.0 { 1.0 } else { 0.0 },
                ],
            ],
        }
    }

    /// Renders a world map `width` pixels wide (height from the projection).
    #[allow(clippy::too_many_arguments)]
    pub fn render(
        &self,
        device: &wgpu::Device,
        queue: &wgpu::Queue,
        planet: &PlanetTextures,
        preset: &Preset,
        width: u32,
        proj: Projection,
        mode: MapMode,
        grid: bool,
    ) -> anyhow::Result<MapImage> {
        let width = width.clamp(64, 32768);
        let height = proj.height_for(width);
        let mut rgba = vec![0u8; width as usize * height as usize * 4];
        for y0 in (0..height).step_by(TILE as usize) {
            for x0 in (0..width).step_by(TILE as usize) {
                let (tw, th) = (TILE.min(width - x0), TILE.min(height - y0));
                let u = Self::uniforms(preset, planet, [tw, th, x0, y0], [width, height], proj, mode, grid);
                let tile = self.run(device, queue, planet, u, false, tw, th)?;
                for y in 0..th {
                    let dst = ((y0 + y) as usize * width as usize + x0 as usize) * 4;
                    let src = (y * tw) as usize * 4;
                    rgba[dst..dst + tw as usize * 4].copy_from_slice(&tile[src..src + tw as usize * 4]);
                }
            }
        }
        Ok(MapImage { width, height, rgba })
    }

    /// A fine place to set foot on: dry land, neither ice nor summit nor swamp, where it is mild,
    /// with a shore or mountains in sight. `nth`: another one each time;
    /// `sun`: where it stands, for a place where it is day. Latitude, longitude and the
    /// way to look (clockwise from north), radians; None on a world without land.
    pub fn landing(&self, device: &wgpu::Device, queue: &wgpu::Queue, planet: &PlanetTextures, preset: &Preset, nth: u32, sun: Option<[f32; 3]>) -> anyhow::Result<Option<[f64; 3]>> {
        use std::f64::consts::{PI, TAU};
        let (w, h) = (1024u32, 512u32);
        let u = Self::uniforms(preset, planet, [w, h, 0, 0], [w, h], Projection::Equirectangular, MapMode::Satellite, false);
        let raw = self.run(device, queue, planet, u, true, w, h)?;
        let px: &[f32] = bytemuck::cast_slice(&raw);
        let level = preset.liquid.level + if preset.liquid.level < -0.4 { 0.5 } else { 0.0 };
        let unit = crate::physics::facts(preset).km_per_height;
        // Wet, icy, kilometres above the sea.
        let at = |x: i32, y: i32| {
            let i = ((y.clamp(0, h as i32 - 1) as u32 * w + x.rem_euclid(w as i32) as u32) * 4) as usize;
            (px[i], px[i + 1], (px[i + 2] - level) * unit)
        };
        // (A bare world may be ice all over, and have no sea level to stand above.)
        let (frozen, lowest) = if preset.has_bare_ground() { (f32::INFINITY, if preset.liquid.level < -0.4 { f32::NEG_INFINITY } else { 0.015 }) } else { (0.5, 0.015) };
        let mut best: Option<(f64, i32, i32)> = None;
        for y in 40..h as i32 - 40 {
            let lat = (0.5 - (y as f64 + 0.5) / h as f64) * PI;
            for x in 0..w as i32 {
                let (wet, ice, e) = at(x, y);
                if wet > 0.2 || ice > frozen || e < lowest {
                    continue;
                }
                let (mut sea, mut frost, mut top) = (0.0f64, 0.0f64, 0.0f32);
                for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-2, 1), (1, -2), (-1, 2), (4, 0), (-4, 0), (0, 4), (0, -4)] {
                    let (a, b, c) = at(x + dx, y + dy);
                    sea += a as f64;
                    frost += b as f64;
                    top = top.max(c - e);
                }
                // (Drawn from the place, so that `nth` finds others and the same code the same one.)
                let mut v = (x as u32).wrapping_mul(0x9E37_79B9) ^ (y as u32).wrapping_mul(0x85EB_CA6B) ^ nth.wrapping_mul(0xC2B2_AE35) ^ preset.seed;
                v ^= v >> 15;
                v = v.wrapping_mul(0x2C1B_3C6D);
                v ^= v >> 13;
                let luck = (v >> 8) as f64 / 16_777_216.0;
                let day = sun.map_or(0.0, |s| {
                    let lon = ((x as f64 + 0.5) / w as f64 - 0.5) * TAU;
                    let up = lat.cos() * lon.sin() * s[0] as f64 + lat.sin() * s[1] as f64 + lat.cos() * lon.cos() * s[2] as f64;
                    // (Not under a sun right overhead either: it flattens everything.)
                    6.0 * (up.min(0.50) - 0.50) - 1.2 * (up - 0.80).max(0.0)
                });
                let mild = day + 1.0 - ((lat.abs() - 0.50) / 0.55).powi(2);
                let score = luck * 1.4 + mild + (sea.min(3.0) / 3.0) * 0.6 - (sea - 5.0).max(0.0) * 0.3 - frost * 0.15 + (top as f64 / 1.5).min(1.0) * 0.7 - (e as f64 / 3.0).min(2.0);
                if best.is_none_or(|b| score > b.0) {
                    best = Some((score, x, y));
                }
            }
        }
        Ok(best.map(|(_, x, y)| {
            // Towards the water if there is some, else towards the heights.
            let (mut e, mut n) = (0.0f64, 0.0f64);
            for dy in -5i32..=5 {
                for dx in -5i32..=5 {
                    let l = ((dx * dx + dy * dy) as f64).sqrt();
                    if l == 0.0 || l > 5.0 {
                        continue;
                    }
                    let (a, _, c) = at(x + dx, y + dy);
                    let k = (a as f64 + ((c - at(x, y).2) as f64).max(0.0) * 0.5) / l;
                    e += dx as f64 * k;
                    n -= dy as f64 * k;
                }
            }
            [(0.5 - (y as f64 + 0.5) / h as f64) * PI, ((x as f64 + 0.5) / w as f64 - 0.5) * TAU, e.atan2(n)]
        }))
    }

    /// Where the city of a world stands, away from its shores: a test on planet-fixed directions. (As `built_at` in
    /// ground_city.wgsl: all over, or on dry land, or only where the fields have their lights.)
    pub fn towns(&self, device: &wgpu::Device, queue: &wgpu::Queue, planet: &PlanetTextures, preset: &Preset) -> anyhow::Result<impl Fn([f64; 3]) -> bool + Send + Sync + use<>> {
        use std::f64::consts::{PI, TAU};
        let (w, h) = (2048u32, 1024u32);
        let mut built: Vec<bool> = Vec::new();
        if preset.city.oceans < 0.999 {
            let u = Self::uniforms(preset, planet, [w, h, 0, 0], [w, h], Projection::Equirectangular, MapMode::Satellite, false);
            let raw = self.run(device, queue, planet, u, true, w, h)?;
            let apart = preset.city.coverage < 0.999;
            built = bytemuck::cast_slice::<u8, [f32; 4]>(&raw).iter().map(|p| p[0] < 0.12 && (!apart || p[3] > 0.05)).collect();
        }
        Ok(move |d: [f64; 3]| {
            let (x, y) = ((d[0].atan2(d[2]) / TAU + 0.5) * w as f64, (0.5 - d[1].clamp(-1.0, 1.0).asin() / PI) * h as f64);
            built.is_empty() || [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)].iter().all(|(a, b)| {
                built[(y as i32 + b).clamp(0, h as i32 - 1) as usize * w as usize + (x as i32 + a).rem_euclid(w as i32) as usize]
            })
        })
    }

    /// Measures liquid, ice and the height range on the generated fields.
    pub fn stats(&self, device: &wgpu::Device, queue: &wgpu::Queue, planet: &PlanetTextures, preset: &Preset) -> anyhow::Result<MapStats> {
        let (w, h) = (1024u32, 512u32);
        let u = Self::uniforms(preset, planet, [w, h, 0, 0], [w, h], Projection::Equirectangular, MapMode::Satellite, false);
        let raw = self.run(device, queue, planet, u, true, w, h)?;
        let px: &[f32] = bytemuck::cast_slice(&raw);
        // Worlds without a sea are lifted by 0.5 when generated: heights from that datum.
        let level = preset.liquid.level + if preset.liquid.level < -0.4 { 0.5 } else { 0.0 };
        let (mut total, mut liquid, mut ice) = (0f64, 0f64, 0f64);
        let (mut lo, mut hi) = (f32::MAX, f32::MIN);
        for y in 0..h {
            let lat = (0.5 - (y as f32 + 0.5) / h as f32) * std::f32::consts::PI;
            let wgt = lat.cos() as f64;
            for x in 0..w {
                let i = ((y * w + x) * 4) as usize;
                total += wgt;
                liquid += px[i] as f64 * wgt;
                ice += px[i + 1] as f64 * wgt;
                let e = px[i + 2] - level;
                lo = lo.min(e);
                hi = hi.max(e);
            }
        }
        let liquid = (liquid / total) as f32;
        let ice = (ice / total) as f32;
        Ok(MapStats { liquid, ice, land: (1.0 - liquid - ice).max(0.0), lowest: lo, highest: hi })
    }
}
