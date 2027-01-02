//! Changing what is seen, for good (key K): a click names the object, a small menu sets its light and its colours, and what
//! is approved is kept beside the program, then sent to GitHub (envoi.rs). What can be set, and how it gets to the shaders:
//! touches.rs in planetgen-render.

use std::collections::BTreeSet;
use std::path::{Path, PathBuf};
use std::sync::mpsc;

use planetgen_render::{Picked, Scope, Touch, Touches};

use crate::envoi;

/// How long the objects a setting is for blink when it is chosen, seconds.
const BLINK: f64 = 1.2;

/// What the menu is open on.
struct Chosen {
    what: Picked,
    scope: Scope,
    touch: Touch,
    /// What it would give where one clicked, were this setting not there.
    bare: f32,
    at: egui::Pos2,
    /// Since when they blink.
    since: f64,
}

type Sent = (Touches, Result<Option<String>, String>);

pub(crate) struct Edition {
    pub on: bool,
    /// Where one clicked, on the screen: the next picture tells what is there.
    asked: Option<egui::Pos2>,
    chosen: Option<Chosen>,
    /// The next menu opens where one clicks, not where the last one was.
    opened: u32,
    /// What was approved here, and what the pictures show now.
    kept: Touches,
    shown: Option<Touches>,
    /// Whether the chosen object has its outline.
    outlined: bool,
    /// What GitHub does not have yet.
    waiting: BTreeSet<String>,
    sending: Option<mpsc::Receiver<Sent>>,
    /// The last thing that went wrong, until something goes well.
    trouble: Option<String>,
    capture: bool,
}

/// (In the dark there is nothing to measure: the setting itself is shown then.)
fn bare(what: &Picked, touch: &Touch) -> f32 {
    let l = what.luminance / touch.luminance;
    if l.is_finite() && l > 1e-4 { l } else { 1.0 }
}

/// The keys GitHub does not have yet, a line each.
fn waiting_file(file: &Path) -> PathBuf {
    file.with_file_name("reglages-objets-a-envoyer.txt")
}

/// All of it or nothing, whatever happens meanwhile.
fn write_whole(file: &Path, text: &str) -> Result<(), String> {
    let beside = file.with_extension("tmp");
    std::fs::write(&beside, text).and_then(|()| std::fs::rename(&beside, file)).map_err(|e| format!("{} : {e}", file.display()))
}

/// Keeps a setting beside the program and notes that GitHub lacks it; what the file then holds.
fn keep(file: &Path, key: &str, touch: &Touch, waiting: &mut BTreeSet<String>) -> Result<Touches, String> {
    // (Read anew: another window of the program may have written to it.)
    let mut all = Touches::beside(file)?;
    all.0.insert(key.into(), touch.clone());
    let mut more = waiting.clone();
    more.insert(key.into());
    write_whole(&waiting_file(file), &more.iter().map(|k| format!("{k}\n")).collect::<String>())?;
    write_whole(file, &all.write())?;
    *waiting = more;
    Ok(all)
}

impl Edition {
    pub fn new(capture: bool) -> Self {
        let file = Touches::file();
        let kept = file.as_deref().map_or_else(|| Err("dossier du programme introuvable".into()), Touches::beside);
        let trouble = kept.as_ref().err().cloned();
        let kept = kept.unwrap_or_default();
        let waiting = file.and_then(|f| std::fs::read_to_string(waiting_file(&f)).ok()).unwrap_or_default().lines().filter(|k| kept.0.contains_key(*k)).map(str::to_string).collect();
        Edition { on: false, asked: None, chosen: None, opened: 0, kept, shown: None, outlined: false, waiting, sending: None, trouble, capture }
    }

    /// Sends what waits, aside: the program goes on meanwhile.
    fn send(&mut self, ctx: &egui::Context) {
        if self.sending.is_some() || self.waiting.is_empty() {
            return;
        }
        let Some(repo) = envoi::repository(self.capture) else {
            self.trouble = Some("Gardé ici, pas envoyé : le dépôt de planetgen est introuvable à côté du programme".into());
            return;
        };
        let changes = Touches(self.waiting.iter().filter_map(|k| Some((k.clone(), self.kept.0.get(k)?.clone()))).collect());
        let (tell, come) = mpsc::channel();
        let ctx = ctx.clone();
        std::thread::spawn(move || {
            let how = envoi::send(&repo, &changes);
            let _ = tell.send((changes, how));
            ctx.request_repaint();
        });
        self.sending = Some(come);
    }

    /// What became of it; a word for the user when it went well.
    fn listen(&mut self, ctx: &egui::Context) -> Option<String> {
        let (sent, how) = match self.sending.as_ref()?.try_recv() {
            Ok(told) => told,
            Err(mpsc::TryRecvError::Empty) => return None,
            Err(mpsc::TryRecvError::Disconnected) => (Touches::default(), Err("l'envoi s'est arrêté".into())),
        };
        self.sending = None;
        match how {
            Ok(commit) => {
                // (What was changed again meanwhile goes next.)
                self.waiting.retain(|k| !sent.0.contains_key(k) || sent.0.get(k) != self.kept.0.get(k));
                self.trouble = Touches::file().and_then(|f| write_whole(&waiting_file(&f), &self.waiting.iter().map(|k| format!("{k}\n")).collect::<String>()).err());
                self.send(ctx);
                Some(commit.map_or_else(|| "Réglage déjà sur GitHub".into(), |c| format!("Réglage envoyé sur GitHub (commit {c})")))
            }
            Err(e) => {
                self.trouble = Some(format!("Gardé ici, mais PAS envoyé sur GitHub : {e}"));
                None
            }
        }
    }

    /// What is under the pictures' colours now: what is kept, and what the menu tries.
    fn now(&self, world: &planetgen_core::Preset, time: f64) -> Touches {
        let mut all = self.kept.over_built_in();
        if let Some(c) = &self.chosen {
            let mut touch = c.touch.clone();
            let t = (time - c.since) / BLINK;
            if t < 1.0 {
                let wave = (t * std::f64::consts::TAU).sin().powi(2) as f32;
                touch.luminance = touch.luminance * (1.0 + 1.5 * wave) + 0.15 * wave;
            }
            all.0.insert(c.what.key(world, c.scope), touch);
        }
        all
    }
}

impl super::App {
    /// K enters and leaves the mode; Escape closes the menu, then leaves.
    pub(crate) fn edition_key(&mut self, ctx: &egui::Context) {
        if let Some(text) = self.edition.listen(ctx) {
            self.notice = Some((text, 8.0));
        }
        if self.bare || self.view.ground.is_none() && self.edition.chosen.is_some() {
            self.edition.chosen = None;
        }
        if self.bare {
            self.edition.on = false;
        }
        let typing = ctx.egui_wants_keyboard_input();
        let (key, leave) = ctx.input_mut(|i| {
            // (Held down, it would come and go.)
            let fresh = i.events.iter().any(|e| matches!(e, egui::Event::Key { key: egui::Key::K, pressed: true, repeat: false, .. }));
            let usable = !typing && !i.modifiers.any();
            (usable && i.consume_key(egui::Modifiers::NONE, egui::Key::K) && fresh, self.edition.on && usable && i.consume_key(egui::Modifiers::NONE, egui::Key::Escape))
        });
        if key && !self.bare {
            self.edition.on = !self.edition.on;
            self.edition.chosen = None;
            self.edition.asked = None;
        } else if leave && self.edition.chosen.take().is_none() {
            self.edition.on = false;
        }
        if self.edition.outlined != self.edition.chosen.is_some() {
            self.edition.outlined = self.edition.chosen.is_some();
            self.renderer.outline(self.edition.chosen.as_ref().map(|c| &c.what));
            self.last_render = None;
            ctx.request_repaint();
        }
        // What is tried shows at once.
        let now = self.edition.now(&self.preset, ctx.input(|i| i.time));
        if self.edition.shown.as_ref() != Some(&now) {
            self.renderer.set_touches(now.clone());
            self.edition.shown = Some(now);
            self.last_render = None;
            ctx.request_repaint();
        }
    }

    /// A click on the picture of the planet.
    pub(crate) fn edition_click(&mut self, ctx: &egui::Context, response: &egui::Response) {
        let Some(at) = response.interact_pointer_pos().filter(|_| self.edition.on && response.clicked()) else { return };
        if self.view.ground.is_none() {
            self.notice = Some(("Descendez plus près du sol : d'ici, on ne distingue pas les objets".into(), 6.0));
            return;
        }
        let to = (at - response.rect.min) / response.rect.size();
        self.renderer.pick([to.x, to.y]);
        self.edition.chosen = None;
        self.edition.asked = Some(at);
        self.last_render = None;
        ctx.request_repaint();
    }

    /// Once the picture that was asked about is drawn.
    pub(crate) fn edition_picked(&mut self, ctx: &egui::Context, device: &eframe::wgpu::Device) {
        let Some(at) = self.edition.asked.take() else { return };
        let Some(what) = self.renderer.picked(device) else {
            self.notice = Some(("Rien à régler ici : le ciel, les nuages et la fumée ne se changent pas avec K".into(), 6.0));
            return;
        };
        self.edition.opened += 1;
        self.edition.outlined = false;
        let scope = Scope::Part;
        let touch = self.edition.kept.over_built_in().0.remove(&what.key(&self.preset, scope)).unwrap_or_default();
        self.edition.chosen = Some(Chosen { what, scope, bare: bare(&what, &touch), touch, at, since: ctx.input(|i| i.time) });
        ctx.request_repaint();
    }

    /// The line that says the mode is on, what was not sent, and the menu.
    pub(crate) fn edition_window(&mut self, ctx: &egui::Context, view: egui::Rect) {
        let e = &mut self.edition;
        if !e.on {
            return;
        }
        let mut again = false;
        egui::Area::new(egui::Id::unique("edition")).pivot(egui::Align2::CENTER_TOP).fixed_pos(view.center_top() + egui::vec2(0.0, 10.0)).show(ctx, |ui| {
            egui::Frame::popup(ui.style()).show(ui, |ui| {
                ui.label("Changer un objet : cliquez dessus. K ou Échap : quitter");
                if e.sending.is_some() {
                    ui.small("Envoi sur GitHub…");
                } else if let Some(t) = &e.trouble {
                    ui.colored_label(egui::Color32::from_rgb(240, 130, 90), t);
                }
                if !e.waiting.is_empty() && e.sending.is_none() {
                    again = ui.button(format!("Renvoyer ({} en attente)", e.waiting.len())).clicked();
                }
            });
        });
        if again {
            e.send(ctx);
        }
        let Some(c) = &mut e.chosen else { return };
        let p = &self.preset;
        let object = c.what.object(p);
        let named = |scope: Scope| match (scope, c.what.part()) {
            (Scope::Part, Some(part)) => format!("{object} : {}", part.to_lowercase()),
            (Scope::Everywhere, Some(part)) => format!("{part}, sur tous les objets"),
            (Scope::Whole, _) => format!("{object} : en entier"),
            _ => object.clone(),
        };
        let (mut approve, mut cancel) = (false, false);
        let was = c.scope;
        // (On the side one did not click on: what is changed stays in sight.)
        let corner = if c.at.x < view.center().x { view.right_top() - egui::vec2(400.0, 0.0) } else { view.left_top() + egui::vec2(12.0, 0.0) };
        egui::Window::new("Changer en dur").id(egui::Id::unique(("edition", e.opened))).collapsible(false).resizable(false).default_pos(corner + egui::vec2(0.0, 70.0)).show(ctx, |ui| {
            ui.heading(&object);
            for &scope in c.what.scopes() {
                ui.radio_value(&mut c.scope, scope, named(scope));
            }
            ui.small(format!("Vaut pour tous les objets de cette sorte, sur toutes les planètes {}.", planetgen_render::world(p)));
            ui.separator();
            let t = &mut c.touch;
            let mut given = t.luminance * c.bare;
            super::slider_with(ui, &mut given, 0.0..=Touch::MOST * c.bare, "Luminance, là où vous avez cliqué", false);
            if given != t.luminance * c.bare {
                t.luminance = given / c.bare;
            }
            if c.what.has_night(c.scope) {
                super::slider_with(ui, &mut t.nuit, 0.0..=Touch::MOST, "Éclairage de nuit (1 : inchangé)", false);
            }
            super::slider_with(ui, &mut t.saturation, 0.0..=Touch::VIVID, "Saturation (1 : inchangée)", false);
            super::slider_with(ui, &mut t.temperature, Touch::KELVINS, "Température, K (6500 : inchangée)", false);
            ui.separator();
            ui.horizontal(|ui| {
                approve = ui.button("Valider et envoyer").clicked();
                cancel = ui.button("Annuler").clicked();
                if ui.add_enabled(!c.touch.is_neutral(), egui::Button::new("Comme au départ")).clicked() {
                    c.touch = Touch::default();
                }
            });
        });
        if c.scope != was {
            c.touch = e.kept.over_built_in().0.remove(&c.what.key(p, c.scope)).unwrap_or_default();
            c.bare = bare(&c.what, &c.touch);
            c.since = ctx.input(|i| i.time);
        }
        if ctx.input(|i| i.time) - c.since < BLINK || e.sending.is_some() {
            ctx.request_repaint();
        }
        if approve {
            let key = c.what.key(p, c.scope);
            // (Thousandths are enough, and read well.)
            let round = |v: f32| (v * 1000.0).round() / 1000.0;
            let touch = Touch { nom: format!("{} : {}", planetgen_render::world(p), named(c.scope)), luminance: round(c.touch.luminance), nuit: round(c.touch.nuit), saturation: round(c.touch.saturation), temperature: c.touch.temperature.round() };
            let kept = Touches::file().ok_or_else(|| "dossier du programme introuvable".to_string()).and_then(|f| keep(&f, &key, &touch, &mut e.waiting));
            match kept {
                Ok(all) => {
                    e.kept = all;
                    e.chosen = None;
                    e.trouble = None;
                    e.send(ctx);
                }
                // (The menu stays open, with what was set.)
                Err(why) => e.trouble = Some(format!("PAS enregistré : {why}")),
            }
        } else if cancel {
            e.chosen = None;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn what_is_approved_is_kept_first() {
        let dir = std::env::temp_dir().join(format!("planetgen-edition-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let file = dir.join("reglages-objets.json");
        let mut waiting = BTreeSet::new();
        let touch = |luminance| Touch { luminance, ..Default::default() };
        keep(&file, "ECP/1/30", &touch(2.0), &mut waiting).unwrap();
        keep(&file, "ECP/2/30", &touch(3.0), &mut waiting).unwrap();
        let back = Touches::beside(&file).unwrap();
        assert_eq!((back.0.len(), back.0["ECP/1/30"].luminance, waiting.len()), (2, 2.0, 2));
        assert_eq!(std::fs::read_to_string(waiting_file(&file)).unwrap(), "ECP/1/30\nECP/2/30\n");
        // A file that cannot be read is left as it is.
        std::fs::write(&file, "abîmé").unwrap();
        assert!(keep(&file, "ECP/3/30", &touch(2.0), &mut waiting).is_err());
        assert_eq!((std::fs::read_to_string(&file).unwrap().as_str(), waiting.len()), ("abîmé", 2));
        let _ = std::fs::remove_dir_all(&dir);
    }
}
