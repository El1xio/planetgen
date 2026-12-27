//! Textures of the ground view, drawn by the GPU when it is first needed (looks.wgsl): what the
//! ground is made of, sprays of leaves, and the matter of the clouds. No file, no download.

use planetgen_core::{pipelines, turns};

const DRAW: &str = include_str!("shaders/looks.wgsl");
const SHRINK: &str = include_str!("shaders/looks_shrink.wgsl");
const PUFFS: &str = include_str!("shaders/looks_puffs.wgsl");

/// Texels a side of each tile, tiles, and side of the cube of clouds (as in the shaders).
const SIDE: u32 = 1024;
pub const LAYERS: u32 = 19;
const CUBE: u32 = 128;

/// Tiles of foliage, for the cards of flora.rs.
pub const SPRAY: u32 = 9;
pub const FINE_SPRAY: u32 = 10;
pub const BOUGH: u32 = 11;
pub const CLUMP: u32 = 12;
pub const CROWN: u32 = 13;
pub const TUFTS: u32 = 14;
pub const BLOOMS: u32 = 15;
pub const SWARD: u32 = 16;
pub const FROND: u32 = 17;
pub const HERBS: u32 = 18;

#[derive(Clone)]
pub struct Looks {
    pub tiles: wgpu::TextureView,
    pub puffs: wgpu::TextureView,
    pub sampler: wgpu::Sampler,
}

impl Looks {
    pub fn new(device: &wgpu::Device, queue: &wgpu::Queue) -> Looks {
        let usage = wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC;
        let format = wgpu::TextureFormat::Rgba8Unorm;
        let tex = |label, size, mips, dimension| {
            device.create_texture(&wgpu::TextureDescriptor { label: Some(label), size, mip_level_count: mips, sample_count: 1, dimension, format, usage, view_formats: &[] })
        };
        let tiles = tex("looks", wgpu::Extent3d { width: SIDE, height: SIDE, depth_or_array_layers: LAYERS }, SIDE.ilog2() + 1, wgpu::TextureDimension::D2);
        let puffs = tex("cloud matter", wgpu::Extent3d { width: CUBE, height: CUBE, depth_or_array_layers: CUBE }, 1, wgpu::TextureDimension::D3);
        let array = wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() };
        let levels: Vec<_> = (0..tiles.mip_level_count()).map(|k| tiles.create_view(&wgpu::TextureViewDescriptor { base_mip_level: k, mip_level_count: Some(1), ..array.clone() })).collect();
        let module = |label, text: &str| device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(text.into()) });
        let program = |label: &'static str, text: &str, entry: &str| pipelines::compute(device, label, text, &module(label, text), None, entry);
        let (draw, shrink, puff) = std::thread::scope(|s| {
            let draw = s.spawn(|| program("looks-draw", DRAW, "draw"));
            let shrink = s.spawn(|| program("looks-shrink", SHRINK, "shrink"));
            let puff = program("looks-puffs", PUFFS, "puff");
            (draw.join().expect("looks"), shrink.join().expect("looks"), puff)
        });
        let bind = |p: &wgpu::ComputePipeline, r: &[wgpu::BindingResource]| {
            let entries: Vec<_> = r.iter().enumerate().map(|(k, r)| wgpu::BindGroupEntry { binding: k as u32, resource: r.clone() }).collect();
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("looks"), layout: &p.get_bind_group_layout(0), entries: &entries })
        };
        let view = wgpu::BindingResource::TextureView;
        // A submission for each tile: none keeps the GPU from the screen for long.
        for layer in 0..LAYERS {
            use wgpu::util::DeviceExt;
            let which = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("which look"), contents: bytemuck::bytes_of(&[layer, 0, 0, 0]), usage: wgpu::BufferUsages::UNIFORM });
            let bg = bind(&draw, &[view(&levels[0]), which.as_entire_binding()]);
            let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("looks") });
            {
                let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("looks"), timestamp_writes: None });
                pass.set_pipeline(&draw);
                pass.set_bind_group(0, &bg, &[]);
                pass.dispatch_workgroups(SIDE / 8, SIDE / 8, 1);
            }
            turns::submit(queue, enc.finish());
        }
        let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("looks") });
        for (k, two) in levels.windows(2).enumerate() {
            let bg = bind(&shrink, &[view(&two[0]), view(&two[1])]);
            let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("looks shrink"), timestamp_writes: None });
            pass.set_pipeline(&shrink);
            pass.set_bind_group(0, &bg, &[]);
            let g = (SIDE >> (k + 1)).div_ceil(8);
            pass.dispatch_workgroups(g, g, LAYERS);
        }
        {
            let cube = puffs.create_view(&Default::default());
            let bg = bind(&puff, &[view(&cube)]);
            let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("cloud matter"), timestamp_writes: None });
            pass.set_pipeline(&puff);
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(CUBE / 4, CUBE / 4, CUBE / 4);
        }
        turns::submit(queue, enc.finish());
        let sampler = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("looks"),
            address_mode_u: wgpu::AddressMode::Repeat,
            address_mode_v: wgpu::AddressMode::Repeat,
            address_mode_w: wgpu::AddressMode::Repeat,
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            mipmap_filter: wgpu::MipmapFilterMode::Linear,
            anisotropy_clamp: 8,
            ..Default::default()
        });
        let puffs_view = puffs.create_view(&Default::default());
        Looks { tiles: tiles.create_view(&array), puffs: puffs_view, sampler }
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [super::DRAW, super::SHRINK, super::PUFFS] {
            let m = wgsl::parse_str(text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(text));
            }
        }
    }

    /// Writes the tiles, raw, to the file named by LOOKS_OUT (needs a GPU).
    #[test]
    #[ignore]
    fn show_the_tiles() {
        let gpu = planetgen_core::Gpu::headless().unwrap();
        let l = super::Looks::new(&gpu.device, &gpu.queue);
        let side = super::SIDE;
        let size = wgpu::Extent3d { width: side, height: side, depth_or_array_layers: super::LAYERS };
        let buf = gpu.device.create_buffer(&wgpu::BufferDescriptor { label: None, size: (side * side * 4 * super::LAYERS) as u64, usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ, mapped_at_creation: false });
        let mut enc = gpu.device.create_command_encoder(&Default::default());
        let to = wgpu::TexelCopyBufferInfo { buffer: &buf, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(side * 4), rows_per_image: Some(side) } };
        enc.copy_texture_to_buffer(l.tiles.texture().as_image_copy(), to, size);
        gpu.queue.submit([enc.finish()]);
        buf.slice(..).map_async(wgpu::MapMode::Read, |r| r.unwrap());
        gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        std::fs::write(std::env::var("LOOKS_OUT").unwrap(), &buf.slice(..).get_mapped_range().unwrap()[..]).unwrap();
    }
}
