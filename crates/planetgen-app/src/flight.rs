//! The system in 3D, from one body to another: a double click centres the view on a body, a
//! third one flies the camera to it.
//!
//! The view is always the one of the body at its centre (`App::editing`). Another one is
//! centred by opening it with the camera left where it stands in space: only its gaze then has
//! to turn, and nothing jumps.

use eframe::egui;
use glam::{DMat3, DQuat, DVec3, Vec3};
use planetgen_core::{AU_KM, Role};
use planetgen_render::Camera;

use crate::{App, Chain, MAX_DISTANCE_KM, Mode, framing_distance};

/// Time to turn towards the body, seconds.
const TURN_S: f64 = 0.45;
/// Time left for a third click, seconds.
const THIRD_S: f32 = 0.45;
/// How high the camera stands over the system's plane to see it whole, radians.
const OVERVIEW_PITCH: f64 = 0.6;

/// The camera's way round the body at the centre: where it stands and how it is turned.
pub(crate) struct Flight {
    t: f64,
    /// Time of the journey, seconds (0: the camera only turns).
    lasts: f64,
    /// Directions from the body to the camera, and distances (its radii): from, to.
    dir: [DVec3; 2],
    dist: [f64; 2],
    /// How the camera was turned.
    gaze: DQuat,
}

pub(crate) fn smooth(t: f64) -> f64 {
    let t = t.clamp(0.0, 1.0);
    t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
}

fn attitude(forward: DVec3, up: DVec3) -> DQuat {
    let right = forward.cross(up).normalize_or(DVec3::X);
    DQuat::from_mat3(&DMat3::from_cols(right, right.cross(forward), -forward))
}

fn heading(yaw: f64, pitch: f64) -> DVec3 {
    DVec3::new(yaw.sin() * pitch.cos(), pitch.sin(), yaw.cos() * pitch.cos())
}

impl Flight {
    /// From where the camera is, to `to` (direction, distance), or only turning to the body.
    pub fn new(cam: &Camera, to: Option<(DVec3, f64)>) -> Flight {
        let eye = cam.eye().as_dvec3();
        let (dir, dist) = (eye.normalize_or(DVec3::Z), eye.length().max(1e-3));
        let [forward, up] = cam.aim().map(|v| v.as_dvec3());
        let (to_dir, to_dist) = to.unwrap_or((dir, dist));
        // The farther, the longer, but never long.
        let lasts = if to.is_some() { (1.3 + 0.3 * (dist / to_dist).log10().abs()).min(2.8) } else { 0.0 };
        Flight { t: 0.0, lasts, dir: [dir, to_dir.normalize_or(dir)], dist: [dist, to_dist], gaze: attitude(forward.normalize(), up) }
    }

    /// Whether the camera faces the body already.
    pub fn turned(&self) -> bool {
        self.t >= TURN_S
    }

    /// The sky turned by `a` about y while the simulation plays: the way turns with it.
    pub fn swing(&mut self, a: f64) {
        let q = DQuat::from_rotation_y(a);
        self.dir = self.dir.map(|d| q * d);
        self.gaze = q * self.gaze;
    }

    /// Moves the camera on by `dt` seconds; true once it has arrived. (A long frame, such as
    /// the one that opens the body, counts for a short one.)
    pub fn step(&mut self, dt: f32, cam: &mut Camera) -> bool {
        self.t += dt.min(0.05) as f64;
        let k = if self.lasts > 0.0 { smooth(self.t / self.lasts) } else { 1.0 };
        let arc = DQuat::from_rotation_arc(self.dir[0], self.dir[1]);
        let dir = DQuat::IDENTITY.slerp(arc, k) * self.dir[0];
        // By powers of ten: as steady far out as close in.
        let dist = (self.dist[0].ln() * (1.0 - k) + self.dist[1].ln() * k).exp();
        cam.gaze = None;
        cam.recentre();
        cam.yaw = dir.x.atan2(dir.z) as f32;
        cam.pitch = (dir.y.clamp(-1.0, 1.0).asin() as f32).clamp(-1.5, 1.5);
        cam.distance = dist as f32;
        if self.t < TURN_S {
            let [forward, up] = cam.aim().map(|v| v.as_dvec3());
            let q = self.gaze.slerp(attitude(forward, up), smooth(self.t / TURN_S));
            cam.gaze = Some([cam.eye(), (q * DVec3::NEG_Z).as_vec3(), (q * DVec3::Y).as_vec3()] as [Vec3; 3]);
        }
        self.t >= self.lasts.max(TURN_S)
    }
}

/// Said when unapplied changes to a body stand in the way.
pub(crate) const HELD: &str = "Applique ou abandonne d'abord la retouche en cours";

impl App {
    /// The clicks on the bodies of the system in 3D: two to centre one, three to go there.
    pub(crate) fn body_clicks(&mut self, ctx: &egui::Context, response: &egui::Response, pointed: Option<u32>) {
        if let Some(c) = &mut self.chain {
            c.left -= ctx.input(|i| i.stable_dt).min(0.05);
            if c.left <= 0.0 {
                self.chain = None;
            }
        }
        if !response.clicked() {
            return;
        }
        let at = response.interact_pointer_pos().unwrap_or_default();
        // The body may have moved from under the pointer: the third click is for the same one.
        let third = self.chain.take().filter(|c| c.at.distance(at) < 8.0).map(|c| c.id);
        if let Some(id) = third.or(pointed.filter(|_| response.triple_clicked())) {
            if self.centre_on(id) {
                self.fly();
            }
        } else if let Some(id) = pointed.filter(|_| response.double_clicked()) {
            if self.centre_on(id) {
                self.chain = Some(Chain { id, at, left: THIRD_S });
            }
        }
        ctx.request_repaint();
    }

    /// Whether the body at the centre was changed and not applied to the system yet.
    pub(crate) fn touched(&self) -> bool {
        self.editing.is_some() && self.edited && self.body_preset().exact_code() != self.opened
    }

    /// Whether unapplied changes hold the view on its body; says so.
    pub(crate) fn held(&mut self) -> bool {
        let held = self.touched();
        if held {
            self.notice = Some((HELD.into(), 4.0));
        }
        held
    }

    /// Centres the view on a body of the system, the camera staying where it is. False if
    /// changes to the present one hold it.
    pub(crate) fn centre_on(&mut self, id: u32) -> bool {
        if self.editing == Some(id) {
            if self.view.ground.is_none() && self.flight.is_none() && !self.view.camera.centred() {
                self.flight = Some(Flight::new(&self.view.camera, None));
            }
            return true;
        }
        if self.system.sys.body(id).is_none() || self.held() {
            return false;
        }
        let (from, cam) = (self.sky.take(), self.view.camera);
        self.open_body(id);
        if let Some(seen) = from.zip(self.sky.as_ref()).and_then(|(from, to)| from.camera_at(id, to, &cam)) {
            self.flight = Some(Flight::new(&seen, None));
            // In place from this frame on.
            self.view.camera = Camera { distance: seen.eye().length(), ..seen };
        }
        true
    }

    /// Flies to the body at the centre, to see it at its best: near enough, on its day side.
    pub(crate) fn fly(&mut self) {
        let Some(id) = self.editing else { return };
        self.view.ground = None;
        let mut dir = self.view.camera.eye().as_dvec3().normalize_or(DVec3::Z);
        let star = self.system.sys.body(id).is_some_and(|b| b.role == Role::Star);
        if let Some(sun) = self.sky.as_ref().map(|s| s.sun).filter(|_| !star) {
            let away = dir.dot(sun).clamp(-1.0, 1.0).acos();
            const LIT: f64 = 1.05;
            if away > LIT {
                let axis = dir.cross(sun).normalize_or(DVec3::Y);
                dir = DQuat::from_axis_angle(axis, away - LIT) * dir;
            }
        }
        let flat = heading(dir.x.atan2(dir.z), dir.y.clamp(-1.0, 1.0).asin().clamp(-0.6, 0.6));
        self.flight = Some(Flight::new(&self.view.camera, Some((flat, framing_distance(&self.preset) as f64 * if star { 1.6 } else { 1.0 }))));
    }

    /// The whole system from its star, near enough for its farthest world to fill the view.
    pub(crate) fn overview(&mut self) {
        let sys = &self.system.sys;
        let star = sys.star_body();
        let (id, r_km) = (star.id, star.info.radius_km.max(1.0));
        let reach = sys.planets().filter(|b| b.orbit.e < 0.5).map(|b| b.orbit.apoapsis()).fold(sys.star.hz_outer, f64::max);
        let far = (reach * AU_KM * 3.6).min(MAX_DISTANCE_KM) / r_km;
        let fresh = self.editing.is_none();
        if !self.centre_on(id) {
            return;
        }
        self.view.ground = None;
        let dir = self.view.camera.eye().as_dvec3();
        let to = heading(dir.x.atan2(dir.z), OVERVIEW_PITCH);
        if fresh {
            let c = &mut self.view.camera;
            (c.pitch, c.distance) = (OVERVIEW_PITCH as f32, far as f32);
        } else {
            self.flight = Some(Flight::new(&self.view.camera, Some((to, far))));
        }
    }

    /// The system in 3D as it was left, or whole the first time and when it is another one.
    pub(crate) fn enter_system(&mut self) {
        self.mode = Mode::Planet;
        let Some(id) = self.editing else { return self.overview() };
        if self.home != self.system.sys.code() && !self.touched() {
            self.reopen(id);
        }
    }

    /// The body at the centre as the system has it, the camera where it was; the whole system
    /// if that body is gone.
    pub(crate) fn reopen(&mut self, id: u32) {
        let (mode, camera, ground) = (self.mode, self.view.camera, self.view.ground);
        if self.system.sys.body(id).is_some() {
            self.open_body(id);
            self.view.camera = Camera { gaze: None, ..camera };
            self.view.ground = ground;
        } else {
            self.close_body();
            self.overview();
        }
        self.mode = mode;
    }

    /// Out of the system, to a planet of its own. False if unapplied changes hold it.
    pub(crate) fn leave_system(&mut self) -> bool {
        if self.held() {
            return false;
        }
        if self.editing.is_some() {
            self.close_body();
        }
        self.mode = Mode::Planet;
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The camera starts exactly as it was, ends facing the body where it had to go, and
    /// never jumps on the way.
    #[test]
    fn flight_is_smooth() {
        let from = Camera { gaze: Some([Vec3::new(3e5, 2e5, -4e5), Vec3::new(0.3, -0.1, 0.9).normalize(), Vec3::Y]), ..Default::default() };
        let to = DVec3::new(0.4, 0.2, 0.8).normalize();
        let mut f = Flight::new(&from, Some((to, 4.0)));
        let mut cam = from;
        let [mut aim, _] = from.aim();
        let mut last = from.eye().length();
        let mut done = false;
        for _ in 0..1000 {
            done = f.step(0.004, &mut cam);
            let [a, _] = cam.aim();
            assert!(a.normalize().dot(aim.normalize()) > 0.998, "gaze jumps");
            let d = cam.eye().length();
            assert!(d <= last * 1.0001 && d > last * 0.85, "distance jumps: {last} {d}");
            (aim, last) = (a, d);
            if done {
                break;
            }
        }
        assert!(done && cam.gaze.is_none());
        assert!((cam.eye().as_dvec3() - to * 4.0).length() < 1e-3);
    }

    /// Centring a body changes frames, not what is seen: the eye stays at the same place among
    /// the other bodies, the star's view included.
    #[test]
    fn centring_keeps_the_view() {
        let sys = planetgen_core::StarSystem::from_code("SYS-STG-0000B99A").unwrap();
        let ids: Vec<u32> = sys.bodies.iter().map(|b| b.id).take(6).collect();
        let sky = |id: u32| crate::sky::Sky::compute(&sys, id, 12.5, &sys.body(id).unwrap().preset).expect("sky");
        let cam = Camera { yaw: 0.7, pitch: 0.4, distance: 5000.0, ..Default::default() };
        for &a in &ids {
            for &b in ids.iter().filter(|b| **b != a) {
                let (from, to) = (sky(a), sky(b));
                let seen = from.camera_at(b, &to, &cam).expect("camera");
                for t in ids.iter().filter(|t| **t != a && **t != b) {
                    let angle = |s: &crate::sky::Sky, c: &Camera| {
                        let p = s.bodies.iter().find(|x| x.id == *t).unwrap().pos;
                        (p - c.eye().as_dvec3()).normalize().dot(c.aim()[0].as_dvec3().normalize())
                    };
                    assert!((angle(&from, &cam) - angle(&to, &seen)).abs() < 1e-4, "{a} -> {b}, {t}");
                }
            }
        }
    }
}
