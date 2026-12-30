//! One planet of every type, and which types the user calls habitable or extreme.
//!
//! Kept in a small JSON file next to the program, edited from the app's gallery and read by the
//! command line. It only names planets by their codes: nothing here changes how one is made.

use std::path::{Path, PathBuf};

use anyhow::Context;
use serde::{Deserialize, Serialize};

use crate::preset::Preset;
use crate::random::{ARCHETYPES, Archetype, parse_code};

pub const COLLECTION_FILE: &str = "planetes-par-type.json";

/// Seed of the planets of a collection nobody has drawn yet.
const FIRST_SEED: u32 = 1;

/// The planet standing for a type.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Specimen {
    pub prefix: String,
    /// For the reader of the file; the prefix alone says which type it is.
    #[serde(default)]
    pub name: String,
    #[serde(default)]
    pub family: String,
    /// The exact code: the planet comes back as it was drawn.
    pub code: String,
    /// The user's word on the type, whatever its climate says.
    pub habitable: bool,
    /// Extreme, by the user's word too; a type may be both. None in the files made before.
    #[serde(default)]
    pub extreme: Option<bool>,
}

impl Specimen {
    pub fn is_extreme(&self) -> bool {
        self.extreme == Some(true)
    }
}

impl Specimen {
    fn draw(a: &Archetype, seed: u32) -> Self {
        let p = Preset::generate(a, seed).simulated().faulted();
        // The catalogue's own word comes first, where a type's name says it.
        let habitable = match (a.prefix, a.family) {
            ("SHS", _) => true,
            (_, "Inhabitables") => false,
            _ => p.is_living(),
        };
        Specimen { prefix: a.prefix.into(), name: a.name.into(), family: a.family.into(), code: p.exact_code(), habitable, extreme: Some(matches!(a.family, "Mondes extrêmes" | "Inhabitables")) }
    }
}

/// One specimen per type, in the order of [`ARCHETYPES`].
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Collection {
    pub planets: Vec<Specimen>,
}

impl Default for Collection {
    /// The same planets for everyone; habitable are the living worlds (air, water, mild), until
    /// the user says otherwise.
    fn default() -> Self {
        Collection { planets: ARCHETYPES.iter().map(|a| Specimen::draw(a, FIRST_SEED)).collect() }
    }
}

impl Collection {
    /// Reads a collection; types it does not have (added since) come with their defaults.
    pub fn from_json(text: &str) -> anyhow::Result<Self> {
        let read: Collection = serde_json::from_str(text)?;
        let mut all = Collection::default();
        for own in &mut all.planets {
            let Some(s) = read.planets.iter().find(|s| s.prefix.eq_ignore_ascii_case(&own.prefix)) else { continue };
            own.habitable = s.habitable;
            own.extreme = s.extreme.or(own.extreme);
            // A code of another type, or unreadable, would not stand for this one.
            if parse_code(&s.code).is_ok_and(|(a, _)| a.prefix == own.prefix) && Preset::from_code(&s.code).is_ok() {
                own.code = s.code.clone();
            }
        }
        Ok(all)
    }

    /// The collection of a file; the default one if there is no such file.
    pub fn load(path: &Path) -> anyhow::Result<Self> {
        if !path.exists() {
            return Ok(Collection::default());
        }
        let text = std::fs::read_to_string(path).with_context(|| format!("lecture de {}", path.display()))?;
        Collection::from_json(&text).with_context(|| format!("{} illisible", path.display()))
    }

    pub fn save(&self, path: &Path) -> anyhow::Result<()> {
        // Whole or not at all: another window may be reading it.
        let part = path.with_extension(format!("{}.part", std::process::id()));
        let written = std::fs::write(&part, serde_json::to_string_pretty(self)? + "\n").and_then(|()| std::fs::rename(&part, path));
        if written.is_err() {
            let _ = std::fs::remove_file(&part);
        }
        written.with_context(|| format!("écriture de {}", path.display()))
    }

    /// Brings in what changed from `was` to `now`, and nothing else: the rest may have been
    /// changed meanwhile by another window.
    pub fn bring(&mut self, was: &Collection, now: &Collection) {
        for new in &now.planets {
            let (Some(old), Some(own)) = (was.get(&new.prefix), self.get_mut(&new.prefix)) else { continue };
            if new.code != old.code {
                own.code = new.code.clone();
            }
            if new.habitable != old.habitable {
                own.habitable = new.habitable;
            }
            if new.extreme != old.extreme {
                own.extreme = new.extreme;
            }
        }
    }

    /// Where the file is: next to a program shipped with its presets, else the current folder.
    pub fn default_path() -> PathBuf {
        std::env::current_exe()
            .ok()
            .and_then(|e| e.parent().map(Path::to_path_buf))
            .filter(|d| d.join("presets").is_dir())
            .unwrap_or_default()
            .join(COLLECTION_FILE)
    }

    pub fn get(&self, prefix: &str) -> Option<&Specimen> {
        self.planets.iter().find(|s| s.prefix == prefix)
    }

    pub fn get_mut(&mut self, prefix: &str) -> Option<&mut Specimen> {
        self.planets.iter_mut().find(|s| s.prefix == prefix)
    }

    /// Another planet for one type; what the user said of the type stays.
    pub fn redraw(&mut self, prefix: &str, seed: u32) {
        if let (Some(a), Some(s)) = (Archetype::by_prefix(prefix), self.get_mut(prefix)) {
            s.code = Specimen::draw(a, seed).code;
        }
    }

    /// Another planet for every type.
    pub fn redraw_all(&mut self, seed: u32) {
        for (k, a) in ARCHETYPES.iter().enumerate() {
            self.redraw(a.prefix, seed.wrapping_add((k as u32).wrapping_mul(0x9e37_79b9)));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn one_planet_per_type_and_the_living_ones_habitable() {
        let c = Collection::default();
        assert_eq!(c.planets.len(), ARCHETYPES.len());
        for (s, a) in c.planets.iter().zip(ARCHETYPES.iter()) {
            assert_eq!(parse_code(&s.code).unwrap().0.prefix, a.prefix);
            Preset::from_code(&s.code).unwrap();
        }
        assert!(c.get("TER").unwrap().habitable);
        assert!(c.get("SHS").unwrap().habitable && !c.get("VAP").unwrap().habitable);
        assert!(!c.get("LAV").unwrap().habitable && !c.get("GAZ").unwrap().habitable && !c.get("STG").unwrap().habitable);
    }

    #[test]
    fn the_users_word_survives_the_file_and_new_draws() {
        let mut c = Collection::default();
        c.get_mut("TER").unwrap().habitable = false;
        c.get_mut("ECU").unwrap().habitable = true;
        c.get_mut("ECU").unwrap().extreme = Some(true);
        c.get_mut("LAV").unwrap().extreme = Some(false);
        let before = c.clone();
        c.redraw_all(0xbeef);
        assert!(c.planets.iter().zip(&before.planets).all(|(a, b)| a.code != b.code && a.habitable == b.habitable && a.extreme == b.extreme));
        assert_eq!(Collection::from_json(&serde_json::to_string(&c).unwrap()).unwrap(), c);
    }

    #[test]
    fn two_windows_keep_each_others_choices() {
        let path = std::env::temp_dir().join(format!("planetgen-collection-{}.json", std::process::id()));
        let was = Collection::default();
        let (mut one, mut two) = (was.clone(), was.clone());
        one.get_mut("TER").unwrap().habitable = false;
        two.get_mut("TER").unwrap().extreme = Some(true);
        two.redraw("LAV", 7);
        one.save(&path).unwrap();
        let mut disk = Collection::load(&path).unwrap();
        disk.bring(&was, &two);
        disk.save(&path).unwrap();
        let both = Collection::load(&path).unwrap();
        std::fs::remove_file(&path).unwrap();
        let earth = both.get("TER").unwrap();
        assert!(!earth.habitable && earth.is_extreme());
        assert_eq!(both.get("LAV"), two.get("LAV"));
    }

    #[test]
    fn types_missing_from_the_file_or_with_a_wrong_code_get_their_default() {
        let c = Collection::from_json(r#"{"planets":[{"prefix":"TER","code":"LAV-00000005","habitable":false},{"prefix":"LAV","code":"LAV-00000005","habitable":true}]}"#).unwrap();
        // A file made before the extreme mark: the default mark, the rest as it was.
        let lava = c.get("LAV").unwrap();
        assert!(lava.is_extreme() && lava.habitable && lava.code == "LAV-00000005");
        assert!(!c.get("TER").unwrap().is_extreme());
        let d = Collection::default();
        assert_eq!(c.planets.len(), d.planets.len());
        assert_eq!(c.get("TER").unwrap().code, d.get("TER").unwrap().code);
        assert!(!c.get("TER").unwrap().habitable);
        assert!(Collection::from_json("{").is_err());
    }
}
