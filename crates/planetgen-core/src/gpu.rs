use anyhow::Context;

/// A wgpu device and queue. Created headless here; an app can build one from its window
/// surface instead and pass the device and queue to the generator.
pub struct Gpu {
    pub instance: wgpu::Instance,
    pub adapter: wgpu::Adapter,
    pub device: wgpu::Device,
    pub queue: wgpu::Queue,
}

impl Gpu {
    pub fn headless() -> anyhow::Result<Self> {
        pollster::block_on(Self::headless_async())
    }

    pub async fn headless_async() -> anyhow::Result<Self> {
        let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle_from_env());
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
