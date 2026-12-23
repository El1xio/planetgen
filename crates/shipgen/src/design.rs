//! A ship from its army, class and seed: paint, size, chassis, then equipment.

use crate::fleet;
use crate::kit::*;
use crate::rng::Rng;
use crate::yard::{Livery, Yard};
use crate::{Army, Class, Spec};

fn rgb(h: u32) -> [f32; 3] {
    [(h >> 16 & 255) as f32 / 255.0, (h >> 8 & 255) as f32 / 255.0, (h & 255) as f32 / 255.0]
}

/// Materials in the order of `Mat`, and the colour of the engines.
fn palette(spec: Spec, r: &mut Rng) -> (Vec<Material>, [f32; 3]) {
    // Hull, upper plates, trim, marks, machinery; accents (one is drawn); engines.
    let (c, accents, glow): ([u32; 5], [u32; 3], u32) = match spec.army {
        Army::Union => ([0x73787b, 0x868a8c, 0x43484d, 0xbfc1be, 0x35383b], [0x4d6072, 0x74473a, 0x7d7455], 0x7db4ff),
        Army::Empire => ([0x4a4d52, 0x5a5d62, 0x2f3236, 0xb98d4c, 0x2a2c30], [0xa87a3c, 0x8c6a3e, 0x6e2f2c], 0xffb45e),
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
        bare(0x4a4c50, 0.34),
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

/// Length in metres, plates against an eighth of it, cockpit, turrets, small equipment.
fn plan(c: Class) -> (f32, f32, f32, f32, i32) {
    match c {
        Class::Fighter => (18.0, 0.42, 1.0, 0.0, 14),
        Class::Stealth => (34.0, 0.62, 1.0, 0.0, 4),
        Class::Corvette => (48.0, 0.33, 0.82, 1.0, 36),
        Class::Frigate => (120.0, 0.24, 0.5, 0.72, 80),
        Class::Freighter => (210.0, 0.24, 0.8, 0.8, 50),
        Class::Destroyer => (235.0, 0.22, 0.0, 1.0, 100),
        Class::Cruiser => (380.0, 0.18, 0.0, 0.84, 150),
        Class::Battleship => (580.0, 0.155, 0.0, 0.72, 210),
        Class::Carrier => (690.0, 0.15, 0.0, 0.72, 190),
        Class::Dreadnought => (1050.0, 0.125, 0.0, 0.6, 300),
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
    let (size, plate, cabin, arms, amount) = plan(spec.class);
    let mut r = stream("size");
    let length = size * r.range(0.88, 1.14);
    let b = length / 8.0;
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
        plate: b * plate,
        turrets: 0,
        guns: 0,
        cells: 0,
        craft: 0,
        crew,
        cargo: 0,
    };
    let mut r = stream("shape");
    let swell = if spec.class.capital() { 0.05 } else { 0.08 };
    let mut y = Yard {
        d,
        b,
        u: b * plate,
        pose: *pose,
        livery: r.pick(&[Livery::Plain, Livery::Lines, Livery::Nose, Livery::Edges, Livery::Band]),
        taken: Vec::new(),
        sleek: spec.army == Army::Sylve || spec.class == Class::Stealth,
        cap: f32::MAX,
        bend: [r.range(0.88, 1.16), r.range(-swell, swell), r.range(0.0, 6.28), r.range(-0.22, 0.22)],
        cabin,
        arms,
        count: 0,
    };
    // In a fleet, each class has a chassis of its own.
    let turn = |k: u32| (k.wrapping_add(spec.seed) % fleet::KINDS as u32) as usize;
    match spec.class {
        Class::Fighter => fleet::small(&mut y, spec.army, turn(0), &mut r),
        Class::Corvette => fleet::small(&mut y, spec.army, turn(1), &mut r),
        Class::Frigate => fleet::small(&mut y, spec.army, turn(2), &mut r),
        Class::Destroyer => fleet::large(&mut y, spec.army, turn(0), &mut r),
        Class::Cruiser => fleet::large(&mut y, spec.army, turn(1), &mut r),
        Class::Battleship => fleet::large(&mut y, spec.army, turn(2), &mut r),
        Class::Dreadnought => fleet::large(&mut y, spec.army, turn(3), &mut r),
        Class::Carrier => fleet::carrier(&mut y, spec.army),
        Class::Freighter => fleet::freighter(&mut y, spec.army, &mut r),
        Class::Stealth => fleet::stealth(&mut y, spec.army),
    }
    y.tie();
    y.outfit(amount, &mut stream("outfit"));
    if spec.class == Class::Carrier {
        y.d.craft += r.int(40, 120) as u32;
    }
    y.d
}

impl Yard {
    /// What comes last: jets, the number, small turrets, small equipment.
    fn outfit(&mut self, amount: i32, r: &mut Rng) {
        let (b, u) = (self.b, self.u);
        let stealth = self.d.spec.class == Class::Stealth;
        let place = |s: &Yard, x: f32, y: f32, m: f32| {
            let z = s.z([x, y]);
            let flat = [[m, 0.0], [-m, 0.0], [0.0, m], [0.0, -m]].iter().all(|q| (s.z([x + q[0], y + q[1]]) - z).abs() < m * 0.6);
            z >= 0.0 && flat && s.free([x, y], m)
        };
        // The number, on the first flat place there is.
        let size = (u * 0.62).max(b * 0.1);
        let n = (self.d.spec.seed % 89 + 7) % 100;
        if !stealth {
            for _ in 0..60 {
                let (x, y) = (r.range(0.25, 1.9) * b, r.range(-1.8, 2.4) * b);
                if place(self, x, y, size * 0.8) && place(self, -x, y, size * 0.8) {
                    for m in [-1.0, 1.0] {
                        self.number(m * x, y, size, n, 0.0, Mat::Mark);
                        self.taken.push([m * x, y, size * 0.8]);
                    }
                    break;
                }
            }
        }
        if self.d.spec.class.capital() {
            let s = u * 0.42;
            let mut left = if self.sleek { 3 } else { 4 + (0.4 / (u / b)) as i32 };
            for _ in 0..300 {
                if left == 0 {
                    break;
                }
                let (x, y) = (r.range(0.2, 2.2) * b, r.range(-3.4, 3.2) * b);
                if place(self, x, y, s * 1.4) && place(self, -x, y, s * 1.4) {
                    let rest = r.range(0.4, 1.4) + if y > b { 1.4 } else { 0.0 };
                    self.turret(x, y, s, rest);
                    self.turret(-x, y, s, -rest);
                    left -= 1;
                }
            }
        }
        if !stealth {
            for t in [-2.9, -1.3, 0.8, 2.6] {
                let y = (t + r.range(-0.2, 0.2)) * b;
                // As far out as the hull goes there.
                for m in [-1.0, 1.0] {
                    let x = (1..=30).rev().map(|i| i as f32 * 0.1 * b).find(|x| self.z([m * (*x + u * 0.3), y]) > 0.0);
                    if let Some(x) = x.filter(|x| *x > u) {
                        self.jets(m * (x - u * 0.14), y, u * 0.26);
                    }
                }
            }
        }
        self.fittings(if self.sleek { amount / 3 } else { amount }, (0.04, 0.94), 2.2, r);
    }
}
