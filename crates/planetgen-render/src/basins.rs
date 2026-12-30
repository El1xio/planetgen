//! The squares of the planet whose waters are worked out (streams.rs of the core), kept in step with
//! the ground view: the generator draws their fields, they are read back, the water does its work on
//! threads of its own, and what it leaves comes back to the graphics card.

use std::collections::HashMap;
use std::sync::Arc;
use std::sync::atomic::{AtomicU8, Ordering};
use std::sync::mpsc::{Receiver, Sender, channel};

use glam::DVec3;
use planetgen_core::streams::{self, Fields, KEPT, Square, Survey, Waters};
use planetgen_core::{Generator, PatchJob, PatchSpec, Preset};

/// Squares kept beyond those in use.
const SPARE: usize = 16;

/// A square ready to be laid on the ground.
pub(crate) struct Ready {
    pub square: Square,
    pub height: wgpu::TextureView,
    pub streams: wgpu::TextureView,
    /// Kept for the finer squares to be worked out from it.
    waters: Option<Arc<Waters>>,
}

enum State {
    /// On its way from the graphics card (`told`: 1 there, 2 failed).
    Reading { spec: PatchSpec, buffers: [wgpu::Buffer; 2], told: Arc<AtomicU8> },
    Read(PatchSpec, [Vec<u8>; 2]),
    AtWork,
    Ready(Arc<Ready>),
    /// It could not be worked out: not tried again while it is in view, the wider ground stands for it.
    Failed,
}

pub(crate) struct Basins {
    pub survey: Survey,
    squares: HashMap<Square, (State, u64)>,
    job: Option<(Square, PatchJob)>,
    tell: Sender<(Square, Option<Waters>)>,
    heard: Receiver<(Square, Option<Waters>)>,
    at_work: usize,
    turn: u64,
}

fn half(h: u16) -> f32 {
    let s = if h >> 15 == 1 { -1.0 } else { 1.0 };
    let (e, m) = ((h >> 10 & 31) as i32, (h & 1023) as f32 / 1024.0);
    s * if e == 0 { m * 2f32.powi(-14) } else { (1.0 + m) * 2f32.powi(e.min(30) - 15) }
}

/// A texture's first level on its way back.
fn read(device: &wgpu::Device, enc: &mut wgpu::CommandEncoder, t: &wgpu::Texture, bytes: u32) -> wgpu::Buffer {
    let n = t.width();
    let buffer = device.create_buffer(&wgpu::BufferDescriptor { label: Some("fields of the waters"), size: (n * n * bytes) as u64, usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ, mapped_at_creation: false });
    enc.copy_texture_to_buffer(
        wgpu::TexelCopyTextureInfo { texture: t, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
        wgpu::TexelCopyBufferInfo { buffer: &buffer, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(n * bytes), rows_per_image: Some(n) } },
        wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 1 },
    );
    buffer
}

impl Basins {
    pub fn new(p: &Preset, strength: f32) -> Basins {
        let (tell, heard) = channel();
        Basins { survey: Survey::new(p, strength), squares: HashMap::new(), job: None, tell, heard, at_work: 0, turn: 0 }
    }

    /// The squares a patch lies on: `half` metres round `c`. None for the widest patches.
    pub fn under(&self, level: usize, c: DVec3, half: f64) -> Vec<Square> {
        let scale = match level {
            0 | 1 => streams::LAND,
            2 => 1,
            3 => 0,
            _ => return Vec::new(),
        };
        let rim = (streams::RIM as f64 + 2.0) * self.survey.cell(scale);
        self.survey.around(scale, c.normalize().to_array(), half * 1.02 + rim)
    }

    pub fn ready(&self, wanted: &[Square]) -> Option<Vec<Arc<Ready>>> {
        wanted.iter().map(|s| match self.squares.get(s) {
            Some((State::Ready(r), _)) => Some(r.clone()),
            _ => None,
        }).collect()
    }

    /// Goes on with the squares `wanted`, the first ones first; `rows` as for the patches (u32::MAX:
    /// all of them, at once). True while there is work left.
    pub fn update(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, generator: &Generator, p: &Preset, wanted: &[Square], rows: u32) -> bool {
        self.turn += 1;
        // Those they are worked out from come first.
        let mut all: Vec<Square> = Vec::new();
        let mut look = wanted.to_vec();
        while let Some(s) = look.pop() {
            if !all.contains(&s) {
                all.push(s);
                look.extend(self.survey.sources(s));
            }
        }
        let rank = |s: &Square| wanted.iter().position(|w| w == s).unwrap_or(0);
        all.sort_by_key(|s| (s.scale, rank(s)));
        for s in &all {
            if let Some(k) = self.squares.get_mut(s) {
                k.1 = self.turn;
            }
        }
        let now = rows == u32::MAX;
        loop {
            self.advance(device, queue, generator, p, &all, rows);
            let left = all.iter().any(|s| !matches!(self.squares.get(s), Some((State::Ready(_) | State::Failed, _))));
            if !left || !now {
                self.forget();
                return left;
            }
            if self.at_work > 0 && self.job.is_none() {
                if let Ok((s, w)) = self.heard.recv_timeout(std::time::Duration::from_millis(20)) {
                    self.keep(device, queue, s, w);
                }
            }
        }
    }

    fn advance(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, generator: &Generator, p: &Preset, all: &[Square], rows: u32) {
        while let Ok((s, w)) = self.heard.try_recv() {
            self.keep(device, queue, s, w);
        }
        // One square drawn at a time.
        if self.job.is_none() {
            if let Some(&s) = all.iter().find(|s| !self.squares.contains_key(s)) {
                self.job = Some((s, generator.start_ground_patch(device, queue, p, self.survey.patch(s))));
            }
        }
        if let Some((s, job)) = self.job.as_mut() {
            let s = *s;
            // (As much ground a frame as twice the rows of a patch of the view.)
            let rows = if rows == u32::MAX { rows } else { (rows * 4096 / job.spec.size).max(8) };
            if let Some(t) = generator.advance_patch(device, queue, job, rows) {
                self.job = None;
                let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("fields of the waters") });
                let buffers = [read(device, &mut enc, &t.height, 4), read(device, &mut enc, &t.material, 8)];
                queue.submit([enc.finish()]);
                let told = Arc::new(AtomicU8::new(0));
                let after = told.clone();
                buffers[0].slice(..).map_async(wgpu::MapMode::Read, |_| ());
                buffers[1].slice(..).map_async(wgpu::MapMode::Read, move |r| after.store(if r.is_ok() { 1 } else { 2 }, Ordering::Release));
                self.squares.insert(s, (State::Reading { spec: t.spec, buffers, told }, self.turn));
            }
        }
        let _ = device.poll(if rows == u32::MAX { wgpu::PollType::wait_indefinitely() } else { wgpu::PollType::Poll });
        for (state, _) in self.squares.values_mut() {
            let State::Reading { spec, buffers, told } = state else { continue };
            match told.load(Ordering::Acquire) {
                0 => continue,
                1 => {
                    let bytes = [0, 1].map(|k| buffers[k].slice(..).get_mapped_range().map(|d| d[..].to_vec()).unwrap_or_default());
                    *state = State::Read(*spec, bytes);
                }
                _ => *state = State::Failed,
            }
        }
        // Then the water, on as many threads as leave the program at ease.
        let most = (std::thread::available_parallelism().map_or(4, |n| n.get()) / 2).clamp(1, 6);
        for s in all {
            if self.at_work >= most {
                break;
            }
            if !matches!(self.squares.get(s), Some((State::Read(..), _))) {
                continue;
            }
            let sources = self.survey.sources(*s);
            if sources.iter().any(|q| matches!(self.squares.get(q), Some((State::Failed, _)))) {
                self.squares.insert(*s, (State::Failed, self.turn));
                continue;
            }
            let from: Option<Vec<Arc<Waters>>> = sources.iter().map(|q| match self.squares.get(q) {
                Some((State::Ready(r), _)) => r.waters.clone(),
                _ => None,
            }).collect();
            let Some(from) = from else { continue };
            let Some((State::Read(spec, bytes), _)) = self.squares.insert(*s, (State::AtWork, self.turn)) else { continue };
            self.at_work += 1;
            let (tell, survey, s) = (self.tell.clone(), self.survey, *s);
            std::thread::spawn(move || {
                let [height, material] = bytes;
                let height = height.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect();
                let material = material.chunks_exact(8).map(|b| [0, 2, 4, 6].map(|k| half(u16::from_le_bytes([b[k], b[k + 1]])))).collect();
                let from: Vec<&Waters> = from.iter().map(|w| &**w).collect();
                let fields = Fields { spec, height, material };
                let worked = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| streams::work(&survey, s, &fields, &from)));
                let _ = tell.send((s, worked.ok()));
            });
        }
    }

    /// What a square leaves, on the graphics card.
    fn keep(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, square: Square, w: Option<Waters>) {
        self.at_work -= 1;
        let Some(mut w) = w else {
            self.squares.insert(square, (State::Failed, self.turn));
            return;
        };
        let n = KEPT as u32;
        let texture = |format, bytes: u32, data: &[u8]| {
            let size = wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 1 };
            let t = device.create_texture(&wgpu::TextureDescriptor { label: Some("waters"), size, mip_level_count: 1, sample_count: 1, dimension: wgpu::TextureDimension::D2, format, usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::COPY_DST, view_formats: &[] });
            queue.write_texture(wgpu::TexelCopyTextureInfo { texture: &t, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All }, data, wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(n * bytes), rows_per_image: Some(n) }, size);
            t.create_view(&Default::default())
        };
        let height = texture(wgpu::TextureFormat::Rg32Float, 8, bytemuck::cast_slice(&w.height));
        let streams = texture(wgpu::TextureFormat::Rgba32Float, 16, bytemuck::cast_slice(&w.streams));
        (w.height, w.streams) = (Vec::new(), Vec::new());
        let waters = (square.scale < streams::LAND).then(|| Arc::new(w));
        self.squares.insert(square, (State::Ready(Arc::new(Ready { square, height, streams, waters })), self.turn));
    }

    /// Lets go of the squares left behind, the oldest first.
    fn forget(&mut self) {
        let mut old: Vec<(u64, Square)> = self.squares.iter().filter(|(_, (s, t))| *t < self.turn && matches!(s, State::Ready(_) | State::Read(..) | State::Failed)).map(|(s, (_, t))| (*t, *s)).collect();
        if old.len() > SPARE {
            old.sort_by_key(|o| o.0);
            for (_, s) in &old[..old.len() - SPARE] {
                self.squares.remove(s);
            }
        }
    }
}
