//! Compiled shaders kept on disk. The large ones take the driver ten seconds and more; it has a
//! cache of its own, but one it stops writing to once full. One small file each, rewritten
//! whenever the shader, the adapter or the driver changes; losing them only costs time.

use std::hash::{DefaultHasher, Hash, Hasher};
use std::path::PathBuf;
use std::sync::atomic::{AtomicUsize, Ordering};

static BEGUN: AtomicUsize = AtomicUsize::new(0);
static DONE: AtomicUsize = AtomicUsize::new(0);

/// Shaders compiled since the program started, and those asked for: for a progress bar.
pub fn progress() -> (usize, usize) {
    let done = DONE.load(Ordering::Relaxed);
    (done, BEGUN.load(Ordering::Relaxed).max(done))
}

/// What a device needs for it, as far as the adapter has it.
pub fn cache_features(adapter: &wgpu::Adapter) -> wgpu::Features {
    // (And squeezed pictures, for the shops of the cities.)
    adapter.features() & (wgpu::Features::PIPELINE_CACHE | wgpu::Features::TEXTURE_COMPRESSION_BC)
}

/// Beside the program, as its presets and crash reports; in the user's own folder if it is
/// installed where it cannot write.
fn folder() -> PathBuf {
    let beside = std::env::current_exe().ok().and_then(|e| e.parent().map(|d| d.join("cache-shaders")));
    if let Some(d) = beside.filter(|d| std::fs::create_dir_all(d).is_ok()) {
        return d;
    }
    let base = std::env::var_os("LOCALAPPDATA").or_else(|| std::env::var_os("XDG_CACHE_HOME")).map_or_else(std::env::temp_dir, PathBuf::from);
    base.join("planetgen").join("shaders")
}

/// Runs `compile` with the cache of the shader `source`, known on disk as `name`.
pub fn with_cache<T>(device: &wgpu::Device, name: &str, source: &str, compile: impl FnOnce(Option<&wgpu::PipelineCache>) -> T) -> T {
    BEGUN.fetch_add(1, Ordering::Relaxed);
    let made = cached(device, name, source, compile);
    DONE.fetch_add(1, Ordering::Relaxed);
    made
}

fn cached<T>(device: &wgpu::Device, name: &str, source: &str, compile: impl FnOnce(Option<&wgpu::PipelineCache>) -> T) -> T {
    if !device.features().contains(wgpu::Features::PIPELINE_CACHE) {
        return compile(None);
    }
    let mut h = DefaultHasher::new();
    source.hash(&mut h);
    let id = h.finish().to_le_bytes();
    let path = folder().join(format!("{name}.bin"));
    let kept = std::fs::read(&path).ok().and_then(|b| b.strip_prefix(&id[..]).map(<[u8]>::to_vec));
    // SAFETY: the bytes come from `get_data`, below; wgpu checks its own header (adapter,
    // driver) and starts from an empty cache if they do not fit.
    let cache = unsafe { device.create_pipeline_cache(&wgpu::PipelineCacheDescriptor { label: Some(name), data: kept.as_deref(), fallback: true }) };
    let made = compile(Some(&cache));
    if let Some(data) = cache.get_data().filter(|d| kept.as_ref() != Some(d)) {
        // Whole or not at all: another copy of the program may be reading it.
        let part = path.with_extension(format!("{}.part", std::process::id()));
        let all = [&id[..], &data].concat();
        let written = std::fs::create_dir_all(folder()).and_then(|()| std::fs::write(&part, all)).and_then(|()| std::fs::rename(&part, &path));
        if written.is_err() {
            let _ = std::fs::remove_file(&part);
        }
    }
    made
}

/// A compute pipeline by way of the cache, known on disk as `name`; `module` was made from `source`.
pub fn compute(device: &wgpu::Device, name: &str, source: &str, module: &wgpu::ShaderModule, layout: Option<&wgpu::PipelineLayout>, entry: &str) -> wgpu::ComputePipeline {
    with_cache(device, name, source, |cache| {
        device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
            label: Some(entry),
            layout,
            module,
            entry_point: Some(entry),
            compilation_options: Default::default(),
            cache,
        })
    })
}
