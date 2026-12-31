//! The star system: a relative plate (sizes to scale, distances on a log scale, the worlds
//! and their moons), the whole system in motion, and the controls to change it.

use std::collections::HashMap;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use eframe::egui::{self, Align2, Color32, FontFamily, FontId, Painter, Pos2, Rect, Sense, Shape, Stroke, Vec2, pos2, vec2};
use eframe::egui_wgpu;
use eframe::wgpu;
use planetgen_core::{AU_KM, BeltKind, Body, Generator, LIGHT_YEAR_KM, Orbit, Preset, Role, Spin, StarInfo, StarSystem, Zone, role_label};
use planetgen_render::{Camera, Programs, Renderer, View};

use crate::info::num;

// ---------------------------------------------------------------- look

const BG: Color32 = Color32::from_rgb(8, 11, 19);
const GOLD: Color32 = Color32::from_rgb(226, 190, 112);
const INK: Color32 = Color32::from_rgb(236, 232, 222);
const GREY: Color32 = Color32::from_rgb(150, 152, 162);
const DIM: Color32 = Color32::from_rgb(105, 108, 120);

pub fn serif_bold(size: f32) -> FontId {
    FontId::new(size, FontFamily::Name("serif-bold".into()))
}
pub fn serif_italic(size: f32) -> FontId {
    FontId::new(size, FontFamily::Name("serif-italic".into()))
}
fn sans(size: f32) -> FontId {
    FontId::proportional(size)
}

/// Georgia for the plates when the system has it (Windows); the default font otherwise.
pub fn install_fonts(ctx: &egui::Context) {
    let mut fonts = egui::FontDefinitions::default();
    let fallback = fonts.families.get(&FontFamily::Proportional).cloned().unwrap_or_default();
    let dirs = [PathBuf::from(r"C:\Windows\Fonts"), PathBuf::from("/usr/share/fonts/truetype/msttcorefonts"), PathBuf::from("/Library/Fonts")];
    for (family, files) in [
        ("serif", ["georgia.ttf", "Georgia.ttf"]),
        ("serif-bold", ["georgiab.ttf", "Georgia Bold.ttf"]),
        ("serif-italic", ["georgiai.ttf", "Georgia Italic.ttf"]),
    ] {
        let found = dirs.iter().flat_map(|d| files.iter().map(move |f| d.join(f))).find_map(|p| std::fs::read(p).ok());
        let mut list = Vec::new();
        if let Some(bytes) = found {
            fonts.font_data.insert(family.to_string(), std::sync::Arc::new(egui::FontData::from_owned(bytes)));
            list.push(family.to_string());
        }
        list.extend(fallback.iter().cloned());
        fonts.families.insert(FontFamily::Name(family.into()), list);
    }
    // Symbols and pictograms (☉, ✏, 🎲...) the default fonts lack, from the system's fonts.
    for (name, files) in [("symbols", ["seguisym.ttf", "DejaVuSans.ttf"]), ("emoji", ["seguiemj.ttf", "NotoEmoji-Regular.ttf"])] {
        let found = dirs.iter().flat_map(|d| files.iter().map(move |f| d.join(f))).find_map(|p| std::fs::read(p).ok());
        if let Some(bytes) = found {
            fonts.font_data.insert(name.to_string(), std::sync::Arc::new(egui::FontData::from_owned(bytes)));
            for list in fonts.families.values_mut() {
                list.push(name.to_string());
            }
        }
    }
    ctx.set_fonts(fonts);
}

fn rgb(c: [f32; 3]) -> Color32 {
    Color32::from_rgb((c[0].clamp(0.0, 1.0) * 255.0) as u8, (c[1].clamp(0.0, 1.0) * 255.0) as u8, (c[2].clamp(0.0, 1.0) * 255.0) as u8)
}

pub(crate) fn alpha(c: Color32, a: f32) -> Color32 {
    Color32::from_rgba_unmultiplied(c.r(), c.g(), c.b(), (a.clamp(0.0, 1.0) * 255.0) as u8)
}

/// An average colour of a body, for dots too small for a picture.
pub(crate) fn body_color(p: &Preset) -> Color32 {
    if p.stellar.enabled {
        return rgb(planetgen_core::blackbody(p.stellar.temperature).map(|v| v.powf(0.45)));
    }
    if p.gas.enabled {
        let c = p.gas.colors;
        return rgb([0, 1, 2].map(|k| (c[0].0[k] + c[1].0[k] + c[2].0[k]) / 3.0));
    }
    let land = p.palette.lowland_dry.0;
    if p.liquid.level > 0.1 {
        return rgb([0, 1, 2].map(|k| land[k] * 0.4 + p.liquid.shallow.0[k] * 0.6));
    }
    rgb(land)
}

/// Star light colour for the plates: its black body, softened towards cream.
pub(crate) fn tint_of(star: &StarInfo) -> Color32 {
    let c = star.color.map(|v| v.powf(0.45));
    // A brown dwarf (classes L, T, Y) is an ember: hardly any cream in it.
    let cream = if star.spectral.starts_with(['L', 'T', 'Y']) { 0.12 } else { 0.45 };
    rgb([0, 1, 2].map(|k| c[k] * (1.0 - cream) + [0.97, 0.9, 0.72][k] * cream))
}

/// The same, of star `id` of a system.
fn star_tint(sys: &StarSystem, id: u32) -> Color32 {
    tint_of(sys.star_info(id).unwrap_or(&sys.star))
}

// ---------------------------------------------------------------- numbers

fn decade_label(k: i32) -> String {
    match k {
        ..=2 => format!("{} km", num(10f64.powi(k), 0)),
        3..=5 => format!("{} km", num(10f64.powi(k), 0)),
        6 => "1 million de km".into(),
        7 => "10 millions".into(),
        8 => "100 millions".into(),
        9 => "1 milliard".into(),
        10 => "10 milliards".into(),
        11 => "100 milliards".into(),
        12 => "1 billion".into(),
        13 => "10 billions".into(),
        14 => "100 billions".into(),
        _ => format!("10^{k} km"),
    }
}

/// A distance in words: "2,4 millions de km", "4,5 milliards de km".
pub fn km_text(km: f64) -> String {
    let short = |x: f64| if x < 10.0 { num(x, 1) } else { num(x, 0) };
    if km < 1e6 {
        format!("{} km", num(km, 0))
    } else if km < 1e9 {
        let x = km / 1e6;
        if x < 2.0 { format!("{} million de km", short(x)) } else { format!("{} millions de km", short(x)) }
    } else if km < 1e12 {
        let x = km / 1e9;
        if x < 2.0 { format!("{} milliard de km", short(x)) } else { format!("{} milliards de km", short(x)) }
    } else {
        let x = km / 1e12;
        if x < 2.0 { format!("{} billion de km", short(x)) } else { format!("{} billions de km", short(x)) }
    }
}

fn km_range(lo: f64, hi: f64) -> String {
    let unit = |km: f64| if km < 1e9 { (1e6, "millions") } else if km < 1e12 { (1e9, "milliards") } else { (1e12, "billions") };
    let (d, u) = unit(hi);
    let f = |x: f64| if x / d < 10.0 { num(x / d, 1) } else { num(x / d, 0) };
    format!("{} à {} {u} de km", f(lo), f(hi))
}

fn diameter_text(radius_km: f64) -> String {
    let d = radius_km * 2.0;
    if d >= 1e6 { km_text(d) } else if d >= 1000.0 { format!("{} km", num((d / 100.0).round() * 100.0, 0)) } else { format!("{} km", num(d, 0)) }
}

fn days_text(d: f64) -> String {
    if d < 2.0 {
        format!("{} h", num(d * 24.0, 1))
    } else if d < 700.0 {
        format!("{} jours", num(d, if d < 20.0 { 1 } else { 0 }))
    } else {
        format!("{} ans", num(d / 365.25, if d < 36525.0 { 1 } else { 0 }))
    }
}

/// Length of a body's day, and what the tides made of it (short: the panel does not widen).
fn day_text(sys: &StarSystem, b: &Body) -> String {
    let p = &b.preset;
    let days = days_text(p.rotation.period as f64 / 24.0);
    let name = |id: u32| sys.body(id).map_or("?".to_string(), |x| x.name.clone());
    match b.info.spin {
        Spin::Synchronous { to: 0 } if p.gas.enabled => format!("{days}, synchrone"),
        Spin::Synchronous { to: 0 } => "verrouillé sur l'étoile".into(),
        Spin::Synchronous { to } if b.role == Role::Moon => format!("synchrone avec {}", name(to)),
        Spin::Synchronous { to } => format!("{days}, synchrone avec {}", name(to)),
        Spin::Resonant { spin, orbits } => format!("{days}, résonance {spin}:{orbits}"),
        Spin::AirTides if p.rotation.tilt > 90.0 => format!("{days}, rétrograde"),
        Spin::Slowed => format!("{days}, freiné"),
        _ => days,
    }
}

/// What the tides have done or will do to the body's spin, when it is worth saying.
fn tides_text(sys: &StarSystem, b: &Body) -> Option<String> {
    let t = b.info.lock_gyr;
    let span = |g: f64| {
        if g < 0.001 {
            format!("{} mille ans", num((g * 1e6).max(1.0), 0))
        } else if g < 1.0 {
            format!("{} millions d'années", num(g * 1000.0, 0))
        } else {
            format!("{} milliards d'années", num(g, 1))
        }
    };
    match b.info.spin {
        Spin::Synchronous { to } if b.role != Role::Moon && to != 0 => Some("verrouillage mutuel".into()),
        Spin::Synchronous { .. } => Some(format!("verrouillé depuis {}", span((sys.age_gyr - t).max(0.0)))),
        Spin::Resonant { .. } => Some(format!("capturé depuis {}", span((sys.age_gyr - t).max(0.0)))),
        Spin::AirTides => Some("l'atmosphère empêche le verrouillage".into()),
        _ if t < sys.age_gyr * 50.0 => Some(format!("verrouillé dans {}", span(t - sys.age_gyr))),
        _ => None,
    }
}

// ---------------------------------------------------------------- thumbnails

/// Pictures of each body, rendered on the GPU (transparent background), a few sizes each so
/// small ones stay crisp.
const LEVELS: [u32; 3] = [384, 128, 48];
/// Camera elevation of the pictures, radians.
const THUMB_PITCH: f32 = 0.12;

struct Thumb {
    key: String,
    levels: Vec<(u32, egui::TextureId, wgpu::Texture)>,
    fill: f32,
}

pub struct Thumbs {
    renderer: Renderer,
    map: HashMap<u32, Thumb>,
    pending: Vec<(u32, String)>,
    /// Bodies drawn larger than their pictures: a sharper one is rendered next.
    wanted_hi: std::cell::RefCell<Vec<u32>>,
    /// Pictures of the face turned to the star (seen from it), for the sky of the planet
    /// editor, which shades them with their phase; and the bodies waiting for one.
    lit: HashMap<u32, Thumb>,
    wanted_lit: std::cell::RefCell<Vec<u32>>,
    /// Relative light: every world pictured under the Earth's light.
    relative: bool,
}

/// The light the Earth receives, as the renderer takes it (`star_intensity(1.0)`).
pub const EARTH_LIGHT: f32 = 10.0;

/// A body as it is drawn: under relative light, a world gets the Earth's light whatever its
/// distance to the star. Display only: the body itself, its code and its fields do not change.
pub fn drawn(p: &Preset, relative: bool) -> std::borrow::Cow<'_, Preset> {
    // (No light at all: a brown dwarf at the centre of its system, that only glows.)
    if !relative || p.stellar.enabled || p.star.intensity <= 0.0 || p.star.intensity == EARTH_LIGHT {
        return std::borrow::Cow::Borrowed(p);
    }
    let mut p = p.clone();
    p.star.intensity = EARTH_LIGHT;
    std::borrow::Cow::Owned(p)
}

/// Size of the pictures of lit faces.
const LIT_LEVEL: u32 = 512;

/// Size of the sharp picture rendered when a body is zoomed in on.
const HI_LEVEL: u32 = 1280;

/// Share of the picture's half-height the disc fills (room for haze, corona or rings).
fn fill_for(p: &Preset) -> f32 {
    if p.stellar.enabled {
        0.62
    } else if p.rings.enabled {
        (0.92 / p.rings.outer.max(1.0)).min(0.8)
    } else {
        0.8
    }
}

/// The view of a body alone on a transparent ground, filling its picture.
pub fn portrait(p: &Preset) -> View {
    let fill = if p.stellar.enabled || p.rings.enabled { fill_for(p) } else { 0.92 };
    let distance = 1.0 / (fill * 16f32.to_radians().tan()).atan().sin();
    View { camera: Camera { yaw: 0.0, pitch: THUMB_PITCH, distance, ..Default::default() }, transparent: true, ..Default::default() }
}

impl Thumbs {
    pub fn new(device: &wgpu::Device, programs: &Programs) -> Self {
        Thumbs {
            renderer: Renderer::with(device, programs),
            map: HashMap::new(),
            pending: Vec::new(),
            wanted_hi: Default::default(),
            lit: HashMap::new(),
            wanted_lit: Default::default(),
            relative: false,
        }
    }

    /// Notes which bodies look different now (or are new): they get rendered again.
    pub fn sync(&mut self, sys: &StarSystem) {
        self.pending.clear();
        for b in &sys.bodies {
            let key = drawn(&b.preset, self.relative).to_json();
            if self.map.get(&b.id).is_none_or(|t| t.key != key) {
                self.pending.push((b.id, key));
            }
        }
        // Planets first, then the star, then moons and small bodies.
        let rank = |id: u32| sys.body(id).map_or(9, |b| match b.role {
            Role::Planet => 0,
            Role::Star => 1,
            Role::Dwarf => 2,
            Role::Moon => 3,
        });
        self.pending.sort_by_key(|(id, _)| rank(*id));
    }

    pub fn busy(&self) -> bool {
        !self.pending.is_empty()
    }

    pub fn remaining(&self) -> usize {
        self.pending.len()
    }

    /// Renders pending pictures for about `budget` (at least one).
    pub fn update(&mut self, rs: &egui_wgpu::RenderState, generator: &Generator, sys: &StarSystem, budget: Duration) {
        let start = Instant::now();
        while !self.pending.is_empty() && (start.elapsed() < budget || start.elapsed().is_zero()) {
            let (id, key) = self.pending.remove(0);
            if let Some(b) = sys.body(id) {
                self.render(rs, generator, b, key);
            }
            if start.elapsed() > budget / 2 {
                return;
            }
        }
        // Then one sharp picture for a body seen large.
        if self.pending.is_empty() {
            let want = std::mem::take(&mut *self.wanted_hi.borrow_mut());
            if let Some(b) = want.into_iter().find_map(|id| sys.body(id)) {
                self.render_hi(rs, generator, b);
            }
            let want = std::mem::take(&mut *self.wanted_lit.borrow_mut());
            if let Some(b) = want.into_iter().find_map(|id| sys.body(id)) {
                self.render_lit(rs, generator, b);
            }
        }
    }

    /// The face of a body turned to its star, seen from the star.
    fn render_lit(&mut self, rs: &egui_wgpu::RenderState, generator: &Generator, b: &Body) {
        let p = &*drawn(&b.preset, self.relative);
        let key = p.to_json();
        if self.lit.get(&b.id).is_some_and(|t| t.key == key) {
            return;
        }
        let res = if p.gas.enabled { 256 } else { 512 };
        let planet = generator.generate(&rs.device, &rs.queue, p, res);
        self.renderer.set_planet(&rs.device, &planet);
        let fill = fill_for(p);
        let distance = 1.0 / (fill * 16f32.to_radians().tan()).atan().sin();
        let s = glam::Vec3::from(p.star.direction).normalize_or(glam::Vec3::Z);
        let camera = Camera { yaw: s.x.atan2(s.z), pitch: s.y.clamp(-0.99, 0.99).asin(), distance, ..Default::default() };
        let view = View { camera, transparent: true, ..Default::default() };
        let tex = rs.device.create_texture(&wgpu::TextureDescriptor {
            label: Some("lit face"),
            size: wgpu::Extent3d { width: LIT_LEVEL, height: LIT_LEVEL, depth_or_array_layers: 1 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: wgpu::TextureFormat::Rgba8UnormSrgb,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
            view_formats: &[crate::SHOWN_FORMAT],
        });
        let tv = tex.create_view(&Default::default());
        let mut enc = rs.device.create_command_encoder(&Default::default());
        self.renderer.render(&rs.device, &rs.queue, &mut enc, &tv, LIT_LEVEL, LIT_LEVEL, p, &view);
        rs.queue.submit([enc.finish()]);
        let mut er = rs.renderer.write();
        let id = match self.lit.remove(&b.id).and_then(|o| o.levels.into_iter().next()) {
            Some((_, id, _)) => {
                er.update_egui_texture_from_wgpu_texture(&rs.device, &crate::shown(&tex), wgpu::FilterMode::Linear, id);
                id
            }
            None => er.register_native_texture(&rs.device, &crate::shown(&tex), wgpu::FilterMode::Linear),
        };
        self.lit.insert(b.id, Thumb { key, levels: vec![(LIT_LEVEL, id, tex)], fill });
    }

    /// The picture of a body's lit face for a disc `diameter` physical pixels wide, and the
    /// share of its half-size the disc fills; asked for when missing (or out of date).
    pub fn lit(&self, id: u32, diameter: f32) -> Option<(egui::TextureId, f32)> {
        if diameter < 10.0 {
            return None;
        }
        let stale = self.lit.get(&id).is_none_or(|t| self.map.get(&id).is_some_and(|m| m.key != t.key));
        if stale {
            let mut w = self.wanted_lit.borrow_mut();
            if !w.contains(&id) {
                w.push(id);
            }
        }
        self.lit.get(&id).map(|t| (t.levels[0].1, t.fill))
    }

    fn render_hi(&mut self, rs: &egui_wgpu::RenderState, generator: &Generator, b: &Body) {
        let Some(t) = self.map.get(&b.id) else { return };
        if t.levels.first().is_some_and(|l| l.0 >= HI_LEVEL) {
            return;
        }
        let p = &*drawn(&b.preset, self.relative);
        let res = if p.stellar.enabled || p.gas.enabled { 512 } else { 1536 };
        let planet = generator.generate(&rs.device, &rs.queue, p, res);
        self.renderer.set_planet(&rs.device, &planet);
        let fill = t.fill;
        let distance = 1.0 / (fill * 16f32.to_radians().tan()).atan().sin();
        let view = View { camera: Camera { yaw: 0.0, pitch: THUMB_PITCH, distance, ..Default::default() }, transparent: true, ..Default::default() };
        let tex = rs.device.create_texture(&wgpu::TextureDescriptor {
            label: Some("thumbnail hi"),
            size: wgpu::Extent3d { width: HI_LEVEL, height: HI_LEVEL, depth_or_array_layers: 1 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: wgpu::TextureFormat::Rgba8UnormSrgb,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
            view_formats: &[crate::SHOWN_FORMAT],
        });
        let tv = tex.create_view(&Default::default());
        let mut enc = rs.device.create_command_encoder(&Default::default());
        self.renderer.render(&rs.device, &rs.queue, &mut enc, &tv, HI_LEVEL, HI_LEVEL, p, &view);
        rs.queue.submit([enc.finish()]);
        let id = rs.renderer.write().register_native_texture(&rs.device, &crate::shown(&tex), wgpu::FilterMode::Linear);
        if let Some(t) = self.map.get_mut(&b.id) {
            t.levels.insert(0, (HI_LEVEL, id, tex));
        }
    }

    /// Whether sharper pictures are waiting to be rendered.
    pub fn wants_more(&self) -> bool {
        !self.wanted_hi.borrow().is_empty() || !self.wanted_lit.borrow().is_empty()
    }

    fn render(&mut self, rs: &egui_wgpu::RenderState, generator: &Generator, b: &Body, key: String) {
        let p = &*drawn(&b.preset, self.relative);
        let res = if p.stellar.enabled || p.gas.enabled { 256 } else { 512 };
        let planet = generator.generate(&rs.device, &rs.queue, p, res);
        self.renderer.set_planet(&rs.device, &planet);
        let fill = fill_for(p);
        let distance = 1.0 / (fill * 16f32.to_radians().tan()).atan().sin();
        let view = View { camera: Camera { yaw: 0.0, pitch: THUMB_PITCH, distance, ..Default::default() }, transparent: true, ..Default::default() };
        let old = self.map.remove(&b.id);
        let mut levels = Vec::new();
        for (k, &size) in LEVELS.iter().enumerate() {
            let tex = rs.device.create_texture(&wgpu::TextureDescriptor {
                label: Some("thumbnail"),
                size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 1 },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: wgpu::TextureFormat::Rgba8UnormSrgb,
                usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
                view_formats: &[crate::SHOWN_FORMAT],
            });
            let tv = tex.create_view(&Default::default());
            let mut enc = rs.device.create_command_encoder(&Default::default());
            self.renderer.render(&rs.device, &rs.queue, &mut enc, &tv, size, size, p, &view);
            rs.queue.submit([enc.finish()]);
            let mut er = rs.renderer.write();
            let id = match old.as_ref().and_then(|o| o.levels.get(k)) {
                Some((_, id, _)) => {
                    er.update_egui_texture_from_wgpu_texture(&rs.device, &crate::shown(&tex), wgpu::FilterMode::Linear, *id);
                    *id
                }
                None => er.register_native_texture(&rs.device, &crate::shown(&tex), wgpu::FilterMode::Linear),
            };
            levels.push((size, id, tex));
        }
        self.map.insert(b.id, Thumb { key, levels, fill });
    }

    /// The picture to draw a disc `diameter` physical pixels wide, and the share of its
    /// half-size the disc fills.
    fn get(&self, id: u32, diameter: f32) -> Option<(egui::TextureId, f32)> {
        let t = self.map.get(&id)?;
        let need = diameter / t.fill;
        if need > t.levels.first().map_or(0, |l| l.0) as f32 * 1.15 && t.levels.first().is_some_and(|l| l.0 < HI_LEVEL) {
            let mut w = self.wanted_hi.borrow_mut();
            if !w.contains(&id) {
                w.push(id);
            }
        }
        let pick = t.levels.iter().rev().find(|(s, _, _)| *s as f32 >= need * 1.1).or(t.levels.first())?;
        Some((pick.1, t.fill))
    }
}

// ---------------------------------------------------------------- the system UI

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum SysMode {
    Relative,
    Full,
}

pub enum Action {
    /// Open this body in the planet editor.
    Edit(u32),
}

struct Dot {
    a: f64,
    phase: f64,
    incl: f64,
    node: f64,
    /// Radians per day.
    speed: f64,
}

pub struct SystemUi {
    pub sys: StarSystem,
    /// The systems replaced by another one, the latest last, to go back to.
    replaced: Vec<StarSystem>,
    pub mode: SysMode,
    pub selected: Option<u32>,
    code_input: String,
    star_class: Option<&'static str>,
    /// Stars of the next systems drawn (none: at random).
    star_count: Draw,
    pub thumbs: Thumbs,
    pub status: String,
    dir: PathBuf,
    saved: Vec<PathBuf>,
    bg_stars: Vec<[f32; 3]>,
    // The whole system in motion.
    yaw: f32,
    pitch: f32,
    zoom: f32,
    /// Slid aside, points at zoom 1.
    pan: Vec2,
    log: bool,
    pub days: f64,
    pub playing: bool,
    speed: f64,
    focus: Option<u32>,
    belt_dots: Vec<(BeltKind, Vec<Dot>)>,
    /// Zoom and offset of each band of the plate (sizes, distances, worlds).
    band_zoom: [f32; 3],
    band_off: [Vec2; 3],
    /// The band shown full page (0 sizes, 1 distances, 2 worlds), the one it is replacing,
    /// and how far along that swap is (0 to 1).
    tab: usize,
    tab_from: usize,
    tab_p: f32,
    /// The capture mode: the plates without tabs, buttons, outlines or tooltips.
    pub bare: bool,
    /// The swap held where it is (for screenshots).
    tab_hold: bool,
    /// A world being dragged along the distance axis.
    drag: Option<AxisDrag>,
    /// The distance axis of the last frame: its decades (log10 km), and the worlds on it.
    dist_axis: (f64, f64),
    dist_hits: Vec<(Pos2, f32, u32)>,
    /// The name being typed for a body.
    name_edit: (u32, String),
    /// A body shown on an orbit not yet written in the code.
    orbit_dirty: Option<u32>,
}

/// A world dragged along the distance axis: the axis stays as it was when the drag began.
struct AxisDrag {
    id: u32,
    axis: (f64, f64),
    /// Where it was, to put it back (Échap).
    from: f64,
}

/// A band's zoom: scene points move away from the band's corner, the text keeps its size.
#[derive(Clone, Copy)]
struct Zm {
    o: Pos2,
    z: f32,
    off: Vec2,
}

impl Zm {
    fn p(&self, q: Pos2) -> Pos2 {
        self.o + (q - self.o) * self.z + self.off
    }
}

/// Largest zoom of each band of the plate.
const BAND_MAX_ZOOM: [f32; 3] = [60.0, 40.0, 6.0];

/// The folder tabs of the plate: title, and what to know to read it.
const TABS: [(&str, Option<&str>); 3] = [
    ("Tailles à l'échelle", None),
    ("Distance à l'étoile", Some("chaque graduation vers la droite est dix fois plus loin")),
    ("Les mondes et leurs lunes", Some("pas à l'échelle, dans l'ordre depuis l'étoile")),
];
/// Height of the strip of tabs under the plate.
const TAB_H: f32 = 46.0;
/// Seconds a folder takes to come to the front.
const TAB_SWAP_S: f32 = 0.62;
const STRIP: Color32 = Color32::from_rgb(4, 6, 11);

fn ease_out(t: f32) -> f32 {
    1.0 - (1.0 - t.clamp(0.0, 1.0)).powi(4)
}
fn ease_in_out(t: f32) -> f32 {
    let t = t.clamp(0.0, 1.0);
    if t < 0.5 { 4.0 * t * t * t } else { 1.0 - (-2.0 * t + 2.0).powi(3) / 2.0 }
}
fn lerp(a: f32, b: f32, t: f32) -> f32 {
    a + (b - a) * t
}
fn lerp_color(a: Color32, b: Color32, t: f32) -> Color32 {
    let m = |x: u8, y: u8| lerp(x as f32, y as f32, t.clamp(0.0, 1.0)).round() as u8;
    Color32::from_rgba_unmultiplied(m(a.r(), b.r()), m(a.g(), b.g()), m(a.b(), b.b()), m(a.a(), b.a()))
}

const CLASSES: [(Option<&str>, &str); 8] = [
    (None, "au hasard"),
    (Some("STO"), "O (bleue)"),
    (Some("STB"), "B (bleu-blanc)"),
    (Some("STA"), "A (blanche)"),
    (Some("STF"), "F (blanc-jaune)"),
    (Some("STG"), "G (jaune, Soleil)"),
    (Some("STK"), "K (orange)"),
    (Some("STM"), "M (naine rouge)"),
];

/// What the next systems drawn are.
#[derive(Clone, Copy, PartialEq)]
enum Draw {
    Any,
    Stars(u8),
    TwinSuns,
    BrownDwarf,
}

const COUNTS: [(Draw, &str, &str); 6] = [
    (Draw::Any, "au hasard", "une seule étoile 4 fois sur 5, sinon le plus souvent deux soleils au centre ; une naine brune une fois sur 500"),
    (Draw::Stars(1), "simple", "une seule étoile"),
    (Draw::TwinSuns, "deux soleils au centre", "deux étoiles bien séparées au centre, toutes les planètes tournent autour des deux"),
    (Draw::Stars(2), "binaire", "deux étoiles : une paire serrée dont les mondes font le tour, ou une compagne lointaine"),
    (Draw::Stars(3), "ternaire", "trois étoiles : une paire serrée et une troisième au loin, ou une étoile et une paire lointaine"),
    (Draw::BrownDwarf, "naine brune", "un astre trop léger pour être une étoile, qui rougeoie, et quelques mondes serrés autour ; le type d'étoile ne compte pas"),
];

impl SystemUi {
    pub fn new(device: &wgpu::Device, programs: &Programs, sys: StarSystem, dir: PathBuf) -> Self {
        let mut r = 0x1234_5678u32;
        let mut next = || {
            r ^= r << 13;
            r ^= r >> 17;
            r ^= r << 5;
            r as f32 / u32::MAX as f32
        };
        let bg_stars = (0..520).map(|_| [next(), next(), next().powf(3.0)]).collect();
        let saved = list_json(&dir);
        let mut ui = SystemUi {
            code_input: sys.code(),
            sys,
            replaced: Vec::new(),
            mode: SysMode::Relative,
            selected: None,
            star_class: None,
            star_count: Draw::Any,
            thumbs: Thumbs::new(device, programs),
            status: String::new(),
            dir,
            saved,
            bg_stars,
            yaw: 0.35,
            pitch: 0.95,
            zoom: 1.0,
            pan: Vec2::ZERO,
            log: true,
            days: 0.0,
            playing: true,
            speed: 8.0,
            focus: None,
            belt_dots: Vec::new(),
            band_zoom: [1.0; 3],
            band_off: [Vec2::ZERO; 3],
            tab: 0,
            tab_from: 0,
            tab_p: 1.0,
            bare: false,
            tab_hold: false,
            drag: None,
            dist_axis: (0.0, 1.0),
            dist_hits: Vec::new(),
            name_edit: (u32::MAX, String::new()),
            orbit_dirty: None,
        };
        ui.changed();
        ui
    }

    /// Whether every world is shown under the Earth's light.
    pub fn relative_light(&self) -> bool {
        self.thumbs.relative
    }

    pub fn set_relative_light(&mut self, on: bool) {
        if self.thumbs.relative != on {
            self.thumbs.relative = on;
            self.thumbs.sync(&self.sys);
        }
    }

    /// The button that turns relative light on and off (system views and planet editor).
    pub fn light_button(&mut self, ui: &mut egui::Ui) {
        let on = self.relative_light();
        let hint = "Montre toutes les planètes et les lunes sous la lumière que reçoit la Terre, quelle que soit leur distance à l'étoile. Affichage seulement : les mondes et leurs codes ne changent pas";
        if ui.add(egui::Button::new("Lumière relative").selected(on)).on_hover_text(hint).clicked() {
            self.set_relative_light(!on);
        }
    }

    /// After any change to the system: code, pictures, belts.
    pub fn changed(&mut self) {
        self.code_input = self.sys.code();
        self.thumbs.sync(&self.sys);
        if self.selected.is_some_and(|id| self.sys.body(id).is_none()) {
            self.selected = None;
        }
        if self.focus.is_some_and(|id| self.sys.body(id).is_none()) {
            self.focus = None;
        }
        let m = self.sys.star.mass_sun.max(0.05);
        let mut seed = self.sys.seed ^ 0x9e37_79b9;
        let mut rnd = move || {
            seed ^= seed << 13;
            seed ^= seed >> 17;
            seed ^= seed << 5;
            seed as f64 / u32::MAX as f64
        };
        self.belt_dots = self
            .sys
            .belts
            .iter()
            .map(|b| {
                let n = match b.kind {
                    BeltKind::Rocky => 700,
                    BeltKind::Icy => 900,
                    BeltKind::Comets => 700,
                };
                let dots = (0..n)
                    .map(|_| {
                        let a = (b.inner.ln() + (b.outer.ln() - b.inner.ln()) * rnd()).exp();
                        let incl = if b.kind == BeltKind::Comets { (rnd() * 2.0 - 1.0).asin() } else { (rnd() - 0.5) * b.spread.to_radians() };
                        Dot {
                            a,
                            phase: rnd() * std::f64::consts::TAU,
                            incl,
                            node: rnd() * std::f64::consts::TAU,
                            speed: std::f64::consts::TAU / (365.25 * a.powf(1.5) / m.sqrt()),
                        }
                    })
                    .collect();
                (b.kind, dots)
            })
            .collect();
    }

    /// Another system in place of this one, which is kept to go back to. Not while `held`:
    /// the retouched body is known by its number alone, and would land in the new system.
    fn replace(&mut self, sys: StarSystem, status: String, held: bool) {
        if held {
            self.status = crate::flight::HELD.into();
            return;
        }
        self.replaced.push(self.sys.clone());
        self.set_system(sys);
        self.status = status;
    }

    fn set_system(&mut self, sys: StarSystem) {
        self.sys = sys;
        self.drag = None;
        self.orbit_dirty = None;
        self.selected = None;
        self.focus = None;
        self.zoom = 1.0;
        self.pan = Vec2::ZERO;
        self.band_zoom = [1.0; 3];
        self.band_off = [Vec2::ZERO; 3];
        self.changed();
    }

    /// Shows a body on another orbit at once (figures, plate), without writing it in the
    /// code yet: [`Self::commit_orbit`] does, once the gesture ends.
    fn preview_orbit(&mut self, id: u32, a: f64, e: f64, i: f64) {
        if let Some(b) = self.sys.bodies.iter_mut().find(|b| b.id == id) {
            b.orbit.a = a;
            b.orbit.e = e;
            b.orbit.i = i;
            self.sys.update();
            self.orbit_dirty = Some(id);
        }
    }

    /// Writes a body's current orbit in the system's code.
    fn commit_orbit(&mut self, id: u32) {
        if self.orbit_dirty.take() != Some(id) {
            return;
        }
        let Some(b) = self.sys.body(id).cloned() else { return };
        let moons = self.sys.moons_of(id).count();
        match self.sys.set_orbit(id, b.orbit.a, b.orbit.e, b.orbit.i) {
            Ok(()) => {
                let lost = moons.saturating_sub(self.sys.moons_of(id).count());
                let d = if b.role == Role::Moon { format!("{} km", num(b.orbit.a * AU_KM, 0)) } else { format!("{} UA", num(b.orbit.a, 3)) };
                self.status = format!("{} : orbite à {d}", b.name);
                if lost > 0 {
                    self.status.push_str(&format!(" ({lost} lune{} perdue{}, hors de sa sphère de Hill)", if lost > 1 { "s" } else { "" }, if lost > 1 { "s" } else { "" }));
                }
            }
            Err(e) => self.status = format!("{e}"),
        }
        self.changed();
    }

    /// What goes wrong at a world's orbit: an other world too close for both to stay.
    fn crowding(&self, b: &Body) -> Option<String> {
        let (lo, hi) = self.sys.stable_range();
        if b.role == Role::Star {
            let lost = self.sys.planets().filter(|p| p.orbit.periapsis() < lo || p.orbit.apoapsis() > hi).count();
            return (lost > 0).then(|| format!("{lost} orbite{} rendue{} instable{0} par les étoiles", if lost > 1 { "s" } else { "" }, if lost > 1 { "s" } else { "" }));
        }
        if b.role != Role::Moon && b.orbit.periapsis() < lo {
            return Some(format!("trop près de la paire d'étoiles (moins de {} UA) : orbite instable", num(lo, 2)));
        }
        if b.role != Role::Moon && b.orbit.apoapsis() > hi {
            return Some(format!("trop près de l'étoile compagne (plus de {} UA) : orbite instable", num(hi, 1)));
        }
        if b.role == Role::Moon {
            return None;
        }
        self.sys
            .planets()
            .filter(|p| p.id != b.id)
            .find(|p| {
                let cross = b.orbit.periapsis() < p.orbit.apoapsis() && p.orbit.periapsis() < b.orbit.apoapsis();
                let ratio = (b.orbit.a / p.orbit.a).max(p.orbit.a / b.orbit.a);
                cross || ratio < 1.18
            })
            .map(|p| format!("trop près de {} : orbites instables", p.name))
    }

    /// Zooms a band of the plate (0 sizes, 1 distances, 2 worlds) on its centre.
    pub fn set_band_zoom(&mut self, k: usize, zoom: f32) {
        if k < 3 {
            self.band_zoom[k] = zoom.clamp(1.0, BAND_MAX_ZOOM[k]);
            self.band_off[k] = Vec2::NAN;
            self.tab = k;
            self.tab_p = 1.0;
        }
    }

    /// Show a band of the plate full page; with `from`, caught partway through the swap
    /// from another one (`(band, progress)`).
    pub fn set_tab(&mut self, k: usize, from: Option<(usize, f32)>) {
        if k < 3 {
            self.tab = k;
            (self.tab_from, self.tab_p) = from.map_or((k, 1.0), |(f, p)| (f.min(2), p.clamp(0.0, 1.0)));
            self.tab_hold = from.is_some();
        }
    }

    /// Bring a band of the plate to the front, the folder way.
    fn open_tab(&mut self, k: usize) {
        if k != self.tab {
            self.drag = None;
            self.tab_from = self.tab;
            self.tab = k;
            self.tab_p = 0.0;
            self.tab_hold = false;
        }
    }

    // ------------------------------------------------------------ paint helpers

    fn paint_body(&self, painter: &Painter, b: &Body, center: Pos2, radius: f32, ppp: f32) {
        if radius < 1.8 {
            painter.circle_filled(center, radius.max(0.9), body_color(&b.preset));
            return;
        }
        match self.thumbs.get(b.id, radius * 2.0 * ppp) {
            Some((id, fill)) => {
                let half = radius / fill;
                let uv = Rect::from_min_max(pos2(0.0, 0.0), pos2(1.0, 1.0));
                painter.image(id, Rect::from_center_size(center, Vec2::splat(half * 2.0)), uv, Color32::WHITE);
            }
            None => {
                painter.circle_filled(center, radius, body_color(&b.preset).gamma_multiply(0.55));
            }
        }
    }

    /// The spin axis through a body's picture, as it leans in the picture (same camera).
    fn paint_axis(&self, painter: &Painter, b: &Body, center: Pos2, radius: f32) {
        if radius < 7.0 || b.preset.stellar.enabled {
            return;
        }
        let axis = planetgen_render::tilt_fwd(&b.preset, glam::Vec3::Y);
        let (sp, cp) = THUMB_PITCH.sin_cos();
        let d = vec2(axis.x, -(axis.y * cp - axis.z * sp));
        let ext = radius * 1.28;
        let stroke = Stroke::new(1.0, alpha(INK, 0.55));
        painter.line_segment([center - d * ext, center - d * radius * 0.98], stroke);
        painter.line_segment([center + d * radius * 0.98, center + d * ext], stroke);
    }

    fn paint_background(&self, painter: &Painter, rect: Rect) {
        painter.rect_filled(rect, 0.0, BG);
        for s in &self.bg_stars {
            let p = pos2(rect.left() + s[0] * rect.width(), rect.top() + s[1] * rect.height());
            painter.circle_filled(p, 0.5 + s[2] * 0.9, alpha(Color32::from_rgb(220, 225, 240), 0.15 + s[2] * 0.6));
        }
    }

    // ------------------------------------------------------------ left panel

    /// The system's controls: code, new system, the list of bodies. `held`: a retouched body
    /// waits to be applied to this system.
    pub fn controls(&mut self, ui: &mut egui::Ui, fresh: u32, held: bool) {
        ui.add_space(6.0);
        ui.heading("Système stellaire");
        // Button first, from the right; the field then takes exactly the room left. (A field
        // sized from the panel width plus a button made the panel grow every frame.)
        let row = vec2(ui.available_width(), ui.spacing().interact_size.y);
        ui.allocate_ui_with_layout(row, egui::Layout::right_to_left(egui::Align::Center), |ui| {
            let load = ui.button("Charger").clicked();
            let edit = egui::TextEdit::singleline(&mut self.code_input).desired_width(ui.available_width()).font(egui::TextStyle::Monospace);
            let r = ui.add(edit).on_hover_text("Code du système : il recrée exactement le même système, changements compris");
            let enter = r.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter));
            if load || enter {
                match StarSystem::from_code(&self.code_input) {
                    Ok(s) => {
                        let status = format!("Système {} chargé", s.name);
                        self.replace(s, status, held);
                    }
                    Err(e) => self.status = format!("Code invalide : {e}"),
                }
            }
        });
        ui.horizontal(|ui| {
            if ui.button("🎲 Nouveau système").on_hover_text("Tire un système complet : étoiles, planètes, lunes, ceintures").clicked() {
                let s = match self.star_count {
                    Draw::Any => StarSystem::random(fresh, self.star_class),
                    Draw::Stars(n) => StarSystem::generate_multiple(fresh, self.star_class, n),
                    Draw::TwinSuns => StarSystem::twin_suns(fresh, self.star_class),
                    Draw::BrownDwarf => StarSystem::brown_dwarf(fresh),
                }
                .simulated()
                .faulted();
                self.replace(s, String::new(), held);
            }
            egui::ComboBox::from_id_salt("star_class")
                .selected_text(CLASSES.iter().find(|c| c.0 == self.star_class).map_or("au hasard", |c| c.1))
                .width(130.0)
                .show_ui(ui, |ui| {
                    for (c, name) in CLASSES {
                        ui.selectable_value(&mut self.star_class, c, format!("Étoile {name}"));
                    }
                })
                .response
                .on_hover_text("Type de l'étoile principale des prochains systèmes tirés");
        });
        if !self.replaced.is_empty() && ui.button("↶ Système précédent").on_hover_text("Reprend le système d'avant le dernier tirage ou chargement, changements compris").clicked() {
            if held {
                self.status = crate::flight::HELD.into();
            } else if let Some(s) = self.replaced.pop() {
                self.status = format!("Retour au système {}", s.name);
                self.set_system(s);
            }
        }
        ui.horizontal(|ui| {
            ui.label("Nombre d'étoiles");
            egui::ComboBox::from_id_salt("star_count")
                .selected_text(COUNTS.iter().find(|c| c.0 == self.star_count).map_or("au hasard", |c| c.1))
                .width(150.0)
                .show_ui(ui, |ui| {
                    for (c, name, hint) in COUNTS {
                        ui.selectable_value(&mut self.star_count, c, name).on_hover_text(hint);
                    }
                })
                .response
                .on_hover_text("Étoiles au centre des prochains systèmes tirés");
        });
        ui.horizontal(|ui| {
            if !self.sys.is_simulated()
                && ui.button("⛰ Passer en HD").on_hover_text("Simule le relief de tous les mondes du système (érosion, sédiments, couches de roche). Ils restent les mêmes ; Annuler y revient").clicked()
            {
                self.sys = self.sys.clone().simulated();
                self.status = "Relief simulé sur tous les mondes".into();
                self.changed();
            }
            if !self.sys.is_faulted()
                && ui.button("⛏ Creuser les failles").on_hover_text("Taille les fractures et les canyons de tous les mondes du système dans leur relief. Ils restent les mêmes ; les planètes modifiées à la main gardent leur propre réglage ; Annuler y revient").clicked()
            {
                self.sys = self.sys.clone().faulted();
                self.status = "Failles et canyons creusés sur tous les mondes".into();
                self.changed();
            }
            if ui.button("📋 Copier le code").clicked() {
                ui.ctx().copy_text(self.sys.code());
                self.status = "Code copié".into();
            }
            let can = !self.sys.ops.is_empty() && self.drag.is_none();
            let typing = ui.ctx().memory(|m| m.focused().is_some());
            let key = !typing && ui.input_mut(|i| i.consume_key(egui::Modifiers::COMMAND, egui::Key::Z));
            let clicked = ui.add_enabled(can, egui::Button::new("↶ Annuler")).on_hover_text("Défait le dernier changement (Ctrl+Z)").clicked();
            if can && (clicked || key) {
                if let Some(s) = self.sys.undo() {
                    let sel = self.selected;
                    self.sys = s;
                    self.selected = sel;
                    self.status = "Dernier changement défait".into();
                    self.changed();
                }
            }
        });

        ui.separator();
        let st = &self.sys.star;
        ui.label(egui::RichText::new(format!("{} — {}", self.sys.name, st.spectral)).strong());
        ui.small(format!(
            "{} K · {} L☉ · {} M☉ · {} milliards d'années",
            num(st.temperature, 0),
            num(st.luminosity, if st.luminosity < 0.001 { 6 } else if st.luminosity < 0.1 { 3 } else { 2 }),
            num(st.mass_sun, 2),
            num(self.sys.age_gyr, 1)
        ));
        for b in self.sys.star_bodies().skip(1) {
            let how = match b.parent {
                Some(0) => "au centre avec l'étoile principale".to_string(),
                Some(h) => format!("en paire avec {}", self.sys.body(h).map_or("?", |h| h.name.as_str())),
                None => "au loin".to_string(),
            };
            let class = self.sys.star_info(b.id).map_or("", |s| s.spectral.as_str());
            ui.small(format!("★ {} ({class}) : {how}, à {} UA, tour en {}", b.name, num(b.orbit.a, if b.orbit.a < 10.0 { 2 } else { 0 }), days_text(b.info.period_days)));
        }
        let (lo, hi) = self.sys.stable_range();
        if lo > 0.0 || hi.is_finite() {
            let text = match (lo > 0.0, hi.is_finite()) {
                (true, true) => format!("Orbites stables : {} – {} UA", num(lo, 2), num(hi, 1)),
                (true, false) => format!("Orbites stables : au-delà de {} UA", num(lo, 2)),
                _ => format!("Orbites stables : en deçà de {} UA", num(hi, 1)),
            };
            ui.small(text).on_hover_text("Domaine où une planète n'est ni éjectée ni arrachée par les étoiles (Holman et Wiegert 1999)");
        }
        let fine = if st.hz_outer < 0.05 { 4 } else { 2 };
        ui.small(format!("Zone habitable : {} – {} UA", num(st.hz_inner, fine), num(st.hz_outer, fine)));
        ui.small(format!("Ligne des glaces : {} UA", num(st.frost_line, fine)));

        ui.separator();
        ui.horizontal(|ui| {
            ui.label(egui::RichText::new("Corps").strong());
            if ui.button("+ Planète").on_hover_text("Ajoute une planète sur une orbite stable libre, adaptée à sa distance").clicked() {
                match self.sys.add_planet(fresh) {
                    Some(id) => {
                        self.selected = Some(id);
                        let name = self.sys.body(id).map_or("", |b| b.name.as_str());
                        self.status = format!("{name} ajoutée : glissez-la sur l'axe des distances pour la placer");
                    }
                    None => self.status = "Plus d'orbite stable libre".into(),
                }
                self.changed();
            }
        });
        let mut act: Option<(u32, &str)> = None;
        egui::ScrollArea::vertical().id_salt("bodies").max_height(ui.available_height() - 90.0).show(ui, |ui| {
            for b in &self.sys.bodies {
                let row = vec2(ui.available_width(), ui.spacing().interact_size.y);
                ui.allocate_ui_with_layout(row, egui::Layout::left_to_right(egui::Align::Center), |ui| {
                    let indent = match b.role {
                        Role::Moon => 22.0,
                        Role::Star => 0.0,
                        _ => 8.0,
                    };
                    ui.add_space(indent);
                    let (r, painter) = ui.allocate_painter(vec2(16.0, 16.0), Sense::hover());
                    painter.circle_filled(r.rect.center(), if b.role == Role::Moon { 4.0 } else { 6.0 }, if b.id == 0 && self.sys.is_brown_dwarf() { star_tint(&self.sys, 0) } else { body_color(&b.preset) });
                    let label = format!("{}  ·  {}", b.name, role_label(&self.sys, b));
                    let sel = self.selected == Some(b.id);
                    let label = egui::RichText::new(label);
                    let w = (ui.available_width() - 56.0).max(40.0);
                    let clicked = ui
                        .scope(|ui| {
                            ui.set_max_width(w);
                            ui.add(egui::Button::selectable(sel, label).truncate()).clicked()
                        })
                        .inner;
                    if clicked {
                        self.selected = if sel { None } else { Some(b.id) };
                    }
                    ui.with_layout(egui::Layout::right_to_left(egui::Align::Center), |ui| {
                        if b.id != 0 && ui.small_button("🗑").on_hover_text("Retirer (et ses lunes)").clicked() {
                            act = Some((b.id, "x"));
                        }
                        if ui.small_button("🎲").on_hover_text("Tirer un autre corps sur cette orbite").clicked() {
                            act = Some((b.id, "r"));
                        }
                    });
                });
            }
        });
        if let Some((id, what)) = act {
            self.do_action(id, what, fresh);
        }

        ui.separator();
        ui.horizontal(|ui| {
            if ui.button("💾 Enregistrer").on_hover_text(format!("Écrit le système en JSON dans {}", self.dir.display())).clicked() {
                self.status = self.save();
            }
            let mut chosen: Option<PathBuf> = None;
            egui::ComboBox::from_id_salt("saved_systems").selected_text("Ouvrir…").width(110.0).show_ui(ui, |ui| {
                for p in &self.saved {
                    let n = p.file_stem().map(|s| s.to_string_lossy().into_owned()).unwrap_or_default();
                    if ui.selectable_label(false, n).clicked() {
                        chosen = Some(p.clone());
                    }
                }
            });
            if let Some(p) = chosen {
                match std::fs::read_to_string(&p).map_err(anyhow::Error::from).and_then(|s| StarSystem::from_json(&s)) {
                    Ok(s) => {
                        self.replace(s, format!("Ouvert : {}", p.display()), held);
                    }
                    Err(e) => self.status = format!("Erreur : {e}"),
                }
            }
        });
        if self.thumbs.busy() {
            ui.small(format!("Rendu des corps… {} restants", self.thumbs.remaining()));
        }
        if !self.status.is_empty() {
            ui.small(&self.status);
        }
    }

    fn do_action(&mut self, id: u32, what: &str, fresh: u32) {
        let name = self.sys.body(id).map(|b| b.name.clone()).unwrap_or_default();
        let res = match what {
            "x" => self.sys.remove(id).map(|_| format!("{name} retiré")),
            "r" => self.sys.regenerate(id, fresh).map(|_| format!("{name} tiré à nouveau")),
            "m" => match self.sys.add_moon(id, fresh) {
                Some(m) => {
                    self.selected = Some(m);
                    Ok(format!("Nouvelle lune de {name}"))
                }
                None => Err(anyhow::anyhow!("plus de place stable pour une lune autour de {name}")),
            },
            _ => return,
        };
        self.status = match res {
            Ok(s) => s,
            Err(e) => format!("{e}"),
        };
        self.changed();
    }

    fn save(&mut self) -> String {
        let stem: String = format!("{}-{:08x}", self.sys.name, self.sys.seed).to_lowercase().chars().map(|c| if c.is_alphanumeric() { c } else { '-' }).collect();
        let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0);
        let path = self.dir.join(format!("{stem}-{stamp}.json"));
        let out = match std::fs::create_dir_all(&self.dir).and_then(|_| std::fs::write(&path, self.sys.to_json())) {
            Ok(()) => format!("Enregistré : {}", path.display()),
            Err(e) => format!("Erreur : {e}"),
        };
        self.saved = list_json(&self.dir);
        out
    }

    // ------------------------------------------------------------ right panel

    /// The selected body's sheet: orbit and what it is; the star's when nothing is selected.
    pub fn info(&mut self, ui: &mut egui::Ui, fresh: u32) -> Option<Action> {
        let mut action = None;
        let id = self.selected.unwrap_or(0);
        let Some(b) = self.sys.body(id).cloned() else { return None };
        ui.add_space(6.0);
        ui.heading(&b.name);
        ui.label(role_label(&self.sys, &b));
        ui.horizontal(|ui| {
            ui.monospace(egui::RichText::new(b.code.split('.').next().unwrap_or("")).small());
            if b.edited {
                ui.small("(retouché)");
            }
        });
        ui.horizontal_wrapped(|ui| {
            if ui.button("Éditer").on_hover_text("Va jusqu'à ce corps dans la vue Système, où ses réglages s'ouvrent ; « Appliquer » les garde dans le système").clicked() {
                action = Some(Action::Edit(b.id));
            }
            if ui.button("🎲 Autre").on_hover_text("Tire un autre corps sur cette orbite").clicked() {
                self.do_action(b.id, "r", fresh);
            }
            if matches!(b.role, Role::Planet | Role::Dwarf) && ui.button("🌙 + lune").on_hover_text("Ajoute une lune sur une orbite stable").clicked() {
                self.do_action(b.id, "m", fresh);
            }
            if b.id != 0 && ui.button("🗑 Retirer").clicked() {
                self.do_action(b.id, "x", fresh);
            }
        });
        if b.id != 0 {
            ui.separator();
            self.customize(ui, &b);
        }
        let Some(b) = self.sys.body(id).cloned() else { return action };
        ui.separator();
        let i = &b.info;
        egui::Grid::new("orbit").num_columns(2).spacing([12.0, 3.0]).show(ui, |ui| {
            let mut row = |k: &str, v: String| {
                ui.label(k);
                ui.label(v);
                ui.end_row();
            };
            if b.role == Role::Star {
                let whole = &self.sys.star;
                let st = self.sys.star_info(b.id).unwrap_or(whole);
                if b.id != 0 {
                    row("Distance", format!("{} UA · {}", num(b.orbit.a, 3), km_text(b.orbit.a * AU_KM)));
                    row("Au plus près – au plus loin", format!("{} – {} UA", num(b.orbit.periapsis(), 2), num(b.orbit.apoapsis(), 2)));
                    row("Période orbitale", days_text(i.period_days));
                }
                row("Type spectral", st.spectral.clone());
                row("Luminosité", format!("{} Soleil", num(st.luminosity, if st.luminosity < 0.001 { 6 } else { 3 })));
                row("Masse", format!("{} M☉", num(st.mass_sun, 2)));
                row("Âge", format!("{} milliards d'années", num(self.sys.age_gyr, 1)));
                row("Durée de vie", if st.lifetime_gyr.is_finite() { format!("{} milliards d'années", num(st.lifetime_gyr, 1)) } else { "sans fin : elle refroidit".into() });
                row("Métallicité", format!("[Fe/H] {:+.2}", self.sys.metallicity));
                // The zones are those of the light at the centre, the pair's together.
                let st = whole;
                let fine = if st.hz_outer < 0.05 { 4 } else { 2 };
                row("Zone habitable", format!("{} – {} UA", num(st.hz_inner, fine), num(st.hz_outer, fine)));
                row("  optimiste", format!("{} – {} UA", num(st.hz_optimistic.0, fine), num(st.hz_optimistic.1, fine)));
                row("Ligne des glaces", format!("{} UA", num(st.frost_line, fine)));
            } else {
                let moon = b.role == Role::Moon;
                if moon {
                    row("Distance", format!("{} km", num(b.orbit.a * AU_KM, 0)));
                } else {
                    row("Demi-grand axe", format!("{} UA · {}", num(b.orbit.a, 3), km_text(b.orbit.a * AU_KM)));
                    if b.orbit.e > 0.05 {
                        row("Périhélie – aphélie", format!("{} – {} UA", num(b.orbit.periapsis(), 2), num(b.orbit.apoapsis(), 2)));
                    }
                }
                row("Excentricité", num(b.orbit.e, 3));
                row("Inclinaison", format!("{} °", num(b.orbit.i, 1)));
                row("Période orbitale", days_text(i.period_days));
                row("Lumière reçue", format!("{} × la Terre", num(i.insolation, if i.insolation < 0.1 { 4 } else { 2 })));
                row("Température d'équilibre", format!("{} K ({} °C)", num(i.t_eq, 0), num(i.t_eq - 273.15, 0)));
                row("Zone", i.zone.name().to_string());
                row("Inclinaison de l'axe", format!("{} °", num(b.preset.rotation.tilt as f64, 1)));
                row("Jour", day_text(&self.sys, &b));
                if let Some(t) = tides_text(&self.sys, &b) {
                    row("Marées", t);
                }
                if !moon && i.hill_au > 0.0 {
                    row("Sphère de Hill", km_text(i.hill_au * AU_KM));
                }
            }
        });
        ui.separator();
        crate::info::panel(ui, &b.preset, None);
        action
    }

    /// Name and orbit of a body, changed in place: sliders show the change at once and
    /// write it in the code when let go.
    fn customize(&mut self, ui: &mut egui::Ui, b: &Body) {
        if self.name_edit.0 != b.id {
            self.name_edit = (b.id, b.name.clone());
        }
        let moon = b.role == Role::Moon;
        let mut released = false;
        let mut held = false;
        let (mut a, mut e, mut inc) = (b.orbit.a, b.orbit.e, b.orbit.i);
        egui::Grid::new("customize").num_columns(2).spacing([10.0, 4.0]).show(ui, |ui| {
            ui.label("Nom");
            let r = ui.add(egui::TextEdit::singleline(&mut self.name_edit.1).desired_width(ui.available_width().min(220.0)));
            if r.lost_focus() && self.name_edit.1.trim() != b.name {
                match self.sys.rename(b.id, &self.name_edit.1) {
                    Ok(()) => {
                        self.status = format!("{} renommé en {}", b.name, self.name_edit.1.trim());
                        self.changed();
                    }
                    Err(e) => {
                        self.status = format!("{e}");
                        self.name_edit.1 = b.name.clone();
                    }
                }
            }
            ui.end_row();

            let mut slider = |r: egui::Response| {
                released |= r.drag_stopped();
                held |= r.dragged();
            };
            if moon {
                let host = b.parent.and_then(|h| self.sys.body(h)).cloned();
                if let Some(h) = host {
                    let (lo, hi) = self.sys.moon_limits(&h);
                    let (lo, hi) = (lo * AU_KM, (hi * AU_KM).max(lo * AU_KM * 1.5).max(b.orbit.a * AU_KM));
                    let mut km = a * AU_KM;
                    ui.label("Distance");
                    let r = ui.add(egui::Slider::new(&mut km, lo..=hi).logarithmic(true).custom_formatter(|v, _| format!("{} km", num(v, 0))).custom_parser(parse_typed))
                        .on_hover_text("Distance à sa planète, de sa limite de Roche au tiers de sa sphère de Hill");
                    slider(r);
                    a = km / AU_KM;
                    ui.end_row();
                }
            } else if b.role == Role::Star {
                let radius = |id: u32| self.sys.star_info(id).map_or(0.0, |s| s.radius_sun) * planetgen_core::SUN_RADIUS_KM / AU_KM;
                let lo = (radius(b.id) + radius(b.parent.unwrap_or(0))) * 3.0;
                let range = lo.min(a)..=(a * 2.0).max(if b.parent.is_some() { 20.0 } else { 20_000.0 });
                ui.label("Distance");
                let r = ui
                    .add(egui::Slider::new(&mut a, range).logarithmic(true).custom_formatter(|v, _| format!("{} UA", num(v, if v < 1.0 { 3 } else { 2 }))).custom_parser(parse_typed))
                    .on_hover_text("Distance moyenne entre les deux étoiles");
                slider(r);
                ui.end_row();
            } else {
                let st = &self.sys.star;
                let lo = (st.radius_sun * planetgen_core::SUN_RADIUS_KM / AU_KM * 4.0).max(0.005);
                let hi = (st.hz_outer * 60.0).max(a * 2.0);
                ui.label("Distance");
                let r = ui
                    .add(egui::Slider::new(&mut a, lo..=hi).logarithmic(true).custom_formatter(|v, _| format!("{} UA", num(v, if v < 1.0 { 3 } else { 2 }))).custom_parser(parse_typed))
                    .on_hover_text("Distance à l'étoile ; on peut aussi glisser le monde sur l'axe des distances");
                slider(r);
                ui.end_row();
            }
            ui.label("Excentricité");
            let r = ui.add(egui::Slider::new(&mut e, 0.0..=0.9).custom_formatter(|v, _| format!("{v:.3}"))).on_hover_text("0 : cercle ; vers 1 : longue ellipse");
            slider(r);
            ui.end_row();
            ui.label("Inclinaison");
            let r = ui.add(egui::Slider::new(&mut inc, 0.0..=180.0).custom_formatter(|v, _| format!("{v:.1} °"))).on_hover_text("Inclinaison de l'orbite ; au-delà de 90 °, elle tourne à rebours");
            slider(r);
            ui.end_row();
        });
        // Sliders may report a change without one (rounding): only real moves count.
        let moved = |x: f64, y: f64| (x - y).abs() > 1e-7 * x.abs().max(y.abs()).max(1e-3);
        if moved(a, b.orbit.a) || moved(e, b.orbit.e) || moved(inc, b.orbit.i) {
            self.preview_orbit(b.id, a, e, inc);
        }
        if released || (!held && self.drag.is_none()) {
            self.commit_orbit(b.id);
        }
        if let Some(b) = self.sys.body(b.id) {
            if let Some(w) = self.crowding(b) {
                ui.colored_label(Color32::from_rgb(230, 150, 90), format!("⚠ {w}"));
            }
        }
    }

    // ------------------------------------------------------------ centre

    /// The plate or the system in motion. `ppp`: physical pixels per point.
    pub fn central(&mut self, ui: &mut egui::Ui) -> Option<Action> {
        match self.mode {
            SysMode::Relative => self.relative(ui),
            SysMode::Full => self.full(ui),
        }
    }

    fn hit(hits: &[(Pos2, f32, u32)], p: Option<Pos2>) -> Option<u32> {
        let p = p?;
        hits.iter().rev().find(|(c, r, _)| c.distance(p) <= r.max(6.0) + 2.0).map(|h| h.2)
    }

    fn tooltip(&self, resp: &egui::Response, id: u32) {
        let Some(b) = self.sys.body(id).filter(|_| !self.bare) else { return };
        let sys = &self.sys;
        resp.clone().on_hover_ui_at_pointer(|ui| {
            ui.label(egui::RichText::new(&b.name).strong());
            ui.label(role_label(sys, b));
            ui.label(planetgen_core::facts(&b.preset).category);
            if b.role != Role::Star {
                let d = if b.role == Role::Moon { format!("{} km de sa planète", num(b.orbit.a * AU_KM, 0)) } else { km_text(b.orbit.a * AU_KM) };
                ui.label(d);
                ui.label(format!("Ø {} · {} K", diameter_text(b.info.radius_km), num(b.info.t_eq, 0)));
            }
            ui.small(match self.mode {
                SysMode::Relative => "clic : fiche · double-clic : y aller en 3D",
                SysMode::Full => "clic : fiche · double-clic : suivre · triple-clic : y aller en 3D",
            });
            if matches!(b.role, Role::Planet | Role::Dwarf) {
                ui.small("sur l'axe des distances : glisser pour le déplacer");
            }
        });
    }

    // ------------------------------------------------------------ the relative plate

    fn relative(&mut self, ui: &mut egui::Ui) -> Option<Action> {
        let ppp = ui.ctx().pixels_per_point();
        let ctx = ui.ctx().clone();
        let mut action = None;
        let (resp, painter) = ui.allocate_painter(ui.available_size(), Sense::click_and_drag());
        let rect = resp.rect;
        // The page: the band in front takes all of it but a strip of folder tabs at the bottom.
        let content = Rect::from_min_max(rect.min, pos2(rect.right(), rect.bottom() - if self.bare { 0.0 } else { TAB_H }));
        let tabs = self.tab_rects(&painter, rect, content);

        // Tabs: a click, or 1 2 3 when nothing is being typed.
        let mut hovered_tab = None;
        for (k, r) in tabs.iter().enumerate().take(if self.bare { 0 } else { 3 }) {
            let tr = ui.interact(r.expand2(vec2(0.0, 2.0)), ui.scope_id().with(("folder-tab", k)), Sense::click());
            if tr.hovered() {
                hovered_tab = Some(k);
                ctx.set_cursor_icon(egui::CursorIcon::PointingHand);
            }
            if tr.clicked() {
                self.open_tab(k);
            }
        }
        if ctx.memory(|m| m.focused().is_none()) {
            for (k, key) in [egui::Key::Num1, egui::Key::Num2, egui::Key::Num3].into_iter().enumerate() {
                if ui.input(|i| i.key_pressed(key)) {
                    self.open_tab(k);
                }
            }
        }
        if self.tab_p < 1.0 && !self.tab_hold {
            self.tab_p = (self.tab_p + ui.input(|i| i.stable_dt).min(1.0 / 30.0) / TAB_SWAP_S).min(1.0);
            ctx.request_repaint();
        }
        let k = self.tab;
        let swapping = self.tab_p < 1.0;

        // Zoom with the wheel around the pointer, pan by dragging, in the band in front.
        let pointer = resp.hover_pos();
        let on_plate = !swapping && pointer.is_some_and(|p| content.contains(p));
        if let (true, Some(p)) = (on_plate, pointer) {
            let scroll = ui.input(|i| i.smooth_scroll_delta.y);
            if scroll != 0.0 {
                let z = self.band_zoom[k];
                let nz = (z * (scroll * 0.003).exp()).clamp(1.0, BAND_MAX_ZOOM[k]);
                let o = content.min;
                let scene = o + (p - o - self.band_off[k]) / z;
                self.band_off[k] = p - o - (scene - o) * nz;
                if k == 1 {
                    self.band_off[k].y = 0.0;
                }
                self.band_zoom[k] = nz;
            }
        }
        // A world grabbed on the distance axis moves along it; the axis holds still meanwhile.
        if resp.drag_started() && k == 1 && !swapping {
            let press = ui.input(|i| i.pointer.press_origin());
            let grabbed = Self::hit(&self.dist_hits, press).and_then(|id| self.sys.body(id)).filter(|b| matches!(b.role, Role::Planet | Role::Dwarf));
            if let Some(b) = grabbed {
                self.drag = Some(AxisDrag { id: b.id, axis: self.dist_axis, from: b.orbit.a });
                self.selected = Some(b.id);
            }
        }
        if let Some(d) = &self.drag {
            let (id, (lo, hi), from) = (d.id, d.axis, d.from);
            if ui.input(|i| i.key_pressed(egui::Key::Escape)) {
                if let Some(o) = self.sys.body(id).map(|b| b.orbit) {
                    self.preview_orbit(id, from, o.e, o.i);
                }
                self.orbit_dirty = None;
                self.drag = None;
                self.status = "Déplacement annulé".into();
            } else if resp.drag_stopped() || !ui.input(|i| i.pointer.any_down()) {
                self.drag = None;
                if self.sys.body(id).is_some_and(|b| (b.orbit.a / from - 1.0).abs() > 1e-4) {
                    self.commit_orbit(id);
                } else {
                    self.orbit_dirty = None;
                }
            } else if let (Some(p), Some(o)) = (resp.interact_pointer_pos(), self.sys.body(id).map(|b| b.orbit)) {
                let (x0, x1) = (content.left() + 120.0, content.right() - 28.0);
                let base = x0 + (p.x - x0 - self.band_off[1].x) / self.band_zoom[1];
                let lg = lo + ((base - x0) / (x1 - x0)) as f64 * (hi - lo);
                let st = &self.sys.star;
                let a_min = (st.radius_sun * planetgen_core::SUN_RADIUS_KM / AU_KM * 4.0).max(0.005);
                let a = (10f64.powf(lg.clamp(lo, hi)) / AU_KM).max(a_min);
                if (a / o.a - 1.0).abs() > 1e-6 {
                    self.preview_orbit(id, a, o.e, o.i);
                }
                ctx.set_cursor_icon(egui::CursorIcon::Grabbing);
            }
        }
        if resp.dragged() && self.drag.is_none() && !swapping && resp.interact_pointer_pos().is_some_and(|p| content.contains(p - resp.drag_delta())) {
            self.band_off[k] += resp.drag_delta();
            if k == 1 {
                self.band_off[k].y = 0.0;
            }
        }
        for b in 0..3 {
            if self.band_off[b].x.is_nan() {
                self.band_off[b] = content.size() * (1.0 - self.band_zoom[b]) / 2.0;
            }
            // Keep the band covered: no panning past its edges.
            let lim = content.size() * (1.0 - self.band_zoom[b]);
            self.band_off[b] = vec2(self.band_off[b].x.clamp(lim.x, 0.0), self.band_off[b].y.clamp(lim.y, 0.0));
        }

        // The folders. During a swap the one that was in front sinks back and dims, and the
        // new one rises out of its tab, opening to the whole width as it comes.
        painter.rect_filled(rect, 0.0, STRIP);
        let p = self.tab_p;
        let mut hits = Vec::new();
        let front_clip;
        if swapping {
            let e = ease_in_out(p);
            let old = content.translate(vec2(0.0, 40.0 * e));
            let mut ignored = Vec::new();
            self.paint_band(&painter, self.tab_from, old, old.intersect(content), ppp, &mut ignored);
            painter.rect_filled(content, 0.0, alpha(Color32::BLACK, 0.7 * e));
            let rise = ease_out(p);
            let open = ease_out((p * 1.6).min(1.0));
            let t = tabs[k];
            let top = lerp(content.bottom(), content.top(), rise);
            front_clip = Rect::from_min_max(pos2(lerp(t.left(), content.left(), open), top), pos2(lerp(t.right(), content.right(), open), content.bottom()));
            let panel = content.translate(vec2(0.0, top - content.top()));
            // A soft shadow over what it covers.
            let sh = 46.0;
            let mut mesh = egui::Mesh::default();
            let (l, r) = (front_clip.left(), front_clip.right());
            mesh.colored_vertex(pos2(l, top - sh), alpha(Color32::BLACK, 0.0));
            mesh.colored_vertex(pos2(r, top - sh), alpha(Color32::BLACK, 0.0));
            mesh.colored_vertex(pos2(l, top), alpha(Color32::BLACK, 0.55));
            mesh.colored_vertex(pos2(r, top), alpha(Color32::BLACK, 0.55));
            mesh.add_triangle(0, 1, 2);
            mesh.add_triangle(1, 3, 2);
            painter.with_clip_rect(content).add(Shape::mesh(mesh));
            let mut panel_hits = Vec::new();
            let axis = self.paint_band(&painter, k, panel, front_clip, ppp, &mut panel_hits);
            if let Some(a) = axis {
                self.dist_axis = a;
            }
            // Its edge, lit as it comes up.
            let glow = alpha(GOLD, 0.75 * (1.0 - p).powf(0.5));
            painter.line_segment([front_clip.left_top(), front_clip.right_top()], Stroke::new(1.5, glow));
            for x in [front_clip.left(), front_clip.right()] {
                painter.line_segment([pos2(x, front_clip.top()), pos2(x, front_clip.bottom())], Stroke::new(1.0, alpha(GOLD, 0.3 * (1.0 - p))));
            }
            self.dist_hits.clear();
        } else {
            front_clip = content;
            let axis = self.paint_band(&painter, k, content, content, ppp, &mut hits);
            if let Some(a) = axis {
                self.dist_axis = a;
                self.dist_hits = hits.clone();
            } else {
                self.dist_hits.clear();
            }
            hits.retain(|(c, _, _)| content.contains(*c));
        }
        if !self.bare {
            self.paint_tabs(&painter, rect, content, &tabs, hovered_tab, front_clip);
        }

        // Highlights on top of everything.
        let top_painter = painter.with_clip_rect(content.intersect(painter.clip_rect()));
        if let Some(sel) = self.selected.filter(|_| !self.bare) {
            for (c, r, id) in &hits {
                if *id == sel {
                    top_painter.circle_stroke(*c, r + 3.0, Stroke::new(1.2, alpha(GOLD, 0.8)));
                }
            }
        }
        let hovered = if self.drag.is_some() || hovered_tab.is_some() { None } else { Self::hit(&hits, pointer) };
        if let Some(id) = hovered {
            for (c, r, hid) in &hits {
                if *hid == id && !self.bare {
                    top_painter.circle_stroke(*c, r + 2.0, Stroke::new(1.0, alpha(INK, 0.5)));
                }
            }
            self.tooltip(&resp, id);
            let on_axis = Self::hit(&self.dist_hits, pointer).is_some_and(|h| h == id && id != 0);
            ctx.set_cursor_icon(if on_axis { egui::CursorIcon::Grab } else { egui::CursorIcon::PointingHand });
        }
        if let Some(d) = &self.drag {
            if let (Some(b), Some((c, r, _))) = (self.sys.body(d.id), self.dist_hits.iter().find(|h| h.2 == d.id)) {
                self.drag_card(&top_painter, content, *c, *r, b);
            }
        }
        if resp.double_clicked() {
            match (hovered, on_plate) {
                (Some(id), _) => action = Some(Action::Edit(id)),
                (None, true) => {
                    self.band_zoom[k] = 1.0;
                    self.band_off[k] = Vec2::ZERO;
                }
                _ => {}
            }
        } else if resp.clicked() && on_plate {
            self.selected = hovered;
        }
        action
    }

    /// One band of the plate drawn in `rect`, seen through `clip`, with its title. Returns the
    /// distance axis when it is the distance band.
    fn paint_band(&self, painter: &Painter, k: usize, rect: Rect, clip: Rect, ppp: f32, hits: &mut Vec<(Pos2, f32, u32)>) -> Option<(f64, f64)> {
        let clip = clip.intersect(painter.clip_rect());
        if clip.width() <= 0.0 || clip.height() <= 0.0 {
            return None;
        }
        let painter = painter.with_clip_rect(clip);
        self.paint_background(&painter, rect);
        let zm = Zm { o: rect.min, z: self.band_zoom[k], off: self.band_off[k] };
        let mut axis = None;
        match k {
            0 => self.sizes_section(&painter, rect, ppp, zm, hits),
            1 => {
                let held = self.drag.as_ref().map(|d| d.axis);
                axis = Some(self.distance_section(&painter, rect, ppp, self.band_zoom[1], self.band_off[1].x, held, hits));
            }
            _ => self.worlds_section(&painter, rect, ppp, zm, hits),
        }
        hits.retain(|(c, _, _)| clip.contains(*c));
        let (title, sub) = TABS[k];
        let end = self.section_title(&painter, rect, title, sub);
        if self.band_zoom[k] > 1.01 {
            painter.text(pos2(end + 16.0, rect.top() + 13.0), Align2::LEFT_TOP, format!("×{}", num(self.band_zoom[k] as f64, 1)), sans(12.0), GOLD);
        }
        axis
    }

    /// Where the folder tabs sit, along the bottom.
    fn tab_rects(&self, painter: &Painter, rect: Rect, content: Rect) -> [Rect; 3] {
        let mut x = rect.left() + 22.0;
        // Narrow pages share the width out evenly.
        let share = (rect.width() - 44.0 - 16.0) / 3.0;
        std::array::from_fn(|k| {
            let w = (painter.layout_no_wrap(TABS[k].0.to_string(), serif_bold(16.0), INK).size().x + 66.0).min(share);
            let r = Rect::from_min_max(pos2(x, content.bottom()), pos2(x + w, rect.bottom() - 7.0));
            x += w + 8.0;
            r
        })
    }

    /// The tabs: the one in front hangs from its folder, the others wait behind; a gold
    /// marker slides from the old to the new during a swap.
    fn paint_tabs(&self, painter: &Painter, rect: Rect, content: Rect, tabs: &[Rect; 3], hovered: Option<usize>, front: Rect) {
        let ctx = painter.ctx();
        let p = self.tab_p;
        let corner = egui::CornerRadius { nw: 0, ne: 0, sw: 10, se: 10 };
        // The folder's lower edge, open where the tab in front hangs.
        let edge = Stroke::new(1.0, alpha(GOLD, 0.28));
        let front_tab = tabs[self.tab];
        let gap = if p < 1.0 { (front.left().max(front_tab.left()), front.right().min(front_tab.right())) } else { (front_tab.left(), front_tab.right()) };
        painter.line_segment([pos2(rect.left(), content.bottom()), pos2(gap.0, content.bottom())], edge);
        painter.line_segment([pos2(gap.1, content.bottom()), pos2(rect.right(), content.bottom())], edge);
        for (k, r) in tabs.iter().enumerate() {
            let on = k == self.tab;
            // Front-ness fades in for the new tab and out for the old one.
            let f = if on { ease_out(p) } else if k == self.tab_from && p < 1.0 { 1.0 - ease_out(p) } else { 0.0 };
            let h = ctx.animate_bool_with_time(egui::Id::unique(("folder-tab-hover", k)), hovered == Some(k) && !on, 0.15);
            let r = Rect::from_min_max(r.min, pos2(r.right(), r.bottom() + 4.0 * h - 3.0 * (1.0 - f) * (1.0 - h)));
            let idle = Color32::from_rgb(14, 18, 29);
            let lit = Color32::from_rgb(24, 29, 44);
            let fill = lerp_color(lerp_color(idle, lit, h), BG, f);
            painter.rect_filled(r, corner, fill);
            painter.rect_stroke(r, corner, Stroke::new(1.0, alpha(GOLD, 0.18 + 0.4 * f + 0.15 * h)), egui::StrokeKind::Inside);
            // Hide the stroke's top where the tab meets its folder.
            if f > 0.01 {
                painter.line_segment([pos2(r.left() + 1.0, r.top()), pos2(r.right() - 1.0, r.top())], Stroke::new(2.0, alpha(BG, f)));
            }
            let text = lerp_color(lerp_color(GREY, INK, h), GOLD, f);
            let badge = pos2(r.left() + 22.0, r.center().y);
            painter.circle_stroke(badge, 10.0, Stroke::new(1.0, alpha(text, 0.6)));
            painter.text(badge, Align2::CENTER_CENTER, format!("{}", k + 1), sans(11.0), text);
            let tw = painter.layout_no_wrap(TABS[k].0.to_string(), serif_bold(16.0), text).size().x;
            let size = (16.0 * (r.width() - 58.0) / tw).clamp(10.0, 16.0);
            painter.with_clip_rect(r.shrink(2.0)).text(pos2(r.left() + 42.0, r.center().y), Align2::LEFT_CENTER, TABS[k].0, serif_bold(size), text);
        }
        // The marker, gliding under the tabs.
        let (a, b) = (tabs[self.tab_from], tabs[self.tab]);
        let e = ease_in_out(p);
        let m = Rect::from_min_max(pos2(lerp(a.left(), b.left(), e) + 16.0, rect.bottom() - 9.0), pos2(lerp(a.right(), b.right(), e) - 16.0, rect.bottom() - 7.0));
        painter.rect_filled(m, 1.0, alpha(GOLD, 0.85));

        // On the right: what the plate shows and how to handle it, as room allows.
        let n = self.sys.planets().count();
        let hint = if self.tab == 1 {
            "glisser un monde sur l'axe : le déplacer · molette : zoomer · glisser : se déplacer · double-clic dans le vide : revenir"
        } else {
            "molette : zoomer · glisser : se déplacer · double-clic dans le vide : revenir · 1 2 3 : changer d'onglet"
        };
        let cy = (content.bottom() + rect.bottom()) / 2.0;
        let room = rect.right() - 24.0 - tabs[2].right() - 30.0;
        let title = match self.sys.star_bodies().count() {
            1 => format!("L'étoile {} et ses {} mondes", self.sys.name, n),
            s => format!("{}, ses {s} étoiles et ses {n} mondes", self.sys.name),
        };
        let short = if self.tab == 1 { "glisser un monde : le déplacer · molette : zoom · double-clic : revenir" } else { "molette : zoom · glisser : se déplacer · double-clic : revenir" };
        let lines: [&[(&str, FontId, Color32)]; 4] = [
            &[(hint, sans(11.0), DIM), (&title, serif_italic(14.0), GREY)],
            &[(hint, sans(11.0), DIM)],
            &[(short, sans(11.0), DIM)],
            &[(&title, serif_italic(14.0), GREY)],
        ];
        for line in lines {
            let gs: Vec<_> = line.iter().map(|(t, f, c)| painter.layout_no_wrap(t.to_string(), f.clone(), *c)).collect();
            let w = gs.iter().map(|g| g.size().x).sum::<f32>() + 28.0 * (gs.len() - 1) as f32;
            if w <= room {
                let mut x = rect.right() - 24.0 - w;
                for (g, (_, _, c)) in gs.into_iter().zip(line) {
                    let gw = g.size().x;
                    painter.galley(pos2(x, cy - g.size().y / 2.0), g, *c);
                    x += gw + 28.0;
                }
                break;
            }
        }
    }

    /// A band's title, on a dark backing so it reads over zoomed pictures. Returns where it ends.
    fn section_title(&self, painter: &Painter, rect: Rect, title: &str, sub: Option<&str>) -> f32 {
        let at = rect.left_top() + vec2(28.0, 10.0);
        let tg = painter.layout_no_wrap(title.to_string(), serif_bold(19.0), GOLD);
        let sg = sub.map(|s| painter.layout_no_wrap(s.to_string(), serif_italic(14.0), GREY));
        let w = tg.size().x + sg.as_ref().map_or(0.0, |g| g.size().x + 22.0);
        let back = Rect::from_min_size(at, vec2(w, tg.size().y)).expand2(vec2(10.0, 4.0));
        painter.rect_filled(back, 6.0, alpha(BG, 0.72));
        let r = Rect::from_min_size(at, tg.size());
        painter.galley(at, tg, GOLD);
        if let Some(g) = sg {
            let p = pos2(r.right() + 22.0, r.center().y + 1.0 - g.size().y / 2.0);
            painter.galley(p, g, GREY);
        }
        back.right()
    }

    /// Sizes to scale: the star's limb on the left, then every world and its moons.
    fn sizes_section(&self, painter: &Painter, rect: Rect, ppp: f32, t: Zm, hits: &mut Vec<(Pos2, f32, u32)>) {
        // Rubble too small to show as more than a dot stays out of this one.
        let worlds: Vec<&Body> = self.sys.planets().filter(|b| b.info.radius_km > 250.0).collect();
        let inner = Rect::from_min_max(pos2(rect.left(), rect.top() + 34.0), rect.max);
        let row_h = 30.0;
        let dmax = (inner.height() - row_h * 2.0 - 120.0).clamp(30.0, 560.0);
        let star = self.sys.star_body();
        let star_w = (painter.layout_no_wrap(star.name.clone(), serif_bold(17.0), INK).size().x + 64.0).max(130.0);
        // The companions stand behind it, each on a strip as wide as its name.
        let others: Vec<(&Body, f32)> = self
            .sys
            .star_bodies()
            .skip(1)
            .map(|b| {
                let w = |t: String, f: FontId| painter.layout_no_wrap(t, f, INK).size().x;
                (b, w(b.name.clone(), serif_bold(14.0)).max(w(diameter_text(b.info.radius_km), sans(10.0))) + 22.0)
            })
            .collect();
        let main_w = star_w;
        let star_w = star_w + others.iter().map(|o| o.1).sum::<f32>();
        let gap = 12.0;
        let moon_w = 17.0;
        let min_w = 22.0;
        let moons: Vec<Vec<&Body>> = worlds.iter().map(|b| self.sys.moons_of(b.id).collect()).collect();
        let extra: Vec<f32> = moons.iter().map(|m| if m.is_empty() { 0.0 } else { 6.0 + m.len() as f32 * moon_w }).collect();
        let d_km: Vec<f64> = worlds.iter().map(|b| b.info.radius_km * 2.0).collect();
        // Rings widen a world's place on the plate.
        let ring: Vec<f64> = worlds.iter().map(|b| if b.preset.rings.enabled { (b.preset.rings.outer as f64 * 0.97).max(1.0) } else { 1.0 }).collect();
        let dmax_km = d_km.iter().cloned().fold(1.0, f64::max);
        let avail = inner.width() - star_w - 24.0;
        let width_at = |s: f64| -> f32 {
            (0..worlds.len()).map(|i| ((d_km[i] * ring[i] * s) as f32).max(min_w) + extra[i]).sum::<f32>() + gap * worlds.len().saturating_sub(1) as f32
        };
        let mut s = dmax as f64 / dmax_km;
        if width_at(s) > avail {
            let (mut lo, mut hi) = (0.0, s);
            for _ in 0..40 {
                let mid = (lo + hi) / 2.0;
                if width_at(mid) > avail { hi = mid } else { lo = mid }
            }
            s = lo;
        }
        let squeeze = (avail / width_at(s).max(1.0)).min(1.0);
        // The row of worlds, centred in the page: moon names above, two rows of names below.
        let disc = (dmax_km * s) as f32;
        let cy = (inner.center().y - 25.0).max(inner.top() + 10.0 + disc / 2.0);
        // Spread the worlds over the width when they need less.
        let spare = ((avail - width_at(s)) / worlds.len().max(1) as f32).clamp(0.0, 60.0);

        // The star: a limb-darkened arc, true to scale (most of it off the plate).
        let rs = (star.info.radius_km * s) as f32;
        let limb_x = rect.left() + main_w - 30.0;
        let center = pos2(limb_x - rs, cy);
        let clip = painter.with_clip_rect(rect.intersect(painter.clip_rect()));
        let ly = cy + disc.max(22.0) / 2.0 + 12.0;
        let mut edge = rect.left() + star_w - 30.0;
        for (b, w) in others.iter().rev() {
            let rb = (b.info.radius_km * s) as f32;
            let c = pos2(edge - rb, cy);
            paint_star_disc(&clip, t.p(c), rb * t.z, star_tint(&self.sys, b.id), rect.top(), rect.bottom());
            if t.z < 1.05 {
                let at = pos2(edge - w + 11.0, ly);
                let inside = |p: Pos2| p.distance(c) < rb;
                let dark = inside(at + vec2(w - 22.0, 32.0)) && inside(at);
                // On the limb itself, the name would be half on the disc: it goes past its foot.
                let at = if dark { at } else { pos2(at.x, at.y.max(cy + rb.min(rect.height()) + 8.0).min(rect.bottom() - 40.0)) };
                let (c1, c2) = if dark { (Color32::from_rgb(70, 52, 30), Color32::from_rgb(95, 78, 55)) } else { (INK, GREY) };
                clip.text(at, Align2::LEFT_TOP, &b.name, serif_bold(14.0), c1);
                clip.text(at + vec2(0.0, 18.0), Align2::LEFT_TOP, diameter_text(b.info.radius_km), sans(10.0), c2);
                hits.push((pos2(edge - (w * 0.5).min(rb.max(8.0)), cy), (w * 0.4).min(rb.max(8.0)), b.id));
            }
            edge -= w;
        }
        paint_star_disc(&clip, t.p(center), rs * t.z, star_tint(&self.sys, star.id), rect.top(), rect.bottom());
        let dark = rs > 70.0;
        let (c1, c2) = if dark { (Color32::from_rgb(70, 52, 30), Color32::from_rgb(95, 78, 55)) } else { (INK, GREY) };
        // Zoomed in, the worlds move over its corner: its name goes.
        if t.z < 1.05 {
            clip.text(pos2(rect.left() + 12.0, ly), Align2::LEFT_TOP, &star.name, serif_bold(17.0), c1);
            clip.text(pos2(rect.left() + 12.0, ly + 20.0), Align2::LEFT_TOP, diameter_text(star.info.radius_km), sans(11.0), c2);
            hits.push((pos2(limb_x - 30.0, cy), 30.0, star.id));
        }

        let mut x = inner.left() + star_w;
        let mut rows_end = [f32::MIN; 3];
        for (i, b) in worlds.iter().enumerate() {
            let body_w = ((d_km[i] * ring[i] * s) as f32).max(min_w * squeeze) + spare;
            let c = t.p(pos2(x + body_w / 2.0, cy));
            let r = ((d_km[i] * s) as f32 / 2.0 * t.z).max(1.0);
            self.paint_body(painter, b, c, r, ppp);
            self.paint_axis(painter, b, c, r);
            hits.push((c, r.max(5.0), b.id));
            // Name and diameter under it, on a lower row when the neighbour's is in the way.
            let name_font = serif_bold(15.0);
            let diam = diameter_text(b.info.radius_km);
            let lw = painter.layout_no_wrap(b.name.clone(), name_font.clone(), INK).size().x.max(painter.layout_no_wrap(diam.clone(), sans(11.0), GREY).size().x) + 10.0;
            let row = (0..3).find(|&k| rows_end[k] < c.x - lw / 2.0).unwrap_or_else(|| (0..3).min_by(|&a, &b| rows_end[a].total_cmp(&rows_end[b])).unwrap_or(2));
            rows_end[row] = c.x + lw / 2.0;
            // Under the worlds, kept on the plate when zoomed in.
            let y0 = t.p(pos2(c.x, ly)).y.min(rect.bottom() - 34.0 - 2.0 * row_h);
            let y = y0 + row as f32 * row_h;
            if row > 0 && y > c.y + r {
                painter.line_segment([pos2(c.x, c.y + r + 3.0), pos2(c.x, y - 2.0)], Stroke::new(0.6, alpha(GREY, 0.35)));
            }
            painter.text(pos2(c.x, y), Align2::CENTER_TOP, &b.name, name_font, INK);
            painter.text(pos2(c.x, y + 18.0), Align2::CENTER_TOP, diam, sans(11.0), GREY);
            // Its moons, to scale, beside it, named above.
            let mut mx = x + body_w + 6.0 * squeeze;
            for (k, m) in moons[i].iter().enumerate() {
                let mc = t.p(pos2(mx + moon_w * squeeze / 2.0, cy));
                let mr = ((m.info.radius_km * 2.0 * s) as f32 / 2.0 * t.z).max(1.0);
                self.paint_body(painter, m, mc, mr, ppp);
                hits.push((mc, mr.max(4.0), m.id));
                let lift = mr + 12.0 + (k % 3) as f32 * 12.0;
                painter.line_segment([pos2(mc.x, mc.y - mr - 2.0), pos2(mc.x, mc.y - lift + 3.0)], Stroke::new(0.6, alpha(GREY, 0.3)));
                painter.text(pos2(mc.x, mc.y - lift), Align2::CENTER_BOTTOM, &m.name, sans(10.0), GREY);
                mx += moon_w * squeeze;
            }
            x += body_w + extra[i] * squeeze + gap * squeeze;
        }
    }

    /// Distance from the star on a log scale: one decade per step, zones and belts as bands.
    /// `zoom` and `off` stretch the axis around a point (the labels keep their size, so
    /// crowded worlds spread apart).
    fn distance_section(&self, painter: &Painter, rect: Rect, ppp: f32, zoom: f32, off: f32, axis: Option<(f64, f64)>, hits: &mut Vec<(Pos2, f32, u32)>) -> (f64, f64) {
        // The far companions have their place on the axis too.
        let mut worlds: Vec<&Body> = self.sys.planets().chain(self.sys.far_stars()).collect();
        worlds.sort_by(|a, b| a.orbit.a.total_cmp(&b.orbit.a));
        let st = &self.sys.star;
        let axis_y = rect.top() + rect.height() * 0.58;
        let (x0, x1) = (rect.left() + 120.0, rect.right() - 28.0);
        let min_km = worlds.iter().map(|b| b.orbit.periapsis() * AU_KM).fold(st.hz_inner * AU_KM, f64::min);
        // The axis ends just past the last world; what lies beyond is named in a corner.
        let max_km = if worlds.is_empty() { st.hz_outer * AU_KM } else { worlds.iter().map(|b| b.orbit.apoapsis() * AU_KM).fold(0.0, f64::max) };
        let (lo, hi) = axis.unwrap_or_else(|| {
            let lo = (min_km * 0.6).log10().floor();
            (lo, (max_km * 1.3).log10().max(lo + 1.0))
        });
        let end_km = 10f64.powf(hi);
        let xf = |km: f64| {
            let base = x0 + ((km.max(1.0).log10() - lo) / (hi - lo)) as f32 * (x1 - x0);
            x0 + (base - x0) * zoom + off
        };
        let star_painter = painter.clone();
        let clipped = painter.with_clip_rect(Rect::from_min_max(pos2(x0 - 14.0, rect.top()), rect.max).intersect(painter.clip_rect()));
        let painter = &clipped;
        let beyond: Vec<String> = self
            .sys
            .belts
            .iter()
            .filter(|b| b.inner * AU_KM > end_km)
            .map(|b| format!("{} (dès {})", b.name, km_text(b.inner * AU_KM)))
            .collect();
        if !beyond.is_empty() {
            star_painter.text(
                pos2(rect.right() - 24.0, rect.top() + 14.0),
                Align2::RIGHT_TOP,
                format!("au-delà : {} →", beyond.join(" · ")),
                serif_italic(13.0),
                GREY,
            );
        }
        let band = Rect::from_min_max(pos2(x0, rect.top() + 58.0), pos2(x1, (axis_y + rect.height() * 0.2).min(rect.bottom() - 44.0)));
        // Labels of the bands, on one or two rows above them.
        let mut band_rows = [f32::MIN; 2];
        let band_label = |text: &str, x: f32, color: Color32, rows: &mut [f32; 2]| {
            let w = painter.layout_no_wrap(text.to_string(), sans(11.0), color).size().x + 8.0;
            let row = (0..2).find(|&k| rows[k] < x - w / 2.0).unwrap_or(1);
            rows[row] = x + w / 2.0;
            let y = band.top() - 4.0 - row as f32 * 14.0;
            painter.text(pos2(x, y), Align2::CENTER_BOTTOM, text, sans(11.0), color);
        };

        // The comet cloud: a soft glow.
        for belt in self.sys.belts.iter().filter(|b| b.kind == BeltKind::Comets && b.inner * AU_KM < end_km) {
            let (a, b) = (xf(belt.inner * AU_KM), xf(belt.outer * AU_KM).min(x1 + (x1 - x0) * 0.25));
            let m = (a + b) / 2.0;
            let col = Color32::from_rgb(120, 110, 190);
            let mut mesh = egui::Mesh::default();
            let stops = [(a, 0.0), (a + (m - a) * 0.5, 0.18), (m, 0.26), (m + (b - m) * 0.5, 0.18), (b, 0.0)];
            for (k, (x, al)) in stops.iter().enumerate() {
                mesh.colored_vertex(pos2(*x, band.top() + 4.0), alpha(col, *al * 0.5));
                mesh.colored_vertex(pos2(*x, band.bottom() + 10.0), alpha(col, *al * 0.5));
                mesh.colored_vertex(pos2(*x, band.center().y), alpha(col, *al));
                if k > 0 {
                    let i = (k * 3) as u32;
                    mesh.add_triangle(i - 3, i - 1, i);
                    mesh.add_triangle(i, i - 1, i + 2);
                    mesh.add_triangle(i - 1, i - 2, i + 2);
                    mesh.add_triangle(i + 2, i - 2, i + 1);
                }
            }
            painter.add(Shape::mesh(mesh));
            let lw = painter.layout_no_wrap(belt.name.clone(), serif_bold(17.0), INK).size().x;
            let m = m.min(x1 + 20.0 - lw / 2.0);
            painter.text(pos2(m, band.top() + 18.0), Align2::CENTER_TOP, &belt.name, serif_bold(17.0), Color32::from_rgb(205, 200, 240));
            painter.text(pos2(m, band.top() + 40.0), Align2::CENTER_TOP, "le nuage de comètes", sans(11.0), GREY);
        }
        // Where the stars leave no orbit stable.
        let (near, far) = self.sys.stable_range();
        for (a, b) in [(x0, xf(near * AU_KM)), (xf(far.min(1e9) * AU_KM), x1 + 28.0)] {
            if (near > 0.0 && a == x0 || far.is_finite() && a != x0) && b > a {
                painter.rect_filled(Rect::from_min_max(pos2(a, band.top()), pos2(b, band.bottom())), 0.0, alpha(Color32::from_rgb(170, 60, 50), 0.16));
                // Named at the foot of the band, clear of the other bands' labels.
                let at = pos2(((a.max(x0) + b.min(x1)) / 2.0).max(x0 + 34.0), band.bottom() + 4.0);
                painter.text(at, Align2::CENTER_TOP, "orbites instables", sans(10.0), Color32::from_rgb(220, 140, 125));
            }
        }
        // Zones and belts.
        let hz = Rect::from_min_max(pos2(xf(st.hz_inner * AU_KM), band.top()), pos2(xf(st.hz_outer * AU_KM), band.bottom()));
        painter.rect_filled(hz, 0.0, alpha(Color32::from_rgb(70, 160, 95), 0.22));
        band_label("Zone habitable", hz.center().x, Color32::from_rgb(150, 210, 160), &mut band_rows);
        for belt in self.sys.belts.iter().filter(|b| b.kind != BeltKind::Comets && b.inner * AU_KM < end_km) {
            let r = Rect::from_min_max(pos2(xf(belt.inner * AU_KM), band.top()), pos2(xf(belt.outer * AU_KM), band.bottom()));
            let col = if belt.kind == BeltKind::Rocky { Color32::from_rgb(130, 100, 75) } else { Color32::from_rgb(95, 115, 150) };
            painter.rect_filled(r, 0.0, alpha(col, 0.3));
            band_label(&belt.name, r.center().x, Color32::from_rgb(205, 190, 170), &mut band_rows);
        }
        // Frost line, light year.
        let fx = xf(st.frost_line * AU_KM);
        painter.extend(Shape::dashed_line(&[pos2(fx, band.top() + 10.0), pos2(fx, rect.bottom() - 30.0)], Stroke::new(1.0, alpha(Color32::from_rgb(140, 190, 240), 0.55)), 4.0, 4.0));
        painter.text(pos2(fx + 3.0, rect.bottom() - 30.0), Align2::LEFT_BOTTOM, "ligne des glaces", sans(9.5), Color32::from_rgb(140, 175, 215));
        if LIGHT_YEAR_KM.log10() < hi {
            let lx = xf(LIGHT_YEAR_KM);
            painter.extend(Shape::dashed_line(&[pos2(lx, band.top() - 6.0), pos2(lx, rect.bottom() - 30.0)], Stroke::new(1.0, alpha(INK, 0.45)), 5.0, 4.0));
            painter.text(pos2(lx, band.top() - 8.0), Align2::CENTER_BOTTOM, "une année-lumière", sans(10.0), GREY);
        }
        // The axis.
        painter.line_segment([pos2(x0 - 30.0, axis_y), pos2(x1 + 10.0, axis_y)], Stroke::new(1.0, alpha(INK, 0.55)));
        for k in (lo as i32)..=(hi.floor() as i32) {
            let x = xf(10f64.powi(k));
            painter.line_segment([pos2(x, axis_y - 6.0), pos2(x, axis_y + 6.0)], Stroke::new(1.2, alpha(INK, 0.8)));
            if (x0 - 40.0..=x1 + 40.0).contains(&x) {
                star_painter.text(pos2(x, rect.bottom() - 26.0), Align2::CENTER_TOP, decade_label(k), sans(11.0), GREY);
            }
            for m in 2..10 {
                if 10f64.powi(k) * m as f64 <= end_km {
                    let xm = xf(10f64.powi(k) * m as f64);
                    painter.line_segment([pos2(xm, axis_y - 2.5), pos2(xm, axis_y + 2.5)], Stroke::new(0.8, alpha(INK, 0.35)));
                }
            }
        }
        // The star at the start of the axis.
        let star = self.sys.star_body();
        let sc = pos2(rect.left() + 62.0, axis_y);
        let sr = 17.0 * (rect.height() / 380.0).clamp(1.0, 1.6);
        for (k, a) in [(2.6, 0.05), (1.9, 0.09), (1.4, 0.16)] {
            star_painter.circle_filled(sc, sr * k, alpha(star_tint(&self.sys, star.id), a));
        }
        // The two of a close pair side by side, sized by their radii.
        let mut names = star.name.clone();
        if let Some(b) = self.sys.partner(star.id) {
            let ratio = ((b.info.radius_km / star.info.radius_km) as f32).clamp(0.35, 1.2);
            let (ra, rb) = (sr * 0.8, sr * 0.8 * ratio);
            let (ca, cb) = (sc - vec2(rb + 2.0, 0.0), sc + vec2(ra + 2.0, 0.0));
            star_painter.circle_filled(ca, ra, star_tint(&self.sys, star.id));
            star_painter.circle_filled(cb, rb, star_tint(&self.sys, b.id));
            hits.push((ca, ra, star.id));
            hits.push((cb, rb, b.id));
            names = format!("{} A et B", star.name);
        } else {
            star_painter.circle_filled(sc, sr, star_tint(&self.sys, star.id));
            hits.push((sc, sr, star.id));
        }
        star_painter.text(pos2(sc.x, axis_y + sr + 9.0), Align2::CENTER_TOP, names, sans(11.0), INK);

        // Eccentric orbits: the range from periapsis to apoapsis along the axis.
        for b in &worlds {
            if b.orbit.e > 0.1 {
                let (a, c) = (xf(b.orbit.periapsis() * AU_KM), xf(b.orbit.apoapsis() * AU_KM));
                painter.line_segment([pos2(a, axis_y), pos2(c, axis_y)], Stroke::new(3.0, Color32::from_rgb(214, 122, 58)));
            }
        }
        // Bodies, with their labels placed in lanes above and below the axis.
        // A tall page gets larger worlds and more room between the lanes of labels.
        let u = (rect.height() / 380.0).clamp(1.0, 1.9);
        let step = 42.0 * u.sqrt();
        let n_up = (((axis_y - 22.0 - (band.top() + 50.0)) / step).floor() as usize + 1).clamp(1, 8);
        let n_down = (((rect.bottom() - 34.0 - axis_y - 22.0) / step).floor() as usize).clamp(1, 7);
        let mut lanes_up: Vec<f32> = vec![f32::MIN; n_up];
        let mut lanes_down: Vec<f32> = vec![f32::MIN; n_down];
        for b in &worlds {
            let x = xf(b.orbit.a * AU_KM);
            let r = if b.preset.gas.enabled { 15.0 } else if b.role == Role::Dwarf { 8.0 } else { 12.0 };
            let r = r * u * zoom.powf(0.3).min(2.0);
            let low = b.orbit.e > 0.3;
            let c = if low { pos2(x, axis_y + 34.0 * u) } else { pos2(x, axis_y) };
            if low {
                painter.line_segment([pos2(x, axis_y), pos2(x, c.y - r)], Stroke::new(0.8, alpha(INK, 0.5)));
            }
            self.paint_body(painter, b, c, r, ppp);
            hits.push((c, r, b.id));
            let dist = if b.orbit.e > 0.1 { km_range(b.orbit.periapsis() * AU_KM, b.orbit.apoapsis() * AU_KM) } else { km_text(b.orbit.a * AU_KM) };
            let partner = self.sys.partner(b.id).filter(|_| b.role == Role::Star);
            let moons: Vec<String> = self.sys.moons_of(b.id).chain(partner).map(|m| m.name.clone()).collect();
            let moon_line = match moons.len() {
                0..=3 => moons.join(", "),
                4 => format!("{}, {}, {} et une autre", moons[0], moons[1], moons[2]),
                n => format!("{}, {}, {} et {} autres", moons[0], moons[1], moons[2], n - 3),
            };
            let w = painter
                .layout_no_wrap(b.name.clone(), serif_bold(15.0), INK)
                .size()
                .x
                .max(painter.layout_no_wrap(dist.clone(), sans(10.5), GREY).size().x)
                .max(painter.layout_no_wrap(moon_line.clone(), sans(10.0), GREY).size().x)
                + 22.0;
            let (l, rr) = (x - w / 2.0, x + w / 2.0);
            // First free lane, alternating above and below; eccentric ones go below.
            let mut placed = None;
            for k in 0..n_up.max(n_down) {
                let order: [bool; 2] = if low { [false, true] } else { [true, false] };
                for up in order {
                    let lanes = if up { &mut lanes_up } else { &mut lanes_down };
                    if k < lanes.len() && lanes[k] < l {
                        lanes[k] = rr;
                        placed = Some((up, k));
                        break;
                    }
                }
                if placed.is_some() {
                    break;
                }
            }
            // No free lane: the least crowded last one.
            let (up, k) = placed.unwrap_or_else(|| {
                let (u, d) = (lanes_up[n_up - 1], lanes_down[n_down - 1]);
                if u <= d { lanes_up[n_up - 1] = rr; (true, n_up - 1) } else { lanes_down[n_down - 1] = rr; (false, n_down - 1) }
            });
            if up {
                let base = axis_y - r.max(12.0) - 10.0 - k as f32 * step;
                painter.text(pos2(x, base), Align2::CENTER_BOTTOM, &dist, sans(10.0), GREY);
                painter.text(pos2(x, base - 12.0), Align2::CENTER_BOTTOM, &b.name, serif_bold(14.5), INK);
                if !moon_line.is_empty() {
                    painter.text(pos2(x, base - 29.0), Align2::CENTER_BOTTOM, &moon_line, sans(9.5), GREY);
                }
                if k > 0 {
                    painter.line_segment([pos2(x, base + 2.0), pos2(x, axis_y - r - 2.0)], Stroke::new(0.6, alpha(GREY, 0.3)));
                }
            } else {
                let base = c.y.max(axis_y + 16.0) + r.min(if b.role == Role::Star { 60.0 } else { 4.0 }) + 6.0 + k as f32 * step;
                if !moon_line.is_empty() {
                    painter.text(pos2(x, base - 1.0), Align2::CENTER_TOP, &moon_line, sans(9.5), GREY);
                }
                let off = if moon_line.is_empty() { 0.0 } else { 12.0 };
                painter.text(pos2(x, base + off), Align2::CENTER_TOP, &b.name, serif_bold(14.5), INK);
                painter.text(pos2(x, base + off + 18.0), Align2::CENTER_TOP, &dist, sans(10.0), GREY);
                if k > 0 {
                    painter.line_segment([pos2(x, c.y + r + 2.0), pos2(x, base - 2.0)], Stroke::new(0.6, alpha(GREY, 0.3)));
                }
            }
        }
        (lo, hi)
    }

    /// While a world is dragged on the axis: a guide down to the axis and a card with what
    /// its new orbit makes of it.
    fn drag_card(&self, painter: &Painter, band: Rect, c: Pos2, r: f32, b: &Body) {
        painter.line_segment([pos2(c.x, band.top() + 40.0), pos2(c.x, band.bottom() - 30.0)], Stroke::new(1.0, alpha(GOLD, 0.6)));
        painter.circle_stroke(c, r + 4.0, Stroke::new(1.6, GOLD));
        let i = &b.info;
        let mut lines = vec![
            (b.name.clone(), serif_bold(15.0), INK),
            (format!("{} · {} UA", km_text(b.orbit.a * AU_KM), num(b.orbit.a, 3)), sans(11.5), INK),
            (format!("{} K ({} °C) · {}", num(i.t_eq, 0), num(i.t_eq - 273.15, 0), i.zone.name()), sans(11.0), GREY),
            (format!("lumière {} × la Terre · année de {}", num(i.insolation, if i.insolation < 0.1 { 4 } else { 2 }), days_text(i.period_days)), sans(11.0), GREY),
        ];
        if let Some(w) = self.crowding(b) {
            lines.push((format!("⚠ {w}"), sans(11.0), Color32::from_rgb(230, 150, 90)));
        }
        lines.push(("relâcher : placer · Échap : annuler".into(), sans(10.0), DIM));
        let galleys: Vec<_> = lines.into_iter().map(|(t, f, col)| painter.layout_no_wrap(t, f, col)).collect();
        let w = galleys.iter().map(|g| g.size().x).fold(0.0, f32::max);
        let h: f32 = galleys.iter().map(|g| g.size().y + 2.0).sum();
        let mut at = pos2(c.x + r + 14.0, band.top() + 44.0);
        if at.x + w + 20.0 > band.right() {
            at.x = c.x - r - 14.0 - w;
        }
        let back = Rect::from_min_size(at, vec2(w, h)).expand2(vec2(10.0, 7.0));
        painter.rect_filled(back, 6.0, alpha(BG, 0.92));
        painter.rect_stroke(back, 6.0, Stroke::new(1.0, alpha(GOLD, 0.5)), egui::StrokeKind::Outside);
        let mut y = at.y;
        for g in galleys {
            let gh = g.size().y;
            painter.galley(pos2(at.x, y), g, INK);
            y += gh + 2.0;
        }
    }

    /// Every world and its moons, not to scale, in order from the star.
    fn worlds_section(&self, painter: &Painter, rect: Rect, ppp: f32, t: Zm, hits: &mut Vec<(Pos2, f32, u32)>) {
        let mut items: Vec<&Body> = Vec::new();
        for p in self.sys.planets() {
            items.push(p);
            items.extend(self.sys.moons_of(p.id));
        }
        if items.is_empty() {
            return;
        }
        let w = rect.width() - 48.0;
        let gap = 10.0;
        let n = items.len();
        let room = rect.height() - 56.0;
        // Each picture gets at least the width of its labels; rows as needed.
        let label_w = items
            .iter()
            .map(|b| {
                let a = painter.layout_no_wrap(b.name.clone(), serif_bold(13.5), INK).size().x;
                let c = painter.layout_no_wrap(role_label(&self.sys, b), sans(10.0), GREY).size().x;
                a.max(c) + 6.0
            })
            .fold(0.0, f32::max);
        // The number of rows that gives the largest pictures that still fit.
        let fit = |rows: usize| {
            let per_row = n.div_ceil(rows);
            let slot = (w - gap * (per_row as f32 - 1.0)) / per_row as f32;
            let size = slot.min(170.0).min(room / rows as f32 - 52.0);
            let pitch = (size + gap).max(label_w + 6.0);
            (per_row, size, pitch, pitch * per_row as f32 <= w + gap && size >= 24.0)
        };
        let rows = (1..=n.min(5)).filter(|&r| fit(r).3).max_by(|&a, &b| fit(a).1.total_cmp(&fit(b).1)).unwrap_or(n.min(5).max(1));
        let (per_row, size, pitch, _) = fit(rows);
        let size = size.max(24.0);
        let row_h = size + 52.0;
        let y0 = rect.top() + 46.0 + ((room - row_h * rows as f32) / 2.0).max(0.0);
        let mut centers = Vec::new();
        for (k, _) in items.iter().enumerate() {
            let (row, col) = (k / per_row, k % per_row);
            let count = if row + 1 == rows { n - row * per_row } else { per_row };
            let total = (count as f32 - 1.0) * pitch;
            let left = rect.center().x - total / 2.0;
            centers.push(t.p(pos2(left + col as f32 * pitch, y0 + row as f32 * row_h + size / 2.0)));
        }
        let size = size * t.z;
        // Dashed links from each planet to its moons.
        for (k, b) in items.iter().enumerate() {
            if b.role == Role::Moon && k > 0 && centers[k].y == centers[k - 1].y {
                let (a, c) = (centers[k - 1], centers[k]);
                painter.extend(Shape::dashed_line(&[pos2(a.x + size * 0.5, a.y), pos2(c.x - size * 0.5, c.y)], Stroke::new(1.0, alpha(GREY, 0.6)), 3.0, 3.0));
            }
        }
        let fs = if size < 50.0 { 11.5 } else if size < 110.0 { 13.5 } else { 16.0 };
        for (k, b) in items.iter().enumerate() {
            let c = centers[k];
            let r = size * 0.46 / if b.preset.rings.enabled { (b.preset.rings.outer * 0.75).max(1.0) } else { 1.0 };
            self.paint_body(painter, b, c, r, ppp);
            hits.push((c, r, b.id));
            painter.text(pos2(c.x, c.y + size / 2.0 + 6.0), Align2::CENTER_TOP, &b.name, serif_bold(fs), INK);
            painter.text(pos2(c.x, c.y + size / 2.0 + 6.0 + fs + 4.0), Align2::CENTER_TOP, role_label(&self.sys, b), sans(10.0), GREY);
        }
    }

    // ------------------------------------------------------------ the whole system

    fn full(&mut self, ui: &mut egui::Ui) -> Option<Action> {
        let mut action = None;
        let tools = |ui: &mut egui::Ui| {
            if ui.button(if self.playing { "Pause" } else { "Lecture" }).clicked() {
                self.playing = !self.playing;
            }
            ui.add(egui::Slider::new(&mut self.speed, 0.05..=3650.0).logarithmic(true).custom_formatter(|v, _| {
                if v < 1.0 { format!("{} j/s", num(v, 2)) } else if v < 365.0 { format!("{} j/s", num(v, 0)) } else { format!("{} ans/s", num(v / 365.25, 1)) }
            }))
            .on_hover_text("Vitesse : jours simulés par seconde");
            ui.label(format!("Jour {} · an {}", num(self.days, 0), num(self.days / 365.25, 2)));
            ui.separator();
            ui.checkbox(&mut self.log, "Échelle logarithmique").on_hover_text("Rapproche les orbites lointaines pour voir tout le système ; décoché : distances vraies");
            if ui.button("Recentrer").clicked() {
                self.focus = None;
                self.zoom = 1.0;
                self.pan = Vec2::ZERO;
            }
            ui.small("glisser : tourner · Ctrl + glisser : déplacer · molette : zoom · double-clic : suivre un corps · triple-clic : y aller en 3D");
        };
        if !self.bare {
            ui.horizontal(tools);
        }
        let (resp, painter) = ui.allocate_painter(ui.available_size(), Sense::click_and_drag());
        if self.playing {
            let dt = ui.input(|i| i.stable_dt).min(0.1) as f64;
            self.days += dt * self.speed;
            ui.ctx().request_repaint();
        }
        if let Some(a) = self.full_scene(ui, &resp, &painter, false) {
            action = Some(a);
        }
        action
    }

    /// The whole system in a corner of the planet editor, on the editor's clock: drag to
    /// turn it, scroll to zoom, right click on a body to edit that one instead.
    pub fn inset(&mut self, ui: &mut egui::Ui, size: Vec2) -> Option<Action> {
        let (resp, painter) = ui.allocate_painter(size, Sense::click_and_drag());
        self.full_scene(ui, &resp, &painter, true)
    }

    /// The system in motion, painted in `resp`'s rectangle; `compact`: small, in a corner.
    fn full_scene(&mut self, ui: &egui::Ui, resp: &egui::Response, painter: &Painter, compact: bool) -> Option<Action> {
        let ppp = ui.ctx().pixels_per_point();
        let mut action = None;
        let rect = resp.rect;
        if resp.dragged() {
            let d = resp.drag_delta();
            if ui.input(|i| i.modifiers.command) {
                self.pan += d / self.zoom;
            } else {
                self.yaw += d.x * 0.006;
                self.pitch = (self.pitch + d.y * 0.006).clamp(0.05, 1.5707);
            }
        }
        if resp.hovered() {
            let s = ui.input(|i| i.smooth_scroll_delta.y);
            if s != 0.0 {
                self.zoom = (self.zoom * (1.0 + s * 0.0025)).clamp(0.05, 50_000.0);
            }
        }
        self.paint_background(&painter, rect);

        let sys = &self.sys;
        let worlds: Vec<&Body> = sys.planets().collect();
        let r0 = worlds.iter().map(|b| b.orbit.periapsis()).fold(f64::MAX, f64::min).min(sys.star.hz_inner) * 0.5;
        let log = self.log;
        let f = move |r: f64| if log { (1.0 + r / r0).ln() } else { r };
        let mut extent = worlds.iter().filter(|b| b.orbit.e < 0.5).map(|b| b.orbit.apoapsis()).fold(sys.star.hz_outer, f64::max);
        if log {
            extent = sys.far_stars().map(|b| b.orbit.apoapsis()).fold(extent, f64::max);
            for b in sys.belts.iter().filter(|b| b.kind != BeltKind::Comets) {
                extent = extent.max(b.outer);
            }
        }
        let scale = (rect.width().min(rect.height()) * 0.46) as f64 / f(extent) * self.zoom as f64;
        let (sy, cy) = (self.yaw as f64).sin_cos();
        let (sp, cp) = (self.pitch as f64).sin_cos();
        let warp = move |p: [f64; 3]| -> [f64; 3] {
            let r = (p[0] * p[0] + p[1] * p[1] + p[2] * p[2]).sqrt();
            if r <= 0.0 {
                return [0.0; 3];
            }
            let k = f(r) / r;
            [p[0] * k, p[1] * k, p[2] * k]
        };
        let rot = move |q: [f64; 3]| -> (f64, f64, f64) {
            let x1 = q[0] * cy - q[1] * sy;
            let y1 = q[0] * sy + q[1] * cy;
            (x1, y1 * sp + q[2] * cp, y1 * cp - q[2] * sp)
        };
        let days = self.days;
        let focus = self.focus.map(|id| warp(sys.position(id, days))).unwrap_or([0.0; 3]);
        let origin = rect.center() + self.pan * self.zoom;
        let project = |p: [f64; 3]| -> (Pos2, f64) {
            let q = warp(p);
            let (x, y, depth) = rot([q[0] - focus[0], q[1] - focus[1], q[2] - focus[2]]);
            (pos2(origin.x + (x * scale) as f32, origin.y - (y * scale) as f32), depth)
        };
        let clip = painter.with_clip_rect(rect);

        // The comet cloud, when in view: a faint shell of dots.
        for (kind, dots) in &self.belt_dots {
            let (col, size) = match kind {
                BeltKind::Rocky => (Color32::from_rgb(170, 140, 110), 0.9),
                BeltKind::Icy => (Color32::from_rgb(140, 165, 200), 0.9),
                BeltKind::Comets => (Color32::from_rgb(170, 160, 230), 1.0),
            };
            for d in dots {
                let th = d.phase + if *kind == BeltKind::Comets { 0.0 } else { d.speed * days };
                let (x, y) = (d.a * th.cos(), d.a * th.sin());
                let (sn, cn) = d.node.sin_cos();
                let (si, ci) = d.incl.sin_cos();
                let p = [x * cn - y * ci * sn, x * sn + y * ci * cn, y * si];
                let (s, _) = project(p);
                if rect.contains(s) {
                    clip.circle_filled(s, size, alpha(col, 0.45));
                }
            }
        }
        // The habitable zone, a green ring in the plane; the frost line.
        let mut mesh = egui::Mesh::default();
        let n = 120;
        for k in 0..=n {
            let t = k as f64 / n as f64 * std::f64::consts::TAU;
            let (s, c) = t.sin_cos();
            let (a, _) = project([sys.star.hz_inner * c, sys.star.hz_inner * s, 0.0]);
            let (b, _) = project([sys.star.hz_outer * c, sys.star.hz_outer * s, 0.0]);
            mesh.colored_vertex(a, alpha(Color32::from_rgb(70, 170, 100), 0.16));
            mesh.colored_vertex(b, alpha(Color32::from_rgb(70, 170, 100), 0.16));
            if k > 0 {
                let i = (k * 2) as u32;
                mesh.add_triangle(i - 2, i - 1, i);
                mesh.add_triangle(i - 1, i + 1, i);
            }
        }
        clip.add(Shape::mesh(mesh));
        let frost: Vec<Pos2> = (0..=n).map(|k| {
            let t = k as f64 / n as f64 * std::f64::consts::TAU;
            project([sys.star.frost_line * t.cos(), sys.star.frost_line * t.sin(), 0.0]).0
        }).collect();
        clip.extend(Shape::dashed_line(&frost, Stroke::new(0.8, alpha(Color32::from_rgb(140, 190, 240), 0.35)), 4.0, 5.0));

        // Among several stars: where orbits stop being stable.
        let (near, far) = sys.stable_range();
        for r in [near, far].into_iter().filter(|r| *r > 0.0 && r.is_finite()) {
            let ring: Vec<Pos2> = (0..=n).map(|k| {
                let t = k as f64 / n as f64 * std::f64::consts::TAU;
                project([r * t.cos(), r * t.sin(), 0.0]).0
            }).collect();
            let col = Color32::from_rgb(225, 120, 100);
            if !compact {
                clip.text(ring[n / 8] + vec2(4.0, 0.0), Align2::LEFT_CENTER, "limite de stabilité", sans(9.5), alpha(col, 0.7));
            }
            clip.extend(Shape::dashed_line(&ring, Stroke::new(0.8, alpha(col, 0.45)), 3.0, 5.0));
        }
        // The ways of the stars.
        let pair = sys.central_stars().filter_map(|b| sys.star_orbit(b.id, days).map(|o| (b, o.0)));
        for (b, o) in pair.chain(sys.far_stars().map(|b| (b, b.orbit))) {
            let pts: Vec<Pos2> = (0..=180).map(|k| project(o.point(k as f64 / 180.0 * std::f64::consts::TAU)).0).collect();
            clip.add(Shape::line(pts, Stroke::new(1.0, alpha(star_tint(sys, b.id), if self.selected == Some(b.id) { 0.9 } else { 0.4 }))));
        }

        // Orbits.
        for b in &worlds {
            let pts: Vec<Pos2> = (0..=180).map(|k| project(b.orbit.point(k as f64 / 180.0 * std::f64::consts::TAU)).0).collect();
            let sel = self.selected == Some(b.id);
            let col = if sel { alpha(GOLD, 0.85) } else if b.info.zone == Zone::Habitable { alpha(Color32::from_rgb(130, 200, 150), 0.4) } else { alpha(INK, 0.22) };
            clip.add(Shape::line(pts, Stroke::new(if sel { 1.4 } else { 1.0 }, col)));
        }

        // The stars. Those of a close pair are drawn small enough to tell them apart, a far
        // companion's partner beside it whatever the scale.
        let mut hits = Vec::new();
        let mut suns: Vec<(f64, Pos2, f32, &Body)> = Vec::new();
        for b in sys.star_bodies() {
            let (mut at, mut depth) = project(sys.position(b.id, days));
            let mut px = 13.0f32;
            if let Some(h) = b.parent.filter(|h| *h != 0).and_then(|h| sys.body(h)) {
                let o = b.orbit.position(b.info.period_days, days);
                let (x, y, z) = rot(o.map(|v| v / b.orbit.a.max(1e-12)));
                let (hs, hd) = project(sys.position(h.id, days));
                let apart = hs.distance(at).max(19.0);
                at = hs + vec2(x as f32, -y as f32) * apart;
                depth = hd + z * 1e-6;
                px = 8.0;
            } else if sys.is_circumbinary() && (b.id == 0 || b.parent == Some(0)) {
                let sep = sys.partner(0).map_or(0.0, |p| p.orbit.a);
                px = ((f(sep * 0.5) * 2.0 * scale) as f32 * 0.4).clamp(4.0, 13.0);
            } else if b.id != 0 {
                px = 10.0;
            }
            let main = sys.star_body().info.radius_km;
            px *= ((b.info.radius_km / main) as f32).powf(0.4).clamp(0.6, 1.2);
            suns.push((depth, at, ((b.info.radius_km / AU_KM * scale) as f32).max(px), b));
        }
        suns.sort_by(|a, b| b.0.total_cmp(&a.0));
        for (_, at, px, b) in &suns {
            for (k, a) in [(4.0, 0.03), (2.6, 0.06), (1.7, 0.12)] {
                clip.circle_filled(*at, px * k, alpha(star_tint(sys, b.id), a));
            }
        }
        for (_, at, px, b) in &suns {
            self.paint_body(&clip, b, *at, *px, ppp);
            hits.push((*at, *px, b.id));
        }

        // Bodies, far ones first.
        let icon = |b: &Body| -> f32 { (3.0 + 2.8 * ((b.info.radius_km / 400.0).max(1.0).ln() as f32)).clamp(3.0, 22.0) };
        let mut draw: Vec<(f64, Pos2, f32, &Body, Option<(Pos2, f32)>)> = Vec::new();
        let mut placed: HashMap<u32, (Pos2, f32)> = HashMap::new();
        for b in &worlds {
            let (s, depth) = project(sys.position(b.id, days));
            let real = (b.info.radius_km / AU_KM * scale) as f32;
            let r = if log { icon(b) } else { icon(b).max(real) };
            placed.insert(b.id, (s, r));
            draw.push((depth, s, r, b, None));
        }
        for m in sys.bodies.iter().filter(|b| b.role == Role::Moon) {
            let Some(&(hs, hr)) = m.parent.and_then(|h| placed.get(&h)) else { continue };
            let rank = sys.moons_of(m.parent.unwrap_or(0)).position(|x| x.id == m.id).unwrap_or(0);
            let real = (m.orbit.a * scale) as f32;
            let ring = (hr + 8.0 + 7.0 * rank as f32).max(if log { 0.0 } else { real });
            let o = sys.moon_offset(m, days, 1.0 / m.orbit.a.max(1e-12));
            let (x, y, depth) = rot(o);
            let s = pos2(hs.x + x as f32 * ring, hs.y - y as f32 * ring);
            let r = (icon(m) * 0.6).max(2.0);
            let (_, hd) = project(sys.position(m.parent.unwrap_or(0), days));
            draw.push((hd + depth * 1e-6, s, r, m, Some((hs, ring))));
        }
        draw.sort_by(|a, b| b.0.total_cmp(&a.0));
        // Moon orbits first (faint), then the bodies.
        for (_, _, _, m, host) in &draw {
            let Some((hs, ring)) = host else { continue };
            let tilt = m.parent.and_then(|h| sys.body(h)).map_or(0.0, |h| h.preset.rotation.tilt as f64).to_radians();
            let (st, ct) = tilt.sin_cos();
            let unit = Orbit { a: 1.0, ..m.orbit };
            let pts: Vec<Pos2> = (0..=64)
                .map(|k| {
                    let p = unit.point(k as f64 / 64.0 * std::f64::consts::TAU);
                    let (x, y, _) = rot([p[0], p[1] * ct - p[2] * st, p[1] * st + p[2] * ct]);
                    pos2(hs.x + x as f32 * ring, hs.y - y as f32 * ring)
                })
                .collect();
            clip.add(Shape::line(pts, Stroke::new(0.7, alpha(INK, if self.selected == Some(m.id) { 0.6 } else { 0.13 }))));
        }
        // Names stay clear of every body as well as of each other.
        let mut labels: Vec<Rect> = draw.iter().map(|(_, s, r, _, _)| Rect::from_center_size(*s, Vec2::splat(r * 2.0))).collect();
        // The companions are named (a lone star needs no name).
        labels.extend(suns.iter().map(|(_, s, r, _)| Rect::from_center_size(*s, Vec2::splat(r * 2.0))));
        for (_, s, r, b) in suns.iter().filter(|_| suns.len() > 1) {
            let size = clip.layout_no_wrap(b.name.clone(), serif_bold(12.0), INK).size();
            let y = s.y - size.y * 0.5;
            let spots = [pos2(s.x + r + 5.0, y), pos2(s.x - r - 5.0 - size.x, y), pos2(s.x - size.x * 0.5, s.y + r + 4.0), pos2(s.x - size.x * 0.5, s.y - r - 4.0 - size.y)];
            if let Some(at) = spots.map(|p| Rect::from_min_size(p, size)).into_iter().find(|c| !labels.iter().any(|l| l.expand(2.0).intersects(*c))) {
                clip.text(at.min, Align2::LEFT_TOP, &b.name, serif_bold(12.0), star_tint(sys, b.id));
                labels.push(at);
            }
        }
        for (_, s, r, b, host) in &draw {
            if !rect.expand(30.0).contains(*s) {
                continue;
            }
            self.paint_body(&clip, b, *s, *r, ppp);
            hits.push((*s, *r, b.id));
            let show = host.is_none() || self.focus == b.parent || self.selected == Some(b.id) || self.selected == b.parent;
            if show {
                // Right of the body, else left of it, else not at all: names never overlap.
                let font = if host.is_none() { serif_bold(13.0) } else { sans(10.0) };
                let color = if host.is_none() { INK } else { GREY };
                let size = clip.layout_no_wrap(b.name.clone(), font.clone(), color).size();
                let right = Rect::from_min_size(pos2(s.x + r + 4.0, s.y - r * 0.4 - size.y), size);
                let left = Rect::from_min_size(pos2(s.x - r - 4.0 - size.x, s.y - r * 0.4 - size.y), size);
                if let Some(at) = [right, left].into_iter().find(|c| !labels.iter().any(|l: &Rect| l.expand(2.0).intersects(*c))) {
                    clip.text(at.min, Align2::LEFT_TOP, &b.name, font, color);
                    labels.push(at);
                }
            }
        }
        if let Some(sel) = self.selected.filter(|_| !self.bare) {
            for (c, r, id) in &hits {
                if *id == sel {
                    clip.circle_stroke(*c, r + 3.0, Stroke::new(1.2, alpha(GOLD, 0.9)));
                }
            }
        }
        // Scale bar.
        if compact || self.bare {
        } else if !log {
            let au_px = scale as f32;
            let mut len = 1.0f64;
            while (len * au_px as f64) < 60.0 {
                len *= 10.0;
            }
            while (len * au_px as f64) > 240.0 {
                len /= 10.0;
            }
            let px = (len * au_px as f64) as f32;
            let y = rect.bottom() - 18.0;
            clip.line_segment([pos2(rect.left() + 20.0, y), pos2(rect.left() + 20.0 + px, y)], Stroke::new(1.5, alpha(INK, 0.7)));
            let lab = if len >= 1.0 { format!("{} UA", num(len, 0)) } else { km_text(len * AU_KM) };
            clip.text(pos2(rect.left() + 20.0, y - 4.0), Align2::LEFT_BOTTOM, lab, sans(11.0), GREY);
        } else {
            clip.text(pos2(rect.left() + 20.0, rect.bottom() - 14.0), Align2::LEFT_BOTTOM, "échelle logarithmique : les lunes sont écartées pour être lisibles", sans(11.0), DIM);
        }

        let hovered = Self::hit(&hits, resp.hover_pos());
        if let Some(id) = hovered {
            self.tooltip(&resp, id);
            ui.ctx().set_cursor_icon(egui::CursorIcon::PointingHand);
        }
        if let Some(id) = self.focus.filter(|_| resp.triple_clicked()) {
            action = Some(Action::Edit(id));
        } else if resp.double_clicked() {
            self.focus = hovered.filter(|&id| id != 0);
            self.pan = Vec2::ZERO;
            if self.focus.is_none() {
                self.zoom = 1.0;
            }
        } else if resp.clicked() {
            self.selected = hovered;
        }
        if resp.secondary_clicked() {
            if let Some(id) = hovered {
                action = Some(Action::Edit(id));
            }
        }
        action
    }
}

/// A star's disc with limb darkening, centred off the plate when it is huge.
fn paint_star_disc(painter: &Painter, center: Pos2, radius: f32, tint: Color32, top: f32, bottom: f32) {
    // Glow.
    for (k, a) in [(40.0, 0.04), (20.0, 0.07), (8.0, 0.12)] {
        painter.circle_filled(center, radius + k, alpha(tint, a));
    }
    // Only the part of the disc on the plate: an arc of rings from the limb inwards, wide
    // enough to cover the plate down to 160 px inside the limb.
    let half = ((bottom - top) / 2.0 + 30.0).max(10.0);
    let inner = (radius - 160.0).max(radius * 0.25);
    let phi = if inner > half { (half / inner).asin() } else { std::f32::consts::PI };
    let segs = 96;
    let mus = [0.0f32, 0.04, 0.09, 0.15, 0.22, 0.3, 0.4, 0.5, 0.62, 0.75, 0.88, 1.0];
    let mut mesh = egui::Mesh::default();
    for (j, mu) in mus.iter().enumerate() {
        let rr = radius * (1.0 - mu * mu).sqrt();
        let i = 1.0 - 0.55 * (1.0 - mu);
        let col = Color32::from_rgb((tint.r() as f32 * i) as u8, (tint.g() as f32 * i) as u8, (tint.b() as f32 * i) as u8);
        for s in 0..=segs {
            let t = -phi + 2.0 * phi * s as f32 / segs as f32;
            mesh.colored_vertex(pos2(center.x + rr * t.cos(), center.y + rr * t.sin()), col);
        }
        if j > 0 {
            let w = (segs + 1) as u32;
            for s in 0..segs as u32 {
                let (a, b) = ((j as u32 - 1) * w + s, j as u32 * w + s);
                mesh.add_triangle(a, a + 1, b);
                mesh.add_triangle(a + 1, b + 1, b);
            }
        }
    }
    painter.add(Shape::mesh(mesh));
}

fn list_json(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .map(|it| it.flatten().map(|e| e.path()).filter(|p| p.extension().is_some_and(|e| e == "json")).collect())
        .unwrap_or_default();
    v.sort();
    v
}

/// A number typed in a slider's box, units and spaces aside, a comma or a dot for decimals.
fn parse_typed(t: &str) -> Option<f64> {
    let s: String = t.chars().filter(|c| c.is_ascii_digit() || matches!(c, '.' | ',' | '-' | 'e' | 'E')).map(|c| if c == ',' { '.' } else { c }).collect();
    s.parse().ok()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn relative_light_is_the_earths_and_only_shown() {
        assert_eq!(EARTH_LIGHT, planetgen_core::star_intensity(1.0));
        let sys = StarSystem::generate(0xB99A, Some("STG"));
        let code = sys.code();
        for b in &sys.bodies {
            let own = b.preset.star.intensity;
            assert_eq!(drawn(&b.preset, false).star.intensity, own);
            let want = if b.preset.stellar.enabled { own } else { EARTH_LIGHT };
            assert_eq!(drawn(&b.preset, true).star.intensity, want);
        }
        assert_eq!(sys.code(), code);
    }
}
