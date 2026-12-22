//! The planet editor inside its system: the star, the other worlds and the moons around the
//! body being edited, where the system's clock puts them, drawn over the 3D view; the
//! season and the light that its orbit gives; the shadows they cast on one another.
//!
//! Frames: the system has its reference plane in x, y and z up (AU); the renderer has y up
//! and keeps the star in the direction the preset gives (`Preset::star.direction`, which the
//! generation reads: it is never changed here). So the system is turned about y until the
//! star stands at that azimuth, then nudged up to it. Turned that way, the planet's axis
//! leans exactly as in the system when the season is the star's azimuth seen from the
//! planet: the season comes from the orbit, and the moons go round in the equator's plane.

use eframe::egui::{self, Align2, Color32, FontId, Mesh, Painter, Pos2, Rect, Shape, Stroke, pos2, vec2};
use glam::{DQuat, DVec3, Vec3};
use planetgen_core::{AU_KM, Preset, Role, StarSystem};
use planetgen_render::{Camera, Eclipse, StarView};

use crate::system_view::{Thumbs, alpha, body_color, star_tint};

/// A body of the system as seen from the edited one.
pub struct SkyBody {
    pub id: u32,
    pub name: String,
    /// Centre, render frame, in radii of the edited body.
    pub pos: DVec3,
    /// Radius, in radii of the edited body.
    pub radius: f64,
    pub color: Color32,
    pub star: bool,
    /// Pointed out by a dot and its name however small it looks: the star, the worlds, the
    /// edited body's own moons (another world's moons would only crowd it).
    pub mark: bool,
}

/// Where everything stands at one moment of the system's clock.
pub struct Sky {
    pub bodies: Vec<SkyBody>,
    /// Direction to the star (render frame, unit).
    pub sun: DVec3,
    /// Angular radius of the star, radians.
    pub star_radius: f64,
    /// The season the orbit gives, degrees.
    pub season: f32,
    /// The light over its value at the mean distance (an eccentric orbit swells and fades it).
    pub light: f32,
    pub eclipse: Eclipse,
    /// Linear colour of the star's light, its temperature (K).
    star_color: [f32; 3],
    star_kelvin: f32,
    /// Starlight received now (Earth = 1).
    pub insolation: f64,
    /// How the system is turned to stand in the render frame: about y (radians), then nudged.
    pub yaw: f64,
    nudge: DQuat,
    /// Radius of the edited body, km.
    r_km: f64,
}

/// The edited body's way round its star, at one moment.
pub struct Motion {
    /// Where it is heading (render frame, unit).
    pub dir: DVec3,
    /// Speed on the orbit, km/s, and in radii of the edited body per second.
    pub km_s: f64,
    pub radii_s: f64,
    /// Length of the year, days.
    pub year: f64,
    /// The orbit behind and ahead: points (render frame, radii) and share of the year away.
    behind: Vec<(DVec3, f32)>,
    ahead: Vec<(DVec3, f32)>,
}

/// The camera's projection onto the view.
struct Lens {
    eye: DVec3,
    fwd: DVec3,
    right: DVec3,
    up: DVec3,
    tan_half: f64,
    rect: Rect,
}

impl Lens {
    fn new(cam: &Camera, rect: Rect) -> Lens {
        let eye = cam.eye().as_dvec3();
        let fwd = (-eye).normalize();
        let right = fwd.cross(DVec3::Y).normalize_or(DVec3::X);
        Lens { eye, fwd, right, up: right.cross(fwd), tan_half: (cam.fov_y as f64 * 0.5).tan(), rect }
    }

    fn project(&self, p: DVec3) -> Option<Pos2> {
        let d = p - self.eye;
        let z = d.dot(self.fwd);
        if z <= 1e-3 {
            return None;
        }
        let k = self.rect.height() as f64 * 0.5 / (z * self.tan_half);
        let c = self.rect.center();
        Some(pos2(c.x + (d.dot(self.right) * k) as f32, c.y - (d.dot(self.up) * k) as f32))
    }

    /// Hidden behind the planet (its air included), or inside it?
    fn hidden(&self, p: DVec3) -> bool {
        let d = p - self.eye;
        let len = d.length();
        let b = self.eye.dot(d / len);
        let h = b * b - (self.eye.length_squared() - 1.02 * 1.02);
        h > 0.0 && {
            let t = -b - h.sqrt();
            t > 0.0 && t < len
        }
    }
}

fn to_render(p: [f64; 3]) -> DVec3 {
    DVec3::new(p[0], p[2], -p[1])
}

/// Azimuth about y, as the renderer counts it (`axis_lean`): (−sin a, 0, cos a).
fn azimuth(v: DVec3) -> f64 {
    if v.x.abs() + v.z.abs() < 1e-12 { 0.0 } else { (-v.x).atan2(v.z) }
}

fn yrot(v: DVec3, a: f64) -> DVec3 {
    let (s, c) = a.sin_cos();
    DVec3::new(c * v.x - s * v.z, v.y, s * v.x + c * v.z)
}

/// Share of a star's disc (angular radius `rs`) still seen past a body of angular radius
/// `ro`, `sep` radians away from it (as `eclipse` in common.wgsl).
fn uncovered(rs: f64, ro: f64, sep: f64) -> f64 {
    let full = (ro * ro / (rs * rs).max(1e-12)).min(1.0);
    let (a, b) = ((ro - rs).abs(), ro + rs);
    let t = ((sep - a) / (b - a).max(1e-12)).clamp(0.0, 1.0);
    let s = t * t * (3.0 - 2.0 * t);
    1.0 - full * s.mul_add(-1.0, 1.0)
}

impl Sky {
    /// The sky of body `id` after `days`, for the preset being edited.
    pub fn compute(sys: &StarSystem, id: u32, days: f64, preset: &Preset) -> Option<Sky> {
        let me = sys.body(id)?;
        if me.role == Role::Star || preset.stellar.enabled {
            return None;
        }
        let r_km = me.info.radius_km.max(1.0);
        let here = sys.position(id, days);
        let rel = |q: [f64; 3]| to_render([q[0] - here[0], q[1] - here[1], q[2] - here[2]]) * (AU_KM / r_km);
        let to_star = rel([0.0; 3]);
        let s0 = Vec3::from(preset.star.direction).normalize_or(Vec3::Z).as_dvec3();
        let yaw = azimuth(s0) - azimuth(to_star);
        let nudge = DQuat::from_rotation_arc(yrot(to_star, yaw).normalize(), s0);
        let place = |v: DVec3| nudge * yrot(v, yaw);

        let star = sys.star_body();
        let dist_star = to_star.length();
        let star_r = star.info.radius_km / r_km;
        let star_radius = (star_r / dist_star).clamp(1e-6, 1.0).asin();

        // A moon goes round the star with its planet.
        let around = me.parent.and_then(|h| sys.body(h)).filter(|_| me.role == Role::Moon).unwrap_or(me);
        let p = sys.position(around.id, days);
        let r = (p[0] * p[0] + p[1] * p[1] + p[2] * p[2]).sqrt().max(1e-9);
        // As the system softens it: insolation^0.35.
        let light = ((around.orbit.a / r).powi(2)).powf(0.35) as f32;

        let mut bodies = Vec::new();
        for b in &sys.bodies {
            if b.id == id {
                continue;
            }
            let is_star = b.role == Role::Star;
            let color = if is_star { star_tint(sys) } else { body_color(&b.preset) };
            bodies.push(SkyBody {
                id: b.id,
                name: b.name.clone(),
                pos: place(rel(sys.position(b.id, days))),
                radius: b.info.radius_km / r_km,
                color,
                star: is_star,
                mark: b.role != Role::Moon || b.parent == Some(id) || (me.role == Role::Moon && b.parent == me.parent),
            });
        }

        // The bodies that can hide the star: on its side, the largest in the sky first.
        let sun = s0;
        let mut shade: Vec<&SkyBody> = bodies.iter().filter(|b| !b.star && b.pos.dot(sun) > 0.0).collect();
        shade.sort_by(|a, b| (b.radius / b.pos.length()).total_cmp(&(a.radius / a.pos.length())));
        let mut eclipse = Eclipse { star_radius: star_radius as f32, ..Default::default() };
        for b in shade.into_iter().take(4) {
            // Only one that the star's shadow cone could bring over the planet.
            let along = b.pos.dot(sun);
            let off = (b.pos - sun * along).length();
            if off > 1.0 + b.radius + along * star_radius.tan() * 1.05 {
                continue;
            }
            let k = eclipse.count as usize;
            eclipse.bodies[k] = [b.pos.x as f32, b.pos.y as f32, b.pos.z as f32, b.radius as f32];
            eclipse.count += 1;
        }

        Some(Sky {
            bodies,
            sun,
            star_radius,
            season: (-azimuth(to_star)).to_degrees().rem_euclid(360.0) as f32,
            light,
            eclipse,
            star_color: sys.star.color,
            star_kelvin: sys.star.temperature as f32,
            insolation: sys.star.luminosity / (dist_star * r_km / AU_KM).powi(2).max(1e-12),
            yaw,
            nudge,
            r_km,
        })
    }

    /// The way of body `id` round its star after `days` (a moon goes with its planet).
    pub fn motion(&self, sys: &StarSystem, id: u32, days: f64) -> Option<Motion> {
        let me = sys.body(id)?;
        let around = me.parent.and_then(|h| sys.body(h)).filter(|_| me.role == Role::Moon).unwrap_or(me);
        let year = around.info.period_days.max(1e-6);
        let at = |d: f64| DVec3::from(around.orbit.position(year, d)) * AU_KM;
        let turn = |v: DVec3| self.nudge * yrot(to_render(v.to_array()), self.yaw);
        let here = at(days);
        let h = year * 1e-6;
        let v = (at(days + h) - at(days - h)) / (2.0 * h * 86400.0);
        let km_s = v.length();
        if km_s < 1e-9 {
            return None;
        }
        // Points close together near the body, where the line passes by the camera, then
        // evenly along the orbit.
        let way = |sign: f64| {
            let mut pts = Vec::new();
            let mut t = 1.03 * self.r_km / km_s / 86400.0;
            while t < year * 0.5 {
                pts.push((turn(at(days + sign * t) - here) / self.r_km, (t / year) as f32));
                t += (t * 0.06).min(year / 240.0);
            }
            pts.push((turn(at(days + sign * year * 0.5) - here) / self.r_km, 0.5));
            pts
        };
        Some(Motion { dir: turn(v).normalize(), km_s, radii_s: km_s / self.r_km, year, behind: way(-1.0), ahead: way(1.0) })
    }

    /// The body's movement round its star, over the planet's image: its orbit, the part just
    /// travelled brighter, and fine dust at rest in space that it goes through. `flow` is how
    /// far the dust has gone past (`dust_step`), `rate` its speed (radii per second).
    pub fn paint_motion(&self, painter: &Painter, rect: Rect, cam: &Camera, m: &Motion, flow: DVec3, rate: f64) {
        let lens = Lens::new(cam, rect);
        let clip = painter.with_clip_rect(rect);
        let near = rect.expand(rect.width());
        let tint = Color32::from_rgb(150, 185, 235);
        for (pts, strength) in [(&m.behind, 0.55f32), (&m.ahead, 0.2)] {
            for w in pts.windows(2) {
                let ((a, _), (b, share)) = (w[0], w[1]);
                let (Some(pa), Some(pb)) = (lens.project(a), lens.project(b)) else { continue };
                if !near.contains(pa) || !near.contains(pb) || lens.hidden(a) || lens.hidden(b) {
                    continue;
                }
                clip.line_segment([pa, pb], Stroke::new(1.2, alpha(tint, strength * (1.0 - 1.5 * share).max(0.15))));
            }
        }
        // An arrowhead on the way ahead.
        let side = m.dir.cross(lens.eye).normalize_or(DVec3::Y) * 0.05;
        let (tip, tail) = (m.dir * 1.5, m.dir * 1.4);
        if !lens.hidden(tip) {
            for s in [side, -side] {
                if let (Some(a), Some(b)) = (lens.project(tip), lens.project(tail + s)) {
                    clip.line_segment([a, b], Stroke::new(1.4, alpha(tint, 0.6)));
                }
            }
        }
        if rate <= 0.0 {
            return;
        }
        // The dust: a box of grains round the planet, repeated as it goes by.
        let half = cam.distance as f64 * 1.3;
        let wrap = |x: f64| (x + 0.5).rem_euclid(1.0) - 0.5;
        let streak = m.dir * (rate * 0.09).max(half * 0.002);
        let show = (rate / (half * 0.05)).min(1.0) as f32;
        for i in 1..=170u32 {
            // Evenly spread without a pattern (R3 sequence).
            let k = i as f64;
            let g = DVec3::new(k * 0.819_172_513_4, k * 0.671_043_606_7, k * 0.549_700_477_9) - flow / (2.0 * half);
            let u = DVec3::new(wrap(g.x), wrap(g.y), wrap(g.z));
            let p = yrot(u * 2.0 * half, self.yaw);
            let dist = (p - lens.eye).length();
            // Gone before the box's faces, and before it comes too near the eye.
            let edge = (1.0 - 2.0 * u.abs().max_element()) * 5.0;
            let a = edge.min((dist / half - 0.12) * 6.0).clamp(0.0, 1.0) as f32 * show * (0.2 + 0.3 * (k * 0.618_034).fract() as f32);
            let q = p + streak;
            if a < 0.01 || p.length() < 1.05 || lens.hidden(p) || lens.hidden(q) {
                continue;
            }
            let (Some(pa), Some(pb)) = (lens.project(p), lens.project(q)) else { continue };
            clip.line_segment([pa, pb], Stroke::new(1.0, alpha(Color32::from_rgb(205, 215, 235), a)));
        }
    }

    /// The dust's speed past the planet (radii per second) at `sim_speed`: the true one while
    /// the eye can follow it, then levelling off; and its step over `dt` seconds.
    pub fn dust_step(&self, m: &Motion, sim_speed: f64, distance: f64, dt: f64) -> (f64, DVec3) {
        let most = distance * 0.7;
        let rate = most * (1.0 - (-m.radii_s * sim_speed / most).exp());
        (rate, yrot(m.dir, -self.yaw) * rate * dt)
    }

    /// The next moment, after `from` (days), when a body's shadow falls on the edited one or
    /// the edited one's shadow on a body: its day and what happens, within `horizon` days.
    pub fn next_eclipse(sys: &StarSystem, id: u32, from: f64, horizon: f64, preset: &Preset) -> Option<(f64, String)> {
        let me = sys.body(id)?;
        let r_km = me.info.radius_km.max(1.0);
        // Steps short enough not to jump over a shadow: a fraction of the time the nearest
        // bodies take to cross the planet's width.
        let mut step = horizon / 2000.0;
        let near = sys.bodies.iter().filter(|b| b.role == Role::Moon && (b.parent == Some(id) || me.parent == Some(b.id) || b.parent == me.parent && me.role == Role::Moon));
        for b in near.chain(me.parent.and_then(|h| sys.body(h)).filter(|_| me.role == Role::Moon)) {
            let (a, period) = if b.parent == Some(id) || b.parent == me.parent { (b.orbit.a, b.info.period_days) } else { (me.orbit.a, me.info.period_days) };
            let cross = period * (2.0 * (r_km + b.info.radius_km) / AU_KM) / (std::f64::consts::TAU * a.max(1e-12));
            step = step.min(cross / 4.0);
        }
        let step = step.max(horizon / 400_000.0);
        let event = |d: f64| -> Option<String> {
            let sky = Sky::compute(sys, id, d, preset)?;
            for b in sky.bodies.iter().filter(|b| !b.star) {
                let along = b.pos.dot(sky.sun);
                let off = (b.pos - sky.sun * along).length();
                if along > 0.0 && off < 1.0 && b.radius / along > sky.star_radius * 0.05 {
                    return Some(format!("l'ombre de {} sur la planète", b.name));
                }
                if along < 0.0 && off < 1.0 + b.radius * 0.5 && along > -1e5 {
                    return Some(format!("{} dans l'ombre de la planète", b.name));
                }
            }
            None
        };
        // Start past any eclipse going on now.
        let mut d = from;
        while d < from + horizon && event(d).is_some() {
            d += step;
        }
        while d < from + horizon {
            d += step;
            if let Some(what) = event(d) {
                // Into the middle of it.
                let mut end = d;
                while end - d < horizon && event(end + step).is_some() {
                    end += step;
                }
                let mid = (d + end) * 0.5;
                return Some((mid, event(mid).unwrap_or(what)));
            }
        }
        None
    }

    /// Light reaching a point of a body (render frame) past the edited planet (radius 1,
    /// centre 0) and the other bodies: their shadows.
    fn sunlight(&self, p: DVec3, skip: u32) -> f64 {
        let mut lit = 1.0;
        let mut occ = |c: DVec3, r: f64| {
            let d = c - p;
            let dist = d.length();
            if dist <= r || d.dot(self.sun) <= 0.0 {
                return;
            }
            let dn = d / dist;
            let ro = (r / dist).clamp(0.0, 1.0).asin();
            let sep = dn.cross(self.sun).length().atan2(dn.dot(self.sun));
            lit *= uncovered(self.star_radius, ro, sep);
        };
        occ(DVec3::ZERO, 1.0);
        for b in self.bodies.iter().filter(|b| !b.star && b.id != skip) {
            occ(b.pos, b.radius);
        }
        lit
    }

    /// The star for the renderer, as this camera sees it. `intensity` is the light the planet
    /// receives in the editor: the glare follows it, and through it the star's luminosity and
    /// distance (softened as `star_intensity` does, but without its floor: from afar the star
    /// is only a bright point).
    pub fn star_view(&self, cam: &Camera, intensity: f32, flares: bool) -> Option<StarView> {
        let star = self.bodies.iter().find(|b| b.star)?;
        let eye = cam.eye().as_dvec3();
        let to = star.pos - eye;
        let dist = to.length();
        let dir = to / dist;
        let radius = (star.radius / dist).clamp(0.0, 1.0).asin();
        let past = |c: DVec3, r: f64| {
            let d = c - eye;
            let len = d.length();
            if len <= r || len >= dist || d.dot(dir) <= 0.0 {
                return 1.0;
            }
            let dn = d / len;
            uncovered(radius, (r / len).asin(), dn.cross(dir).length().atan2(dn.dot(dir)))
        };
        let above_limb = past(DVec3::ZERO, 1.0);
        let visible = self.bodies.iter().filter(|b| !b.star).fold(above_limb, |v, b| v * past(b.pos, b.radius));
        // What the user changed of the light, over what the distance gives.
        let own = intensity / planetgen_core::star_intensity(self.insolation);
        Some(StarView {
            direction: dir.as_vec3().to_array(),
            radius: radius as f32,
            color: self.star_color,
            temperature: self.star_kelvin,
            glare: self.insolation.powf(0.35).min(12.0) as f32 * own,
            visible: visible as f32,
            above_limb: above_limb as f32,
            flares,
        })
    }

    /// `names`: a dot and a name on every world, those out of the frame on its edge (clear of
    /// `avoid`, the medallion).
    ///
    /// Draws the sky over the planet's image (which has the star, `star_view`): the worlds
    /// and the moons, lit from the star, in the planet's shadow when they pass into it. Returns the body under the
    /// pointer, if any.
    #[allow(clippy::too_many_arguments)]
    pub fn paint(&self, painter: &Painter, rect: Rect, cam: &Camera, thumbs: &Thumbs, names: bool, ppp: f32, hover: Option<Pos2>, avoid: Option<Rect>) -> Option<u32> {
        let lens = Lens::new(cam, rect);
        let Lens { eye, right, up, tan_half, .. } = lens;
        let half_h = rect.height() as f64 * 0.5;
        let clip = painter.with_clip_rect(rect);
        // Far ones first.
        let mut order: Vec<&SkyBody> = self.bodies.iter().collect();
        order.sort_by(|a, b| (b.pos - eye).length().total_cmp(&(a.pos - eye).length()));
        let mut hovered = None;
        // Names to write: the body, its point, the clearance round it, on the edge or not.
        let mut tags: Vec<(&SkyBody, Pos2, f32, bool)> = Vec::new();
        for b in order {
            let dist = (b.pos - eye).length();
            let px = ((b.radius / dist).clamp(0.0, 1.0).asin() / tan_half * half_h) as f32;
            let at = lens.project(b.pos).filter(|s| rect.expand(px).contains(*s));
            let Some(s) = at else {
                if names && b.mark {
                    tags.push((b, edge_point(&lens, b.pos, avoid), 3.0, true));
                }
                continue;
            };
            if lens.hidden(b.pos) {
                continue;
            }
            if b.star {
                // Already in the picture.
            } else if px < 1.6 {
                // A point of light: its lit share, as a phase.
                let to_eye = (eye - b.pos).normalize();
                let phase = (1.0 + to_eye.dot(self.sun)) * 0.5;
                let lit = self.sunlight(b.pos, b.id) * (0.15 + 0.85 * phase);
                let r = (px * 1.4).clamp(0.7, 1.6);
                clip.circle_filled(s, r, alpha(b.color, (0.35 + 0.65 * lit as f32).min(1.0)));
                if lit > 0.3 && px > 0.4 {
                    clip.circle_filled(s, r * 2.6, alpha(b.color, 0.08 * lit as f32));
                }
            } else {
                self.paint_disc(&clip, b, s, px, eye, right, up, thumbs, ppp);
            }
            let over = hover.is_some_and(|h| h.distance(s) <= px.max(7.0));
            if over {
                hovered = Some(b.id);
            }
            if names && (b.mark || px >= 1.0 || over) {
                if !b.star && px < 3.0 {
                    // Too small to be found by itself: a dot in its colour, ringed.
                    clip.circle_filled(s, 2.2, b.color);
                    clip.circle_stroke(s, 5.0, Stroke::new(0.8, alpha(b.color, 0.55)));
                }
                // The star's name stands clear of its glare.
                let glare = if b.star { 42.0 * (self.insolation.powf(0.175) as f32).min(2.0) } else { 0.0 };
                tags.push((b, s, px.max(5.0) + glare, false));
            }
        }
        // The nearest are named first; a name that finds no room is left out (its dot stays,
        // and pointing at it tells the name).
        let mut taken: Vec<Rect> = avoid.into_iter().collect();
        let font = FontId::proportional(11.0);
        for (b, s, clear, edge) in tags.into_iter().rev() {
            let color = if b.star { Color32::from_rgb(240, 225, 190) } else { Color32::from_rgb(200, 204, 214) };
            let size = clip.layout_no_wrap(b.name.clone(), font.clone(), color).size();
            let (dx, dy) = (clear + 4.0, clear * 0.5);
            // Round the point: right, left, above, below, then a little further up or down.
            let mut spots = vec![
                vec2(dx, -dy - size.y * 0.5),
                vec2(-dx - size.x, -dy - size.y * 0.5),
                vec2(-size.x * 0.5, -clear - 3.0 - size.y),
                vec2(-size.x * 0.5, clear + 3.0),
            ];
            for k in 1..=4 {
                let y = k as f32 * (size.y + 2.0);
                for x in [dx, -dx - size.x] {
                    spots.push(vec2(x, -size.y * 0.5 - y));
                    spots.push(vec2(x, -size.y * 0.5 + y));
                }
            }
            if edge {
                // On the edge the name sits level with its dot: both slide along together.
                spots = (0..=16)
                    .flat_map(|k| {
                        let y = (k / 2 + k % 2) as f32 * (size.y + 3.0) * if k % 2 == 0 { 1.0 } else { -1.0 };
                        [vec2(dx, y - size.y * 0.5), vec2(-dx - size.x, y - size.y * 0.5)]
                    })
                    .collect();
            }
            let inside = rect.shrink(3.0);
            let spot = spots.into_iter().map(|o| Rect::from_min_size(s + o, size)).find(|r| inside.contains_rect(*r) && !taken.iter().any(|t| t.expand(2.0).intersects(*r)));
            if edge {
                let dot = pos2(s.x, spot.map_or(s.y, |r| r.center().y));
                clip.circle_filled(dot, 2.6, alpha(b.color, 0.8));
                if hover.is_some_and(|h| h.distance(dot) <= 7.0) {
                    hovered = Some(b.id);
                }
            }
            if let Some(r) = spot {
                // A shadow under the letters: they stay legible over the planet.
                clip.text(r.min + vec2(1.0, 1.0), Align2::LEFT_TOP, &b.name, font.clone(), alpha(Color32::BLACK, 0.7));
                clip.text(r.min, Align2::LEFT_TOP, &b.name, font.clone(), alpha(color, if edge { 0.6 } else { 0.9 }));
                taken.push(r);
            }
        }
        hovered
    }

    /// A body large enough to have a disc: shaded from the star (its phase), darkened where
    /// the planet's shadow (or another body's) falls on it.
    #[allow(clippy::too_many_arguments)]
    fn paint_disc(&self, painter: &Painter, b: &SkyBody, s: Pos2, px: f32, eye: DVec3, right: DVec3, up: DVec3, thumbs: &Thumbs, ppp: f32) {
        let to_eye = (eye - b.pos).normalize();
        // The disc's own axes, facing the camera.
        let du = (right - to_eye * right.dot(to_eye)).normalize_or(up.cross(to_eye));
        let dv = to_eye.cross(du);
        let tex = thumbs.lit(b.id, px * 2.0 * ppp);
        let mut mesh = match tex {
            Some((t, _)) => Mesh::with_texture(t),
            None => Mesh::default(),
        };
        let fill = tex.map_or(1.0, |(_, f)| f);
        let (rings, segs) = (if px > 30.0 { 14 } else { 7 }, if px > 30.0 { 64 } else { 28 });
        let base = b.color;
        let mut vertex = |u: f64, v: f64| {
            let w = (1.0 - u * u - v * v).max(0.0).sqrt();
            let n = du * u + dv * v + to_eye * w;
            let ndl = n.dot(self.sun);
            let day = ((ndl + 0.04) / 0.12).clamp(0.0, 1.0) * (0.25 + 0.75 * ndl.max(0.0)).powf(0.8);
            let shade = if day > 0.0 { self.sunlight(b.pos + n * b.radius, b.id) } else { 1.0 };
            let k = (0.025 + 0.975 * day * shade) as f32;
            let pos = s + vec2(u as f32, -v as f32) * px;
            let (uv, col) = if tex.is_some() {
                let k8 = (k.powf(1.0 / 2.2) * 255.0) as u8;
                (pos2(0.5 + u as f32 * fill * 0.5, 0.5 - v as f32 * fill * 0.5), Color32::from_rgb(k8, k8, k8))
            } else {
                let m = |c: u8| ((c as f32 / 255.0).powf(2.2) * k).powf(1.0 / 2.2) * 255.0;
                (egui::epaint::WHITE_UV, Color32::from_rgb(m(base.r()) as u8, m(base.g()) as u8, m(base.b()) as u8))
            };
            mesh.vertices.push(egui::epaint::Vertex { pos, uv, color: col });
        };
        vertex(0.0, 0.0);
        for i in 1..=rings {
            let r = i as f64 / rings as f64;
            for j in 0..segs {
                let a = j as f64 / segs as f64 * std::f64::consts::TAU;
                vertex(r * a.cos(), r * a.sin());
            }
        }
        let idx = |i: u32, j: u32| if i == 0 { 0 } else { 1 + (i - 1) * segs + j % segs };
        for i in 0..rings {
            for j in 0..segs {
                if i == 0 {
                    mesh.add_triangle(0, idx(1, j), idx(1, j + 1));
                } else {
                    mesh.add_triangle(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1));
                    mesh.add_triangle(idx(i, j), idx(i + 1, j + 1), idx(i, j + 1));
                }
            }
        }
        painter.add(Shape::mesh(mesh));
        painter.circle_stroke(s, px, Stroke::new(0.6, alpha(Color32::BLACK, 0.35)));
    }
}

/// Where the edge of the view points to a body out of the frame: the way to turn to see it.
fn edge_point(lens: &Lens, p: DVec3, avoid: Option<Rect>) -> Pos2 {
    let d = p - lens.eye;
    let dir = vec2(d.dot(lens.right) as f32, -d.dot(lens.up) as f32);
    let dir = if dir.length() > 1e-9 { dir.normalized() } else { vec2(1.0, 0.0) };
    let half = lens.rect.size() * 0.5 - vec2(10.0, 10.0);
    let k = (half.x / dir.x.abs().max(1e-6)).min(half.y / dir.y.abs().max(1e-6));
    let c = lens.rect.center();
    let mut s = c + dir * k;
    if let Some(a) = avoid.map(|a| a.expand(8.0)).filter(|a| a.contains(s)) {
        // Back towards the centre, out of the medallion.
        let mut t = 1.0;
        while a.contains(s) && t > 0.0 {
            t -= 0.02;
            s = c + dir * k * t;
        }
    }
    s
}
