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

/// Drawings kept in memory.
const KEPT: usize = 220;

pub struct Drawing {
    /// Without its engines lit.
    pub ship: Sprite,
    pub lit: [i32; 2],
    pub texture: egui::TextureHandle,
    seen: u64,
}

type Queue = Arc<(Mutex<Vec<Spec>>, Condvar)>;

pub struct Shop {
    queue: Queue,
    done: Receiver<(Spec, Sprite, Sprite)>,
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
        let hands = std::thread::available_parallelism().map_or(2, |n| n.get().saturating_sub(2).clamp(1, 8));
        for _ in 0..hands {
            let (queue, tx, ctx): (Queue, Sender<_>, _) = (queue.clone(), tx.clone(), ctx.clone());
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
                    let ship = spec.draw();
                    let lit = ship.lit(0.55, 0).0;
                    if tx.send((spec, ship, lit)).is_err() {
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
        while let Ok((spec, ship, lit)) = self.done.try_recv() {
            self.asked.remove(&spec);
            let texture = ctx.load_texture(spec.code(), colour_image(&lit), PIXELS);
            self.kept.insert(spec, Drawing { ship, lit: [lit.w, lit.h], texture, seen: self.clock });
        }
        if self.kept.len() > KEPT {
            let old = self.clock.saturating_sub(120);
            self.kept.retain(|_, d| d.seen > old);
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
