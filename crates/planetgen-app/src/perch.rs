//! The plates that hover beside the towers of the cities are solid: whoever tries to fly through one
//! sets down on it, walks about on its deck, and flies off again upwards or over its edge.

use glam::DVec3;
use planetgen_render::{GroundCam, LOWEST, Plate};

use crate::App;

/// How far around the camera they are looked for, metres.
const REACH: f32 = 700.0;
/// How high over the deck one is in the air again, metres.
const OFF: f64 = 45.0;

/// The least one goes by in a second beside a plate, metres: brisk enough to come over its edge.
const SLOW: f64 = 12.0;

/// The plate one stands on, or hovers just over.
pub(crate) struct Perch {
    plate: Plate,
}

/// How far the camera may go in a second near a plate: slower and slower on the way there, as on the way
/// down to the ground.
fn pace(altitude: f64, away: Option<f64>) -> f64 {
    away.map_or(altitude, |d| altitude.min(SLOW + 2.0 * d))
}

impl App {
    /// The height the pace of the camera goes by: that over the ground, less near a plate.
    pub(crate) fn low_pace(&self, g: &GroundCam) -> f64 {
        pace(g.altitude, self.plate_away.filter(|_| self.perch.is_none()))
    }

    /// Whether the camera stands on a plate, or hovers over one.
    pub(crate) fn perched(&self) -> bool {
        self.perch.is_some()
    }

    /// Back in the air, where the camera is.
    pub(crate) fn leave_plate(&mut self) {
        self.perch = None;
        self.plate_away = None;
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
        let lean = g.tilt - GroundCam::natural_tilt(g.altitude);
        self.lean_left += lean - self.lean;
        self.lean = lean;
    }

    /// Moves the camera from where it was to `g`, unless a plate is in the way.
    pub(crate) fn meet_plates(&mut self, was: GroundCam, g: &mut GroundCam, dt: f64) {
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
            self.plate_away = None;
            return;
        }
        if let Some(perch) = self.perch.take() {
            if self.on_plate(&perch.plate, was, g, dt) {
                self.perch = Some(perch);
            }
            return;
        }
        self.plate_away = None;
        if !self.preset.is_city_world() || g.altitude > 2500.0 {
            self.renderer.foot_of(None);
            return;
        }
        // (The floor of the city is not known yet under one just come into reach, but close enough to go by.)
        let ground = self.renderer.ground_elevation();
        let guess = ground - planetgen_render::DECK as f64;
        let eye = ground + g.altitude;
        let near = self.renderer.plates(g.dir, REACH);
        let nearest = near.iter().map(|l| (l.away(l.place(g.dir.into()), eye - guess - l.lift), l)).min_by(|a, b| a.0.total_cmp(&b.0));
        let Some(foot) = self.renderer.foot_of(nearest.map(|n| n.1)) else { return };
        let (_, plate) = nearest.expect("a plate");
        let (a, b) = (plate.place(was.dir.into()), plate.place(g.dir.into()));
        self.plate_away = Some(plate.away(b, eye - foot));
        let Some(met) = plate.met((a, ground + was.altitude - foot), (b, eye - foot), LOWEST) else { return };
        let Some(to) = plate.free(met) else { return };
        // There: at eye height at once if that is where one is, else up onto it (`on_plate`).
        let deck = foot + plate.deck(to).unwrap_or(0.0);
        g.dir = plate.dir(to).to_array();
        let from = (eye - LOWEST).clamp(deck - 9.0, deck);
        self.renderer.rest_on(Some(from));
        self.recount(g, LOWEST - g.altitude);
        self.perch = Some(Perch { plate: plate.clone() });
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
        self.plate_away = Some(0.0);
    }

    /// Whether the plate still has the camera on its way somewhere, for the tests.
    pub(crate) fn plate_state(&self) -> String {
        let g = self.view.ground;
        let eye = self.renderer.ground_elevation() + g.map_or(0.0, |g| g.altitude);
        let at = self.perch.as_ref().zip(g).map(|(p, g)| { let q = p.plate.place(DVec3::from(g.dir)); format!("sur la plateforme, en {:.1} {:.1}", q.x, q.y) });
        format!("oeil {eye:.2}, altitude {:.2}, inclinaison {:.3}, plateforme à {:?}, {}", g.map_or(0.0, |g| g.altitude), g.map_or(0.0, |g| g.tilt), self.plate_away.map(|d| d.round()), at.unwrap_or("en l'air".into()))
    }
}
