//! The window while the app gets ready: the shaders compile in a thread, behind a loading screen.

use std::sync::mpsc::{Receiver, TryRecvError, channel};
use std::time::Instant;

use eframe::egui_wgpu;
use planetgen_core::turns;
use eframe::egui::{self, Align2, Color32, FontId, Pos2, Rect, Stroke, Vec2, pos2, vec2};

use crate::system_view::serif_bold;
use crate::{App, crash};

/// Shaders an ordinary start needs at least: the bar does not run ahead before all are asked for.
const USUAL: usize = 25;

pub struct Launch {
    stage: Stage,
    started: Instant,
    /// Share of the bar filled: it never goes back.
    shown: f32,
}

enum Stage {
    Loading(Receiver<anyhow::Result<App>>),
    Ready(Box<App>),
    Failed(String),
}

impl Launch {
    pub fn new(cc: &eframe::CreationContext<'_>) -> anyhow::Result<Self> {
        let rs = cc.wgpu_render_state.clone().ok_or_else(|| anyhow::anyhow!("wgpu renderer required"))?;
        crash::watch_gpu(&rs.adapter, &rs.device);
        // The window may be resized from here on: the loading thread submits in its turn only.
        turns::hold();
        Self::start(&cc.egui_ctx, &rs)
    }

    /// Starts loading, for a window or an off-screen capture.
    pub fn start(ctx: &egui::Context, rs: &egui_wgpu::RenderState) -> anyhow::Result<Self> {
        crate::system_view::install_fonts(ctx);
        crate::no_quit_key(ctx);
        let (tell, heard) = channel();
        let (ctx, rs) = (ctx.clone(), rs.clone());
        std::thread::Builder::new().name("chargement".into()).spawn(move || {
            let _ = tell.send(App::create(&ctx, &rs));
            ctx.request_repaint();
        })?;
        Ok(Launch { stage: Stage::Loading(heard), started: Instant::now(), shown: 0.0 })
    }

    /// Whether the app has come, or its failure.
    pub fn listen(&mut self) -> bool {
        if let Stage::Loading(heard) = &self.stage {
            match heard.try_recv() {
                Ok(Ok(app)) => self.stage = Stage::Ready(Box::new(app)),
                Ok(Err(e)) => self.stage = Stage::Failed(format!("{e:#}")),
                // The thread panicked: its report is written already.
                Err(TryRecvError::Disconnected) => self.stage = Stage::Failed("erreur interne, voir le dossier « crashs »".into()),
                Err(TryRecvError::Empty) => {}
            }
        }
        !matches!(self.stage, Stage::Loading(_))
    }

    pub fn into_app(self) -> anyhow::Result<App> {
        match self.stage {
            Stage::Ready(app) => Ok(*app),
            Stage::Failed(why) => anyhow::bail!(why),
            Stage::Loading(_) => anyhow::bail!("still loading"),
        }
    }

    pub fn frame(&mut self, root: &mut egui::Ui, rs: &egui_wgpu::RenderState) {
        match &mut self.stage {
            Stage::Ready(app) => app.frame_ui(root, rs),
            Stage::Loading(_) => {
                let (done, begun) = planetgen_core::pipelines::progress();
                let to = (done as f32 / begun.max(USUAL) as f32).max(self.shown);
                self.shown += (to - self.shown) * 0.15;
                draw(root, self.shown, self.started.elapsed().as_secs_f32());
                root.ctx().request_repaint_after(std::time::Duration::from_millis(16));
            }
            Stage::Failed(why) => {
                root.painter().rect_filled(root.max_rect(), 0.0, Color32::BLACK);
                root.centered_and_justified(|ui| ui.label(format!("L'application n'a pas pu se charger : {why}")));
            }
        }
    }
}

impl eframe::App for Launch {
    fn ui(&mut self, root: &mut egui::Ui, frame: &mut eframe::Frame) {
        let Some(rs) = frame.wgpu_render_state().cloned() else { return };
        let _open = turns::open();
        let waiting = matches!(self.stage, Stage::Loading(_));
        self.listen();
        if let Stage::Ready(app) = &mut self.stage {
            if waiting {
                app.crash_notice = crash::previous();
                app.renderer.warm_ground(&rs.device, &rs.queue);
            }
        }
        self.frame(root, &rs);
        if matches!(self.stage, Stage::Loading(_)) {
            // Drawing this takes no time: leave the loading thread a real chance to submit.
            std::thread::sleep(std::time::Duration::from_millis(8));
        }
    }

    fn on_exit(&mut self) {
        crash::closing();
    }
}

/// The loading screen, `t` seconds after the start: a world and its moons, and a bar filled to `p`.
pub fn draw(ui: &mut egui::Ui, p: f32, t: f32) {
    const INK: Color32 = Color32::from_rgb(226, 220, 205);
    const DIM: Color32 = Color32::from_rgb(140, 138, 132);
    const LINE: Color32 = Color32::from_rgb(52, 54, 60);
    let rect = ui.ctx().content_rect();
    let paint = ui.painter().with_clip_rect(rect);
    paint.rect_filled(rect, 0.0, Color32::from_rgb(6, 7, 10));
    let c = rect.center() - vec2(0.0, 70.0);
    // The far half of the orbits, the world, then the near half.
    let orbits = [(84.0, 2.6, 4.0, 0.0), (120.0, 4.3, 3.0, 2.1), (156.0, 7.1, 5.0, 4.0)];
    let at = |r: f32, a: f32| -> Pos2 { c + vec2(a.cos(), a.sin() * 0.3) * r };
    let half = |near: bool| {
        let from = if near { 0.0 } else { std::f32::consts::PI };
        for (r, period, size, phase) in orbits {
            let arc = (0..=48).map(|k| at(r, from + k as f32 / 48.0 * std::f32::consts::PI)).collect();
            paint.add(egui::Shape::line(arc, Stroke::new(1.0, LINE)));
            let a = phase + t * std::f32::consts::TAU / period;
            if (a.sin() >= 0.0) == near {
                paint.circle_filled(at(r, a), size, INK);
            }
        }
    };
    half(false);
    // The world is the logo, kept in egui's memory from one frame to the next.
    let id = egui::Id::unique("logo");
    let logo = ui.data(|d| d.get_temp::<egui::TextureHandle>(id)).unwrap_or_else(|| {
        let img = image::load_from_memory(include_bytes!("../assets/logo.png")).expect("logo built in").to_rgba8();
        let img = egui::ColorImage::from_rgba_unmultiplied([img.width() as usize, img.height() as usize], &img);
        let options = egui::TextureOptions { mipmap_mode: Some(egui::TextureFilter::Linear), ..egui::TextureOptions::LINEAR };
        let logo = ui.ctx().load_texture("logo", img, options);
        ui.data_mut(|d| d.insert_temp(id, logo.clone()));
        logo
    });
    let uv = Rect::from_min_max(pos2(0.0, 0.0), pos2(1.0, 1.0));
    paint.image(logo.id(), Rect::from_center_size(c, Vec2::splat(112.0)), uv, Color32::WHITE);
    half(true);

    let y = rect.center().y + 40.0;
    paint.text(pos2(c.x, y), Align2::CENTER_CENTER, "planetgen", serif_bold(34.0), INK);
    let bar = Rect::from_center_size(pos2(c.x, y + 44.0), vec2(320.0_f32.min(rect.width() * 0.8), 4.0));
    paint.rect_filled(bar, 2.0, LINE);
    let full = Rect::from_min_size(bar.min, vec2(bar.width() * p.clamp(0.0, 1.0), bar.height()));
    paint.rect_filled(full, 2.0, INK);
    let say = |dy: f32, text: &str| paint.text(pos2(c.x, y + dy), Align2::CENTER_CENTER, text, FontId::proportional(14.0), DIM);
    say(68.0, &format!("Préparation de la carte graphique… {:.0} %", p.clamp(0.0, 1.0) * 100.0));
    if t > 5.0 {
        say(90.0, "Plus long la première fois après une mise à jour ; les lancements suivants seront rapides.");
    }
}
