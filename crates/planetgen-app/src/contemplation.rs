//! The contemplative mode (key C): the camera goes about by itself. It stands and looks from side to
//! side, walks a little, leaps from roof to roof in the cities and from knoll to knoll elsewhere, glides
//! low over the land, then takes off for another place of the planet. Round the worlds one cannot land
//! on it drifts, comes close and stops to look. Any touch of the user's gives them the camera back.
//!
//! All of it is a string of shots, each beginning and ending at rest, so nothing ever jerks.

use std::collections::VecDeque;
use std::f64::consts::{PI, TAU};

use eframe::egui;
use glam::{DVec3, Vec2};
use planetgen_render::{Camera, DECK, GroundCam, LOWEST, Rooftops};

use crate::{App, Mode, flight::smooth, framing_distance};

/// The eye over a roof one stands on, metres.
const EYE: f64 = 2.0;
/// How far around the roofs are known, metres.
const REACH: f32 = 1500.0;
/// Gaze when standing (radians from straight down): a little under the horizon.
const LEVEL: f64 = 1.48;

#[derive(Clone, Debug)]
enum Shot {
    /// Still.
    Rest(f64),
    /// The gaze goes so far to the right, to this tilt.
    Look { by: f64, tilt: f64, secs: f64 },
    /// The same, to a heading.
    Face { heading: f64, tilt: f64, secs: f64 },
    /// On foot, so many metres ahead, turning on the way.
    Walk { long: f64, bend: f64, secs: f64 },
    /// A leap ahead over the ground: how long and how high.
    Bound { long: f64, high: f64, secs: f64 },
    /// From where one stands in a city to a roof, over whatever is between.
    Leap { to: DVec3, over: f64, high: f64, look: f64, secs: f64 },
    /// The same for a far one: up, along at a height over the deck, and down.
    Soar { to: DVec3, over: f64, cruise: f64, look: f64, secs: f64 },
    /// Up to a height and ahead over the land.
    Glide { long: f64, up: f64, bend: f64, secs: f64 },
    /// Looks around from up there until a place to stand on is known below.
    Seek,
    /// Down to it.
    Alight { to: DVec3, secs: f64 },
    /// Up to orbit.
    Leave,
    /// Round the planet: how far on, then where to.
    Drift { yaw: f64, pitch: f64, distance: f64, look: [f64; 2], secs: f64 },
    /// Down to another place (landing.rs).
    Land,
}

pub(crate) struct Contemplation {
    shot: Shot,
    /// Time into the shot, and how far it had come at the last frame.
    t: f64,
    done: f64,
    /// The camera when it began.
    from: Option<GroundCam>,
    orbit: Camera,
    next: VecDeque<Shot>,
    /// Height over the deck of the roof under the camera, in a city; as the shot began, and now.
    roof: Option<f64>,
    roof_from: f64,
    /// Things done since the last landing, and how many to do.
    beats: u32,
    enough: u32,
    last: u32,
    /// The last roofs, not to go back to at once.
    seen: VecDeque<DVec3>,
    dice: u64,
    /// The ground as a flight follows it, softer than the relief, and how fast that rises; by how much
    /// it holds the camera higher than planned.
    lie: Option<[f64; 2]>,
    lift: f64,
    /// Nowhere to land on this world after all.
    afloat: bool,
    /// The interface was hidden already.
    was_bare: bool,
}

fn wrap(a: f64) -> f64 {
    (a + PI).rem_euclid(TAU) - PI
}

fn mix(a: f64, b: f64, k: f64) -> f64 {
    a + (b - a) * k
}

/// The way of a leap: off with some speed, there with little.
fn spring(t: f64) -> f64 {
    let t = t.clamp(0.0, 1.0);
    mix(t, smooth(t), 0.8)
}

/// Between two directions.
fn way(a: DVec3, b: DVec3, k: f64) -> DVec3 {
    (a + (b - a) * k).normalize()
}

/// How high a leap must swing over the line between two eyes to clear what stands between (`Rooftops::between`).
fn swing(between: &[(f32, f32)], a: f64, b: f64) -> f64 {
    between
        .iter()
        .filter(|(s, _)| *s > 0.03 && *s < 0.97)
        .map(|&(s, h)| (h as f64 + 3.0 - mix(a, b, s as f64)) / (4.0 * s as f64 * (1.0 - s as f64)))
        .fold(0.0, f64::max)
}

/// The height of the eye on the way of a `Soar` (`t`: 0 to 1), and how far along it is.
fn soar(t: f64, a: f64, cruise: f64, b: f64) -> (f64, f64) {
    let along = smooth((t - 0.26) / 0.62);
    let high = if t < 0.5 { mix(a, cruise, smooth(t / 0.32)) } else { mix(cruise, b, smooth((t - 0.80) / 0.20)) };
    (along, high)
}

impl Contemplation {
    fn new(seed: u32, was_bare: bool) -> Contemplation {
        Contemplation {
            shot: Shot::Rest(0.4),
            t: 0.0,
            done: 0.0,
            from: None,
            orbit: Camera::default(),
            next: VecDeque::new(),
            roof: None,
            roof_from: 0.0,
            beats: 0,
            enough: 9,
            last: 0,
            seen: VecDeque::new(),
            dice: (seed as u64) << 20 | 0x9E37,
            lie: None,
            lift: 0.0,
            afloat: false,
            was_bare,
        }
    }

    fn unit(&mut self) -> f64 {
        self.dice = self.dice.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.dice;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        ((z ^ (z >> 31)) >> 11) as f64 / (1u64 << 53) as f64
    }
    fn range(&mut self, a: f64, b: f64) -> f64 {
        a + (b - a) * self.unit()
    }
    fn side(&mut self) -> f64 {
        if self.unit() < 0.5 { -1.0 } else { 1.0 }
    }
    /// One of `n` things, not the last one again.
    fn pick(&mut self, n: u32) -> u32 {
        let k = (self.unit() * n as f64) as u32 % n;
        self.last = if k == self.last { (k + 1) % n } else { k };
        self.last
    }

    /// Whether a place is to be found to stand on (Renderer::look_for_standing).
    pub(crate) fn seeking(&self) -> bool {
        matches!(self.shot, Shot::Seek)
    }

    /// Slowly to one side, then to the other, and back, with rests.
    fn look_around(&mut self) {
        let (s, a, b) = (self.side(), self.range(0.55, 0.95), self.range(0.5, 0.9));
        let tilt = LEVEL + self.range(-0.05, 0.10);
        let (r1, r2) = (self.range(1.4, 2.8), self.range(1.4, 2.8));
        self.next.extend([
            Shot::Look { by: s * a, tilt: LEVEL, secs: 3.6 + a },
            Shot::Rest(r1),
            Shot::Look { by: -s * (a + b), tilt, secs: 5.4 + a + b },
            Shot::Rest(r2),
            Shot::Look { by: s * b, tilt: LEVEL, secs: 3.4 + b },
        ]);
    }

    /// Up to the sky (or down to the feet), and back.
    fn glance(&mut self, tilt: f64) {
        let (by, rest) = (self.side() * self.range(0.1, 0.4), self.range(2.0, 3.5));
        self.next.extend([Shot::Look { by, tilt, secs: 3.4 }, Shot::Rest(rest), Shot::Look { by: by * 0.5, tilt: LEVEL, secs: 3.4 }]);
    }

    /// What to do next over open country.
    fn roam(&mut self, altitude: f64) {
        self.beats += 1;
        if altitude > 25.0 {
            self.next.push_back(Shot::Seek);
            return;
        }
        if self.beats > self.enough {
            self.next.push_back(Shot::Leave);
            return;
        }
        let rest = self.range(1.5, 3.5);
        self.next.push_back(Shot::Rest(rest));
        if self.beats == 1 {
            return self.look_around();
        }
        match self.pick(6) {
            0 => self.look_around(),
            1 => {
                let secs = self.range(9.0, 15.0);
                let (turn, bend) = (self.range(-0.5, 0.5), self.range(-0.35, 0.35));
                self.next.extend([Shot::Look { by: turn, tilt: LEVEL, secs: 2.6 }, Shot::Walk { long: secs * 1.15, bend, secs }]);
            }
            2 => {
                let turn = self.range(-0.6, 0.6);
                self.next.push_back(Shot::Look { by: turn, tilt: LEVEL - 0.05, secs: 2.4 });
                for _ in 0..3 + (self.unit() * 3.0) as u32 {
                    let (long, high, rest) = (self.range(6.0, 13.0), self.range(1.8, 3.8), self.range(0.35, 0.9));
                    self.next.extend([Shot::Bound { long, high, secs: 0.75 + 0.32 * high.sqrt() + long * 0.03 }, Shot::Rest(rest)]);
                }
            }
            3 | 4 => {
                let (up, long) = (self.range(45.0, 110.0), self.range(500.0, 1100.0));
                let (turn, bend) = (self.range(-0.8, 0.8), self.range(-0.6, 0.6));
                self.next.extend([Shot::Look { by: turn, tilt: LEVEL, secs: 2.8 }, Shot::Glide { long, up, bend, secs: 12.0 + long / 45.0 }, Shot::Seek]);
            }
            _ => self.glance(LEVEL + 0.45),
        }
    }

    /// What to do next in a city: roofs, mostly.
    fn stroll(&mut self, g: &GroundCam, roofs: Option<Rooftops>) {
        self.beats += 1;
        if self.beats > self.enough + 7 {
            self.next.push_back(Shot::Leave);
            return;
        }
        // (Every other time or so it stays a while, and always where it has just landed.)
        let first = self.roof.is_none();
        if first && self.beats == 1 {
            // (A few steps on the square, a look to one side, and up.)
            let by = self.side() * self.range(0.4, 0.7);
            self.next.extend([Shot::Rest(1.2), Shot::Walk { long: 5.0, bend: 0.0, secs: 5.5 }, Shot::Look { by, tilt: LEVEL + 0.12, secs: 3.6 }, Shot::Rest(1.2)]);
            return;
        }
        let rest = self.range(0.5, 1.6);
        self.next.push_back(Shot::Rest(rest));
        if !first && self.last != 9 {
            match self.unit() {
                x if x < 0.32 => self.look_around(),
                x if x < 0.45 => self.glance(LEVEL - 0.55),
                x if x < 0.53 => self.glance(LEVEL + 0.35),
                _ => {}
            }
        }
        let far = first || self.unit() < 0.22;
        let hop = roofs.and_then(|r| self.next_roof(g, &r, far).or_else(|| self.next_roof(g, &r, !far)));
        match hop {
            Some((heading, shot)) => {
                self.last = if matches!(shot, Shot::Leap { .. }) && self.unit() < 0.5 { 9 } else { 0 };
                let secs = 1.0 + 0.9 * wrap(heading - g.heading).abs();
                self.next.extend([Shot::Face { heading, tilt: LEVEL - 0.10, secs }, shot]);
            }
            // (Not planned yet, or no way out: later.)
            None => self.look_around(),
        }
    }

    /// The roof to go to, the heading to take for it and the way there.
    fn next_roof(&mut self, g: &GroundCam, roofs: &Rooftops, far: bool) -> Option<(f64, Shot)> {
        let here = DVec3::from(g.dir);
        let at = roofs.place(here);
        let a = DECK as f64 + self.roof.unwrap_or(0.0) + g.altitude;
        let mut all = if far { roofs.perches(at, 260.0, 1000.0) } else { roofs.perches(at, 45.0, 230.0) };
        // (Some of them, drawn from the lot.)
        for k in 0..all.len() {
            let other = k + (self.unit() * (all.len() - k) as f64) as usize;
            all.swap(k, other);
        }
        let mut best: Option<(f64, f64, Shot)> = None;
        for p in all.into_iter().take(if far { 14 } else { 30 }) {
            let to = roofs.dir(p.at);
            if self.seen.iter().any(|s| roofs.place(*s).distance(p.at) < 60.0) {
                continue;
            }
            let long = p.at.distance(at) as f64;
            let d: Vec2 = p.at - at;
            let heading = (d.x as f64).atan2(-d.y as f64);
            let b = p.high as f64 + EYE;
            let between = roofs.between(at, p.at);
            let over = p.high as f64 - DECK as f64;
            let shot = if far {
                let cruise = between.iter().map(|o| o.1 as f64).fold(a.max(b), f64::max) + 14.0;
                if cruise - a.max(b) > 330.0 {
                    continue;
                }
                Shot::Soar { to, over, cruise, look: 0.0, secs: 7.5 + long / 75.0 + (cruise - a.min(b)) / 60.0 }
            } else {
                let high = swing(&between, a, b).max(5.0 + long * 0.07);
                if high > 26.0 + long * 0.22 || (b - a).abs() > 20.0 + long * 0.45 {
                    continue;
                }
                Shot::Leap { to, over, high, look: 0.0, secs: 1.5 + long / 60.0 + high.sqrt() * 0.13 }
            };
            let (look, fine) = roofs.view(p.at, b as f32, heading as f32);
            // Rather open and high places, and on ahead.
            let score = 2.0 * fine as f64 + (over / 300.0).clamp(-0.4, 0.6) - 0.25 * wrap(heading - g.heading).abs() + 0.3 * self.unit();
            if fine < 0.5 || best.as_ref().is_some_and(|b| b.0 >= score) {
                continue;
            }
            let shot = match shot {
                Shot::Leap { to, over, high, secs, .. } => Shot::Leap { to, over, high, look: look as f64, secs },
                Shot::Soar { to, over, cruise, secs, .. } => Shot::Soar { to, over, cruise, look: look as f64, secs },
                other => other,
            };
            best = Some((score, heading, shot));
        }
        best.map(|(_, heading, shot)| (heading, shot))
    }

    /// What to do next from orbit. `lands`: there is ground to go to; `framing`: the distance at which
    /// the planet shows whole; `noon`: the yaw it is lit from.
    fn circle(&mut self, lands: bool, cam: &Camera, framing: f64, noon: f64) {
        self.beats += 1;
        self.roof = None;
        if lands {
            // Along for a while, then down.
            let near = cam.distance as f64;
            let distance = if near < 1.5 { self.range(1.5, 1.9) } else { near.min(framing) };
            let (yaw, pitch) = (self.side() * self.range(0.45, 0.8), self.range(-0.35, 0.45));
            self.next.extend([Shot::Drift { yaw, pitch, distance, look: [0.0; 2], secs: 10.0 }, Shot::Rest(1.0), Shot::Land]);
            self.beats = 0;
            self.enough = 7 + (self.unit() * 4.0) as u32;
            return;
        }
        // (Round the day side.)
        let off = |yaw: f64| wrap(cam.yaw as f64 + yaw - noon).abs();
        let day = |yaw: f64| if off(yaw) > 1.0 && off(-yaw) < off(yaw) { -yaw } else { yaw };
        let (yaw, pitch) = (day(self.side() * self.range(0.5, 1.1)), self.range(-0.45, 0.55));
        let rest = self.range(2.0, 4.0);
        match self.pick(3) {
            // The whole of it, from another side.
            0 => {
                let distance = framing * self.range(0.75, 1.25);
                self.next.push_back(Shot::Drift { yaw, pitch, distance, look: [0.0; 2], secs: 15.0 });
            }
            // Close by, along the edge: the gaze up to where the ground meets space.
            1 => {
                let distance = self.range(1.35, 1.7).min(framing);
                let limb = (1.0 / distance).asin();
                let look = [0.0, limb * self.range(0.65, 0.85)];
                let on = if off(yaw * 1.7) > 1.25 { -0.7 * yaw } else { 0.7 * yaw };
                self.next.extend([Shot::Drift { yaw, pitch, distance, look, secs: 16.0 }, Shot::Rest(rest), Shot::Drift { yaw: on, pitch: pitch * 0.6, distance, look, secs: 15.0 }]);
            }
            // A look to one side, then to the other.
            _ => {
                let (d, p) = ((cam.distance as f64).clamp(framing * 0.6, framing * 1.6), cam.pitch as f64);
                let s = self.side() * 0.6 * (1.0 / d).min(1.0).asin().max(0.12);
                let to = |look, yaw, secs| Shot::Drift { yaw, pitch: p, distance: d, look: [look, 0.0], secs };
                self.next.extend([to(s, 0.05, 6.0), Shot::Rest(rest), to(-s, -0.05, 8.0), Shot::Rest(rest * 0.8), to(0.0, 0.0, 6.0)]);
            }
        }
        self.next.push_back(Shot::Rest(rest));
    }

    fn begin(&mut self, shot: Shot, ground: Option<GroundCam>, cam: &Camera) {
        self.shot = shot;
        (self.t, self.done) = (0.0, 0.0);
        self.from = ground;
        self.orbit = *cam;
        self.roof_from = self.roof.unwrap_or(0.0);
    }
}

impl App {
    /// Begins the contemplative mode, or ends it.
    pub(crate) fn toggle_contemplation(&mut self, ctx: &egui::Context) {
        if self.contemplation.is_some() {
            return self.end_contemplation(ctx);
        }
        if self.mode != Mode::Planet {
            self.notice = Some(("Ouvre d'abord une planète pour la contempler".into(), 4.0));
            return;
        }
        // (Another walk each time.)
        let seed = self.preset.seed ^ (ctx.input(|i| i.time) * 1000.0) as u32;
        self.contemplation = Some(Contemplation::new(seed, self.bare));
        self.leave_plate();
        self.lean_left = 0.0;
        self.recentring = false;
        self.map.open = false;
        self.set_bare(ctx, true);
    }

    /// Gives the camera back, where it is.
    pub(crate) fn end_contemplation(&mut self, ctx: &egui::Context) {
        let Some(c) = self.contemplation.take() else { return };
        self.descent = None;
        self.renderer.stand_on(None);
        if let Some(g) = &self.view.ground {
            self.lean = g.tilt - GroundCam::natural_tilt(g.altitude);
        }
        if self.bare != c.was_bare {
            self.set_bare(ctx, c.was_bare);
        }
        self.bare_hint = 0.0;
        ctx.request_repaint();
    }

    /// Moves the camera of the contemplative mode on by a frame.
    pub(crate) fn contemplate(&mut self, ctx: &egui::Context) {
        if self.contemplation.is_none() {
            return;
        }
        let touched = ctx.input(|i| i.pointer.any_down() || i.smooth_scroll_delta != egui::Vec2::ZERO || i.zoom_delta() != 1.0) || crate::travel_keys(ctx).is_some();
        if touched || self.mode != Mode::Planet {
            return self.end_contemplation(ctx);
        }
        ctx.request_repaint();
        ctx.set_cursor_icon(egui::CursorIcon::None);
        // The world first, and what already has the camera.
        if self.planet.is_none() || self.dirty || self.flight.is_some() || self.descent.is_some() || self.set_down {
            return;
        }
        let mut c = self.contemplation.take().expect("contemplation");
        let dt = ctx.input(|i| i.stable_dt).min(0.05) as f64;
        c.t += dt;
        let over = if self.view.ground.is_some() { self.contemplate_ground(&mut c, dt) } else { self.contemplate_orbit(&mut c) };
        if over {
            if c.next.is_empty() {
                match self.view.ground {
                    Some(g) if self.preset.is_city_world() => {
                        if g.altitude > 1200.0 && c.roof.is_none() {
                            // (Taken up in full flight.)
                            c.next.push_back(Shot::Seek);
                        } else {
                            let roofs = self.renderer.rooftops(g.dir, REACH);
                            c.stroll(&g, roofs);
                        }
                    }
                    Some(g) => c.roam(g.altitude),
                    None => {
                        let sun = self.preset.star.direction;
                        let lands = planetgen_render::can_land(&self.preset) && !c.afloat;
                        c.circle(lands, &self.view.camera, framing_distance(&self.preset) as f64, (sun[0] as f64).atan2(sun[2] as f64));
                    }
                }
            }
            let shot = c.next.pop_front().unwrap_or(Shot::Rest(1.0));
            let ground = self.view.ground.map(|g| GroundCam { altitude: g.altitude - c.lift, ..g });
            c.begin(shot, ground, &self.view.camera);
        }
        self.renderer.stand_on(c.roof.filter(|_| self.view.ground.is_some()));
        self.contemplation = Some(c);
    }

    /// What the camera is at, for the tests.
    pub(crate) fn contemplating(&self) -> String {
        let c = self.contemplation.as_ref().map(|c| format!("{:?}, toit {:?}, geste {}", c.shot, c.roof, c.beats));
        format!("{}, altitude {:.1?}, à vide {:.1}", c.unwrap_or_default(), self.view.ground.map(|g| g.altitude), self.renderer.ground_adrift())
    }

    /// Over the ground; true once the shot is over.
    fn contemplate_ground(&mut self, c: &mut Contemplation, dt: f64) -> bool {
        let Some(mut g) = self.view.ground else { return true };
        g.altitude -= c.lift;
        let from = c.from.unwrap_or(g);
        let p = &self.preset;
        let t = c.t;
        let turn = |to: f64, k: f64| from.heading + wrap(to - from.heading) * k;
        // How far along a shot of so many seconds is, and by how much more than at the last frame.
        let done = c.done;
        let over = match c.shot.clone() {
            // (Not where nothing stands after all.)
            Shot::Rest(secs) => t >= secs || c.roof.is_some() && self.renderer.ground_adrift() > 0.6,
            Shot::Look { by, tilt, secs } => {
                let k = smooth(t / secs);
                (g.heading, g.tilt) = (from.heading + by * k, mix(from.tilt, tilt, k));
                t >= secs
            }
            Shot::Face { heading, tilt, secs } => {
                let k = smooth(t / secs);
                (g.heading, g.tilt) = (turn(heading, k), mix(from.tilt, tilt, k));
                t >= secs
            }
            Shot::Walk { long, bend, secs } => {
                // Off gently, an even pace, and to a stop.
                let ramp = |x: f64| { let e = 0.18; let x = x.clamp(0.0, 1.0); let s = |x: f64| if x < e { x * x / (2.0 * e) } else { x - e / 2.0 }; (if x > 1.0 - e { 1.0 - e - s(1.0 - x) } else { s(x) }) / (1.0 - e) };
                let k = ramp(t / secs);
                g.heading += bend * (k - done);
                g.glide(p, 0.0, long * (k - done));
                // The step, hardly felt.
                let pace = (smooth(t / 1.5) * smooth((secs - t) / 1.5)).clamp(0.0, 1.0);
                g.altitude = from.altitude + 0.022 * pace * (1.0 - (t * TAU * 1.7).cos());
                g.tilt = mix(from.tilt, LEVEL, smooth(t / 2.0));
                c.done = k;
                t >= secs
            }
            Shot::Bound { long, high, secs } => {
                let k = spring(t / secs);
                g.glide(p, 0.0, long * (k - done));
                g.altitude = LOWEST + (from.altitude - LOWEST) * (1.0 - k) + 4.0 * high * k * (1.0 - k);
                g.tilt = from.tilt - 0.10 * (PI * k).sin();
                c.done = k;
                t >= secs
            }
            Shot::Leap { to, over, high, look, secs } => {
                let k = spring(t / secs);
                let roof = mix(c.roof_from, over, k);
                c.roof = Some(roof);
                g.dir = way(from.dir.into(), to, k).to_array();
                g.altitude = mix(from.altitude, EYE, k) + 4.0 * high * k * (1.0 - k);
                g.heading = turn(look, smooth((t / secs - 0.35) / 0.65));
                g.tilt = mix(from.tilt, LEVEL, k) - 0.16 * (PI * k).sin();
                if t >= secs {
                    c.alight(to);
                }
                t >= secs
            }
            Shot::Soar { to, over, cruise, look, secs } => {
                let deck = DECK as f64;
                let x = t / secs;
                let (k, eye) = soar(x, deck + c.roof_from + from.altitude, cruise, deck + over + EYE);
                let roof = mix(c.roof_from, over, k);
                c.roof = Some(roof);
                g.dir = way(from.dir.into(), to, k).to_array();
                g.altitude = (eye - deck - roof).max(1.0);
                g.heading = turn(look, smooth((x - 0.58) / 0.42));
                g.tilt = mix(from.tilt, LEVEL, smooth(x)) - 0.34 * (PI * smooth(x)).sin();
                if t >= secs {
                    c.alight(to);
                }
                t >= secs
            }
            Shot::Glide { long, up, bend, secs } => {
                let k = smooth((t / secs - 0.10) / 0.90);
                g.heading += bend * (k - done);
                g.glide(p, 0.0, long * (k - done));
                g.altitude = (from.altitude.ln() + (up / from.altitude).ln() * smooth(t / (secs * 0.42))).exp();
                g.tilt = mix(from.tilt, GroundCam::natural_tilt(up) + 0.06, smooth(t / (secs * 0.5)));
                c.done = k;
                t >= secs
            }
            Shot::Seek => {
                if g.altitude > 1500.0 {
                    // From high up, as "Se poser" does, straight below.
                    self.descent = Some(crate::landing::Descent::to(g.dir.into(), g.heading));
                    return true;
                }
                // The gaze wanders meanwhile, and comes back to rest.
                g.heading = from.heading + 0.10 * (1.0 - (t * 0.7).cos());
                let place = self.renderer.ground_standing().map(DVec3::from).filter(|_| t > 2.0);
                let here = DVec3::from(g.dir);
                let place = place.or_else(|| (t > 9.0 && self.renderer.ground_elevation() > 2.0).then_some(here));
                if let Some(to) = place {
                    let long = to.distance(here) * planetgen_render::radius(p);
                    c.next.clear();
                    c.next.push_back(Shot::Alight { to, secs: 5.0 + long / 60.0 + (g.altitude / LOWEST).ln() * 0.7 });
                } else if t > 9.0 {
                    // Water all round.
                    c.next.clear();
                    c.next.push_back(Shot::Leave);
                }
                t > 9.0 || place.is_some()
            }
            Shot::Alight { to, secs } => {
                let k = smooth(t / secs);
                g.dir = way(from.dir.into(), to, smooth(t / (secs * 0.85))).to_array();
                g.altitude = (from.altitude.ln() + (LOWEST / from.altitude).ln() * k).exp();
                g.tilt = mix(from.tilt, LEVEL, k);
                t >= secs
            }
            Shot::Leave => {
                // (The altitude counts from the deck again, little by little, then from the ground.)
                c.roof = c.roof.filter(|_| g.altitude < 3000.0).map(|_| c.roof_from * (1.0 - smooth(t / 6.0)));
                let lean = from.tilt - GroundCam::natural_tilt(from.altitude);
                self.lean = lean * (1.0 - smooth(t / 5.0));
                let low = g.rise(p, &self.view, (dt * 1.35 * smooth(t / 3.5)).exp(), &mut self.lean);
                if !low {
                    let cam = &mut self.view.camera;
                    (cam.yaw, cam.pitch, cam.distance) = g.to_orbit(p, &planetgen_render::View { camera: *cam, ..self.view });
                    self.view.ground = None;
                    self.lean = 0.0;
                    c.next.clear();
                    return true;
                }
                false
            }
            // (Those are for orbit.)
            Shot::Drift { .. } | Shot::Land => true,
        };
        // In flight the camera follows the lie of the land, not each cliff, nor the relief growing finer.
        let ground = self.renderer.ground_elevation();
        let high = smooth((g.altitude - 8.0) / 40.0);
        let [at, speed] = c.lie.unwrap_or([ground, 0.0]);
        let quick = mix(9.0, 1.5, high);
        let speed = speed + (quick * quick * (ground - at) - 2.0 * quick * speed) * dt;
        let at = at + speed * dt;
        c.lie = Some([at, speed]);
        c.lift = if c.roof.is_some() || matches!(c.shot, Shot::Leave) { c.lift * (-dt * 2.0).exp() } else { ((at - ground) * high).max(-0.6 * g.altitude) };
        g.altitude += c.lift;
        self.view.ground = Some(g);
        over
    }

    /// From orbit; true once the shot is over.
    fn contemplate_orbit(&mut self, c: &mut Contemplation) -> bool {
        match c.shot.clone() {
            Shot::Rest(secs) => c.t >= secs,
            Shot::Drift { yaw, pitch, distance, look, secs } => {
                let k = smooth(c.t / secs);
                let (cam, from) = (&mut self.view.camera, &c.orbit);
                cam.gaze = None;
                // (The sky may turn it too: only what is ours is added.)
                cam.yaw += (yaw * (k - c.done)) as f32;
                cam.pitch = mix(from.pitch as f64, pitch, k).clamp(-1.5, 1.5) as f32;
                cam.distance = mix((from.distance as f64).ln(), distance.ln(), k).exp() as f32;
                for a in 0..2 {
                    cam.look[a] = mix(from.look[a] as f64, look[a], k) as f32;
                    cam.slide[a] = from.slide[a] * (1.0 - k) as f32;
                }
                c.done = k;
                if c.t >= secs && look == [0.0; 2] {
                    cam.recentre();
                }
                c.t >= secs
            }
            Shot::Land => {
                if c.done == 0.0 {
                    (self.set_down, c.done, c.t) = (true, 1.0, 0.0);
                    c.next.clear();
                    (c.lie, c.lift) = (None, 0.0);
                    return false;
                }
                // (Still up here: there is no such place.)
                c.afloat = c.t > 0.5;
                c.afloat
            }
            _ => {
                c.next.clear();
                true
            }
        }
    }
}

impl Contemplation {
    /// On a new roof: remembered, not to come straight back.
    fn alight(&mut self, to: DVec3) {
        self.seen.push_back(to);
        if self.seen.len() > 24 {
            self.seen.pop_front();
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A leap clears what it was told of, from one eye to the other.
    #[test]
    fn leaps_clear_the_roofs() {
        let between: Vec<(f32, f32)> = (0..=40).map(|k| (k as f32 / 40.0, if (12..30).contains(&k) { 140.0 } else { 60.0 })).collect();
        let (a, b) = (122.0, 95.0);
        let h = swing(&between, a, b);
        for &(s, top) in &between[2..39] {
            let s = s as f64;
            assert!(mix(a, b, s) + 4.0 * h * s * (1.0 - s) >= top as f64 + 2.99);
        }
        assert!(h < 60.0, "{h}");
    }

    /// Up before it goes, and down only once there.
    #[test]
    fn soaring_is_smooth_and_clear() {
        let (a, cruise, b) = (92.0, 260.0, 150.0);
        assert!((soar(0.0, a, cruise, b).1 - a).abs() < 1e-9 && (soar(1.0, a, cruise, b).1 - b).abs() < 1e-9);
        let mut last = soar(0.0, a, cruise, b);
        for k in 1..=1000 {
            let now = soar(k as f64 / 1000.0, a, cruise, b);
            assert!(now.0 >= last.0 && now.0 - last.0 < 0.004 && (now.1 - last.1).abs() < 1.8, "{k}: {last:?} {now:?}");
            if now.0 > 0.02 && now.0 < 0.98 {
                assert!(now.1 > cruise - 16.0, "{k}: {now:?}");
            }
            last = now;
        }
    }
}
