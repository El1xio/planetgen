//! Drawings made by other threads and kept as textures.

use std::collections::{HashMap, HashSet};
use std::sync::mpsc::{Receiver, Sender, channel};
use std::sync::{Arc, Condvar, Mutex};

use eframe::egui;
use pixelship::{Spec, Sprite};

/// Large ones look soft only when shrunk; enlarged pixels stay square.
pub const PIXELS: egui::TextureOptions = egui::TextureOptions {
    magnification: egui::TextureFilter::Nearest,
    minification: egui::TextureFilter::Linear,
    wrap_mode: egui::TextureWrapMode::ClampToEdge,
    mipmap_mode: None,
};

/// Pixels of drawings kept in memory, four bytes each: a carrier alone has fifteen million.
const KEPT: usize = 170_000_000;
/// Largest side of a texture made for the lists; a closer look has its own.
const LISTED: i32 = 2200;

pub struct Drawing {
    /// Without its engines lit.
    pub ship: Sprite,
    /// Size with its engines lit.
    pub lit: [i32; 2],
    /// Reduced more and more: how many times halved, and the texture.
    textures: Vec<(usize, egui::TextureHandle)>,
    seen: u64,
}

impl Drawing {
    /// The texture for a drawing shown at this many screen pixels per pixel.
    pub fn at(&self, scale: f32) -> egui::TextureId {
        let want = level(scale);
        self.textures.iter().rfind(|t| t.0 <= want).unwrap_or(&self.textures[0]).1.id()
    }

    fn pixels(&self) -> usize {
        self.ship.rgba.len() / 4
    }
}

/// How many times to halve a drawing before showing it at a scale.
pub fn level(scale: f32) -> usize {
    [0.72, 0.36, 0.18, 0.09].iter().filter(|s| scale <= **s).count()
}

type Queue = Arc<(Mutex<Vec<Spec>>, Condvar)>;

pub struct Shop {
    queue: Queue,
    done: Receiver<(Spec, Sprite, [i32; 2], Vec<(usize, Sprite)>)>,
    asked: HashSet<Spec>,
    kept: HashMap<Spec, Drawing>,
    clock: u64,
}

pub fn colour_image(s: &Sprite) -> egui::ColorImage {
    egui::ColorImage::from_rgba_unmultiplied([s.w as usize, s.h as usize], &s.rgba)
}

impl Shop {
    pub fn open(ctx: &egui::Context) -> Self {
        let queue: Queue = Default::default();
        let (tx, done) = channel();
        let hands = std::thread::available_parallelism().map_or(2, |n| n.get().saturating_sub(2).clamp(1, 5));
        // Giants take half a gigabyte while they are drawn: two at a time.
        let giants: Arc<(Mutex<u32>, Condvar)> = Arc::new((Mutex::new(2), Condvar::new()));
        for _ in 0..hands {
            let (queue, tx, ctx, giants): (Queue, Sender<_>, _, _) = (queue.clone(), tx.clone(), ctx.clone(), giants.clone());
            std::thread::spawn(move || {
                loop {
                    let spec = {
                        let mut q = queue.0.lock().unwrap();
                        loop {
                            // The last asked is the one being looked at.
                            match q.pop() {
                                Some(s) => break s,
                                None => q = queue.1.wait(q).unwrap(),
                            }
                        }
                    };
                    let giant = spec.length() > 2000.0;
                    if giant {
                        let mut left = giants.0.lock().unwrap();
                        while *left == 0 {
                            left = giants.1.wait(left).unwrap();
                        }
                        *left -= 1;
                    }
                    let ship = spec.draw();
                    let mut img = ship.lit(0.55, 0).0;
                    let size = [img.w, img.h];
                    let mut views = Vec::new();
                    for n in 0..5 {
                        if img.w.max(img.h) <= LISTED {
                            views.push((n, img.clone()));
                        }
                        img = img.halved();
                    }
                    if giant {
                        *giants.0.lock().unwrap() += 1;
                        giants.1.notify_one();
                    }
                    if tx.send((spec, ship, size, views)).is_err() {
                        return;
                    }
                    ctx.request_repaint();
                }
            });
        }
        Shop { queue, done, asked: HashSet::new(), kept: HashMap::new(), clock: 0 }
    }

    /// Takes in what the threads have finished. Once per frame.
    pub fn receive(&mut self, ctx: &egui::Context) {
        self.clock += 1;
        while let Ok((spec, ship, lit, views)) = self.done.try_recv() {
            self.asked.remove(&spec);
            let textures = views.iter().map(|(n, v)| (*n, ctx.load_texture(spec.code(), colour_image(v), PIXELS))).collect();
            self.kept.insert(spec, Drawing { ship, lit, textures, seen: self.clock });
        }
        // The least recently looked at go first, never those on screen.
        let mut total: usize = self.kept.values().map(Drawing::pixels).sum();
        while total > KEPT {
            let old = self.kept.iter().filter(|(_, d)| d.seen + 30 < self.clock).min_by_key(|(_, d)| d.seen).map(|(s, d)| (*s, d.pixels()));
            let Some((s, n)) = old else { break };
            self.kept.remove(&s);
            total -= n;
        }
    }

    pub fn get(&mut self, spec: &Spec) -> Option<&Drawing> {
        if let Some(d) = self.kept.get_mut(spec) {
            d.seen = self.clock;
            return self.kept.get(spec);
        }
        if self.asked.insert(*spec) {
            self.queue.0.lock().unwrap().insert(0, *spec);
            self.queue.1.notify_one();
        }
        None
    }

    /// Forgets what is asked and not begun: the page has changed.
    pub fn drop_orders(&mut self) {
        let mut q = self.queue.0.lock().unwrap();
        for s in q.drain(..) {
            self.asked.remove(&s);
        }
    }

    pub fn busy(&self) -> bool {
        !self.asked.is_empty()
    }
}
