//! pixelship: spaceships in pixel art, seen from above. A yard gives the manners (outline,
//! armour, colours), a class the size and the fittings, a seed the ship itself; a variant
//! redraws the same ship a little differently. All on the CPU, sharing nothing with the planets.

mod mask;
mod paint;
mod rng;
mod yards;

pub use paint::{Engine, Palette, Rgb};

/// Version of the drawing rules, part of every code: a code must always draw the same ship, so
/// changes to existing ships go under a new number.
pub const RULES: u32 = 1;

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
        yards::liveries(self)
    }

    pub fn palette(self, livery: u8) -> Palette {
        yards::palette(self, livery)
    }

    /// How many different layouts it has for a class; seeds go through them in turn.
    pub fn layouts(self, c: Class) -> u32 {
        yards::layouts(self, c)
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
        ["Chasseur", "Bombardier", "Corvette", "Frégate", "Destroyer", "Croiseur", "Cuirassé", "Porteur léger", "Porte-vaisseaux"][self as usize]
    }

    /// Length in pixels, before the spikes and the guns that stick out.
    pub fn length(self) -> f32 {
        [46.0, 64.0, 96.0, 140.0, 200.0, 290.0, 410.0, 290.0, 450.0][self as usize]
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
    pub yard: Yard,
    pub class: Class,
    pub seed: u32,
    /// 0 is the ship itself, the others its close relatives.
    pub variant: u8,
    pub livery: u8,
}

impl Spec {
    pub fn new(yard: Yard, class: Class, seed: u32) -> Self {
        Spec { yard, class, seed, variant: 0, livery: 0 }
    }

    /// `PIX1-CIN-CUI-0000B99A-00-0`: rules, yard, class, seed, variant, livery.
    pub fn code(&self) -> String {
        format!("PIX{RULES}-{}-{}-{:08X}-{:02X}-{}", self.yard.prefix(), self.class.prefix(), self.seed, self.variant, self.livery)
    }

    pub fn parse(s: &str) -> Result<Spec, String> {
        let up = s.trim().to_uppercase();
        let v: Vec<&str> = up.split('-').collect();
        let [rules, yard, class, seed, variant, livery] = v[..] else {
            return Err("un code ressemble à PIX1-CIN-CUI-0000B99A-00-0".into());
        };
        if rules != format!("PIX{RULES}") {
            return Err(format!("version « {rules} » inconnue"));
        }
        Ok(Spec {
            yard: Yard::ALL.into_iter().find(|y| y.prefix() == yard).ok_or(format!("chantier « {yard} » inconnu"))?,
            class: Class::ALL.into_iter().find(|c| c.prefix() == class).ok_or(format!("classe « {class} » inconnue"))?,
            seed: u32::from_str_radix(seed, 16).map_err(|_| format!("graine « {seed} » illisible"))?,
            variant: u8::from_str_radix(variant, 16).map_err(|_| format!("variante « {variant} » illisible"))?,
            livery: livery.parse().ok().filter(|l| *l < 4).ok_or(format!("livrée « {livery} » inconnue"))?,
        })
    }

    /// Which of its yard's layouts this ship follows.
    pub fn layout(&self) -> u32 {
        (self.seed % 4096 + self.class as u32) % self.yard.layouts(self.class)
    }

    pub fn draw(&self) -> Sprite {
        yards::draw(self, self.class.length())
    }

    pub fn name(&self) -> String {
        yards::name(self)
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
}

impl Sprite {
    /// The ship with its drives lit, on a larger sheet; also the offset of the ship on it.
    /// `thrust` 0 to 1, `beat` any number: another one gives another flicker.
    pub fn lit(&self, thrust: f32, beat: u32) -> (Sprite, i32, i32) {
        if thrust <= 0.0 || self.engines.is_empty() {
            return (self.clone(), 0, 0);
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
        // Light adds up from every drive, then falls into a few steps.
        let mut sum = vec![0f32; (w * h) as usize];
        for (i, e) in self.engines.iter().enumerate() {
            // Both twins of a pair flicker together.
            let key = (e.y * 8.0) as i32 ^ ((e.x - self.axis as f32).abs() * 8.0) as i32;
            let _ = i;
            let len = e.w * (1.6 + 2.2 * thrust) * (0.86 + 0.28 * rng::hash(key, beat as i32, 5));
            let (ex, ey) = (e.x + side as f32, e.y);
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
                        }
                    }
                    let q = dx.hypot(if dy > 0.0 { dy * 0.62 } else { dy * 1.3 }) / (e.w * 1.45);
                    v += 0.34 * thrust.sqrt() * (1.0 - q).max(0.0).powi(2);
                    let s = &mut sum[(y * w + x) as usize];
                    *s = s.max(v) + s.min(v) * 0.35;
                }
            }
        }
        let f = self.flame.map(|v| v as f32);
        for (i, v) in sum.iter().enumerate() {
            let v = (v * 12.0).round() / 12.0;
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
        (Sprite { w, h, axis: self.axis + side, rgba, engines: self.engines.clone(), flame: self.flame }, side, 0)
    }

    /// Every pixel as a square of `k`.
    pub fn enlarged(&self, k: i32) -> Sprite {
        let (w, h) = (self.w * k, self.h * k);
        let mut rgba = Vec::with_capacity((w * h * 4) as usize);
        for y in 0..h {
            for x in 0..w {
                let i = ((y / k * self.w + x / k) * 4) as usize;
                rgba.extend_from_slice(&self.rgba[i..i + 4]);
            }
        }
        Sprite { w, h, axis: self.axis * k, rgba, engines: Vec::new(), flame: self.flame }
    }

    /// Lays the sprite over another one.
    pub fn over(&self, sheet: &mut Sprite, x: i32, y: i32) {
        for j in 0..self.h {
            for i in 0..self.w {
                let (a, b) = (x + i, y + j);
                let s = &self.rgba[((j * self.w + i) * 4) as usize..][..4];
                if s[3] == 0 || a < 0 || b < 0 || a >= sheet.w || b >= sheet.h {
                    continue;
                }
                let d = &mut sheet.rgba[((b * sheet.w + a) * 4) as usize..][..4];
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
        Sprite { w, h, axis: w / 2, rgba: back.repeat((w * h) as usize), engines: Vec::new(), flame: [0; 3] }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_ship_draws_and_stays_the_same() {
        for yard in Yard::ALL {
            for class in Class::ALL {
                for seed in 0..yard.layouts(class) {
                    let s = Spec { variant: (seed % 3) as u8, livery: (seed % 4) as u8, ..Spec::new(yard, class, seed) };
                    let a = s.draw();
                    assert!(a.h as f32 > class.length() * 0.7 && a.w > 12, "{} {}x{}", s.code(), a.w, a.h);
                    assert!(!a.engines.is_empty(), "{} n'a pas de moteur", s.code());
                    assert!(a.rgba == s.draw().rgba, "{} change", s.code());
                    assert_eq!(Spec::parse(&s.code()), Ok(s));
                }
            }
        }
    }

    #[test]
    fn only_the_scrapyard_is_lopsided() {
        for yard in Yard::ALL.into_iter().filter(|y| *y != Yard::Ferraille) {
            let s = Spec::new(yard, Class::Fregate, 1).draw();
            assert_eq!(s.w, 2 * s.axis + 1, "{yard:?}");
        }
    }

    #[test]
    fn bad_codes_are_refused() {
        for c in ["", "PIX9-CIN-CUI-0-0-0", "PIX1-XXX-CUI-0-0-0", "PIX1-CIN-CUI-ZZ-0-0", "PIX1-CIN-CUI-0-0-7"] {
            assert!(Spec::parse(c).is_err(), "{c}");
        }
    }
}
