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
        })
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

    /// Draws the sky over the planet's image (which has the star, `star_view`): the worlds
    /// and the moons, lit from the star, in the planet's shadow when they pass into it. Returns the body under the
    /// pointer, if any.
    pub fn paint(&self, painter: &Painter, rect: Rect, cam: &Camera, thumbs: &Thumbs, names: bool, ppp: f32, hover: Option<Pos2>) -> Option<u32> {
        let eye = cam.eye().as_dvec3();
        let fwd = (-eye).normalize();
        let right = fwd.cross(DVec3::Y).normalize_or(DVec3::X);
        let up = right.cross(fwd);
        let tan_half = (cam.fov_y as f64 * 0.5).tan();
        let aspect = rect.width() as f64 / rect.height().max(1.0) as f64;
        let half_h = rect.height() as f64 * 0.5;
        let project = |p: DVec3| -> Option<(Pos2, f64)> {
            let d = p - eye;
            let z = d.dot(fwd);
            if z <= 1e-9 {
                return None;
            }
            let x = d.dot(right) / (z * tan_half * aspect);
            let y = d.dot(up) / (z * tan_half);
            Some((pos2(rect.center().x + (x * rect.width() as f64 * 0.5) as f32, rect.center().y - (y * half_h) as f32), z))
        };
        // Hidden behind the planet (its air included)?
        let behind_planet = |p: DVec3| -> bool {
            let d = p - eye;
            let len = d.length();
            let rd = d / len;
            let b = eye.dot(rd);
            let c = eye.dot(eye) - 1.02 * 1.02;
            let h = b * b - c;
            h > 0.0 && {
                let t = -b - h.sqrt();
                t > 0.0 && t < len
            }
        };
        let clip = painter.with_clip_rect(rect);
        // Far ones first.
        let mut order: Vec<&SkyBody> = self.bodies.iter().collect();
        order.sort_by(|a, b| (b.pos - eye).length().total_cmp(&(a.pos - eye).length()));
        let mut labels: Vec<Rect> = Vec::new();
        let mut hovered = None;
        let font = FontId::proportional(11.0);
        for b in order {
            let Some((s, _)) = project(b.pos) else { continue };
            let dist = (b.pos - eye).length();
            let px = ((b.radius / dist).clamp(0.0, 1.0).asin() / tan_half * half_h) as f32;
            if !rect.expand(px + 40.0).contains(s) || behind_planet(b.pos) {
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
            let r_hit = px.max(5.0);
            if hover.is_some_and(|h| h.distance(s) <= r_hit) {
                hovered = Some(b.id);
            }
            let show = names && (b.star || px >= 1.0 || hover.is_some_and(|h| h.distance(s) <= r_hit));
            if show {
                let color = if b.star { Color32::from_rgb(240, 225, 190) } else { Color32::from_rgb(200, 204, 214) };
                let size = clip.layout_no_wrap(b.name.clone(), font.clone(), color).size();
                // The star's name stands clear of its glare.
                let off = px.max(3.0) + if b.star { 4.0 + 42.0 * (self.insolation.powf(0.175) as f32).min(2.0) } else { 4.0 };
                let at = Rect::from_min_size(pos2(s.x + off, s.y - off * 0.5 - size.y), size);
                if !labels.iter().any(|l| l.expand(2.0).intersects(at)) {
                    clip.text(at.min, Align2::LEFT_TOP, &b.name, font.clone(), alpha(color, 0.85));
                    labels.push(at);
                }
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
