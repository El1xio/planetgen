//! The menus of planet types and of saved presets, each entry with a small picture of the type.
//!
//! The pictures are rendered once, all on a sheet built into the program (assets/types.png, and
//! assets/types.txt: the code prefixes in order). After adding a type or changing its look:
//!
//!     planetgen-app --icones crates/planetgen-app/assets/types.png

use std::path::{Path, PathBuf};

use eframe::egui;
use planetgen_core::{ARCHETYPES, Archetype, BIOTAS};

const SHEET: &[u8] = include_bytes!("../assets/types.png");
const ORDER: &str = include_str!("../assets/types.txt");
/// Pixels a side of a picture on the sheet, and pictures per row.
pub const TILE: u32 = 80;
pub const COLUMNS: u32 = 16;

/// Points a side of a picture next to a type, and next to a family.
const ICON: f32 = 34.0;
const FAMILY_ICON: f32 = 24.0;
/// Types in one column of a menu; the next ones start another column.
const ROWS: usize = 12;

/// The families as the menu shows them, from the most to the least hospitable; a line between
/// groups. (The order of the catalogue itself must not change: bare seeds pick from it.)
pub const GROUPS: [&[&str]; 7] = [
    &["Mondes classiques", "Gaïa", "Peu communs"],
    &["Humides — continentaux", "Humides — océaniques", "Humides — tropicaux"],
    &["Secs — déserts", "Secs — arides", "Secs — savanes"],
    &["Froids — arctiques", "Froids — toundras", "Froids — alpins"],
    &["Volcaniques", "Mondes extrêmes", "Inhabitables"],
    &["Mondes artificiels"],
    &["Lunes et petits corps", "Géantes et naines brunes", "Étoiles"],
];

/// The sheet of type pictures.
pub struct Icons {
    texture: egui::TextureHandle,
    size: [f32; 2],
}

impl Icons {
    pub fn new(ctx: &egui::Context) -> anyhow::Result<Self> {
        let img = image::load_from_memory(SHEET)?.to_rgba8();
        let size = [img.width() as usize, img.height() as usize];
        // Rendered on a transparent ground: the colours are already multiplied by alpha.
        let img = egui::ColorImage::from_rgba_premultiplied(size, img.as_raw());
        Ok(Icons { texture: ctx.load_texture("types", img, egui::TextureOptions::LINEAR), size: size.map(|s| s as f32) })
    }

    /// The picture of a type; an empty one for a type unknown or not on the sheet.
    pub fn image(&self, prefix: Option<&str>, side: f32) -> egui::Image<'static> {
        let at = prefix.and_then(|p| ORDER.split_whitespace().position(|o| o == p)).map(|k| k as u32);
        let image = egui::Image::from_texture((self.texture.id(), egui::Vec2::splat(TILE as f32))).fit_to_exact_size(egui::Vec2::splat(side));
        match at {
            Some(k) => {
                let min = egui::vec2((k % COLUMNS * TILE) as f32 / self.size[0], (k / COLUMNS * TILE) as f32 / self.size[1]);
                let tile = egui::vec2(TILE as f32 / self.size[0], TILE as f32 / self.size[1]);
                image.uv(egui::Rect::from_min_size(min.to_pos2(), tile))
            }
            None => image.tint(egui::Color32::TRANSPARENT),
        }
    }
}

/// Types whose landscape was lately made anew, from orbit to the ground: a yellow glow points
/// them out. They are the worlds with a flora of their own.
fn reworked(prefix: &str) -> bool {
    BIOTAS.contains(&prefix)
}

/// A yellow glow around the picture (`side` points) at the left of a menu entry.
fn glow(ui: &egui::Ui, entry: egui::Rect, side: f32) {
    let centre = egui::pos2(entry.left() + ui.spacing().button_padding.x + side * 0.5, entry.center().y);
    let painter = ui.painter();
    // Bright against the disc, fading outwards.
    const RINGS: usize = 9;
    for k in 0..RINGS {
        let t = k as f32 / RINGS as f32;
        let color = egui::Color32::from_rgb(255, 208, 40).gamma_multiply(0.85 * (1.0 - t) * (1.0 - t));
        painter.circle_stroke(centre, side * (0.47 + 0.17 * t), egui::Stroke::new(side * 0.03, color));
    }
}

/// The families that have something to show, one submenu each, filled by `entries`.
fn families<T>(ui: &mut egui::Ui, icons: &Icons, items: &[T], type_of: impl Fn(&T) -> &'static Archetype, mut entry: impl FnMut(&mut egui::Ui, &T)) {
    let mut first = true;
    for group in GROUPS {
        let shown: Vec<(&str, Vec<&T>)> = group
            .iter()
            .map(|&f| (f, items.iter().filter(|i| type_of(i).family == f).collect::<Vec<_>>()))
            .filter(|(_, l)| !l.is_empty())
            .collect();
        if shown.is_empty() {
            continue;
        }
        if !std::mem::take(&mut first) {
            ui.separator();
        }
        for (family, list) in shown {
            let icon = icons.image(Some(type_of(list[0]).prefix), FAMILY_ICON);
            let lit = list.iter().any(|i| reworked(type_of(i).prefix));
            let button = ui.menu_button((icon, family), |ui| {
                ui.horizontal_top(|ui| {
                    for column in list.chunks(ROWS) {
                        ui.vertical(|ui| {
                            for item in column {
                                entry(ui, item);
                            }
                        });
                    }
                });
            });
            if lit {
                glow(ui, button.response.rect, FAMILY_ICON);
            }
        }
    }
}

fn row(ui: &mut egui::Ui, icons: &Icons, prefix: Option<&str>, name: &str) -> egui::Response {
    ui.add(egui::Button::new((icons.image(prefix, ICON), name)).min_size(egui::vec2(190.0, 0.0)))
}

/// A type and those the menu lists under it (`Archetype::of`), with their names there.
fn makes(a: &'static Archetype) -> Vec<(&'static Archetype, &'static str)> {
    let under = ARCHETYPES.iter().filter(|k| k.of == Some(a.prefix)).map(|k| (k, k.name.split(" : ").last().unwrap_or(k.name)));
    std::iter::once((a, "Conservatrice")).chain(under).collect()
}

/// The menu of every type of planet, moon and star: the one picked, if any.
pub fn type_menu(ui: &mut egui::Ui, icons: &Icons) -> Option<&'static Archetype> {
    let mut pick = None;
    let all: Vec<&'static Archetype> = ARCHETYPES.iter().filter(|a| a.of.is_none()).collect();
    ui.menu_button("Créer une planète par type…", |ui| {
        families(ui, icons, &all, |a| a, |ui, a| {
            let kinds = makes(a);
            if kinds.len() > 1 {
                // (An arrow at its right, and the menu of its kinds beside it.)
                ui.menu_button((icons.image(Some(a.prefix), ICON), a.name), |ui| {
                    for (kind, name) in kinds {
                        let what = crate::variants::variant_text(kind.prefix).unwrap_or_default();
                        if row(ui, icons, Some(kind.prefix), name).on_hover_text(what).clicked() {
                            pick = Some(kind);
                            ui.close();
                        }
                    }
                });
                return;
            }
            let mut button = row(ui, icons, Some(a.prefix), a.name);
            if reworked(a.prefix) {
                glow(ui, button.rect, ICON);
                button = button.on_hover_text("Refait récemment : paysage propre à ce monde, de l'orbite jusqu'au sol");
            }
            if button.clicked() {
                pick = Some(*a);
                ui.close();
            }
        });
    })
    .response
    .on_hover_text("Choisis un type de monde : une nouvelle planète de ce type est tirée au hasard");
    pick
}

/// A preset file.
pub struct Saved {
    path: PathBuf,
    name: String,
    kind: Option<&'static Archetype>,
    /// When the user saved it (seconds, from the file name); none for the presets supplied.
    saved: Option<u64>,
}

impl Saved {
    fn read(path: PathBuf) -> Self {
        let stem = path.file_stem().map(|s| s.to_string_lossy().into_owned()).unwrap_or_default();
        let json: serde_json::Value = std::fs::read_to_string(&path).ok().and_then(|t| serde_json::from_str(&t).ok()).unwrap_or_default();
        let text = |k: &str| json.get(k).and_then(|v| v.as_str()).unwrap_or_default();
        let name = if text("name").is_empty() { stem.clone() } else { text("name").to_string() };
        // The type from the code; a preset without one is named after its type.
        let kind = match text("code") {
            "" => ARCHETYPES.iter().find(|a| a.name == name),
            code => code.split_once('-').and_then(|(p, _)| Archetype::by_prefix(p)),
        };
        let saved = stem.rsplit_once('-').filter(|(_, n)| n.len() >= 9).and_then(|(_, n)| n.parse().ok());
        Saved { path, name, kind, saved }
    }

    /// One of the presets that come with the program, rather than one of the user's.
    fn supplied(&self) -> bool {
        self.saved.is_none() && self.kind.is_some_and(|a| a.name == self.name)
    }
}

/// The preset files of a folder: the user's first, latest on top, then the supplied ones.
pub fn list_presets(dir: &Path) -> Vec<Saved> {
    let mut v: Vec<Saved> = std::fs::read_dir(dir)
        .map(|it| it.flatten().map(|e| e.path()).filter(|p| p.extension().is_some_and(|e| e == "json")).map(Saved::read).collect())
        .unwrap_or_default();
    v.sort_by(|a, b| a.supplied().cmp(&b.supplied()).then(b.saved.cmp(&a.saved)).then_with(|| a.name.cmp(&b.name)));
    v
}

/// The menu of the preset files: the file picked, if any.
pub fn preset_menu(ui: &mut egui::Ui, icons: &Icons, presets: &[Saved]) -> Option<PathBuf> {
    let mut pick = None;
    ui.menu_button("Ouvrir un preset…", |ui| {
        let (supplied, own): (Vec<&Saved>, Vec<&Saved>) = presets.iter().partition(|s| s.supplied());
        ui.label(egui::RichText::new("Mes presets").strong());
        if own.is_empty() {
            ui.small("Aucun pour l'instant : « Enregistrer le preset » les range ici.");
        }
        egui::ScrollArea::vertical().max_height(320.0).show(ui, |ui| {
            for s in own {
                let file = s.path.file_name().map(|f| f.to_string_lossy().into_owned()).unwrap_or_default();
                if row(ui, icons, s.kind.map(|a| a.prefix), &s.name).on_hover_text(file).clicked() {
                    pick = Some(s.path.clone());
                    ui.close();
                }
            }
        });
        if !supplied.is_empty() {
            ui.separator();
            ui.label(egui::RichText::new("Presets fournis").strong());
            families(ui, icons, &supplied, |s| s.kind.expect("a supplied preset has a type"), |ui, s| {
                if row(ui, icons, s.kind.map(|a| a.prefix), &s.name).clicked() {
                    pick = Some(s.path.clone());
                    ui.close();
                }
            });
        }
    })
    .response
    .on_hover_text("Tes planètes enregistrées et les modèles fournis avec le programme");
    pick
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_type_is_in_the_menu_once() {
        for a in ARCHETYPES.iter() {
            assert_eq!(GROUPS.iter().flat_map(|g| g.iter()).filter(|f| **f == a.family).count(), 1, "{} ({})", a.family, a.prefix);
        }
    }

    #[test]
    fn what_is_under_a_type_can_be_picked_there() {
        for a in ARCHETYPES.iter().filter(|a| a.of.is_some()) {
            let over = Archetype::by_prefix(a.of.unwrap()).unwrap();
            assert!(over.of.is_none() && over.family == a.family && makes(over).iter().any(|k| k.0.prefix == a.prefix), "{}", a.prefix);
        }
    }

    #[test]
    fn every_type_has_a_picture() {
        let order: Vec<&str> = ORDER.split_whitespace().collect();
        for a in ARCHETYPES.iter() {
            assert!(order.contains(&a.prefix), "no picture for {}: run --icones", a.prefix);
        }
        let img = image::load_from_memory(SHEET).unwrap();
        assert_eq!((img.width(), img.height()), (COLUMNS * TILE, (order.len() as u32).div_ceil(COLUMNS) * TILE));
    }

    #[test]
    fn supplied_presets_are_told_from_the_users() {
        let all = list_presets(&Path::new(env!("CARGO_MANIFEST_DIR")).join("../../presets"));
        assert_eq!(all.iter().filter(|s| s.supplied()).count(), 31);
    }
}
