//! Physical data of a body: size, mass, gravity, temperatures, atmosphere and composition.
//!
//! The generator works in abstract units; this module turns a preset into plausible physical
//! figures, by kind of body. Radius and density are stored in the preset (drawn with the
//! planet, editable); the rest is derived from them and from the climate settings. These are
//! estimates for world-building, consistent between bodies, not simulations.

use crate::preset::Preset;
use crate::random::{Rng, parse_code};

pub const EARTH_RADIUS_KM: f64 = 6371.0;
pub const EARTH_MASS_KG: f64 = 5.972e24;
pub const JUPITER_RADIUS_KM: f64 = 69911.0;
pub const JUPITER_MASS_KG: f64 = 1.898e27;
pub const SUN_RADIUS_KM: f64 = 695_700.0;
pub const SUN_MASS_KG: f64 = 1.989e30;
const G: f64 = 6.674e-11;

/// The behaviour family of a preset: archetype kind and exact prefix (stars and giants of the
/// catalogue differ by prefix), or a guess for hand-made presets.
pub fn kind_of(p: &Preset) -> (&'static str, &'static str) {
    if let Ok((a, _)) = parse_code(&p.code) {
        return (a.kind, a.prefix);
    }
    if p.stellar.enabled {
        ("STG", "STG")
    } else if p.gas.enabled {
        if p.gas.glow > 0.0 { ("CHA", "CHA") } else { ("GAZ", "GAZ") }
    } else if p.liquid.emission > 0.0 {
        ("LAV", "LAV")
    } else if !p.atmosphere.enabled {
        ("LUN", "LUN")
    } else {
        ("TER", "TER")
    }
}

/// Draws a radius (km) and a bulk density (g/cm³) for a body of this kind.
pub(crate) fn draw_physical(p: &mut Preset, kind: &str, prefix: &str, r: &mut Rng) {
    let log = |r: &mut Rng, lo: f32, hi: f32| r.range(lo.ln(), hi.ln()).exp();
    let (radius, density) = if p.stellar.enabled {
        // Radius (solar radii) and mass (solar masses) by class.
        let (rr, mm): ((f32, f32), (f32, f32)) = match prefix {
            "STO" => ((7.0, 15.0), (16.0, 60.0)),
            "STB" => ((2.5, 7.0), (2.5, 16.0)),
            "STA" => ((1.5, 2.4), (1.6, 2.4)),
            "STF" => ((1.1, 1.5), (1.05, 1.4)),
            "STK" => ((0.7, 0.9), (0.55, 0.85)),
            "STM" => ((0.12, 0.6), (0.08, 0.5)),
            "GRG" => ((20.0, 150.0), (0.8, 8.0)),
            "SGB" => ((20.0, 60.0), (15.0, 40.0)),
            "NBL" => ((0.008, 0.014), (0.5, 1.2)),
            "NEU" => ((10.0 / 695_700.0, 14.0 / 695_700.0), (1.2, 2.2)),
            _ => ((0.9, 1.1), (0.85, 1.1)),
        };
        let rad = log(r, rr.0, rr.1) as f64 * SUN_RADIUS_KM;
        let mass = log(r, mm.0, mm.1) as f64 * SUN_MASS_KG;
        (rad, density_of(mass, rad))
    } else if p.gas.enabled {
        // Radius (Jupiter radii) and mass (Jupiter masses).
        let (rr, mm): ((f32, f32), (f32, f32)) = match (kind, prefix) {
            (_, "NBR") => ((0.8, 1.1), (15.0, 75.0)),
            ("NEP", _) => ((0.31, 0.45), (0.035, 0.08)),
            ("CHA", _) => ((1.0, 1.9), (0.3, 2.5)),
            _ => ((0.7, 1.2), (0.2, 4.0)),
        };
        let rad = log(r, rr.0, rr.1) as f64 * JUPITER_RADIUS_KM;
        let mass = log(r, mm.0, mm.1) as f64 * JUPITER_MASS_KG;
        (rad, density_of(mass, rad))
    } else {
        // Radius (km) and density (g/cm³) for solid bodies.
        let (rr, dd): ((f32, f32), (f32, f32)) = match kind {
            "AST" => ((3.0, 450.0), (1.3, 3.6)),
            "LUN" => ((700.0, 2700.0), (2.9, 3.6)),
            "SOU" => ((1500.0, 2200.0), (3.3, 3.6)),
            "EUR" => ((800.0, 2700.0), (1.6, 3.1)),
            "PLU" => ((500.0, 1400.0), (1.7, 2.2)),
            "CHT" => ((6000.0, 16000.0), (6.0, 9.5)),
            "HYC" => ((9500.0, 16500.0), (2.2, 3.8)),
            "OCE" => ((5000.0, 11000.0), (3.2, 4.8)),
            "ROU" => ((2800.0, 5500.0), (3.6, 4.6)),
            "CAR" => ((5000.0, 10000.0), (4.0, 5.5)),
            _ => ((4200.0, 10200.0), (4.6, 6.2)),
        };
        let rad = log(r, rr.0, rr.1);
        // Larger rocky worlds are more compressed, hence denser.
        let comp = if matches!(kind, "AST" | "LUN" | "SOU" | "EUR" | "PLU") { 1.0 } else { (rad / 6371.0).powf(0.25) };
        (rad as f64, (r.range(dd.0, dd.1) * comp) as f64)
    };
    p.physical.radius_km = radius as f32;
    p.physical.density = density as f32;
}

fn density_of(mass_kg: f64, radius_km: f64) -> f64 {
    let v = 4.0 / 3.0 * std::f64::consts::PI * (radius_km * 1000.0).powi(3);
    mass_kg / v / 1000.0
}

/// Kelvin from the generator's abstract temperature (0 = freezing point of water at 0 °C,
/// 1 = a warm 30 °C equator; colder below, hotter worlds rise faster above).
pub fn kelvin(t: f32) -> f32 {
    if t < 0.0 {
        273.15 + 45.0 * t
    } else if t < 1.0 {
        273.15 + 30.0 * t
    } else if t < 2.0 {
        303.15 + 35.0 * (t - 1.0)
    } else {
        338.15 + 150.0 * (t - 2.0)
    }
}

#[derive(Clone, Debug)]
pub struct StarFacts {
    /// Spectral type, e.g. "G2 V".
    pub spectral: String,
    pub temperature_k: f32,
    /// Luminosity, in suns.
    pub luminosity: f64,
}

#[derive(Clone, Debug)]
pub struct Facts {
    /// Short description of the kind of body.
    pub category: &'static str,
    pub radius_km: f64,
    pub mass_kg: f64,
    pub density: f64,
    /// Surface gravity, in g (9.81 m/s²).
    pub gravity_g: f64,
    pub escape_kms: f64,
    /// Temperatures, kelvin: equator, poles, mean (for giants and stars: effective temperature).
    pub temp_equator: f32,
    pub temp_poles: f32,
    pub temp_mean: f32,
    /// Surface pressure, bar (None: no surface, or no atmosphere to speak of).
    pub pressure_bar: Option<f32>,
    /// Main gases, percent by volume.
    pub atmosphere: Vec<(&'static str, f32)>,
    /// Bulk composition, percent by mass.
    pub interior: Vec<(&'static str, f32)>,
    pub star: Option<StarFacts>,
    pub tidally_locked: bool,
    /// Tectonic plates: (number, continental ones).
    pub plates: Option<(usize, usize)>,
    /// Kilometres per unit of raw height, to turn the relief into altitudes.
    pub km_per_height: f32,
}

impl Facts {
    pub fn mass_earth(&self) -> f64 {
        self.mass_kg / EARTH_MASS_KG
    }
}

/// Splits 100 % between shares with a little jitter.
fn shares(items: &[(&'static str, f32)], r: &mut Rng, jitter: f32) -> Vec<(&'static str, f32)> {
    let mut v: Vec<(&'static str, f32)> =
        items.iter().map(|&(n, x)| (n, (x * r.range(1.0 - jitter, 1.0 + jitter)).max(0.0))).collect();
    let total: f32 = v.iter().map(|x| x.1).sum::<f32>().max(1e-6);
    for x in v.iter_mut() {
        x.1 *= 100.0 / total;
    }
    v
}

pub fn facts(p: &Preset) -> Facts {
    let (kind, prefix) = kind_of(p);
    // Fill in what a hand-made preset lacks, from its seed.
    let mut phys = p.clone();
    if phys.physical.radius_km <= 0.0 || phys.physical.density <= 0.0 {
        draw_physical(&mut phys, kind, prefix, &mut Rng::new(p.seed, 0x9475));
        if p.physical.radius_km > 0.0 {
            phys.physical.radius_km = p.physical.radius_km;
        }
        if p.physical.density > 0.0 {
            phys.physical.density = p.physical.density;
        }
    }
    let radius_km = phys.physical.radius_km as f64;
    let density = phys.physical.density as f64;
    let r_m = radius_km * 1000.0;
    let mass_kg = density * 1000.0 * 4.0 / 3.0 * std::f64::consts::PI * r_m.powi(3);
    let gravity = G * mass_kg / (r_m * r_m);
    let gravity_g = gravity / 9.81;
    let escape_kms = (2.0 * G * mass_kg / r_m).sqrt() / 1000.0;
    let mut r = Rng::new(p.seed, 0xfac7);

    let c = &p.climate;
    let tidal = c.tidal;
    let mut star = None;
    let (mut t_eq, mut t_po);
    let category;
    let mut pressure = None;
    let atmosphere: Vec<(&'static str, f32)>;
    let interior: Vec<(&'static str, f32)>;

    if p.stellar.enabled {
        let t = p.stellar.temperature;
        t_eq = t;
        t_po = t;
        let lum = (radius_km / SUN_RADIUS_KM).powi(2) * (t as f64 / 5772.0).powi(4);
        let (class, hi, lo) = match t as u32 {
            0..=3699 => ("M", 3700.0, 2300.0),
            3700..=5199 => ("K", 5200.0, 3700.0),
            5200..=5999 => ("G", 6000.0, 5200.0),
            6000..=7499 => ("F", 7500.0, 6000.0),
            7500..=9999 => ("A", 10000.0, 7500.0),
            10000..=29999 => ("B", 30000.0, 10000.0),
            _ => ("O", 50000.0, 30000.0),
        };
        let sub = (((hi - t) / (hi - lo)) * 10.0).floor().clamp(0.0, 9.0) as u32;
        let (spectral, cat) = match prefix {
            "GRG" => (format!("{class}{sub} III"), "Géante rouge"),
            "SGB" => (format!("{class}{sub} Ia"), "Supergéante"),
            "NBL" => ("DA".to_string(), "Naine blanche"),
            "NEU" => ("Pulsar".to_string(), "Étoile à neutrons"),
            _ => (format!("{class}{sub} V"), "Étoile de la séquence principale"),
        };
        category = cat;
        star = Some(StarFacts { spectral, temperature_k: t, luminosity: lum });
        atmosphere = Vec::new();
        interior = match prefix {
            "NBL" => shares(&[("Carbone", 55.0), ("Oxygène", 43.0), ("Hélium", 1.5), ("Hydrogène", 0.5)], &mut r, 0.15),
            "NEU" => shares(&[("Neutrons", 95.0), ("Protons et électrons", 4.0), ("Fer (croûte)", 1.0)], &mut r, 0.1),
            "GRG" => shares(&[("Hydrogène", 68.0), ("Hélium", 30.0), ("Carbone, oxygène", 1.2), ("Autres métaux", 0.8)], &mut r, 0.1),
            _ => shares(&[("Hydrogène", 73.0), ("Hélium", 25.0), ("Oxygène, carbone", 1.2), ("Autres métaux", 0.8)], &mut r, 0.06),
        };
    } else if p.gas.enabled {
        let te = if p.gas.glow > 0.0 {
            p.gas.glow_temperature * r.range(0.75, 0.9)
        } else if kind == "NEP" {
            r.range(50.0, 80.0)
        } else {
            r.range(95.0, 170.0)
        };
        t_eq = te * 1.03;
        t_po = te * 0.95;
        let (cat, atm, int): (&'static str, &[(&'static str, f32)], &[(&'static str, f32)]) = match (kind, prefix) {
            (_, "NBR") => (
                "Naine brune",
                &[("Hydrogène H₂", 84.0), ("Hélium", 15.0), ("Méthane, eau", 0.6), ("Monoxyde de carbone", 0.4)],
                &[("Hydrogène", 73.0), ("Hélium", 25.0), ("Éléments lourds", 2.0)],
            ),
            ("NEP", _) => (
                "Géante de glace",
                &[("Hydrogène H₂", 80.0), ("Hélium", 18.0), ("Méthane", 2.0)],
                &[("Glaces (eau, ammoniac, méthane)", 65.0), ("Roches et métaux", 20.0), ("Hydrogène et hélium", 15.0)],
            ),
            ("CHA", _) => (
                "Jupiter chaud",
                &[("Hydrogène H₂", 85.0), ("Hélium", 14.0), ("Vapeur d'eau, sodium", 1.0)],
                &[("Hydrogène", 72.0), ("Hélium", 25.0), ("Roches, métaux, glaces", 3.0)],
            ),
            _ => (
                "Géante gazeuse",
                &[("Hydrogène H₂", 86.0), ("Hélium", 13.5), ("Méthane, ammoniac", 0.5)],
                &[("Hydrogène", 72.0), ("Hélium", 24.0), ("Roches, métaux, glaces", 4.0)],
            ),
        };
        category = cat;
        atmosphere = shares(atm, &mut r, 0.08);
        interior = shares(int, &mut r, 0.1);
    } else {
        // Solid worlds. Airless small bodies: the climate settings only steer the colours.
        let airless = !p.atmosphere.enabled;
        (t_eq, t_po) = (kelvin(c.equator_temperature), kelvin(c.pole_temperature));
        let fixed = match kind {
            "LUN" if airless => Some((r.range(330.0, 390.0), r.range(60.0, 110.0))),
            "AST" => Some((r.range(180.0, 260.0), r.range(120.0, 180.0))),
            "EUR" => Some((r.range(100.0, 130.0), r.range(45.0, 70.0))),
            "SOU" => Some((r.range(120.0, 140.0), r.range(80.0, 100.0))),
            "PLU" => Some((r.range(40.0, 55.0), r.range(30.0, 40.0))),
            _ => None,
        };
        if let Some((a, b)) = fixed {
            t_eq = a;
            t_po = b;
        }
        let sea = p.liquid.level > -0.4;
        let water_hint = sea && p.liquid.emission <= 0.0;
        let (cat, base_bar, atm): (&'static str, f32, &[(&'static str, f32)]) = match kind {
            "TER" | "JUN" | "MAR" | "ATO" => ("Planète tellurique tempérée", 1.0, &[("Azote N₂", 77.0), ("Oxygène O₂", 21.0), ("Argon", 0.9), ("Vapeur d'eau", 1.0), ("CO₂", 0.04)]),
            "ECU" | "ECT" => ("Écuménopolis", 1.1, &[("Azote N₂", 77.0), ("Oxygène O₂", 20.5), ("Argon", 0.9), ("Vapeur d'eau", 1.0), ("CO₂", 0.6)]),
            "OCE" => ("Monde océan", 1.6, &[("Azote N₂", 76.0), ("Oxygène O₂", 20.0), ("Vapeur d'eau", 3.0), ("Argon", 1.0)]),
            "HYC" => ("Monde hycéen", 12.0, &[("Hydrogène H₂", 75.0), ("Hélium", 15.0), ("Vapeur d'eau", 9.0), ("Méthane", 1.0)]),
            "EXO" => ("Monde exotique", 1.3, &[("Azote N₂", 80.0), ("CO₂", 8.0), ("Oxygène O₂", 9.0), ("Argon", 3.0)]),
            "DES" => ("Monde désertique", 0.7, &[("Azote N₂", 82.0), ("CO₂", 10.0), ("Argon", 6.0), ("Oxygène O₂", 2.0)]),
            "GLA" => ("Monde glacé", 0.9, &[("Azote N₂", 88.0), ("Argon", 6.0), ("CO₂", 4.0), ("Oxygène O₂", 2.0)]),
            "ROU" => ("Monde rouillé", 0.008, &[("CO₂", 95.0), ("Azote N₂", 2.8), ("Argon", 2.0), ("Oxygène, CO", 0.2)]),
            "TOX" => ("Monde toxique", 6.0, &[("CO₂", 80.0), ("Dioxyde de soufre", 9.0), ("Chlore", 5.0), ("Azote N₂", 6.0)]),
            "VEN" => ("Monde vénusien", 90.0, &[("CO₂", 96.5), ("Azote N₂", 3.4), ("Dioxyde de soufre", 0.1)]),
            "BRU" => ("Monde brumeux", 1.5, &[("Azote N₂", 95.0), ("Méthane", 4.9), ("Hydrogène H₂", 0.1)]),
            "CAR" => ("Planète carbonée", 3.0, &[("Monoxyde de carbone", 55.0), ("CO₂", 25.0), ("Méthane", 15.0), ("Azote N₂", 5.0)]),
            "LAV" | "FOU" => ("Monde de lave", 0.5, &[("CO₂", 50.0), ("Dioxyde de soufre", 30.0), ("Vapeur d'eau", 15.0), ("Azote N₂", 5.0)]),
            "CAL" => ("Monde calciné", 0.05, &[("Vapeur de silicates", 60.0), ("Sodium", 25.0), ("Oxygène O₂", 15.0)]),
            "CHT" => ("Planète chthonienne", 0.02, &[("Vapeur de silicates", 50.0), ("Sodium, potassium", 35.0), ("Fer", 15.0)]),
            "TID" => ("Monde verrouillé", 1.2, &[("Azote N₂", 78.0), ("CO₂", 12.0), ("Oxygène O₂", 8.0), ("Argon", 2.0)]),
            "SOU" => ("Lune volcanique", 0.0, &[("Dioxyde de soufre", 90.0), ("Monoxyde de soufre", 10.0)]),
            "EUR" => ("Lune glacée", 0.0, &[("Oxygène O₂ (exosphère)", 100.0)]),
            "PLU" => ("Planète naine glacée", 0.0, &[("Azote N₂", 99.0), ("Méthane", 0.8), ("CO", 0.2)]),
            "AST" => ("Astéroïde", 0.0, &[]),
            _ => ("Lune rocheuse", 0.0, &[]),
        };
        category = cat;
        if p.atmosphere.enabled && base_bar > 0.0 {
            pressure = Some(base_bar * p.atmosphere.density.max(0.05) * r.range(0.85, 1.15));
            atmosphere = shares(atm, &mut r, 0.08);
        } else {
            atmosphere = Vec::new();
        }
        let water = if water_hint {
            match kind {
                "OCE" => r.range(1.0, 8.0),
                "HYC" => r.range(10.0, 30.0),
                _ => r.range(0.02, 0.1),
            }
        } else {
            0.0
        };
        let int: Vec<(&'static str, f32)> = match kind {
            "AST" => vec![("Silicates", 80.0), ("Fer-nickel", 15.0), ("Glace", 5.0)],
            "LUN" => vec![("Manteau silicaté", 95.0), ("Croûte", 3.0), ("Noyau de fer", 2.0)],
            "SOU" => vec![("Manteau silicaté", 78.0), ("Noyau fer-soufre", 20.0), ("Croûte soufrée", 2.0)],
            "EUR" => vec![("Roches", 62.0), ("Noyau de fer", 25.0), ("Eau et glace", 13.0)],
            "PLU" => vec![("Roches", 65.0), ("Glaces", 35.0)],
            "CHT" => vec![("Noyau fer-nickel", 70.0), ("Silicates", 30.0)],
            "CAR" => vec![("Carbures, graphite, diamant", 40.0), ("Fer", 32.0), ("Silicates", 28.0)],
            "HYC" | "OCE" => vec![("Manteau silicaté", 62.0 - water), ("Noyau de fer", 26.0), ("Eau et glaces haute pression", water + 12.0)],
            _ => vec![("Manteau silicaté", 66.0), ("Noyau fer-nickel", 32.5), ("Croûte", 0.6), ("Eau", water.max(0.001))],
        };
        interior = shares(&int, &mut r, 0.08);
    }

    let pl = crate::tectonics::plates(p);
    let plates = (!pl.is_empty()).then(|| (pl.len(), pl.iter().filter(|x| x.continental()).count()));
    // Mountains stand higher where gravity is weaker (Olympus Mons, the Moon's ranges).
    let km_per_height = 22.0 / gravity_g.max(0.05).powf(0.6) as f32;
    let temp_mean = if p.stellar.enabled || p.gas.enabled { (t_eq + t_po) / 2.0 } else { t_eq + (t_po - t_eq) / 2.4 };
    Facts {
        category,
        radius_km,
        mass_kg,
        density,
        gravity_g,
        escape_kms,
        temp_equator: t_eq,
        temp_poles: t_po,
        temp_mean,
        pressure_bar: pressure,
        atmosphere,
        interior,
        star,
        tidally_locked: tidal,
        plates,
        km_per_height,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::random::Archetype;

    #[test]
    fn earth_like_worlds_have_earth_like_figures() {
        let p = Preset::generate(Archetype::by_prefix("TER").unwrap(), 42);
        let f = facts(&p);
        assert!(f.radius_km > 3000.0 && f.radius_km < 12000.0);
        assert!(f.gravity_g > 0.3 && f.gravity_g < 3.0, "{}", f.gravity_g);
        let total: f32 = f.interior.iter().map(|x| x.1).sum();
        assert!((total - 100.0).abs() < 0.1);
    }

    #[test]
    fn stars_and_giants_get_sensible_sizes() {
        let s = facts(&Preset::generate(Archetype::by_prefix("STG").unwrap(), 3));
        assert!((s.radius_km / SUN_RADIUS_KM - 1.0).abs() < 0.2);
        assert!(s.star.as_ref().unwrap().spectral.starts_with('G'));
        let j = facts(&Preset::generate(Archetype::by_prefix("GAZ").unwrap(), 3));
        assert!(j.mass_earth() > 30.0 && j.mass_earth() < 2000.0, "{}", j.mass_earth());
    }
}
