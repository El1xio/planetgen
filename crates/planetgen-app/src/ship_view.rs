//! The spaceship generator: the six ships proposed side by side, then one to look at closely.
//! The closer the look, the finer it is drawn: the part in view is lit again at the scale of
//! the screen. The drawing is done by `shipgen`, in threads of its own.

use std::path::{Path, PathBuf};
use std::sync::mpsc::{Receiver, TryRecvError, channel};

use eframe::egui::{self, Color32, Pos2, Rect, Sense, Vec2, vec2};
use shipgen::{Design, Hull, Image, Pose, Spec, View};

use crate::{crash, fresh_seed};

/// Height of the whole ship's picture, and while a slider is dragged.
const FULL: (u32, u32) = (1900, 2);
const DRAFT: (u32, u32) = (800, 1);
/// Finest scale on screen, pixels a metre.
const FINEST: f32 = 420.0;
/// The largest side of a picture to export.
const LARGEST: u32 = 30_000;

#[derive(Clone, Copy, PartialEq, Eq)]
enum Page {
    Gallery,
    Ship,
}

/// A picture on its way: what it shows, and the thread's answer.
struct Job<K> {
    key: K,
    answer: Receiver<(Design, View, Image)>,
}

struct Drawn<K> {
    key: K,
    design: Design,
    view: View,
    texture: egui::TextureHandle,
}

fn start<K>(ctx: &egui::Context, key: K, spec: Spec, pose: Pose, view: impl FnOnce(&Design) -> View + Send + 'static) -> Job<K> {
    let (tx, answer) = channel();
    let ctx = ctx.clone();
    std::thread::spawn(move || {
        let d = shipgen::build(spec, &pose);
        let v = view(&d);
        let i = shipgen::render(&d, &v);
        let _ = tx.send((d, v, i));
        ctx.request_repaint();
    });
    Job { key, answer }
}

/// The finished picture; an error when the thread died without one.
fn finish<K: Clone>(ctx: &egui::Context, job: &Job<K>) -> Option<Result<Drawn<K>, ()>> {
    match job.answer.try_recv() {
        Ok((design, view, i)) => {
            let image = egui::ColorImage::from_rgba_unmultiplied([i.width as usize, i.height as usize], &i.rgba);
            let options = egui::TextureOptions { mipmap_mode: Some(egui::TextureFilter::Linear), ..egui::TextureOptions::LINEAR };
            Some(Ok(Drawn { key: job.key.clone(), design, view, texture: ctx.load_texture("ship", image, options) }))
        }
        Err(TryRecvError::Empty) => None,
        Err(TryRecvError::Disconnected) => Some(Err(())),
    }
}

type ShipKey = (Spec, Pose, bool);
type CloseKey = (Spec, Pose, View);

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
    /// The part in view, at the scale of the screen; what it should be, and since when.
    close: Option<Drawn<CloseKey>>,
    close_job: Option<Job<CloseKey>>,
    wanted: Option<(CloseKey, f64)>,
    gallery: Vec<Drawn<Spec>>,
    gallery_job: Option<Job<Spec>>,
    gallery_failed: Vec<Spec>,
    /// The livery of the gallery.
    livery: u32,
    zoom: f32,
    pan: Vec2,
    /// Pixels a metre of the pictures exported.
    export_scale: u32,
    export: Option<Receiver<Result<PathBuf, String>>>,
    exported: Option<PathBuf>,
}

impl ShipUi {
    pub fn new(dir: PathBuf, gallery: bool) -> ShipUi {
        let spec = Spec { hull: Hull::Rapiere, seed: 0 };
        ShipUi {
            spec,
            pose: Pose::default(),
            page: if gallery { Page::Gallery } else { Page::Ship },
            code: spec.code(),
            status: String::new(),
            dir,
            ship: None,
            job: None,
            failed: None,
            close: None,
            close_job: None,
            wanted: None,
            gallery: Vec::new(),
            gallery_job: None,
            gallery_failed: Vec::new(),
            livery: 0,
            zoom: 1.0,
            pan: Vec2::ZERO,
            export_scale: 100,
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

    /// The view brought that many times closer.
    pub fn set_zoom(&mut self, z: f32) {
        self.zoom = z.max(0.4);
    }

    fn set(&mut self, s: Spec) {
        if s.hull != self.spec.hull || self.page != Page::Ship {
            self.zoom = 1.0;
            self.pan = Vec2::ZERO;
        }
        self.spec = s;
        self.code = s.code();
        self.page = Page::Ship;
    }

    fn missing(&self) -> Option<Spec> {
        Hull::ALL.into_iter().map(|hull| Spec { hull, seed: self.livery }).find(|s| !self.gallery_failed.contains(s) && !self.gallery.iter().any(|d| d.key == *s))
    }

    /// Whether what is on screen is still being drawn, or a file written.
    pub fn busy(&self) -> bool {
        self.export.is_some()
            || match self.page {
                Page::Ship => self.job.is_some() || self.close_job.is_some() || self.wanted.is_some() || self.ship.is_none() && self.failed.is_none(),
                Page::Gallery => self.gallery_job.is_some() || self.missing().is_some(),
            }
    }

    pub fn ui(&mut self, root: &mut egui::Ui) {
        self.work(root.ctx());
        egui::Panel::left("ship_controls").resizable(true).default_size(330.0).size_range(270.0..=480.0).show(root, |ui| {
            egui::ScrollArea::vertical().show(ui, |ui| self.controls(ui));
        });
        egui::CentralPanel::default().frame(egui::Frame::NONE.fill(Color32::from_rgb(7, 9, 15))).show(root, |ui| match self.page {
            Page::Ship => self.close_up(ui),
            Page::Gallery => self.line_up(ui),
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
            let (height, over) = if key.2 { FULL } else { DRAFT };
            self.job = Some(start(ctx, key, key.0, key.1, move |d| View::fit(d, height, over)));
        }

        // The part in view, once the view has been still for a moment.
        if let Some(done) = self.close_job.as_ref().and_then(|j| finish(ctx, j)) {
            self.close_job = None;
            self.close = done.ok();
            if self.close.is_none() {
                self.wanted = None;
            }
        }
        if let Some((key, since)) = self.wanted {
            if self.close.as_ref().is_some_and(|c| c.key == key) {
                self.wanted = None;
            } else if self.close_job.is_none() && self.job.is_none() {
                if ctx.input(|i| i.time) - since > 0.12 {
                    let view = key.2;
                    self.close_job = Some(start(ctx, key, key.0, key.1, move |_| view));
                } else {
                    ctx.request_repaint();
                }
            }
        }

        if let Some(done) = self.gallery_job.as_ref().and_then(|j| finish(ctx, j)) {
            match done {
                Ok(d) => self.gallery.push(d),
                Err(()) => self.gallery_failed.extend(self.gallery_job.as_ref().map(|j| j.key)),
            }
            self.gallery_job = None;
        }
        if self.page == Page::Gallery && self.gallery_job.is_none() {
            let livery = self.livery;
            self.gallery.retain(|d| d.key.seed == livery);
            if let Some(s) = self.missing() {
                self.gallery_job = Some(start(ctx, s, s, Pose::default(), |d| View::fit(d, 1000, 2)));
            }
        }

        if let Some(done) = self.export.as_ref().and_then(|r| match r.try_recv() {
            Ok(x) => Some(x),
            Err(TryRecvError::Empty) => None,
            Err(TryRecvError::Disconnected) => Some(Err("le dessin s'est arrêté".into())),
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
            ui.weak("alpha 0.0.4");
        });
        ui.horizontal(|ui| {
            ui.selectable_value(&mut self.page, Page::Gallery, "Les 6 propositions");
            ui.selectable_value(&mut self.page, Page::Ship, "Vaisseau");
        });
        ui.separator();

        if self.page == Page::Gallery {
            if ui.button("🎨 Autres couleurs").on_hover_text("Les mêmes vaisseaux dans une autre livrée").clicked() {
                self.livery = (self.livery + 1) % 12;
            }
            ui.add_space(6.0);
            ui.weak("Un clic sur un vaisseau l'ouvre : molette pour zoomer jusqu'au pilote. Ils sont montrés à la même hauteur ; leur vraie longueur est écrite dessous.");
            return;
        }

        let before = self.spec;
        egui::Grid::new("hulls").num_columns(2).show(ui, |ui| {
            for h in Hull::ALL {
                ui.selectable_value(&mut self.spec.hull, h, h.name());
                ui.weak(format!("{}, esprit {}", h.role(), h.spirit()));
                ui.end_row();
            }
        });
        if self.spec != before {
            let s = std::mem::replace(&mut self.spec, before);
            self.set(s);
        }
        ui.add_space(6.0);
        ui.horizontal(|ui| {
            if ui.button("🎨 Livrée suivante").on_hover_text("Couleurs et nom ; le vaisseau reste le même").clicked() {
                self.set(Spec { seed: self.spec.seed.wrapping_add(1), ..self.spec });
            }
            if ui.button("🎲 Au hasard").clicked() {
                let seed = fresh_seed(ui);
                self.set(Spec { seed, ..self.spec });
            }
        });
        ui.horizontal(|ui| {
            let typed = ui.add(egui::TextEdit::singleline(&mut self.code).desired_width(180.0));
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

        ui.strong("Exporter à l'échelle");
        let size = self.ship.as_ref().filter(|d| d.key.0 == self.spec).map(|d| View::whole(&d.design, self.export_scale as f32, 1).size());
        egui::ComboBox::from_id_salt("ship-scale").width(220.0).selected_text(scale_name(self.export_scale)).show_ui(ui, |ui| {
            for s in [10, 25, 50, 100, 200] {
                ui.selectable_value(&mut self.export_scale, s, scale_name(s));
            }
        });
        let fits = size.is_none_or(|s| s[0].max(s[1]) <= LARGEST);
        if let Some([w, h]) = size {
            ui.weak(format!("{w} × {h} pixels"));
        }
        if !fits {
            ui.colored_label(ui.visuals().warn_fg_color, format!("Trop grand : {LARGEST} pixels de côté au plus"));
        }
        ui.horizontal(|ui| {
            ui.add_enabled_ui(self.export.is_none() && fits, |ui| {
                if ui.button("💾 PNG").on_hover_text("Fond transparent, le nez en haut, dans le dossier « vaisseaux ». À la même échelle, tous les vaisseaux gardent leurs vraies proportions entre eux").clicked() {
                    self.save(ui.ctx(), true);
                }
            });
            ui.add_enabled_ui(self.export.is_none(), |ui| {
                if ui.button("💾 SVG").on_hover_text("Dessin vectoriel simplifié : mêmes pièces, sans reflets ni usure").clicked() {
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
        let (spec, pose, scale, dir) = (self.spec, self.pose, self.export_scale, self.dir.clone());
        let (tx, rx) = channel();
        let ctx = ctx.clone();
        self.export = Some(rx);
        self.status.clear();
        std::thread::spawn(move || {
            let _ = tx.send(write(&dir, spec, &pose, png.then_some(scale)));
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
        stars(&painter, area, self.pan * 0.04);
        let Some(d) = &self.ship else {
            painter.text(area.center(), egui::Align2::CENTER_CENTER, "Dessin…", egui::FontId::proportional(18.0), Color32::GRAY);
            return;
        };
        let ppp = ui.ctx().pixels_per_point();
        let [x0, y0, x1, y1] = d.view.area;
        let fit = ((area.height() - 24.0) / (y1 - y0)).min((area.width() - 24.0) / (x1 - x0));
        if let Some(at) = resp.hover_pos() {
            let scroll = ui.input(|i| i.smooth_scroll_delta.y);
            if scroll != 0.0 {
                let z = (self.zoom * (scroll * 0.004).exp()).clamp(0.4, (FINEST / ppp / fit).max(1.0));
                // What is under the mouse stays there.
                let from = at - area.center() - self.pan;
                self.pan -= from * (z / self.zoom - 1.0);
                self.zoom = z;
            }
        }
        // Points a metre, and where the middle of the picture is.
        let scale = fit * self.zoom;
        let middle = area.center() + self.pan;
        let (cx, cy) = ((x0 + x1) * 0.5, (y0 + y1) * 0.5);
        let place = |a: [f32; 4]| Rect::from_min_max(middle + vec2(a[0] - cx, a[1] - cy) * scale, middle + vec2(a[2] - cx, a[3] - cy) * scale);
        painter.image(d.texture.id(), place(d.view.area), UV, Color32::WHITE);

        // Closer than the whole picture is fine: the part in view, drawn for the screen.
        let settled = d.key == (self.spec, self.pose, true);
        if settled && scale * ppp > d.view.scale * 1.05 {
            let seen = area.intersect(place(d.view.area));
            if seen.is_positive() {
                let world = |p: Pos2| [(p.x - middle.x) / scale + cx, (p.y - middle.y) / scale + cy];
                let (a, b) = (world(seen.min), world(seen.max));
                let key = (self.spec, self.pose, View { area: [a[0], a[1], b[0], b[1]], scale: scale * ppp, over: 2 });
                if let Some(c) = self.close.as_ref().filter(|c| (c.key.0, c.key.1) == (self.spec, self.pose)) {
                    painter.with_clip_rect(area).image(c.texture.id(), place(c.view.area), UV, Color32::WHITE);
                }
                let known = self.wanted.is_some_and(|w| w.0 == key) || self.close.as_ref().is_some_and(|c| c.key == key);
                if !known {
                    self.wanted = Some((key, ui.input(|i| i.time)));
                    ui.ctx().request_repaint();
                }
            }
        } else {
            self.wanted = None;
        }
        // A rule: how long some metres are.
        let metres = [0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0].into_iter().find(|m| m * scale > 70.0).unwrap_or(50.0);
        let end = area.right_bottom() + vec2(-16.0, -16.0);
        let from = end - vec2(metres * scale, 0.0);
        let line = egui::Stroke::new(1.5, Color32::from_gray(170));
        painter.line_segment([from, end], line);
        for p in [from, end] {
            painter.line_segment([p, p - vec2(0.0, 6.0)], line);
        }
        painter.text(from.lerp(end, 0.5) - vec2(0.0, 5.0), egui::Align2::CENTER_BOTTOM, format!("{metres} m"), egui::FontId::proportional(12.0), Color32::from_gray(190));
        let hint = if self.close_job.is_some() { "affinage…" } else { "molette : zoomer · glisser : déplacer · double-clic : recadrer" };
        painter.text(area.left_bottom() + vec2(12.0, -10.0), egui::Align2::LEFT_BOTTOM, hint, egui::FontId::proportional(12.0), Color32::from_gray(110));
    }

    fn line_up(&mut self, ui: &mut egui::Ui) {
        let (resp, painter) = ui.allocate_painter(ui.available_size(), Sense::click());
        let area = resp.rect;
        stars(&painter, area, Vec2::ZERO);
        let mut open = None;
        let (cols, rows) = (3, 2);
        let cell = vec2(area.width() / cols as f32, area.height() / rows as f32);
        for (k, hull) in Hull::ALL.into_iter().enumerate() {
            let slot = Rect::from_min_size(area.min + vec2((k % cols) as f32 * cell.x, (k / cols) as f32 * cell.y), cell).shrink(8.0);
            let over = resp.hover_pos().is_some_and(|p| slot.contains(p));
            if over {
                painter.rect_filled(slot, 8.0, Color32::from_white_alpha(9));
                ui.ctx().set_cursor_icon(egui::CursorIcon::PointingHand);
                if resp.clicked() {
                    open = Some(Spec { hull, seed: self.livery });
                }
            }
            let foot = slot.center_bottom() - vec2(0.0, 36.0);
            painter.text(foot, egui::Align2::CENTER_TOP, hull.name(), egui::FontId::proportional(17.0), Color32::from_gray(225));
            let Some(d) = self.gallery.iter().find(|d| d.key.hull == hull) else { continue };
            let about = format!("{} · {:.0} m · esprit {}", hull.role(), d.design.length, hull.spirit());
            painter.text(foot + vec2(0.0, 20.0), egui::Align2::CENTER_TOP, about, egui::FontId::proportional(12.0), Color32::from_gray(140));
            let size = d.texture.resolution_vec2();
            let room = slot.size() - vec2(16.0, 52.0);
            let fit = (room.x / size.x).min(room.y / size.y);
            painter.image(d.texture.id(), Rect::from_center_size(slot.center_top() + vec2(0.0, 8.0 + room.y * 0.5), size * fit), UV, Color32::WHITE);
        }
        if let Some(s) = open {
            self.set(s);
        }
    }
}

const UV: Rect = Rect { min: Pos2::ZERO, max: Pos2::new(1.0, 1.0) };

fn scale_name(s: u32) -> String {
    match s {
        100 => "1:1 — 1 pixel = 1 cm".to_owned(),
        200 => "2:1 — 1 pixel = 5 mm".to_owned(),
        s => format!("1:{} — 1 pixel = {} cm", 100 / s, 100 / s),
    }
}

/// Draws a ship at that many pixels a metre and writes it: a PNG, or the SVG.
fn write(dir: &Path, spec: Spec, pose: &Pose, png: Option<u32>) -> Result<PathBuf, String> {
    std::fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    let d = shipgen::build(spec, pose);
    let Some(scale) = png else {
        let path = dir.join(format!("{}.svg", spec.code()));
        std::fs::write(&path, shipgen::svg(&d)).map_err(|e| e.to_string())?;
        return Ok(path);
    };
    let i = shipgen::render(&d, &View::whole(&d, scale as f32, 2));
    let path = dir.join(format!("{}-{scale}pxm.png", spec.code()));
    let img = image::RgbaImage::from_raw(i.width, i.height, i.rgba).ok_or("taille d'image")?;
    img.save(&path).map_err(|e| e.to_string())?;
    Ok(path)
}

fn sheet(ui: &mut egui::Ui, d: &Design) {
    let hull = d.spec.hull;
    ui.heading(format!("{} « {} »", hull.name(), d.name));
    ui.label(hull.role());
    let [x0, _, x1, _] = d.solid();
    let mut rows = vec![
        ("Longueur", format!("{:.0} m", d.length)),
        ("Envergure", format!("{:.0} m", x1 - x0)),
        ("Équipage", d.crew.to_string()),
        ("Propulseurs", d.plumes.len().to_string()),
    ];
    for (label, v) in [("Tourelles doubles", d.turrets), ("Canons fixes", d.guns), ("Missiles", d.missiles), ("Pièces modélisées", d.parts.len() as u32)] {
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
