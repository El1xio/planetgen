//! Star systems: a star, its planets, their moons, its belts and its comet cloud, placed by
//! the physics of the star and of its disc.
//!
//! A system is a code: `SYS-1A2B3C4D` (any star) or `SYS-STK-1A2B3C4D` (an orange dwarf).
//! The seed draws everything: the star, where its habitable zone and frost line lie, how many
//! worlds formed and where (spaced in mutual Hill radii, so the orbits are stable), what each
//! world is (by the starlight it gets: lava worlds close in, temperate worlds in the
//! habitable zone, giants past the frost line, icy dwarfs far out), their moons (between the
//! Roche limit and the Hill sphere), tidal locking, axial tilts and days.
//!
//! `SYS2-1A2B3C4D` is a binary system and `SYS3-1A2B3C4D` a ternary one (a class may be asked
//! for too: `SYS2-STG-1A2B3C4D`). Two arrangements are stable, and three stars are always a
//! close pair and a far third: worlds round a close pair, past the distance under which its
//! two stars would throw them out; or round one star, near enough for the far companion not
//! to pull them away (Holman & Wiegert 1999). Codes in `SYS-` never have companions.
//!
//! `SYSC-1A2B3C4D` always has two suns at its centre, well apart, and every world round both;
//! `SYSN-1A2B3C4D` is a brown dwarf and the few worlds huddled round it.
//!
//! Every change made afterwards is appended to the code, so the code alone still recreates
//! the system: `SYS-1A2B3C4D~+0BADCAFE~r3+00000007~x5` adds a planet, draws body 3 again,
//! removes body 5. Each body is an ordinary planet code (`TER-…`), rendered like any other.
//!
//! ```
//! use planetgen_core::StarSystem;
//! let sys = StarSystem::from_code("SYS-2C4D2C02").unwrap();
//! for b in sys.planets() { println!("{} {:.2} UA {}", b.name, b.orbit.a, b.code); }
//!
//! // Or by hand, in a few lines:
//! let mut s = StarSystem::empty(42, Some("STG"));
//! let terre = s.insert_planet("TER-00000001", 1.0).unwrap();
//! s.insert_moon(terre, "LUN-00000002", 384_400.0).unwrap();
//! s.insert_planet("JOV-0000000A", 5.2).unwrap();
//! assert_eq!(StarSystem::from_code(&s.code()).unwrap().code(), s.code());
//! ```

use serde::{Deserialize, Serialize};

use crate::physics::{SUN_MASS_KG, SUN_RADIUS_KM, EARTH_MASS_KG, kelvin};
use crate::preset::{Preset, Rgb, apparent_size, blackbody};
use crate::random::{Archetype, Rng, parse_code, planet_code};

pub const AU_KM: f64 = 149_597_870.7;
pub const LIGHT_YEAR_KM: f64 = 9.460_730_472_580_8e12;
const G: f64 = 6.674e-11;
const DAY_S: f64 = 86_400.0;
/// Direction of the starlight on every body of a system, in their pictures and in the
/// editor: from the left and a little in front, as in an orrery's plates.
pub const SYSTEM_LIGHT: [f32; 3] = [-0.78, 0.28, 0.56];

/// What a body is in its system.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Role {
    Star,
    Planet,
    /// Dwarf planets and small bodies on their own orbit around the star.
    Dwarf,
    Moon,
}

/// Keplerian orbit. Planets orbit the star (or the close pair at the centre) in the system's
/// plane; a companion star's orbit is its way relative to the star it goes round; moons orbit their planet,
/// with an inclination counted from its equator.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
#[serde(default)]
pub struct Orbit {
    /// Semi-major axis, AU.
    pub a: f64,
    /// Eccentricity (0 circle, towards 1 a long ellipse).
    pub e: f64,
    /// Inclination, degrees (past 90: retrograde).
    pub i: f64,
    /// Longitude of the ascending node, degrees.
    pub node: f64,
    /// Argument of periapsis, degrees.
    pub peri: f64,
    /// Mean anomaly at day 0, degrees.
    pub m0: f64,
}

impl Orbit {
    pub fn periapsis(&self) -> f64 {
        self.a * (1.0 - self.e)
    }

    pub fn apoapsis(&self) -> f64 {
        self.a * (1.0 + self.e)
    }

    /// Position after `days`, for an orbit of `period_days`: x, y in the reference plane, z
    /// up, same unit as `a`.
    pub fn position(&self, period_days: f64, days: f64) -> [f64; 3] {
        let n = std::f64::consts::TAU / period_days.max(1e-9);
        let m = (self.m0.to_radians() + n * days).rem_euclid(std::f64::consts::TAU);
        // Kepler's equation, by Newton's method.
        let e = self.e.clamp(0.0, 0.99);
        let mut ea = if e > 0.8 { std::f64::consts::PI } else { m };
        for _ in 0..12 {
            ea -= (ea - e * ea.sin() - m) / (1.0 - e * ea.cos());
        }
        let x = self.a * (ea.cos() - e);
        let y = self.a * (1.0 - e * e).sqrt() * ea.sin();
        self.rotate(x, y)
    }

    /// A point of the ellipse at true anomaly `nu` (radians), to draw the orbit.
    pub fn point(&self, nu: f64) -> [f64; 3] {
        let e = self.e.clamp(0.0, 0.99);
        let r = self.a * (1.0 - e * e) / (1.0 + e * nu.cos());
        self.rotate(r * nu.cos(), r * nu.sin())
    }

    fn rotate(&self, x: f64, y: f64) -> [f64; 3] {
        let (sw, cw) = self.peri.to_radians().sin_cos();
        let (si, ci) = self.i.to_radians().sin_cos();
        let (sn, cn) = self.node.to_radians().sin_cos();
        let (xp, yp) = (x * cw - y * sw, x * sw + y * cw);
        let (x1, y1, z1) = (xp, yp * ci, yp * si);
        [x1 * cn - y1 * sn, x1 * sn + y1 * cn, z1]
    }
}

/// Where a body lies, by the starlight it gets.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Zone {
    /// Over 300 times the Earth's sunlight: rock melts.
    Scorched,
    /// 25 to 300 times.
    Hot,
    /// Between there and the habitable zone: Venus.
    Warm,
    /// Just inside the habitable zone: hot, dry or steamy.
    InnerEdge,
    #[default]
    Habitable,
    /// Past the habitable zone, before the ices: Mars.
    Cold,
    /// Past the frost line.
    Icy,
    /// The far reaches: Neptune, Pluto.
    Deep,
}

impl Zone {
    pub fn name(self) -> &'static str {
        match self {
            Zone::Scorched => "fournaise",
            Zone::Hot => "zone brûlante",
            Zone::Warm => "zone chaude",
            Zone::InnerEdge => "bord intérieur de la zone habitable",
            Zone::Habitable => "zone habitable",
            Zone::Cold => "zone froide",
            Zone::Icy => "au-delà de la ligne des glaces",
            Zone::Deep => "confins du système",
        }
    }
}

/// Figures of a body worked out from its preset and its orbit.
#[derive(Clone, Debug, Default)]
pub struct BodyInfo {
    pub radius_km: f64,
    pub mass_kg: f64,
    pub density: f64,
    /// Orbital period, days (around the star, or the planet for a moon).
    pub period_days: f64,
    /// Starlight received, Earth = 1.
    pub insolation: f64,
    /// Equilibrium temperature (Bond albedo 0.3), kelvin.
    pub t_eq: f64,
    pub zone: Zone,
    /// Turns one face to what it orbits: its star (planets) or its planet (moons).
    pub locked: bool,
    /// What the tides have made of its spin.
    pub spin: Spin,
    /// Billions of years its tides take to lock it (infinite without tides).
    pub lock_gyr: f64,
    /// Radius of the Hill sphere, AU (how far its moons can be).
    pub hill_au: f64,
    /// Mean distance from the star, AU (the planet's, for a moon).
    pub star_distance: f64,
    /// Roche limit for an icy-rocky moon, AU (no moon closer: rings instead).
    pub roche_au: f64,
}

/// One body: the star, a planet, a dwarf or a moon.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Body {
    /// Stable number of the body in its system (the star is 0): codes name bodies by it.
    pub id: u32,
    pub name: String,
    pub role: Role,
    /// The planet a moon orbits. For a companion star, the star it forms a close pair with
    /// (none: it goes round the whole centre of the system, far out).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub parent: Option<u32>,
    /// Planet code: `ARC-SEED` as the system drew it, or an exact code once edited by hand.
    pub code: String,
    /// Edited by hand: the code is taken as it is, the system no longer adjusts it.
    #[serde(default)]
    pub edited: bool,
    #[serde(default)]
    pub orbit: Orbit,
    /// The body as it is in this system (from its code, adjusted to its orbit).
    #[serde(skip)]
    pub preset: Preset,
    #[serde(skip)]
    pub info: BodyInfo,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum BeltKind {
    /// Rock and metal, inside the frost line (the asteroid belt).
    Rocky,
    /// Ice and rock past the planets (the Kuiper belt).
    Icy,
    /// The far shell of comets (the Oort cloud).
    Comets,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Belt {
    pub name: String,
    pub kind: BeltKind,
    /// Inner and outer edges, AU.
    pub inner: f64,
    pub outer: f64,
    /// Thickness, as the spread of inclinations, degrees.
    pub spread: f64,
}

/// The star's figures.
#[derive(Clone, Debug, Default)]
pub struct StarInfo {
    pub spectral: String,
    pub temperature: f64,
    pub mass_sun: f64,
    pub radius_sun: f64,
    pub luminosity: f64,
    /// Habitable zone (Kopparapu et al. 2013): conservative edges (runaway and maximum
    /// greenhouse), then optimistic ones (recent Venus, early Mars), AU.
    pub hz_inner: f64,
    pub hz_outer: f64,
    pub hz_optimistic: (f64, f64),
    /// Starlight at the edges of the conservative zone, Earth = 1.
    pub s_inner: f64,
    pub s_outer: f64,
    /// Where water freezes in the disc, AU.
    pub frost_line: f64,
    /// Time on the main sequence, billions of years.
    pub lifetime_gyr: f64,
    /// Linear colour of its light (brightest channel 1).
    pub color: [f32; 3],
}

/// What a system was drawn as, when its number of stars does not say it all. Each has codes
/// of its own, so those shared before it keep their systems.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum Layout {
    /// `SYS-`, `SYS2-`, `SYS3-`.
    #[default]
    Usual,
    /// `SYSC-`: two suns at the centre, the worlds round both.
    TwinSuns,
    /// `SYSN-`: a brown dwarf instead of a star.
    BrownDwarf,
}

impl Layout {
    fn is_usual(&self) -> bool {
        *self == Layout::Usual
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct StarSystem {
    pub format: String,
    pub name: String,
    pub seed: u32,
    /// Star class asked for (`STK`...), none for any.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub class: Option<String>,
    /// Stars the system was drawn with (1 to 3), as its code says.
    #[serde(default = "one", skip_serializing_if = "is_one")]
    pub multiplicity: u8,
    #[serde(default, skip_serializing_if = "Layout::is_usual")]
    pub layout: Layout,
    /// Age, billions of years.
    pub age_gyr: f64,
    /// Metallicity [Fe/H] (0: the Sun's); metal-rich stars have more giants.
    pub metallicity: f64,
    /// The star first, then each planet followed by its moons, outwards.
    pub bodies: Vec<Body>,
    pub belts: Vec<Belt>,
    /// Changes since the system was drawn, as they appear in its code.
    #[serde(default)]
    pub ops: Vec<String>,
    /// The light and the mass the worlds go round: the star's, or those of the close pair at
    /// the centre taken together.
    #[serde(skip)]
    pub star: StarInfo,
    /// Each star's own figures, by its number.
    #[serde(skip)]
    pub stars: Vec<(u32, StarInfo)>,
}

fn one() -> u8 {
    1
}
fn is_one(n: &u8) -> bool {
    *n == 1
}

// ---------------------------------------------------------------- pools of worlds

type Pool = &'static [(&'static str, f32)];

const STAR_CLASSES: Pool = &[("STM", 0.28), ("STK", 0.27), ("STG", 0.25), ("STF", 0.13), ("STA", 0.05), ("STB", 0.015), ("STO", 0.005)];

const SCORCHED: Pool = &[("CHT", 2.0), ("CAL", 3.0), ("FOU", 3.0), ("LAV", 2.0), ("VRE", 1.0), ("HGM", 1.0), ("FEM", 1.0), ("DCH", 1.0)];
const HOT: Pool = &[
    ("LAV", 3.0), ("VOL", 2.0), ("DCH", 1.0), ("FOU", 2.0), ("VEN", 2.0), ("SER", 1.0), ("ACI", 1.0), ("TOX", 1.0),
    ("CAL", 2.0), ("IRR", 1.0), ("SAL", 1.0),
];
const WARM: Pool = &[
    ("VEN", 4.0), ("SER", 2.0), ("TOX", 2.0), ("ACI", 1.0), ("CAR", 1.0), ("DIA", 0.6), ("DES", 2.0), ("SAL", 1.0),
    ("IRR", 1.0), ("HYD", 0.6), ("VAP", 0.8),
];
const INNER_EDGE: Pool = &[
    ("DES", 3.0), ("DUN", 2.0), ("MES", 1.0), ("BAD", 1.0), ("OUT", 1.0), ("POU", 1.0), ("MED", 1.0), ("SHS", 0.6),
    ("VAP", 1.0), ("STE", 1.0), ("SEM", 1.0), ("JUN", 1.0), ("CAC", 1.0), ("FER", 1.0), ("OAS", 0.8), ("CTE", 0.8),
    ("DBR", 0.6), ("SUC", 0.6), ("STR", 0.5), ("FNG", 0.4), ("SOD", 0.4),
];
const HZ_WARM: Pool = &[
    ("JUN", 3.0), ("TAT", 1.0), ("ATO", 2.0), ("MAN", 1.0), ("TEP", 1.0), ("CEN", 1.0), ("ORA", 1.0), ("MOS", 1.0),
    ("VEL", 1.0), ("PRA", 1.0), ("STE", 0.6), ("OCE", 1.0), ("GEO", 0.3), ("BIO", 0.3), ("FON", 0.5), ("AER", 0.3),
    ("NEN", 0.5), ("OBS", 0.3), ("MED", 0.6), ("KAH", 0.3),
];
const HZ_MID: Pool = &[
    ("TER", 4.0), ("OCE", 3.0), ("MAR", 1.0), ("FOR", 1.0), ("LAC", 1.0), ("TIE", 1.0), ("MOU", 1.0), ("MAI", 1.0),
    ("CAS", 1.0), ("CRA", 1.0), ("VAR", 1.0), ("ARC", 0.4), ("REC", 0.4), ("SAK", 0.5), ("RET", 0.5), ("MYC", 0.5),
    ("CRT", 0.5), ("MEG", 0.3), ("PET", 0.3), ("PRA", 1.0), ("GAH", 0.3), ("GAS", 0.2), ("SHH", 0.4), ("BRM", 0.5),
    ("ALG", 0.5), ("COL", 0.5), ("FLA", 0.5), ("BAR", 0.5), ("EXO", 1.0), ("HYC", 0.8), ("SUP", 0.3), ("DOL", 0.3),
    ("TRE", 0.5), ("HAR", 0.5), ("TUR", 0.3), ("CLC", 0.3), ("GRE", 0.5), ("MRC", 0.5), ("ASH", 0.3),
];
const HZ_COLD: Pool = &[
    ("BOR", 2.0), ("TAI", 2.0), ("NEI", 1.0), ("HTE", 1.0), ("FJO", 1.0), ("FDU", 0.5), ("FLO", 0.5), ("CRN", 0.5),
    ("RAV", 0.5), ("GVO", 0.3), ("LAN", 0.2), ("TOU", 1.0), ("MYE", 0.5), ("BOU", 0.5), ("BAS", 0.5), ("TUY", 0.5),
    ("LIS", 0.5), ("TBE", 0.5), ("TRA", 0.5), ("CFL", 0.3), ("LIC", 0.3), ("GLA", 1.0), ("SHF", 0.4), ("GAF", 0.2),
    ("KAF", 0.3), ("ROU", 1.0),
];
const COLD: Pool = &[
    ("GLA", 3.0), ("FRI", 1.0), ("GLC", 1.0), ("ANT", 1.0), ("EOL", 1.0), ("PIC", 1.0), ("CRV", 1.0), ("DUG", 1.0),
    ("FES", 0.5), ("LSG", 0.5), ("TEM", 0.5), ("ICE", 0.5), ("ROU", 3.0), ("TPP", 1.0), ("AMM", 1.0), ("CRY", 0.5),
];
const ICY: Pool = &[("BRU", 1.0), ("ETH", 1.0), ("AMM", 1.0), ("PLU", 2.0), ("MET", 1.0), ("GSE", 1.0), ("SGL", 1.0)];
/// Locked worlds of the habitable zone (red dwarfs): one face in day, the other in night.
const LOCKED_WARM: Pool = &[("VES", 2.0), ("VEH", 1.0), ("TID", 1.0)];
const LOCKED_MID: Pool = &[("VEH", 2.0), ("TID", 2.0), ("VES", 1.0)];
const LOCKED_COLD: Pool = &[("VEF", 3.0), ("TID", 1.0)];
const GAS_COLD: Pool = &[("GAZ", 2.0), ("JOV", 2.0), ("GFR", 1.0)];
const GAS_WARM: Pool = &[("GSN", 2.0), ("GAZ", 1.0)];
const GAS_HOT: Pool = &[("CHA", 3.0), ("GCH", 2.0)];
const ICE_GIANT: Pool = &[("NEP", 3.0), ("GFR", 1.0)];
const DWARFS: Pool = &[("PLU", 3.0), ("MET", 1.0), ("GSE", 1.0)];
const ICY_MOONS: Pool = &[("EUR", 3.0), ("LUN", 2.0), ("PLU", 1.0), ("AST", 0.8), ("BRU", 0.5), ("SGL", 0.4)];
const WARM_MOONS: Pool = &[("LUN", 3.0), ("AST", 1.0), ("SOU", 0.8)];
const HOT_MOONS: Pool = &[("LUN", 2.0), ("AST", 1.0), ("SOU", 1.0), ("LAV", 0.5)];

/// A number in a code: six significant digits, no trailing zeros.
fn short_num(x: f64) -> String {
    if x == 0.0 {
        return "0".into();
    }
    let digits = (5 - x.abs().log10().floor() as i32).clamp(0, 12) as usize;
    let s = format!("{x:.digits$}");
    if s.contains('.') { s.trim_end_matches('0').trim_end_matches('.').to_string() } else { s }
}

fn pick(r: &mut Rng, pool: Pool) -> &'static str {
    let known: Vec<(&'static str, f32)> = pool.iter().copied().filter(|(p, _)| Archetype::by_prefix(p).is_some()).collect();
    let total: f32 = known.iter().map(|x| x.1).sum();
    let mut t = r.unit() * total;
    for &(p, w) in &known {
        if t < w {
            return p;
        }
        t -= w;
    }
    known.last().map_or("LUN", |x| x.0)
}

fn log_range(r: &mut Rng, lo: f64, hi: f64) -> f64 {
    (lo.ln() + (hi.ln() - lo.ln()) * r.unit() as f64).exp()
}

fn range(r: &mut Rng, lo: f64, hi: f64) -> f64 {
    lo + (hi - lo) * r.unit() as f64
}

/// Rayleigh-distributed draw, as eccentricities and inclinations of settled systems.
fn rayleigh(r: &mut Rng, sigma: f64) -> f64 {
    sigma * (-2.0 * (1.0 - r.unit() as f64).max(1e-9).ln()).sqrt()
}

// ---------------------------------------------------------------- names

const SYLLABLES: [&str; 72] = [
    "ka", "ra", "ve", "li", "sa", "no", "ti", "dor", "cas", "the", "cla", "in", "ar", "pa", "lam", "vo", "dal", "ag",
    "ty", "pol", "bal", "dan", "pi", "gua", "jo", "len", "ta", "se", "ril", "mi", "os", "tu", "nae", "phi", "ly", "ri",
    "ce", "zo", "lu", "mo", "re", "an", "el", "is", "ur", "or", "bri", "dra", "gal", "hes", "per", "um", "xe", "sil",
    "ven", "thal", "cor", "dis", "fen", "gor", "hal", "kel", "mar", "nor", "pel", "ros", "sar", "tor", "val", "zen",
    "io", "eu",
];
const ENDINGS: [&str; 16] = ["a", "is", "on", "us", "ia", "e", "ar", "or", "os", "el", "an", "ix", "ys", "ea", "um", "ine"];

fn is_vowel(c: char) -> bool {
    matches!(c, 'a' | 'e' | 'i' | 'o' | 'u' | 'y')
}

/// A pronounceable made-up name, never one already in `used`.
fn make_name(r: &mut Rng, used: &[String]) -> String {
    for _ in 0..200 {
        let n = if r.chance(0.7) { 2 } else { 3 };
        let mut s = String::new();
        for _ in 0..n {
            s.push_str(SYLLABLES[(r.next_u32() as usize) % SYLLABLES.len()]);
        }
        if r.chance(0.55) {
            s.push_str(ENDINGS[(r.next_u32() as usize) % ENDINGS.len()]);
        }
        let chars: Vec<char> = s.chars().collect();
        let bad = chars.windows(3).any(|w| w.iter().all(|&c| is_vowel(c)) || w.iter().all(|&c| !is_vowel(c)))
            || chars.windows(2).any(|w| w[0] == w[1] && !is_vowel(w[0]));
        if bad || !(4..=10).contains(&chars.len()) {
            continue;
        }
        let mut name: String = chars[0].to_uppercase().collect();
        name.extend(&chars[1..]);
        if !used.iter().any(|u| u.eq_ignore_ascii_case(&name)) {
            return name;
        }
    }
    format!("Corps {}", used.len())
}

// ---------------------------------------------------------------- the star

/// Kopparapu et al. (2013): effective flux at a habitable-zone edge for a star's temperature.
fn kopparapu(teff: f64, c: [f64; 5]) -> f64 {
    let t = teff.clamp(2600.0, 7200.0) - 5780.0;
    c[0] + c[1] * t + c[2] * t * t + c[3] * t.powi(3) + c[4] * t.powi(4)
}
const RECENT_VENUS: [f64; 5] = [1.776, 2.136e-4, 2.533e-8, -1.332e-11, -3.097e-15];
const RUNAWAY: [f64; 5] = [1.107, 1.332e-4, 1.580e-8, -8.308e-12, -1.931e-15];
const MAX_GREENHOUSE: [f64; 5] = [0.356, 6.171e-5, 1.698e-9, -3.198e-12, -5.575e-16];
const EARLY_MARS: [f64; 5] = [0.320, 5.547e-5, 1.526e-9, -2.874e-12, -5.011e-16];

/// A main-sequence star whose mass, radius and luminosity agree with its temperature.
fn dress_star(p: &mut Preset) -> StarInfo {
    let t = p.stellar.temperature as f64;
    let m = (t / 5772.0).powf(1.68).clamp(0.08, 90.0);
    let radius = if m < 1.0 { m.powf(0.8) } else { m.powf(0.57) };
    let lum = radius * radius * (t / 5772.0).powi(4);
    let r_km = radius * SUN_RADIUS_KM;
    let vol = 4.0 / 3.0 * std::f64::consts::PI * (r_km * 1000.0).powi(3);
    p.physical.radius_km = r_km as f32;
    p.physical.density = (m * SUN_MASS_KG / vol / 1000.0) as f32;
    let spectral = crate::physics::facts(p).star.map(|s| s.spectral).unwrap_or_default();
    let (s_in, s_out) = (kopparapu(t, RUNAWAY), kopparapu(t, MAX_GREENHOUSE));
    StarInfo {
        spectral,
        temperature: t,
        mass_sun: m,
        radius_sun: radius,
        luminosity: lum,
        hz_inner: (lum / s_in).sqrt(),
        hz_outer: (lum / s_out).sqrt(),
        hz_optimistic: ((lum / kopparapu(t, RECENT_VENUS)).sqrt(), (lum / kopparapu(t, EARLY_MARS)).sqrt()),
        s_inner: s_in,
        s_outer: s_out,
        frost_line: 2.7 * lum.sqrt(),
        lifetime_gyr: 10.0 * m.powf(-2.5),
        color: blackbody(t as f32),
    }
}

/// A brown dwarf of `age_gyr`: it burns no hydrogen and only cools, the lighter the faster
/// (Burrows & Liebert 1993: T ≈ 1550 K × (1 Gyr / t)^0.32 × (M / 0.05 M☉)^0.83).
fn dress_brown_dwarf(p: &mut Preset, age_gyr: f64, edited: bool) -> StarInfo {
    let (r_km, kg, _) = mass_of(p);
    let m = (kg / SUN_MASS_KG).clamp(0.013, 0.075);
    let t = (1550.0 * age_gyr.max(0.01).powf(-0.32) * (m / 0.05).powf(0.83)).clamp(500.0, 2400.0);
    let radius = r_km / SUN_RADIUS_KM;
    let lum = radius * radius * (t / 5772.0).powi(4);
    // Lit by nothing but itself. The gaps in its clouds show hotter depths than its mean.
    p.star.intensity = 0.0;
    if !edited {
        p.gas.glow_temperature = (t * 1.15) as f32;
        // The eye adapts to it, as nothing else is bright there.
        p.gas.glow = 4.5;
        // Without a sun, clouds in relief would only be black bars across it.
        p.gas.volumetric = false;
        p.rings.enabled = false;
    }
    let (class, hi, lo) = if t >= 1300.0 { ("L", 2400.0, 1300.0) } else if t >= 700.0 { ("T", 1300.0, 700.0) } else { ("Y", 700.0, 400.0) };
    let sub = ((hi - t) / (hi - lo) * 10.0).floor().clamp(0.0, 9.0);
    let (s_in, s_out) = (kopparapu(t, RUNAWAY), kopparapu(t, MAX_GREENHOUSE));
    StarInfo {
        spectral: format!("{class}{sub}"),
        temperature: t,
        mass_sun: kg / SUN_MASS_KG,
        radius_sun: radius,
        luminosity: lum,
        hz_inner: (lum / s_in).sqrt(),
        hz_outer: (lum / s_out).sqrt(),
        hz_optimistic: ((lum / kopparapu(t, RECENT_VENUS)).sqrt(), (lum / kopparapu(t, EARLY_MARS)).sqrt()),
        s_inner: s_in,
        s_outer: s_out,
        frost_line: 2.7 * lum.sqrt(),
        lifetime_gyr: f64::INFINITY,
        color: blackbody(t as f32),
    }
}

/// The stars at the centre taken as one: masses and lights add up, the edges of the
/// habitable zone lie where their fluxes, each weighed by its own limit, add up to one.
fn blend_stars(parts: &[&StarInfo]) -> StarInfo {
    let [first, rest @ ..] = parts else { return StarInfo::default() };
    if rest.is_empty() {
        return (*first).clone();
    }
    let sum = |f: &dyn Fn(&StarInfo) -> f64| parts.iter().map(|s| f(s)).sum::<f64>();
    let lum = sum(&|s| s.luminosity);
    let hz_inner = sum(&|s| s.hz_inner * s.hz_inner).sqrt();
    let hz_outer = sum(&|s| s.hz_outer * s.hz_outer).sqrt();
    let mut color = [0, 1, 2].map(|k| parts.iter().map(|s| s.color[k] * (s.luminosity / lum) as f32).sum::<f32>());
    let top = color.iter().cloned().fold(1e-6, f32::max);
    color = color.map(|c| c / top);
    StarInfo {
        spectral: parts.iter().map(|s| s.spectral.as_str()).collect::<Vec<_>>().join(" + "),
        temperature: 5772.0 * (lum / sum(&|s| s.radius_sun * s.radius_sun)).powf(0.25),
        mass_sun: sum(&|s| s.mass_sun),
        radius_sun: parts.iter().map(|s| s.radius_sun).fold(0.0, f64::max),
        luminosity: lum,
        hz_inner,
        hz_outer,
        hz_optimistic: (sum(&|s| s.hz_optimistic.0.powi(2)).sqrt(), sum(&|s| s.hz_optimistic.1.powi(2)).sqrt()),
        s_inner: lum / (hz_inner * hz_inner),
        s_outer: lum / (hz_outer * hz_outer),
        frost_line: 2.7 * lum.sqrt(),
        lifetime_gyr: parts.iter().map(|s| s.lifetime_gyr).fold(f64::INFINITY, f64::min),
        color,
    }
}

/// Share of a binary's separation past which a planet of one of its stars is pulled away, for
/// a companion holding `mu` of the total mass (Holman & Wiegert 1999, S-type orbits).
fn stable_inside(mu: f64, e: f64) -> f64 {
    (0.464 - 0.380 * mu - 0.631 * e + 0.586 * mu * e + 0.150 * e * e - 0.198 * mu * e * e).max(0.03)
}

/// Multiple of a close pair's separation under which a planet going round both stars is
/// thrown out (same paper, P-type orbits); `mu`: the lighter star's share of the mass.
fn stable_outside(mu: f64, e: f64) -> f64 {
    1.60 + 5.10 * e - 2.22 * e * e + 4.12 * mu - 4.27 * e * mu - 5.09 * mu * mu + 4.61 * e * e * mu * mu
}

/// A main-sequence star of about `target` solar masses, never heavier than `most`: its code
/// and mass. None when no star that light can be drawn.
fn draw_companion(r: &mut Rng, target: f64, most: f64) -> Option<(String, f64)> {
    let mut best: Option<(String, f64)> = None;
    for (prefix, _) in STAR_CLASSES {
        let Some(arch) = Archetype::by_prefix(prefix) else { continue };
        for _ in 0..12 {
            let code = planet_code(arch, r.next_u32());
            let m = dress_star(&mut Preset::from_code(&code).unwrap_or_default()).mass_sun;
            let off = |m: f64| (m / target).ln().abs();
            if m <= most && best.as_ref().is_none_or(|b| off(m) < off(b.1)) {
                best = Some((code, m));
            }
        }
    }
    best
}

/// sRGB of a linear colour, for the presets' star light.
fn srgb(c: [f32; 3]) -> Rgb {
    Rgb(c.map(|v| {
        let v = v.clamp(0.0, 1.0);
        let s = if v <= 0.003_130_8 { v * 12.92 } else { 1.055 * v.powf(1.0 / 2.4) - 0.055 };
        (s * 255.0).round() / 255.0
    }))
}

// ---------------------------------------------------------------- physics helpers

fn mass_of(p: &Preset) -> (f64, f64, f64) {
    let (r, d) = if p.physical.radius_km > 0.0 && p.physical.density > 0.0 {
        (p.physical.radius_km as f64, p.physical.density as f64)
    } else {
        let f = crate::physics::facts(p);
        (f.radius_km, f.density)
    };
    let m = d * 1000.0 * 4.0 / 3.0 * std::f64::consts::PI * (r * 1000.0).powi(3);
    (r, m, d)
}

fn period_days(a_au: f64, m_total_kg: f64) -> f64 {
    let a = a_au * AU_KM * 1000.0;
    std::f64::consts::TAU * (a.powi(3) / (G * m_total_kg.max(1.0))).sqrt() / DAY_S
}

// ---------------------------------------------------------------- tides

const YEAR_S: f64 = 3.155_76e7;

/// How a body answers the tides raised on it: Love number k₂, dissipation Q and moment of
/// inertia factor I/(mR²). A solid body is a homogeneous elastic sphere,
/// k₂ = 1.5 / (1 + 19μ / 2ρgR), of rock (rigidity μ = 3×10¹⁰ Pa) or of ice (4×10⁹ Pa),
/// Q = 100 (Gladman et al. 1996). A giant is a fluid, centrally condensed (k₂ = 0.5,
/// I = 0.25 mR²) and dissipates little (Q = 10⁵, Jupiter's order of magnitude).
fn tidal_response(radius_km: f64, density: f64, gas: bool) -> (f64, f64, f64) {
    if gas {
        return (0.5, 1e5, 0.25);
    }
    let (r, rho) = (radius_km * 1000.0, density.max(0.3) * 1000.0);
    let g = G * rho * 4.0 / 3.0 * std::f64::consts::PI * r;
    let icy = density < 2.6;
    let mu = if icy { 4e9 } else { 3e10 };
    let k2 = 1.5 / (1.0 + 19.0 * mu / (2.0 * rho * g * r).max(1e-6));
    (k2, 100.0, if icy { 0.35 } else { 0.33 })
}

/// How fast the tides of a mass `primary_kg` at `a_au` slow a body's spin, in rad/s lost
/// per year: dω/dt = 3 k₂ G M² R⁵ / (Q a⁶ I), with I = α m R² (constant-Q despinning).
fn despin(primary_kg: f64, a_au: f64, radius_km: f64, mass_kg: f64, density: f64, gas: bool) -> f64 {
    let (k2, q, alpha) = tidal_response(radius_km, density, gas);
    let (a, r) = (a_au * AU_KM * 1000.0, radius_km * 1000.0);
    3.0 * k2 * G * primary_kg * primary_kg * r.powi(3) / (q * alpha * mass_kg.max(1.0) * a.powi(6)) * YEAR_S
}

/// Spin rate a fluid body settles to on an eccentric orbit, in units of the mean motion
/// (Hut 1981): faster than the orbit, to follow the tide at periapsis.
fn pseudo_synchronous(e: f64) -> f64 {
    let e2 = e.clamp(0.0, 0.95).powi(2);
    (1.0 + 7.5 * e2 + 5.625 * e2 * e2 + 0.3125 * e2 * e2 * e2) / ((1.0 + 3.0 * e2 + 0.375 * e2 * e2) * (1.0 - e2).powf(1.5))
}

/// Spin-orbit resonance a solid body is caught in, (spin turns, orbits): its frozen bulge
/// stops it at the half-integer ratio nearest its pseudo-synchronous rate. 1:1 on a near
/// circle; 3:2 from e ≈ 0.2 (Mercury, e = 0.206); 2:1 near e = 0.4.
fn resonance(e: f64) -> (u8, u8) {
    let half = (2.0 * pseudo_synchronous(e)).round().clamp(2.0, 8.0) as u8;
    if half % 2 == 0 { (half / 2, 1) } else { (half, 2) }
}

/// What the tides have made of a body's spin.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub enum Spin {
    /// Turns as it was born, or nearly.
    #[default]
    Free,
    /// Slowed down by tides: its day is longer than it was born with.
    Slowed,
    /// One face always to body `to`: its star, its planet, or a heavy moon (Pluto and Charon).
    Synchronous { to: u32 },
    /// Caught in a spin-orbit resonance on an eccentric orbit: `spin` turns every `orbits`
    /// orbits (Mercury: 3 in 2).
    Resonant { spin: u8, orbits: u8 },
    /// Tides would lock it, but the thermal tides of its thick atmosphere hold it off
    /// (Venus): a slow day, often retrograde.
    AirTides,
}

/// What a body orbits, as its tides see it: its id, mean motion (rad/s), eccentricity and
/// the despin it causes (rad/s per year).
struct Tug {
    to: u32,
    n: f64,
    e: f64,
    rate: f64,
}

/// Spin of a body born at `omega0` (rad/s), after `age_years` of the tides of what it
/// orbits: the spin falls by rate × age until it reaches the orbit's (or the resonant
/// rate). Returns the spin and the rate it turns at now (rad/s, sidereal).
fn spin_after(omega0: f64, age_years: f64, tug: &Tug, solid: bool) -> (Spin, f64) {
    let omega = omega0 - tug.rate * age_years;
    let (spin, orbits) = if solid { resonance(tug.e) } else { (1, 1) };
    let ratio = if solid { spin as f64 / orbits as f64 } else { pseudo_synchronous(tug.e) };
    let target = tug.n * ratio;
    if omega <= target {
        let state = if (spin, orbits) == (1, 1) { Spin::Synchronous { to: tug.to } } else { Spin::Resonant { spin, orbits } };
        return (state, target);
    }
    let state = if omega < omega0 * 0.8 { Spin::Slowed } else { Spin::Free };
    (state, omega)
}

/// Years a moon takes to lock its planet too (both turning one face to the other, like
/// Pluto and Charon), or None if it never will. The planet's spin goes into the moon's
/// orbit, which widens: the angular momentum L = Iω + m√(GMa) is kept, and the pair is
/// locked where Iₙ(a) + m√(GMa) = L, n(a) = √(GM/a³) (Darwin). The moon gets there as
/// tides push it out, da/dt = 3 (k₂/Q) (m/M) (R/a)⁵ n a: from a to a_f it takes
/// (2/13) (Q/3k₂) (M/m) (a_f^13/2 − a^13/2) / (R⁵√(GM)). A light moon (ours) widens
/// far and slowly: tens of billions of years. A heavy one (Charon): a few million.
fn mutual_lock_years(omega: f64, planet_kg: f64, radius_km: f64, density: f64, gas: bool, moon_kg: f64, a_au: f64) -> Option<f64> {
    let (k2, q, alpha) = tidal_response(radius_km, density, gas);
    let (r, a) = (radius_km * 1000.0, a_au * AU_KM * 1000.0);
    let i = alpha * planet_kg * r * r;
    let sgm = (G * (planet_kg + moon_kg)).sqrt();
    let n = |a: f64| sgm / a.powf(1.5);
    // A moon inside the synchronous orbit (Phobos) falls in instead.
    if omega <= n(a) {
        return None;
    }
    let l = i * omega + moon_kg * sgm * a.sqrt();
    let f = |x: f64| i * n(x) + moon_kg * sgm * x.sqrt();
    let (mut lo, mut hi) = (a, a * 2.0);
    while f(hi) < l {
        hi *= 2.0;
        if hi > a * 1e6 {
            return None;
        }
    }
    for _ in 0..80 {
        let mid = (lo * hi).sqrt();
        if f(mid) < l { lo = mid } else { hi = mid }
    }
    let t = 2.0 / 13.0 * q / (3.0 * k2) * planet_kg / moon_kg.max(1.0) * (hi.powf(6.5) - a.powf(6.5)) / (r.powi(5) * sgm);
    Some(t / YEAR_S)
}

/// Strength of a planet's atmospheric thermal tides against the star's gravitational ones,
/// ∝ p·L·a⁴/M² (Leconte et al. 2015): past 3×10⁻³ the atmosphere holds the planet off
/// synchronism. Venus (92 bar): 25. A 1 bar world in the habitable zone: off above
/// about 0.6 solar masses, locked around red dwarfs.
fn air_tides(pressure_bar: f64, luminosity: f64, a_au: f64, star_mass_sun: f64) -> bool {
    pressure_bar * luminosity * a_au.powi(4) / (star_mass_sun * star_mass_sun).max(1e-6) > 3e-3
}

/// Generator temperature for `k` kelvin (inverse of [`kelvin`]).
fn from_kelvin(k: f64) -> f32 {
    let c = k - 273.15;
    (if c < 0.0 {
        c / 45.0
    } else if c < 30.0 {
        c / 30.0
    } else if c < 65.0 {
        1.0 + (c - 30.0) / 35.0
    } else {
        2.0 + (c - 65.0) / 150.0
    }) as f32
}

fn zone_of(s: f64, star: &StarInfo) -> Zone {
    if s > 300.0 {
        Zone::Scorched
    } else if s > 25.0 {
        Zone::Hot
    } else if s > star.s_inner * 1.7 {
        Zone::Warm
    } else if s > star.s_inner {
        Zone::InnerEdge
    } else if s > star.s_outer {
        Zone::Habitable
    } else if s > star.s_outer * 0.35 {
        Zone::Cold
    } else if s > 0.003 {
        Zone::Icy
    } else {
        Zone::Deep
    }
}

// ---------------------------------------------------------------- the system

impl StarSystem {
    /// The system of a seed. `class` asks for a kind of star (`STM`, `STK`, `STG`, `STF`,
    /// `STA`, `STB`, `STO`); none: drawn, red and orange dwarfs and suns most often.
    pub fn generate(seed: u32, class: Option<&str>) -> StarSystem {
        Self::generate_multiple(seed, class, 1)
    }

    /// A system of any kind: a single star four times in five, else most often two suns at the
    /// centre, now and then a binary or ternary of any arrangement, and once in 500 a brown
    /// dwarf (never when a class of star is asked for). The seed decides.
    pub fn random(seed: u32, class: Option<&str>) -> StarSystem {
        let x = Rng::new(seed, 0x57a2).unit();
        if x < 0.80 {
            Self::generate(seed, class)
        } else if x < 0.91 {
            Self::twin_suns(seed, class)
        } else if x < 0.96 {
            Self::generate_multiple(seed, class, 2)
        } else if x < 0.998 {
            Self::generate_multiple(seed, class, 3)
        } else if class.is_none() {
            Self::brown_dwarf(seed)
        } else {
            Self::generate(seed, class)
        }
    }

    /// The system of a seed with `stars` stars (1 to 3). One star: [`Self::generate`].
    pub fn generate_multiple(seed: u32, class: Option<&str>, stars: u8) -> StarSystem {
        Self::draw(seed, class, stars, Layout::Usual)
    }

    /// Two suns at the centre, well apart, and the worlds round both.
    pub fn twin_suns(seed: u32, class: Option<&str>) -> StarSystem {
        Self::draw(seed, class, 2, Layout::TwinSuns)
    }

    /// A brown dwarf and its worlds.
    pub fn brown_dwarf(seed: u32) -> StarSystem {
        Self::draw(seed, None, 1, Layout::BrownDwarf)
    }

    fn draw(seed: u32, class: Option<&str>, stars: u8, layout: Layout) -> StarSystem {
        let mut r = Rng::new(seed, 0x5157);
        let class = class.and_then(Archetype::by_prefix).filter(|a| a.prefix.starts_with("ST"));
        let star_arch = class.unwrap_or_else(|| Archetype::by_prefix(pick(&mut r, STAR_CLASSES)).expect("star archetype"));
        let star_seed = r.next_u32();
        let star_arch = if layout == Layout::BrownDwarf { Archetype::by_prefix("NBR").expect("NBR") } else { star_arch };
        let mut sys = StarSystem {
            format: "system/0".into(),
            name: String::new(),
            seed,
            class: class.map(|a| a.prefix.to_string()),
            multiplicity: stars.clamp(1, 3),
            layout,
            // A brown dwarf's heat depends on its age: known before anything else.
            age_gyr: if layout == Layout::BrownDwarf { log_range(&mut Rng::new(seed, 0xa6e0), 0.2, 6.0) } else { 0.0 },
            metallicity: 0.0,
            bodies: Vec::new(),
            belts: Vec::new(),
            ops: Vec::new(),
            star: StarInfo::default(),
            stars: Vec::new(),
        };
        let mut nr = Rng::new(seed, 0x4a3e);
        let name = make_name(&mut nr, &[]);
        sys.name = name.clone();
        sys.bodies.push(Body {
            id: 0,
            name,
            role: Role::Star,
            parent: None,
            code: planet_code(star_arch, star_seed),
            edited: false,
            orbit: Orbit::default(),
            preset: Preset::default(),
            info: BodyInfo::default(),
        });
        sys.update();
        // (Drawn aside: a single star's system takes nothing from it.)
        if sys.multiplicity > 1 {
            let mut cr = Rng::new(seed, 0xb17a);
            if layout == Layout::TwinSuns { sys.draw_twin(&mut cr) } else { sys.draw_companions(&mut cr) }
            sys.update();
        }
        // A star lives on the main sequence for ~10 Gyr × M^-2.5: massive stars are young.
        if layout != Layout::BrownDwarf {
            sys.age_gyr = range(&mut r, 0.4, sys.star.lifetime_gyr.min(12.0) * 0.9).max(0.02).min(sys.star.lifetime_gyr * 0.9);
        }
        sys.metallicity = (r.unit() + r.unit() + r.unit() - 1.5) as f64 * 0.35 - 0.05;
        sys.form_planets(&mut r);
        sys.update();
        sys
    }

    /// The second sun of [`Layout::TwinSuns`]: not much lighter than the first, and as far from
    /// it as a habitable zone past their reach allows, so the two show apart.
    fn draw_twin(&mut self, r: &mut Rng) {
        let a = self.star.clone();
        let own = self.bodies[0].code.clone();
        let target = a.mass_sun * range(r, 0.55, 1.0);
        let (code, m) = draw_companion(r, target, a.mass_sun).unwrap_or((own, a.mass_sun));
        let radii = (a.radius_sun + dress_star(&mut Preset::from_code(&code).unwrap_or_default()).radius_sun) * SUN_RADIUS_KM / AU_KM;
        let e = rayleigh(r, 0.08).min(0.25);
        let reach = stable_outside(m / (m + a.mass_sun), e);
        let sep = (a.hz_inner / reach * range(r, 0.55, 0.95)).max(radii * 4.0);
        let orbit = Orbit { a: sep, e, i: rayleigh(r, 0.8).min(4.0), node: range(r, 0.0, 360.0), peri: range(r, 0.0, 360.0), m0: range(r, 0.0, 360.0) };
        let b = Body {
            id: self.next_id(),
            name: format!("{} B", self.name),
            role: Role::Star,
            parent: Some(0),
            code,
            edited: false,
            orbit,
            preset: Preset::default(),
            info: BodyInfo::default(),
        };
        self.bodies.push(b);
    }

    /// The companion stars: their masses, then an arrangement whose orbits stay stable with
    /// room for worlds in the habitable zone.
    fn draw_companions(&mut self, r: &mut Rng) {
        let a = self.star.clone();
        let own = self.bodies[0].code.clone();
        let mut drawn = Vec::new();
        for _ in 1..self.multiplicity {
            // Mass ratios are spread evenly, with an excess of near twins.
            let q = if r.chance(0.2) { range(r, 0.9, 1.0) } else { range(r, 0.15, 1.0) };
            drawn.push(draw_companion(r, a.mass_sun * q, a.mass_sun).unwrap_or_else(|| (own.clone(), a.mass_sun)));
        }
        // The second star is the heavier companion.
        drawn.sort_by(|x, y| y.1.total_cmp(&x.1));
        let r_of = |code: &str| dress_star(&mut Preset::from_code(code).unwrap_or_default()).radius_sun * SUN_RADIUS_KM / AU_KM;
        let ra = a.radius_sun * SUN_RADIUS_KM / AU_KM;
        let centre_pair = r.chance(if self.multiplicity == 2 { 0.5 } else { 0.55 });
        // A close pair: apart enough not to touch, nearer than `most`; tides round off the
        // orbits of the closest ones (periods under some ten days).
        let close = |r: &mut Rng, radii: f64, mass: f64, most: f64| {
            let lo = radii * 4.0;
            let sep = log_range(r, lo, most.max(lo * 1.5));
            let days = period_days(sep, mass * SUN_MASS_KG);
            let e = if days < 10.0 { range(r, 0.0, 0.02) } else { rayleigh(r, 0.15).min(0.45) };
            let e = e.min(1.0 - radii * 3.0 / sep);
            Orbit { a: sep, e, i: rayleigh(r, 0.8).min(4.0), node: range(r, 0.0, 360.0), peri: range(r, 0.0, 360.0), m0: range(r, 0.0, 360.0) }
        };
        // A far one: past what its pull would forbid in the habitable zone and a little beyond.
        let wide = |r: &mut Rng, centre: f64, comp: f64, hz_outer: f64| {
            let e = range(r, 0.05, 0.6);
            let lo = hz_outer * 1.6 / stable_inside(comp / (centre + comp), e);
            Orbit {
                a: log_range(r, lo, lo * 40.0),
                e,
                i: rayleigh(r, 8.0).min(28.0),
                node: range(r, 0.0, 360.0),
                peri: range(r, 0.0, 360.0),
                m0: range(r, 0.0, 360.0),
            }
        };
        let place = |sys: &mut StarSystem, letter: char, parent: Option<u32>, code: &str, orbit: Orbit| -> u32 {
            let id = sys.next_id();
            sys.bodies.push(Body {
                id,
                name: format!("{} {letter}", sys.name),
                role: Role::Star,
                parent,
                code: code.to_string(),
                edited: false,
                orbit,
                preset: Preset::default(),
                info: BodyInfo::default(),
            });
            id
        };
        let (b, mb) = drawn[0].clone();
        if centre_pair {
            let orbit = close(r, ra + r_of(&b), a.mass_sun + mb, a.hz_inner * 0.3);
            place(self, 'B', Some(0), &b, orbit);
            self.update();
            if let Some((c, mc)) = drawn.get(1) {
                let orbit = wide(r, a.mass_sun + mb, *mc, self.star.hz_outer);
                place(self, 'C', None, c, orbit);
            }
        } else {
            let far = drawn.iter().map(|d| d.1).sum::<f64>();
            let orbit = wide(r, a.mass_sun, far, a.hz_outer);
            let id = place(self, 'B', None, &b, orbit);
            if let Some((c, mc)) = drawn.get(1) {
                // The two companions, a pair of their own, well inside its stable range.
                let most = (orbit.periapsis() * 0.08).min(6.0);
                let pair = close(r, r_of(&b) + r_of(c), mb + mc, most);
                place(self, 'C', Some(id), c, pair);
            }
        }
    }

    /// A system with only its star, to fill by hand ([`Self::insert_planet`]).
    pub fn empty(seed: u32, class: Option<&str>) -> StarSystem {
        let mut s = StarSystem::generate(seed, class);
        s.apply_op("x*").expect("clearing a system");
        s
    }

    /// The code of a system: seed, star class if asked for, then every change.
    pub fn code(&self) -> String {
        let sys = match (self.layout, self.multiplicity) {
            (Layout::TwinSuns, _) => "SYSC",
            (Layout::BrownDwarf, _) => "SYSN",
            (_, 0 | 1) => "SYS",
            (_, 2) => "SYS2",
            _ => "SYS3",
        };
        let mut c = match &self.class {
            Some(k) => format!("{sys}-{k}-{:08X}", self.seed),
            None => format!("{sys}-{:08X}", self.seed),
        };
        for op in &self.ops {
            c.push('~');
            c.push_str(op);
        }
        c
    }

    /// The system of a code (`SYS-1A2B3C4D`, `SYS-STK-1A2B3C4D`, with its changes after `~`).
    pub fn from_code(code: &str) -> anyhow::Result<StarSystem> {
        let code = code.trim();
        let mut parts = code.split('~');
        let base = parts.next().unwrap_or_default();
        let fields: Vec<&str> = base.split('-').collect();
        let (stars, layout) = match fields.first().map(|f| f.to_ascii_uppercase()).as_deref() {
            Some("SYS") => (1, Layout::Usual),
            Some("SYS2") => (2, Layout::Usual),
            Some("SYS3") => (3, Layout::Usual),
            Some("SYSC") => (2, Layout::TwinSuns),
            Some("SYSN") => (1, Layout::BrownDwarf),
            _ => anyhow::bail!("un code système commence par SYS- (SYS2- : binaire, SYS3- : ternaire, SYSC- : deux soleils au centre, SYSN- : naine brune)"),
        };
        let (class, hex) = match fields.as_slice() {
            [_, hex] => (None, *hex),
            _ if layout == Layout::BrownDwarf => anyhow::bail!("un système de naine brune n'a pas de classe d'étoile : SYSN-1A2B3C4D"),
            [_, class, hex] => {
                let a = Archetype::by_prefix(class).filter(|a| a.prefix.starts_with("ST"));
                (Some(a.ok_or_else(|| anyhow::anyhow!("classe d'étoile inconnue : {class}"))?.prefix), *hex)
            }
            _ => anyhow::bail!("code système illisible : {base}"),
        };
        let seed = u32::from_str_radix(hex, 16).map_err(|_| anyhow::anyhow!("graine invalide : {hex}"))?;
        let mut sys = StarSystem::draw(seed, class, stars, layout);
        for op in parts.filter(|p| !p.is_empty()) {
            sys.apply_op(op)?;
        }
        Ok(sys)
    }

    pub fn to_json(&self) -> String {
        serde_json::to_string_pretty(self).expect("system serialises")
    }

    /// A saved system, as it was (its bodies are read, not drawn again).
    pub fn from_json(s: &str) -> anyhow::Result<StarSystem> {
        let mut sys: StarSystem = serde_json::from_str(s)?;
        anyhow::ensure!(sys.bodies.first().is_some_and(|b| b.role == Role::Star), "système sans étoile");
        sys.update();
        Ok(sys)
    }

    pub fn star_body(&self) -> &Body {
        &self.bodies[0]
    }

    pub fn body(&self, id: u32) -> Option<&Body> {
        self.bodies.iter().find(|b| b.id == id)
    }

    /// Every star, the main one first.
    pub fn star_bodies(&self) -> impl Iterator<Item = &Body> {
        self.bodies.iter().filter(|b| b.role == Role::Star)
    }

    /// A star's own figures ([`Self::star`] has those of the centre as a whole).
    pub fn star_info(&self, id: u32) -> Option<&StarInfo> {
        self.stars.iter().find(|s| s.0 == id).map(|s| &s.1)
    }

    /// The star that forms a close pair with star `id`.
    pub fn partner(&self, id: u32) -> Option<&Body> {
        self.star_bodies().find(|b| b.id != 0 && b.parent == Some(id))
    }

    /// The far companions, each with its own partner if it has one: they go round the centre.
    pub fn far_stars(&self) -> impl Iterator<Item = &Body> {
        self.star_bodies().filter(|b| b.id != 0 && b.parent.is_none())
    }

    /// Whether the worlds go round two stars at once.
    pub fn is_circumbinary(&self) -> bool {
        self.partner(0).is_some()
    }

    /// The stars at the centre, that the worlds go round.
    pub fn central_stars(&self) -> impl Iterator<Item = &Body> {
        self.star_bodies().filter(|b| b.id == 0 || b.parent == Some(0))
    }

    /// Distances (AU) between which a world's orbit is stable among the stars (Holman &
    /// Wiegert 1999): past the close pair's reach, short of the far companion's. 0 and
    /// infinity for a single star.
    pub fn stable_range(&self) -> (f64, f64) {
        let mass = |b: &Body| b.info.mass_kg;
        let m0 = mass(&self.bodies[0]);
        let inner = self.partner(0).map_or(0.0, |b| {
            let m = mass(b);
            b.orbit.a * stable_outside(m.min(m0) / (m + m0).max(1.0), b.orbit.e)
        });
        let centre = m0 + self.partner(0).map_or(0.0, mass);
        let outer = self
            .far_stars()
            .map(|b| {
                let m = mass(b) + self.partner(b.id).map_or(0.0, mass);
                b.orbit.a * stable_inside(m / (m + centre).max(1.0), b.orbit.e)
            })
            .fold(f64::INFINITY, f64::min);
        (inner, outer)
    }

    /// Mean starlight at `a` AU from the centre, Earth = 1, all the stars counted.
    fn light_at(&self, a: f64) -> f64 {
        if self.stars.len() < 2 {
            return self.star.luminosity / (a * a).max(1e-12);
        }
        let centre: f64 = self.central_stars().map(|b| b.info.mass_kg).sum();
        let mut s = 0.0;
        for b in self.star_bodies() {
            let l = self.star_info(b.id).map_or(0.0, |i| i.luminosity);
            // Averaged over both orbits, a star at `d` from the centre gives L / |a² − d²|.
            let far = b.parent.map_or(b.id != 0, |p| p != 0);
            let d2 = if far {
                let host = b.parent.and_then(|p| self.body(p)).unwrap_or(b);
                host.orbit.a.powi(2) * (1.0 - host.orbit.e.powi(2)).sqrt()
            } else {
                let sep = self.partner(0).map_or(0.0, |p| p.orbit.a);
                (sep * (1.0 - b.info.mass_kg / centre.max(1.0))).powi(2)
            };
            s += l / (a * a - d2).abs().max(0.25 * a * a).max(1e-12);
        }
        s
    }

    /// Starlight each star sends to a point (AU) after `days`, Earth = 1: number, flux.
    pub fn starlight(&self, at: [f64; 3], days: f64) -> Vec<(u32, f64)> {
        self.stars
            .iter()
            .map(|(id, i)| {
                let p = self.position(*id, days);
                let d2 = (0..3).map(|k| (p[k] - at[k]).powi(2)).sum::<f64>();
                (*id, i.luminosity / d2.max(1e-12))
            })
            .collect()
    }

    /// Where star `id` stands after `days`: the centre of mass of the stars the worlds go
    /// round is the origin.
    fn star_position(&self, b: &Body, days: f64) -> [f64; 3] {
        let host = b.parent.and_then(|p| self.body(p)).unwrap_or(b);
        let mut at = if host.id == 0 { [0.0; 3] } else { host.orbit.position(host.info.period_days, days) };
        if let Some(p) = self.partner(host.id) {
            // Each on its side of their centre of mass, the lighter one farther.
            let share = p.info.mass_kg / (p.info.mass_kg + host.info.mass_kg).max(1.0);
            let k = if b.id == host.id { -share } else { 1.0 - share };
            let o = p.orbit.position(p.info.period_days, days);
            at = [0, 1, 2].map(|i| at[i] + o[i] * k);
        }
        at
    }

    /// The way a star goes, to draw it: its ellipse and the point it goes round after
    /// `days`. None for a lone central star.
    pub fn star_orbit(&self, id: u32, days: f64) -> Option<(Orbit, [f64; 3])> {
        let b = self.body(id).filter(|b| b.role == Role::Star)?;
        let host = b.parent.and_then(|p| self.body(p)).unwrap_or(b);
        if let Some(p) = self.partner(host.id) {
            let share = p.info.mass_kg / (p.info.mass_kg + host.info.mass_kg).max(1.0);
            let centre = if host.id == 0 { [0.0; 3] } else { host.orbit.position(host.info.period_days, days) };
            let mut o = p.orbit;
            if b.id == host.id {
                o.a *= share;
                o.peri += 180.0;
            } else {
                o.a *= 1.0 - share;
            }
            return Some((o, centre));
        }
        (b.id != 0).then_some((b.orbit, [0.0; 3]))
    }

    /// Planets and dwarfs, outwards.
    pub fn planets(&self) -> impl Iterator<Item = &Body> {
        self.bodies.iter().filter(|b| matches!(b.role, Role::Planet | Role::Dwarf))
    }

    pub fn moons_of(&self, id: u32) -> impl Iterator<Item = &Body> {
        self.bodies.iter().filter(move |b| b.role == Role::Moon && b.parent == Some(id))
    }

    /// Position of a body after `days`, AU, around the star or the close pair's centre (a moon: its planet's position
    /// plus its own offset, at true scale).
    pub fn position(&self, id: u32, days: f64) -> [f64; 3] {
        let Some(b) = self.body(id) else { return [0.0; 3] };
        match b.role {
            Role::Star => self.star_position(b, days),
            Role::Planet | Role::Dwarf => b.orbit.position(b.info.period_days, days),
            Role::Moon => {
                let host = b.parent.map_or([0.0; 3], |h| self.position(h, days));
                let o = self.moon_offset(b, days, 1.0);
                [host[0] + o[0], host[1] + o[1], host[2] + o[2]]
            }
        }
    }

    /// Offset of a moon from its planet after `days`, its orbit scaled by `scale`: in the
    /// plane of the planet's equator, tilted with its axis.
    pub fn moon_offset(&self, b: &Body, days: f64, scale: f64) -> [f64; 3] {
        let mut o = b.orbit;
        o.a *= scale;
        let p = o.position(b.info.period_days, days);
        let tilt = b.parent.and_then(|h| self.body(h)).map_or(0.0, |h| h.preset.rotation.tilt as f64).to_radians();
        // The equator leans about the x axis by the planet's tilt.
        let (s, c) = tilt.sin_cos();
        [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]
    }

    // ------------------------------------------------------------ changes

    /// Applies one change written as in a code. Unknown changes are an error.
    pub fn apply_op(&mut self, op: &str) -> anyhow::Result<()> {
        let hex = |s: &str| u32::from_str_radix(s, 16).map_err(|_| anyhow::anyhow!("graine invalide : {s}"));
        let id = |s: &str| s.parse::<u32>().map_err(|_| anyhow::anyhow!("numéro de corps invalide : {s}"));
        let bad = || anyhow::anyhow!("changement illisible : {op}");
        if op == "x*" {
            self.bodies.retain(|b| b.role == Role::Star);
            self.belts.clear();
        } else if op == "h" {
            // Nothing to draw: every world is dressed with its relief simulated (see dress).
            anyhow::ensure!(!self.is_simulated(), "relief déjà simulé");
        } else if op == "f" {
            anyhow::ensure!(!self.is_faulted(), "failles déjà creusées");
        } else if let Some(s) = op.strip_prefix('+') {
            self.add_planet_inner(hex(s)?).ok_or_else(|| anyhow::anyhow!("plus de place stable pour une planète"))?;
        } else if let Some(rest) = op.strip_prefix('m') {
            let (h, s) = rest.split_once('+').ok_or_else(bad)?;
            self.add_moon_inner(id(h)?, hex(s)?).ok_or_else(|| anyhow::anyhow!("plus de place stable pour une lune"))?;
        } else if let Some(rest) = op.strip_prefix('r') {
            let (b, s) = rest.split_once('+').ok_or_else(bad)?;
            self.regenerate_inner(id(b)?, hex(s)?)?;
        } else if let Some(rest) = op.strip_prefix('x') {
            self.remove_inner(id(rest)?)?;
        } else if let Some(rest) = op.strip_prefix('e') {
            let (b, c) = rest.split_once('=').ok_or_else(bad)?;
            self.set_code_inner(id(b)?, c)?;
        } else if let Some(rest) = op.strip_prefix('p') {
            let (a, c) = rest.split_once('=').ok_or_else(bad)?;
            let a: f64 = a.parse().map_err(|_| bad())?;
            self.insert_planet_inner(c, a)?;
        } else if let Some(rest) = op.strip_prefix('o') {
            let (b, v) = rest.split_once('=').ok_or_else(bad)?;
            let v: Vec<f64> = v.split(',').map(|x| x.parse::<f64>().map_err(|_| bad())).collect::<anyhow::Result<_>>()?;
            anyhow::ensure!(v.len() == 3, "orbite illisible : {op}");
            self.set_orbit_inner(id(b)?, v[0], v[1], v[2])?;
        } else if let Some(rest) = op.strip_prefix('n') {
            let (b, name) = rest.split_once('=').ok_or_else(bad)?;
            self.rename_inner(id(b)?, name)?;
        } else if let Some(rest) = op.strip_prefix('q') {
            let (h, rest) = rest.split_once('@').ok_or_else(bad)?;
            let (a, c) = rest.split_once('=').ok_or_else(bad)?;
            let a: f64 = a.parse().map_err(|_| bad())?;
            self.insert_moon_inner(id(h)?, c, a)?;
        } else {
            return Err(bad());
        }
        self.ops.push(op.to_string());
        self.update();
        if let Some(rest) = op.strip_prefix('o') {
            // Moons that no longer fit around a moved planet (a smaller Hill sphere) go.
            let id = id(rest.split('=').next().unwrap_or_default())?;
            if let Some(host) = self.body(id).filter(|b| matches!(b.role, Role::Planet | Role::Dwarf)).cloned() {
                let (lo, hi) = self.moon_limits(&host);
                let before = self.bodies.len();
                self.bodies.retain(|m| m.parent != Some(id) || (m.orbit.periapsis() >= lo * 0.8 && m.orbit.apoapsis() <= hi * 1.2));
                if self.bodies.len() != before {
                    self.update();
                }
            }
        }
        Ok(())
    }

    /// Whether its worlds have a simulated relief (Terrain::simulation). Codes without that
    /// change keep the look they were shared with.
    pub fn is_simulated(&self) -> bool {
        self.ops.iter().any(|o| o == "h")
    }

    /// The same system with the relief of its worlds simulated (those edited by hand keep
    /// their own setting).
    pub fn simulated(mut self) -> StarSystem {
        if !self.is_simulated() {
            self.apply_op("h").expect("a change that always applies");
        }
        self
    }

    /// Whether the fractures and canyons of its worlds are cut into the relief
    /// (Terrain::faults). A change of its own: systems shared before it, simulated or not,
    /// keep their look.
    pub fn is_faulted(&self) -> bool {
        self.ops.iter().any(|o| o == "f")
    }

    /// The same system with the fractures and canyons of its worlds cut into the relief
    /// (those edited by hand keep their own setting).
    pub fn faulted(mut self) -> StarSystem {
        if !self.is_faulted() {
            self.apply_op("f").expect("a change that always applies");
        }
        self
    }

    /// Adds a planet on a stable orbit left free, drawn from `seed`. Its id, or none when
    /// there is no room left.
    pub fn add_planet(&mut self, seed: u32) -> Option<u32> {
        let before = self.next_id();
        self.apply_op(&format!("+{seed:08X}")).ok()?;
        Some(before)
    }

    /// Adds a moon to a planet, on a stable orbit left free.
    pub fn add_moon(&mut self, host: u32, seed: u32) -> Option<u32> {
        let before = self.next_id();
        self.apply_op(&format!("m{host}+{seed:08X}")).ok()?;
        Some(before)
    }

    /// Draws a body again from `seed`, on the same orbit: what forms there, from scratch.
    /// The star keeps its class.
    pub fn regenerate(&mut self, id: u32, seed: u32) -> anyhow::Result<()> {
        self.apply_op(&format!("r{id}+{seed:08X}"))
    }

    /// Removes a body and its moons (not the star).
    pub fn remove(&mut self, id: u32) -> anyhow::Result<()> {
        self.apply_op(&format!("x{id}"))
    }

    /// Replaces a body by a planet code, as edited by hand (exact codes keep every setting).
    pub fn set_code(&mut self, id: u32, code: &str) -> anyhow::Result<()> {
        self.apply_op(&format!("e{id}={}", code.trim()))
    }

    /// Puts a given planet (code) on an orbit of `a_au` around the star.
    pub fn insert_planet(&mut self, code: &str, a_au: f64) -> anyhow::Result<u32> {
        let id = self.next_id();
        self.apply_op(&format!("p{a_au}={}", code.trim()))?;
        Ok(id)
    }

    /// Puts a given moon (code) on an orbit of `a_km` around a planet.
    pub fn insert_moon(&mut self, host: u32, code: &str, a_km: f64) -> anyhow::Result<u32> {
        let id = self.next_id();
        self.apply_op(&format!("q{host}@{a_km}={}", code.trim()))?;
        Ok(id)
    }

    /// Moves a body to another orbit: semi-major axis (AU, around its star or its planet),
    /// eccentricity, inclination (degrees). It keeps what it is; its climate follows the
    /// light. Moons that no longer fit go. Moving the same body again replaces the last
    /// move in the code.
    pub fn set_orbit(&mut self, id: u32, a_au: f64, e: f64, i_deg: f64) -> anyhow::Result<()> {
        let prefix = format!("o{id}=");
        let op = format!("{prefix}{},{},{}", short_num(a_au), short_num(e), short_num(i_deg));
        if self.ops.last().is_some_and(|o| o.starts_with(&prefix)) {
            // Rebuilt from the code without the last move (moons it dropped come back), as
            // replaying the code will.
            let mut fresh = self.undo().ok_or_else(|| anyhow::anyhow!("code illisible"))?;
            fresh.apply_op(&op)?;
            *self = fresh;
            return Ok(());
        }
        self.apply_op(&op)
    }

    /// Renames a body (the star's name is the system's).
    pub fn rename(&mut self, id: u32, name: &str) -> anyhow::Result<()> {
        let name: String = name.chars().filter(|c| *c != '~' && !c.is_control()).collect();
        let name = name.trim();
        anyhow::ensure!(!name.is_empty(), "nom vide");
        let prefix = format!("n{id}=");
        if self.ops.last().is_some_and(|o| o.starts_with(&prefix)) {
            self.ops.pop();
        }
        self.apply_op(&format!("{prefix}{name}"))
    }

    /// The system as it was before its last change.
    pub fn undo(&self) -> Option<StarSystem> {
        let mut s = self.clone();
        s.ops.pop()?;
        StarSystem::from_code(&s.code()).ok()
    }

    fn set_orbit_inner(&mut self, id: u32, a: f64, e: f64, i: f64) -> anyhow::Result<()> {
        anyhow::ensure!(id != 0, "l'étoile principale ne se déplace pas");
        anyhow::ensure!(a.is_finite() && a > 0.0, "distance invalide");
        let a_min = self.star.radius_sun * SUN_RADIUS_KM / AU_KM * 2.0;
        // Two stars of a pair never touch, even at their nearest.
        let radius = |id: u32| self.star_info(id).map_or(0.0, |s| s.radius_sun * SUN_RADIUS_KM / AU_KM);
        let touching = (radius(id) + radius(self.body(id).and_then(|b| b.parent).unwrap_or(0))) * 1.5 / (1.0 - e.clamp(0.0, 0.95));
        let b = self.bodies.iter_mut().find(|b| b.id == id).ok_or_else(|| anyhow::anyhow!("pas de corps n° {id}"))?;
        let a = if b.role == Role::Star { a.max(touching) } else if b.role == Role::Moon { a } else { a.max(a_min) };
        b.orbit.a = a;
        b.orbit.e = e.clamp(0.0, 0.95);
        b.orbit.i = i.clamp(0.0, 180.0);
        Ok(())
    }

    fn rename_inner(&mut self, id: u32, name: &str) -> anyhow::Result<()> {
        anyhow::ensure!(!name.is_empty() && !name.contains('~'), "nom invalide");
        let b = self.bodies.iter_mut().find(|b| b.id == id).ok_or_else(|| anyhow::anyhow!("pas de corps n° {id}"))?;
        b.name = name.to_string();
        Ok(())
    }

    fn next_id(&self) -> u32 {
        self.bodies.iter().map(|b| b.id).max().unwrap_or(0) + 1
    }

    fn used_names(&self) -> Vec<String> {
        self.bodies.iter().map(|b| b.name.clone()).chain(self.belts.iter().map(|b| b.name.clone())).collect()
    }

    fn new_body(&self, role: Role, parent: Option<u32>, code: String, orbit: Orbit, r: &mut Rng) -> Body {
        Body {
            id: self.next_id(),
            name: make_name(r, &self.used_names()),
            role,
            parent,
            code,
            edited: false,
            orbit,
            preset: Preset::default(),
            info: BodyInfo::default(),
        }
    }

    fn add_planet_inner(&mut self, seed: u32) -> Option<u32> {
        let mut r = Rng::new(seed, 0xadd1);
        let a = self.free_slot(&mut r)?;
        let id = self.place_planet(a, &mut r, &mut Formation::default(), Role::Planet);
        self.update();
        self.draw_moons(id, &mut r);
        Some(id)
    }

    fn add_moon_inner(&mut self, host: u32, seed: u32) -> Option<u32> {
        let mut r = Rng::new(seed, 0x300a);
        let h = self.body(host)?;
        if !matches!(h.role, Role::Planet | Role::Dwarf) {
            return None;
        }
        let (lo, hi) = self.moon_limits(h);
        if hi <= lo {
            return None;
        }
        let mut taken: Vec<f64> = self.moons_of(host).map(|m| m.orbit.a).collect();
        taken.sort_by(f64::total_cmp);
        // Free stretches, at a ratio of 1.5 from the moons already there.
        let mut gaps = Vec::new();
        let mut from = lo;
        for &t in &taken {
            if t / 1.5 > from * 1.05 {
                gaps.push((from, t / 1.5));
            }
            from = from.max(t * 1.5);
        }
        if hi > from * 1.05 {
            gaps.push((from, hi));
        }
        let (glo, ghi) = *gaps.get((r.next_u32() as usize) % gaps.len().max(1))?;
        let a = log_range(&mut r, glo, ghi);
        let rank = taken.iter().filter(|&&t| t < a).count();
        let id = self.place_moon(host, a, rank, false, &mut r);
        Some(id)
    }

    fn regenerate_inner(&mut self, id: u32, seed: u32) -> anyhow::Result<()> {
        let idx = self.bodies.iter().position(|b| b.id == id).ok_or_else(|| anyhow::anyhow!("pas de corps n° {id}"))?;
        let mut r = Rng::new(seed, 0x4e6e);
        let b = self.bodies[idx].clone();
        match b.role {
            Role::Star => {
                let (arch, _) = parse_code(&b.code)?;
                self.bodies[idx].code = planet_code(arch, r.next_u32());
            }
            Role::Planet | Role::Dwarf => {
                let mut f = Formation { giants: self.planets().filter(|p| p.preset.gas.enabled && p.id != id).count(), ..Default::default() };
                self.bodies[idx].code = self.draw_planet_code(id, b.orbit.a, &mut r, &mut f, b.role).1;
            }
            Role::Moon => {
                let host = b.parent.and_then(|h| self.body(h)).cloned().ok_or_else(|| anyhow::anyhow!("lune sans planète"))?;
                let rank = self.moons_of(host.id).filter(|m| m.orbit.a < b.orbit.a).count();
                let prefix = self.draw_moon_kind(&host, rank, false, &mut r);
                let arch = Archetype::by_prefix(prefix).expect("pool prefix");
                self.bodies[idx].code = planet_code(arch, r.next_u32());
            }
        }
        self.bodies[idx].edited = false;
        self.update();
        // Moons that no longer fit (a smaller planet, a smaller Hill sphere) go.
        if matches!(b.role, Role::Planet | Role::Dwarf) {
            let host = self.body(id).cloned().expect("body");
            let (lo, hi) = self.moon_limits(&host);
            self.bodies.retain(|m| m.parent != Some(id) || (m.orbit.periapsis() >= lo * 0.8 && m.orbit.apoapsis() <= hi * 1.2));
        }
        Ok(())
    }

    fn remove_inner(&mut self, id: u32) -> anyhow::Result<()> {
        anyhow::ensure!(id != 0, "l'étoile principale ne peut pas être retirée");
        anyhow::ensure!(self.body(id).is_some(), "pas de corps n° {id}");
        self.bodies.retain(|b| b.id != id && b.parent != Some(id));
        Ok(())
    }

    fn set_code_inner(&mut self, id: u32, code: &str) -> anyhow::Result<()> {
        Preset::from_code(code)?;
        let b = self.bodies.iter_mut().find(|b| b.id == id).ok_or_else(|| anyhow::anyhow!("pas de corps n° {id}"))?;
        b.code = code.to_string();
        b.edited = true;
        Ok(())
    }

    fn insert_planet_inner(&mut self, code: &str, a: f64) -> anyhow::Result<()> {
        Preset::from_code(code)?;
        anyhow::ensure!(a > 0.0, "distance invalide");
        let mut r = Rng::new(self.seed ^ self.next_id().wrapping_mul(0x9e37_79b9), 0x1a5e);
        let orbit = Orbit { a, ..self.draw_orbit(&mut r, false) };
        let p = Preset::from_code(code)?;
        let role = if mass_of(&p).1 < 0.01 * EARTH_MASS_KG { Role::Dwarf } else { Role::Planet };
        let b = self.new_body(role, None, code.to_string(), orbit, &mut r);
        self.bodies.push(b);
        Ok(())
    }

    fn insert_moon_inner(&mut self, host: u32, code: &str, a_km: f64) -> anyhow::Result<()> {
        Preset::from_code(code)?;
        anyhow::ensure!(self.body(host).is_some_and(|h| h.role != Role::Moon && h.role != Role::Star), "pas de planète n° {host}");
        let mut r = Rng::new(self.seed ^ self.next_id().wrapping_mul(0x9e37_79b9), 0x1a5f);
        let orbit = Orbit {
            a: a_km / AU_KM,
            e: rayleigh(&mut r, 0.01).min(0.1),
            i: rayleigh(&mut r, 0.5),
            node: range(&mut r, 0.0, 360.0),
            peri: range(&mut r, 0.0, 360.0),
            m0: range(&mut r, 0.0, 360.0),
        };
        let b = self.new_body(Role::Moon, Some(host), code.to_string(), orbit, &mut r);
        self.bodies.push(b);
        Ok(())
    }

    // ------------------------------------------------------------ formation

    fn draw_orbit(&self, r: &mut Rng, eccentric: bool) -> Orbit {
        let e = if eccentric { range(r, 0.15, 0.45) } else { rayleigh(r, 0.035).min(0.25) };
        Orbit {
            a: 0.0,
            e,
            i: rayleigh(r, 1.4).min(12.0),
            node: range(r, 0.0, 360.0),
            peri: range(r, 0.0, 360.0),
            m0: range(r, 0.0, 360.0),
        }
    }

    /// Whether a brown dwarf stands at the centre (it may have been replaced by hand).
    pub fn is_brown_dwarf(&self) -> bool {
        self.layout == Layout::BrownDwarf && self.bodies[0].preset.gas.enabled
    }

    /// Nearest orbit for a world, AU: scales with the star (sublimation of dust), never inside
    /// it. Worlds of a brown dwarf huddle closer, just clear of its tides' reach.
    fn nearest_orbit(&self) -> f64 {
        let radius = self.star.radius_sun * SUN_RADIUS_KM / AU_KM;
        if self.is_brown_dwarf() { radius * 7.0 } else { (radius * 4.0).max(0.008) }
    }

    /// Lays out the planets from the inner edge of the disc outwards, then belts, dwarfs and
    /// the comet cloud.
    fn form_planets(&mut self, r: &mut Rng) {
        // Among several stars, a margin inside what stays stable (0 and infinity otherwise).
        let (reach, limit) = self.stable_range();
        let (reach, limit) = (reach * 1.15, limit * 0.85);
        let st = self.star.clone();
        let (l, m) = (st.luminosity, st.mass_sun);
        let a_min = self.nearest_orbit();
        // The disc of a brown dwarf is small, and so is its family (TRAPPIST-1, smaller still).
        let brown = self.is_brown_dwarf();
        let a_max = log_range(r, 25.0, 70.0) * m.powf(0.6) * if brown { 0.05 } else { 1.0 };
        let count = [3, 4, 5, 5, 6, 6, 7, 7, 8, 9, 10, 12][(r.next_u32() % 12) as usize];
        let count = if brown { count.min(7) } else { count };
        let mut a = (log_range(r, 0.15, 0.9) * l.sqrt()).max(a_min).max(reach);
        let mut f = Formation::default();
        let mut placed = 0;
        let mut prev_apo = reach / 1.15;
        while placed < count && a < a_max.min(limit) {
            self.place_planet(a, r, &mut f, Role::Planet);
            placed += 1;
            // An eccentric orbit moves out until its periapsis clears the previous apoapsis.
            let nb = self.bodies.last_mut().expect("placed");
            if nb.orbit.periapsis() < prev_apo * 1.15 {
                nb.orbit.a = prev_apo * 1.15 / (1.0 - nb.orbit.e);
                a = nb.orbit.a;
            }
            if nb.orbit.apoapsis() > limit {
                self.bodies.pop();
                break;
            }
            prev_apo = nb.orbit.apoapsis();
            // Next orbit: a stable spacing of K mutual Hill radii, sometimes a wider gap.
            let b = nb.clone();
            let (_, mass, _) = mass_of(&Preset::from_code(&b.code).unwrap_or_default());
            let mu = (2.0 * mass / (3.0 * m * SUN_MASS_KG)).cbrt();
            let k = range(r, 14.0, 28.0);
            let c = (k * mu / 2.0).min(0.6);
            let mut x = ((1.0 + c) / (1.0 - c)).max(1.25) * range(r, 1.0, 1.3);
            if r.chance(0.18) {
                x *= range(r, 1.3, 2.0);
            }
            // Clear of this orbit's apoapsis, with room for the next one's eccentricity.
            x = x.max((1.0 + b.orbit.e) / 0.9 * 1.12);
            a *= x;
        }
        self.update();
        let mut order: Vec<Body> = self.planets().cloned().collect();
        order.sort_by(|p, q| p.orbit.a.total_cmp(&q.orbit.a));

        // The asteroid belt: rubble left where a giant kept a planet from forming.
        let first_giant = order.iter().position(|p| p.preset.gas.enabled && p.orbit.a > st.frost_line * 0.5);
        let mut belt: Option<(f64, f64)> = None;
        if let Some(g) = first_giant.filter(|&g| g > 0) {
            let (inner, outer) = (order[g - 1].orbit.apoapsis() * 1.35, order[g].orbit.periapsis() * 0.72);
            if outer > inner * 1.25 && r.chance(0.85) {
                belt = Some((inner, outer));
            }
        } else if order.len() >= 2 && r.chance(0.35) {
            let best = (1..order.len()).max_by(|&i, &j| {
                let gi = order[i].orbit.periapsis() / order[i - 1].orbit.apoapsis();
                let gj = order[j].orbit.periapsis() / order[j - 1].orbit.apoapsis();
                gi.total_cmp(&gj)
            });
            if let Some(i) = best {
                let (inner, outer) = (order[i - 1].orbit.apoapsis() * 1.35, order[i].orbit.periapsis() * 0.72);
                if outer > inner * 1.25 {
                    belt = Some((inner, outer));
                }
            }
        }
        let mut nr = Rng::new(self.seed, 0x4a3f);
        if let Some((inner, outer)) = belt {
            let name = format!("Ceinture de {}", make_name(&mut nr, &self.used_names()));
            self.belts.push(Belt { name, kind: BeltKind::Rocky, inner, outer, spread: range(r, 4.0, 14.0) });
            // Its largest member, a dwarf planet (Ceres).
            if r.chance(0.6) {
                let a = log_range(r, inner * 1.1, outer * 0.9);
                let code = planet_code(Archetype::by_prefix("AST").expect("AST"), r.next_u32());
                let orbit = Orbit { a, e: range(r, 0.02, 0.12), ..self.draw_orbit(r, false) };
                let b = self.new_body(Role::Dwarf, None, code, orbit, r);
                self.bodies.push(b);
            }
        }

        // The outer belt and its dwarf planets, then a lone wanderer on a long ellipse.
        let edge = order.last().map_or(st.frost_line * 3.0, |p| p.orbit.apoapsis());
        let mut far = edge;
        if r.chance(0.8) {
            let inner = edge * range(r, 1.3, 1.6);
            let outer = inner * range(r, 1.6, 2.4);
            far = outer;
            let name = format!("Disque de {}", make_name(&mut nr, &self.used_names()));
            self.belts.push(Belt { name, kind: BeltKind::Icy, inner, outer, spread: range(r, 8.0, 20.0) });
            for _ in 0..(r.next_u32() % 4) {
                let a = log_range(r, inner * 1.05, outer * 0.95);
                let code = planet_code(Archetype::by_prefix(pick(r, DWARFS)).expect("dwarf"), r.next_u32());
                let orbit = Orbit { a, e: range(r, 0.02, 0.3), i: range(r, 0.0, 22.0), ..self.draw_orbit(r, false) };
                let b = self.new_body(Role::Dwarf, None, code, orbit, r);
                self.bodies.push(b);
            }
        }
        if r.chance(0.35) {
            let a = far * range(r, 1.5, 6.0);
            let code = planet_code(Archetype::by_prefix(pick(r, DWARFS)).expect("dwarf"), r.next_u32());
            let orbit = Orbit { a, e: range(r, 0.55, 0.9), i: range(r, 5.0, 45.0), ..self.draw_orbit(r, false) };
            let b = self.new_body(Role::Dwarf, None, code, orbit, r);
            self.bodies.push(b);
        }
        // The comet cloud, a good part of the way to the next stars.
        let s = m.sqrt();
        let name = format!("Nuage de {}", make_name(&mut nr, &self.used_names()));
        let (inner, outer) = (range(r, 1500.0, 5000.0) * s, (range(r, 40_000.0, 100_000.0) * s).min(95_000.0));
        self.belts.push(Belt { name, kind: BeltKind::Comets, inner, outer: outer.max(inner * 4.0), spread: 90.0 });

        // What the far companion would scatter is gone, and the comets go round all the stars.
        if self.multiplicity > 1 {
            self.bodies.retain(|b| b.role == Role::Star || b.orbit.apoapsis() <= limit);
            let past = self.far_stars().map(|b| b.orbit.apoapsis() * 4.0).fold(0.0, f64::max);
            for b in &mut self.belts {
                if b.kind == BeltKind::Comets {
                    b.inner = b.inner.max(past);
                    b.outer = b.outer.max(b.inner * 4.0);
                } else {
                    b.outer = b.outer.min(limit);
                }
            }
            self.belts.retain(|b| b.outer > b.inner * 1.2);
        }

        // Moons, planet by planet.
        self.update();
        let ids: Vec<u32> = self.planets().map(|p| p.id).collect();
        for id in ids {
            self.draw_moons(id, r);
        }
    }

    /// What forms at `a`: by the light it gets, the frost line and the giants already there.
    /// `free`: the body drawn would not lock after all; no locked kind.
    fn draw_kind(&self, a: f64, r: &mut Rng, f: &mut Formation, role: Role, free: bool) -> &'static str {
        let st = &self.star;
        let s = self.light_at(a);
        let zone = zone_of(s, st);
        let metal = 10f64.powf(1.3 * self.metallicity);
        // A brown dwarf's disc has hardly the matter of one giant.
        let gfac = if self.is_brown_dwarf() { 0.04 } else { (st.mass_sun.powf(0.7) * metal).clamp(0.2, 2.0) };
        if role == Role::Dwarf {
            return if s > 0.05 { "AST" } else { pick(r, DWARFS) };
        }
        // Giants: past the frost line, where ice adds to the cores; rarely migrated inwards.
        if a >= st.frost_line {
            let k = f.beyond_frost;
            f.beyond_frost += 1;
            let base = [0.55, 0.5, 0.4, 0.3, 0.25][k.min(4)];
            if r.chance((base * gfac) as f32) {
                f.giants += 1;
                let ice = a > st.frost_line * 3.5 || (k >= 2 && r.chance(0.55));
                return if ice { pick(r, ICE_GIANT) } else if s < 0.01 { pick(r, &[("GFR", 1.0), ("JOV", 1.0), ("GAZ", 1.0)]) } else { pick(r, GAS_COLD) };
            }
        } else if f.giants == 0 && !f.migrated && r.chance((0.04 * gfac) as f32) {
            f.migrated = true;
            f.giants += 1;
            return match zone {
                Zone::Scorched | Zone::Hot => pick(r, GAS_HOT),
                Zone::Warm | Zone::InnerEdge => pick(r, GAS_WARM),
                _ => pick(r, GAS_COLD),
            };
        }
        // Small airless worlds (Mercury, Mars without air) inside; icy dwarfs far out.
        if a < st.frost_line && r.chance(0.15) {
            return if matches!(zone, Zone::Habitable | Zone::Cold) && r.chance(0.5) { "ROU" } else { "LUN" };
        }
        // Worlds close to a dim star turn one face to it: an Earth born with a 24 h day
        // stands in for the world to come (its own tides are checked once it is drawn).
        let star_kg = st.mass_sun * SUN_MASS_KG;
        let n = std::f64::consts::TAU / (period_days(a, star_kg) * DAY_S);
        let omega0 = std::f64::consts::TAU / (24.0 * 3600.0);
        let tug = Tug { to: 0, n, e: 0.0, rate: despin(star_kg, a, 6371.0, EARTH_MASS_KG, 5.51, false) };
        let locked = !free && matches!(spin_after(omega0, self.age_gyr.max(0.5) * 1e9, &tug, true).0, Spin::Synchronous { .. });
        let hz = st.s_inner.ln() - st.s_outer.ln();
        let x = ((st.s_inner.ln() - s.ln()) / hz).clamp(0.0, 1.0);
        match zone {
            Zone::Scorched => pick(r, SCORCHED),
            Zone::Hot => pick(r, HOT),
            Zone::Warm => pick(r, WARM),
            Zone::InnerEdge if locked => pick(r, LOCKED_WARM),
            Zone::InnerEdge => pick(r, INNER_EDGE),
            Zone::Habitable if locked => pick(r, if x < 0.3 { LOCKED_WARM } else if x < 0.7 { LOCKED_MID } else { LOCKED_COLD }),
            Zone::Habitable if x < 0.3 => pick(r, HZ_WARM),
            Zone::Habitable if x < 0.7 => {
                let k = pick(r, HZ_MID);
                // Now and then a world was built over: an ecumenopolis. Drawn aside, so the
                // rest of the system stays as it was.
                let mut c = r.fork(0xc17e);
                if c.chance(0.03) { if c.chance(0.65) { "ECU" } else { "ECT" } } else { k }
            }
            Zone::Habitable => pick(r, HZ_COLD),
            Zone::Cold => pick(r, COLD),
            Zone::Icy | Zone::Deep => pick(r, ICY),
        }
    }

    /// Code of a world drawn at `a`. A kind made to be locked (one face to its star) is
    /// kept only if the drawn world's own tides lock it; else the world is drawn again
    /// among the free ones.
    fn draw_planet_code(&self, id: u32, a: f64, r: &mut Rng, f: &mut Formation, role: Role) -> (&'static Archetype, String) {
        let f0 = f.clone();
        let mut free = false;
        loop {
            let arch = Archetype::by_prefix(self.draw_kind(a, r, f, role, free)).expect("pool prefix");
            let code = planet_code(arch, r.next_u32());
            if free || !matches!(arch.kind, "TID" | "CAL" | "CHT") {
                return (arch, code);
            }
            let probe = Body {
                id,
                name: String::new(),
                role,
                parent: None,
                code: code.clone(),
                edited: false,
                orbit: Orbit { a, ..Default::default() },
                preset: Preset::default(),
                info: BodyInfo::default(),
            };
            if self.dress(&probe, None).1.locked {
                return (arch, code);
            }
            *f = f0.clone();
            free = true;
        }
    }

    fn place_planet(&mut self, a: f64, r: &mut Rng, f: &mut Formation, role: Role) -> u32 {
        let (arch, code) = self.draw_planet_code(self.next_id(), a, r, f, role);
        // Now and then a giant on an eccentric orbit, stirred by a past encounter.
        let eccentric = arch.kind != "CHA" && matches!(arch.kind, "GAZ" | "JOV" | "NEP") && r.chance(0.12);
        let orbit = Orbit { a, ..self.draw_orbit(r, eccentric) };
        let mut b = self.new_body(role, None, code, orbit, r);
        // Too small to clear its orbit: a dwarf planet (Pluto, Ceres).
        if mass_of(&Preset::from_code(&b.code).unwrap_or_default()).1 < 0.01 * EARTH_MASS_KG {
            b.role = Role::Dwarf;
        }
        let id = b.id;
        self.bodies.push(b);
        id
    }

    /// An orbit free for a new planet: between two planets far enough apart, inside the
    /// first or past the last.
    fn free_slot(&self, r: &mut Rng) -> Option<f64> {
        let mut order: Vec<&Body> = self.planets().filter(|p| p.orbit.e < 0.5).collect();
        order.sort_by(|p, q| p.orbit.a.total_cmp(&q.orbit.a));
        let a_min = self.nearest_orbit() * 1.5;
        let (reach, limit) = self.stable_range();
        let (reach, limit) = (reach * 1.35, limit * 0.7);
        let k = 1.35;
        let mut gaps: Vec<(f64, f64)> = Vec::new();
        let mut from = a_min.max(0.1 * self.star.luminosity.sqrt()).max(reach);
        for p in &order {
            if p.orbit.periapsis() / k > from * 1.02 {
                gaps.push((from, p.orbit.periapsis() / k));
            }
            from = from.max(p.orbit.apoapsis() * k);
        }
        gaps.push((from, from * 3.0));
        for g in &mut gaps {
            g.1 = g.1.min(limit);
        }
        gaps.retain(|g| g.1 > g.0);
        let weights: Vec<f64> = gaps.iter().map(|(lo, hi)| (hi / lo).ln()).collect();
        let total: f64 = weights.iter().sum();
        let mut t = r.unit() as f64 * total;
        for (g, w) in gaps.iter().zip(weights) {
            if t < w {
                return Some(log_range(r, g.0, g.1));
            }
            t -= w;
        }
        gaps.last().map(|g| log_range(r, g.0, g.1))
    }

    /// Range of stable moon orbits around a body, AU: from outside its Roche limit (and
    /// rings) to a third of its Hill sphere.
    pub fn moon_limits(&self, host: &Body) -> (f64, f64) {
        let rp = host.info.radius_km / AU_KM;
        let rings = if host.preset.rings.enabled { host.preset.rings.outer as f64 * rp * 1.25 } else { 0.0 };
        let lo = (host.info.roche_au * 1.3).max(rings).max(rp * 3.0);
        let hi = host.info.hill_au * 0.33;
        // A moon below the synchronous orbit (where it would go round as fast as the planet
        // turns) raises a tide that drags it down onto the planet, as Phobos is falling. A
        // planet turning so slowly that this orbit lies past the stable part of its Hill
        // sphere keeps no moon (Barnes & O'Brien 2002): worlds locked to their star, hot
        // Jupiters, worlds slowed like Venus.
        let hours = host.preset.rotation.period.max(0.1) as f64;
        let sync_au = (G * host.info.mass_kg * (hours * 3600.0 / std::f64::consts::TAU).powi(2)).cbrt() / 1000.0 / AU_KM;
        if host.role != Role::Star && sync_au >= hi && !matches!(host.info.spin, Spin::Synchronous { to } if to != 0) {
            return (lo, 0.0);
        }
        (lo, hi)
    }

    fn draw_moons(&mut self, host: u32, r: &mut Rng) {
        let Some(h) = self.body(host).cloned() else { return };
        let (lo, hi) = self.moon_limits(&h);
        if hi < lo * 1.6 {
            return;
        }
        let me = h.info.mass_kg / EARTH_MASS_KG;
        let kind = parse_code(&h.code).map_or("TER", |(a, _)| a.kind);
        let giant = h.preset.gas.enabled;
        let n = if giant {
            match kind {
                "NEP" => 1 + r.next_u32() % 4,
                "CHA" => r.next_u32() % 2,
                _ => [1, 2, 3, 3, 4, 4, 5, 6][(r.next_u32() % 8) as usize],
            }
        } else if h.role == Role::Dwarf {
            u32::from(r.chance(0.3))
        } else {
            let p1 = (0.12 + 0.3 * me.min(2.0) / 2.0) as f32;
            u32::from(r.chance(p1)) + u32::from(r.chance(p1 * 0.25))
        };
        let mut a = if giant { lo * range(r, 1.1, 2.5) } else { log_range(r, lo * 2.0, (hi * 0.6).max(lo * 2.2)) };
        let mut rank = 0;
        for k in 0..n {
            // The last moon of a giant may be a captured one, far out on a tilted ellipse.
            let irregular = giant && k + 1 == n && n > 2 && r.chance(0.4);
            let at = if irregular { hi * range(r, 0.5, 0.85) } else { a };
            if at > hi {
                break;
            }
            self.place_moon(host, at, rank, irregular, r);
            rank += 1;
            a *= range(r, 1.45, 2.3);
        }
    }

    fn draw_moon_kind(&self, host: &Body, rank: usize, irregular: bool, r: &mut Rng) -> &'static str {
        if irregular {
            return "AST";
        }
        let giant = host.preset.gas.enabled;
        let limit = self.moon_radius_limit(host, false);
        if limit < 450.0 {
            return "AST";
        }
        let t = host.info.t_eq;
        if giant {
            if rank == 0 && r.chance(0.4) {
                return "SOU";
            }
            // A giant in the habitable zone may keep a living moon (captured, or born big).
            if host.info.zone == Zone::Habitable && r.chance(0.3) {
                return pick(r, HZ_MID);
            }
        }
        if t < 170.0 {
            pick(r, ICY_MOONS)
        } else if t < 400.0 {
            pick(r, WARM_MOONS)
        } else {
            pick(r, HOT_MOONS)
        }
    }

    /// Largest radius for a moon of this body, km: a quarter of a rocky planet, half a dwarf,
    /// a twentieth of a giant (Ganymede is 0.04 Jupiter).
    fn moon_radius_limit(&self, host: &Body, living: bool) -> f64 {
        let r = host.info.radius_km;
        if host.preset.gas.enabled {
            if living { (r * 0.09).max(3200.0) } else { (r * 0.045).max(800.0) }
        } else if host.role == Role::Dwarf {
            r * 0.5
        } else {
            r * 0.3
        }
    }

    fn place_moon(&mut self, host: u32, a: f64, rank: usize, irregular: bool, r: &mut Rng) -> u32 {
        let h = self.body(host).cloned().expect("host");
        let prefix = self.draw_moon_kind(&h, rank, irregular, r);
        let arch = Archetype::by_prefix(prefix).expect("pool prefix");
        let code = planet_code(arch, r.next_u32());
        let orbit = if irregular {
            Orbit {
                a,
                e: range(r, 0.15, 0.45),
                i: if r.chance(0.5) { range(r, 130.0, 175.0) } else { range(r, 20.0, 60.0) },
                node: range(r, 0.0, 360.0),
                peri: range(r, 0.0, 360.0),
                m0: range(r, 0.0, 360.0),
            }
        } else {
            Orbit {
                a,
                e: rayleigh(r, 0.01).min(0.08),
                i: rayleigh(r, 0.5).min(5.0),
                node: range(r, 0.0, 360.0),
                peri: range(r, 0.0, 360.0),
                m0: range(r, 0.0, 360.0),
            }
        };
        let b = self.new_body(Role::Moon, Some(host), code, orbit, r);
        let id = b.id;
        self.bodies.push(b);
        id
    }

    // ------------------------------------------------------------ figures and presets

    /// Works out every body again from its code and orbit: the star's figures, presets
    /// adjusted to the system, periods, temperatures, locking. Then sorts the bodies.
    pub fn update(&mut self) {
        let mut star = Preset::from_code(&self.bodies[0].code).unwrap_or_default();
        self.star = if self.layout == Layout::BrownDwarf && star.gas.enabled { dress_brown_dwarf(&mut star, self.age_gyr, self.bodies[0].edited) } else { dress_star(&mut star) };
        star.star.direction = SYSTEM_LIGHT;
        self.bodies[0].preset = star;
        self.stars = vec![(0, self.star.clone())];
        let (rs, ms) = (self.star.radius_sun * SUN_RADIUS_KM, self.star.mass_sun * SUN_MASS_KG);
        self.bodies[0].info = BodyInfo {
            radius_km: rs,
            mass_kg: ms,
            density: self.bodies[0].preset.physical.density as f64,
            ..Default::default()
        };
        self.dress_companions();
        // Planets first: moons need their planet. Then the planets with moons again: their
        // moons' tides slow them too.
        for pass in 0..3 {
            for i in 1..self.bodies.len() {
                if self.bodies[i].role == Role::Star {
                    continue;
                }
                let is_moon = self.bodies[i].role == Role::Moon;
                if is_moon != (pass == 1) {
                    continue;
                }
                if pass == 2 && self.moons_of(self.bodies[i].id).next().is_none() {
                    continue;
                }
                let host = self.bodies[i].parent.and_then(|h| self.body(h)).map(|h| (h.info.clone(), h.preset.gas.enabled, h.role));
                let (p, info) = self.dress(&self.bodies[i], host);
                self.bodies[i].preset = p;
                self.bodies[i].info = info;
            }
        }
        // Moons whose planet is gone go too.
        let ids: Vec<u32> = self.bodies.iter().map(|b| b.id).collect();
        self.bodies.retain(|b| b.parent.is_none_or(|h| ids.contains(&h)));
        self.sort();
        self.name = self.bodies[0].name.clone();
    }

    /// The figures of the companion stars, then those of the centre as a whole.
    fn dress_companions(&mut self) {
        let ids: Vec<usize> = (1..self.bodies.len()).filter(|&i| self.bodies[i].role == Role::Star).collect();
        if ids.is_empty() {
            return;
        }
        for &i in &ids {
            let mut p = Preset::from_code(&self.bodies[i].code).unwrap_or_default();
            let s = dress_star(&mut p);
            p.star.direction = SYSTEM_LIGHT;
            let b = &mut self.bodies[i];
            b.info = BodyInfo {
                radius_km: s.radius_sun * SUN_RADIUS_KM,
                mass_kg: s.mass_sun * SUN_MASS_KG,
                density: p.physical.density as f64,
                star_distance: b.orbit.a,
                ..Default::default()
            };
            b.preset = p;
            self.stars.push((b.id, s));
        }
        let mass = |sys: &StarSystem, id: u32| sys.body(id).map_or(0.0, |b| b.info.mass_kg) + sys.partner(id).map_or(0.0, |b| b.info.mass_kg);
        for &i in &ids {
            let b = &self.bodies[i];
            // A pair by itself, or a far star (with its partner) and the whole centre.
            let total = match b.parent {
                Some(h) => mass(self, h),
                None => mass(self, 0) + mass(self, b.id),
            };
            self.bodies[i].info.period_days = period_days(self.bodies[i].orbit.a, total);
        }
        let centre: Vec<&StarInfo> = self.central_stars().filter_map(|b| self.star_info(b.id)).collect();
        self.star = blend_stars(&centre);
    }

    fn sort(&mut self) {
        let dist = |b: &Body, all: &[Body]| -> (f64, f64) {
            match b.role {
                Role::Star => (-1.0, 0.0),
                Role::Moon => {
                    let h = b.parent.and_then(|h| all.iter().find(|x| x.id == h));
                    (h.map_or(0.0, |h| h.orbit.a), b.orbit.a)
                }
                _ => (b.orbit.a, -1.0),
            }
        };
        let all = self.bodies.clone();
        self.bodies.sort_by(|p, q| {
            let (a, b) = (dist(p, &all), dist(q, &all));
            a.0.total_cmp(&b.0).then(a.1.total_cmp(&b.1)).then(p.id.cmp(&q.id))
        });
    }

    /// A body as it is in this system: lit by its star; sized, spun and warmed by its orbit.
    fn dress(&self, b: &Body, host: Option<(BodyInfo, bool, Role)>) -> (Preset, BodyInfo) {
        let mut p = Preset::from_code(&b.code).unwrap_or_default();
        if !b.edited && self.is_simulated() {
            p = p.simulated();
        }
        if !b.edited && self.is_faulted() {
            p = p.faulted();
        }
        let st = &self.star;
        p.star.color = light_color(st, p.is_city_world());
        p.star.direction = SYSTEM_LIGHT;
        let mut r = Rng::new(p.seed ^ b.id.wrapping_mul(0x2545_f491), 0xd2e5);
        let star_kg = st.mass_sun * SUN_MASS_KG;
        let star_distance = match &host {
            Some((h, _, _)) => h.star_distance,
            None => b.orbit.a,
        };
        let s = self.light_at(star_distance);
        let t_eq = 278.6 * s.powf(0.25) * 0.7f64.powf(0.25);
        if b.role != Role::Star {
            p.star.intensity = star_intensity(s);
        }
        let zone = zone_of(s, st);
        let solid = !p.gas.enabled && !p.stellar.enabled;

        if !b.edited {
            if let Some((h, host_gas, _)) = &host {
                // Moons: no larger than their planet allows, rings never.
                let living = p.atmosphere.enabled && *host_gas;
                let limit = if *host_gas {
                    if living { (h.radius_km * 0.09).max(3200.0) } else { (h.radius_km * 0.045).max(800.0) }
                } else {
                    h.radius_km * 0.3
                };
                if p.physical.radius_km as f64 > limit {
                    p.physical.radius_km = (limit * range(&mut r, 0.55, 1.0)) as f32;
                }
                p.rings.enabled = false;
            } else if solid && p.rings.enabled && !r.chance(0.05) {
                // Rings around rocky worlds are rare.
                p.rings.enabled = false;
            }
            if p.gas.enabled && s > 25.0 {
                // Too hot for ice rings.
                p.rings.enabled = false;
            }
            // Rings settle in the equator's plane: the axial tilt is what opens them.
            if p.rings.enabled {
                p.rings.tilt = range(&mut r, -1.0, 1.0) as f32;
            }
            p.size = apparent_size(p.physical.radius_km);
        }
        let (radius_km, mass_kg, density) = mass_of(&p);

        let (primary_kg, a) = match &host {
            Some((h, _, _)) => (h.mass_kg, b.orbit.a),
            None => (star_kg, b.orbit.a),
        };
        let period = period_days(a, primary_kg + mass_kg);
        let age_years = self.age_gyr * 1e9;
        // Tides: from what it orbits; and a heavy moon may lock its planet (Charon, Pluto).
        let tau_n = |days: f64| std::f64::consts::TAU / (days.max(1e-6) * DAY_S);
        let gas = p.gas.enabled;
        let tug = Tug { to: b.parent.unwrap_or(0), n: tau_n(period), e: b.orbit.e, rate: despin(primary_kg, a, radius_km, mass_kg, density, gas) };
        let omega0 = std::f64::consts::TAU / (p.rotation.period.max(0.5) as f64 * 3600.0);
        let (mut spin, mut omega) = if b.role == Role::Star { (Spin::Free, omega0) } else { spin_after(omega0, age_years, &tug, solid) };
        if host.is_none() && b.role != Role::Star && matches!(spin, Spin::Free | Spin::Slowed) {
            let first = self
                .moons_of(b.id)
                .filter(|m| m.info.mass_kg > 0.0)
                .filter_map(|m| Some((mutual_lock_years(omega, mass_kg, radius_km, density, gas, m.info.mass_kg, m.orbit.a)?, m)))
                .min_by(|x, y| x.0.total_cmp(&y.0));
            if let Some((_, m)) = first.filter(|(t, _)| *t < age_years) {
                spin = Spin::Synchronous { to: m.id };
                omega = tau_n(m.info.period_days);
            }
        }
        // A thick atmosphere warmed by its star holds the planet off synchronism (Venus).
        let pressure = if solid && p.atmosphere.enabled { crate::physics::facts(&p).pressure_bar.unwrap_or(0.0) as f64 } else { 0.0 };
        if host.is_none() && solid && b.role != Role::Star && matches!(spin, Spin::Synchronous { to: 0 } | Spin::Resonant { .. } | Spin::Slowed)
            && omega < omega0 * 0.5 && air_tides(pressure, st.luminosity, a, st.mass_sun)
        {
            spin = Spin::AirTides;
        }
        let lock_gyr = if tug.rate > 0.0 { ((omega0 - tug.n).max(0.0) / tug.rate / 1e9).min(1e6) } else { f64::INFINITY };
        let to_star = host.is_none() && b.role != Role::Star;
        let locked = matches!(spin, Spin::Synchronous { to } if to == tug.to);

        if !b.edited && b.role != Role::Star {
            let hours = (period * 24.0) as f32;
            // Only a world turning one face to its star has a day side and a night side.
            p.climate.tidal = to_star && solid && locked;
            match spin {
                Spin::Synchronous { .. } | Spin::Resonant { .. } => {
                    p.rotation.period = (std::f64::consts::TAU / omega / 3600.0) as f32;
                    // Tides also stand the axis upright (Cassini state); a moon's follows its orbit.
                    p.rotation.tilt = if host.is_some() { (b.orbit.i.min(10.0) * 0.1) as f32 } else if solid { 0.0 } else { range(&mut r, 0.0, 1.5) as f32 };
                }
                Spin::AirTides => {
                    // A slow day of the order of its year, as often backwards as forwards.
                    p.rotation.period = hours * log_range(&mut r, 0.4, 1.6) as f32;
                    if r.chance(0.5) {
                        p.rotation.tilt = 180.0 - p.rotation.tilt.min(10.0);
                    }
                }
                Spin::Slowed | Spin::Free => p.rotation.period = (std::f64::consts::TAU / omega / 3600.0) as f32,
            }
            // A locked world's day side and night side, by how much its air carries the heat
            // round (Cowan & Agol 2011): bare rock, √2·T_eq under the star and a night at
            // 40 K; 1 bar, about 100 K apart (as climate models of such worlds find); thick
            // air, nearly even.
            if p.climate.tidal && matches!(zone, Zone::Warm | Zone::InnerEdge | Zone::Habitable | Zone::Cold) {
                let eps = pressure / (pressure + 1.0);
                let tau = if p.atmosphere.enabled { 0.84 * (p.atmosphere.density.max(0.05) as f64).powf(0.6) } else { 0.0 };
                let t0 = t_eq * (1.0 + 0.75 * tau).powf(0.25);
                let day = t0 * (4.0 * (1.0 - eps) + eps).powf(0.25);
                let night = (t0 * eps.powf(0.25)).max(40.0);
                let c = &mut p.climate;
                c.equator_temperature = from_kelvin(day);
                c.pole_temperature = from_kelvin(night);
            }
            // Warmed or cooled towards what its orbit gives, within its kind's identity.
            if solid && p.atmosphere.enabled && !p.climate.tidal && matches!(zone, Zone::InnerEdge | Zone::Habitable | Zone::Cold) {
                let c = &mut p.climate;
                let mean = kelvin(c.equator_temperature) as f64 + (kelvin(c.pole_temperature) - kelvin(c.equator_temperature)) as f64 / 2.4;
                let tau = 0.84 * (p.atmosphere.density.max(0.05) as f64).powf(0.6);
                let want = t_eq * (1.0 + 0.75 * tau).powf(0.25);
                let d = ((want - mean) / 38.0).clamp(-0.4, 0.4) as f32;
                c.equator_temperature += d;
                c.pole_temperature += d;
            }
        }

        let hill_au = match &host {
            Some(_) => 0.0,
            None => b.orbit.periapsis() * (mass_kg / (3.0 * star_kg)).cbrt(),
        };
        // Roche limit of a fluid moon of density 2.5 (icy rock).
        let roche_au = 2.44 * radius_km * (density / 2.5).max(0.01).cbrt() / AU_KM;
        let info = BodyInfo {
            radius_km,
            mass_kg,
            density,
            period_days: period,
            insolation: s,
            t_eq,
            zone,
            locked,
            spin,
            lock_gyr,
            hill_au,
            star_distance,
            roche_au,
        };
        (p, info)
    }
}

#[derive(Clone, Default)]
struct Formation {
    beyond_frost: usize,
    giants: usize,
    migrated: bool,
}

/// Colour of a star's light on its worlds, softened as an eye (or a camera) adapts to it: red
/// dwarfs light their worlds orange, not blood red. City worlds (`exact`) get
/// the very light of the star: that of a black body, without what `blackbody` adds for the classes to read apart.
pub fn light_color(star: &StarInfo, exact: bool) -> Rgb {
    srgb(if exact { star.color.map(|v| v.powf(1.0 / 1.5)) } else { star.color.map(|v| 0.45 + 0.55 * v) })
}

/// Brightness of the starlight on a body receiving `insolation` (Earth = 1), as the renderer
/// takes it (the default preset's 10 is the Earth's sun). Softened, as an eye or a camera
/// adapts to it, so a world near its star glares and one far out lies in a dim light, yet
/// still shows.
pub fn star_intensity(insolation: f64) -> f32 {
    (10.0 * insolation.max(0.0).powf(0.35).clamp(0.15, 4.0)) as f32
}

/// Kind of a body for display: "monde", "lune de X", "planète naine", "errante"...
pub fn role_label(sys: &StarSystem, b: &Body) -> String {
    match b.role {
        Role::Star if b.id == 0 && sys.is_brown_dwarf() => "naine brune".into(),
        Role::Star if sys.star_bodies().nth(1).is_none() => "étoile".into(),
        Role::Star if b.id == 0 => "étoile principale".into(),
        Role::Star => "étoile compagne".into(),
        Role::Planet => {
            if b.preset.gas.enabled {
                "géante".into()
            } else {
                "monde".into()
            }
        }
        Role::Dwarf if b.orbit.e > 0.5 => "errante".into(),
        Role::Dwarf => "planète naine".into(),
        Role::Moon => {
            let host = b.parent.and_then(|h| sys.body(h)).map_or("?", |h| h.name.as_str());
            let de = if host.starts_with(['A', 'E', 'I', 'O', 'U', 'Y']) { "d'" } else { "de " };
            format!("lune {de}{host}")
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A city world is lit by the black body its star is, the others by a softened colour.
    #[test]
    fn cities_get_the_light_of_their_star() {
        let red = [1.0, 0.25, 0.04];
        let st = StarInfo { color: red.map(|v: f32| v.powf(1.5)), ..StarInfo::default() };
        let near = |c: Rgb| c.linear().iter().zip(red).all(|(a, b)| (a - b).abs() < 0.01);
        assert!(near(light_color(&st, true)) && !near(light_color(&st, false)));
    }

    fn same(a: &str, b: &str) {
        for (k, (x, y)) in a.lines().zip(b.lines()).enumerate() {
            assert_eq!(x, y, "ligne {k}");
        }
        assert_eq!(a.lines().count(), b.lines().count());
    }

    #[test]
    fn same_code_same_system() {
        for seed in [1u32, 42, 0xdead_beef, 7] {
            let a = StarSystem::generate(seed, None).to_json();
            let b = StarSystem::generate(seed, None).to_json();
            assert_eq!(a, b);
        }
    }

    #[test]
    fn sun_like_star_has_the_sun_habitable_zone() {
        let mut p = Preset::generate(Archetype::by_prefix("STG").unwrap(), 1);
        p.stellar.temperature = 5772.0;
        let s = dress_star(&mut p);
        assert!((s.luminosity - 1.0).abs() < 0.01);
        assert!((s.hz_inner - 0.95).abs() < 0.03, "{}", s.hz_inner);
        assert!((s.hz_outer - 1.67).abs() < 0.05, "{}", s.hz_outer);
    }

    #[test]
    fn orbits_are_stable_and_moons_fit() {
        for seed in 0..60u32 {
            let sys = StarSystem::generate(seed, None);
            let mut pl: Vec<&Body> = sys.bodies.iter().filter(|b| b.role == Role::Planet).collect();
            pl.sort_by(|a, b| a.orbit.a.total_cmp(&b.orbit.a));
            for w in pl.windows(2) {
                assert!(w[1].orbit.periapsis() > w[0].orbit.apoapsis(), "{} : orbites croisées {} / {}", sys.code(), w[0].name, w[1].name);
            }
            for m in sys.bodies.iter().filter(|b| b.role == Role::Moon) {
                let h = sys.body(m.parent.unwrap()).unwrap();
                assert!(m.orbit.a < h.info.hill_au * 0.5, "{} : {} hors de la sphère de Hill", sys.code(), m.name);
                assert!(m.orbit.a > h.info.roche_au, "{} : {} sous la limite de Roche", sys.code(), m.name);
                assert!(m.info.radius_km < h.info.radius_km, "{} : {} plus grande que sa planète", sys.code(), m.name);
            }
            assert!(sys.bodies[0].role == Role::Star);
        }
    }

    #[test]
    fn changes_round_trip_through_the_code() {
        let mut s = StarSystem::generate(0x2c4d2c02, None);
        let id = s.add_planet(0xcafe).expect("room for a planet");
        let p = s.planets().next().unwrap().id;
        s.add_moon(p, 0x77);
        s.regenerate(id, 5).unwrap();
        let last = s.planets().last().unwrap().id;
        s.remove(last).unwrap();
        let again = StarSystem::from_code(&s.code()).unwrap();
        same(&again.to_json(), &s.to_json());
        let back = StarSystem::from_json(&s.to_json()).unwrap();
        same(&back.to_json(), &s.to_json());
    }

    #[test]
    fn moves_and_names_round_trip_through_the_code() {
        let mut s = StarSystem::generate(0x2c4d2c02, None);
        let p = s.planets().next().unwrap().id;
        s.set_orbit(p, 0.73, 0.02, 1.5).unwrap();
        s.set_orbit(p, 0.81, 0.02, 1.5).unwrap();
        s.rename(p, "Nouvelle Terre").unwrap();
        assert_eq!(s.ops.len(), 2, "{:?}", s.ops);
        let b = s.body(p).unwrap();
        assert!((b.orbit.a - 0.81).abs() < 1e-9 && b.name == "Nouvelle Terre");
        let again = StarSystem::from_code(&s.code()).unwrap();
        same(&again.to_json(), &s.to_json());
        let before = s.undo().unwrap();
        assert_eq!(before.ops.len(), 1);
        assert!(before.body(p).unwrap().name != "Nouvelle Terre");
    }

    #[test]
    fn simulated_systems_keep_their_worlds() {
        let old = StarSystem::generate(0x2c4d2c02, None);
        assert!(old.bodies.iter().all(|b| b.preset.terrain.simulation == 0.0));
        let mut new = old.clone().simulated();
        for (a, b) in old.bodies.iter().zip(&new.bodies) {
            let mut p = b.preset.clone();
            assert_eq!(p.terrain.simulation > 0.0, p.can_simulate());
            p.terrain.simulation = 0.0;
            assert_eq!(p.to_json(), a.preset.to_json());
        }
        new.add_planet(0xcafe);
        same(&StarSystem::from_code(&new.code()).unwrap().to_json(), &new.to_json());
    }

    #[test]
    fn faulted_systems_keep_their_worlds() {
        let old = StarSystem::generate(0x2c4d2c02, None).simulated();
        assert!(old.bodies.iter().all(|b| !b.preset.terrain.faults));
        let mut new = old.clone().faulted();
        for (a, b) in old.bodies.iter().zip(&new.bodies) {
            let mut p = b.preset.clone();
            assert_eq!(p.terrain.faults, p.can_simulate());
            p.terrain.faults = false;
            assert_eq!(p.to_json(), a.preset.to_json());
        }
        new.add_planet(0xcafe);
        same(&StarSystem::from_code(&new.code()).unwrap().to_json(), &new.to_json());
    }

    #[test]
    fn multiple_systems_are_stable_and_round_trip() {
        let (mut close, mut wide, mut hz) = (0, 0, 0);
        for seed in 0..120u32 {
            let seed = seed.wrapping_mul(2_654_435_761);
            for n in [2u8, 3] {
                let s = StarSystem::generate_multiple(seed, None, n).simulated().faulted();
                let code = s.code();
                assert!(code.starts_with(&format!("SYS{n}-")), "{code}");
                assert_eq!(s.star_bodies().count(), n as usize, "{code}");
                same(&StarSystem::from_code(&code).unwrap().to_json(), &s.to_json());
                same(&StarSystem::from_json(&s.to_json()).unwrap().to_json(), &s.to_json());
                if s.is_circumbinary() { close += 1 } else { wide += 1 }
                let (lo, hi) = s.stable_range();
                assert!(hi > s.star.hz_outer && lo < s.star.hz_inner * 1.2, "{code} : zone habitable instable ({lo} – {hi}, {})", s.star.hz_inner);
                assert!(s.planets().count() > 0, "{code} : aucun monde");
                for p in s.planets() {
                    assert!(p.orbit.periapsis() > lo && p.orbit.apoapsis() < hi, "{code} : {} hors du domaine stable", p.name);
                    hz += usize::from(p.info.zone == Zone::Habitable);
                }
                for b in s.star_bodies().skip(1) {
                    assert!(b.info.mass_kg <= s.bodies[0].info.mass_kg * 1.000_001, "{code} : compagne plus lourde");
                    let host = s.body(b.parent.unwrap_or(0)).unwrap();
                    assert!(b.orbit.periapsis() * AU_KM > 2.0 * (b.info.radius_km + host.info.radius_km), "{code} : étoiles en contact");
                    assert!(b.info.period_days > 0.0);
                }
                // The centre of mass of the stars the worlds go round stays at the origin.
                for d in [0.0, 13.7, 4000.0] {
                    for k in 0..3 {
                        let m: f64 = s.central_stars().map(|b| b.info.mass_kg * s.position(b.id, d)[k]).sum();
                        let m0: f64 = s.central_stars().map(|b| b.info.mass_kg).sum();
                        assert!((m / m0).abs() < 1e-9, "{code}");
                    }
                }
            }
        }
        println!("paires au centre {close}, compagnes lointaines {wide}, mondes en zone habitable {hz}");
        assert!(close > 50 && wide > 50 && hz > 50);
    }

    #[test]
    fn twin_suns_stand_apart_with_their_worlds_round_both() {
        for seed in 0..150u32 {
            let class = [None, None, Some("STM"), Some("STG"), Some("STO")][seed as usize % 5];
            let s = StarSystem::twin_suns(seed.wrapping_mul(2_654_435_761), class).simulated().faulted();
            let code = s.code();
            assert!(code.starts_with("SYSC-") && s.is_circumbinary() && s.far_stars().next().is_none(), "{code}");
            same(&StarSystem::from_code(&code).unwrap().to_json(), &s.to_json());
            same(&StarSystem::from_json(&s.to_json()).unwrap().to_json(), &s.to_json());
            let b = s.partner(0).unwrap();
            let radii = s.stars.iter().map(|x| x.1.radius_sun).sum::<f64>() * SUN_RADIUS_KM / AU_KM;
            assert!(b.orbit.periapsis() > radii * 2.0, "{code} : étoiles en contact");
            assert!(b.info.mass_kg <= s.bodies[0].info.mass_kg * 1.000_001, "{code}");
            let lo = s.stable_range().0;
            assert!(lo < s.star.hz_inner * 1.2, "{code} : zone habitable instable");
            assert!(s.planets().count() > 0, "{code} : aucun monde");
            assert!(s.planets().all(|p| p.orbit.periapsis() > lo), "{code}");
        }
    }

    #[test]
    fn brown_dwarfs_glow_and_keep_worlds() {
        let mut hz = 0;
        for seed in 0..150u32 {
            let mut s = StarSystem::brown_dwarf(seed.wrapping_mul(2_654_435_761)).simulated().faulted();
            let code = s.code();
            assert!(code.starts_with("SYSN-") && s.is_brown_dwarf(), "{code}");
            same(&StarSystem::from_code(&code).unwrap().to_json(), &s.to_json());
            same(&StarSystem::from_json(&s.to_json()).unwrap().to_json(), &s.to_json());
            assert!((0.012..0.08).contains(&s.star.mass_sun) && s.star.temperature <= 2400.0 && s.star.luminosity < 1e-3, "{code}");
            assert!(s.planets().count() > 0, "{code} : aucun monde");
            for p in s.planets() {
                assert!(p.orbit.periapsis() * AU_KM > s.bodies[0].info.radius_km * 4.0, "{code} : {}", p.name);
                assert!(p.info.mass_kg < s.bodies[0].info.mass_kg * 0.5, "{code} : {}", p.name);
                hz += usize::from(p.info.zone == Zone::Habitable);
            }
            s.regenerate(0, seed).unwrap();
            s.add_planet(0xcafe);
            same(&StarSystem::from_code(&s.code()).unwrap().to_json(), &s.to_json());
        }
        println!("mondes en zone habitable {hz}");
        assert!(hz > 10);
        assert!(StarSystem::from_code("SYSN-STG-00000001").is_err());
    }

    #[test]
    fn random_systems_are_mostly_single() {
        let (mut single, mut centre, mut far, mut brown) = (0, 0, 0, 0);
        let n = 4000;
        for seed in 0..n as u32 {
            let s = StarSystem::random(seed.wrapping_mul(2_654_435_761), None);
            if s.is_brown_dwarf() { brown += 1 } else if s.is_circumbinary() { centre += 1 } else if s.multiplicity > 1 { far += 1 } else { single += 1 }
        }
        println!("simples {single}, deux soleils au centre {centre}, compagne lointaine {far}, naines brunes {brown}");
        assert!(single > n * 3 / 4 && centre > far * 2 && (1..n / 200).contains(&brown));
    }

    #[test]
    fn companions_can_be_moved_and_removed() {
        for seed in 0..20u32 {
            let mut s = StarSystem::generate_multiple(seed, Some("STG"), 3);
            let c = s.star_bodies().nth(1).unwrap().clone();
            s.set_orbit(c.id, c.orbit.a * 1.2, c.orbit.e, 2.0).unwrap();
            assert!((s.body(c.id).unwrap().orbit.a / c.orbit.a - 1.2).abs() < 1e-4);
            s.add_planet(0xcafe);
            same(&StarSystem::from_code(&s.code()).unwrap().to_json(), &s.to_json());
            s.remove(c.id).unwrap();
            assert!(s.body(c.id).is_none() && s.remove(0).is_err());
            same(&StarSystem::from_code(&s.code()).unwrap().to_json(), &s.to_json());
        }
    }

    /// The mean light of a pair, as worked out, against its light followed over the orbits.
    #[test]
    fn mean_light_of_several_stars() {
        for seed in 0..12u32 {
            let s = StarSystem::generate_multiple(seed, Some("STK"), 2 + (seed % 2) as u8);
            let a = s.star.hz_outer;
            let n = 4000;
            let mean = (0..n)
                .map(|k| {
                    let t = k as f64 * 0.618_033_988_7 * std::f64::consts::TAU;
                    let days = k as f64 * 1234.567;
                    s.starlight([a * t.cos(), a * t.sin(), 0.0], days).iter().map(|x| x.1).sum::<f64>()
                })
                .sum::<f64>()
                / n as f64;
            assert!((mean / s.light_at(a) - 1.0).abs() < 0.04, "{} : {mean} / {}", s.code(), s.light_at(a));
        }
    }

    #[test]
    fn single_stars_have_no_companions() {
        let s = StarSystem::generate(0x2c4d2c02, None);
        assert_eq!(s.star_bodies().count(), 1);
        assert_eq!(s.stable_range(), (0.0, f64::INFINITY));
        assert_eq!(s.position(0, 12.0), [0.0; 3]);
        assert!(!s.to_json().contains("multiplicity"));
        assert!(StarSystem::from_code("SYS4-00000001").is_err());
    }

    #[test]
    fn hand_made_systems_in_a_few_lines() {
        let mut s = StarSystem::empty(42, Some("STG"));
        let terre = s.insert_planet("TER-00000001", 1.0).unwrap();
        s.insert_moon(terre, "LUN-00000002", 384_400.0).unwrap();
        assert_eq!(s.planets().count(), 1);
        assert_eq!(s.moons_of(terre).count(), 1);
        assert_eq!(StarSystem::from_code(&s.code()).unwrap().to_json(), s.to_json());
        let t = s.body(terre).unwrap();
        assert!((t.info.period_days - 365.25).abs() < 40.0, "{}", t.info.period_days);
    }

    #[test]
    fn worlds_follow_the_light() {
        let mut hz = 0;
        for seed in 0..80u32 {
            let sys = StarSystem::generate(seed, Some("STG"));
            for b in sys.planets() {
                let kind = crate::physics::kind_of(&b.preset).0;
                if matches!(b.info.zone, Zone::Scorched | Zone::Hot) {
                    assert!(!matches!(kind, "TER" | "OCE" | "JUN" | "ATO" | "MAR" | "GLA"), "{} : {} {kind} trop près", sys.code(), b.name);
                }
                if matches!(b.info.zone, Zone::Icy | Zone::Deep) {
                    assert!(!matches!(kind, "LAV" | "FOU" | "CAL" | "CHT" | "VEN" | "JUN"), "{} : {} {kind} trop loin", sys.code(), b.name);
                }
                if b.info.zone == Zone::Habitable && !b.preset.gas.enabled {
                    hz += 1;
                }
            }
        }
        assert!(hz > 10, "trop peu de mondes dans la zone habitable : {hz}");
    }

    /// The tides of the real Solar System, body by body (radius km, mass kg, density,
    /// day it was born with in hours), checked against what is seen.
    #[test]
    fn tides_of_the_solar_system() {
        let sun = SUN_MASS_KG;
        let (earth, jupiter, saturn) = (EARTH_MASS_KG, 1.898e27, 5.683e26);
        let age = 4.57e9;
        let spin = |p0_h: f64, a_au: f64, e: f64, primary: f64, r_km: f64, m: f64, d: f64, gas: bool, moons: &[(f64, f64, u32)]| {
            let n = std::f64::consts::TAU / (period_days(a_au, primary + m) * DAY_S);
            let tug = Tug { to: 0, n, e, rate: despin(primary, a_au, r_km, m, d, gas) };
            let (s, omega) = spin_after(std::f64::consts::TAU / (p0_h * 3600.0), age, &tug, !gas);
            for &(mk, ak, id) in moons {
                if mutual_lock_years(omega, m, r_km, d, gas, mk, ak).is_some_and(|t| t < age) {
                    return Spin::Synchronous { to: id };
                }
            }
            s
        };
        let km = |x: f64| x / AU_KM;
        // Mercury: caught in 3:2 by its eccentric orbit.
        assert_eq!(spin(12.0, 0.387, 0.2056, sun, 2440.0, 3.30e23, 5.43, false, &[]), Spin::Resonant { spin: 3, orbits: 2 });
        // The Earth turns freely, its day lengthened by the Moon and the Sun.
        let moon = (7.35e22, km(384_400.0), 1);
        assert!(matches!(spin(12.0, 1.0, 0.017, sun, 6371.0, earth, 5.51, false, &[moon]), Spin::Free | Spin::Slowed));
        // The Moon, Io, Callisto, Titan and far Iapetus all show one face to their planet.
        assert!(matches!(spin(12.0, km(384_400.0), 0.055, earth, 1737.0, 7.35e22, 3.34, false, &[]), Spin::Synchronous { to: 0 }));
        assert!(matches!(spin(12.0, km(421_700.0), 0.004, jupiter, 1822.0, 8.93e22, 3.53, false, &[]), Spin::Synchronous { to: 0 }));
        assert!(matches!(spin(12.0, km(1_882_700.0), 0.007, jupiter, 2410.0, 1.08e23, 1.83, false, &[]), Spin::Synchronous { to: 0 }));
        assert!(matches!(spin(12.0, km(1_221_870.0), 0.029, saturn, 2575.0, 1.345e23, 1.88, false, &[]), Spin::Synchronous { to: 0 }));
        assert!(matches!(spin(12.0, km(3_560_820.0), 0.028, saturn, 735.0, 1.806e21, 1.09, false, &[]), Spin::Synchronous { to: 0 }));
        // Pluto turns one face to Charon.
        assert_eq!(spin(12.0, 39.5, 0.25, sun, 1188.0, 1.303e22, 1.85, false, &[(1.586e21, km(19_591.0), 9)]), Spin::Synchronous { to: 9 });
        // The Moon will only lock the Earth in tens of billions of years.
        let t = mutual_lock_years(std::f64::consts::TAU / 86_164.0, earth, 6371.0, 5.51, false, 7.35e22, km(384_400.0)).unwrap();
        assert!(t > 2e10 && t < 2e11, "{t:e}");
        // Jupiter spins on, a hot Jupiter at 0.05 AU is locked.
        assert_eq!(spin(10.0, 5.2, 0.049, sun, 69_911.0, jupiter, 1.33, true, &[]), Spin::Free);
        assert!(matches!(spin(10.0, 0.05, 0.0, sun, 69_911.0, jupiter, 1.33, true, &[]), Spin::Synchronous { to: 0 }));
        // Venus: its tides alone nearly stop it; its 92 bar of air hold it off.
        assert!(air_tides(92.0, 1.0, 0.723, 1.0));
        // A 1 bar world of a red dwarf's habitable zone is locked; around the Sun it is not.
        assert!(matches!(spin(24.0, 0.1, 0.0, 0.3 * sun, 6371.0, earth, 5.51, false, &[]), Spin::Synchronous { to: 0 }));
        assert!(!air_tides(1.0, 0.012, 0.1, 0.3));
        assert!(air_tides(1.0, 1.0, 1.0, 1.0));
    }

    /// In generated systems, a world shows a hot face to its star exactly when its tides lock
    /// it there, and moons never do.
    #[test]
    fn locked_worlds_follow_their_tides() {
        let (mut locked, mut resonant, mut mutual) = (0, 0, 0);
        for seed in 0..300u32 {
            let s = StarSystem::generate(seed.wrapping_mul(2_654_435_761), None);
            for b in s.bodies.iter().filter(|b| b.role != Role::Star) {
                let solid = !b.preset.gas.enabled && !b.preset.stellar.enabled;
                let to_star = b.role != Role::Moon && solid && b.info.spin == (Spin::Synchronous { to: 0 });
                assert_eq!(b.preset.climate.tidal, to_star, "{} {} {:?}", s.code(), b.code, b.info.spin);
                if let Ok((arch, _)) = parse_code(&b.code) {
                    if b.role != Role::Moon && matches!(arch.kind, "TID" | "CAL" | "CHT") {
                        assert!(to_star, "{} {} : monde verrouillé libre ({:?})", s.code(), b.code, b.info.spin);
                    }
                }
                locked += usize::from(to_star);
                resonant += usize::from(matches!(b.info.spin, Spin::Resonant { .. }));
                mutual += usize::from(b.role != Role::Moon && matches!(b.info.spin, Spin::Synchronous { to } if to != 0));
            }
        }
        println!("verrouillés {locked}, en résonance {resonant}, synchrones avec leur lune {mutual}");
        assert!(locked > 50);
    }
}
