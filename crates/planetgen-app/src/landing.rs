//! Setting foot on a living world: the camera goes over a fine place, comes down to it and stands
//! there, at eye height.

use eframe::egui;
use glam::DVec3;
use planetgen_render::{GROUND_BELOW, GroundCam, LOWEST, View};

use crate::App;

/// The way down to a place (planet-fixed direction), then where to look (clockwise from north).
pub(crate) struct Descent {
    dir: DVec3,
    heading: f64,
    /// How fast it goes, eased in.
    pace: f64,
    /// Whether the very spot has been picked, once the ground there is known.
    picked: bool,
    /// Where it stops in the air instead, how high and how the camera is tilted then.
    stop: Option<(f64, f64)>,
}

impl Descent {
    /// Down to a view from the air.
    pub(crate) fn above(g: GroundCam) -> Descent {
        Descent { dir: g.dir.into(), heading: g.heading, pace: 0.0, picked: true, stop: Some((g.altitude, g.tilt)) }
    }

    /// Down from a low flight, to about there.
    pub(crate) fn to(dir: DVec3, heading: f64) -> Descent {
        Descent { dir, heading, pace: 0.0, picked: false, stop: None }
    }
}

impl App {
    /// Heads for a fine place of the world in view, another one each time.
    pub(crate) fn land(&mut self, rs: &eframe::egui_wgpu::RenderState) {
        let Some(planet) = self.planet.as_ref().filter(|_| planetgen_render::can_land(&self.preset)) else { return };
        let sun = planetgen_render::sun_over(&self.preset, &self.view).to_array();
        // (On a world that keeps one face to its star, the mild lands decide.)
        let sun = Some(sun).filter(|_| !self.preset.climate.tidal);
        let place = self.maps.landing(&rs.device, &rs.queue, planet, &self.preset, self.landings, sun);
        self.landings = self.landings.wrapping_add(1);
        match place {
            Ok(Some([lat, lon, heading])) => {
                self.come_down(Descent::to(DVec3::new(lat.cos() * lon.sin(), lat.sin(), lat.cos() * lon.cos()), heading));
            }
            Ok(None) => self.status = "Pas de terre ferme où se poser sur ce monde".into(),
            Err(e) => self.status = format!("Atterrissage impossible : {e}"),
        }
    }

    /// Sets out for a place, by way of the sky.
    pub(crate) fn come_down(&mut self, to: Descent) {
        self.leave_plate();
        self.flight = None;
        self.recentring = false;
        self.view.camera.recentre();
        if self.view.ground.take().is_some() {
            self.view.camera.distance = GROUND_BELOW * 1.35;
        }
        self.lean = 0.0;
        self.lean_left = 0.0;
        self.descent = Some(to);
    }

    /// Moves the camera on its way down. True as long as it has it.
    pub(crate) fn descend(&mut self, ctx: &egui::Context, rs: &eframe::egui_wgpu::RenderState) -> bool {
        let seeking = self.contemplation.as_ref().is_some_and(|c| c.seeking());
        self.renderer.look_for_standing(seeking || self.descent.as_ref().is_some_and(|d| !d.picked) && self.view.ground.is_some_and(|g| g.altitude < 8000.0));
        let Some(d) = &mut self.descent else { return false };
        self.renderer.bump(None);
        let dt = ctx.input(|i| i.stable_dt).min(0.05) as f64;
        ctx.request_repaint();
        d.pace = (d.pace + dt / 0.8).min(1.0);
        let wrap = |a: f64| (a + std::f64::consts::PI).rem_euclid(std::f64::consts::TAU) - std::f64::consts::PI;
        let Some(mut g) = self.view.ground else {
            // From orbit: over the place, then down to where the ground view takes over.
            let above = GroundCam { dir: d.dir.to_array(), altitude: 1.0, heading: 0.0, tilt: 0.0 };
            let (yaw, pitch, _) = above.to_orbit(&self.preset, &View { ..self.view });
            let (turn, rise) = (wrap((yaw - self.view.camera.yaw) as f64), (pitch - self.view.camera.pitch) as f64);
            let ready = self.renderer.prepare_ground(&rs.device, &rs.queue, &self.generator, &self.preset);
            let cam = &mut self.view.camera;
            let k = 1.0 - (-dt * 2.6 * d.pace).exp();
            cam.yaw += (turn * k) as f32;
            cam.pitch += (rise * k) as f32;
            let off = turn.hypot(rise);
            // Low only once nearly there.
            let low = if ready && off < 0.12 { GROUND_BELOW as f64 * 0.99 } else { 1.0 + (GROUND_BELOW as f64 - 1.0) * 1.05 + off.min(1.0) * 0.8 };
            let up = (cam.distance as f64 - 1.0).max(0.01);
            let far = up * (-dt * 1.7 * d.pace).exp();
            cam.distance = (1.0 + if up > low - 1.0 { far.max(low - 1.0) } else { up + (low - 1.0 - up) * k }) as f32;
            if ready && off < 0.05 && cam.distance < GROUND_BELOW {
                self.view.ground = Some(GroundCam::from_orbit(&self.preset, &self.view));
            }
            return true;
        };
        // Near enough to tell water from land: to the closest place one can stand on.
        if !d.picked && g.altitude < 6000.0 && DVec3::from(g.dir).distance(d.dir) < 2e-4 {
            if let Some(to) = self.renderer.ground_standing().filter(|_| !self.ground_busy || g.altitude < 1500.0) {
                d.dir = to.into();
                d.heading = self.renderer.ground_outlook(to).unwrap_or(d.heading);
                d.picked = true;
            }
        }
        // Down to eye height, slower while the ground is being worked out, and at the end.
        let low = d.stop.map_or(LOWEST, |s| s.0);
        let left = (g.altitude / low).ln().max(0.0);
        let rate = d.pace * if self.ground_busy && g.altitude < 40_000.0 { 0.75 } else { 1.7 } * (0.25 + left / 1.2).min(1.0);
        // (No lower than this before it knows where.)
        let floor = if d.picked { low } else { 400.0 };
        // (Nor than the GPU has told of the ground: when it is late, one waits for it instead of going under.)
        let floor = if g.altitude < 2000.0 { self.renderer.safe_altitude(&self.preset, &g).max(floor) } else { floor };
        g.altitude = (g.altitude * (-dt * rate).exp()).max(floor.min(g.altitude));
        let k = 1.0 - (-dt * 2.2).exp();
        let at = DVec3::from(g.dir);
        g.dir = (at + (d.dir - at) * k).normalize().to_array();
        g.heading += wrap(d.heading - g.heading) * (1.0 - (-dt * 1.1).exp());
        if let Some((_, tilt)) = d.stop.filter(|s| g.altitude < s.0 * 6.0) {
            self.lean += (tilt - GroundCam::natural_tilt(g.altitude) - self.lean) * (1.0 - (-dt * 1.8).exp());
        }
        g.lean(if d.stop.is_some() { self.lean } else { 0.0 });
        self.view.ground = Some(g);
        if g.altitude <= low * 1.01 {
            self.descent = None;
        }
        true
    }
}
