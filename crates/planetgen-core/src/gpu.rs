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
