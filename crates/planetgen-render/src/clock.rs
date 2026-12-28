//! What each pass of a frame takes on the GPU, printed every so often when PLANETGEN_TEMPS is set
//! (gpu.rs asks for the timestamps then). Nothing otherwise.

use std::collections::BTreeMap;
use std::sync::atomic::{AtomicU32, Ordering::Relaxed};
use std::sync::{Mutex, OnceLock};

const MOST: u32 = 256;

struct Clock {
    set: wgpu::QuerySet,
    next: AtomicU32,
    names: Mutex<Vec<&'static str>>,
    resolved: wgpu::Buffer,
    read: wgpu::Buffer,
    /// Sum of each, and frames.
    sums: Mutex<(BTreeMap<&'static str, f64>, u32)>,
}

static CLOCK: OnceLock<Option<Clock>> = OnceLock::new();

fn get() -> Option<&'static Clock> {
    CLOCK.get().and_then(|c| c.as_ref())
}

/// Begins a frame: what the one before took is read.
pub fn frame(device: &wgpu::Device, queue: &wgpu::Queue) {
    let clock = CLOCK.get_or_init(|| {
        if std::env::var("PLANETGEN_TEMPS").is_err() || !device.features().contains(wgpu::Features::TIMESTAMP_QUERY) {
            return None;
        }
        let buffer = |usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some("clock"), size: MOST as u64 * 8, usage, mapped_at_creation: false });
        use wgpu::BufferUsages as U;
        Some(Clock {
            set: device.create_query_set(&wgpu::QuerySetDescriptor { label: Some("clock"), ty: wgpu::QueryType::Timestamp, count: MOST }),
            next: AtomicU32::new(0),
            names: Default::default(),
            resolved: buffer(U::QUERY_RESOLVE | U::COPY_SRC),
            read: buffer(U::COPY_DST | U::MAP_READ),
            sums: Default::default(),
        })
    });
    let Some(c) = clock else { return };
    let names = std::mem::take(&mut *c.names.lock().expect("clock"));
    c.next.store(0, Relaxed);
    if names.is_empty() {
        return;
    }
    c.read.slice(..).map_async(wgpu::MapMode::Read, |_| ());
    let _ = device.poll(wgpu::PollType::wait_indefinitely());
    if let Ok(d) = c.read.slice(..).get_mapped_range() {
        let t: &[u64] = bytemuck::cast_slice(&d[..]);
        let mut sums = c.sums.lock().expect("clock");
        for (k, name) in names.iter().enumerate() {
            *sums.0.entry(name).or_default() += t[2 * k + 1].saturating_sub(t[2 * k]) as f64 * queue.get_timestamp_period() as f64 * 1e-6;
        }
        sums.1 += 1;
        if sums.1 == 30 {
            let mut all: Vec<_> = sums.0.iter().map(|(n, s)| (*n, s / 30.0)).collect();
            all.sort_by(|a, b| b.1.total_cmp(&a.1));
            let total: f64 = all.iter().map(|a| a.1).sum();
            eprintln!("  passes, {total:.2} ms : {}", all.iter().filter(|a| a.1 > 0.02).map(|(n, s)| format!("{n} {s:.2}")).collect::<Vec<_>>().join(", "));
            *sums = Default::default();
        }
    }
    c.read.unmap();
}

fn pair(name: &'static str) -> Option<(&'static wgpu::QuerySet, u32)> {
    let c = get()?;
    let mut names = c.names.lock().expect("clock");
    let k = names.len() as u32;
    if 2 * k + 2 > MOST {
        return None;
    }
    names.push(name);
    Some((&c.set, 2 * k))
}

pub fn drawn(name: &'static str) -> Option<wgpu::RenderPassTimestampWrites<'static>> {
    pair(name).map(|(query_set, k)| wgpu::RenderPassTimestampWrites { query_set, beginning_of_pass_write_index: Some(k), end_of_pass_write_index: Some(k + 1) })
}

pub fn worked(name: &'static str) -> Option<wgpu::ComputePassTimestampWrites<'static>> {
    pair(name).map(|(query_set, k)| wgpu::ComputePassTimestampWrites { query_set, beginning_of_pass_write_index: Some(k), end_of_pass_write_index: Some(k + 1) })
}

/// Ends a frame.
pub fn stop(encoder: &mut wgpu::CommandEncoder) {
    let Some(c) = get() else { return };
    let n = c.names.lock().expect("clock").len() as u32 * 2;
    if n > 0 {
        encoder.resolve_query_set(&c.set, 0..n, &c.resolved, 0);
        encoder.copy_buffer_to_buffer(&c.resolved, 0, &c.read, 0, n as u64 * 8);
    }
}
