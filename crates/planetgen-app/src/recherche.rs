//! The search panel of the city worlds (X): a quarter, a building, a model of tower; a click on one that was found
//! flies there. And the reminder of the keys at the bottom right of the view.

use std::sync::{Arc, mpsc};

use eframe::egui;
use glam::DVec3;
use planetgen_render::{Found, GroundCam, Offer, Seeker, Sought};

use crate::App;
use crate::landing::Descent;

#[derive(Default)]
pub(crate) struct Search {
    open: bool,
    text: String,
    /// The city what follows is about.
    city: Option<Seeker>,
    offered: Vec<Offer>,
    what: Option<Sought>,
    found: Vec<Found>,
    /// The search under way: it stops once this is dropped.
    job: Option<(mpsc::Receiver<Found>, Arc<()>)>,
    /// Which one was flown to last.
    gone: Option<usize>,
}

/// Lower case, without accents: "École" is found by "ecole".
fn plain(s: &str) -> String {
    s.to_lowercase().chars().map(|c| match c {
        'à' | 'â' | 'ä' => 'a',
        'é' | 'è' | 'ê' | 'ë' => 'e',
        'î' | 'ï' => 'i',
        'ô' | 'ö' => 'o',
        'ù' | 'û' | 'ü' => 'u',
        'ç' => 'c',
        '’' => '\'',
        c => c,
    }).collect()
}

/// Whether a line has every word of what is typed.
fn fits(o: &Offer, text: &str) -> bool {
    let line = plain(&format!("{} {}", o.family, o.name));
    plain(text).split_whitespace().all(|w| line.contains(w))
}

fn metres(m: f64) -> String {
    if m < 1000.0 { format!("{m:.0} m") } else { format!("{:.1} km", m / 1000.0).replace('.', ",") }
}

impl Search {
    pub(crate) fn busy(&self) -> bool {
        self.job.is_some()
    }

    /// Takes in what has been found since, the nearest first.
    fn listen(&mut self) {
        let Some((come, _)) = &self.job else { return };
        loop {
            match come.try_recv() {
                Ok(f) => {
                    let at = self.found.partition_point(|o| o.away <= f.away);
                    self.found.insert(at, f);
                    self.gone = self.gone.map(|g| g + usize::from(at <= g));
                }
                Err(mpsc::TryRecvError::Empty) => return,
                Err(mpsc::TryRecvError::Disconnected) => break,
            }
        }
        self.job = None;
    }
}

impl App {
    /// Where the camera is over the planet (planet-fixed direction).
    fn over_place(&self) -> DVec3 {
        self.view.ground.unwrap_or_else(|| GroundCam::from_orbit(&self.preset, &self.view)).dir.into()
    }

    /// The key of the panel, and what the search has found since.
    pub(crate) fn search_key(&mut self, ctx: &egui::Context) {
        self.search.listen();
        if self.bare || ctx.egui_wants_keyboard_input() || !ctx.input_mut(|i| !i.modifiers.any() && i.consume_key(egui::Modifiers::NONE, egui::Key::X)) {
            return;
        }
        if Seeker::of(&self.preset).is_some() {
            self.search.open = !self.search.open;
        } else {
            self.notice = Some(("La recherche ne marche que sur les écuménopoles".into(), 4.0));
        }
    }

    /// Looks for the nearest ones round the camera.
    pub(crate) fn seek(&mut self, rs: &eframe::egui_wgpu::RenderState, ctx: &egui::Context, what: Sought) {
        let (Some(city), Some(planet)) = (self.search.city, &self.planet) else { return };
        let built = match self.maps.towns(&rs.device, &rs.queue, planet, &self.preset) {
            Ok(built) => built,
            Err(e) => {
                self.status = format!("Recherche impossible : {e}");
                return;
            }
        };
        let (from, ctx) = (self.over_place(), ctx.clone());
        let (tell, come) = mpsc::channel();
        let alive = Arc::new(());
        let wanted = Arc::downgrade(&alive);
        std::thread::spawn(move || {
            city.seek(what, from, |d| built(d.to_array()), || wanted.strong_count() > 0, |f| {
                let _ = tell.send(f);
                ctx.request_repaint();
            });
            drop(tell);
            ctx.request_repaint();
        });
        let s = &mut self.search;
        (s.what, s.job, s.gone) = (Some(what), Some((come, alive)), None);
        s.found.clear();
    }

    /// Opens the panel on the first line that has these words, for the captures; false if there is none.
    pub(crate) fn search_for(&mut self, rs: &eframe::egui_wgpu::RenderState, ctx: &egui::Context, text: &str) -> bool {
        self.know_city();
        self.search.open = true;
        let what = self.search.offered.iter().find(|o| fits(o, text)).map(|o| o.what);
        if let Some(what) = what {
            self.seek(rs, ctx, what);
        }
        what.is_some()
    }

    /// Flies to one that was found; false if there is none of that number.
    pub(crate) fn go_to(&mut self, k: usize) -> bool {
        let Some(f) = self.search.found.get(k).copied() else { return false };
        self.search.gone = Some(k);
        self.come_down(Descent::above(f.view));
        true
    }

    /// Forgets what was found once the city is another one.
    fn know_city(&mut self) {
        let city = Seeker::of(&self.preset);
        if city != self.search.city {
            self.search = Search { open: self.search.open && city.is_some(), text: std::mem::take(&mut self.search.text), city, offered: city.map_or(Vec::new(), |c| c.offered()), ..Default::default() };
        }
    }

    /// The panel, at the right of the view.
    pub(crate) fn search_panel(&mut self, ctx: &egui::Context, rs: &eframe::egui_wgpu::RenderState, view: egui::Rect) {
        if !self.search.open {
            return;
        }
        self.know_city();
        let ready = self.planet.is_some() && !self.dirty;
        let s = &mut self.search;
        let (mut open, mut seek, mut go) = (s.open, None, None);
        egui::Window::new("Rechercher")
            .open(&mut open)
            .collapsible(false)
            .resizable(false)
            .pivot(egui::Align2::RIGHT_TOP)
            .fixed_pos(view.right_top() + egui::vec2(-10.0, 10.0))
            .default_width(270.0)
            .show(ctx, |ui| {
                ui.set_width(270.0);
                ui.add(egui::TextEdit::singleline(&mut s.text).hint_text("affaires, astroport, tour 12…").desired_width(f32::INFINITY));
                let room = (view.height() - 180.0).max(160.0);
                egui::ScrollArea::vertical().id_salt("offres").max_height(room * if s.what.is_some() { 0.4 } else { 0.6 }).auto_shrink([false, true]).show(ui, |ui| {
                    let mut family = "";
                    for o in s.offered.iter().filter(|o| fits(o, &s.text)) {
                        if o.family != family {
                            family = o.family;
                            ui.small(egui::RichText::new(family).strong());
                        }
                        if ui.add_enabled(ready, egui::Button::selectable(s.what == Some(o.what), &o.name)).clicked() {
                            seek = Some(o.what);
                        }
                    }
                    if family.is_empty() {
                        ui.small("Rien de ce nom dans cette ville");
                    }
                });
                if s.what.is_none() {
                    return;
                }
                ui.separator();
                ui.small(match (s.job.is_some(), s.found.is_empty()) {
                    (true, _) => "Recherche…",
                    (false, true) => "Aucun à moins de 800 km d'ici",
                    (false, false) => "Les plus proches du point de départ ; un clic pour y aller",
                });
                egui::ScrollArea::vertical().id_salt("trouves").max_height(room * 0.5).min_scrolled_height(room * 0.5).auto_shrink([false, true]).show(ui, |ui| {
                    for (k, f) in s.found.iter().enumerate() {
                        let high = match s.what {
                            // (Over the usual roofs only: that is what one looks for.)
                            _ if f.tall < 120.0 => String::new(),
                            Some(Sought::Quarter(_)) => format!(", jusqu'à {:.0} m de haut", f.tall),
                            _ => format!(", {:.0} m de haut", f.tall),
                        };
                        let text = format!("{}. à {}{high}", k + 1, metres(f.away));
                        if ui.selectable_label(s.gone == Some(k), text).clicked() {
                            go = Some(k);
                        }
                    }
                });
            });
        s.open = open;
        if let Some(what) = seek {
            self.seek(rs, ctx, what);
        }
        if let Some(k) = go {
            self.go_to(k);
        }
    }

    /// The keys, small and grey at the bottom right of a view; not in the capture and contemplative modes.
    pub(crate) fn key_hints(&self, ui: &egui::Ui, view: egui::Rect) {
        if self.bare || self.contemplation.is_some() {
            return;
        }
        let planet = self.mode == crate::Mode::Planet;
        let keys = [(true, "F2  masquer l'interface"), (true, "F3  lumière"), (planet && self.preset.is_city_world(), "X  rechercher"), (planet, "K  changer un objet"), (planet, "ZQSD  se déplacer")];
        let text = keys.iter().filter(|k| k.0).map(|k| k.1).collect::<Vec<_>>().join("\n");
        let at = view.right_bottom() - egui::vec2(10.0, 8.0);
        for (shift, color) in [(1.0, egui::Color32::from_black_alpha(150)), (0.0, egui::Color32::from_gray(150))] {
            // (Each line against the right side.)
            let mut job = egui::text::LayoutJob::simple(text.clone(), egui::FontId::proportional(11.0), color, f32::INFINITY);
            job.halign = egui::Align::RIGHT;
            let drawn = ui.painter().layout_job(job);
            ui.painter().galley(at + egui::vec2(shift, shift - drawn.size().y), drawn, color);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn words_find_their_line() {
        let o = Offer { family: "Bâtiments", name: "Arène".into(), what: Sought::Esplanade };
        assert!(fits(&o, "") && fits(&o, "arene") && fits(&o, "ARÈNE bat"));
        assert!(!fits(&o, "arene port"));
    }
}
