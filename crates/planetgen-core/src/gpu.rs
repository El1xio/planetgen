use anyhow::Context;

/// A wgpu device and queue. Created headless here; an app can build one from its window
/// surface instead and pass the device and queue to the generator.
pub struct Gpu {
    pub instance: wgpu::Instance,
    pub adapter: wgpu::Adapter,
    pub device: wgpu::Device,
    pub queue: wgpu::Queue,
}

/// Without the check wgpu makes on the GPU, before each pass, of every count the GPU itself worked out:
/// it took 2 to 4 ms a frame over a city, with its hundreds of lists. Ours never go past their room (the
/// shaders that sow stop at it: `add_to` in ground_city_sow.wgsl).
pub fn unchecked(flags: wgpu::InstanceFlags) -> wgpu::InstanceFlags {
    if std::env::var_os("WGPU_VALIDATION_INDIRECT_CALL").is_some() { flags } else { flags - wgpu::InstanceFlags::VALIDATION_INDIRECT_CALL }
}

impl Gpu {
    pub fn headless() -> anyhow::Result<Self> {
        pollster::block_on(Self::headless_async())
    }

    pub async fn headless_async() -> anyhow::Result<Self> {
        let mut wanted = wgpu::InstanceDescriptor::new_without_display_handle_from_env();
        wanted.flags = unchecked(wanted.flags);
        let instance = wgpu::Instance::new(wanted);
        let adapter = instance
            .request_adapter(&wgpu::RequestAdapterOptions {
                power_preference: wgpu::PowerPreference::HighPerformance,
                compatible_surface: None,
                force_fallback_adapter: false,
                ..Default::default()
            })
            .await
            .context("no GPU adapter found")?;
        let (device, queue) = adapter
            .request_device(&wgpu::DeviceDescriptor {
                label: Some("planetgen"),
                // (And the clock of the passes, when it is asked for: clock.rs of the renderer.)
                required_features: crate::pipelines::cache_features(&adapter) | if std::env::var("PLANETGEN_TEMPS").is_ok() { adapter.features() & wgpu::Features::TIMESTAMP_QUERY } else { wgpu::Features::empty() },
                // (The plants of the ground view, up to the horizon, take more than the usual 128 MB.)
                required_limits: wgpu::Limits {
                    max_buffer_size: adapter.limits().max_buffer_size.clamp(256 << 20, 1 << 30),
                    max_storage_buffer_binding_size: adapter.limits().max_storage_buffer_binding_size.clamp(128 << 20, 1 << 30),
                    max_sampled_textures_per_shader_stage: adapter.limits().max_sampled_textures_per_shader_stage.clamp(16, 32),
                    ..Default::default()
                },
                // (Taken from the PC in small blocks: what is set aside is what is used.)
                memory_hints: wgpu::MemoryHints::MemoryUsage,
                ..Default::default()
            })
            .await
            .context("could not open the GPU device")?;
        Ok(Gpu { instance, adapter, device, queue })
    }

    pub fn adapter_name(&self) -> String {
        let info = self.adapter.get_info();
        format!("{} ({:?})", info.name, info.backend)
    }
}

/// The bytes of a buffer made to be read (MAP_READ), once the GPU is done with it.
pub fn read_buffer(device: &wgpu::Device, buffer: &wgpu::Buffer) -> anyhow::Result<Vec<u8>> {
    let slice = buffer.slice(..);
    let (tx, rx) = std::sync::mpsc::channel();
    slice.map_async(wgpu::MapMode::Read, move |r| {
        let _ = tx.send(r);
    });
    device.poll(wgpu::PollType::wait_indefinitely())?;
    rx.recv().context("lecture de la carte graphique sans réponse")?.context("lecture de la carte graphique")?;
    let bytes = slice.get_mapped_range()?.to_vec();
    buffer.unmap();
    Ok(bytes)
}

/// The texels of a texture (COPY_SRC, one layer), its first level, row after row without padding.
pub fn read_texture(device: &wgpu::Device, queue: &wgpu::Queue, texture: &wgpu::Texture) -> anyhow::Result<Vec<u8>> {
    let (w, h) = (texture.width(), texture.height());
    let tight = w * texture.format().block_copy_size(None).context("format de texture illisible")?;
    let row = tight.next_multiple_of(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT);
    let buffer = device.create_buffer(&wgpu::BufferDescriptor {
        label: Some("texture readback"),
        size: row as u64 * h as u64,
        usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
        mapped_at_creation: false,
    });
    let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("texture readback") });
    encoder.copy_texture_to_buffer(
        texture.as_image_copy(),
        wgpu::TexelCopyBufferInfo { buffer: &buffer, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(h) } },
        wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 },
    );
    queue.submit([encoder.finish()]);
    let mut bytes = read_buffer(device, &buffer)?;
    if row != tight {
        bytes = bytes.chunks_exact(row as usize).flat_map(|r| &r[..tight as usize]).copied().collect();
    }
    Ok(bytes)
}

/// With PLANETGEN_MEMOIRE: what the GPU holds, the heaviest first, by name (a path: written after
/// what that file has).
pub fn memory_report(device: &wgpu::Device, when: &str) {
    let Ok(to) = std::env::var("PLANETGEN_MEMOIRE") else { return };
    let _ = device.poll(wgpu::PollType::wait_indefinitely());
    let Some(r) = device.generate_allocator_report() else { return };
    let mut by_name = std::collections::BTreeMap::<&str, (u64, u32)>::new();
    for a in &r.allocations {
        let e = by_name.entry(a.name.as_str()).or_default();
        (e.0, e.1) = (e.0 + a.size, e.1 + 1);
    }
    let mut all: Vec<_> = by_name.into_iter().collect();
    all.sort_by_key(|(_, (size, _))| std::cmp::Reverse(*size));
    let mb = |b: u64| b as f64 / (1u64 << 20) as f64;
    let mut text = format!("  mémoire GPU, {when} : {:.0} Mo occupés, {:.0} Mo réservés\n", mb(r.total_allocated_bytes), mb(r.total_reserved_bytes));
    for (name, (size, n)) in all.into_iter().take(28).filter(|a| a.1.0 > 2 << 20) {
        text += &format!("    {:>7.0} Mo  {name}{}\n", mb(size), if n > 1 { format!(" x{n}") } else { String::new() });
    }
    use std::io::Write;
    if to == "1" {
        eprint!("{text}");
    } else if let Ok(mut f) = std::fs::OpenOptions::new().append(true).create(true).open(&to) {
        let _ = f.write_all(text.as_bytes());
    }
}
