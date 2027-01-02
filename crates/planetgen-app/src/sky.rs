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
use planetgen_core::{AU_KM, Preset, Rgb, Role, StarSystem, light_color};
use planetgen_render::{Camera, Eclipse, Shine, StarView};

use crate::system_view::{Thumbs, alpha, body_color, tint_of};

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
    /// The planet a moon goes round.
    parent: Option<u32>,
    /// How far it reaches with its rings or its air, in its own radii.
    reach: f64,
}

/// One of the system's stars, as it lights the edited body.
struct Sun {
    id: u32,
    /// Linear colour of its light, its temperature (K).
    color: [f32; 3],
    kelvin: f32,
    /// Its light on the edited body now (Earth = 1), less what another star hides of it.
    flux: f64,
}

/// Where everything stands at one moment of the system's clock.
pub struct Sky {
    pub bodies: Vec<SkyBody>,
    /// Direction to the star (render frame, unit): the main one, when there are several.
    pub sun: DVec3,
    /// Angular radius of the star, radians.
    pub star_radius: f64,
    /// The season the orbit gives, degrees.
    pub season: f32,
    /// The light over its value at the mean distance (an eccentric orbit swells and fades it).
    pub light: f32,
    pub eclipse: Eclipse,
    /// The stars, the main one first: the renderer's sun. It never changes over time, or the
    /// whole sky would jump round.
    suns: Vec<Sun>,
    /// Colour of all their light together, as the system gives it to the body.
    mixed: Rgb,
    /// Whether it gets the very colour of its stars (`light_color`).
    exact: bool,
    /// The point the worlds go round: the star, or the centre of mass of the close pair.
    origin: DVec3,
    /// Starlight received now (Earth = 1), from all the stars.
    pub insolation: f64,
    /// How the system is turned to stand in the render frame: about y (radians), then nudged.
    pub yaw: f64,
    nudge: DQuat,
    /// The main star, that lights the worlds: its centre (render frame) and radius, in radii of
    /// the edited body. The centre of everything when the edited body is that star.
    main: (DVec3, f64),
    /// The edited body is itself a star.
    at_star: bool,
    /// Radius of the edited body, km.
    r_km: f64,
    /// The edited body itself: seen from afar it is a point among the others.
    me: u32,
    my_name: String,
    my_color: Color32,
    my_host: Option<u32>,
}

/// Pictures rendered with the same camera, to lay in depth order: a neighbour in true 3D,
/// and the edited body alone when something stands behind it.
#[derive(Clone, Copy, Default)]
pub struct Layers {
    pub neighbour: Option<(u32, egui::TextureId)>,
    pub body: Option<egui::TextureId>,
}

/// The edited body's way at one moment: a planet's round its star, a moon's round its planet.
pub struct Motion {
    /// Where it is heading (render frame, unit).
    pub dir: DVec3,
    /// Speed on the orbit, km/s.
    pub km_s: f64,
    /// Time of one turn, days, and what it goes round when that is a planet.
    pub period: f64,
    pub around: Option<String>,
    /// Its way through space, round the star whatever it is: direction, radii per second.
    drift: DVec3,
    drift_s: f64,
    /// The orbit behind and ahead: points (render frame, radii) and share of a turn away.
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
    /// Bodies wide enough to hide what lies behind: id, centre, radius.
    solids: Vec<(u32, DVec3, f64)>,
}

impl Lens {
    fn new(cam: &Camera, rect: Rect) -> Lens {
        let eye = cam.eye().as_dvec3();
        let mut fwd = (-eye).normalize();
        let mut right = fwd.cross(DVec3::Y).normalize_or(DVec3::X);
        if !cam.centred() || cam.gaze.is_some() {
            let [f, up] = cam.aim().map(|v| v.as_dvec3());
            fwd = f.normalize();
            right = fwd.cross(up).normalize();
        }
        Lens { eye, fwd, right, up: right.cross(fwd), tan_half: (cam.fov_y as f64 * 0.5).tan(), rect, solids: Vec::new() }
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

    /// Radius on screen, points, of a ball.
    fn size(&self, c: DVec3, r: f64) -> f32 {
        let dist = (c - self.eye).length().max(1e-9);
        let a = (r / dist).clamp(0.0, 1.0).asin().min(1.5);
        (a.tan() / self.tan_half * self.rect.height() as f64 * 0.5) as f32
    }

    /// Hidden behind a body (`but` left aside)?
    fn hidden(&self, p: DVec3, but: u32) -> bool {
        let d = p - self.eye;
        let len = d.length();
        let rd = d / len;
        self.solids.iter().filter(|(id, _, _)| *id != but).any(|&(_, c, r)| {
            let oc = c - self.eye;
            // (Distance to the line of sight by a cross product: precise however far.)
            let off = oc.cross(rd).length_squared();
            off < r * r && {
                let t = oc.dot(rd) - (r * r - off).sqrt();
                t > 0.0 && t < len
            }
        })
    }

    /// A line in space, by its projected ends (cut by the clip rectangle).
    fn segment(&self, painter: &Painter, a: DVec3, b: DVec3, stroke: Stroke) {
        let (Some(pa), Some(pb)) = (self.project(a), self.project(b)) else { return };
        let fits = |p: Pos2| p.x.abs() < 1e5 && p.y.abs() < 1e5;
        if fits(pa) && fits(pb) && !self.hidden(a, NOBODY) && !self.hidden(b, NOBODY) {
            painter.line_segment([pa, pb], stroke);
        }
    }
}

/// No body has this number.
const NOBODY: u32 = u32::MAX;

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
        // Seen from a star there is no sun: neither season nor eclipse, and the system stands
        // as it is.
        let at_star = me.role == Role::Star;
        if !at_star && preset.stellar.enabled {
            return None;
        }
        let r_km = me.info.radius_km.max(1.0);
        let here = sys.position(id, days);
        let rel = |q: [f64; 3]| to_render([q[0] - here[0], q[1] - here[1], q[2] - here[2]]) * (AU_KM / r_km);
        let lum = |id: u32| sys.star_info(id).map_or(0.0, |s| s.luminosity);
        let star = sys.central_stars().fold(sys.star_body(), |m, b| if lum(b.id) > lum(m.id) { b } else { m });
        let to_star = rel(sys.position(star.id, days));
        let s0 = Vec3::from(preset.star.direction).normalize_or(Vec3::Z).as_dvec3();
        let yaw = if at_star { 0.0 } else { azimuth(s0) - azimuth(to_star) };
        let nudge = if at_star { DQuat::IDENTITY } else { DQuat::from_rotation_arc(yrot(to_star, yaw).normalize(), s0) };
        let place = |v: DVec3| nudge * yrot(v, yaw);

        let dist_star = to_star.length();
        let star_r = star.info.radius_km / r_km;
        let star_radius = (star_r / dist_star.max(1e-9)).clamp(1e-6, 1.0).asin();

        // A moon goes round the star with its planet.
        let around = me.parent.and_then(|h| sys.body(h)).filter(|_| me.role == Role::Moon).unwrap_or(me);
        let p = sys.position(around.id, days);
        // Stars pass before one another: the hidden share of each is lost.
        let discs: Vec<(u32, DVec3, f64)> = sys.star_bodies().map(|b| (b.id, rel(sys.position(b.id, days)), b.info.radius_km / r_km)).collect();
        let shown = |id: u32| {
            let Some(&(_, at, r)) = discs.iter().find(|d| d.0 == id) else { return 1.0 };
            let len = at.length();
            discs.iter().filter(|d| d.0 != id && d.1.length() < len).fold(1.0, |v, d| {
                let near = d.1.length().max(1e-9);
                let sep = d.1.cross(at).length().atan2(d.1.dot(at));
                v * uncovered((r / len).min(1.0).asin(), (d.2 / near).min(1.0).asin(), sep)
            })
        };
        // As the system softens it: insolation^0.35.
        let now: f64 = sys.starlight(p, days).iter().map(|(id, f)| f * shown(*id)).sum();
        let light = if at_star { 1.0 } else { (now / around.info.insolation.max(1e-12)).powf(0.35) as f32 };
        let mut suns: Vec<Sun> = sys
            .starlight(here, days)
            .into_iter()
            .filter(|(s, _)| *s != id)
            .filter_map(|(id, f)| sys.star_info(id).map(|s| Sun { id, color: s.color, kelvin: s.temperature as f32, flux: f * shown(id) }))
            .collect();
        suns.sort_by_key(|s| s.id != star.id);

        let mut bodies = Vec::new();
        for b in &sys.bodies {
            if b.id == id {
                continue;
            }
            let is_star = b.role == Role::Star;
            let color = if let Some(s) = sys.star_info(b.id).filter(|_| is_star) { tint_of(s) } else { body_color(&b.preset) };
            bodies.push(SkyBody {
                id: b.id,
                name: b.name.clone(),
                pos: place(rel(sys.position(b.id, days))),
                radius: b.info.radius_km / r_km,
                color,
                star: is_star,
                mark: b.role != Role::Moon || b.parent == Some(id) || (me.role == Role::Moon && b.parent == me.parent),
                parent: b.parent.filter(|_| b.role == Role::Moon),
                reach: if b.preset.rings.enabled { b.preset.rings.outer.max(1.1) as f64 } else { 1.1 },
            });
        }

        // The bodies that can hide the star: on its side, the largest in the sky first.
        let sun = s0;
        let mut shade: Vec<&SkyBody> = bodies.iter().filter(|b| !at_star && !b.star && b.pos.dot(sun) > 0.0).collect();
        shade.sort_by(|a, b| (b.radius / b.pos.length()).total_cmp(&(a.radius / a.pos.length())));
        let mut eclipse = Eclipse { star_radius: star_radius as f32, ..Default::default() };
        for b in shade {
            // Only one that the star's shadow cone could bring over the planet.
            let along = b.pos.dot(sun);
            let off = (b.pos - sun * along).length();
            if off > 1.0 + b.radius + along * star_radius.tan() * 1.05 {
                continue;
            }
            let k = eclipse.count as usize;
            if k == 4 {
                break;
            }
            eclipse.bodies[k] = [b.pos.x as f32, b.pos.y as f32, b.pos.z as f32, b.radius as f32];
            eclipse.count += 1;
        }

        Some(Sky {
            bodies,
            sun,
            star_radius,
            season: if at_star { preset.rotation.season } else { (-azimuth(to_star)).to_degrees().rem_euclid(360.0) as f32 },
            light,
            eclipse,
            insolation: suns.iter().map(|s| s.flux).sum::<f64>().max(1e-12),
            suns,
            mixed: light_color(&sys.star, preset.is_city_world()),
            exact: preset.is_city_world(),
            origin: place(rel([0.0; 3])),
            yaw,
            nudge,
            main: (place(to_star), star_r),
            at_star,
            r_km,
            me: id,
            my_name: me.name.clone(),
            my_color: body_color(preset),
            my_host: me.parent.filter(|_| me.role == Role::Moon),
        })
    }

    /// The main star among the bodies.
    fn star(&self) -> Option<&SkyBody> {
        self.suns.first().and_then(|s| self.bodies.iter().find(|b| b.id == s.id))
    }

    /// The preset as the main star alone lights it, for the renderer: its share of the light
    /// and its own colour (unless changed in the editor). The other suns come on top
    /// ([`Self::shine`]). Untouched with a single star.
    pub fn lit(&self, p: &mut Preset, sys: &StarSystem) {
        let [main, _, ..] = &self.suns[..] else { return };
        if self.at_star {
            return;
        }
        p.star.intensity *= (main.flux / self.insolation).max(1e-3) as f32;
        if p.star.color == self.mixed {
            if let Some(s) = sys.star_info(main.id) {
                p.star.color = light_color(s, self.exact);
            }
        }
    }

    /// The light of the second sun, over the main one's: the brightest of the other stars,
    /// with those that stand beside it.
    fn second_sun(&self, sys: &StarSystem) -> Option<Shine> {
        let main = self.suns.first()?;
        let at = |id: u32| self.bodies.iter().find(|b| b.id == id);
        let second = self.suns[1..].iter().max_by(|a, b| a.flux.total_cmp(&b.flux))?;
        let body = at(second.id)?;
        let dir = body.pos.normalize();
        let radius = (body.radius / body.pos.length()).min(1.0);
        // Hidden by a neighbour: a moon behind its planet.
        let clear = self.bodies.iter().filter(|b| !b.star && b.pos.length() < body.pos.length()).fold(1.0, |v, b| {
            let d = b.pos.normalize();
            v * uncovered(radius.asin(), (b.radius / b.pos.length()).min(1.0).asin(), d.cross(dir).length().atan2(d.dot(dir)))
        });
        let base = sys.star_info(main.id).map(|s| light_color(s, self.exact).linear())?;
        let whole = main.flux.max(self.insolation * 1e-3);
        let mut color = [0.0f32; 3];
        for s in self.suns[1..].iter().filter(|s| at(s.id).is_some_and(|b| b.pos.normalize().dot(dir) > 0.995)) {
            let q = s.flux / whole;
            // A far companion's light is softened as planetshine is: seen at night, as
            // hundreds of full moons, and nothing by day.
            let soft = q.max(q.powf(0.3) / (1.0 + q.powf(0.3))) * clear;
            let own = sys.star_info(s.id).map(|s| light_color(s, self.exact).linear())?;
            for k in 0..3 {
                color[k] += soft as f32 * own[k] / base[k].max(1e-3);
            }
        }
        Some(Shine { direction: dir.as_vec3().to_array(), size: radius as f32, color, sun: true })
    }

    /// From the system's frame (its axes, any length) to the render frame.
    fn turn(&self, v: DVec3) -> DVec3 {
        self.nudge * yrot(to_render(v.to_array()), self.yaw)
    }

    /// The way of body `id` after `days`: round its star, or round its planet for a moon.
    pub fn motion(&self, sys: &StarSystem, id: u32, days: f64) -> Option<Motion> {
        let me = sys.body(id).filter(|b| b.role != Role::Star)?;
        let host = me.parent.and_then(|h| sys.body(h)).filter(|_| me.role == Role::Moon);
        let period = me.info.period_days.max(1e-6);
        let at = |d: f64| {
            DVec3::from(if host.is_some() { sys.moon_offset(me, d, 1.0) } else { me.orbit.position(period, d) }) * AU_KM
        };
        let here = at(days);
        let h = period * 1e-6;
        let v = (at(days + h) - at(days - h)) / (2.0 * h * 86400.0);
        let km_s = v.length();
        if km_s < 1e-9 {
            return None;
        }
        let through = (DVec3::from(sys.position(id, days + h)) - DVec3::from(sys.position(id, days - h))) * AU_KM / (2.0 * h * 86400.0);
        // Points close together near the body, where the line passes by the camera, then
        // evenly along the orbit.
        let way = |sign: f64| {
            let mut pts = Vec::new();
            let mut t = 1.03 * self.r_km / km_s / 86400.0;
            while t < period * 0.5 {
                pts.push((self.turn(at(days + sign * t) - here) / self.r_km, (t / period) as f32));
                t += (t * 0.06).min(period / 240.0);
            }
            pts.push((self.turn(at(days + sign * period * 0.5) - here) / self.r_km, 0.5));
            pts
        };
        Some(Motion {
            dir: self.turn(v).normalize(),
            km_s,
            period,
            around: host.map(|h| h.name.clone()),
            drift: self.turn(through).normalize_or(DVec3::X),
            drift_s: through.length() / self.r_km,
            behind: way(-1.0),
            ahead: way(1.0),
        })
    }

    /// The camera's lens, knowing which bodies hide what lies behind them.
    fn lens(&self, cam: &Camera, rect: Rect) -> Lens {
        let mut lens = Lens::new(cam, rect);
        lens.solids.push((self.me, DVec3::ZERO, 1.0));
        for b in &self.bodies {
            if lens.size(b.pos, b.radius) > 2.0 {
                lens.solids.push((b.id, b.pos, b.radius));
            }
        }
        lens
    }

    /// Whether a body stands between the camera and the edited one, rather than behind it:
    /// on which side of the gap between the two the camera is.
    fn in_front(b: &SkyBody, eye: DVec3) -> bool {
        let d = b.pos.length().max(1e-9);
        eye.dot(b.pos / d) > (1.0 + d - b.radius) * 0.5
    }

    /// The neighbour wide enough in the view to deserve a true 3D picture: the widest, the
    /// one in use (`now`) keeping its place unless clearly outgrown.
    pub fn neighbour(&self, cam: &Camera, rect: Rect, now: Option<u32>) -> Option<u32> {
        let lens = Lens::new(cam, rect);
        let wide = |b: &SkyBody| {
            let px = lens.size(b.pos, b.radius);
            // In the frame? (By its size on screen: near bodies spread past their centre.)
            let seen = lens.project(b.pos).is_some_and(|s| rect.expand(px * b.reach as f32 * 1.3).contains(s)) || (b.pos - lens.eye).length() < b.radius * 2.0;
            if !seen {
                0.0
            } else if Some(b.id) == now {
                px * 1.4
            } else {
                px
            }
        };
        self.bodies.iter().filter(|b| !b.star).map(|b| (b.id, wide(b))).filter(|w| w.1 > 16.0).max_by(|a, b| a.1.total_cmp(&b.1)).map(|w| w.0)
    }

    /// Whether a body's disc shows behind the edited one (`reach`: how far that one goes with
    /// its rings and air), which must then be laid over it.
    pub fn layered(&self, cam: &Camera, rect: Rect, reach: f64) -> bool {
        let lens = Lens::new(cam, rect);
        let to_me = -lens.eye;
        let angle = |r: f64, d: f64| (r / d.max(1e-9)).clamp(0.0, 1.0).asin();
        self.bodies.iter().filter(|b| !b.star && lens.size(b.pos, b.radius) >= 1.6 && !Self::in_front(b, lens.eye)).any(|b| {
            let d = b.pos - lens.eye;
            let sep = d.cross(to_me).length().atan2(d.dot(to_me));
            sep < angle(b.radius * b.reach, d.length()) + angle(reach, to_me.length()) + 0.01
        })
    }

    /// This camera as body `id` sees it, in the render frame of its own sky (`theirs`): the
    /// same eye and direction, in its radii.
    pub fn camera_at(&self, id: u32, theirs: &Sky, cam: &Camera) -> Option<Camera> {
        let b = self.bodies.iter().find(|b| b.id == id)?;
        let lens = Lens::new(cam, Rect::from_min_size(Pos2::ZERO, vec2(1.0, 1.0)));
        let over = |v: DVec3| theirs.nudge * yrot(yrot(self.nudge.inverse() * v, -self.yaw), theirs.yaw);
        let gaze = [over((lens.eye - b.pos) / b.radius), over(lens.fwd), over(lens.up)].map(|v| v.as_vec3());
        Some(Camera { gaze: Some(gaze), ..*cam })
    }

    /// The camera's distance, kept out of the other bodies: at true scale, stepping back from
    /// a moon can run into its planet. Past it on the way `outward` (or back), else on the
    /// nearer side.
    pub fn clear_distance(&self, cam: &Camera, outward: Option<bool>) -> f32 {
        // (Slid aside, it is a little farther than `distance`.)
        let eye = cam.eye().as_dvec3();
        let u = eye.normalize_or(DVec3::Z);
        let part = if cam.slide == [0.0; 2] { 1.0 } else { cam.distance as f64 / eye.length() };
        let d = cam.distance as f64 / part;
        for b in &self.bodies {
            let r = b.radius * 1.06;
            let along = b.pos.dot(u);
            let off = b.pos.cross(u).length_squared();
            if off >= r * r {
                continue;
            }
            let half = (r * r - off).sqrt();
            let (near, far) = (along - half, along + half);
            if d <= near || d >= far {
                continue;
            }
            let out = near < 1.05 || outward.unwrap_or(d > along);
            return (part * if out { far * 1.0001 } else { near * 0.9999 }) as f32;
        }
        cam.distance
    }

    /// The other orbits, at their true size: those of the moons, and once the camera is far
    /// enough to see them as such, those of the worlds round the star.
    pub fn paint_orbits(&self, painter: &Painter, rect: Rect, cam: &Camera, sys: &StarSystem, days: f64) {
        let lens = self.lens(cam, rect);
        let clip = painter.with_clip_rect(rect);
        let far = if self.at_star { 1.0 } else { ((lens.eye.length() / self.main.0.length() - 0.01) / 0.05).clamp(0.0, 1.0) as f32 };
        // The ways of the stars themselves, round one another.
        for b in sys.star_bodies().filter(|_| far > 0.0) {
            let mut ways = vec![sys.star_orbit(b.id, days)];
            if sys.partner(b.id).is_some() && b.id != 0 {
                ways.push(Some((b.orbit, [0.0; 3])));
            }
            for (o, c) in ways.into_iter().flatten() {
                let at = |v: [f64; 3]| self.origin + self.turn(DVec3::from(v) + DVec3::from(c)) * (AU_KM / self.r_km);
                if lens.size(at([0.0; 3]), o.a * AU_KM / self.r_km) < 6.0 {
                    continue;
                }
                let color = sys.star_info(b.id).map_or(Color32::WHITE, tint_of);
                for k in 0..240 {
                    let nu = |k: i32| k as f64 / 240.0 * std::f64::consts::TAU;
                    lens.segment(&clip, at(o.point(nu(k))), at(o.point(nu(k + 1))), Stroke::new(1.0, alpha(color, 0.4 * far)));
                }
            }
        }
        let family = self.my_host.unwrap_or(self.me);
        for b in sys.bodies.iter().filter(|b| b.id != self.me && b.role != Role::Star) {
            let moon = b.role == Role::Moon;
            if if moon { b.parent != Some(family) } else { far <= 0.0 } {
                continue;
            }
            let centre = if !moon {
                self.origin
            } else {
                self.bodies.iter().find(|h| Some(h.id) == b.parent).map_or(DVec3::ZERO, |h| h.pos)
            };
            // Too small on screen to be told from its centre?
            if lens.size(centre, b.orbit.a * AU_KM / self.r_km) < 6.0 {
                continue;
            }
            let period = b.info.period_days.max(1e-6);
            let color = alpha(body_color(&b.preset), if moon { 0.28 } else { 0.35 * far });
            let mut last = None;
            for k in 0..=240 {
                let d = days + period * k as f64 / 240.0;
                // (A world's by angle: even where a long orbit turns sharply round the star.)
                let at = if moon { sys.moon_offset(b, d, 1.0) } else { b.orbit.point(k as f64 / 240.0 * std::f64::consts::TAU) };
                let p = centre + self.turn(DVec3::from(at)) * (AU_KM / self.r_km);
                if let Some(q) = last {
                    lens.segment(&clip, q, p, Stroke::new(1.0, color));
                }
                last = Some(p);
            }
        }
    }

    /// The body's movement, over the planet's image: its orbit, the part just
    /// travelled brighter, and fine dust at rest in space that it goes through. `flow` is how
    /// far the dust has gone past (`dust_step`), `rate` its speed (radii per second).
    pub fn paint_motion(&self, painter: &Painter, rect: Rect, cam: &Camera, m: &Motion, flow: DVec3, rate: f64) {
        let lens = self.lens(cam, rect);
        let clip = painter.with_clip_rect(rect);
        let tint = Color32::from_rgb(150, 185, 235);
        for (pts, strength) in [(&m.behind, 0.55f32), (&m.ahead, 0.25)] {
            for w in pts.windows(2) {
                let ((a, _), (b, share)) = (w[0], w[1]);
                lens.segment(&clip, a, b, Stroke::new(1.2, alpha(tint, strength * (1.0 - 1.5 * share).max(0.4))));
            }
        }
        // An arrowhead on the way ahead.
        let side = m.dir.cross(lens.eye).normalize_or(DVec3::Y) * 0.05;
        let (tip, tail) = (m.dir * 1.5, m.dir * 1.4);
        if !lens.hidden(tip, NOBODY) && cam.distance < 60.0 {
            for s in [side, -side] {
                if let (Some(a), Some(b)) = (lens.project(tip), lens.project(tail + s)) {
                    clip.line_segment([a, b], Stroke::new(1.4, alpha(tint, 0.6)));
                }
            }
        }
        // (Seen from afar there is no dust: it is a matter of the planet's surroundings.)
        let close = ((90.0 - cam.distance) / 50.0).clamp(0.0, 1.0);
        if rate <= 0.0 || close <= 0.0 {
            return;
        }
        // The dust: a box of grains round the planet, repeated as it goes by.
        let half = cam.distance as f64 * 1.3;
        let wrap = |x: f64| (x + 0.5).rem_euclid(1.0) - 0.5;
        let streak = m.drift * (rate * 0.09).max(half * 0.002);
        let show = (rate / (half * 0.05)).min(1.0) as f32 * close;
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
            if a < 0.01 || p.length() < 1.05 || lens.hidden(p, NOBODY) || lens.hidden(q, NOBODY) {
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
        let rate = most * (1.0 - (-m.drift_s * sim_speed / most).exp());
        (rate, yrot(m.drift, -self.yaw) * rate * dt)
    }

    /// The next moment, after `from` (days), when a body's shadow falls on the edited one or
    /// the edited one's shadow on a body: its day and what happens, within `horizon` days.
    pub fn next_eclipse(sys: &StarSystem, id: u32, from: f64, horizon: f64, preset: &Preset) -> Option<(f64, String)> {
        let me = sys.body(id).filter(|b| b.role != Role::Star)?;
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
                if along > 0.0 && off < b.radius.max(1.0) && b.radius / along > sky.star_radius * 0.05 {
                    return Some(format!("l'ombre de {} sur la planète", b.name));
                }
                if along < 0.0 && off < b.radius && b.radius > 1.0 && along > -1e5 {
                    // A moon's shadow on its planet, wider than itself.
                    return Some(format!("l'ombre de la lune sur {}", b.name));
                }
                if along < 0.0 && off < 1.0 + b.radius.min(1.0) * 0.5 && along > -1e5 {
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

    /// The light the edited body gets from the neighbour that sends it the most: its planet's
    /// for a moon. Colour, direction and phase are the true ones (a full planet at the moon's
    /// midnight, none when it stands before the star); its strength is softened, as the
    /// starlight of the system is, or it could seldom be seen on a picture exposed for day.
    pub fn shine(&self, sys: &StarSystem) -> Option<Shine> {
        if self.at_star {
            return None;
        }
        let star = self.star()?.pos;
        let mut best: Option<(f64, Shine)> = None;
        for b in self.bodies.iter().filter(|b| !b.star) {
            let dist = b.pos.length();
            let size = (b.radius / dist.max(1e-9)).min(1.0);
            // Too small to matter (the full Moon in the Earth's sky: 0.0045).
            if size < 0.004 {
                continue;
            }
            let Some(p) = sys.body(b.id).map(|b| &b.preset) else { continue };
            // What it reflects: its mean colour, whitened by its clouds.
            let cloud = if p.gas.enabled { 0.0 } else { (p.clouds.coverage * p.clouds.opacity).clamp(0.0, 1.0) as f64 };
            let c = [b.color.r(), b.color.g(), b.color.b()].map(|v| {
                let ground = (v as f64 / 255.0).powf(2.2);
                ground + (0.7 - ground) * cloud
            });
            // Taken as a whole its light is paler than its bands or its ground.
            let grey = c.iter().sum::<f64>() / 3.0;
            let c = c.map(|v| v * 0.6 + grey * 0.4);
            // A matt sphere lit from the star, at phase angle `a`.
            let a = (star - b.pos).normalize().dot((-b.pos).normalize()).clamp(-1.0, 1.0).acos();
            let phase = (a.sin() + (std::f64::consts::PI - a) * a.cos()) / std::f64::consts::PI;
            let share = 2.0 / 3.0 * size * size;
            let light = share * c.iter().sum::<f64>() / 3.0;
            // (The phase stays true: only the strength of a full neighbour is softened.)
            let light = light * phase;
            if light < 1e-8 || best.as_ref().is_some_and(|b| b.0 >= light) {
                continue;
            }
            let full = (light / phase).powf(0.3);
            let k = share * phase * full / (1.0 + full) / (light / phase);
            let shine = Shine { direction: (b.pos / dist).as_vec3().to_array(), size: size as f32, color: c.map(|v| (v * k) as f32), sun: false };
            best = Some((light, shine));
        }
        // One such light at a time: a second sun mostly outshines any neighbour.
        let strength = |s: &Shine| s.color.iter().sum::<f32>();
        let world = best.map(|b| b.1);
        self.second_sun(sys).filter(|s| world.as_ref().is_none_or(|w| strength(s) >= strength(w))).or(world)
    }

    /// Direction of the main star from a point of the system (render frame).
    fn sun_from(&self, p: DVec3) -> DVec3 {
        (self.main.0 - p).normalize_or(self.sun)
    }

    /// Light reaching a point of a body (render frame) past the edited planet (radius 1,
    /// centre 0) and the other bodies: their shadows.
    fn sunlight(&self, p: DVec3, skip: u32) -> f64 {
        let mut lit = 1.0;
        let sun = self.sun_from(p);
        let far = (self.main.0 - p).length().max(1e-9);
        let rs = (self.main.1 / far).clamp(1e-6, 1.0).asin();
        let mut occ = |c: DVec3, r: f64| {
            let d = c - p;
            let dist = d.length();
            if dist <= r || dist >= far || d.dot(sun) <= 0.0 {
                return;
            }
            let dn = d / dist;
            let ro = (r / dist).clamp(0.0, 1.0).asin();
            let sep = dn.cross(sun).length().atan2(dn.dot(sun));
            lit *= uncovered(rs, ro, sep);
        };
        if !self.at_star {
            occ(DVec3::ZERO, 1.0);
        }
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
        self.view_of(self.suns.first()?, cam, intensity, flares)
    }

    /// The other stars, seen the same way.
    pub fn companion_views(&self, cam: &Camera, intensity: f32, flares: bool) -> [Option<StarView>; 2] {
        [1, 2].map(|k| self.suns.get(k).and_then(|s| self.view_of(s, cam, intensity, flares)))
    }

    fn view_of(&self, sun: &Sun, cam: &Camera, intensity: f32, flares: bool) -> Option<StarView> {
        let star = self.bodies.iter().find(|b| b.id == sun.id)?;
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
        let visible = self.bodies.iter().filter(|b| b.id != sun.id).fold(above_limb, |v, b| v * past(b.pos, b.radius));
        // What the user changed of the light, over what the distance gives.
        let own = intensity / planetgen_core::star_intensity(self.insolation);
        Some(StarView {
            direction: dir.as_vec3().to_array(),
            radius: radius as f32,
            color: sun.color,
            temperature: sun.kelvin,
            nearer: self.star().is_some_and(|m| m.id != sun.id && (m.pos - eye).length() > dist),
            glare: (sun.flux * (star.pos.length() / dist).powi(2)).powf(0.35).min(12.0) as f32 * own,
            visible: visible as f32,
            above_limb: above_limb as f32,
            flares,
        })
    }

    /// Draws the sky over the planet's image (which has the star, `star_view`), in depth
    /// order: the bodies behind the edited one, that one over them when it has a layer of its
    /// own, then those in front.
    pub fn paint(&self, painter: &Painter, rect: Rect, cam: &Camera, thumbs: &Thumbs, layers: Layers, ppp: f32) {
        let lens = self.lens(cam, rect);
        let eye = lens.eye;
        let clip = painter.with_clip_rect(rect);
        let whole = Rect::from_min_max(pos2(0.0, 0.0), pos2(1.0, 1.0));
        let mut order: Vec<&SkyBody> = self.bodies.iter().filter(|b| !b.star).collect();
        // Far ones first, by their near side.
        let near_side = |b: &SkyBody| (b.pos - eye).length() - b.radius;
        order.sort_by(|a, b| near_side(b).total_cmp(&near_side(a)));
        // The star at the centre, once the renderer's picture of it is but a few pixels: its glow.
        let small = lens.size(DVec3::ZERO, 1.0);
        if let Some(s) = lens.project(DVec3::ZERO).filter(|_| self.at_star && small < 40.0) {
            let fade = ((40.0 - small) / 25.0).clamp(0.0, 1.0);
            let r = small.max(3.0);
            for (k, a) in [(6.0, 0.05), (3.6, 0.08), (2.2, 0.16), (1.5, 0.3)] {
                clip.circle_filled(s, r * k, alpha(self.my_color, a * fade));
            }
            if small < 3.0 {
                clip.circle_filled(s, r, alpha(self.my_color.lerp_to_gamma(Color32::WHITE, 0.6), fade));
            }
        }
        for front in [false, true] {
            if front {
                if let Some(t) = layers.body {
                    clip.image(t, rect, whole, Color32::WHITE);
                }
            }
            for b in order.iter().filter(|b| Self::in_front(b, eye) == front) {
                if let Some((_, t)) = layers.neighbour.filter(|n| n.0 == b.id) {
                    clip.image(t, rect, whole, Color32::WHITE);
                    continue;
                }
                let px = lens.size(b.pos, b.radius);
                let Some(s) = lens.project(b.pos).filter(|s| rect.expand(px).contains(*s)) else { continue };
                if px >= 1.6 {
                    self.paint_disc(&clip, b, s, px, eye, lens.right, lens.up, thumbs, ppp);
                } else if !lens.hidden(b.pos, b.id) {
                    // A point of light: its lit share, as a phase.
                    let to_eye = (eye - b.pos).normalize();
                    let phase = (1.0 + to_eye.dot(self.sun_from(b.pos))) * 0.5;
                    let lit = self.sunlight(b.pos, b.id) * (0.15 + 0.85 * phase);
                    let r = (px * 1.4).clamp(0.7, 1.6);
                    clip.circle_filled(s, r, alpha(b.color, (0.35 + 0.65 * lit as f32).min(1.0)));
                    if lit > 0.3 && px > 0.4 {
                        clip.circle_filled(s, r * 2.6, alpha(b.color, 0.08 * lit as f32));
                    }
                }
            }
        }
    }

    /// Names, over everything: a dot and a name on every world when `names`, those out of the
    /// frame on its edge (clear of `avoid`, the medallion). Returns the body under the
    /// pointer, if any.
    pub fn paint_names(&self, painter: &Painter, rect: Rect, cam: &Camera, names: bool, hover: Option<Pos2>, avoid: Option<Rect>) -> Option<u32> {
        let lens = self.lens(cam, rect);
        let eye = lens.eye;
        let clip = painter.with_clip_rect(rect);
        let mut order: Vec<&SkyBody> = self.bodies.iter().collect();
        order.sort_by(|a, b| (b.pos - eye).length().total_cmp(&(a.pos - eye).length()));
        let mut hovered = None;
        // From afar a moon merges with its planet: only the planet is named.
        let spot_of = |id: u32| if id == self.me { lens.project(DVec3::ZERO) } else { self.bodies.iter().find(|b| b.id == id).and_then(|b| lens.project(b.pos)) };
        let merged = |s: Pos2, parent: Option<u32>| parent.and_then(spot_of).is_some_and(|p| p.distance(s) < 14.0);
        // From farther still the worlds merge with their star, a point like them.
        let star = self.star();
        let afar = star.is_some_and(|b| eye.length() > 3.0 * b.pos.length());
        let centre = star.filter(|_| afar).map(|b| b.id);
        let dot = |s: Pos2, color: Color32| {
            clip.circle_filled(s, 2.2, color);
            clip.circle_stroke(s, 5.0, Stroke::new(0.8, alpha(color, 0.55)));
        };
        // Names to write: the body, its name and colour, its point, the clearance round it,
        // on the edge or not.
        let mut tags: Vec<(u32, &str, Color32, Pos2, f32, bool)> = Vec::new();
        let star_name = Color32::from_rgb(240, 225, 190);
        let plain = Color32::from_rgb(200, 204, 214);
        for b in order {
            let px = lens.size(b.pos, b.radius);
            let Some(s) = lens.project(b.pos).filter(|s| rect.expand(px).contains(*s)) else {
                if names && b.mark {
                    tags.push((b.id, &b.name, b.color, edge_point(&lens, b.pos, avoid), 3.0, true));
                }
                continue;
            };
            if lens.hidden(b.pos, b.id) || merged(s, b.parent.or(centre.filter(|c| *c != b.id))) {
                continue;
            }
            let over = hover.is_some_and(|h| h.distance(s) <= px.max(7.0));
            if over {
                hovered = Some(b.id);
            }
            if names && (b.mark || px >= 1.0 || over) {
                if (!b.star || afar) && px < 3.0 {
                    // Too small to be found by itself: a dot in its colour, ringed.
                    dot(s, b.color);
                }
                // The star's name stands clear of its glare.
                let glare = if b.star && !afar { 42.0 * (self.suns.iter().find(|s| s.id == b.id).map_or(0.0, |s| s.flux).powf(0.175) as f32).min(2.0) * (3.0 / cam.distance.max(3.0)).powf(0.1) } else { 0.0 };
                tags.push((b.id, &b.name, if b.star { star_name } else { plain }, s, px.max(5.0) + glare, false));
            }
        }
        // The edited body, once too small to be told from the others.
        if let Some(s) = lens.project(DVec3::ZERO).filter(|s| lens.size(DVec3::ZERO, 1.0) < 6.0 && names && !lens.hidden(DVec3::ZERO, self.me) && !merged(*s, self.my_host)) {
            if lens.size(DVec3::ZERO, 1.0) < 3.0 {
                dot(s, self.my_color);
            }
            tags.push((self.me, &self.my_name, Color32::WHITE, s, 6.0, false));
        }
        if hovered.is_none() && !lens.hidden(DVec3::ZERO, self.me) {
            let px = lens.size(DVec3::ZERO, 1.0).max(7.0);
            hovered = lens.project(DVec3::ZERO).filter(|s| hover.is_some_and(|h| h.distance(*s) <= px)).map(|_| self.me);
        }
        // The nearest are named first; a name that finds no room is left out (its dot stays,
        // and pointing at it tells the name).
        let mut taken: Vec<Rect> = avoid.into_iter().collect();
        let font = FontId::proportional(11.0);
        for (id, name, color, s, clear, edge) in tags.into_iter().rev() {
            let ink = if edge { plain } else { color };
            let size = clip.layout_no_wrap(name.to_string(), font.clone(), ink).size();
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
                clip.circle_filled(dot, 2.6, alpha(color, 0.8));
                if hover.is_some_and(|h| h.distance(dot) <= 7.0) {
                    hovered = Some(id);
                }
            }
            if let Some(r) = spot {
                // A shadow under the letters: they stay legible over the planet.
                clip.text(r.min + vec2(1.0, 1.0), Align2::LEFT_TOP, name, font.clone(), alpha(Color32::BLACK, 0.7));
                clip.text(r.min, Align2::LEFT_TOP, name, font.clone(), alpha(ink, if edge { 0.6 } else { 0.9 }));
                taken.push(r);
                if hovered.is_none_or(|h| h == self.me) && hover.is_some_and(|h| r.expand(2.0).contains(h)) {
                    hovered = Some(id);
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
        let sun = self.sun_from(b.pos);
        let mut vertex = |u: f64, v: f64| {
            let w = (1.0 - u * u - v * v).max(0.0).sqrt();
            let n = du * u + dv * v + to_eye * w;
            let ndl = n.dot(sun);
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
