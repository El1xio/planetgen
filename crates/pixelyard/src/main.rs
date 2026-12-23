#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]

//! Chantier Pixel: pick a yard and a class, look at the proposals, ask for relatives of the
//! one you like, export it.
//!
//!     chantier-pixel [--code PIX1-…] [--onglet propositions|proches|flotte|vue|favoris]
//!                    [--screenshot FICHIER.png --size 1600x950 --scale 1 --clics X,Y;X,Y --zoom 0.5]

mod headless;
mod shop;

use std::collections::HashMap;
use std::path::PathBuf;
use std::sync::mpsc::{Receiver, Sender, channel};

use eframe::egui::{self, Align2, Color32, FontId, Pos2, Rect, RichText, Sense, Stroke, StrokeKind, Vec2, pos2, vec2};
use pixelship::{Class, SCALE, Spec, Sprite, Yard};
use shop::{PIXELS, Shop, colour_image, giant, level};

const UV: Rect = Rect { min: Pos2::ZERO, max: Pos2 { x: 1.0, y: 1.0 } };
const VOID: Color32 = Color32::from_rgb(8, 10, 16);
const PANEL: Color32 = Color32::from_rgb(15, 18, 26);
const CARD: Color32 = Color32::from_rgb(17, 21, 31);
const EDGE: Color32 = Color32::from_rgb(38, 45, 60);
const TEXT: Color32 = Color32::from_rgb(206, 212, 222);
const DIM: Color32 = Color32::from_rgb(126, 136, 154);
/// Proposals per page; for the giants, one of each layout: they take a while.
const PAGE: u32 = 12;
const FEW: u32 = 6;
/// Side of the tiles of a close-up.
const TILE: i32 = 1024;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Tab {
    Proposals,
    Relatives,
    Fleet,
    Closeup,
    Favourites,
}

const TABS: [(Tab, &str, &str); 5] = [
    (Tab::Proposals, "Propositions", "propositions"),
    (Tab::Relatives, "Proches", "proches"),
    (Tab::Fleet, "Flotte", "flotte"),
    (Tab::Closeup, "Vue rapprochée", "vue"),
    (Tab::Favourites, "Favoris", "favoris"),
];

#[derive(Default, Clone)]
pub struct Args {
    code: Option<String>,
    tab: Option<String>,
    screenshot: Option<PathBuf>,
    size: Option<[f32; 2]>,
    scale: Option<f32>,
    /// Clicks made before the capture.
    clicks: Vec<egui::Pos2>,
    /// Scale of the close-up.
    zoom: Option<f32>,
}

impl Args {
    fn read() -> Result<Args, String> {
        let mut a = Args::default();
        let mut it = std::env::args().skip(1);
        while let Some(k) = it.next() {
            let v = it.next().ok_or(format!("{k} attend une valeur"))?;
            match k.as_str() {
                "--code" => a.code = Some(v),
                "--onglet" => a.tab = Some(v),
                "--screenshot" => a.screenshot = Some(v.into()),
                "--zoom" => a.zoom = v.parse().ok(),
                "--scale" => a.scale = v.parse().ok(),
                "--clics" => a.clicks = v.split(';').filter_map(|p| p.split_once(',')).filter_map(|(x, y)| Some(pos2(x.parse().ok()?, y.parse().ok()?))).collect(),
                "--size" => a.size = v.split_once('x').and_then(|(w, h)| Some([w.parse().ok()?, h.parse().ok()?])),
                _ => return Err(format!("option {k} inconnue")),
            }
        }
        Ok(a)
    }
}

fn main() -> eframe::Result {
    let args = match Args::read() {
        Ok(a) => a,
        Err(e) => {
            eprintln!("{e}");
            std::process::exit(2);
        }
    };
    if args.screenshot.is_some() {
        if let Err(e) = headless::run(&args) {
            eprintln!("{e:#}");
            std::process::exit(1);
        }
        return Ok(());
    }
    let s = Spec::new(Yard::Cinabre, Class::Chasseur, 2).draw();
    let side = s.w.max(s.h);
    let mut icon = Sprite::sheet(side, side, [0; 4]);
    s.over(&mut icon, (side - s.w) / 2, (side - s.h) / 2);
    let icon = icon.halved();
    let options = eframe::NativeOptions {
        renderer: eframe::Renderer::Wgpu,
        viewport: egui::ViewportBuilder::default()
            .with_title("Chantier Pixel")
            .with_inner_size(args.size.unwrap_or([1600.0, 950.0]))
            .with_min_inner_size([1180.0, 640.0])
            .with_icon(egui::IconData { width: icon.w as u32, height: icon.h as u32, rgba: icon.rgba }),
        ..Default::default()
    };
    eframe::run_native("chantier-pixel", options, Box::new(move |cc| Ok(Box::new(App::new(&cc.egui_ctx, &args)))))
}

pub struct App {
    shop: Shop,
    tab: Tab,
    yard: Yard,
    class: Class,
    livery: u8,
    /// First seed of the page of proposals; only this silhouette, if one is chosen.
    base: u32,
    layout: Option<u32>,
    fleet: u32,
    picked: Spec,
    favourites: Vec<Spec>,
    code: String,
    note: String,
    engines: bool,
    export_scale: i32,
    zoom: f32,
    pan: Vec2,
    /// The ship the close-up was last framed on.
    framed: Option<Spec>,
    /// The picked ship, how many times halved, its texture: in the panel, in the close-up.
    still_view: [Option<(Spec, usize, egui::TextureHandle)>; 2],
    /// Its flames: the beat, the texture, where they go on the ship.
    fire: [Option<(u32, egui::TextureHandle, [i32; 4])>; 2],
    /// Pieces of a giant seen closely: halvings, column, row; and when each was last seen.
    tiles: HashMap<(usize, i32, i32), (egui::TextureHandle, u64)>,
    tiled: Option<Spec>,
    frame: u64,
    /// Exports finish on their own.
    saved: (Sender<String>, Receiver<String>),
    saving: u32,
    started: std::time::Instant,
    still: bool,
}

fn folder() -> PathBuf {
    let here = std::env::current_exe().ok().and_then(|p| p.parent().map(|p| p.to_path_buf())).unwrap_or_default();
    here.join("vaisseaux-pixel")
}

fn chance() -> u32 {
    let t = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(1, |d| d.as_nanos() as u64);
    (t.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> 36) as u32
}

fn rgb(c: [u8; 3]) -> Color32 {
    Color32::from_rgb(c[0], c[1], c[2])
}

impl eframe::App for App {
    fn ui(&mut self, root: &mut egui::Ui, _: &mut eframe::Frame) {
        self.show(root);
    }
}

impl App {
    pub fn new(ctx: &egui::Context, args: &Args) -> Self {
        style(ctx);
        let mut a = App {
            shop: Shop::open(ctx),
            tab: Tab::Proposals,
            yard: Yard::Cinabre,
            class: Class::Croiseur,
            livery: 0,
            base: 0,
            layout: None,
            fleet: 0,
            picked: Spec::new(Yard::Cinabre, Class::Croiseur, 0),
            favourites: std::fs::read_to_string(folder().join("favoris.txt")).unwrap_or_default().lines().filter_map(|l| Spec::parse(l).ok()).collect(),
            code: String::new(),
            note: String::new(),
            engines: true,
            export_scale: 1,
            zoom: 2.0,
            pan: Vec2::ZERO,
            framed: None,
            still_view: [None, None],
            fire: [None, None],
            tiles: HashMap::new(),
            tiled: None,
            frame: 0,
            saved: channel(),
            saving: 0,
            started: std::time::Instant::now(),
            still: args.screenshot.is_some(),
        };
        a.pick(a.picked);
        if let Some(c) = &args.code {
            match Spec::parse(c) {
                Ok(s) => a.open(s),
                Err(e) => a.note = e,
            }
        }
        if let Some(z) = args.zoom {
            (a.zoom, a.framed) = (z, Some(a.picked));
        }
        if let Some(t) = args.tab.as_ref().and_then(|t| TABS.iter().find(|x| x.2 == t)) {
            a.tab = t.0;
        }
        a
    }

    pub fn busy(&self) -> bool {
        self.shop.busy() || self.saving > 0
    }

    fn accent(&self) -> Color32 {
        let c = if self.yard == Yard::Cinabre && self.livery == 0 { [222, 84, 76] } else { self.yard.colours(self.livery)[2] };
        // Readable on the dark panels whatever the scheme.
        let l = c[0] as f32 * 0.3 + c[1] as f32 * 0.59 + c[2] as f32 * 0.11;
        rgb(if l < 95.0 { c.map(|v| (v as f32 + 80.0).min(255.0) as u8) } else { c })
    }

    fn pick(&mut self, s: Spec) {
        self.picked = s;
        self.code = s.code();
    }

    /// Shows a ship typed or kept, and the page it belongs to.
    fn open(&mut self, s: Spec) {
        (self.yard, self.class, self.livery, self.layout) = (s.yard, s.class, s.livery, None);
        self.base = s.seed;
        self.pick(s);
    }

    fn count(&self) -> u32 {
        if giant(&Spec::new(self.yard, self.class, 0)) { FEW } else { PAGE }
    }

    /// The proposals of the page.
    fn page(&self) -> Vec<Spec> {
        let mut seed = self.base;
        let mut v = Vec::new();
        while v.len() < self.count() as usize {
            let s = Spec { livery: self.livery, ..Spec::new(self.yard, self.class, seed) };
            if self.layout.is_none_or(|l| s.layout() == l) {
                v.push(s);
            }
            seed = seed.wrapping_add(1);
        }
        v
    }

    fn changed(&mut self) {
        self.shop.drop_orders();
        if self.layout.is_some_and(|l| l >= self.yard.layouts(self.class)) {
            self.layout = None;
        }
        self.tab = if self.tab == Tab::Fleet { Tab::Fleet } else { Tab::Proposals };
        let first = if self.tab == Tab::Fleet { self.crew().into_iter().find(|s| s.class == self.class) } else { self.page().first().copied() };
        if let Some(s) = first {
            self.pick(s);
        }
    }

    /// One ship of each class.
    fn crew(&self) -> Vec<Spec> {
        Class::ALL.into_iter().map(|c| Spec { livery: self.livery, ..Spec::new(self.yard, c, self.fleet) }).collect()
    }

    pub fn show(&mut self, root: &mut egui::Ui) {
        let ctx = root.ctx().clone();
        self.shop.receive(&ctx);
        self.frame += 1;
        while let Ok(n) = self.saved.1.try_recv() {
            self.saving -= 1;
            self.note = n;
        }
        let accent = self.accent();
        ctx.global_style_mut(|s| {
            s.visuals.selection.bg_fill = accent.gamma_multiply(0.45);
            s.visuals.selection.stroke = Stroke::new(1.0, Color32::WHITE);
        });
        self.keys(&ctx);
        let frame = |m: i8| egui::Frame::NONE.fill(PANEL).inner_margin(m);
        egui::Panel::top("haut").frame(frame(10)).show(root, |ui| self.top(ui));
        egui::Panel::left("chantiers").frame(frame(12)).resizable(false).exact_size(262.0).show(root, |ui| {
            egui::ScrollArea::vertical().show(ui, |ui| self.yards(ui));
        });
        egui::Panel::right("fiche").frame(frame(12)).resizable(true).default_size(400.0).size_range(320.0..=720.0).show(root, |ui| self.sheet(ui));
        egui::CentralPanel::default().frame(egui::Frame::NONE.fill(VOID)).show(root, |ui| match self.tab {
            Tab::Proposals => self.proposals(ui),
            Tab::Relatives => self.relatives(ui),
            Tab::Fleet => self.fleet(ui),
            Tab::Closeup => self.closeup(ui),
            Tab::Favourites => self.kept(ui),
        });
    }

    fn keys(&mut self, ctx: &egui::Context) {
        if ctx.egui_wants_keyboard_input() {
            return;
        }
        if ctx.input(|i| i.key_pressed(egui::Key::Space)) {
            self.renew();
        }
        if ctx.input(|i| i.key_pressed(egui::Key::F)) {
            self.keep();
        }
    }

    /// Other ships, on the page that is open.
    fn renew(&mut self) {
        self.shop.drop_orders();
        if self.tab == Tab::Fleet {
            self.fleet = chance();
            if let Some(s) = self.crew().into_iter().find(|s| s.class == self.class) {
                self.pick(s);
            }
        } else {
            self.base = chance();
            self.tab = Tab::Proposals;
            self.pick(self.page()[0]);
        }
    }

    fn keep(&mut self) {
        match self.favourites.iter().position(|s| *s == self.picked) {
            Some(i) => {
                self.favourites.remove(i);
            }
            None => self.favourites.push(self.picked),
        }
        let text: String = self.favourites.iter().map(|s| s.code() + "\n").collect();
        let dir = folder();
        if let Err(e) = std::fs::create_dir_all(&dir).and_then(|_| std::fs::write(dir.join("favoris.txt"), text)) {
            self.note = format!("Favoris non enregistrés : {e}");
        }
    }

    // ---------------------------------------------------------------- panels

    fn top(&mut self, ui: &mut egui::Ui) {
        let accent = self.accent();
        ui.horizontal(|ui| {
            ui.label(RichText::new("CHANTIER PIXEL").font(FontId::monospace(20.0)).strong().color(accent));
            ui.add_space(16.0);
            for (tab, name, _) in TABS {
                let name = if tab == Tab::Favourites { format!("{name} ({})", self.favourites.len()) } else { name.to_string() };
                let on = self.tab == tab;
                let r = ui.add(egui::Button::new(RichText::new(name).size(14.5).color(if on { Color32::WHITE } else { DIM })).frame(false));
                if on {
                    ui.painter().hline(r.rect.x_range(), r.rect.bottom() + 4.0, Stroke::new(2.0, accent));
                }
                if r.clicked() {
                    self.shop.drop_orders();
                    self.tab = tab;
                }
                ui.add_space(8.0);
            }
            ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                let r = ui.add(egui::TextEdit::singleline(&mut self.code).desired_width(250.0).font(FontId::monospace(13.0)));
                if r.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter)) {
                    match Spec::parse(&self.code) {
                        Ok(s) => {
                            self.note.clear();
                            self.open(s);
                        }
                        Err(e) => self.note = e,
                    }
                }
                ui.label(RichText::new("Code").color(DIM));
            });
        });
    }

    fn yards(&mut self, ui: &mut egui::Ui) {
        heading(ui, "STYLE");
        for y in Yard::CURRENT {
            let on = y == self.yard;
            let prime = y.colours(if on { self.livery } else { 0 })[0];
            let (rect, r) = ui.allocate_exact_size(vec2(ui.available_width(), 62.0), Sense::click());
            let q = ui.painter();
            q.rect_filled(rect, 4.0, if on { CARD.lerp_to_gamma(rgb(prime), 0.35) } else if r.hovered() { Color32::from_rgb(26, 31, 43) } else { CARD });
            q.rect_filled(Rect::from_min_size(rect.min, vec2(4.0, rect.height())), 2.0, rgb(prime));
            q.text(rect.min + vec2(14.0, 13.0), Align2::LEFT_TOP, y.name(), FontId::proportional(16.0), if on { Color32::WHITE } else { TEXT });
            q.text(rect.min + vec2(14.0, 35.0), Align2::LEFT_TOP, y.spirit(), FontId::proportional(11.5), if on { TEXT } else { DIM });
            let s = Spec { livery: if on { self.livery } else { 0 }, ..Spec::new(y, Class::Chasseur, 0) };
            if let Some(d) = self.shop.get(&s) {
                let ppp = ui.ctx().pixels_per_point();
                let size = vec2(d.lit[0] as f32, d.lit[1] as f32) * 0.25;
                let at = Rect::from_center_size(rect.right_center() - vec2(32.0, -3.0), size);
                ui.painter().with_clip_rect(rect).image(d.at(0.25 * ppp), snap(at, ppp), UV, Color32::WHITE);
            }
            if r.on_hover_text(y.about()).clicked() && !on {
                self.yard = y;
                self.changed();
            }
        }
        ui.add_space(12.0);
        heading(ui, "CLASSE");
        egui::Grid::new("classes").num_columns(2).spacing(vec2(6.0, 6.0)).show(ui, |ui| {
            for (i, c) in Class::ALL.into_iter().enumerate() {
                let on = c == self.class;
                let b = egui::Button::selectable(on, RichText::new(c.name()).size(13.0)).min_size(vec2(115.0, 26.0));
                if ui.add(b).clicked() && !on {
                    self.class = c;
                    self.changed();
                }
                if i % 2 == 1 {
                    ui.end_row();
                }
            }
        });
        ui.add_space(12.0);
        heading(ui, "LIVRÉE");
        ui.horizontal(|ui| {
            for (i, name) in self.yard.liveries().into_iter().enumerate() {
                let (rect, r) = ui.allocate_exact_size(vec2(52.0, 30.0), Sense::click());
                let w = rect.width() / 4.0;
                for (k, c) in self.yard.colours(i as u8).into_iter().enumerate() {
                    ui.painter().rect_filled(Rect::from_min_size(rect.min + vec2(k as f32 * w, 0.0), vec2(w, rect.height())), 0.0, rgb(c));
                }
                let on = i as u8 == self.livery;
                ui.painter().rect_stroke(rect, 2.0, Stroke::new(if on { 2.0 } else { 1.0 }, if on { Color32::WHITE } else { EDGE }), StrokeKind::Outside);
                if r.on_hover_text(name).clicked() {
                    self.livery = i as u8;
                    // The same ship in other colours.
                    self.pick(Spec { livery: self.livery, ..self.picked });
                }
            }
        });
        ui.label(RichText::new(self.yard.liveries()[self.livery as usize]).size(12.0).color(DIM));
        ui.add_space(12.0);
        heading(ui, "SILHOUETTE");
        ui.horizontal_wrapped(|ui| {
            let mut to = None;
            if ui.selectable_label(self.layout.is_none(), "Toutes").clicked() {
                to = Some(None);
            }
            for l in 0..self.yard.layouts(self.class) {
                let n = self.yard.layouts(self.class);
                let name = Spec::new(self.yard, self.class, (l + n - self.class as u32 % n) % n).layout_name();
                let text = name.map_or(format!("  {}  ", l + 1), |n| n.split(',').next().unwrap_or(n).to_string());
                if ui.selectable_label(self.layout == Some(l), text).on_hover_text(name.unwrap_or("Forme générale")).clicked() {
                    to = Some(Some(l));
                }
            }
            if let Some(l) = to {
                self.layout = l;
                self.tab = Tab::Proposals;
                self.changed();
            }
        });
    }

    fn sheet(&mut self, ui: &mut egui::Ui) {
        let s = self.picked;
        let accent = self.accent();
        ui.label(RichText::new(s.name()).size(25.0).strong().color(Color32::WHITE));
        ui.label(RichText::new(format!("{} · {}", s.class.name(), s.yard.name())).size(14.0).color(DIM));
        if s.rules >= 3 {
            if let Some(d) = self.shop.get(&s) {
                let (w, h) = (d.ship.w as f32 / SCALE, d.ship.h as f32 / SCALE);
                let text = if h > 999.0 { format!("{:.2} km de long, {w:.0} m de large", h / 1000.0).replace('.', ",") } else { format!("{h:.0} m de long, {w:.0} m de large") };
                ui.label(RichText::new(text).size(14.0).color(TEXT));
            }
        }
        if let Some(n) = s.class.capacity().filter(|_| s.rules >= 3) {
            let seen = self.shop.get(&s).map_or(String::new(), |d| format!(" : {} sur les rampes, {} dans les hangars", d.ship.craft, n - d.ship.craft));
            ui.label(RichText::new(format!("{n} chasseurs{seen}")).size(14.0).color(accent));
        }
        ui.add_space(6.0);
        egui::Panel::bottom("actions").frame(egui::Frame::NONE).resizable(false).show(ui, |ui| {
            ui.add_space(8.0);
            let full = ui.available_width();
            let bold = egui::Button::new(RichText::new("Proposer des proches").size(15.0).strong().color(Color32::from_rgb(12, 14, 20))).fill(accent);
            if ui.add_sized(vec2(full, 34.0), bold).on_hover_text("Le même vaisseau, redessiné avec de petites différences").clicked() {
                self.shop.drop_orders();
                self.tab = Tab::Relatives;
            }
            ui.add_space(4.0);
            ui.horizontal(|ui| {
                let half = (full - 8.0) * 0.5;
                let kept = self.favourites.contains(&s);
                if ui.add(egui::Button::new(if kept { "Retirer des favoris" } else { "Garder en favori" }).min_size(vec2(half, 28.0))).on_hover_text("Touche F").clicked() {
                    self.keep();
                }
                if ui.add(egui::Button::new("Voir de près").min_size(vec2(half, 28.0))).clicked() {
                    self.tab = Tab::Closeup;
                }
            });
            ui.add_space(8.0);
            ui.separator();
            ui.horizontal(|ui| {
                ui.label(RichText::new("Export PNG").color(DIM));
                for k in [1, 2, 3, 4] {
                    ui.selectable_value(&mut self.export_scale, k, format!("×{k}"));
                }
                ui.checkbox(&mut self.engines, "Moteurs");
            });
            ui.horizontal(|ui| {
                let half = (full - 8.0) * 0.5;
                if ui.add(egui::Button::new("Exporter le vaisseau").min_size(vec2(half, 28.0))).clicked() {
                    self.export(&[s], &s.code());
                }
                if ui.add(egui::Button::new("Exporter la flotte").min_size(vec2(half, 28.0))).on_hover_text("Du chasseur au cuirassé, sur une planche transparente ; les porteurs, trop grands, s'exportent seuls").clicked() {
                    let crew: Vec<Spec> = self.crew().into_iter().filter(|s| !giant(s)).collect();
                    self.export(&crew, &format!("PIX-FLOTTE-{}-{:08X}-{}", self.yard.prefix(), self.fleet, self.livery));
                }
            });
            ui.horizontal(|ui| {
                if ui.button("Copier le code").clicked() {
                    ui.ctx().copy_text(s.code());
                    self.note = "Code copié.".into();
                }
                if ui.button("Ouvrir le dossier").clicked() {
                    let dir = folder();
                    let _ = std::fs::create_dir_all(&dir);
                    if let Err(e) = std::process::Command::new(if cfg!(windows) { "explorer" } else { "xdg-open" }).arg(&dir).spawn() {
                        self.note = format!("Dossier : {e}");
                    }
                }
            });
            ui.label(RichText::new(if self.note.is_empty() { " " } else { &self.note }).size(12.0).color(DIM));
        });
        let (rect, r) = ui.allocate_exact_size(ui.available_size(), Sense::click());
        let q = ui.painter_at(rect);
        q.rect_filled(rect, 4.0, VOID);
        stars(&q, rect, Vec2::ZERO);
        if r.on_hover_text("Cliquer pour voir de près").clicked() {
            self.tab = Tab::Closeup;
        }
        let ppp = ui.ctx().pixels_per_point();
        let room = (rect.size() - vec2(20.0, 20.0)) * ppp;
        let fit = move |size: Vec2| whole((room.x / size.x).min(room.y / size.y));
        if self.live(0, &q, rect.center(), fit) {
            let (w, h) = self.shop.get(&s).map_or((0, 0), |d| (d.ship.w, d.ship.h));
            q.text(rect.left_bottom() + vec2(8.0, -6.0), Align2::LEFT_BOTTOM, format!("{w} × {h} pixels"), FontId::monospace(11.0), DIM);
        } else {
            q.text(rect.center(), Align2::CENTER_CENTER, "Dessin…", FontId::proportional(15.0), DIM);
        }
    }

    /// Draws the picked ship centred on `at`, `scale` screen pixels per pixel, its drives
    /// running: the ship is one still texture, only the flames are made again.
    fn live(&mut self, slot: usize, q: &egui::Painter, at: Pos2, scale: impl Fn(Vec2) -> f32) -> bool {
        let ctx = q.ctx().clone();
        let ppp = ctx.pixels_per_point();
        let s = self.picked;
        let Some(d) = self.shop.get(&s) else { return false };
        let whole = vec2(d.lit[0] as f32, d.lit[1] as f32);
        let k = scale(whole);
        let huge = giant(&s);
        // A giant is shown from its reductions; closer, tiles are laid over them.
        let n = if huge { level(k).max(d.plain[0].0) } else { level(k) };
        let shrunk = |mut img: Sprite| {
            for _ in 0..n {
                img = img.halved();
            }
            img
        };
        if self.still_view[slot].as_ref().is_none_or(|v| (v.0, v.1) != (s, n)) {
            let img = if huge { d.plain.iter().rfind(|p| p.0 <= n).unwrap_or(&d.plain[0]).1.clone() } else { shrunk(d.ship.clone()) };
            self.still_view[slot] = Some((s, n, ctx.load_texture("choisi", colour_image(&img), PIXELS)));
            self.fire[slot] = None;
        }
        let corner = at - whole * k / ppp * 0.5;
        let place = |x: i32, y: i32, w: i32, h: i32| snap(Rect::from_min_size(corner + vec2(x as f32, y as f32) * k / ppp, vec2(w as f32, h as f32) * k / ppp), ppp);
        let (side, ship) = ((d.lit[0] - d.ship.w) / 2, [d.ship.w, d.ship.h]);
        if let Some(v) = &self.still_view[slot] {
            // Halving rounds odd sizes up.
            let up = |v: i32| v.div_euclid(1 << n) * (1 << n) + if v % (1 << n) != 0 { 1 << n } else { 0 };
            q.image(v.2.id(), place(side, 0, up(ship[0]), up(ship[1])), UV, Color32::WHITE);
        }
        let known = if self.engines { Some(if huge { d.ship.outline() } else { d.ship.clone() }) } else { None };
        if huge && level(k) < n {
            self.lay_tiles(q, &s, level(k), corner + vec2(side as f32 * k / ppp, 0.0), k / ppp);
        }
        if let Some(known) = known {
            let beat = if self.still { 1 } else { (self.started.elapsed().as_secs_f32() * 12.0) as u32 };
            if self.fire[slot].as_ref().is_none_or(|f| f.0 != beat) {
                // Those of a giant are never made at full size.
                let n = if huge { n.max(3) } else { n };
                if let Some((img, x, y)) = known.flames(0.7 + 0.12 * (beat as f32 * 0.21).sin(), beat, n) {
                    let size = [img.w << n, img.h << n];
                    let (x, y) = (x << n, y << n);
                    let img = colour_image(&img);
                    match &mut self.fire[slot] {
                        Some(f) => {
                            f.1.set(img, PIXELS);
                            (f.0, f.2) = (beat, [x, y, size[0], size[1]]);
                        }
                        None => self.fire[slot] = Some((beat, ctx.load_texture("flammes", img, PIXELS), [x, y, size[0], size[1]])),
                    }
                }
            }
            if let Some((_, t, [x, y, w, h])) = &self.fire[slot] {
                q.image(t.id(), place(side + x, *y, *w, *h), UV, Color32::WHITE);
            }
            if !self.still {
                ctx.request_repaint_after(std::time::Duration::from_millis(80));
            }
        }
        true
    }

    /// The part of a giant that is on screen, in tiles, a few new ones per frame.
    fn lay_tiles(&mut self, q: &egui::Painter, spec: &Spec, n: usize, corner: Pos2, k: f32) {
        if self.tiled != Some(*spec) {
            self.tiles.clear();
            self.tiled = Some(*spec);
        }
        let area = q.clip_rect();
        let Some(whole) = self.shop.whole(spec) else {
            q.text(area.center_top() + vec2(0.0, 16.0), Align2::CENTER_TOP, "Dessin en pleine résolution…", FontId::proportional(14.0), TEXT);
            return;
        };
        let img = &whole.levels[n.min(whole.levels.len() - 1)];
        let side = TILE as f32 * (1 << n) as f32 * k;
        let from = ((area.min - corner) / side).floor().max(Vec2::ZERO);
        let to = ((area.max - corner) / side).floor();
        let (cols, rows) = ((img.w - 1) / TILE, (img.h - 1) / TILE);
        let mut left = 6;
        for ty in from.y as i32..=(to.y as i32).min(rows) {
            for tx in from.x as i32..=(to.x as i32).min(cols) {
                let key = (n, tx, ty);
                if !self.tiles.contains_key(&key) {
                    if left == 0 {
                        q.ctx().request_repaint();
                        continue;
                    }
                    left -= 1;
                    let mut t = Sprite::sheet(TILE, TILE, [0; 4]);
                    for y in 0..TILE.min(img.h - ty * TILE) {
                        let w = TILE.min(img.w - tx * TILE) as usize * 4;
                        let a = ((ty * TILE + y) as usize * img.w as usize + (tx * TILE) as usize) * 4;
                        let b = (y * TILE * 4) as usize;
                        t.rgba[b..b + w].copy_from_slice(&img.rgba[a..a + w]);
                    }
                    self.tiles.insert(key, (q.ctx().load_texture("tuile", colour_image(&t), PIXELS), 0));
                }
                if let Some(t) = self.tiles.get_mut(&key) {
                    t.1 = self.frame;
                    let ppp = q.ctx().pixels_per_point();
                    let a = corner + vec2(tx as f32, ty as f32) * side;
                    let round = |v: f32| (v * ppp).round() / ppp;
                    let r = Rect::from_min_max(pos2(round(a.x), round(a.y)), pos2(round(a.x + side), round(a.y + side)));
                    q.image(t.0.id(), r, UV, Color32::WHITE);
                }
            }
        }
        if self.tiles.len() > 90 {
            let now = self.frame;
            self.tiles.retain(|_, t| t.1 + 40 > now);
        }
    }

    // ---------------------------------------------------------------- pages

    fn proposals(&mut self, ui: &mut egui::Ui) {
        let accent = self.accent();
        self.title(ui, |a, ui| {
            let n = a.yard.layouts(a.class);
            ui.label(RichText::new(format!("{} · {}", a.yard.name(), a.class.name())).size(20.0).strong().color(Color32::WHITE));
            // The buttons come first in a narrow window.
            if ui.available_width() > 660.0 {
                ui.label(RichText::new(match a.layout {
                    Some(l) => format!("silhouette {} sur {n}", l + 1),
                    None => format!("{n} silhouettes, chaque proposition est unique"),
                }).color(DIM));
            }
            ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                let b = egui::Button::new(RichText::new("Nouvelles propositions").strong().color(Color32::from_rgb(12, 14, 20))).fill(accent).min_size(vec2(180.0, 30.0));
                if ui.add(b).on_hover_text("Barre d'espace").clicked() {
                    a.renew();
                }
                let step = a.count() * a.layout.map_or(1, |_| n);
                if ui.button("  >  ").on_hover_text("Page suivante").clicked() {
                    a.base = a.base.wrapping_add(step);
                }
                if ui.button("  <  ").on_hover_text("Page précédente").clicked() {
                    a.base = a.base.wrapping_sub(step);
                }
            });
        });
        let page = self.page();
        self.cards(ui, &page, false);
    }

    fn relatives(&mut self, ui: &mut egui::Ui) {
        self.title(ui, |a, ui| {
            let first = Spec { variant: 0, ..a.picked };
            ui.label(RichText::new(format!("Proches : {}", first.name())).size(20.0).strong().color(Color32::WHITE));
            ui.label(RichText::new("même silhouette, proportions, plaques et équipement redessinés").color(DIM));
        });
        let v: Vec<Spec> = (0..self.count() as u8).map(|variant| Spec { variant, ..self.picked }).collect();
        self.cards(ui, &v, false);
    }

    fn kept(&mut self, ui: &mut egui::Ui) {
        self.title(ui, |_, ui| {
            ui.label(RichText::new("Favoris").size(20.0).strong().color(Color32::WHITE));
        });
        if self.favourites.is_empty() {
            ui.centered_and_justified(|ui| ui.label(RichText::new("Aucun vaisseau gardé pour l'instant. Choisis-en un puis « Garder en favori », ou la touche F.").size(15.0).color(DIM)));
            return;
        }
        let v = self.favourites.clone();
        self.cards(ui, &v, true);
    }

    fn title(&mut self, ui: &mut egui::Ui, add: impl FnOnce(&mut Self, &mut egui::Ui)) {
        egui::Frame::NONE.inner_margin(egui::Margin { left: 16, right: 16, top: 12, bottom: 4 }).show(ui, |ui| {
            ui.horizontal(|ui| {
                ui.set_min_height(32.0);
                add(self, ui);
            });
        });
    }

    fn cards(&mut self, ui: &mut egui::Ui, specs: &[Spec], mixed: bool) {
        let ppp = ui.ctx().pixels_per_point();
        let accent = self.accent();
        let biggest = specs.iter().map(|s| s.length()).fold(0.0, f32::max);
        // A pixel stays a pixel when there is room; the largest ships are reduced, by half
        // when that is close enough.
        // Flames are long next to a small ship.
        let tall = if specs.iter().any(|s| s.class.small()) { 1.56 } else { 1.34 };
        let k = 630.0 * ppp / (biggest * tall);
        let k = if k >= 1.0 { k.floor().min(4.0) } else if (0.42..0.72).contains(&k) { 0.5 } else { k };
        let wide = if mixed { 0.8 } else { 1.0 };
        let shape = if specs.iter().any(|s| s.class.small()) { 0.95 } else { 0.72 };
        egui::ScrollArea::vertical().auto_shrink(false).show(ui, |ui| {
            egui::Frame::NONE.inner_margin(egui::Margin { left: 16, right: 10, top: 6, bottom: 16 }).show(ui, |ui| {
                let gap = 10.0;
                let want = (biggest * shape * wide * k / ppp).max(190.0);
                let across = ui.available_width();
                let cols = (((across + gap) / (want + gap)).floor() as usize).clamp(1, 6);
                let w = (across - gap * (cols - 1) as f32) / cols as f32;
                let h = biggest * tall * k / ppp + 50.0;
                ui.spacing_mut().item_spacing = vec2(gap, gap);
                for row in specs.chunks(cols) {
                    ui.horizontal(|ui| {
                        for s in row {
                            let (rect, r) = ui.allocate_exact_size(vec2(w, h), Sense::click());
                            if !ui.is_rect_visible(rect) {
                                continue;
                            }
                            let on = *s == self.picked;
                            let q = ui.painter_at(rect.expand(2.0));
                            q.rect_filled(rect, 5.0, if r.hovered() { Color32::from_rgb(23, 28, 40) } else { CARD.gamma_multiply(0.75) });
                            q.rect_stroke(rect, 5.0, Stroke::new(if on { 2.0 } else { 1.0 }, if on { accent } else { EDGE.gamma_multiply(0.6) }), StrokeKind::Inside);
                            let room = Rect::from_min_max(rect.min + vec2(4.0, 6.0), rect.max - vec2(4.0, 40.0));
                            match self.shop.get(s) {
                                Some(d) => {
                                    let size = vec2(d.lit[0] as f32, d.lit[1] as f32);
                                    // The halo of the engines may run past the sides.
                                    let fit = (room.width() * ppp / (d.ship.w + 8) as f32).min(room.height() * ppp / size.y);
                                    let k = if fit >= k { k } else { whole(fit) };
                                    q.image(d.at(k), snap(Rect::from_center_size(room.center(), size * k / ppp), ppp), UV, Color32::WHITE);
                                }
                                None => {
                                    q.text(room.center(), Align2::CENTER_CENTER, "…", FontId::proportional(24.0), DIM);
                                }
                            }
                            q.text(rect.left_bottom() + vec2(12.0, -22.0), Align2::LEFT_BOTTOM, s.name(), FontId::proportional(14.5), if on { Color32::WHITE } else { TEXT });
                            let under = if mixed { format!("{} · {}", s.class.name(), s.yard.name()) } else { s.layout_name().map_or(format!("silhouette {}", s.layout() + 1), |n| n.to_string()) };
                            q.text(rect.left_bottom() + vec2(12.0, -8.0), Align2::LEFT_BOTTOM, under, FontId::proportional(11.5), DIM);
                            if self.favourites.contains(s) {
                                q.circle_filled(rect.right_top() + vec2(-14.0, 14.0), 4.0, accent);
                            }
                            if r.clicked() {
                                if mixed { self.open(*s) } else { self.pick(*s) }
                            }
                            if r.double_clicked() {
                                self.tab = Tab::Closeup;
                            }
                        }
                    });
                }
            });
        });
    }

    fn fleet(&mut self, ui: &mut egui::Ui) {
        let accent = self.accent();
        self.title(ui, |a, ui| {
            ui.label(RichText::new(format!("Flotte {}", a.yard.name())).size(20.0).strong().color(Color32::WHITE));
            if ui.available_width() > 520.0 {
                ui.label(RichText::new("du chasseur au porteur, les porteurs à part, à leur échelle").color(DIM));
            }
            ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                let b = egui::Button::new(RichText::new("Nouvelle flotte").strong().color(Color32::from_rgb(12, 14, 20))).fill(accent).min_size(vec2(150.0, 30.0));
                if ui.add(b).on_hover_text("Barre d'espace").clicked() {
                    a.renew();
                }
            });
        });
        let crew = self.crew();
        let area = ui.available_rect_before_wrap();
        stars(&ui.painter_at(area), area, Vec2::ZERO);
        let ppp = ui.ctx().pixels_per_point();
        // The giants have their own scale, or nothing else would be seen beside them.
        let (left, right) = area.split_left_right_at_fraction(0.46);
        let put = |a: &mut Self, ui: &mut egui::Ui, s: &Spec, r: Rect, k: f32| {
            let hit = ui.interact(r, ui.scope_id().with(s.class), Sense::click());
            if hit.hovered() || *s == a.picked {
                ui.painter().rect_stroke(r.expand(3.0), 4.0, Stroke::new(1.0, if *s == a.picked { accent } else { EDGE }), StrokeKind::Outside);
            }
            if let Some(d) = a.shop.get(s) {
                ui.painter().image(d.at(k * ppp), snap(r, ppp), UV, Color32::WHITE);
            }
            ui.painter().text(r.center_bottom() + vec2(0.0, 5.0), Align2::CENTER_TOP, s.class.name(), FontId::proportional(11.5), DIM);
            if hit.clicked() {
                a.class = s.class;
                a.pick(*s);
            }
            if hit.double_clicked() {
                a.tab = Tab::Closeup;
            }
        };
        // A length to compare the two sides by.
        let ruler = |ui: &egui::Ui, at: Pos2, k: f32, metres: f32, text: &str| {
            let w = metres * SCALE * k;
            let line = Stroke::new(1.5, DIM);
            ui.painter().line_segment([at - vec2(w * 0.5, 0.0), at + vec2(w * 0.5, 0.0)], line);
            for x in [-0.5, 0.5] {
                ui.painter().line_segment([at + vec2(w * x, -4.0), at + vec2(w * x, 4.0)], line);
            }
            ui.painter().text(at + vec2(0.0, 8.0), Align2::CENTER_TOP, text, FontId::proportional(12.0), TEXT);
        };
        let sizes: Vec<Option<[i32; 2]>> = crew.iter().map(|s| self.shop.get(s).map(|d| d.lit)).collect();
        let small: Vec<[i32; 2]> = sizes[..7].iter().flatten().copied().collect();
        if small.len() == 7 {
            let (spots, w, h) = line_up(&small);
            let k = whole((left.width() * ppp / w as f32).min((left.height() - 50.0) * ppp / h as f32)) / ppp;
            let at = left.center() - vec2(w as f32, h as f32 + 50.0) * k * 0.5 - vec2(0.0, 14.0);
            for (s, p) in crew.iter().zip(&spots) {
                put(self, ui, s, Rect::from_min_size(at + vec2(p.x as f32, p.y as f32) * k, vec2(p.w as f32, p.h as f32) * k), k);
            }
            ruler(ui, left.center_bottom() - vec2(0.0, 30.0), k, 50.0, "50 m");
        } else {
            ui.painter().text(left.center(), Align2::CENTER_CENTER, "Dessin…", FontId::proportional(18.0), DIM);
        }
        if let [Some(a), Some(b)] = sizes[7..] {
            let room = right.shrink2(vec2(18.0, 40.0));
            let k = ((room.width() - 30.0) / (a[0] + b[0]) as f32).min(room.height() / a[1].max(b[1]) as f32);
            let mut x = room.center().x - ((a[0] + b[0]) as f32 * k + 30.0) * 0.5;
            for (s, z) in crew[7..].iter().zip([a, b]) {
                let size = vec2(z[0] as f32, z[1] as f32) * k;
                put(self, ui, s, Rect::from_min_size(pos2(x, room.center().y - size.y * 0.5 - 12.0), size), k);
                x += size.x + 30.0;
            }
            ruler(ui, right.center_bottom() - vec2(0.0, 30.0), k, 500.0, "500 m");
        } else {
            ui.painter().text(right.center(), Align2::CENTER_CENTER, "Dessin des porteurs…", FontId::proportional(18.0), DIM);
        }
    }

    fn closeup(&mut self, ui: &mut egui::Ui) {
        let (r, q) = ui.allocate_painter(ui.available_size(), Sense::click_and_drag());
        let area = r.rect;
        self.pan += r.drag_delta();
        let ppp = ui.ctx().pixels_per_point();
        // Another ship, or a double click: as large as fits.
        if r.double_clicked() || self.framed != Some(self.picked) {
            if let Some(d) = self.shop.get(&self.picked) {
                let fit = (area.width() * ppp / d.lit[0] as f32).min((area.height() - 30.0) * ppp / d.lit[1] as f32);
                self.zoom = [8.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0, 0.5, 0.25, 0.125, 0.0625].into_iter().find(|k| *k <= fit).unwrap_or(0.03125);
                self.pan = Vec2::ZERO;
                self.framed = Some(self.picked);
            }
        }
        if let Some(p) = r.hover_pos() {
            let turn = ui.input(|i| i.smooth_scroll_delta.y);
            if turn != 0.0 {
                let old = shown(self.zoom);
                self.zoom = (self.zoom * (turn * 0.004).exp()).clamp(0.03125, 12.0);
                // The point under the pointer stays there.
                let from = p - area.center() - self.pan;
                self.pan -= from * (shown(self.zoom) / old - 1.0);
            }
        }
        stars(&q, area, self.pan * 0.05);
        let k = shown(self.zoom);
        if self.live(1, &q, area.center() + self.pan, |_| k) {
            let scale = if k < 1.0 { format!("1/{}", (1.0 / k).round()) } else { format!("×{k}") };
            let text = format!("{scale}   molette : zoom   glisser : déplacer   double-clic : vue entière");
            let text = q.layout_no_wrap(text, FontId::proportional(12.5), TEXT);
            let at = area.left_bottom() + vec2(14.0, -12.0 - text.size().y);
            q.rect_filled(Rect::from_min_size(at, text.size()).expand2(vec2(8.0, 4.0)), 4.0, VOID.gamma_multiply(0.85));
            q.galley(at, text, TEXT);
        }
    }

    // ---------------------------------------------------------------- files

    /// Draws and writes on a thread of its own: a giant takes a good while.
    fn export(&mut self, specs: &[Spec], name: &str) {
        let (specs, name, engines, wanted, done) = (specs.to_vec(), name.to_string(), self.engines, self.export_scale, self.saved.0.clone());
        self.saving += 1;
        self.note = if specs.iter().any(giant) { "Export en cours, une bonne dizaine de secondes…".into() } else { "Export en cours…".into() };
        std::thread::spawn(move || {
            let _ = done.send(save(&specs, &name, engines, wanted));
        });
    }
}

fn save(specs: &[Spec], name: &str, engines: bool, wanted: i32) -> String {
    let mut made: Vec<Sprite> = specs
        .iter()
        .map(|s| {
            let d = s.draw();
            if engines { d.lit(0.7, 1).0 } else { d }
        })
        .collect();
    let sheet = if made.len() == 1 {
        made.remove(0)
    } else {
        let sizes: Vec<[i32; 2]> = made.iter().map(|s| [s.w, s.h]).collect();
        let (spots, w, h) = line_up(&sizes);
        let mut sheet = Sprite::sheet(w, h, [0; 4]);
        for (s, p) in made.iter().zip(&spots) {
            s.over(&mut sheet, p.x, p.y);
        }
        sheet
    };
    // Most programs open no more than this.
    let most = (16384 / sheet.w.max(sheet.h)).min((1.3e8 / (sheet.w as f32 * sheet.h as f32)).sqrt() as i32).max(1);
    let scale = wanted.min(most);
    let big = if scale == 1 { sheet } else { sheet.enlarged(scale) };
    let path = folder().join(format!("{name}{}_x{scale}.png", if engines { "_moteurs" } else { "" }));
    let saved = std::fs::create_dir_all(folder()).map_err(|e| e.to_string()).and_then(|_| {
        image::save_buffer(&path, &big.rgba, big.w as u32, big.h as u32, image::ColorType::Rgba8).map_err(|e| e.to_string())
    });
    match saved {
        Ok(()) => format!("Enregistré : {} ({} × {})", path.file_name().unwrap_or_default().to_string_lossy(), big.w, big.h),
        Err(e) => format!("Export impossible : {e}"),
    }
}

struct Spot {
    x: i32,
    y: i32,
    w: i32,
    h: i32,
}

/// Places the seven smaller ships of a fleet, all to one scale, on three rows.
fn line_up(sizes: &[[i32; 2]]) -> (Vec<Spot>, i32, i32) {
    const GAP: i32 = 90;
    const NAME: i32 = 150;
    let rows: [&[usize]; 3] = [&[0, 1, 2, 3], &[4, 5], &[6]];
    let wide = |r: &[usize]| r.iter().map(|i| sizes[*i][0] + GAP).sum::<i32>() + GAP;
    let high = |r: &[usize]| r.iter().map(|i| sizes[*i][1]).max().unwrap_or(0);
    let left = rows.iter().map(|r| wide(r)).max().unwrap_or(0);
    let mut spots: Vec<Spot> = sizes.iter().map(|s| Spot { x: 0, y: 0, w: s[0], h: s[1] }).collect();
    let mut y = 0;
    for r in rows {
        // The spare room goes between the ships.
        let spare = (left - wide(r)) / (r.len() as i32 + 1);
        let mut x = GAP + spare;
        for i in r {
            (spots[*i].x, spots[*i].y) = (x, y + (high(r) - sizes[*i][1]) / 2);
            x += sizes[*i][0] + GAP + spare;
        }
        y += high(r) + NAME;
    }
    (spots, left, y)
}

/// The scale shown for a zoom: whole enlargements, or halved again and again.
fn shown(zoom: f32) -> f32 {
    if zoom >= 0.75 { zoom.round() } else { 2f32.powf(zoom.log2().round()).max(0.03125) }
}

/// The largest whole enlargement that fits; shrinks only when even ×1 does not.
fn whole(fit: f32) -> f32 {
    if fit >= 1.0 { fit.floor() } else { fit }
}

/// Edges on the pixels of the screen.
fn snap(r: Rect, ppp: f32) -> Rect {
    let min = pos2((r.min.x * ppp).round() / ppp, (r.min.y * ppp).round() / ppp);
    Rect::from_min_size(min, r.size())
}

fn stars(q: &egui::Painter, area: Rect, shift: Vec2) {
    let n = (area.area() / 5200.0) as u32;
    for i in 0..n {
        let h = |k: u32| {
            let v = i.wrapping_mul(0x9E37_79B1).wrapping_add(k.wrapping_mul(0x85EB_CA77));
            let v = (v ^ (v >> 15)).wrapping_mul(0x2C1B_3C6D);
            ((v ^ (v >> 13)) & 0xFFFF) as f32 / 65536.0
        };
        let far = 0.3 + h(3);
        let x = area.left() + (h(1) * area.width() + shift.x * far).rem_euclid(area.width());
        let y = area.top() + (h(2) * area.height() + shift.y * far).rem_euclid(area.height());
        let c = [Color32::from_rgb(150, 170, 205), Color32::from_rgb(205, 190, 165), Color32::from_rgb(130, 150, 180)][(h(5) * 3.0) as usize % 3];
        q.rect_filled(Rect::from_min_size(pos2(x.round(), y.round()), Vec2::splat(if h(6) > 0.94 { 2.0 } else { 1.0 })), 0.0, c.gamma_multiply(0.15 + 0.5 * h(4) * h(4)));
    }
}

fn heading(ui: &mut egui::Ui, text: &str) {
    ui.label(RichText::new(text).font(FontId::monospace(12.0)).color(DIM));
    ui.add_space(2.0);
}

fn style(ctx: &egui::Context) {
    ctx.set_theme(egui::Theme::Dark);
    ctx.global_style_mut(|s| {
        let v = &mut s.visuals;
        v.panel_fill = PANEL;
        v.window_fill = PANEL;
        v.extreme_bg_color = Color32::from_rgb(9, 11, 17);
        v.override_text_color = Some(TEXT);
        v.widgets.noninteractive.bg_stroke = Stroke::new(1.0, EDGE);
        v.widgets.inactive.weak_bg_fill = Color32::from_rgb(28, 34, 47);
        v.widgets.inactive.bg_fill = Color32::from_rgb(28, 34, 47);
        v.widgets.hovered.weak_bg_fill = Color32::from_rgb(42, 50, 68);
        for w in [&mut v.widgets.inactive, &mut v.widgets.hovered, &mut v.widgets.active] {
            w.corner_radius = 3.into();
        }
        s.spacing.item_spacing = vec2(8.0, 6.0);
    });
}
