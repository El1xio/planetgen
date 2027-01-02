//! What is set by hand, sort of object by sort of object (key K of the app): how bright, how lit by night, how
//! coloured, how warm. `reglages-objets.json`, at the root of the repository, is built into the program; the one
//! beside it, which holds what was set since, is laid over. The shaders read a table of them (touches.wgsl).
//!
//! A key is `world/kind/matter`: the letters of the world's code, the column of the table, its row. `*` stands for all of
//! the kinds, or for all of the matters.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use planetgen_core::{BIOTAS, Preset};

use crate::{flora, town::seek};

/// The name of the file, in the repository and beside the program.
pub const FILE: &str = "reglages-objets.json";
const BUILT_IN: &str = include_str!("../../../reglages-objets.json");

/// Columns and rows of the table (touches.wgsl): a city's kinds, then the land, the lamps of the towers, the plants.
const KINDS: usize = 176;
const ROWS: usize = 96;
pub(crate) const BYTES: u64 = (KINDS * ROWS * 16) as u64;
const LAND: usize = 150;
const TOWER_LAMPS: usize = 151;
const PLANTS: usize = 160;
const _: () = assert!(crate::flora_city::CITY_KINDS <= LAND);
/// The matter of the lamps of the shops and of the streets, told apart by their tint from this row on.
const BULBS: usize = 64;

/// One setting; as it is when nothing is changed by default.
#[derive(Clone, Debug, PartialEq, serde::Serialize, serde::Deserialize)]
#[serde(default)]
pub struct Touch {
    /// For who reads the file.
    pub nom: String,
    /// So many times what it gives by itself, which depends on where it stands.
    pub luminance: f32,
    pub nuit: f32,
    pub saturation: f32,
    /// Of its light, kelvins: `WHITE` leaves it as it is.
    pub temperature: f32,
}
impl Default for Touch {
    fn default() -> Self {
        Touch { nom: String::new(), luminance: 1.0, nuit: 1.0, saturation: 1.0, temperature: Self::WHITE }
    }
}
impl Touch {
    /// The most of luminance and of the light by night.
    pub const MOST: f32 = 5.0;
    /// The most of colour.
    pub const VIVID: f32 = 3.0;
    pub const WHITE: f32 = 6500.0;
    pub const KELVINS: std::ops::RangeInclusive<f32> = 2000.0..=15000.0;

    pub fn is_neutral(&self) -> bool {
        [self.luminance, self.nuit, self.saturation, self.temperature] == [1.0, 1.0, 1.0, Self::WHITE]
    }
    fn sound(mut self) -> Self {
        let k = |v: f32, least: f32, most: f32, usual: f32| if v.is_finite() { v.clamp(least, most) } else { usual };
        self.luminance = k(self.luminance, 0.0, Self::MOST, 1.0);
        self.nuit = k(self.nuit, 0.0, Self::MOST, 1.0);
        self.saturation = k(self.saturation, 0.0, Self::VIVID, 1.0);
        self.temperature = k(self.temperature, *Self::KELVINS.start(), *Self::KELVINS.end(), Self::WHITE);
        self
    }
    /// How much redder than white, in steps that look even: of 78 mireds each (`by_hand` in touches.wgsl).
    fn warmth(&self) -> f32 {
        (1e6 / self.temperature - 1e6 / Self::WHITE) / 78.0
    }
}

/// All that is set by hand.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Touches(pub BTreeMap<String, Touch>);

impl Touches {
    /// One that makes no sense is left out, not the others with it.
    pub fn read(text: &str) -> Option<Self> {
        let all: BTreeMap<String, serde_json::Value> = serde_json::from_str(text).ok()?;
        Some(Touches(all.into_iter().filter_map(|(k, v)| Some((k, serde_json::from_value::<Touch>(v).ok()?.sound()))).collect()))
    }

    pub fn write(&self) -> String {
        serde_json::to_string_pretty(&self.0).expect("plain numbers") + "\n"
    }

    /// The file beside the program.
    pub fn file() -> Option<PathBuf> {
        Some(std::env::current_exe().ok()?.parent()?.join(FILE))
    }

    /// What that file holds alone; an error if it is there and cannot be read.
    pub fn beside(file: &Path) -> Result<Self, String> {
        match std::fs::read_to_string(file) {
            Ok(text) => Self::read(&text).ok_or_else(|| format!("{} n'est pas lisible", file.display())),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(Self::default()),
            Err(e) => Err(format!("{} : {e}", file.display())),
        }
    }

    /// Those of the program, under these.
    pub fn over_built_in(&self) -> Self {
        let mut all = Self::read(BUILT_IN).unwrap_or_default();
        all.0.extend(self.0.clone());
        all
    }

    pub fn load() -> Self {
        Self::file().and_then(|f| Self::beside(&f).ok()).unwrap_or_default().over_built_in()
    }

    /// The table of the shaders for a world: luminance, light by night, colour, warmth.
    pub(crate) fn table(&self, world: &str) -> Vec<[f32; 4]> {
        let mut t = vec![[1.0, 1.0, 1.0, 0.0]; KINDS * ROWS];
        for (key, v) in &self.0 {
            let mut of = key.split('/');
            let (Some(w), Some(kind), Some(row), None) = (of.next(), of.next(), of.next(), of.next()) else { continue };
            if w != world {
                continue;
            }
            let Some(rows) = span(row, ROWS) else { continue };
            // (A matter of all the kinds: the buildings count theirs from 30 on, the plants up to there.)
            let kinds = match kind {
                "*" if rows.start >= 30 => 0..LAND,
                "*" => PLANTS..KINDS,
                one => match span(one, KINDS) {
                    Some(k) => k,
                    None => continue,
                },
            };
            for k in kinds {
                for c in &mut t[k * ROWS + rows.start..k * ROWS + rows.end] {
                    *c = [c[0] * v.luminance, c[1] * v.nuit, c[2] * v.saturation, c[3] + v.warmth()];
                }
            }
        }
        t
    }
}

/// A number of half precision, as the picture holds them.
pub(crate) fn half(bits: u16) -> f32 {
    let (exp, frac) = ((bits >> 10 & 31) as i32, (bits & 1023) as f32);
    let size = if exp == 0 { frac * 2f32.powi(-24) } else { (1.0 + frac / 1024.0) * 2f32.powi(exp - 15) };
    if bits >> 15 == 1 { -size } else { size }
}

fn span(text: &str, most: usize) -> Option<std::ops::Range<usize>> {
    if text == "*" {
        return Some(0..most);
    }
    let k: usize = text.parse().ok()?;
    (k < most).then_some(k..k + 1)
}

/// The letters its code begins with.
pub fn world(p: &Preset) -> &str {
    p.code.split('-').next().filter(|w| !w.is_empty()).unwrap_or("?")
}

/// What was under the pointer.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Picked {
    kind: usize,
    row: usize,
    /// Metres from the eye.
    pub away: f32,
    /// What it gives there, as the picture was before it is exposed: 1 is a white of daylight, or near it.
    pub luminance: f32,
    /// Where it stands, metres from the anchor of that picture.
    pub(crate) home: [f32; 2],
}

/// How much of it a setting is for.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Scope {
    /// This matter of these objects.
    Part,
    /// These objects.
    Whole,
    /// This matter of all objects.
    Everywhere,
}

impl Picked {
    /// From what the shaders wrote of the pixels round the pointer (`fs_pick`), a square `side` wide: the middle one, unless a
    /// lamp of a tower, some pixels wide at most, is beside.
    pub(crate) fn of(pixels: &[[f32; 4]], side: usize, luminance: f32) -> Option<Self> {
        let kind = |p: &[f32; 4]| (p[0] as usize).checked_sub(1).map(|k| k / ROWS);
        let lamp = pixels.iter().find(|p| kind(p) == Some(TOWER_LAMPS));
        let p = lamp.or(pixels.get(side / 2 * side + side / 2))?;
        let kind = kind(p).filter(|k| *k < KINDS)?;
        Some(Picked { kind, row: (p[0] as usize - 1) % ROWS, away: p[1], luminance, home: [p[2], p[3]] })
    }

    /// What an outline is drawn by (outline.wgsl): the first number of its kind, and where it stands. The ground and the
    /// lamps of the towers have none.
    pub(crate) fn outlined(&self) -> Option<[f32; 4]> {
        (!self.alone()).then(|| [(self.kind * ROWS + 1) as f32, ROWS as f32, self.home[0], self.home[1]])
    }

    fn alone(&self) -> bool {
        matches!(self.kind, LAND | TOWER_LAMPS)
    }

    /// Those that make sense for it.
    pub fn scopes(&self) -> &'static [Scope] {
        if self.alone() { &[Scope::Part] } else { &[Scope::Part, Scope::Whole, Scope::Everywhere] }
    }

    /// Whether the town's own light falls on it or comes out of it, which is then set apart.
    pub fn has_night(&self, scope: Scope) -> bool {
        self.kind < LAND && (scope == Scope::Whole || (30..41).contains(&self.row))
    }

    pub fn key(&self, p: &Preset, scope: Scope) -> String {
        let w = world(p);
        match scope {
            Scope::Part => format!("{w}/{}/{}", self.kind, self.row),
            Scope::Whole => format!("{w}/{}/*", self.kind),
            Scope::Everywhere => format!("{w}/*/{}", self.row),
        }
    }

    /// What it is.
    pub fn object(&self, p: &Preset) -> String {
        match self.kind {
            LAND if self.row == 1 => "Mer et lacs".into(),
            LAND => "Sol".into(),
            TOWER_LAMPS => "Balises rouges des tours".into(),
            k if k >= PLANTS => plant(p, k - PLANTS),
            k => seek::name_of(p, k as u8),
        }
    }

    /// Which part of it, if it has several.
    pub fn part(&self) -> Option<&'static str> {
        if self.alone() {
            return None;
        }
        Some(if self.kind >= PLANTS { ["Bois", "Feuilles", "Pierre", "Chapeau et pied", "Chair", "Mousse", "Corail", "Cristal", "Vapeur", "Peau"].get(self.row).copied().unwrap_or("Autre") } else { matter(self.row) })
    }
}

/// The matters of a city (flora_city.rs), then those of its shops and streets (`Of` in town/shops.rs).
fn matter(row: usize) -> &'static str {
    match row {
        30 => "Murs, première sorte",
        31 => "Murs, deuxième sorte",
        32 => "Murs, troisième sorte",
        33 => "Murs, quatrième sorte",
        34 => "Toits et dalles",
        35 => "Sols pavés",
        36 => "Voûtes et vitres",
        37 => "Bronze",
        38 => "Métal et machines",
        39 => "Murs des profondeurs",
        41 => "Lampes",
        42 => "Enseignes, néons et vitrines",
        43 => "Eau et verre noir",
        44 => "Peinture",
        45 => "Rayures",
        46 => "Toile",
        47 => "Carton",
        48 => "Bois",
        49 => "Caisses",
        50 => "Noms des boutiques",
        51 => "Petits panneaux",
        52 => "Rideaux de fer",
        53 => "Ventilateurs",
        55 => "Tubes de néon",
        56 => "Marchandises",
        57 => "Caoutchouc",
        58 => "Chrome",
        59 => "Matière mate",
        60 => "Carrelage",
        61 => "Affiche",
        62 => "Or",
        70 => "Globes chauds",
        71 => "Projecteurs",
        74 => "Suspenseurs bleus",
        BULBS.. => "Ampoules",
        _ => "Autre matière",
    }
}

/// A plant of a world, by what its number stands for there.
fn plant(p: &Preset, k: usize) -> String {
    use flora::Form::*;
    let form = match k {
        8 => return "Herbe au sol".into(),
        9 => return "Petites fleurs".into(),
        10 => return "Petites fougères".into(),
        11 => return "Petites plantes".into(),
        12 => return "Cailloux".into(),
        _ => flora::close(if p.is_city_world() { 0 } else { p.biota().min(BIOTAS.len() as u32) }).get(k).copied(),
    };
    let name = match form {
        Some(Conifer | PineClose) => "Conifères",
        Some(Broadleaf | OakClose) => "Feuillus",
        Some(Tall) => "Grands arbres",
        Some(Giant) => "Arbres géants",
        Some(Acacia) => "Acacias",
        Some(Shrub | ShrubClose) => "Buissons",
        Some(Boulder | StoneClose) => "Rochers",
        Some(Mushroom) => "Champignons",
        Some(Coral) => "Coraux",
        Some(Cushion) => "Coussins de mousse",
        Some(Reeds) => "Roseaux",
        Some(Cypress | CypressClose) => "Cyprès",
        Some(Olive | OliveClose) => "Oliviers",
        Some(Lavender | LavenderClose) => "Lavande",
        Some(GrassClose | Tuft | Tallgrass | Feather) => "Hautes herbes",
        Some(Stump | Log) => "Souches et troncs couchés",
        Some(Snag) => "Arbres morts",
        Some(Poplar) => "Peupliers",
        Some(Cherry) => "Cerisiers",
        Some(Fern) => "Fougères",
        Some(Treefern) => "Fougères arborescentes",
        Some(Crystal) => "Cristaux",
        Some(Palm) => "Palmiers",
        Some(Mangrove) => "Palétuviers",
        Some(Saguaro | Candelabra | Barrel) => "Cactus",
        Some(Flowers) => "Fleurs",
        Some(Column | Stack | Hoodoo | Pillar | Arch) => "Colonnes de roche",
        _ => return format!("Plante ou relief, sorte {}", k + 1),
    };
    name.into()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn what_is_set_comes_back() {
        let one = Touch { nom: "Tour 12 : murs".into(), luminance: 1.7, temperature: 3000.0, ..Default::default() };
        let all = Touches([("ECP/36/41".to_string(), one.clone())].into());
        assert_eq!(Touches::read(&all.write()), Some(all));
        // What makes no sense is brought back or left out, what is missing is as usual.
        let odd = Touches::read(r#"{"ECP/1/30": {"luminance": 99, "inconnu": 1}, "ECP/2/30": "rien"}"#).unwrap();
        assert_eq!(odd.0.len(), 1);
        assert_eq!(odd.0["ECP/1/30"], Touch { luminance: Touch::MOST, ..Default::default() });
        assert_eq!(Touches::read("rien"), None);
        assert!(Touches::read(BUILT_IN).is_some());
    }

    #[test]
    fn each_setting_is_for_its_own() {
        let t = |l: f32| Touch { luminance: l, ..Default::default() };
        let all = Touches([("ECP/36/41", t(2.0)), ("ECP/36/*", t(3.0)), ("ECP/*/41", t(0.5)), ("ECP/*/1", t(4.0)), ("ECA/36/41", t(9.0)), ("ECP/999/41", t(9.0)), ("faux", t(9.0))].map(|(k, v)| (k.to_string(), v)).into());
        let table = all.table("ECP");
        let at = |k: usize, r: usize| table[k * ROWS + r][0];
        assert_eq!([at(36, 41), at(36, 30), at(37, 41), at(37, 30)], [3.0, 3.0, 0.5, 1.0]);
        // (The leaves of all plants, not the sea.)
        assert_eq!([at(PLANTS + 2, 1), at(LAND, 1), at(LAND, 41)], [4.0, 1.0, 1.0]);
        assert!(all.table("PRV").iter().all(|c| *c == [1.0, 1.0, 1.0, 0.0]));
    }

    #[test]
    fn the_small_lamps_are_easy_to_hit() {
        let mut px = vec![[(36 * ROWS + 30 + 1) as f32, 200.0, 5.0, -7.0]; 9];
        assert_eq!(Picked::of(&px, 3, 0.5), Some(Picked { kind: 36, row: 30, away: 200.0, luminance: 0.5, home: [5.0, -7.0] }));
        px[0] = [(TOWER_LAMPS * ROWS + 1) as f32, 300.0, 0.0, 0.0];
        assert_eq!(Picked::of(&px, 3, 0.5).unwrap().kind, TOWER_LAMPS);
        assert_eq!(Picked::of(&[[0.0; 4]; 9], 3, 0.0), None);
    }

    #[test]
    fn halves_are_read() {
        assert_eq!([0x3c00, 0xc000, 0x3555, 0x0001, 0].map(half), [1.0, -2.0, 0.333_251_95, 5.960_464_5e-8, 0.0]);
        assert_eq!(Touch::default().warmth(), 0.0);
        assert!(Touch { temperature: 3000.0, ..Default::default() }.warmth() > 2.0);
    }

    #[test]
    fn the_shaders_count_as_here() {
        let text = include_str!("shaders/touches.wgsl");
        for (name, k) in [("KINDS", KINDS), ("ROWS", ROWS), ("LAND", LAND), ("TOWER_LAMPS", TOWER_LAMPS), ("PLANTS", PLANTS), ("BULBS", BULBS)] {
            assert!(text.contains(&format!("const HAND_{name}: i32 = {k};")), "{name}");
        }
    }
}
