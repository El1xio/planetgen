//! The spaceship generator: one ship to look at closely and export, or the whole fleet of an
//! army side by side. The drawing is done by `shipgen`, in threads of its own.

use std::path::{Path, PathBuf};
use std::sync::mpsc::{Receiver, channel};

use eframe::egui::{self, Color32, Pos2, Rect, Sense, Vec2, vec2};
use shipgen::{Army, Class, Design, Image, Pose, Quality, Spec};

use crate::{crash, fresh_seed};

/// Final height of the ship's picture, and while a slider is dragged.
const FULL: Quality = Quality { height: 1900, over: 2 };
const DRAFT: Quality = Quality { height: 800, over: 1 };

#[derive(Clone, Copy, PartialEq, Eq)]
enum Page {
    Ship,
    Fleet,
}

/// A picture on its way: what it shows, and the thread's answer.
struct Job<K> {
    key: K,
    answer: Receiver<(Design, Image)>,
}

struct Drawn<K> {
    key: K,
    design: Design,
    texture: egui::TextureHandle,
}

fn start<K>(ctx: &egui::Context, key: K, spec: Spec, pose: Pose, q: Quality) -> Job<K> {
    let (tx, answer) = channel();
    let ctx = ctx.clone();
    std::thread::spawn(move || {
        let d = shipgen::build(spec, &pose);
        let i = shipgen::render(&d, &q);
        let _ = tx.send((d, i));
        ctx.request_repaint();
    });
    Job { key, answer }
}

/// The finished picture; an error when the thread died without one.
fn finish<K: Clone>(ctx: &egui::Context, job: &Job<K>) -> Option<Result<Drawn<K>, ()>> {
    match job.answer.try_recv() {
        Ok((design, i)) => {
            let image = egui::ColorImage::from_rgba_unmultiplied([i.width as usize, i.height as usize], &i.rgba);
            let options = egui::TextureOptions { mipmap_mode: Some(egui::TextureFilter::Linear), ..egui::TextureOptions::LINEAR };
            Some(Ok(Drawn { key: job.key.clone(), design, texture: ctx.load_texture("ship", image, options) }))
        }
        Err(std::sync::mpsc::TryRecvError::Empty) => None,
        Err(_) => Some(Err(())),
    }
}

type ShipKey = (Spec, Pose, bool);

pub struct ShipUi {
    pub spec: Spec,
    pub pose: Pose,
    page: Page,
    code: String,
    status: String,
    dir: PathBuf,
    ship: Option<Drawn<ShipKey>>,
    job: Option<Job<ShipKey>>,
    /// The last picture that could not be drawn, not to be tried again and again.
    failed: Option<ShipKey>,
    /// The fleet of an army: a ship per class, drawn one after the other.
    fleet: Vec<Drawn<Spec>>,
    fleet_job: Option<Job<Spec>>,
    fleet_seed: u32,
    fleet_failed: Vec<Spec>,
    zoom: f32,
    pan: Vec2,
    export_height: u32,
    export: Option<Receiver<Result<PathBuf, String>>>,
    exported: Option<PathBuf>,
}

impl ShipUi {
    pub fn new(dir: PathBuf, fleet: bool) -> ShipUi {
        let spec = Spec { army: Army::Empire, class: Class::Battleship, seed: 0xB99A };
        ShipUi {
            spec,
            pose: Pose::default(),
            page: if fleet { Page::Fleet } else { Page::Ship },
            code: spec.code(),
            status: String::new(),
            dir,
            ship: None,
            job: None,
            failed: None,
            fleet: Vec::new(),
            fleet_job: None,
            fleet_seed: 1,
            fleet_failed: Vec::new(),
            zoom: 1.0,
            pan: Vec2::ZERO,
            export_height: 4096,
            export: None,
            exported: None,
        }
    }

    pub fn open_code(&mut self, code: &str) {
        match Spec::parse(code) {
            Ok(s) => {
                self.set(s);
                self.status.clear();
            }
            Err(e) => self.status = format!("Code refusé : {e}"),
        }
    }

    fn set(&mut self, s: Spec) {
        self.spec = s;
        self.code = s.code();
        self.page = Page::Ship;
        self.zoom = 1.0;
        self.pan = Vec2::ZERO;
    }

    fn fleet_spec(&self, class: Class) -> Spec {
        Spec { army: self.spec.army, class, seed: self.fleet_seed }
    }

    fn missing(&self) -> Option<Spec> {
        Class::ALL.into_iter().map(|c| self.fleet_spec(c)).find(|s| !self.fleet_failed.contains(s) && !self.fleet.iter().any(|d| d.key == *s))
    }

    /// Whether what is on screen is still being drawn, or a file written.
    pub fn busy(&self) -> bool {
        self.export.is_some() || match self.page {
            Page::Ship => self.job.is_some() || self.ship.is_none() && self.failed.is_none(),
            Page::Fleet => self.fleet_job.is_some() || self.missing().is_some(),
        }
    }

    pub fn ui(&mut self, root: &mut egui::Ui) {
        self.work(root.ctx());
        egui::Panel::left("ship_controls").resizable(true).default_size(330.0).size_range(270.0..=480.0).show(root, |ui| {
            egui::ScrollArea::vertical().show(ui, |ui| self.controls(ui));
        });
        egui::CentralPanel::default().frame(egui::Frame::NONE.fill(Color32::from_rgb(9, 12, 21))).show(root, |ui| match self.page {
            Page::Ship => self.close_up(ui),
            Page::Fleet => self.line_up(ui),
        });
    }

    /// Collects finished pictures and starts the next ones.
    fn work(&mut self, ctx: &egui::Context) {
        if let Some(done) = self.job.as_ref().and_then(|j| finish(ctx, j)) {
            match done {
                Ok(d) => self.ship = Some(d),
                Err(()) => {
                    self.failed = self.job.as_ref().map(|j| j.key);
                    self.status = "Ce vaisseau n'a pas pu être dessiné".into();
                }
            }
            self.job = None;
        }
        let key = (self.spec, self.pose, ctx.dragged_id().is_none());
        // A finished picture is not drawn again as a draft when something else is dragged.
        let shown = self.ship.as_ref().is_some_and(|d| d.key == key || d.key == (key.0, key.1, true));
        if self.page == Page::Ship && self.job.is_none() && !shown && self.failed != Some(key) {
            self.job = Some(start(ctx, key, key.0, key.1, if key.2 { FULL } else { DRAFT }));
        }

        if let Some(done) = self.fleet_job.as_ref().and_then(|j| finish(ctx, j)) {
            match done {
                Ok(d) => self.fleet.push(d),
                Err(()) => self.fleet_failed.extend(self.fleet_job.as_ref().map(|j| j.key)),
            }
            self.fleet_job = None;
        }
        if self.page == Page::Fleet && self.fleet_job.is_none() {
            let (army, seed) = (self.spec.army, self.fleet_seed);
            self.fleet.retain(|d| d.key.army == army && d.key.seed == seed);
            if let Some(s) = self.missing() {
                // Larger ships are shown larger.
                let k = Class::ALL.iter().position(|c| *c == s.class).unwrap_or(0) as u32;
                self.fleet_job = Some(start(ctx, s, s, Pose::default(), Quality { height: 420 + 70 * k, over: 2 }));
            }
        }

        if let Some(done) = self.export.as_ref().and_then(|r| match r.try_recv() {
            Ok(x) => Some(x),
            Err(std::sync::mpsc::TryRecvError::Empty) => None,
            Err(_) => Some(Err("le dessin s'est arrêté".into())),
        }) {
            self.export = None;
            match done {
                Ok(p) => {
                    self.status = format!("Enregistré : {}", p.display());
                    self.exported = Some(p);
                }
                Err(e) => self.status = format!("Erreur : {e}"),
            }
        }
    }

    fn controls(&mut self, ui: &mut egui::Ui) {
        ui.add_space(4.0);
        ui.horizontal(|ui| {
            ui.heading("Space Ship Generator");
            ui.weak("alpha 0.0.1");
        });
        ui.horizontal(|ui| {
            ui.selectable_value(&mut self.page, Page::Ship, "Vaisseau");
            ui.selectable_value(&mut self.page, Page::Fleet, "Flotte de l'armée");
        });
        ui.separator();

        ui.strong("Armée");
        let before = self.spec;
        egui::Grid::new("armies").num_columns(2).show(ui, |ui| {
            for (k, a) in Army::ALL.into_iter().enumerate() {
                ui.selectable_value(&mut self.spec.army, a, a.name()).on_hover_text(a.motto());
                if k % 2 == 1 {
                    ui.end_row();
                }
            }
        });
        ui.weak(self.spec.army.motto());
        ui.add_space(6.0);

        if self.page == Page::Fleet {
            if self.spec != before {
                self.code = self.spec.code();
            }
            if ui.button("🎲 Nouvelle flotte").on_hover_text("Un autre vaisseau de chaque classe pour cette armée").clicked() {
                self.fleet_seed = fresh_seed(ui);
            }
            ui.add_space(6.0);
            ui.weak("Un clic sur un vaisseau l'ouvre. Les tailles suivent les classes, mais sont resserrées : à l'échelle, un chasseur serait un point à côté d'un cuirassé.");
            return;
        }

        ui.strong("Classe");
        egui::Grid::new("classes").num_columns(3).show(ui, |ui| {
            for (k, c) in Class::ALL.into_iter().enumerate() {
                ui.selectable_value(&mut self.spec.class, c, c.name());
                if k % 3 == 2 {
                    ui.end_row();
                }
            }
        });
        if self.spec != before {
            self.set(self.spec);
        }
        ui.add_space(6.0);
        ui.horizontal(|ui| {
            if ui.button("🎲 Autre design").on_hover_text("Même armée, même classe, autre vaisseau").clicked() {
                self.set(Spec { seed: fresh_seed(ui), ..self.spec });
            }
            if ui.button("🎲 Tout au hasard").clicked() {
                let s = fresh_seed(ui);
                let (a, c) = (s as usize % Army::ALL.len(), (s >> 8) as usize % Class::ALL.len());
                self.set(Spec { army: Army::ALL[a], class: Class::ALL[c], seed: s });
            }
        });
        ui.horizontal(|ui| {
            let typed = ui.add(egui::TextEdit::singleline(&mut self.code).desired_width(200.0));
            let enter = typed.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter));
            if ui.button("Charger").on_hover_text("Un code recrée exactement le même vaisseau").clicked() || enter {
                let code = self.code.clone();
                self.open_code(&code);
            }
        });
        ui.separator();

        ui.add(egui::Slider::new(&mut self.pose.aim, -150.0..=150.0).suffix("°").fixed_decimals(0).text("Tourelles"));
        ui.add(egui::Slider::new(&mut self.pose.thrust, 0.0..=1.0).text("Propulsion"));
        ui.add(egui::Slider::new(&mut self.pose.wear, 0.0..=1.0).text("Usure"));
        ui.separator();

        ui.strong("Exporter");
        ui.horizontal(|ui| {
            egui::ComboBox::from_id_salt("ship-size").width(90.0).selected_text(format!("{} px", self.export_height)).show_ui(ui, |ui| {
                for h in [512, 1024, 2048, 4096, 8192] {
                    ui.selectable_value(&mut self.export_height, h, format!("{h} px"));
                }
            });
            ui.add_enabled_ui(self.export.is_none(), |ui| {
                if ui.button("💾 PNG").on_hover_text("Fond transparent, le nez en haut, dans le dossier « vaisseaux »").clicked() {
                    self.save(ui.ctx(), true);
                }
                if ui.button("💾 SVG").on_hover_text("Dessin vectoriel simplifié : mêmes pièces, sans blindage détaillé ni salissures").clicked() {
                    self.save(ui.ctx(), false);
                }
            });
            if self.export.is_some() {
                ui.spinner();
            }
        });
        if !self.status.is_empty() {
            ui.add(egui::Label::new(&self.status).wrap());
        }
        if let Some(p) = &self.exported {
            if ui.button("Ouvrir le dossier").clicked() {
                crash::reveal(p);
            }
        }
        ui.separator();
        if let Some(d) = self.ship.as_ref().filter(|d| d.key.0 == self.spec) {
            sheet(ui, &d.design);
        }
    }

    fn save(&mut self, ctx: &egui::Context, png: bool) {
        let (spec, pose, height, dir) = (self.spec, self.pose, self.export_height, self.dir.clone());
        let (tx, rx) = channel();
        let ctx = ctx.clone();
        self.export = Some(rx);
        self.status.clear();
        std::thread::spawn(move || {
            let _ = tx.send(write(&dir, spec, &pose, png.then_some(height)));
            ctx.request_repaint();
        });
    }

    fn close_up(&mut self, ui: &mut egui::Ui) {
        let (resp, painter) = ui.allocate_painter(ui.available_size(), Sense::click_and_drag());
        let area = resp.rect;
        if resp.dragged() {
            self.pan += resp.drag_delta();
        }
        if resp.double_clicked() {
            self.zoom = 1.0;
            self.pan = Vec2::ZERO;
        }
        if let Some(at) = resp.hover_pos() {
            let scroll = ui.input(|i| i.smooth_scroll_delta.y);
            if scroll != 0.0 {
                let z = (self.zoom * (scroll * 0.004).exp()).clamp(0.4, 12.0);
                // What is under the mouse stays there.
                let from = at - area.center() - self.pan;
                self.pan -= from * (z / self.zoom - 1.0);
                self.zoom = z;
            }
        }
        stars(&painter, area, self.pan * 0.06);
        let Some(d) = &self.ship else {
            painter.text(area.center(), egui::Align2::CENTER_CENTER, "Dessin…", egui::FontId::proportional(18.0), Color32::GRAY);
            return;
        };
        let size = d.texture.resolution_vec2();
        let fit = ((area.height() - 24.0) / size.y).min((area.width() - 24.0) / size.x);
        let r = Rect::from_center_size(area.center() + self.pan, size * fit * self.zoom);
        painter.image(d.texture.id(), r, UV, Color32::WHITE);
        let hint = "molette : zoomer · glisser : déplacer · double-clic : recadrer";
        painter.text(area.left_bottom() + vec2(12.0, -10.0), egui::Align2::LEFT_BOTTOM, hint, egui::FontId::proportional(12.0), Color32::from_gray(110));
    }

    fn line_up(&mut self, ui: &mut egui::Ui) {
        let (resp, painter) = ui.allocate_painter(ui.available_size(), Sense::click());
        let area = resp.rect;
        stars(&painter, area, Vec2::ZERO);
        painter.text(area.center_top() + vec2(0.0, 18.0), egui::Align2::CENTER_TOP, self.spec.army.name(), egui::FontId::proportional(26.0), Color32::from_gray(225));
        // Two lines, small ships in front: a height for each class, then all to scale.
        let wide = |d: &Drawn<Spec>| {
            let s = d.texture.resolution_vec2();
            s.x / s.y
        };
        let mut open = None;
        let body = Rect::from_min_max(area.min + vec2(16.0, 64.0), area.max - vec2(16.0, 12.0));
        for line in 0..2 {
            let classes = &Class::ALL[line * 5..line * 5 + 5];
            let share = [0.42, 0.58];
            let top = body.top() + if line == 0 { 0.0 } else { body.height() * share[0] };
            let h = body.height() * share[line] - 40.0;
            let of = |k: usize| if line == 0 { 0.5 + 0.125 * k as f32 } else { 0.8 + 0.05 * k as f32 };
            let ready: Vec<Option<&Drawn<Spec>>> = classes.iter().map(|c| self.fleet.iter().find(|d| d.key == self.fleet_spec(*c))).collect();
            let sizes: Vec<Vec2> = ready.iter().enumerate().map(|(k, d)| vec2(d.map_or(0.25, wide), 1.0) * h * of(k)).collect();
            let total: f32 = sizes.iter().map(|s| s.x).sum();
            let shrink = ((body.width() - 24.0 * 5.0) / total).min(1.0);
            let gap = (body.width() - total * shrink) / 5.0;
            let mut x = body.left() + gap * 0.5;
            for ((d, size), class) in ready.iter().zip(&sizes).zip(classes) {
                let size = *size * shrink;
                let r = Rect::from_min_size(Pos2::new(x, top + (h - size.y) * 0.5), size);
                x += size.x + gap;
                let label = Pos2::new(r.center().x, top + h + 6.0);
                painter.text(label, egui::Align2::CENTER_TOP, class.name(), egui::FontId::proportional(14.0), Color32::from_gray(200));
                let Some(d) = d else { continue };
                let over = resp.hover_pos().is_some_and(|p| r.expand(6.0).contains(p));
                if over {
                    painter.rect_filled(r.expand(6.0), 6.0, Color32::from_white_alpha(10));
                    ui.ctx().set_cursor_icon(egui::CursorIcon::PointingHand);
                    if resp.clicked() {
                        open = Some(d.key);
                    }
                }
                painter.image(d.texture.id(), r, UV, Color32::WHITE);
                painter.text(label + vec2(0.0, 16.0), egui::Align2::CENTER_TOP, &d.design.name, egui::FontId::proportional(11.0), Color32::from_gray(130));
            }
        }
        if let Some(s) = open {
            self.set(s);
        }
    }
}

const UV: Rect = Rect { min: Pos2::ZERO, max: Pos2::new(1.0, 1.0) };

/// Draws a ship at full size and writes it: a PNG of that height, or the SVG.
fn write(dir: &Path, spec: Spec, pose: &Pose, png: Option<u32>) -> Result<PathBuf, String> {
    std::fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    let d = shipgen::build(spec, pose);
    let Some(height) = png else {
        let path = dir.join(format!("{}.svg", spec.code()));
        std::fs::write(&path, shipgen::svg(&d)).map_err(|e| e.to_string())?;
        return Ok(path);
    };
    // Four samples a pixel would take gigabytes at the largest size.
    let i = shipgen::render(&d, &Quality { height, over: if height > 4096 { 1 } else { 2 } });
    let path = dir.join(format!("{}-{height}.png", spec.code()));
    let img = image::RgbaImage::from_raw(i.width, i.height, i.rgba).ok_or("taille d'image")?;
    img.save(&path).map_err(|e| e.to_string())?;
    Ok(path)
}

fn sheet(ui: &mut egui::Ui, d: &Design) {
    ui.heading(&d.name);
    ui.label(format!("{} — {}", d.spec.class.name(), d.spec.army.name()));
    let [x0, _, x1, _] = d.solid();
    let (n, barrels) = d.turrets;
    let mut rows = vec![
        ("Longueur", format!("{:.0} m", d.length)),
        ("Largeur", format!("{:.0} m", x1 - x0)),
        ("Équipage", d.crew.to_string()),
        ("Propulseurs", d.plumes.len().to_string()),
    ];
    if n > 0 {
        rows.push(("Tourelles", format!("{n} ({barrels} canons)")));
    }
    for (label, v) in [("Canons légers", d.light_guns), ("Silos à missiles", d.cells), ("Appareils", d.craft)] {
        if v > 0 {
            rows.push((label, v.to_string()));
        }
    }
    egui::Grid::new("ship-sheet").num_columns(2).striped(true).show(ui, |ui| {
        for (a, b) in rows {
            ui.weak(a);
            ui.label(b);
            ui.end_row();
        }
    });
}

/// A quiet sky behind the ships.
fn stars(p: &egui::Painter, area: Rect, shift: Vec2) {
    let mut x = 0x9e37_79b9u32;
    let mut f = || {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        x as f32 / u32::MAX as f32
    };
    for _ in 0..320 {
        let (u, v, s) = (f(), f(), f());
        let at = vec2(u * area.width() + shift.x * (0.4 + s), v * area.height() + shift.y * (0.4 + s));
        let at = area.min + vec2(at.x.rem_euclid(area.width()), at.y.rem_euclid(area.height()));
        p.circle_filled(at, 0.4 + s * s * 0.9, Color32::from_rgb(190, 205, 235).gamma_multiply(0.15 + 0.5 * s * s));
    }
}
