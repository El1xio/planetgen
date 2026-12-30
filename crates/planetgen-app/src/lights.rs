//! The light set by hand over every world alike (F3): moved live, kept beside the program in
//! `reglages-lumiere.json`. It belongs to no planet: codes and presets know nothing of it.

use std::path::PathBuf;

use planetgen_render::Lights;

/// The most a slider gives.
const MOST: f32 = 5.0;

fn file() -> Option<PathBuf> {
    Some(std::env::current_exe().ok()?.parent()?.join("reglages-lumiere.json"))
}

/// What was set last, the usual light for whatever is missing or makes no sense.
fn read(text: &str) -> Lights {
    let v: serde_json::Value = serde_json::from_str(text).unwrap_or_default();
    let usual = Lights::default();
    let k = |name: &str, usual: f32| v[name].as_f64().map_or(usual, |x| (x as f32).clamp(0.0, MOST));
    Lights { around: k("ambiante", usual.around), towns: k("villes_la_nuit", usual.towns), beams: k("projecteurs", usual.beams) }
}

fn write(l: Lights) -> String {
    format!("{{\n  \"ambiante\": {},\n  \"villes_la_nuit\": {},\n  \"projecteurs\": {}\n}}\n", l.around, l.towns, l.beams)
}

pub fn load() -> Lights {
    file().and_then(|f| std::fs::read_to_string(f).ok()).map_or_else(Lights::default, |t| read(&t))
}

impl super::App {
    /// The window, and its key; it stays in the capture mode, to judge the picture alone.
    pub(crate) fn lights_window(&mut self, ctx: &egui::Context) {
        if ctx.input_mut(|i| i.consume_key(egui::Modifiers::NONE, egui::Key::F3)) {
            self.lights_open = !self.lights_open;
        }
        let kept = *self.lights_kept.get_or_insert(self.view.lights);
        if self.lights_open {
            let l = &mut self.view.lights;
            egui::Window::new("Debug lumière").open(&mut self.lights_open).resizable(false).default_pos([460.0, 60.0]).show(ctx, |ui| {
                super::slider_with(ui, &mut l.around, 0.0..=MOST, "Lumière ambiante, la nuit", true);
                ui.small("Toutes les planètes ; le jour ne change pas");
                ui.separator();
                super::slider_with(ui, &mut l.towns, 0.0..=MOST, "Ambiance des villes, la nuit", true);
                super::slider_with(ui, &mut l.beams, 0.0..=MOST, "Projecteurs des villes", true);
                ui.separator();
                ui.horizontal(|ui| {
                    if ui.add_enabled(*l != Lights::default(), egui::Button::new("Remettre par défaut")).clicked() {
                        *l = Lights::default();
                    }
                    ui.small("Gardé pour toutes les générations. F3 : fermer");
                });
            });
        }
        // (Once the slider is let go, not at each step of it.)
        if self.view.lights != kept && !ctx.input(|i| i.pointer.any_down()) {
            self.lights_kept = Some(self.view.lights);
            if let Some(Err(e)) = file().map(|f| std::fs::write(f, write(self.view.lights))) {
                self.status = format!("Réglage de lumière non enregistré : {e}");
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn what_is_kept_comes_back() {
        let l = Lights { around: 1.75, towns: 0.0, beams: 3.2 };
        assert_eq!(read(&write(l)), l);
        assert_eq!(read("rien"), Lights::default());
        assert_eq!(read("{\"ambiante\": 99}"), Lights { around: MOST, ..Default::default() });
    }
}
