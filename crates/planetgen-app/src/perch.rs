//! The plates that hover beside the towers of the cities are solid: whoever tries to fly through one
//! sets down on it, walks about on its deck, and flies off again upwards or over its edge. So are the
//! buildings: one bumps into their walls, and lands on any of their roofs.

use glam::DVec3;
use planetgen_render::{FEEL, GroundCam, LOWEST, Plate};

use crate::App;

/// How far around the camera they are looked for, metres.
const REACH: f32 = 700.0;
/// How high over the deck one is in the air again, metres.
const OFF: f64 = 45.0;

/// The least one goes by in a second beside a plate, metres: brisk enough to come over its edge.
const SLOW: f64 = 12.0;

/// How close over a roof one who comes down stands on it, metres; what one walks up or down without leaving it.
const NEAR: f64 = 6.0;
const STEP: f64 = 1.6;

/// What one stands on, or hovers just over.
pub(crate) enum Perch {
    Plate(Plate),
    Roof,
}

/// How far the camera may go in a second near a plate or a wall: slower and slower on the way there, as on the way
/// down to the ground.
fn pace(altitude: f64, away: Option<f64>) -> f64 {
    away.map_or(altitude, |d| altitude.min(SLOW + 2.0 * d))
}

impl App {
    /// The height the pace of the camera goes by: that over the ground, less near a plate or a wall.
    pub(crate) fn low_pace(&self, g: &GroundCam) -> f64 {
        pace(g.altitude, self.solid_away)
    }

    /// What the height of the camera counts from, in words.
    pub(crate) fn over(&self) -> &'static str {
        match self.perch {
            Some(Perch::Plate(_)) => "de la plateforme",
            Some(Perch::Roof) => "du toit",
            None => "du sol",
        }
    }

    /// Back in the air, where the camera is.
    pub(crate) fn leave_plate(&mut self) {
        self.perch = None;
        self.solid_away = None;
        if self.renderer.resting().is_none() {
            return;
        }
        let eye = self.renderer.ground_elevation();
        self.renderer.rest_on(None);
        let drop = eye - self.renderer.ground_elevation();
        if let Some(mut g) = self.view.ground {
            self.recount(&mut g, drop);
            self.view.ground = Some(g);
        }
    }

    /// The altitude counted from elsewhere, `by` metres more, the gaze as it was: the camera then leans back by
    /// itself to how it stands at such a height.
    fn recount(&mut self, g: &mut GroundCam, by: f64) {
        g.altitude = (g.altitude + by).max(LOWEST);
        let lean = g.tilt - g.natural_tilt();
        self.lean_left += lean - self.lean;
        self.lean = lean;
    }

    /// Moves the camera from where it was to `g`, unless a plate or a building is in the way. `down`: it is told to
    /// come down.
    pub(crate) fn meet_solids(&mut self, was: GroundCam, g: &mut GroundCam, dt: f64, down: bool) {
        if self.lean_left != 0.0 {
            let k = if self.lean_left.abs() < 1e-3 { 1.0 } else { 1.0 - (-dt * 3.0).exp() };
            let by = self.lean_left * k;
            self.lean_left -= by;
            self.lean -= by;
            g.lean(self.lean);
        }
        if self.renderer.resting().is_none() {
            // (Gone with the planet.)
            self.perch = None;
        }
        if self.contemplation.is_some() {
            // (It goes its own way, from roof to roof.)
            self.solid_away = None;
            self.renderer.bump(None);
            return;
        }
        self.solid_away = None;
        match self.perch.take() {
            Some(Perch::Plate(plate)) => {
                if self.on_plate(&plate, was, g, dt) {
                    self.perch = Some(Perch::Plate(plate));
                }
                return;
            }
            roof => self.perch = roof,
        }
        if !self.preset.is_city_world() || g.altitude > 2500.0 {
            self.renderer.foot_of(None);
            self.renderer.bump(None);
            return;
        }
        self.meet_plates(was, g);
        if !matches!(self.perch, Some(Perch::Plate(_))) {
            self.meet_walls(was, g, dt, down);
        }
    }

    /// Sets down on a plate that is in the way.
    fn meet_plates(&mut self, was: GroundCam, g: &mut GroundCam) {
        // (The floor of the city is not known yet under one just come into reach, but close enough to go by.)
        let ground = self.renderer.ground_elevation();
        let guess = ground - planetgen_render::DECK as f64;
        let eye = ground + g.altitude;
        let near = self.renderer.plates(g.dir, REACH);
        let nearest = near.iter().map(|l| (l.away(l.place(g.dir.into()), eye - guess - l.lift), l)).min_by(|a, b| a.0.total_cmp(&b.0));
        let Some(foot) = self.renderer.foot_of(nearest.map(|n| n.1)) else { return };
        let (_, plate) = nearest.expect("a plate");
        let (a, b) = (plate.place(was.dir.into()), plate.place(g.dir.into()));
        self.solid_away = Some(plate.away(b, eye - foot));
        let Some(met) = plate.met((a, ground + was.altitude - foot), (b, eye - foot), LOWEST) else { return };
        let Some(to) = plate.free(met) else { return };
        // There: at eye height at once if that is where one is, else up onto it (`on_plate`).
        let deck = foot + plate.deck(to).unwrap_or(0.0);
        g.dir = plate.dir(to).to_array();
        let from = (eye - LOWEST).clamp(deck - 9.0, deck);
        self.renderer.rest_on(Some(from));
        self.recount(g, LOWEST - g.altitude);
        self.perch = Some(Perch::Plate(plate.clone()));
    }

    /// Stops at the walls of the buildings, or goes along them, and sets down on their roofs.
    fn meet_walls(&mut self, was: GroundCam, g: &mut GroundCam, dt: f64, down: bool) {
        let ground = self.renderer.ground_elevation();
        let long = DVec3::from(was.dir).distance(g.dir.into()) * planetgen_render::radius(&self.preset);
        let Some(walls) = self.renderer.walls(&self.preset, was.dir, FEEL + long as f32) else { return };
        let to = walls.place(g.dir.into());
        let went = walls.go(ground + was.altitude - LOWEST, to, ground + g.altitude - LOWEST);
        if went.inside {
            // (Not known to stand there before one was in it.)
            self.renderer.bump(Some(0.0));
            if self.perch.take().is_some() {
                self.off_plate(g);
            }
            return;
        }
        if went.at != to {
            g.dir = walls.dir(went.at).to_array();
        }
        g.altitude = went.feet + LOWEST - ground;
        g.lean(self.lean);
        let clear = walls.clear(went.at, went.feet);
        self.solid_away = [self.solid_away, clear].into_iter().flatten().reduce(f64::min);
        self.renderer.bump(Some(clear.unwrap_or(FEEL as f64).max(0.1)));
        let on = self.perch.is_some();
        // (Under the level of the city there is nothing but its roofs.)
        let low = went.feet < self.renderer.city_level() - 0.01;
        match walls.under(went.at, went.feet) {
            Some(roof) if if on { low || went.feet - roof < OFF } else { went.feet - roof < if down { NEAR } else { 0.2 } || down && g.altitude < LOWEST + 0.3 } => {
                if on && g.altitude < 5.0 && (roof - ground).abs() < STEP {
                    self.renderer.rest_on(Some(ground + (roof - ground) * (1.0 - (-dt * 9.0).exp())));
                } else {
                    let from = roof.min(went.feet);
                    self.renderer.rest_on(Some(from));
                    self.recount(g, ground - from);
                }
                self.perch = Some(Perch::Roof);
            }
            _ if on && !low => {
                self.perch = None;
                self.off_plate(g);
                self.solid_away = clear;
            }
            // (Over a gap, as high as one came to it.)
            _ => {}
        }
    }

    /// On its deck; false once off it.
    fn on_plate(&mut self, plate: &Plate, was: GroundCam, g: &mut GroundCam, dt: f64) -> bool {
        let Some(foot) = self.renderer.foot_of(Some(plate)) else {
            self.off_plate(g);
            return false;
        };
        let (a, b) = (plate.place(was.dir.into()), plate.place(g.dir.into()));
        let mut to = b;
        if g.altitude < 5.0 && plate.taken(b) && !plate.taken(a) {
            // Along the walls, not through them.
            to = [glam::vec2(b.x, a.y), glam::vec2(a.x, b.y)].into_iter().find(|p| !plate.taken(*p)).unwrap_or(a);
            g.dir = plate.dir(to).to_array();
        }
        let Some(deck) = plate.deck(to).filter(|_| g.altitude < OFF) else {
            self.off_plate(g);
            return false;
        };
        let at = self.renderer.resting().unwrap_or(foot + deck);
        let next = at + (foot + deck - at) * (1.0 - (-dt * 9.0).exp());
        self.renderer.rest_on(Some(next));
        true
    }

    fn off_plate(&mut self, g: &mut GroundCam) {
        let from = self.renderer.ground_elevation();
        self.renderer.rest_on(None);
        let by = from - self.renderer.ground_elevation();
        self.recount(g, by);
        // (Off slowly.)
        self.solid_away = Some(0.0);
    }

    /// Whether the plate still has the camera on its way somewhere, for the tests.
    pub(crate) fn plate_state(&self) -> String {
        let g = self.view.ground;
        let eye = self.renderer.ground_elevation() + g.map_or(0.0, |g| g.altitude);
        let at = self.perch.as_ref().zip(g).map(|(p, g)| match p {
            Perch::Plate(plate) => { let q = plate.place(DVec3::from(g.dir)); format!("sur la plateforme, en {:.1} {:.1}", q.x, q.y) }
            Perch::Roof => "sur un toit".into(),
        });
        format!("distance {:.4}, oeil {eye:.2}, altitude {:.2}, inclinaison {:.3}, obstacle à {:?}, {}", self.view.camera.distance, g.map_or(0.0, |g| g.altitude), g.map_or(0.0, |g| g.tilt), self.solid_away.map(|d| d.round()), at.unwrap_or("en l'air".into()))
    }
}
