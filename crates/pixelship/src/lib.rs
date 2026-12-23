//! pixelship: spaceships in pixel art, seen from above. A yard gives the manners (outline,
//! armour, colours), a class the size and the fittings, a seed the ship itself; a variant
//! redraws the same ship a little differently. All on the CPU, sharing nothing with the planets.

mod carriers;
mod carriers3;
mod carriers4;
mod colossus;
mod fighters;
mod hangars;
mod jets;
mod mask;
mod paint;
mod rng;
mod v1;
mod v2;
mod yards;

pub use paint::{Engine, Rgb};

/// Version of the drawing rules, part of every code: a code must always draw the same ship, so
/// changes to existing ships go under a new number, the old rules stay in a module of their
/// own. 1: fighters of 46 pixels. 2: fighters of 200 pixels, decks with depth and
/// light. 3: fighters drawn as aircraft, carriers with decks in a V.
/// 4: carriers built around their hangars, to the scale of the fighters; the rest as in 3.
/// 5: carriers of a kilometre and more, in six layouts; the rest as in 3.
pub const RULES: u8 = 5;

/// Pixels to a metre, for everything the last rules draw.
pub const SCALE: f32 = 10.0;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Yard {
    Cinabre,
    Egide,
    Orion,
    Orfroi,
    Halden,
    Seraphin,
    Ferraille,
}

impl Yard {
    pub const ALL: [Yard; 7] = [Yard::Cinabre, Yard::Egide, Yard::Orion, Yard::Orfroi, Yard::Halden, Yard::Seraphin, Yard::Ferraille];

    /// The yards still at work. The others only draw their ships of the first rules.
    pub const CURRENT: [Yard; 5] = [Yard::Cinabre, Yard::Egide, Yard::Orfroi, Yard::Halden, Yard::Ferraille];

    pub fn current(self) -> bool {
        Yard::CURRENT.contains(&self)
    }

    pub fn prefix(self) -> &'static str {
        ["CIN", "EGI", "ORI", "ORF", "HAL", "SER", "FER"][self as usize]
    }

    pub fn name(self) -> &'static str {
        ["Cinabre", "Égide", "Orion", "Orfroi", "Halden", "Séraphin", "Ferraille"][self as usize]
    }

    pub fn spirit(self) -> &'static str {
        [
            "Starsector, flotte rouge",
            "Star Citizen, Aegis",
            "Star Citizen, RSI",
            "Starsector, aiguilles à liserés",
            "Starsector, industriel lourd",
            "Starsector, haute technologie",
            "Starsector, pirates",
        ][self as usize]
    }

    pub fn about(self) -> &'static str {
        [
            "Dalles de blindage, proues jumelles, canon de quille, bandes blanches.",
            "Facettes sombres, lames avancées, tourelles partout.",
            "Coque claire et modulaire, nacelles sur bras, tête vitrée.",
            "Longues aiguilles d'acier, balanciers, liserés lumineux.",
            "Châssis porteur, réservoirs, canons démesurés.",
            "Courbes lisses, croissants, noyaux lumineux.",
            "Asymétrique, rapiécé, jamais deux fois la même tôle.",
        ][self as usize]
    }

    /// Names of the paint schemes.
    pub fn liveries(self) -> [&'static str; 4] {
        v1::yards::liveries(self)
    }

    /// Armour, its second tone, accent and flame of a paint scheme.
    pub fn colours(self, livery: u8) -> [Rgb; 4] {
        let p = v1::yards::palette(self, livery);
        [p.prime, p.second, p.accent, p.flame]
    }

    /// How many different layouts it has for a class; seeds go through them in turn.
    pub fn layouts(self, c: Class) -> u32 {
        if c.carrier() && self.current() { carriers::LAYOUTS.len() as u32 } else { v1::yards::layouts(self, c) }
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash, PartialOrd, Ord)]
pub enum Class {
    Chasseur,
    Bombardier,
    Corvette,
    Fregate,
    Destroyer,
    Croiseur,
    Cuirasse,
    PorteurLeger,
    Porteur,
}

impl Class {
    pub const ALL: [Class; 9] = [
        Class::Chasseur,
        Class::Bombardier,
        Class::Corvette,
        Class::Fregate,
        Class::Destroyer,
        Class::Croiseur,
        Class::Cuirasse,
        Class::PorteurLeger,
        Class::Porteur,
    ];

    pub fn prefix(self) -> &'static str {
        ["CHA", "BOM", "COR", "FRE", "DES", "CRO", "CUI", "PLE", "POR"][self as usize]
    }

    pub fn name(self) -> &'static str {
        ["Chasseur", "Bombardier", "Corvette", "Frégate", "Destroyer", "Croiseur", "Cuirassé", "Porteur léger", "Porteur"][self as usize]
    }

    /// Fighters carried, on the decks and in the hangars under them.
    pub fn capacity(self) -> Option<u32> {
        match self {
            Class::PorteurLeger => Some(300),
            Class::Porteur => Some(500),
            _ => None,
        }
    }

    pub fn carrier(self) -> bool {
        matches!(self, Class::PorteurLeger | Class::Porteur)
    }

    pub fn small(self) -> bool {
        matches!(self, Class::Chasseur | Class::Bombardier)
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub struct Spec {
    /// Version of the drawing rules.
    pub rules: u8,
    pub yard: Yard,
    pub class: Class,
    pub seed: u32,
    /// 0 is the ship itself, the others its close relatives.
    pub variant: u8,
    pub livery: u8,
}

impl Spec {
    pub fn new(yard: Yard, class: Class, seed: u32) -> Self {
        Spec { rules: if yard.current() { RULES } else { 1 }, yard, class, seed, variant: 0, livery: 0 }
    }

    /// `PIX5-CIN-CUI-0000B99A-00-0`: rules, yard, class, seed, variant, livery.
    pub fn code(&self) -> String {
        format!("PIX{}-{}-{}-{:08X}-{:02X}-{}", self.rules, self.yard.prefix(), self.class.prefix(), self.seed, self.variant, self.livery)
    }

    pub fn parse(s: &str) -> Result<Spec, String> {
        let up = s.trim().to_uppercase();
        let v: Vec<&str> = up.split('-').collect();
        let [rules, yard, class, seed, variant, livery] = v[..] else {
            return Err("un code ressemble à PIX5-CIN-CUI-0000B99A-00-0".into());
        };
        let version = ["PIX1", "PIX2", "PIX3", "PIX4", "PIX5"].iter().position(|r| *r == rules).ok_or(format!("version « {rules} » inconnue"))? as u8 + 1;
        let spec = Spec {
            rules: version,
            yard: Yard::ALL.into_iter().find(|y| y.prefix() == yard).ok_or(format!("chantier « {yard} » inconnu"))?,
            class: Class::ALL.into_iter().find(|c| c.prefix() == class).ok_or(format!("classe « {class} » inconnue"))?,
            seed: u32::from_str_radix(seed, 16).map_err(|_| format!("graine « {seed} » illisible"))?,
            variant: u8::from_str_radix(variant, 16).map_err(|_| format!("variante « {variant} » illisible"))?,
            livery: livery.parse().ok().filter(|l| *l < 4).ok_or(format!("livrée « {livery} » inconnue"))?,
        };
        if spec.rules > 1 && !spec.yard.current() {
            return Err(format!("le chantier {} n'existe qu'en PIX1", spec.yard.name()));
        }
        Ok(spec)
    }

    /// Which of its yard's layouts this ship follows.
    pub fn layout(&self) -> u32 {
        let n = if self.rules > 4 { self.yard.layouts(self.class) } else { v1::yards::layouts(self.yard, self.class) };
        (self.seed % 4096 + self.class as u32) % n
    }

    /// What its layout is called, for those that have a name.
    pub fn layout_name(&self) -> Option<&'static str> {
        (self.rules > 4 && self.class.carrier()).then(|| carriers::LAYOUTS[self.layout() as usize])
    }

    /// Length in pixels, before the spikes and the guns that stick out.
    pub fn length(&self) -> f32 {
        let l = if self.rules == 1 {
            [46.0, 64.0, 96.0, 140.0, 200.0, 290.0, 410.0, 290.0, 450.0]
        } else if self.rules == 2 {
            [200.0, 260.0, 330.0, 430.0, 580.0, 800.0, 1100.0, 950.0, 1400.0]
        } else if self.rules == 3 {
            [260.0, 330.0, 380.0, 480.0, 640.0, 860.0, 1160.0, 1250.0, 1620.0]
        } else if self.rules == 4 {
            [260.0, 330.0, 380.0, 480.0, 640.0, 860.0, 1160.0, 3600.0, 4700.0]
        } else {
            [260.0, 330.0, 380.0, 480.0, 640.0, 860.0, 1160.0, 13000.0, 19000.0]
        };
        l[self.class as usize]
    }

    pub fn draw(&self) -> Sprite {
        match self.rules {
            1 => v1::yards::draw(self, self.length()),
            2 => v2::yards::draw(self, self.length()),
            _ => yards::draw(self, self.length()),
        }
    }

    pub fn name(&self) -> String {
        v1::yards::name(self)
    }
}

/// A drawn ship, engines off: straight RGBA, nose up.
#[derive(Clone, Debug)]
pub struct Sprite {
    pub w: i32,
    pub h: i32,
    /// Column of the axis.
    pub axis: i32,
    pub rgba: Vec<u8>,
    pub engines: Vec<Engine>,
    pub flame: Rgb,
    /// Fighters to be seen on its decks.
    pub craft: u32,
}

impl Sprite {
    /// Light of the drives over a part of the sheet (corner, size): it adds up from every
    /// drive, then falls into a few steps.
    fn fire(&self, [x0, y0, w, h]: [i32; 4], thrust: f32, beat: u32) -> Vec<f32> {
        let mut sum = vec![0f32; (w * h) as usize];
        for e in &self.engines {
            // Both twins of a pair flicker together.
            let key = (e.y * 8.0) as i32 ^ ((e.x - self.axis as f32).abs() * 8.0) as i32;
            let len = e.w * (1.6 + 2.2 * thrust) * (0.86 + 0.28 * rng::hash(key, beat as i32, 5));
            let (ex, ey) = (e.x - x0 as f32, e.y - y0 as f32);
            let reach = (e.w * 1.5) as i32 + 2;
            for y in (ey as i32 - reach).max(0)..((ey + e.w * 4.5) as i32 + 2).min(h) {
                for x in (ex as i32 - reach).max(0)..(ex as i32 + reach + 1).min(w) {
                    let (dx, dy) = ((x as f32 - ex).abs(), y as f32 - ey);
                    let t = dy / len;
                    let mut v = 0.0;
                    if (0.0..=1.0).contains(&t) {
                        let half = e.w * 0.46 * (1.0 - t).powf(0.55);
                        if dx <= half {
                            v = (1.12 - 0.98 * t) * (1.0 - 0.6 * (dx / half.max(0.5)).powi(2));
                            if e.w > 9.0 {
                                // Shock diamonds down the core, streaks along the rim.
                                let core = (1.0 - dx / (half * 0.55).max(0.5)).max(0.0);
                                let beat = (t * 26.0 - (1.0 - core) * 2.2).cos().max(0.0);
                                let streak = rng::hash((dx * 0.7) as i32, key, 9) - 0.5;
                                v = v * 0.86 + 0.5 * core * beat * (1.0 - t).powi(2) + 0.16 * streak * (1.0 - t);
                            }
                        }
                    }
                    let q = dx.hypot(if dy > 0.0 { dy * 0.62 } else { dy * 1.3 }) / (e.w * 1.45);
                    v += 0.34 * thrust.sqrt() * (1.0 - q).max(0.0).powi(2);
                    let s = &mut sum[(y * w + x) as usize];
                    *s = s.max(v) + s.min(v) * 0.35;
                }
            }
        }
        sum
    }

    /// The flames alone, to lay over the ship halved `n` times: a small sheet, and where its
    /// corner goes. A sprite whose pixels were dropped still has its flames.
    pub fn flames(&self, thrust: f32, beat: u32, n: usize) -> Option<(Sprite, i32, i32)> {
        let k = (1 << n) as f32;
        let engines: Vec<Engine> = self.engines.iter().map(|e| Engine { x: e.x / k, y: e.y / k, w: e.w / k }).collect();
        let small = Sprite { w: 0, h: 0, axis: (self.axis as f32 / k) as i32, rgba: Vec::new(), engines, flame: self.flame, craft: 0 };
        let of = |f: fn(f32, f32) -> f32, g: fn(&Engine) -> f32| small.engines.iter().map(g).reduce(f);
        let big = of(f32::max, |e| e.w)?;
        let reach = (big * 1.5) as i32 + 3;
        let (x0, x1) = (of(f32::min, |e| e.x)? as i32 - reach, of(f32::max, |e| e.x)? as i32 + reach);
        let (y0, y1) = (of(f32::min, |e| e.y)? as i32 - reach, (of(f32::max, |e| e.y)? + big * 4.5) as i32 + 3);
        let (w, h) = (x1 - x0 + 1, y1 - y0 + 1);
        let sum = small.fire([x0, y0, w, h], thrust, beat);
        let mouth = of(f32::min, |e| e.y)? as i32;
        let mut out = Sprite::sheet(w, h, [0; 4]);
        for (i, v) in sum.iter().enumerate() {
            let v = (v * 16.0).round() / 16.0;
            if v <= 0.0 {
                continue;
            }
            let hot = ((v - 0.55) / 0.5).clamp(0.0, 1.0);
            let c = self.flame.map(|c| (c as f32 + (255.0 - c as f32) * hot) as u8);
            let (x, y) = (x0 + i as i32 % w, y0 + i as i32 / w);
            let (fx, fy) = (x << n, y << n);
            let ship = if self.rgba.is_empty() { y < mouth } else { fx >= 0 && fy >= 0 && fx < self.w && fy < self.h && self.rgba[(fy as usize * self.w as usize + fx as usize) * 4 + 3] == 255 };
            let a = v.min(1.0) * if ship { 0.5 } else { 1.0 };
            out.rgba[i * 4..i * 4 + 4].copy_from_slice(&[c[0], c[1], c[2], (a * 255.0) as u8]);
        }
        Some((out, x0, y0))
    }

    /// Size of the sheet that holds the ship and its flames, and the margin on each side.
    pub fn lit_size(&self) -> (i32, i32, i32) {
        let big = self.engines.iter().map(|e| e.w).fold(0.0, f32::max);
        let low = self.engines.iter().map(|e| e.y).fold(0.0, f32::max);
        let side = (big * 1.6) as i32 + 4;
        (self.w + 2 * side, self.h + ((low + big * 4.5) as i32 + 4 - self.h).max(0), side)
    }

    /// The same without its pixels: size, drives, crew.
    pub fn outline(&self) -> Sprite {
        Sprite { rgba: Vec::new(), engines: self.engines.clone(), ..*self }
    }

    /// The ship with its drives lit, on a larger sheet; also the offset of the ship on it.
    /// `thrust` 0 to 1, `beat` any number: another one gives another flicker.
    pub fn lit(&self, thrust: f32, beat: u32) -> (Sprite, i32, i32) {
        if thrust <= 0.0 || self.engines.is_empty() {
            return (self.clone(), 0, 0);
        }
        if self.w as i64 * self.h as i64 > 60_000_000 {
            // Too large for a sheet of light: the flames are laid over.
            let (w, h, side) = self.lit_size();
            let mut out = Sprite::sheet(w, h, [0; 4]);
            self.over(&mut out, side, 0);
            if let Some((f, x, y)) = self.flames(thrust, beat, 0) {
                f.over(&mut out, side + x, y);
            }
            (out.axis, out.engines, out.flame, out.craft) = (self.axis + side, self.engines.clone(), self.flame, self.craft);
            return (out, side, 0);
        }
        let big = self.engines.iter().map(|e| e.w).fold(0.0, f32::max);
        let low = self.engines.iter().map(|e| e.y).fold(0.0, f32::max);
        let side = (big * 1.6) as i32 + 4;
        let down = ((low + big * 4.5) as i32 + 4 - self.h).max(0);
        let (w, h) = (self.w + 2 * side, self.h + down);
        let mut rgba = vec![0u8; (w * h * 4) as usize];
        for y in 0..self.h {
            let (a, b) = ((y * self.w * 4) as usize, ((y * w + side) * 4) as usize);
            rgba[b..b + self.w as usize * 4].copy_from_slice(&self.rgba[a..a + self.w as usize * 4]);
        }
        let sum = self.fire([-side, 0, w, h], thrust, beat);
        let f = self.flame.map(|v| v as f32);
        for (i, v) in sum.iter().enumerate() {
            let v = (v * 16.0).round() / 16.0;
            if v <= 0.0 {
                continue;
            }
            let hot = ((v - 0.55) / 0.5).clamp(0.0, 1.0);
            let c = f.map(|c| c + (255.0 - c) * hot);
            let a = v.min(1.0);
            let q = &mut rgba[i * 4..i * 4 + 4];
            if q[3] == 255 {
                for j in 0..3 {
                    q[j] = (q[j] as f32 + c[j] * a * 0.75).min(255.0) as u8;
                }
            } else {
                q.copy_from_slice(&[c[0] as u8, c[1] as u8, c[2] as u8, (a * 255.0) as u8]);
            }
        }
        (Sprite { w, h, axis: self.axis + side, rgba, engines: self.engines.clone(), flame: self.flame, craft: self.craft }, side, 0)
    }

    /// Half the size, four pixels averaged into one.
    pub fn halved(&self) -> Sprite {
        let (w, h) = ((self.w + 1) / 2, (self.h + 1) / 2);
        let mut rgba = vec![0u8; w as usize * h as usize * 4];
        for y in 0..h {
            for x in 0..w {
                let mut sum = [0u32; 4];
                for (i, j) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
                    let (a, b) = (x * 2 + i, y * 2 + j);
                    if a < self.w && b < self.h {
                        let p = &self.rgba[(b as usize * self.w as usize + a as usize) * 4..][..4];
                        for k in 0..3 {
                            sum[k] += p[k] as u32 * p[3] as u32;
                        }
                        sum[3] += p[3] as u32;
                    }
                }
                if sum[3] > 0 {
                    let q = &mut rgba[(y as usize * w as usize + x as usize) * 4..][..4];
                    for k in 0..3 {
                        q[k] = (sum[k] / sum[3]) as u8;
                    }
                    q[3] = (sum[3] / 4) as u8;
                }
            }
        }
        Sprite { w, h, axis: self.axis / 2, rgba, engines: Vec::new(), flame: self.flame, craft: self.craft }
    }

    /// Every pixel as a square of `k`.
    pub fn enlarged(&self, k: i32) -> Sprite {
        if k == 1 {
            return self.clone();
        }
        let (w, h) = (self.w * k, self.h * k);
        let mut rgba = Vec::with_capacity((w * h * 4) as usize);
        for y in 0..h {
            for x in 0..w {
                let i = ((y / k * self.w + x / k) * 4) as usize;
                rgba.extend_from_slice(&self.rgba[i..i + 4]);
            }
        }
        Sprite { w, h, axis: self.axis * k, rgba, engines: Vec::new(), flame: self.flame, craft: self.craft }
    }

    /// Lays the sprite over another one.
    pub fn over(&self, sheet: &mut Sprite, x: i32, y: i32) {
        for j in 0..self.h {
            for i in 0..self.w {
                let (a, b) = (x + i, y + j);
                let s = &self.rgba[(j as usize * self.w as usize + i as usize) * 4..][..4];
                if s[3] == 0 || a < 0 || b < 0 || a >= sheet.w || b >= sheet.h {
                    continue;
                }
                let d = &mut sheet.rgba[(b as usize * sheet.w as usize + a as usize) * 4..][..4];
                let (sa, da) = (s[3] as f32 / 255.0, d[3] as f32 / 255.0);
                let oa = sa + da * (1.0 - sa);
                for k in 0..3 {
                    d[k] = ((s[k] as f32 * sa + d[k] as f32 * da * (1.0 - sa)) / oa) as u8;
                }
                d[3] = (oa * 255.0) as u8;
            }
        }
    }

    pub fn sheet(w: i32, h: i32, back: [u8; 4]) -> Sprite {
        Sprite { w, h, axis: w / 2, rgba: back.repeat(w as usize * h as usize), engines: Vec::new(), flame: [0; 3], craft: 0 }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_ship_draws_and_stays_the_same() {
        for yard in Yard::ALL {
            // The giants have a test of their own.
            for class in Class::ALL.into_iter().filter(|c| !c.carrier()) {
                for seed in 0..yard.layouts(class) {
                    let s = Spec { variant: (seed % 3) as u8, livery: (seed % 4) as u8, ..Spec::new(yard, class, seed) };
                    let a = s.draw();
                    assert!(a.h as f32 > s.length() * 0.7 && a.w > 12, "{} {}x{}", s.code(), a.w, a.h);
                    assert!(!a.engines.is_empty(), "{} n'a pas de moteur", s.code());
                    assert!(a.rgba == s.draw().rgba, "{} change", s.code());
                    assert_eq!(Spec::parse(&s.code()), Ok(s));
                }
            }
        }
    }

    #[test]
    fn carriers_are_kilometres_long() {
        // One of each layout, whatever the yard.
        for n in 0..6 {
            let class = if n % 2 == 0 { Class::PorteurLeger } else { Class::Porteur };
            let s = Spec::new(Yard::CURRENT[n as usize % 5], class, n);
            let d = s.draw();
            let least = if n % 2 == 0 { 1.1 } else { 1.7 };
            assert!(d.h as f32 / SCALE > least * 1000.0, "{} : {} m", s.code(), d.h as f32 / SCALE);
            assert!(d.craft >= 2 && !d.engines.is_empty(), "{}", s.code());
        }
    }

    #[test]
    fn only_the_scrapyard_is_lopsided() {
        for yard in Yard::CURRENT.into_iter().filter(|y| *y != Yard::Ferraille) {
            let s = Spec::new(yard, Class::Fregate, 1).draw();
            assert_eq!(s.w, 2 * s.axis + 1, "{yard:?}");
        }
    }

    #[test]
    fn bad_codes_are_refused() {
        for c in ["", "PIX9-CIN-CUI-0-0-0", "PIX1-XXX-CUI-0-0-0", "PIX1-CIN-CUI-ZZ-0-0", "PIX1-CIN-CUI-0-0-7", "PIX5-ORI-CHA-0-0-0"] {
            assert!(Spec::parse(c).is_err(), "{c}");
        }
    }
}
