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

/// Pixels of drawings kept in memory, four bytes each.
const KEPT: usize = 120_000_000;
/// Largest side of a texture made for the lists; a closer look has its own.
const LISTED: i32 = 2200;
/// A ship longer than this is not kept whole: a carrier alone may have two hundred million
/// pixels.
const GIANT: f32 = 2000.0;

pub fn giant(s: &Spec) -> bool {
    s.length() > GIANT
}

pub struct Drawing {
    /// Without its engines lit; a giant without its pixels.
    pub ship: Sprite,
    /// Size with its engines lit.
    pub lit: [i32; 2],
    /// Reduced more and more, engines lit: how many times halved, and the texture.
    textures: Vec<(usize, egui::TextureHandle)>,
    /// A giant's reductions, engines off.
    pub plain: Vec<(usize, Sprite)>,
    seen: u64,
}

impl Drawing {
    /// The texture for a drawing shown at this many screen pixels per pixel.
    pub fn at(&self, scale: f32) -> egui::TextureId {
        let want = level(scale);
        self.textures.iter().rfind(|t| t.0 <= want).unwrap_or(&self.textures[0]).1.id()
    }

    fn pixels(&self) -> usize {
        (self.ship.rgba.len() + self.plain.iter().map(|p| p.1.rgba.len()).sum::<usize>()) / 4
    }
}

/// How many times to halve a drawing before showing it at a scale.
pub fn level(scale: f32) -> usize {
    [0.72, 0.36, 0.18, 0.09, 0.045, 0.0225].iter().filter(|s| scale <= **s).count()
}

/// A giant whole, then halved again and again, for a close look.
pub struct Whole {
    pub spec: Spec,
    pub levels: Vec<Sprite>,
}

#[derive(Clone, Copy, PartialEq, Eq, Hash)]
enum Order {
    List(Spec),
    Whole(Spec),
}

enum Made {
    List(Spec, Sprite, [i32; 2], Vec<(usize, Sprite)>, Vec<(usize, Sprite)>),
    Whole(Whole),
}

type Queue = Arc<(Mutex<Vec<Order>>, Condvar)>;

pub struct Shop {
    queue: Queue,
    done: Receiver<Made>,
    asked: HashSet<Order>,
    kept: HashMap<Spec, Drawing>,
    /// The last giant looked at closely.
    whole: Option<Whole>,
    clock: u64,
}

pub fn colour_image(s: &Sprite) -> egui::ColorImage {
    egui::ColorImage::from_rgba_unmultiplied([s.w as usize, s.h as usize], &s.rgba)
}

fn make(o: Order) -> Made {
    match o {
        Order::Whole(spec) => {
            let mut levels = vec![spec.draw()];
            while levels[levels.len() - 1].h > 1500 {
                levels.push(levels[levels.len() - 1].halved());
            }
            Made::Whole(Whole { spec, levels })
        }
        Order::List(spec) if giant(&spec) => {
            let ship = spec.draw();
            let (w, h, side) = ship.lit_size();
            let known = ship.outline();
            let mut img = ship;
            let (mut views, mut plain) = (Vec::new(), Vec::new());
            for n in 0..6usize {
                if (w.max(h) >> n) <= LISTED {
                    let mut sheet = Sprite::sheet((w >> n) + 1, (h >> n) + 1, [0; 4]);
                    img.over(&mut sheet, side >> n, 0);
                    if let Some((f, x, y)) = known.flames(0.55, 0, n) {
                        f.over(&mut sheet, (side >> n) + x, y);
                    }
                    views.push((n, sheet));
                    plain.push((n, img.clone()));
                }
                img = img.halved();
            }
            Made::List(spec, known, [w, h], views, plain)
        }
        Order::List(spec) => {
            let ship = spec.draw();
            let mut img = ship.lit(0.55, 0).0;
            let size = [img.w, img.h];
            let mut views = Vec::new();
            for n in 0..6 {
                if img.w.max(img.h) <= LISTED {
                    views.push((n, img.clone()));
                }
                img = img.halved();
            }
            Made::List(spec, ship, size, views, Vec::new())
        }
    }
}

impl Shop {
    pub fn open(ctx: &egui::Context) -> Self {
        let queue: Queue = Default::default();
        let (tx, done) = channel();
        let hands = std::thread::available_parallelism().map_or(2, |n| n.get().saturating_sub(2).clamp(1, 5));
        // A giant already uses every core, and a gigabyte or two: one at a time.
        let slip = Arc::new(Mutex::new(()));
        for _ in 0..hands {
            let (queue, tx, ctx, slip): (Queue, Sender<_>, _, _) = (queue.clone(), tx.clone(), ctx.clone(), slip.clone());
            std::thread::spawn(move || {
                loop {
                    let order = {
                        let mut q = queue.0.lock().unwrap();
                        loop {
                            match q.pop() {
                                Some(s) => break s,
                                None => q = queue.1.wait(q).unwrap(),
                            }
                        }
                    };
                    let (Order::List(s) | Order::Whole(s)) = order;
                    let made = if giant(&s) {
                        let _alone = slip.lock().unwrap();
                        make(order)
                    } else {
                        make(order)
                    };
                    if tx.send(made).is_err() {
                        return;
                    }
                    ctx.request_repaint();
                }
            });
        }
        Shop { queue, done, asked: HashSet::new(), kept: HashMap::new(), whole: None, clock: 0 }
    }

    /// Takes in what the threads have finished. Once per frame.
    pub fn receive(&mut self, ctx: &egui::Context) {
        self.clock += 1;
        while let Ok(made) = self.done.try_recv() {
            match made {
                Made::Whole(w) => {
                    self.asked.remove(&Order::Whole(w.spec));
                    self.whole = Some(w);
                }
                Made::List(spec, ship, lit, views, plain) => {
                    self.asked.remove(&Order::List(spec));
                    let textures = views.iter().map(|(n, v)| (*n, ctx.load_texture(spec.code(), colour_image(v), PIXELS))).collect();
                    self.kept.insert(spec, Drawing { ship, lit, textures, plain, seen: self.clock });
                }
            }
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

    fn ask(&mut self, o: Order, first: bool) {
        if self.asked.insert(o) {
            let mut q = self.queue.0.lock().unwrap();
            // Taken from the end.
            if first { q.push(o) } else { q.insert(0, o) }
            self.queue.1.notify_one();
        }
    }

    pub fn get(&mut self, spec: &Spec) -> Option<&Drawing> {
        if let Some(d) = self.kept.get_mut(spec) {
            d.seen = self.clock;
            return self.kept.get(spec);
        }
        self.ask(Order::List(*spec), false);
        None
    }

    /// A giant at full size, for the close-up; asked for if it is not there.
    pub fn whole(&mut self, spec: &Spec) -> Option<&Whole> {
        if self.whole.as_ref().is_none_or(|w| w.spec != *spec) {
            self.ask(Order::Whole(*spec), true);
            return None;
        }
        self.whole.as_ref()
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
