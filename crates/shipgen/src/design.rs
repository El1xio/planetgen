//! How each army builds its ships, class by class, out of the parts of `kit`.

use crate::kit::*;
use crate::rng::Rng;
use crate::{Army, Class, Spec};

fn rgb(h: u32) -> [f32; 3] {
    [(h >> 16 & 255) as f32 / 255.0, (h >> 8 & 255) as f32 / 255.0, (h & 255) as f32 / 255.0]
}

/// Materials in the order of `Mat`, and the colour of the engines.
fn palette(spec: Spec, r: &mut Rng) -> (Vec<Material>, [f32; 3]) {
    // Hull, upper plates, trim, marks, machinery; accents (one is drawn); engines.
    let (c, accents, glow): ([u32; 5], [u32; 3], u32) = match spec.army {
        Army::Union => ([0x73787b, 0x868a8c, 0x43484d, 0xbfc1be, 0x35383b], [0x4d6072, 0x74473a, 0x7d7455], 0x7db4ff),
        Army::Empire => ([0x92959a, 0x9ea1a5, 0x74777c, 0x4b4e53, 0x63666b], [0x54575c, 0x6e3a36, 0x5d6168], 0x9cc4ff),
        Army::Forges => ([0x5b574c, 0x6b6556, 0x3b3935, 0xb3a988, 0x2e2c29], [0x96732e, 0x74412c, 0x5a6147], 0xffa066),
        Army::Sylve => ([0xc6c8c9, 0xd2d3d2, 0x2c3035, 0x3a3f45, 0x2a2d31], [0x94836a, 0x4a5763, 0x6e3038], 0x8fd8ff),
        Army::Essaim => ([0x3e3d45, 0x4b4850, 0x6a5748, 0x8a7a66, 0x232227], [0x5c3133, 0x5b4c3e, 0x45405c], 0xa98cff),
        Army::Consortium => ([0xa39f95, 0xb0aca3, 0x5a5d5f, 0x34373a, 0x36383a], [0xa5672f, 0x35606c, 0xa48938], 0x9fd0ff),
    };
    let stealth = spec.class == Class::Stealth;
    let accent = r.pick(&accents);
    let k = r.range(0.92, 1.06) * if stealth { 0.42 } else { 1.0 };
    let warm = r.range(-0.012, 0.012);
    let shiny = if spec.army == Army::Sylve { 0.2 } else { 0.0 };
    let paint = |h: u32, k: f32| {
        let c = rgb(h);
        Material { color: [c[0] * k + warm, c[1] * k, c[2] * k - warm], metal: if spec.army == Army::Essaim { 0.65 } else { 0.18 }, rough: if stealth { 0.72 } else { 0.5 - shiny }, emit: 0.0, tex: Tex::Paint }
    };
    let bare = |h: u32, rough: f32| Material { color: rgb(h), metal: 0.85, rough, emit: 0.0, tex: Tex::Plain };
    let light = |c: [f32; 3], emit: f32| Material { color: c, metal: 0.0, rough: 1.0, emit, tex: Tex::Plain };
    let g = rgb(glow);
    let city = spec.army == Army::Empire || spec.class.capital();
    let box_ = |h: u32| Material { tex: Tex::Mech, metal: 0.1, rough: 0.7, ..paint(h, 1.0) };
    let mats = vec![
        paint(c[0], k),
        paint(c[1], k),
        // On large ships the odd plates stand out less.
        if spec.class.capital() && spec.army != Army::Sylve { Material { color: std::array::from_fn(|a| (rgb(c[2])[a] + rgb(c[0])[a]) * 0.5), ..paint(c[2], 1.0) } } else { paint(c[2], if stealth { 0.6 } else { 1.0 }) },
        paint(accent, if stealth { 0.5 } else { 1.0 }),
        Material { tex: Tex::Plain, metal: 0.0, rough: 0.7, ..paint(c[3], if stealth { 0.6 } else { 1.0 }) },
        Material { color: rgb(c[4]), metal: 0.55, rough: 0.55, emit: 0.0, tex: if city { Tex::City } else { Tex::Mech } },
        bare(0x3a3c3f, 0.42),
        bare(0x5a5450, 0.34),
        Material { color: rgb(if r.chance(0.25) { 0x2a2010 } else { 0x0d1216 }), metal: 0.25, rough: 0.14, emit: 0.0, tex: Tex::Plain },
        light([g[0] * 0.45 + 0.55, g[1] * 0.45 + 0.55, g[2] * 0.45 + 0.55], 1.0),
        light([1.0, 0.9, 0.72], 0.7),
        box_(accent),
        box_([0x5e6d72, 0x6d6f72, 0x6b4a35, 0x7f8a8c, 0x4c4452, 0x4b6672][spec.army as usize]),
        box_([0x82857f, 0x55585c, 0x4c5248, 0x9a9484, 0x3b4a44, 0x8b8474][spec.army as usize]),
    ];
    (mats, g)
}

impl Class {
    /// Ships with a bridge rather than a cockpit.
    pub fn capital(self) -> bool {
        matches!(self, Class::Destroyer | Class::Cruiser | Class::Battleship | Class::Dreadnought | Class::Carrier)
    }
}

struct Plan {
    length: f32,
    /// Length over the width of the fuselage.
    slim: f32,
    /// Plates, against the half width.
    plate: f32,
    /// How far the class goes: engines, storeys, weapons.
    rank: i32,
    turrets: i32,
}

fn plan(c: Class) -> Plan {
    let p = |length, slim, plate, rank, turrets| Plan { length, slim, plate, rank, turrets };
    match c {
        Class::Fighter => p(18.0, 4.0, 0.42, 0, 0),
        Class::Stealth => p(34.0, 4.6, 0.6, 0, 0),
        Class::Corvette => p(48.0, 3.2, 0.32, 1, 1),
        Class::Frigate => p(120.0, 3.6, 0.23, 2, 3),
        Class::Freighter => p(210.0, 3.5, 0.19, 2, 1),
        Class::Destroyer => p(235.0, 4.2, 0.18, 3, 5),
        Class::Cruiser => p(380.0, 3.7, 0.145, 4, 8),
        Class::Battleship => p(580.0, 3.2, 0.12, 5, 12),
        Class::Carrier => p(690.0, 2.8, 0.11, 5, 8),
        Class::Dreadnought => p(1050.0, 3.0, 0.095, 6, 18),
    }
}

impl Yard {
    fn capital(&self) -> bool {
        self.d.spec.class.capital()
    }

    fn seed(&self) -> u64 {
        self.d.spec.seed as u64
    }

    /// The command tower of a large ship: storeys, a band of windows, aerials.
    fn tower(&mut self, x: f32, y: f32, w: f32, tiers: i32, r: &mut Rng) {
        let mut k = 1.0;
        let mut y = y;
        for i in 0..tiers {
            let z = self.z([x, y]).max(0.0);
            let (a, l) = (w * k, w * k * r.range(1.1, 1.6));
            let v: Vec<P> = [[0.0, -1.0], [0.5, -1.0], [0.86, -0.5], [1.0, 0.1], [0.92, 0.9], [0.45, 1.0], [0.0, 1.0]].iter().map(|p| [p[0] * a, p[1] * l]).collect();
            let v: Vec<P> = both(&v).iter().map(|p| [p[0] + x, p[1] + y]).collect();
            self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (z * 0.7, z + w * 0.24), Profile::Facet(a * 0.1, 0.7, a * 0.3), Mat::Dark);
            self.cut(v, self.u * 0.9, if i % 2 == 0 { Mat::Upper } else { Mat::Hull }, false, 0, r);
            k *= r.range(0.56, 0.74);
            y -= l * r.range(0.0, 0.22);
        }
        let z = self.z([x, y]).max(0.0);
        let a = w * k * 0.9;
        let v = vec![[-a, a * 0.4], [-a * 0.8, -a * 0.35], [0.0, -a * 0.6], [a * 0.8, -a * 0.35], [a, a * 0.4], [a * 0.5, a * 0.75], [-a * 0.5, a * 0.75]];
        self.add(Shape::Poly(v.clone(), 0.0), [x, y], (z, z + a * 0.5), Profile::Bevel(a * 0.2), Mat::Glass);
        self.add(Shape::Poly(v.iter().map(|p| [p[0] * 0.8, p[1] * 0.74 + a * 0.12]).collect(), 0.0), [x, y], (z, z + a * 0.7), Profile::Bevel(a * 0.1), Mat::Upper);
        self.on(Shape::Circle(a * 0.24), [x + a * 0.2, y + a * 0.2], a * 0.14, a * 0.1, Mat::Trim);
        for m in [-1.0, 1.0] {
            self.add(Shape::Box(a * 0.02, a * 0.6, 0.0), [x + m * a * 0.52, y + a * 0.5], (z, z + a * 0.95), Profile::Bevel(a * 0.02), Mat::Gun);
        }
        self.taken.push([x, y, w * 1.25]);
    }

    /// Gunmetal and wedges: a chisel nose, armoured shoulders, engine pods held out on wings.
    fn union(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let small = !self.capital();
        let neck = r.range(0.32, 0.44);
        let shoulder = r.range(0.62, 0.8);
        let nose = r.range(0.1, 0.2);
        // Lower hull.
        let bow = if small { [(0.0, 0.03), (nose * 0.8, 0.03), (0.32, 0.12), (0.44, neck - 0.08)] } else { [(0.0, 0.0), (0.34 + nose, 0.0), (0.56 + nose, 0.07), (0.6, neck - 0.09)] };
        let low = self.half(&[bow[0], bow[1], bow[2], bow[3], (shoulder + 0.2, neck), (1.0, neck + 0.1), (0.94, 0.62), (0.7, 0.68), (0.76, 0.86), (0.6, 0.93), (0.0, 0.93)]);
        // Pods and wings come first: the hull lies over their roots.
        let pods = if k >= 4 { 2 } else { 1 };
        let out = r.range(1.05, 1.4) * b;
        let (pw, pl) = (b * r.range(0.24, 0.32) / (1.0 + 0.12 * (pods - 1) as f32), self.l * r.range(0.24, 0.32));
        let py = self.y(r.range(0.7, 0.78));
        let sweep = r.range(-0.1, 0.24) * self.l;
        let reach = out + b * if k < 2 { r.range(1.0, 1.9) } else if small { r.range(0.4, 0.7) } else { r.range(0.15, 0.5) };
        let canards = r.chance(0.5) && k < 2;
        for m in [-1.0, 1.0] {
            let y = py - pl * 0.2;
            self.wing(m, (b * 0.4, y - self.l * 0.22, y + self.l * 0.17), (reach, y + sweep - self.l * 0.05, y + sweep + self.l * 0.07), b * 0.24, Mat::Hull, self.seed());
            if canards {
                // A canard ahead.
                let c = self.y(neck * 0.62);
                self.wing(m, (b * 0.2, c - self.l * 0.05, c + self.l * 0.06), (b * r.range(0.9, 1.1), c + self.l * 0.07, c + self.l * 0.11), b * 0.2, Mat::Upper, self.seed() ^ 5);
            }
            for i in 0..pods {
                let mut twin = Rng::new(self.seed(), "pod");
                self.nacelle(m * (out - i as f32 * pw * 2.15), py + i as f32 * pl * 0.24, pw, pl, (0.0, b * 0.46), Mat::Hull, &mut twin);
            }
            if small {
                let g = (reach - b * 0.4) * 0.72 + b * 0.4;
                self.gun(m * g, py + sweep * 0.7 - self.l * 0.06, b * 0.07, self.l * 0.14);
            }
        }
        for m in if k == 0 { vec![] } else { vec![-1.0, 1.0] } {
            self.nozzle(m * b * 0.32, self.y(0.94), b * 0.25, b * 0.3);
        }
        if k == 0 {
            self.nozzle(0.0, self.y(0.94), b * 0.34, b * 0.32);
        }
        self.hull(&low, (0.0, b * 0.46), 1.0, Mat::Hull, r);
        // The spine, and cheeks at the shoulders.
        let top = self.half(&[(0.0, 0.1), (0.12, 0.11), (0.27, neck - 0.08), (0.5, neck + 0.05), (0.56, 0.6), (0.38, 0.7), (0.42, 0.84), (0.26, 0.9), (0.0, 0.9)]);
        self.hull(&top, (b * 0.3, b * 0.72), 0.85, Mat::Upper, r);
        for m in [-1.0, 1.0] {
            let v: Vec<P> = [(0.48, neck - 0.01), (0.66, neck - 0.03), (0.98, neck + 0.05), (0.98, neck + 0.17), (0.62, neck + 0.22)].iter().map(|q| [m * q.0 * b, self.y(q.1)]).collect();
            self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (b * 0.2, b * 0.6), Profile::Facet(b * 0.05, 0.4, b * 0.2), Mat::Dark);
            let mut twin = Rng::new(self.seed(), "cheek");
            self.cut(v, self.u, Mat::Hull, false, 0, &mut twin);
        }
        if small {
            let w = b * [0.21, 0.24, 0.17, 0.2][k.min(3) as usize];
            self.canopy(0.0, self.y(0.17 + 0.05 * (k == 0) as i32 as f32), w, w * r.range(2.0, 2.7), w * 0.9);
            for m in [-1.0, 1.0] {
                // Fins.
                let y = self.y(0.84);
                self.add(Shape::Poly(vec![[m * b * 0.5, y - self.l * 0.12], [m * b * 0.62, y], [m * b * 0.64, y + self.l * 0.11], [m * b * 0.53, y + self.l * 0.1]], 0.0), [0.0, 0.0], (b * 0.3, b * 1.0), Profile::Bevel(b * 0.05), Mat::Accent);
            }
        } else {
            self.tower(0.0, self.y(r.range(0.6, 0.66)), b * 0.32, 2 + (k > 4) as i32, r);
        }
    }

    /// Daggers of pale steel: terraces on a wedge, trenches full of machinery.
    fn empire(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let small = !self.capital();
        let b = if small { b * r.range(1.15, 1.6) } else { b * 1.5 };
        let back = r.range(0.88, 0.94);
        let notch = r.range(0.0, 0.12);
        let prongs = small && r.chance(0.6);
        let n = if k == 0 { 2 } else { 3 + 2 * (k > 4) as i32 };
        for i in 0..n {
            let x = (i as f32 - (n - 1) as f32 * 0.5) * b * 1.15 / n as f32;
            let big = n % 2 == 1 && i == n / 2;
            self.nozzle(x, self.y(0.955), b * if big { 0.62 } else { 0.5 } / n as f32, b * 0.2);
        }
        let tip = if prongs { 0.22 } else { 0.012 };
        let half: Vec<P> = [(0.0, if prongs { 0.16 } else { 0.0 }), (tip * 0.6, if prongs { 0.15 } else { 0.0 }), (tip, 0.0), (tip + 0.06, 0.0), (0.62, 0.55 + notch * 0.5), (1.0, back - 0.02), (0.97, back + 0.03), (0.6, 0.965), (0.0, 0.965)].iter().map(|q| [q.0 * b, self.y(q.1)]).collect();
        self.hull(&half, (0.0, b * 0.3), 1.35, Mat::Hull, r);
        // The trench along the edge.
        let inner = |s: f32, y0: f32, y1: f32, y: &dyn Fn(f32) -> f32| -> Vec<P> {
            let w = |t: f32| b * s * ((t - 0.02) / (back - 0.02)).clamp(0.0, 1.0);
            vec![[0.0, y(y0)], [w(y0) * 0.55, y(y0)], [w(y1), y(y1 - 0.03)], [w(y1) * 0.94, y(y1)], [0.0, y(y1)]]
        };
        let l = self.l;
        let y = move |t: f32| (t * 2.0 - 1.0) * l;
        // Terraces, each a wedge of its own, on a layer of machinery.
        let tiers = if small { 1 + (k > 0) as i32 } else { 3 + (k > 4) as i32 };
        let (mut from, mut s, mut to) = (r.range(0.2, 0.3), 0.76, back - 0.03);
        for i in 0..tiers {
            let z = b * (0.26 + 0.13 * i as f32);
            let under = both(&inner(s * 1.06, from - 0.015, to + 0.008, &y));
            self.add(Shape::Poly(under, 0.0), [0.0, 0.0], (0.0, z + b * 0.035), Profile::Bevel(b * 0.03), Mat::Dark);
            let v = inner(s, from, to, &y);
            self.hull(&v, (z, z + b * 0.13), 1.1 - 0.15 * i as f32, if i % 2 == 0 { Mat::Upper } else { Mat::Hull }, r);
            from += (to - from) * r.range(0.24, 0.36);
            to -= r.range(0.015, 0.05);
            s *= r.range(0.62, 0.74);
        }
        if small {
            let w = b * if k == 0 { 0.17 } else { 0.13 };
            self.canopy(0.0, self.y(if k == 0 { 0.5 } else { 0.42 }), w, w * 2.0, w);
            for m in [-1.0, 1.0] {
                self.gun(m * b * if prongs { 0.25 } else { 0.42 }, self.y(if prongs { 0.12 } else { 0.42 }), b * 0.045, l * 0.13);
                // Side blades standing on the wedge.
                if k < 2 {
                    let x = m * b * 0.86;
                    self.add(Shape::Poly(vec![[x, self.y(0.5)], [x + m * b * 0.09, self.y(0.62)], [x + m * b * 0.12, self.y(0.97)], [x - m * b * 0.02, self.y(1.0)]], 0.0), [0.0, 0.0], (0.0, b * 0.6), Profile::Bevel(b * 0.04), Mat::Trim);
                }
            }
        } else {
            // The city, then the bridge on its neck.
            let at = self.y(back - 0.13);
            for _ in 0..30 + 14 * k {
                let (x, v) = (r.range(0.03, 0.34) * b, self.y(r.range(back - 0.34, back - 0.05)));
                let (a, c) = (b * r.range(0.012, 0.045), b * r.range(0.015, 0.07));
                let h = b * r.range(0.02, 0.09);
                for m in [-1.0, 1.0] {
                    self.on(Shape::Box(a, c, a * 0.2), [m * x, v], h, a * 0.2, r.pick(&[Mat::Upper, Mat::Hull, Mat::Dark]));
                }
            }
            let z = self.z([0.0, at]);
            self.add(Shape::Box(b * 0.075, b * 0.1, b * 0.03), [0.0, at], (z - b * 0.1, z + b * 0.14), Profile::Bevel(b * 0.03), Mat::Dark);
            let w = b * 0.24;
            let head = vec![[-w, -w * 0.1], [-w * 0.75, -w * 0.38], [w * 0.75, -w * 0.38], [w, -w * 0.1], [w * 0.92, w * 0.32], [-w * 0.92, w * 0.32]];
            let head: Vec<P> = head.iter().map(|q: &P| [q[0], q[1] + at]).collect();
            self.add(Shape::Poly(head.clone(), 0.0), [0.0, 0.0], (z + b * 0.1, z + b * 0.24), Profile::Facet(w * 0.06, 0.5, w * 0.2), Mat::Dark);
            self.cut(head, self.u * 0.8, Mat::Upper, false, 0, r);
            self.on(Shape::Box(w * 0.62, w * 0.03, 0.0), [0.0, at - w * 0.3], w * 0.02, w * 0.01, Mat::Lamp);
            for m in [-1.0, 1.0] {
                self.on(Shape::Box(w * 0.13, w * 0.13, w * 0.05), [m * w * 0.6, at + w * 0.02], w * 0.12, w * 0.05, Mat::Trim);
                self.on(Shape::Circle(w * 0.08), [m * w * 0.6, at + w * 0.02], w * 0.1, w * 0.07, Mat::Upper);
            }
            self.taken.push([0.0, at, w * 1.2]);
        }
    }

    /// Frames, cages and loot: a crooked hull, arms, engines hung where there was room.
    fn forges(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let l = self.l;
        let small = !self.capital();
        let lean = r.pick(&[-1.0, 1.0]);
        // Engines on arms.
        let pods = 1 + (k >= 4) as i32;
        let (pw, pl) = (b * r.range(0.28, 0.36) / (1.0 + 0.2 * (pods - 1) as f32), l * r.range(0.2, 0.3));
        let out = b * r.range(1.2, 1.45);
        for i in 0..pods {
            let y = self.y(r.range(0.72, 0.8) - 0.3 * i as f32);
            for m in [-1.0, 1.0] {
                for dy in [-0.35, 0.2] {
                    self.add(Shape::Box(out * 0.5, b * 0.075, b * 0.02), [m * out * 0.5, y + dy * pl], (0.0, b * 0.3), Profile::Bevel(b * 0.03), Mat::Trim);
                }
                let mut twin = Rng::new(self.seed() + i as u64, "pod");
                self.nacelle(m * out, y, pw, pl * if i == 0 { 1.0 } else { 0.7 }, (0.0, b * 0.5), Mat::Hull, &mut twin);
            }
        }
        for m in [-0.42, 0.42] {
            self.nozzle(m * b, self.y(0.93), b * 0.26, b * 0.28);
        }
        // Prongs ahead, uneven.
        let jaw = r.range(0.26, 0.36);
        for m in [-1.0, 1.0] {
            let tip = if m == lean { 0.0 } else { r.range(0.04, 0.12) };
            let (x0, x1) = (0.42 * b, r.range(0.82, 0.98) * b);
            let v = vec![[m * x0, self.y(tip + 0.02)], [m * (x0 + (x1 - x0) * 0.7), self.y(tip)], [m * x1, self.y(tip + 0.08)], [m * x1, self.y(jaw + 0.14)], [m * x0, self.y(jaw + 0.14)]];
            self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (0.0, b * 0.4), Profile::Facet(b * 0.05, 0.7, b * 0.16), Mat::Dark);
            self.cut(v, self.u * 1.1, if m == lean { Mat::Hull } else { Mat::Upper }, false, 0, r);
            if small {
                self.gun(m * (x0 - b * 0.09), self.y(jaw - 0.03), b * 0.08, l * 0.13);
            }
        }
        // Braces between the prongs.
        for i in 0..3 {
            let y = self.y(jaw - 0.02 - 0.07 * i as f32);
            self.add(Shape::Box(b * 0.5, b * 0.035, 0.0), [0.0, y], (0.0, b * 0.22), Profile::Round(b * 0.035), Mat::Gun);
        }
        let v = self.half(&[(0.0, jaw), (0.55, jaw), (1.0, jaw + 0.07), (1.0, 0.56), (0.84, 0.59), (0.84, 0.7), (0.96, 0.73), (0.96, 0.88), (0.72, 0.92), (0.0, 0.92)]);
        self.hull(&v, (0.0, b * 0.5), 1.1, Mat::Hull, r);
        // An open waist crossed by frames.
        let (c0, c1) = (self.y(r.range(0.54, 0.6)), self.y(r.range(0.68, 0.74)));
        let mid = (c0 + c1) * 0.5;
        self.on(Shape::Box(b * 0.52, (c1 - c0) * 0.5, b * 0.05), [0.0, mid], -b * 0.2, b * 0.03, Mat::Dark);
        for i in 0..4 {
            let y = c0 + (c1 - c0) * (i as f32 + 0.5) / 4.0;
            self.add(Shape::Box(b * 0.58, b * 0.028, 0.0), [0.0, y], (0.0, b * 0.5), Profile::Bevel(b * 0.015), Mat::Trim);
        }
        self.taken.push([0.0, mid, (c1 - c0) * 0.6]);
        for x in [-0.3, 0.05, 0.22] {
            self.add(Shape::Box(b * 0.045, (c1 - c0) * 0.52, 0.0), [x * b * lean, mid], (0.0, b * 0.43), Profile::Round(b * 0.045), Mat::Gun);
        }
        // The cabin, off to one side; a tank or a mast on the other.
        let x = lean * b * r.range(0.4, 0.54);
        let cy = self.y(jaw + 0.06);
        let w = b * if small { 0.27 } else { 0.24 };
        let cab: Vec<P> = [[-0.8, -1.7], [0.8, -1.7], [1.1, -0.9], [1.1, 1.6], [-1.1, 1.6], [-1.1, -0.9]].iter().map(|q| [x + q[0] * w, cy + q[1] * w]).collect();
        self.add(Shape::Poly(cab.clone(), 0.0), [0.0, 0.0], (b * 0.2, b * 0.74), Profile::Facet(w * 0.2, 0.6, w * 0.4), Mat::Dark);
        self.cut(cab, self.u * 0.8, Mat::Upper, false, 0, r);
        if small {
            self.canopy(x, cy - w * 0.4, w * 0.62, w * 1.15, w * 0.4);
        } else {
            self.tower(x, cy + w * 0.2, w * 0.8, 2, r);
        }
        let tx = -x * 1.05;
        for i in 0..2 {
            let y = cy + (i as f32 - 0.2) * b * 0.42;
            self.add(Shape::Box(b * 0.24, b * 0.15, b * 0.1), [tx, y], (b * 0.2, b * 0.66), Profile::Round(b * 0.15), Mat::CargoB);
            for q in [-0.12, 0.12] {
                self.on(Shape::Box(b * 0.012, b * 0.16, 0.0), [tx + q * b, y], b * 0.02, b * 0.006, Mat::Trim);
            }
            self.taken.push([tx, y, b * 0.26]);
        }
        // Patches, bolted on.
        for _ in 0..4 + k {
            let (px, py) = (r.range(-0.85, 0.85) * b, self.y(r.range(jaw + 0.1, 0.9)));
            let (a, c) = (self.u * r.range(0.5, 1.2), self.u * r.range(0.4, 1.4));
            if self.free([px, py], a) {
                self.put(Shape::Box(a, c, a * 0.2), [px, py], r.range(-0.06, 0.06), (0.0, self.u * 0.12), Profile::Bevel(self.u * 0.05), r.pick(&[Mat::Accent, Mat::Trim, Mat::Upper]), Op::Raise);
            }
        }
    }

    /// Yachts of war: one long curve, black glass, engines grown into the wings.
    fn sylve(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let l = self.l;
        let small = !self.capital();
        let widest = r.range(0.52, 0.66);
        let y_wing = r.range(0.62, 0.7);
        let sweep = l * r.range(0.12, 0.42) * if r.chance(0.2) { -0.6 } else { 1.0 };
        let reach = b * if small { r.range(2.0, 2.9) } else { r.range(1.45, 1.9) };
        let pods = 1 + (k >= 4) as i32;
        // The wings: curves that thin out to the tip.
        let y = self.y(y_wing);
        let bend = r.range(1.5, 2.4);
        let at = |t: f32, back: f32| [b * 0.35 + (reach - b * 0.35) * t, y + back + sweep * t.powf(bend)];
        let step = |i: i32| i as f32 / 14.0;
        let mut wing: Vec<P> = (0..=14).map(|i| at(step(i), -l * 0.3 * (1.0 - step(i)).powf(1.5))).collect();
        wing.extend((0..=14).rev().map(|i| at(step(i), l * 0.03 + l * 0.17 * (1.0 - step(i)).powf(1.4))));
        for v in [mirror(&wing), wing.clone()] {
            self.add(Shape::Poly(v, 0.0), [0.0, 0.0], (0.0, b * 0.24), Profile::Round(l * 0.07), Mat::Dark);
        }
        self.cut(wing, self.u * 2.6, Mat::Hull, true, 0, r);
        for m in [-1.0, 1.0] {
            for i in 0..pods {
                let mut twin = Rng::new(self.seed(), "pod");
                let w = b * if pods == 1 { 0.25 } else { 0.2 };
                self.nacelle(m * b * (0.98 + 0.42 * i as f32), self.y(y_wing + 0.08 + 0.02 * i as f32), w, l * 0.27, (0.0, b * 0.42), Mat::Upper, &mut twin);
            }
            if small {
                self.gun(m * (b * 0.6 + reach * 0.32), self.y(y_wing) + sweep * 0.2 - l * 0.06, b * 0.055, l * 0.12);
            }
        }
        self.nozzle(0.0, self.y(0.945), b * 0.3, b * 0.26);
        let pts = [(0.0, 0.0), (0.09, 0.012), (0.3, 0.12), (0.5, 0.28), (r.range(0.6, 0.76), widest), (0.6, 0.8), (0.38, 0.92), (0.3, 0.95)];
        let mut v = smooth(&self.half(&pts), 7);
        v.push([0.0, self.y(0.95)]);
        self.hull(&v, (0.0, b * 0.62), 2.6, Mat::Upper, r);
        // A black band along the back, up to the glass.
        let w = r.range(0.13, 0.2);
        let mut band = smooth(&self.half(&[(0.0, 0.16), (w * 0.8, 0.22), (w, 0.4), (w * 1.3, widest), (w * 0.7, 0.84), (w * 0.3, 0.9)]), 6);
        band.push([0.0, self.y(0.9)]);
        self.on(Shape::Poly(both(&band), 0.0), [0.0, 0.0], b * 0.05, b * 0.05, Mat::Trim);
        let c = b * if small { 0.24 } else { 0.13 };
        self.canopy(0.0, self.y(if small { 0.29 } else { 0.24 }), c, c * r.range(2.4, 3.2), c * 0.7);
        for m in [-1.0, 1.0] {
            // A thread of colour along the flank.
            let line: Vec<P> = smooth(&self.half(&[(0.24, 0.2), (0.42, 0.36), (0.5, widest), (0.42, 0.8)]), 6);
            let mut q = line.clone();
            q.extend(line.iter().rev().map(|p| [p[0] - b * 0.022, p[1]]));
            self.paint(Shape::Poly(if m < 0.0 { mirror(&q) } else { q }, 0.0), [0.0, 0.0], 0.0, Mat::Accent);
        }
        if !small {
            // Long windows of the decks below.
            for m in [-1.0, 1.0] {
                for i in 0..9 {
                    let y = self.y(0.36 + 0.045 * i as f32);
                    self.on(Shape::Box(b * 0.02, l * 0.034, b * 0.01), [m * b * 0.4, y], -b * 0.015, b * 0.006, if i % 3 == 1 { Mat::Lamp } else { Mat::Glass });
                }
            }
            self.tower(0.0, self.y(widest + 0.05), b * 0.24, 2, r);
        }
    }

    /// Blades: a small heart between long hooks, never quite the same on both sides.
    fn essaim(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let l = self.l;
        let small = !self.capital();
        let uneven = r.range(0.62, 0.95);
        let short = r.pick(&[-1.0, 1.0]);
        let hooks = if k >= 4 { 3 } else { 2 };
        let shapes: Vec<[f32; 5]> = (0..hooks).map(|i| [r.range(1.5, 2.2) * (1.0 - 0.22 * i as f32), r.range(0.0, 0.14) + 0.3 * i as f32, r.range(0.62, 0.72) + 0.09 * i as f32, r.range(0.8, 1.3), r.range(0.1, 0.15)]).collect();
        for (i, h) in shapes.iter().enumerate().rev() {
            for m in [-1.0, 1.0] {
                let s = if m == short { uneven } else { 1.0 };
                let [span, tip, root, bow, thick] = *h;
                let (x1, y0) = (b * span * (0.6 + 0.4 * s), self.y(root));
                let y1 = y0 + (self.y(tip) - y0) * s;
                // From the root, out, then ahead to a point.
                let curve = |t: f32| -> P {
                    let c = [x1 * 1.18, y0 + l * 0.06 * bow];
                    let q = |a: f32, b: f32, c: f32| (1.0 - t).powi(2) * a + 2.0 * t * (1.0 - t) * b + t * t * c;
                    [q(b * 0.2, c[0], x1 * 0.82), q(y0, c[1], y1)]
                };
                let n = 18;
                let side = |sign: f32| -> Vec<P> {
                    (0..=n)
                        .map(|j| {
                            let t = j as f32 / n as f32;
                            let (a, c) = (curve((t - 0.01).max(0.0)), curve((t + 0.01).min(1.0)));
                            let len = (c[0] - a[0]).hypot(c[1] - a[1]).max(1e-4);
                            let w = l * thick * (1.0 - t).powf(0.75) * (0.75 + 0.5 * (t * 3.1).sin().max(0.0)) * if j % 6 == 5 && sign > 0.0 { 1.3 } else { 1.0 };
                            let q = curve(t);
                            [m * (q[0] + (c[1] - a[1]) / len * w * sign), q[1] - (c[0] - a[0]) / len * w * sign]
                        })
                        .collect()
                };
                let mut v = side(-1.0);
                v.extend(side(1.0).into_iter().rev());
                self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (0.0, b * (0.4 + 0.1 * (i == 0) as i32 as f32)), Profile::Facet(l * thick * 0.75, 0.96, b), Mat::Dark);
                let mut own = Rng::new(self.seed() + i as u64, "blade");
                self.cut(v, self.u * 1.5, if i == 0 { Mat::Hull } else { Mat::Trim }, false, 0, &mut own);
                if small && i == 0 {
                    let q = curve(0.72);
                    self.gun(m * (q[0] - l * 0.03), q[1], b * 0.06, l * 0.1);
                }
            }
        }
        let n = if k == 0 { 2 } else { 3 };
        for i in 0..n {
            let x = (i as f32 - (n - 1) as f32 * 0.5) * b * 0.42;
            self.nozzle(x, self.y(0.93 - 0.02 * (x / b).abs()), b * 0.2, b * 0.28);
        }
        let a = r.range(0.4, 0.56);
        let v = self.half(&[(0.0, 0.2), (0.09, 0.25), (0.2, 0.42), (a, 0.56), (a * 0.7, 0.62), (a * 1.25, 0.76), (a * 0.9, 0.9), (0.3, 0.93), (0.0, 0.93)]);
        self.hull(&v, (0.0, b * 0.66), 1.1, Mat::Upper, r);
        // Light leaks between the ribs.
        for i in 0..5 {
            let y = self.y(0.6 + 0.06 * i as f32);
            let w = b * a * (0.62 - 0.05 * i as f32);
            for m in [-1.0, 1.0] {
                self.put(Shape::Box(w * 0.3, l * 0.0028, 0.0), [m * w * 0.6, y], m * -0.5, (0.0, -b * 0.03), Profile::Bevel(b * 0.01), Mat::Glow, Op::Raise);
                self.put(Shape::Box(w * 0.42, l * 0.012, 0.0), [m * w * 0.6, y + l * 0.028], m * -0.5, (0.0, b * 0.07), Profile::Bevel(b * 0.03), Mat::Trim, Op::Raise);
            }
        }
        if small {
            let w = b * 0.15;
            self.canopy(0.0, self.y(0.42), w, w * 2.6, w * 0.8);
        } else {
            self.tower(0.0, self.y(0.5), b * 0.2, 2, r);
        }
    }

    /// Working ships: a rounded cabin, a spine, long tubular engines.
    fn consortium(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        let l = self.l;
        let small = !self.capital();
        let hold = self.d.spec.class == Class::Freighter;
        let head = if hold { 0.17 } else { r.range(0.22, 0.29) };
        let out = b * if hold { 1.15 } else { r.range(1.12, 1.3) };
        let (pw, pl) = (b * r.range(0.24, 0.3), l * if hold { 0.2 } else { r.range(0.34, 0.46) });
        let py = self.y(if hold { 0.84 } else { r.range(0.62, 0.7) });
        let stacked = k >= 4;
        for m in [-1.0, 1.0] {
            if small && !hold {
                self.wing(m, (out, py - l * 0.1, py + l * 0.2), (out + b * 0.95, py + l * 0.1, py + l * 0.23), b * 0.2, Mat::Hull, self.seed());
            }
            for dy in [-0.4, 0.3] {
                self.add(Shape::Box(out * 0.5, b * 0.09, b * 0.03), [m * out * 0.5, py + dy * pl], (0.0, b * 0.32), Profile::Bevel(b * 0.04), Mat::Trim);
            }
            let mut twin = Rng::new(self.seed(), "pod");
            self.nacelle(m * out, py, pw, pl, (0.0, b * 0.52), Mat::Upper, &mut twin);
            if stacked {
                let mut twin = Rng::new(self.seed(), "pod2");
                self.nacelle(m * (out + pw * 1.7), py + pl * 0.35, pw * 0.72, pl * 0.62, (0.0, b * 0.36), Mat::Hull, &mut twin);
            }
        }
        for m in [-0.28, 0.28] {
            self.nozzle(m * b, self.y(0.94), b * 0.2, b * 0.28);
        }
        if hold {
            self.holds(head, 0.72, r);
        } else {
            let v = self.half(&[(0.0, head), (0.68, head), (0.72, 0.36), (0.9, 0.41), (0.94, 0.5), (0.94, 0.66), (0.66, 0.71), (0.66, 0.78), (0.78, 0.81), (0.7, 0.93), (0.0, 0.93)]);
            self.hull(&v, (0.0, b * 0.5), 1.0, Mat::Hull, r);
        }
        if hold {
            let v = self.half(&[(0.0, 0.73), (0.62, 0.73), (0.74, 0.77), (0.7, 0.92), (0.0, 0.93)]);
            self.hull(&v, (0.0, b * 0.56), 1.0, Mat::Hull, r);
        }
        // The head: a broad blunt cabin with cut corners, a brow over it.
        let jaw = r.range(0.62, 0.84);
        let chin = r.range(0.24, 0.42);
        let v = self.half(&[(0.0, 0.0), (jaw * 0.66, 0.0), (jaw, 0.045), (jaw, head * 0.6), (jaw * 0.9, head * 0.72), (jaw * 0.9, head), (0.62, head * 1.16), (0.0, head * 1.16)]);
        let brow = self.half(&[(0.0, head * 0.52), (chin, head * 0.5), (jaw * 0.66, head * 0.66), (jaw * 0.5, head * 1.3), (0.0, head * 1.45)]);
        self.hull(&v, (0.0, b * 0.62), 1.0, Mat::Upper, r);
        self.hull(&brow, (b * 0.3, b * 0.76), 0.8, Mat::Hull, r);
        let w = b * if small { 0.27 } else { 0.18 };
        if small {
            let w = w * if hold { 0.8 } else { 1.0 };
            self.canopy(0.0, self.y(head * 0.34), w, w * r.range(1.2, 1.5), w * 0.8);
        } else {
            self.on(Shape::Box(b * 0.3, l * 0.008, b * 0.01), [0.0, self.y(0.045)], b * 0.02, b * 0.01, Mat::Glass);
            self.tower(0.0, self.y(head * 0.75), w, 2, r);
        }
        if small && !hold {
            for m in [-1.0, 1.0] {
                self.gun(m * b * 0.5, self.y(head), b * 0.07, l * 0.12);
            }
        }
        // Rings of the drive on the spine.
        if !hold {
            for i in 0..3 {
                let y = self.y(0.5 + 0.035 * i as f32);
                self.add(Shape::Box(b * 0.5, b * 0.05, b * 0.02), [0.0, y], (b * 0.2, b * 0.66), Profile::Bevel(b * 0.04), Mat::Heat);
            }
            self.taken.push([0.0, self.y(0.535), b * 0.45]);
        }
    }

    /// A long rack of cargo between two places along the ship.
    fn holds(&mut self, t0: f32, t1: f32, r: &mut Rng) {
        let b = self.b;
        let (y0, y1) = (self.y(t0), self.y(t1));
        let bays = r.int(5, 8);
        let step = (y1 - y0) / bays as f32;
        // The beam, with its pipes.
        self.add(Shape::Box(b * 0.16, (y1 - y0) * 0.5 + b * 0.3, 0.0), [0.0, (y0 + y1) * 0.5], (0.0, b * 0.5), Profile::Bevel(b * 0.05), Mat::Dark);
        let kind = r.int(0, 2);
        let wide = r.range(0.82, 1.0) * b;
        for i in 0..bays {
            let yc = y0 + step * (i as f32 + 0.5);
            let h = step * 0.43;
            self.add(Shape::Box(wide * 1.03, step * 0.035, 0.0), [0.0, yc - step * 0.5], (0.0, b * 0.56), Profile::Bevel(b * 0.02), Mat::Trim);
            for m in [-1.0, 1.0] {
                if kind == 0 {
                    // Tanks under a cage.
                    let a = (wide - b * 0.18) * 0.5;
                    self.add(Shape::Box(a * 0.94, h, a * 0.5), [m * (b * 0.18 + a), yc], (0.0, b * 0.5), Profile::Round(a * 0.94), Mat::CargoC);
                    for q in [-0.5, 0.0, 0.5] {
                        self.add(Shape::Box(a * 0.97, b * 0.012, 0.0), [m * (b * 0.18 + a), yc + q * h], (0.0, b * 0.52), Profile::Round(a * 0.97), Mat::Trim);
                    }
                    self.d.cargo += 4;
                } else {
                    let cols = if kind == 1 { 2 } else { 3 };
                    let a = (wide - b * 0.18) / cols as f32 * 0.5;
                    for c in 0..cols {
                        for q in 0..2 {
                            if r.chance(0.08) {
                                continue;
                            }
                            let x = m * (b * 0.18 + a * (c as f32 * 2.0 + 1.0));
                            let y = yc + (q as f32 - 0.5) * h;
                            let z = b * r.pick(&[0.36, 0.42, 0.42, 0.48]);
                            let mat = r.pick(&[Mat::CargoA, Mat::CargoB, Mat::CargoB, Mat::CargoC, Mat::CargoC, Mat::Hull]);
                            self.add(Shape::Box(a * 0.93, h * 0.47, a * 0.06), [x, y], (0.0, z), Profile::Bevel(b * 0.012), mat);
                            self.on(Shape::Box(a * 0.8, h * 0.03, 0.0), [x, y - h * 0.3], b * 0.008, b * 0.004, Mat::Trim);
                            self.on(Shape::Box(a * 0.8, h * 0.03, 0.0), [x, y + h * 0.3], b * 0.008, b * 0.004, Mat::Trim);
                            self.d.cargo += 2;
                        }
                    }
                }
            }
        }
        let mut y = y0;
        while y < y1 {
            self.taken.push([0.0, y, b * 1.1]);
            y += b * 0.5;
        }
    }

    /// Cargo carried by the other armies: their own head and engines around the racks.
    fn freighter(&mut self, p: &Plan, r: &mut Rng) {
        let b = self.b;
        if self.d.spec.army == Army::Consortium {
            return self.consortium(p, r);
        }
        let (pw, pl) = (b * r.range(0.26, 0.34), self.l * r.range(0.17, 0.22));
        let py = self.y(0.83);
        for m in [-1.0, 1.0] {
            self.add(Shape::Box(b * 0.62, b * 0.12, b * 0.03), [m * b * 0.6, py], (0.0, b * 0.34), Profile::Bevel(b * 0.05), Mat::Trim);
            let mut twin = Rng::new(self.seed(), "pod");
            self.nacelle(m * b * 1.14, py, pw, pl, (0.0, b * 0.5), Mat::Hull, &mut twin);
            self.nozzle(m * b * 0.34, self.y(0.94), b * 0.24, b * 0.3);
        }
        self.holds(0.24, 0.72, r);
        let tail = self.half(&[(0.0, 0.73), (0.6, 0.73), (0.82, 0.78), (0.72, 0.9), (0.5, 0.93), (0.0, 0.93)]);
        self.hull(&tail, (0.0, b * 0.58), 1.0, Mat::Hull, r);
        let head: &[(f32, f32)] = match self.d.spec.army {
            Army::Empire => &[(0.0, 0.0), (0.05, 0.0), (0.66, 0.2), (0.6, 0.24), (0.0, 0.24)],
            Army::Forges => &[(0.0, 0.05), (0.3, 0.05), (0.34, 0.0), (0.6, 0.0), (0.7, 0.06), (0.7, 0.22), (0.4, 0.25), (0.0, 0.25)],
            Army::Essaim => &[(0.0, 0.06), (0.16, 0.05), (0.5, 0.0), (0.66, 0.12), (0.5, 0.25), (0.0, 0.25)],
            _ => &[(0.0, 0.0), (0.1, 0.0), (0.4, 0.1), (0.95, 0.19), (0.9, 0.215), (0.44, 0.22), (0.4, 0.25), (0.0, 0.25)],
        };
        let head = self.half(head);
        self.hull(&if self.sleek { smooth(&head, 4) } else { head }, (0.0, b * 0.64), 1.0, Mat::Upper, r);
        let w = b * 0.17;
        self.canopy(0.0, self.y(0.12), w, w * 1.8, w * 0.7);
    }

    /// Flat, dark and quiet: no gun shows, engines breathe from slots.
    fn stealth(&mut self, r: &mut Rng) {
        let (b, l) = (self.b, self.l);
        let army = self.d.spec.army;
        let span = b * r.range(3.0, 4.2);
        let y = |t: f32| (t * 2.0 - 1.0) * l;
        let (t0, t1) = (r.range(0.6, 0.72), r.range(0.68, 0.8));
        let fork = r.chance(0.5);
        let half: Vec<P> = match army {
            Army::Essaim => vec![[0.0, y(0.24)], [b * 0.3, y(0.2)], [b * 0.6, y(0.4)], [span * 0.55, y(0.5)], [span * 0.8, y(0.12)], [span * 0.86, y(0.1)], [span * 0.84, y(0.56)], [span * 0.5, y(0.8)], [b * 0.6, y(0.72)], [0.0, y(0.94)]],
            Army::Forges => vec![[0.0, y(0.1)], [b * 0.55, y(0.1)], [b * 0.9, y(0.3)], [span * 0.8, y(0.52)], [span * 0.8, y(0.8)], [b * 1.1, y(0.74)], [b * 0.9, y(0.92)], [0.0, y(0.92)]],
            Army::Empire => vec![[0.0, y(0.0)], [b * 0.05, y(0.0)], [span * 0.72, y(0.86)], [span * 0.6, y(0.92)], [b * 0.8, y(0.8)], [0.0, y(0.9)]],
            _ => vec![[0.0, y(0.0)], [b * 0.12, y(0.02)], [b * 0.52, y(0.24)], [b * 0.8, y(0.4)], [span, y(t0)], [span, y(t1)], [span * 0.55, y(if fork { 0.74 } else { 0.86 })], [b * 0.7, y(0.9)], [b * 0.4, y(if fork { 0.98 } else { 0.86 })], [0.0, y(0.92)]],
        };
        let whole = both(&half);
        self.add(Shape::Poly(whole.clone(), 0.0), [0.0, 0.0], (0.0, b * 0.3), Profile::Facet(b * 0.1, 0.35, b * 0.9), Mat::Dark);
        self.sleek = true;
        self.cut(clip(&whole, [1.0, 0.0], 0.0), self.u * 1.6, Mat::Hull, true, 0, r);
        self.sleek = army == Army::Sylve;
        // The body rising out of the wing.
        let body: Vec<P> = [(0.0, 0.05), (0.1, 0.08), (0.36, 0.3), (0.5, 0.55), (0.4, 0.8), (0.0, 0.86)].iter().map(|q| [q.0 * b, y(if army == Army::Essaim { 0.2 + q.1 * 0.8 } else if army == Army::Forges { 0.1 + q.1 * 0.9 } else { q.1 })]).collect();
        self.add(Shape::Poly(both(&body), 0.0), [0.0, 0.0], (b * 0.1, b * 0.62), Profile::Facet(b * 0.22, 0.6, b * 0.3), Mat::Dark);
        self.sleek = true;
        self.cut(clip(&both(&body), [1.0, 0.0], 0.0), self.u * 1.3, Mat::Upper, true, 0, r);
        self.sleek = army == Army::Sylve;
        let w = b * 0.2;
        self.canopy(0.0, y(0.33), w, w * 2.3, w * 0.7);
        for m in [-1.0, 1.0] {
            // Intake, exhaust slot, bay doors.
            let x = m * b * 0.68;
            self.on(Shape::Poly(vec![[x - b * 0.2, y(0.52)], [x + b * 0.2, y(0.54)], [x + b * 0.14, y(0.6)], [x - b * 0.14, y(0.6)]], 0.0), [0.0, 0.0], -b * 0.12, b * 0.03, Mat::Gun);
            self.on(Shape::Box(b * 0.24, l * 0.035, b * 0.05), [m * b * 0.6, y(0.78)], -b * 0.1, b * 0.04, Mat::Heat);
            self.on(Shape::Box(b * 0.2, l * 0.006, 0.0), [m * b * 0.6, y(0.768)], 0.01, 0.01, Mat::Glow);
            self.on(Shape::Box(b * 0.13, l * 0.12, b * 0.04), [m * b * 0.2, y(0.62)], -b * 0.02, b * 0.02, Mat::Trim);
            self.taken.push([m * b * 0.6, y(0.7), b * 0.4]);
        }
        self.d.cells += 8;
        self.d.guns += 2;
    }

    /// Decks to land on, over a hull of the army.
    fn decks(&mut self, r: &mut Rng) {
        let (b, l) = (self.b, self.l);
        let u = self.u;
        match self.d.spec.army {
            Army::Empire => {
                // Bays on both sides of the city.
                for m in [-1.0, 1.0] {
                    for (x, t, a, h) in [(0.62, 0.66, 0.13, 0.1), (0.98, 0.79, 0.13, 0.08)] {
                        self.bay(m * x * b, self.y(t), a * b, l * h, b * 0.12, 3);
                    }
                }
                self.bay(0.0, self.y(0.34), b * 0.12, l * 0.1, b * 0.12, 3);
            }
            _ => {
                // A deck held out on each side, or on one, tied to the hull.
                let one = r.chance(0.3);
                let lead = r.pick(&[-1.0, 1.0]);
                for m in [-1.0, 1.0] {
                    let long = if one && m != lead { 0.42 } else { 0.66 };
                    let t = 0.5;
                    let (a, h) = (b * 0.36, l * long);
                    let x = m * b * 1.42;
                    let y = self.y(t);
                    for q in [-0.6, -0.1, 0.45] {
                        self.add(Shape::Box(b * 0.5, b * 0.12, b * 0.03), [m * b * 0.95, y + q * h], (0.0, b * 0.3), Profile::Bevel(b * 0.05), Mat::Trim);
                    }
                    let v: Vec<P> = [[-0.8, -1.0], [0.6, -1.0], [1.0, -0.9], [1.0, 0.92], [0.7, 1.0], [-1.0, 1.0], [-1.0, -0.94]].iter().map(|q| [x + m * q[0] * a, y + q[1] * h]).collect();
                    self.add(Shape::Poly(v.clone(), 0.0), [0.0, 0.0], (0.0, b * 0.42), Profile::Facet(b * 0.05, 0.8, b * 0.1), Mat::Dark);
                    self.cut(v, u * 1.2, Mat::Hull, false, 0, r);
                    self.on(Shape::Box(a * 0.72, h * 0.93, a * 0.1), [x, y], -u * 0.3, u * 0.05, Mat::Trim);
                    // Pads, their rings and lights, craft on some.
                    let n = (h / (a * 0.85)) as i32;
                    for i in 0..n {
                        let v = y + h * 0.9 * ((i as f32 + 0.5) / n as f32 * 2.0 - 1.0);
                        let s = a * 0.56;
                        self.paint(Shape::Circle(s), [x, v], 0.0, Mat::Mark);
                        self.paint(Shape::Circle(s * 0.94), [x, v], 0.0, Mat::Trim);
                        for q in 0..8 {
                            let c = turn([0.0, s * 1.12], q as f32 * std::f32::consts::FRAC_PI_4 + 0.39);
                            self.on(Shape::Circle(a * 0.02), [x + c[0], v + c[1]], 0.01, 0.01, Mat::Lamp);
                        }
                        let z = self.z([x, v]);
                        if r.chance(0.68) {
                            self.craft(x, v, z, s * 0.78, r.pick(&[0.0, 0.0, 0.3, -0.3]) * m);
                        } else {
                            self.number(x, v, s * 0.8, i as u32 + 1, 0.0, Mat::Mark);
                        }
                        self.taken.push([x, v, a]);
                    }
                }
            }
        }
        self.d.craft += r.int(40, 120) as u32;
    }

    /// Turrets, tubes, jets and all the small things, once the ship has its shape.
    fn outfit(&mut self, p: &Plan, r: &mut Rng) {
        let (b, k) = (self.b, p.rank);
        // Painted areas and numbers.
        for _ in 0..r.int(1, 2 + k / 2) {
            let (y, h) = (self.y(r.range(0.2, 0.85)), self.u * r.range(0.12, 0.5));
            let (x, w) = (b * r.range(0.0, 0.7), b * r.range(0.1, 0.3));
            let q = r.range(-0.5, 0.5);
            for m in [-1.0, 1.0] {
                self.paint(Shape::Poly(vec![[m * x, y - h], [m * (x + w), y - h + w * q], [m * (x + w), y + h + w * q], [m * x, y + h]], 0.0), [0.0, 0.0], 0.0, Mat::Accent);
            }
        }
        let n = (self.d.spec.seed % 89 + 7) % 100;
        let t = r.range(0.42, 0.6);
        let s = b * [0.2, 0.17, 0.14, 0.12, 0.11, 0.1, 0.09][k as usize];
        for m in [-1.0, 1.0] {
            self.number(m * b * 0.36, self.y(t), s, n, 0.0, Mat::Mark);
            self.taken.push([m * b * 0.36, self.y(t), s * 0.7]);
        }
        let size = b * [0.0, 0.17, 0.14, 0.12, 0.1, 0.088, 0.075][k as usize];
        let mut left = p.turrets;
        let spread = if self.d.spec.army == Army::Empire && self.capital() { 1.25 } else { 0.9 };
        for _ in 0..400 {
            if left <= 0 {
                break;
            }
            let t = r.range(0.14, 0.9);
            let x = if left % 2 == 1 && r.chance(0.5) { 0.0 } else { r.range(0.24, spread) * b };
            let s = size * if left > p.turrets * 2 / 3 { 1.3 } else { 0.85 };
            let y = self.y(t);
            // On something flat, with room to turn.
            let z = self.z([x, y]);
            let flat = [[s, 0.0], [-s, 0.0], [0.0, s], [0.0, -s]].iter().all(|q| [1.0, -1.0].iter().all(|m| (self.z([(x + q[0]) * m, y + q[1]]) - z).abs() < s * 0.75));
            if z < 0.0 || !flat || !self.free([x, y], s * 1.3) || !self.free([-x, y], s * 1.3) || (x > 0.0 && x < s * 1.4) {
                continue;
            }
            let rest = if t > 0.6 { std::f32::consts::PI } else { 0.0 };
            for m in if x == 0.0 { vec![1.0] } else { vec![1.0, -1.0] } {
                self.turret(m * x, y, s, m * rest);
                left -= 1;
            }
        }
        if k >= 1 {
            for _ in 0..k * 2 {
                let (x, y) = (r.range(0.15, 0.7) * b, self.y(r.range(0.2, 0.85)));
                let (nx, ny, s) = (r.int(1, 2), r.int(3, 5), self.u * r.range(0.16, 0.22));
                for m in [-1.0, 1.0] {
                    self.tubes(m * x, y, nx, ny, s);
                }
            }
        }
        for t in [0.12, 0.3, 0.55, 0.8] {
            let y = self.y(t + r.range(-0.03, 0.03));
            // As far out as the hull goes there.
            let x = (1..=14).rev().map(|i| i as f32 * 0.1 * b).find(|x| self.z([*x + self.u * 0.3, y]) > 0.0);
            if let Some(x) = x.filter(|x| *x > self.u) {
                for m in [-1.0, 1.0] {
                    self.jets(m * (x - self.u * 0.12), y, self.u * 0.3);
                }
            }
        }
        let amount = [44, 110, 240, 380, 520, 680, 900][k as usize];
        let quiet = if self.sleek || self.d.spec.class == Class::Stealth { 5 } else { 1 };
        self.fittings(amount / quiet, (0.05, 0.93), if spread > 1.0 { 1.3 } else { 1.0 }, r);
    }
}

fn name(army: Army, r: &mut Rng) -> String {
    let (a, b): (&[&str], &[&str]) = match army {
        Army::Union => (&["UTS"], &["Résolution", "Marianne", "Valmy", "Horizon", "Surcouf", "Aurore", "Vigilante", "Lafayette", "Constance", "Armorique", "Tempête", "Suffren"]),
        Army::Empire => (&["ISV"], &["Impérator", "Dominion", "Implacable", "Couronne", "Édit Pourpre", "Inquisiteur", "Régalia", "Souverain", "Vindicte", "Ordre Éternel", "Diadème", "Lion Noir"]),
        Army::Forges => (&["Kra-", "Gor-", "Drox-", "Hark-", "Um-"], &["Brise-Fer", "Marteau", "Enclume", "Mâchefer", "Grondeur", "Fournaise", "Scorie", "Poing", "Broyeur"]),
        Army::Sylve => (&["Ael", "Lys", "Syl", "Nae", "Eri", "Ith"], &["andra", "ariel", "enwë", "oriane", "imé", "alune", "ithil", "ésia"]),
        Army::Essaim => (&["Xa", "Zha", "Vr", "Nyx", "Skr", "Qe"], &["'thul", "'rax", "'ikka", "ooth", "'zerai", "'mor", "ychae"]),
        Army::Consortium => (&["HCL", "HCX", "HMV"], &["Dividende", "Marge Nette", "Long-Courrier", "Actif Stable", "Atlas", "Mercure", "Plus-Value", "Contrat 88", "Fret Express"]),
    };
    let sep = if matches!(army, Army::Union | Army::Empire | Army::Consortium) { " " } else { "" };
    format!("{}{sep}{}", r.pick(a), r.pick(b))
}

pub fn build(spec: Spec, pose: &Pose) -> Design {
    let seed = spec.seed as u64 ^ (spec.army as u64) << 40 ^ (spec.class as u64) << 48;
    let stream = |n: &str| Rng::new(seed, n);
    let p = plan(spec.class);
    let mut r = stream("size");
    let length = p.length * r.range(0.88, 1.14);
    let b = length / (p.slim * r.range(0.9, 1.12)) * 0.5;
    let (mats, glow) = palette(spec, &mut stream("paint"));
    let crew = match spec.class {
        Class::Fighter => 1,
        Class::Stealth => 2,
        Class::Freighter => r.int(8, 24) as u32,
        _ => (length.powf(1.32) * 0.07 * r.range(0.8, 1.25)) as u32 + 2,
    };
    let d = Design {
        spec,
        name: name(spec.army, &mut stream("name")),
        parts: Vec::new(),
        plumes: Vec::new(),
        mats,
        glow,
        wear: pose.wear,
        length,
        beam: b,
        plate: b * p.plate,
        turrets: 0,
        guns: 0,
        cells: 0,
        craft: 0,
        crew,
        cargo: 0,
    };
    let mut y = Yard { d, l: length * 0.5, b, u: b * p.plate, pose: *pose, taken: Vec::new(), sleek: spec.army == Army::Sylve };
    let mut r = stream("shape");
    match spec.class {
        Class::Stealth => y.stealth(&mut r),
        Class::Freighter => y.freighter(&p, &mut r),
        _ => match spec.army {
            Army::Union => y.union(&p, &mut r),
            Army::Empire => y.empire(&p, &mut r),
            Army::Forges => y.forges(&p, &mut r),
            Army::Sylve => y.sylve(&p, &mut r),
            Army::Essaim => y.essaim(&p, &mut r),
            Army::Consortium => y.consortium(&p, &mut r),
        },
    }
    if spec.class == Class::Carrier {
        y.decks(&mut stream("decks"));
    }
    y.outfit(&p, &mut stream("outfit"));
    y.d
}
