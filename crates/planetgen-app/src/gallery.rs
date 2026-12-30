//! The gallery: one planet of every type, each ticked habitable, extreme, both or neither by the user.

use std::path::PathBuf;

use eframe::egui;
use planetgen_core::{ARCHETYPES, COLLECTION_FILE, Collection};

use crate::types::{GROUPS, Icons};

const CARD: egui::Vec2 = egui::vec2(246.0, 66.0);
const PICTURE: f32 = 56.0;

#[derive(Clone, Copy, PartialEq, Eq)]
enum Show {
    All,
    Habitable,
    Others,
    Extreme,
}

pub struct Gallery {
    pub open: bool,
    path: PathBuf,
    /// Read when the gallery is first opened.
    collection: Option<Collection>,
    /// The planets before the last draw, to take it back.
    before: Option<Collection>,
    show: Show,
    status: String,
}

impl Gallery {
    /// The gallery of the file in this folder.
    pub fn new(dir: PathBuf) -> Self {
        Gallery { open: false, path: dir.join(COLLECTION_FILE), collection: None, before: None, show: Show::All, status: String::new() }
    }

    fn read(&mut self) -> Collection {
        Collection::load(&self.path).unwrap_or_else(|e| {
            // Left aside rather than written over: the user's choices may still be saved by hand.
            let aside = self.path.with_extension("illisible.json");
            self.status = match std::fs::copy(&self.path, &aside) {
                Ok(_) => format!("{e:#} : copie gardée dans {}", aside.display()),
                Err(_) => format!("{e:#}"),
            };
            Collection::default()
        })
    }

    /// Draws the window if it is open: the code of the planet to open in the editor, if any.
    pub fn window(&mut self, ctx: &egui::Context, icons: &Icons, seed: u32) -> Option<String> {
        if !self.open {
            return None;
        }
        let mut all = match self.collection.take() {
            Some(c) => c,
            None => self.read(),
        };
        let was = all.clone();
        let mut pick = None;
        let mut open = true;
        let screen = ctx.content_rect().size();
        egui::Window::new("Une planète par type")
            .open(&mut open)
            .default_pos([16.0, 44.0])
            .default_size([(screen.x * 0.7).min(1040.0), screen.y * 0.75])
            .max_height(screen.y - 80.0)
            .show(ctx, |ui| {
                self.header(ui, &mut all, seed);
                ui.separator();
                egui::ScrollArea::vertical().auto_shrink(false).show(ui, |ui| {
                    for family in GROUPS.iter().flat_map(|g| g.iter()) {
                        self.family(ui, icons, &mut all, family, seed, &mut pick);
                    }
                });
            });
        self.open = open;
        if all != was {
            // Another window may have written since: only what changed here goes in.
            if self.path.exists() {
                match Collection::load(&self.path) {
                    Ok(mut disk) => {
                        disk.bring(&was, &all);
                        all = disk;
                    }
                    // Unreadable: `read` puts a copy aside before it is written over.
                    Err(_) => drop(self.read()),
                }
            }
            self.status = match all.save(&self.path) {
                Ok(()) => format!("Enregistré dans {}", self.path.display()),
                Err(e) => format!("Erreur : {e:#}"),
            };
        }
        self.collection = Some(all);
        pick
    }

    fn header(&mut self, ui: &mut egui::Ui, all: &mut Collection, seed: u32) {
        let living = all.planets.iter().filter(|s| s.habitable).count();
        let total = all.planets.len();
        let extreme = all.planets.iter().filter(|s| s.is_extreme()).count();
        ui.label("Clique sur une planète pour l'ouvrir. Coche « Habitable » ou « Extrême » pour les types qui le sont selon toi : les planètes elles-mêmes ne changent pas.");
        ui.horizontal_wrapped(|ui| {
            ui.selectable_value(&mut self.show, Show::All, format!("Toutes ({total})"));
            ui.selectable_value(&mut self.show, Show::Habitable, format!("Habitables ({living})"));
            ui.selectable_value(&mut self.show, Show::Others, format!("Non habitables ({})", total - living));
            ui.selectable_value(&mut self.show, Show::Extreme, format!("Extrêmes ({extreme})"));
            ui.separator();
            if ui
                .button("🎲 Créer une nouvelle planète pour chaque type")
                .on_hover_text("Tire une autre planète de chaque type ; tes choix (habitable, extrême) restent")
                .clicked()
            {
                self.before = Some(all.clone());
                all.redraw_all(seed);
            }
            if self.before.is_some() && ui.button("Annuler le tirage").on_hover_text("Reprend les planètes d'avant le dernier tirage").clicked() {
                for old in self.before.take().into_iter().flat_map(|c| c.planets) {
                    if let Some(s) = all.get_mut(&old.prefix) {
                        s.code = old.code;
                    }
                }
            }
        });
        if !self.status.is_empty() {
            ui.small(&self.status);
        }
    }

    fn family(&self, ui: &mut egui::Ui, icons: &Icons, all: &mut Collection, family: &str, seed: u32, pick: &mut Option<String>) {
        let types: Vec<_> = ARCHETYPES.iter().filter(|a| a.family == family).collect();
        let kept = |all: &Collection, prefix: &str| {
            let habitable = all.get(prefix).is_some_and(|s| s.habitable);
            match self.show {
                Show::All => true,
                Show::Habitable => habitable,
                Show::Others => !habitable,
                Show::Extreme => all.get(prefix).is_some_and(|s| s.is_extreme()),
            }
        };
        let shown: Vec<_> = types.iter().filter(|a| kept(all, a.prefix)).collect();
        if shown.is_empty() {
            return;
        }
        ui.add_space(6.0);
        ui.horizontal(|ui| {
            ui.label(egui::RichText::new(family).strong().size(15.0));
            let total = types.len();
            for (what, extreme) in [("habitables", false), ("extrêmes", true)] {
                let ticked = |a: &&&planetgen_core::Archetype| all.get(a.prefix).is_some_and(|s| if extreme { s.is_extreme() } else { s.habitable });
                let count = types.iter().filter(ticked).count();
                ui.add_space(8.0);
                ui.weak(format!("{count} / {total} {what}"));
                for (label, value) in [("Tout", true), ("Aucun", false)] {
                    let hint = format!("{} les {total} types de cette famille comme {what}", if value { "Coche" } else { "Décoche" });
                    if ui.small_button(label).on_hover_text(hint).clicked() {
                        for s in all.planets.iter_mut().filter(|s| types.iter().any(|a| a.prefix == s.prefix)) {
                            if extreme {
                                s.extreme = Some(value);
                            } else {
                                s.habitable = value;
                            }
                        }
                    }
                }
            }
        });
        let columns = ((ui.available_width() / (CARD.x + ui.spacing().item_spacing.x)) as usize).max(1);
        for line in shown.chunks(columns) {
            ui.horizontal(|ui| {
                for a in line {
                    ui.push_id(a.prefix, |ui| {
                        let Some(s) = all.get_mut(a.prefix) else { return };
                        let short = s.code.split('.').next().unwrap_or_default().to_string();
                        let mut again = false;
                        ui.allocate_ui_with_layout(CARD, egui::Layout::left_to_right(egui::Align::Center), |ui| {
                            ui.set_min_size(CARD);
                            let picture = egui::Button::image(icons.image(Some(a.prefix), PICTURE)).frame(false);
                            if ui.add(picture).on_hover_text(format!("Ouvrir {short} dans l'éditeur (vignette du type)")).clicked() {
                                *pick = Some(s.code.clone());
                            }
                            ui.vertical(|ui| {
                                ui.spacing_mut().item_spacing.y = 1.0;
                                if ui.add(egui::Label::new(egui::RichText::new(a.name).strong()).truncate().sense(egui::Sense::click())).clicked() {
                                    *pick = Some(s.code.clone());
                                }
                                ui.horizontal(|ui| {
                                    ui.small(&short);
                                    again = ui.small_button("🎲").on_hover_text("Une autre planète de ce type").clicked();
                                });
                                ui.horizontal(|ui| {
                                    ui.checkbox(&mut s.habitable, "Habitable");
                                    let mut extreme = s.is_extreme();
                                    if ui.checkbox(&mut extreme, "Extrême").changed() {
                                        s.extreme = Some(extreme);
                                    }
                                });
                            });
                        });
                        if again {
                            all.redraw(a.prefix, seed);
                        }
                    });
                }
            });
        }
    }
}
