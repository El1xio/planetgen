//! The ground view: the living worlds seen from low altitude, down to a hundred metres.
//!
//! From orbit the planet is a mesh of six cube faces and one detail patch. Closer in, this
//! module draws it instead (ground.wgsl and its companions): patches nested one in another
//! around the camera, square grids of triangles twice as fine at each step inwards, plants
//! sown one by one. Positions are in metres from an anchor near the camera; whatever needs
//! more than single precision is worked out here.

use std::sync::{Arc, Mutex, OnceLock};

use glam::{DVec3, Mat4, Vec3, Vec4};
use planetgen_core::{ARID, BIOTAS, COLD, DESERT, GRASS, Generator, NOISE_WGSL, PatchJob, PatchSpec, PatchTextures, Preset, TROPICAL};
use wgpu::util::DeviceExt;

use planetgen_core::streams::{KEPT, RIM, Survey};

use crate::basins::{Basins, Ready};
use crate::finish::Sees;
use crate::flora::{self, Flora, KINDS};
use crate::touches::{self, Picked, Touches};
use crate::{beacons, plumes};
use crate::flora_city::{CityForm, Style};
use crate::town::{self, Streets, Town};
use crate::looks::Looks;
use crate::waves::{Laid, TILES, Waves, Weather};
use crate::{COMMON_WGSL, Camera, DEPTH_FORMAT, HDR_FORMAT, View, buffer_init, spin_angle, tilt_fwd, tilt_inv, yrot};

const GROUND: &str = include_str!("shaders/ground.wgsl");
const CLOUDS: &str = include_str!("shaders/low_clouds.wgsl");
const MATTERS: &str = include_str!("shaders/ground_matters.wgsl");
pub(crate) const LATTICE_NOISE: &str = include_str!("shaders/ground_noise.wgsl");
pub(crate) const CITY_TINT: &str = include_str!("shaders/city_tint.wgsl");
const RAISE: &str = concat!(include_str!("shaders/ground_raise.wgsl"), include_str!("shaders/ground_streams.wgsl"));
const MONO: &str = include_str!("shaders/ground_mono.wgsl");
const SOW: &str = include_str!("shaders/ground_sow.wgsl");
const TONES: &str = include_str!("shaders/ground_tones.wgsl");
const OCEAN: &str = include_str!("shaders/ground_ocean.wgsl");
const OCEAN_SOW: &str = include_str!("shaders/ground_ocean_sow.wgsl");
const OCEAN_TONES: &str = include_str!("shaders/ground_ocean_tones.wgsl");
const TROPIC: &str = include_str!("shaders/ground_tropic.wgsl");
const TROPIC_SOW: &str = include_str!("shaders/ground_tropic_sow.wgsl");
const TROPIC_TONES: &str = include_str!("shaders/ground_tropic_tones.wgsl");
const DRYLANDS: &str = include_str!("shaders/ground_drylands.wgsl");
const DRY: &str = include_str!("shaders/ground_dry.wgsl");
const DRY_SOW: &str = include_str!("shaders/ground_dry_sow.wgsl");
const DRY_TONES: &str = include_str!("shaders/ground_dry_tones.wgsl");
const ARID_LAND: &str = include_str!("shaders/ground_arid.wgsl");
const ARID_SOW: &str = include_str!("shaders/ground_arid_sow.wgsl");
const ARID_TONES: &str = include_str!("shaders/ground_arid_tones.wgsl");
const GRASS_LAND: &str = include_str!("shaders/ground_grass.wgsl");
const GRASS_SOW: &str = include_str!("shaders/ground_grass_sow.wgsl");
const GRASS_TONES: &str = include_str!("shaders/ground_grass_tones.wgsl");
const COLD_LAND: &str = include_str!("shaders/ground_cold.wgsl");
const COLD_SOW: &str = include_str!("shaders/ground_cold_sow.wgsl");
const COLD_TONES: &str = include_str!("shaders/ground_cold_tones.wgsl");
const SEA: &str = include_str!("shaders/ground_sea.wgsl");
const CAVES: &str = include_str!("shaders/ground_caves.wgsl");
const CAVES_LIT: &str = include_str!("shaders/ground_caves_lit.wgsl");
const DIG: &str = include_str!("shaders/ground_dig.wgsl");
const FAR: &str = include_str!("shaders/ground_far.wgsl");
const CLOSE: &str = include_str!("shaders/ground_close.wgsl");
const NO_TROPIC: &str = include_str!("shaders/ground_no_tropic.wgsl");
const NO_TROPIC_SOW: &str = include_str!("shaders/ground_no_tropic_sow.wgsl");
const NO_TROPIC_TONES: &str = include_str!("shaders/ground_no_tropic_tones.wgsl");
const LAND: &str = include_str!("shaders/ground_land.wgsl");
const TOUCHES: &str = include_str!("shaders/touches.wgsl");
const SHADE: &str = include_str!("shaders/ground_shade.wgsl");
const PLANTS: &str = include_str!("shaders/ground_plants.wgsl");
const CASTS: &str = include_str!("shaders/ground_casts.wgsl");
const TREES: &str = include_str!("shaders/ground_trees.wgsl");
const CITY_PLAN: [&str; 4] = [concat!(include_str!("shaders/city_tint.wgsl"), include_str!("shaders/ground_city.wgsl")), include_str!("shaders/ground_city_land.wgsl"), concat!(include_str!("shaders/city_taste.wgsl"), include_str!("shaders/city_wet.wgsl"), include_str!("shaders/ground_city_styles.wgsl"), include_str!("shaders/ground_city_relief.wgsl"), include_str!("shaders/city_words.wgsl"), include_str!("shaders/ground_city_neon.wgsl"), include_str!("shaders/ground_city_shops.wgsl"), include_str!("shaders/ground_city_towns.wgsl"), include_str!("shaders/ground_city_marks.wgsl"), include_str!("shaders/city_roman.wgsl"), include_str!("shaders/ground_city_posters.wgsl"), include_str!("shaders/ground_city_tones.wgsl")), concat!(include_str!("shaders/city_trade.wgsl"), include_str!("shaders/ground_city_sow.wgsl"))];
pub(crate) const CITY_MAPPED: &str = include_str!("shaders/city_mapped.wgsl");
const NO_CITY: [&str; 4] = [include_str!("shaders/ground_no_city.wgsl"), include_str!("shaders/ground_no_city_land.wgsl"), include_str!("shaders/ground_no_city_tones.wgsl"), include_str!("shaders/ground_no_city_sow.wgsl")];
/// How much of the height of its relief a city keeps: it levels the ground it stands on.
const LEVELLED: f64 = 0.22;

/// Below this distance (planet radii) a living world is drawn by the ground view.
pub const GROUND_BELOW: f32 = 1.06;
/// The world of table mountains (TEPUIS in the shaders).
const TEPUIS: u32 = 25;
/// Lowest flight above the ground, metres: standing on it, at about eye height.
pub const LOWEST: f64 = 1.8;
/// Numbers the GPU tells of the ground under the camera (`probe` in ground_plants.wgsl).
const PROBED: usize = 4 + town::ASKED;
/// Half-size of the finest patch (metres), and how much wider each next one is.
const FINEST: f64 = 6000.0;
const WIDER: f64 = 4.0;
const LEVELS: usize = 5;
/// The finest patch of the worlds seen up close, one more level.
const CLOSER: f64 = FINEST / WIDER;
/// Side of their small cells (metres), and how far those go.
const SMALL_CELL: f64 = 0.45;
const SMALL_FAR: f64 = 42.0;
/// The same on the other worlds, whose grass stands closer and goes further.
const GRASS_CELL: f64 = 0.36;
const GRASS_FAR: f64 = 64.0;
const LAYERS: usize = 7;
/// Side of the patches of a city, texels.
const CITY_PATCH: u32 = 1024;
/// From how high its ground is got ready, metres: well above town::TOP.
const CITY_HIGH: f64 = 100_000.0;
/// Quads a side of each grid (GRID in ground.wgsl), and grids.
const GRID: u32 = 512;
const GRIDS: u32 = 13;
/// Quads a side of the tiles the fine grid is drawn by, and the heights they may span, metres.
const TILE: u32 = 32;
const LOW: f64 = -500.0;
const HIGH: f64 = 26_000.0;
/// Maps of the shadows, each wider than the one before, and their side in texels.
const SHADOWS: usize = 4;
const SHADOW: u32 = 3072;
/// Size of a plant's cell, metres at the middle of a face.
const CELL: f64 = 7.0;
/// Room for each kind of plant, drawn in full and far away.
const ROOM_NEAR: u32 = 20_000;
/// At arm's length, leaf by leaf.
const ROOM_CLOSE: [u32; KINDS] = [2_500, 2_500, 1_500, 2_500, 5_000, 8_000, 5_000, 12_000];
/// Lists of plants: near and far, then at arm's length, then the caves and the arches, then those
/// kilometres away, then those further still, up to the horizon (without shadows of their own).
const DISTANT: usize = KINDS * 3 + 2;
const HORIZON: usize = DISTANT + KINDS;
/// Then what grows round the feet (flora::SMALL).
const UNDERFOOT: usize = HORIZON + KINDS;
const LISTS: usize = UNDERFOOT + flora::SMALL.len();
/// Lists there is room for: those, or the ones of a city (town.rs). As in the shaders.
const MOST_LISTS: usize = 920;
const _: () = assert!(LISTS <= MOST_LISTS && town::LISTS <= MOST_LISTS);
const ROOM_UNDERFOOT: [u32; flora::SMALL.len()] = [70_000, 14_000, 14_000, 20_000, 24_000];
const ROOM_CAVES: u32 = 48;
const ROOM_FAR: [u32; KINDS] = [260_000, 260_000, 260_000, 100_000, 100_000, 100_000, 100_000, 100_000];
const ROOM_DISTANT: [u32; KINDS] = [700_000, 700_000, 700_000, 400_000, 100_000, 100_000, 100_000, 100_000];
/// (Only trees go that far.)
const ROOM_HORIZON: [u32; KINDS] = [600_000, 600_000, 600_000, 400_000, 1, 1, 1, 1];
/// How far plants are sown: each cell's, then one cell in four, one in sixteen, and so on (metres),
/// the last ones up to FARTHEST.
const RINGS: usize = 8;
const SOWN: [f64; RINGS - 1] = [4200.0, 8000.0, 14_000.0, 30_000.0, 62_000.0, 125_000.0, 250_000.0];
/// (They melt away over the last fifth of it.)
const FARTHEST: f64 = 260_000.0;
/// Most cells a side of one of those.
const MOST_CELLS: i32 = 2400;
const PERIOD: f64 = 32768.0;
/// The same for the mountains (FAR_PERIOD in ground_raise.wgsl).
const FAR_PERIOD: f64 = 524_288.0;
/// How far apart the greatest valleys cut in the mountains are, metres.
const WIDEST_VALLEYS: f32 = 4096.0;
/// How finely the broad lie of the land under them is read, metres.
const LIE: f32 = 1500.0;

/// A camera flying over the ground, carried along by the planet.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct GroundCam {
    /// The point under it (planet-fixed direction).
    pub dir: [f64; 3],
    /// Metres above the ground.
    pub altitude: f64,
    /// Where it looks: clockwise from north, and up from straight down (radians), as far as
    /// straight up.
    pub heading: f64,
    pub tilt: f64,
    /// How much smaller than the Earth the world is: from high up the view changes by what fills it,
    /// not by the metres, so that leaving the orbit shows on no world.
    pub small: f64,
}

/// How many times smaller than the Earth a world is, at least 1.
pub fn smaller(p: &Preset) -> f64 {
    (6.371e6 / radius(p)).max(1.0)
}

/// Local east, up and north at a planet-fixed direction.
fn compass(dir: DVec3) -> (DVec3, DVec3) {
    let pole = if dir.y.abs() > 0.999_999 { DVec3::X } else { DVec3::Y };
    let east = pole.cross(dir).normalize();
    (east, dir.cross(east))
}

impl GroundCam {
    /// The ground camera that sees what an orbit camera does, looking straight down.
    pub fn from_orbit(p: &Preset, view: &View) -> GroundCam {
        let eye = view.camera.eye();
        let spin = spin_angle(p, view);
        let fixed = |v: Vec3| yrot(tilt_inv(p, v), -spin).as_dvec3();
        let dir = fixed(eye).normalize();
        let (east, north) = compass(dir);
        // The top of the screen.
        let up = fixed(Vec3::Y);
        let heading = up.dot(east).atan2(up.dot(north));
        GroundCam { dir: dir.to_array(), altitude: (eye.length() as f64 - 1.0) * radius(p), heading, tilt: 0.0, small: smaller(p) }
    }

    /// Yaw, pitch and distance of the orbit camera above the same point.
    pub fn to_orbit(&self, p: &Preset, view: &View) -> (f32, f32, f32) {
        let w = tilt_fwd(p, yrot(DVec3::from(self.dir).as_vec3(), spin_angle(p, view))).normalize();
        (w.x.atan2(w.z), w.y.clamp(-1.0, 1.0).asin(), (1.0 + self.altitude / radius(p)) as f32)
    }

    /// How far the camera leans by itself at an altitude: straight down from orbit, towards the
    /// horizon near the ground.
    pub fn natural_tilt(&self) -> f64 {
        let altitude = self.counted();
        let t = ((altitude / 150.0).ln() / (400_000.0f64 / 150.0).ln()).clamp(0.0, 1.0);
        // On foot, straight ahead.
        let foot = 1.0 - smooth(2f64.ln(), 90f64.ln(), altitude.max(1.0).ln());
        72f64.to_radians() * (1.0 - t * t * (3.0 - 2.0 * t)) + 13f64.to_radians() * foot
    }

    /// The altitude the look goes by: the true one near the ground, that of as large a view of the Earth
    /// where the orbit begins.
    fn counted(&self) -> f64 {
        if self.small <= 1.0 {
            return self.altitude;
        }
        let top = (GROUND_BELOW as f64 - 1.0) * 6.371e6 / self.small;
        self.altitude * self.small.powf(smooth(1000f64.ln(), top.ln().max(7.5), self.altitude.max(1.0).ln()))
    }

    /// Moves over the ground, metres to the right and ahead of the view.
    pub fn glide(&mut self, p: &Preset, right: f64, ahead: f64) {
        let d = DVec3::from(self.dir);
        let (e, n) = compass(d);
        let (s, c) = self.heading.sin_cos();
        let (fwd, side) = (n * c + e * s, e * c - n * s);
        let step = (fwd * ahead + side * right) / radius(p);
        let to = (d + step).normalize();
        // The same heading as before, carried along the great circle.
        let (e2, n2) = compass(to);
        self.heading = fwd.dot(e2).atan2(fwd.dot(n2));
        self.dir = to.to_array();
    }

    /// Changes the altitude by a factor (above 1: up). `lean` is how much further than by
    /// itself the user makes the camera lean: let go on the way up, as the view comes back to
    /// the one from orbit. None once it is back there.
    pub fn rise(&mut self, p: &Preset, view: &View, factor: f64, lean: &mut f64) -> bool {
        self.altitude = (self.altitude * factor).max(lowest(p));
        if factor > 1.0 {
            let k = smooth(90_000.0, 300_000.0, self.counted());
            let (yaw, pitch, distance) = self.to_orbit(p, view);
            let mut above = *view;
            above.camera = Camera { yaw, pitch, distance, gaze: None, ..view.camera };
            let to = GroundCam::from_orbit(p, &above).heading;
            use std::f64::consts::{PI, TAU};
            self.heading += ((to - self.heading + PI).rem_euclid(TAU) - PI) * k;
            *lean *= 1.0 - k;
        }
        self.lean(*lean);
        self.altitude < (GROUND_BELOW as f64 - 1.0) * radius(p) * 1.05
    }

    /// Leans the camera, `extra` radians further than it does by itself.
    pub fn lean(&mut self, extra: f64) {
        self.tilt = (self.natural_tilt() + extra).clamp(0.0, std::f64::consts::PI);
    }

    /// Field of view, wider near the ground.
    pub fn fov(&self) -> f64 {
        let t = ((self.counted() / 1500.0).ln() / (300_000.0f64 / 1500.0).ln()).clamp(0.0, 1.0);
        (52.0 + (32.0 - 52.0) * t * t * (3.0 - 2.0 * t)).to_radians()
    }

    /// Right, up and forward of the view, planet-fixed.
    fn axes(&self) -> (DVec3, DVec3, DVec3) {
        let d = DVec3::from(self.dir);
        let (e, n) = compass(d);
        let (s, c) = self.heading.sin_cos();
        let ahead = n * c + e * s;
        let (st, ct) = self.tilt.sin_cos();
        (e * c - n * s, ahead * ct + d * st, ahead * st - d * ct)
    }
}

/// A direction as the key of what is known there.
fn key(d: DVec3) -> [u64; 3] {
    d.to_array().map(f64::to_bits)
}

/// Planet radius, metres.
pub fn radius(p: &Preset) -> f64 {
    1000.0 * if p.physical.radius_km > 0.0 { p.physical.radius_km } else { 6371.0 * p.size.max(0.1) } as f64
}

/// How far over the ground the eye is at an altitude, when the ground stands `over` the sphere the orbit
/// goes by (planet radii).
fn from_afar(altitude: f64, over: f64) -> f64 {
    let begins = altitude.max(0.05);
    // (Within bounds, so that it always falls with the altitude: some worlds rise higher than the orbit.)
    let share = (1.0 - over / begins).clamp(0.35, 3.0);
    altitude * share.powf(smooth(0.005f64.ln(), 0.05f64.ln(), altitude.max(1e-9).ln()))
}

/// How much the view is that from orbit: 0 near the ground, 1 from high up.
fn far_look(cam: &GroundCam) -> f64 {
    smooth(5f64.ln(), 150f64.ln(), (cam.counted() / 1000.0).max(1e-3).ln())
}

/// How much of the care the pictures from near the ground get (fs_composite).
pub(crate) fn nearness(p: &Preset, cam: &GroundCam) -> f32 {
    let _ = p;
    1.0 - far_look(cam) as f32
}

/// How much one is among things rather than over them: 1 standing there, 0 from a hundred metres up.
pub(crate) fn foot(cam: &GroundCam) -> f32 {
    1.0 - smooth(15.0, 110.0, cam.altitude) as f32
}

/// Metres per unit of height: real ones near the ground, those of the look from orbit above.
fn per_height(p: &Preset, cam: &GroundCam) -> f64 {
    let real = planetgen_core::facts(p).km_per_height as f64 * 1000.0 * if p.is_city_world() { LEVELLED } else { 1.0 };
    let shown = p.terrain.displacement as f64 * radius(p);
    // (Where next to nothing weighs the real ones are larger than what is seen from orbit: a bare world
    // keeps the shape it had from there, or the ground would swell as one comes down.)
    let real = if p.has_bare_ground() { real.min(shown) } else { real };
    real + (shown - real) * far_look(cam)
}

/// Height the look from orbit takes for the surface on a world without a sea, above its sea level
/// (`datum` in ground.wgsl). The air and the clouds are laid out around that surface.
fn datum(p: &Preset) -> f64 {
    let level = p.liquid.level as f64;
    if level < -0.4 { 0.5 * (1.0 - smooth(-0.45, -0.35, level)) } else { 0.0 }
}

/// Whether this world is detailed enough to stand on (ground_close.wgsl).
pub fn up_close(p: &Preset) -> bool {
    p.biota() == planetgen_core::PROVENCE
}

/// How low the camera may come over it, metres.
pub fn lowest(_: &Preset) -> f64 {
    LOWEST
}

/// How close one is to standing on a world, 0 from a hundred metres up: how much finer the ground
/// is cut, and the plants sown.
fn on_foot(cam: &GroundCam) -> bool {
    cam.altitude < 90.0
}

/// Half-size of a patch (metres), and how many levels of them there are.
fn half_size(p: &Preset, level: usize) -> f64 {
    (if up_close(p) { CLOSER } else { FINEST }) * WIDER.powi(level as i32)
}
fn levels(p: &Preset) -> usize {
    // (None wider than the world itself: it would fold over.)
    (2..LEVELS + up_close(p) as usize).take_while(|&k| half_size(p, k) < 0.9 * radius(p)).last().map_or(2, |k| k + 1)
}

/// `Preset::biota`, or the number of the city worlds.
fn kin(p: &Preset) -> u32 {
    if p.is_city_world() { flora::CITY } else { p.biota() }
}

/// Whether the ground view can show this world.
pub fn can_land(p: &Preset) -> bool {
    p.has_living_ground() || p.is_city_world() || p.has_bare_ground()
}

fn smooth(a: f64, b: f64, x: f64) -> f64 {
    let t = ((x - a) / (b - a)).clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable, Default)]
struct SlotU {
    a: [f32; 4],
    b: [f32; 4],
    c: [f32; 4],
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Uniforms {
    view_proj: [[f32; 4]; 4],
    shadow: [[[f32; 4]; 4]; SHADOWS],
    eye: [f32; 4],
    t1: [f32; 4],
    up: [f32; 4],
    t2: [f32; 4],
    base: [f32; 4],
    sun: [f32; 4],
    cell: [i32; 4],
    cell_a: [f32; 4],
    cell_b: [f32; 4],
    cell_c: [f32; 4],
    rock: [f32; 4],
    beach: [f32; 4],
    wood: [f32; 4],
    trop: [f32; 4],
    dry: [f32; 4],
    right: [f32; 4],
    fore: [f32; 4],
    slots: [SlotU; LAYERS],
    flora: [f32; 4],
    near: [i32; 4],
    near_a: [f32; 4],
    near_b: [f32; 4],
    near_c: [f32; 4],
    waves: [[f32; 4]; TILES],
    rings: [[f32; 4]; RINGS / 2],
    lots: [[f32; 4]; 3],
}

/// What a map of the shadows was drawn for.
struct Drawn {
    anchor: Option<DVec3>,
    altitude: f64,
    sun: [f32; 3],
    map: [[f32; 4]; 4],
    sown: bool,
}

impl Drawn {
    /// Whether it will do for another view: from about the same place, under the same light.
    fn serves(&self, now: &Drawn) -> bool {
        let light = self.sun.iter().zip(&now.sun).map(|(a, b)| (a - b).abs()).sum::<f32>();
        // (Moved by less than a tenth of its half-width; much further when the view turns round.)
        let moved = (self.map[3][0] - now.map[3][0]).abs().max((self.map[3][1] - now.map[3][1]).abs());
        self.anchor == now.anchor && self.sown == now.sown && (self.altitude / now.altitude - 1.0).abs() < 0.1 && light < 0.002 && moved < 0.1
    }
}

/// A patch in one layer of the arrays.
#[derive(Clone, Copy)]
struct Slot {
    level: usize,
    spec: PatchSpec,
    fade: f32,
    /// Order of arrival: the latest of a level hides the one before.
    serial: u64,
}

#[derive(Clone, Copy, PartialEq)]
enum Reading {
    Idle,
    Recorded,
    Mapping,
}

/// The passes of the ground view. The wet tropical worlds have shaders of their own, one set
/// each: all in one would double the time the driver takes the first time.
struct Programs {
    land: wgpu::RenderPipeline,
    tree: wgpu::RenderPipeline,
    /// The depth of the buildings alone, of a city: only what shows of them is then coloured.
    stand: Option<wgpu::RenderPipeline>,
    /// Its buildings that pass from one mesh to the next.
    fade: Option<wgpu::RenderPipeline>,
    /// The near squares of the towns whose trees are cut out leaf by leaf.
    leafy: Option<wgpu::RenderPipeline>,
    /// The plants of the towns to come (town/greens.rs).
    green: Option<wgpu::RenderPipeline>,
    /// The lamps on its towers (beacons.rs).
    beacon: Option<wgpu::RenderPipeline>,
    /// What its works breathe out (plumes.rs).
    plume: Option<wgpu::RenderPipeline>,
    /// The mist over the land of the other worlds (low_mist.wgsl).
    mist: Option<wgpu::RenderPipeline>,
    shadows: [wgpu::RenderPipeline; SHADOWS],
    sow: wgpu::ComputePipeline,
    /// The same from further away, fewer of them. (None in a city, which has a plan.)
    sow_far: Option<wgpu::ComputePipeline>,
    sound: wgpu::ComputePipeline,
    /// Sets the caves and the arches, where there are some.
    dig: Option<[wgpu::ComputePipeline; 2]>,
}

struct Pipes {
    /// By `variant`, compiled when needed.
    programs: [OnceLock<Programs>; BARREN + 1],
    /// The same, to tell what is under the pointer.
    picks: [OnceLock<Picks>; BARREN + 1],
    /// What is set by hand (touches.rs).
    hands: wgpu::Buffer,
    /// Pipeline layouts: lit by the shadows, bare, compute, the same with the streets of a city,
    /// the first with its map, the first with the picture its plumes are drawn over, the first with the one the mist is laid on.
    layouts: [wgpu::PipelineLayout; 7],
    /// That picture (plumes.rs).
    sight: wgpu::BindGroupLayout,
    /// What the mist knows of it: colours and distances.
    misty: wgpu::BindGroupLayout,
    streets: wgpu::BindGroupLayout,
    /// Of what is drawn (`Stock`): lit by the shadows, casting them, sown.
    stock_layouts: [wgpu::BindGroupLayout; 3],
    casts: CastPrograms,
    /// The caves around the camera: how many, then where (ground_caves.wgsl).
    caves: wgpu::Buffer,
    /// Index ranges of the meshes, by form x 2 + far.
    parts: Vec<(u32, u32, i32)>,
    /// The same of the meshes for the middle distance, by form.
    between: Vec<(u32, u32, i32)>,
    /// And from kilometres away.
    distant: Vec<(u32, u32, i32)>,
    /// How far from its foot a plant reaches, by form.
    reach: Vec<f32>,
    /// And how far it is in the way of who walks by, by form.
    girth: Vec<f32>,
    /// The lists of plants: first, room, then the girth of what they hold.
    lists: wgpu::Buffer,
    rooms: Vec<[u32; 4]>,
    firsts: Vec<u32>,
    grid_indices: wgpu::Buffer,
    grid_count: u32,
    flora_vertices: wgpu::Buffer,
    flora_indices: wgpu::Buffer,
    /// Raises the mountains of a patch (ground_raise.wgsl).
    raise: wgpu::ComputePipeline,
    /// The ground before any water, the way down it, and one size of valleys cut in it.
    /// The waters of the squares: laid together, their streams, what these are made of.
    waters: [wgpu::ComputePipeline; 5],
    lie: wgpu::ComputePipeline,
    stand: wgpu::ComputePipeline,
    soften: [wgpu::ComputePipeline; 2],
    cut: wgpu::ComputePipeline,
    raise_sampler: wgpu::Sampler,
    probe: wgpu::Buffer,
    probe_read: wgpu::Buffer,
    uniforms: wgpu::Buffer,
    layout: wgpu::BindGroupLayout,
    waves: Mutex<Waves>,
    /// What shines near by in a city (town/glows.rs).
    glows: wgpu::Buffer,
    looks: Looks,
    /// The buildings of the city worlds, made when one is flown over, and anew for one of another style.
    town: Mutex<Option<Arc<Town>>>,
    /// Plants there is room for in all.
    total: u32,
}

/// What is drawn over the ground, and its shadows: half a gigabyte, there only in the ground view.
struct Stock {
    shadow_views: [wgpu::TextureView; SHADOWS],
    shadow_bg: wgpu::BindGroup,
    plants_bg: wgpu::BindGroup,
    plants: wgpu::Buffer,
    args: wgpu::Buffer,
    /// The draws of `args` before any plant is sown.
    full: wgpu::Buffer,
    /// The same plants in fewer triangles, for the wider maps of the shadows.
    lean: wgpu::Buffer,
    /// The plants each map of the shadows can show (ground_casts.wgsl).
    casts: Casts,
}

/// Sorts out the plants a map of the shadows can show, one map after the other.
struct CastPrograms {
    measure: wgpu::ComputePipeline,
    choose: wgpu::ComputePipeline,
    /// Of what is shown, of each map, of the groups.
    layouts: [wgpu::BindGroupLayout; 3],
}

/// What they work on.
struct Casts {
    bg: wgpu::BindGroup,
    /// A `Cast` for each map and list.
    each: wgpu::Buffer,
    each_bg: wgpu::BindGroup,
    kept: wgpu::Buffer,
    draws: wgpu::Buffer,
    groups: wgpu::Buffer,
    groups_bg: wgpu::BindGroup,
    /// The plants, for the shaders that draw the maps.
    plants_bg: wgpu::BindGroup,
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Cast {
    x: [f32; 4],
    y: [f32; 4],
    first: u32,
    list: u32,
    reach: f32,
    spare: u32,
}

/// Bytes between two of them in their buffer.
const CAST_STRIDE: usize = 256;

struct Arrays {
    size: u32,
    /// Whether they are those of a city, whose walls have textures of their own.
    /// The style of the city they show.
    city: Option<Style>,
    /// Make-up, albedo, material, height.
    tex: [wgpu::Texture; 4],
    bg: wgpu::BindGroup,
}

pub(crate) struct Ground {
    /// What is set by hand, and the world whose table the shaders have (None: to be written anew).
    touches: Touches,
    told_hands: Option<String>,
    /// Where in the picture something is asked about, and the answer on its way.
    pick: Option<[f32; 2]>,
    picked: Option<wgpu::Buffer>,
    /// The object outlined (`Picked::outlined`) and the anchor it is told from; the whole picture as objects, and the
    /// program that draws the line.
    outlined: Option<([f32; 4], DVec3)>,
    objects: Option<[wgpu::Texture; 2]>,
    outliner: Option<wgpu::RenderPipeline>,
    pipes: Arc<OnceLock<Pipes>>,
    /// The programs asked for ahead of need, and the threads at work on them (`prepare`).
    asked: Option<(usize, Option<Style>)>,
    under_way: Vec<std::thread::JoinHandle<()>>,
    arrays: Option<Arrays>,
    stock: Option<Stock>,
    /// The plan of the city around, on the worlds that are one.
    streets: Option<Streets>,
    slots: [Option<Slot>; LAYERS],
    job: Option<(usize, PatchJob, Vec<Arc<Ready>>)>,
    /// The waters of the mountains round there (None: a world without).
    basins: Option<Basins>,
    serial: u64,
    /// Drawn since the last `update`.
    shown: bool,
    /// The maps of the shadows as last drawn.
    maps: [Option<Drawn>; SHADOWS],
    /// What `mist` has drawn, and its size.
    mist: Option<([u32; 2], wgpu::TextureView)>,
    tick: u32,
    anchor: Option<DVec3>,
    /// Where the waves lie around it.
    laid: Option<Laid>,
    /// Height of the ground to clear under the camera, metres above the sea.
    pub elevation: f64,
    known: bool,
    /// The last height read, the camera it was asked for, and the calls since that one moved.
    heard_height: f64,
    /// The roof the camera goes by, metres over the deck of the city (`stand_on`); the height of that
    /// deck, and for how long the ground has been far from it (a cleft: nothing stands there), seconds.
    stand: Option<f64>,
    level: f64,
    adrift: f32,
    /// The deck of the plate one stands on, metres above the sea (`rest_on`).
    rest: Option<f64>,
    /// The plate whose ground is asked for (its middle, its dice), the one asked about with the height on
    /// its way, and the answers so far: None where no plate is after all.
    plate: Option<(DVec3, u32)>,
    asked_plate: Option<DVec3>,
    floors: Vec<(DVec3, Option<f64>)>,
    /// How far the nearest wall is while the buildings stop the camera (`bump`), metres.
    solid: Option<f64>,
    /// The buildings whose ground is asked for, those asked about with the height on its way, and the answers
    /// by their direction, with when they came: None where none stands after all.
    walls: Vec<(DVec3, u32, bool)>,
    asked_walls: Vec<DVec3>,
    feet: std::collections::HashMap<[u64; 3], (Option<f64>, u32)>,
    seen: Option<GroundCam>,
    quiet: u32,
    /// The camera the height on its way was asked for, and that of the last one read: a GPU that is
    /// late answers for where the camera was, sometimes hundreds of metres higher.
    asked_cam: Option<GroundCam>,
    heard_cam: Option<GroundCam>,
    reading: Reading,
    /// The anchor and the point under the camera when that was asked, and the radius of the planet.
    asked_at: Option<(DVec3, DVec3)>,
    asked_radius: f64,
    /// The nearest place to stand on, as the GPU found it with the last height.
    standing: Option<DVec3>,
    /// Whether one looks for such a place: it takes the GPU some milliseconds a frame.
    pub landing: bool,
    heard: std::sync::mpsc::Receiver<bool>,
    tell: std::sync::mpsc::Sender<bool>,
}

impl Ground {
    pub fn new() -> Self {
        let (tell, heard) = std::sync::mpsc::channel();
        Ground { touches: Touches::load(), told_hands: None, pick: None, picked: None, outlined: None, objects: None, outliner: None, pipes: Default::default(), asked: None, under_way: Vec::new(), arrays: None, stock: None, streets: None, slots: [None; LAYERS], job: None, basins: None, serial: 0, maps: [const { None }; SHADOWS], mist: None, tick: 0, anchor: None, laid: None, elevation: 0.0, known: false, heard_height: 0.0, stand: None, level: 0.0, adrift: 0.0, rest: None, plate: None, asked_plate: None, floors: Vec::new(), solid: None, walls: Vec::new(), asked_walls: Vec::new(), feet: Default::default(), seen: None, quiet: 0, asked_cam: None, heard_cam: None, reading: Reading::Idle, asked_at: None, asked_radius: 1.0, standing: None, landing: false, shown: false, heard, tell }
    }

    /// Whether that changes anything.
    pub fn set_touches(&mut self, t: Touches) -> bool {
        let other = t != self.touches;
        if other {
            self.touches = t;
            self.told_hands = None;
        }
        other
    }

    /// Asks what the next picture shows there, 0 to 1 from its top left corner.
    pub fn pick(&mut self, at: [f32; 2]) {
        self.pick = Some(at);
        self.picked = None;
    }

    /// The answer, once that picture is on its way to the GPU: waits for it. None: nothing there, or no ground was drawn.
    pub fn picked(&mut self, device: &wgpu::Device) -> Option<Picked> {
        self.pick = None;
        let buffer = self.picked.take()?;
        let (tell, heard) = std::sync::mpsc::channel();
        buffer.slice(..).map_async(wgpu::MapMode::Read, move |r| {
            let _ = tell.send(r.is_ok());
        });
        device.poll(wgpu::PollType::wait_indefinitely()).ok()?;
        heard.recv().ok().filter(|ok| *ok)?;
        let bytes = buffer.slice(..).get_mapped_range().ok()?;
        let pixels: Vec<[f32; 4]> = (0..PICKED as usize).flat_map(|y| bytemuck::pod_collect_to_vec::<u8, [f32; 4]>(&bytes[y * 256..][..PICKED as usize * 16])).collect();
        let [r, g, b] = [0, 1, 2].map(|k| touches::half(u16::from_le_bytes([bytes[PICKED as usize * 256 + 2 * k], bytes[PICKED as usize * 256 + 2 * k + 1]])));
        Picked::of(&pixels, PICKED as usize, 0.2126 * r + 0.7152 * g + 0.0722 * b)
    }

    /// The object to draw an outline round, of the last picture that was asked about.
    pub fn outline(&mut self, what: Option<&Picked>) {
        self.outlined = what.and_then(Picked::outlined).zip(self.anchor);
        self.objects = None;
    }

    /// Draws it over the finished picture, of the format `output`.
    pub fn draw_outline(&mut self, device: &wgpu::Device, encoder: &mut wgpu::CommandEncoder, target: &wgpu::TextureView, output: wgpu::TextureFormat) {
        // (Far away the anchor moves, and the object is out of sight.)
        let (Some((own, anchor)), Some([seen, _])) = (self.outlined, &self.objects) else { return };
        if self.anchor != Some(anchor) {
            return;
        }
        let line = self.outliner.get_or_insert_with(|| {
            let module = device.create_shader_module(wgpu::include_wgsl!("shaders/outline.wgsl"));
            device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                label: Some("outline"),
                layout: None,
                vertex: wgpu::VertexState { module: &module, entry_point: None, compilation_options: Default::default(), buffers: &[] },
                fragment: Some(wgpu::FragmentState { module: &module, entry_point: None, compilation_options: Default::default(), targets: &[Some(wgpu::ColorTargetState { format: output, blend: Some(wgpu::BlendState::ALPHA_BLENDING), write_mask: wgpu::ColorWrites::COLOR })] }),
                primitive: Default::default(),
                depth_stencil: None,
                multisample: Default::default(),
                multiview_mask: None,
                cache: None,
            })
        });
        let own = crate::buffer_init(device, "outline", bytemuck::bytes_of(&own), wgpu::BufferUsages::UNIFORM);
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("outline"),
            layout: &line.get_bind_group_layout(0),
            entries: &[wgpu::BindGroupEntry { binding: 0, resource: wgpu::BindingResource::TextureView(&seen.create_view(&Default::default())) }, wgpu::BindGroupEntry { binding: 1, resource: own.as_entire_binding() }],
        });
        let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("outline"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment { view: target, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Load, store: wgpu::StoreOp::Store } })],
            ..Default::default()
        });
        pass.set_pipeline(line);
        pass.set_bind_group(0, &bg, &[]);
        pass.draw(0..3, 0..1);
    }

    /// Another planet: its patches go.
    pub fn reset(&mut self) {
        self.basins = None;
        self.slots = [None; LAYERS];
        self.job = None;
        self.maps = [const { None }; SHADOWS];
        self.anchor = None;
        self.laid = None;
        self.known = false;
        self.elevation = 0.0;
        self.stand = None;
        self.rest = None;
        self.plate = None;
        self.floors.clear();
        self.solid = None;
        self.walls.clear();
        self.asked_walls.clear();
        self.feet.clear();
        self.standing = None;
        self.asked_cam = None;
        self.heard_cam = None;
    }

    /// Lets the textures go too (back in orbit).
    pub fn release(&mut self) {
        self.reset();
        self.arrays = None;
        self.stock = None;
        self.streets = None;
    }

    /// How high the eye is, metres above the sea. The altitude is that over the ground low down, and as
    /// from orbit that over the sphere where the orbit begins: the ground must be no nearer and no
    /// farther when the low flight takes over.
    fn eye_height(&self, p: &Preset, cam: &GroundCam) -> f64 {
        let r = radius(p);
        let over = self.elevation - datum(p) * per_height(p, cam);
        self.elevation + from_afar(cam.altitude / r, over / r) * r
    }

    /// The camera the other layers see (planet radii, world space).
    pub fn camera(&self, p: &Preset, view: &View, cam: &GroundCam) -> Camera {
        let spin = spin_angle(p, view);
        let world = |v: DVec3| tilt_fwd(p, yrot(v.as_vec3(), spin));
        let (_, up, fwd) = cam.axes();
        let r = 1.0 + (self.eye_height(p, cam) - datum(p) * per_height(p, cam)) / radius(p);
        let eye = world(DVec3::from(cam.dir)).normalize() * r as f32;
        Camera { gaze: Some([eye, world(fwd).normalize(), world(up).normalize()]), distance: r as f32, fov_y: cam.fov() as f32, ..view.camera }
    }

    /// The patch a level wants around the camera, and whether the view needs it at all.
    fn wanted(p: &Preset, cam: &GroundCam, level: usize) -> Option<(DVec3, f64)> {
        let half = half_size(p, level);
        if level + 1 < levels(p) && half < cam.altitude * 0.25 {
            return None;
        }
        // Around the camera, wherever it looks: a patch laid elsewhere has its heights at other
        // points, and the ground would rise and sink (by metres near cliffs) as the head turns.
        Some((DVec3::from(cam.dir), half))
    }

    /// Keeps the patches in step with the camera: works on one at a time, `rows` rows a call
    /// (u32::MAX: all of them at once, fully shown). `whole`: the altitudes of the planet, and its material. True while
    /// there is work left.
    #[allow(clippy::too_many_arguments)]
    pub fn update(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, generator: &Generator, p: &Preset, whole: [&wgpu::TextureView; 2], cam: &GroundCam, size: u32, rows: u32, dt: f32) -> bool {
        self.listen(device, dt, cam.altitude);
        let shown = std::mem::take(&mut self.shown);
        if self.seen == Some(*cam) {
            self.quiet = self.quiet.saturating_add(1);
        } else {
            self.seen = Some(*cam);
            self.quiet = 0;
        }
        let city = p.is_city_world().then(|| Style::of(p));
        // (Under a city the ground is only what lies in its gaps: `CITY_PATCH` is enough.)
        let size = size.clamp(256, if city.is_some() { CITY_PATCH } else { 2048 });
        // (So high over a city nothing of its ground is drawn, only its map: no room is taken for it yet.)
        let high = city.is_some() && cam.altitude > CITY_HIGH;
        if self.arrays.as_ref().is_some_and(|a| a.size != size || a.city != city) {
            self.arrays = None;
        }
        self.pipes.get_or_init(|| Pipes::new(device, queue));
        if self.arrays.is_none() && !high {
            self.reset();
            let pipes = self.pipes.get().expect("pipelines");
            self.arrays = Some(Arrays::new(device, size, pipes, city.map(|s| pipes.town(device, queue, s)).as_deref()));
        }
        if self.stock.is_none() && !high {
            self.stock = Some(Stock::new(device, self.pipes.get().expect("pipelines")));
        }
        let r = radius(p);
        let now = rows == u32::MAX;
        let mut planning = false;
        if city.is_some() {
            let pipes = self.pipes.get().expect("pipelines");
            if self.streets.as_ref().is_none_or(|s| !s.serves(p, r)) {
                self.streets = Some(Streets::new(device, &pipes.streets, p, r));
            }
            planning = self.streets.as_mut().is_some_and(|s| s.update(device, queue, DVec3::from(cam.dir).normalize(), now));
        } else {
            self.streets = None;
        }
        if self.arrays.is_none() {
            return planning;
        }
        // The waters come before the ground they run on.
        let mut flowing = false;
        if strength(p) > 0.0 {
            let basins = self.basins.get_or_insert_with(|| Basins::new(p, strength(p)));
            let mut squares = Vec::new();
            for level in (0..levels(p)).rev() {
                if let Some((c, half)) = Self::wanted(p, cam, level) {
                    squares.extend(basins.under(level, c, half));
                }
            }
            flowing = basins.update(device, queue, generator, p, &squares, rows);
        }
        loop {
            // New patches fade in; the ones they hide go once they are in full view.
            for k in 0..LAYERS {
                let Some(mut s) = self.slots[k] else { continue };
                s.fade = if now { 1.0 } else { (s.fade + dt / 0.7).min(1.0) };
                self.slots[k] = Some(s);
                let half = half_size(p, s.level);
                let off = DVec3::from(cam.dir).distance(center(&s.spec)) * r;
                let hidden = self.slots.iter().flatten().any(|o| o.level == s.level && o.serial > s.serial && o.fade >= 1.0);
                if hidden || off > half * 1.6 || cam.altitude > half * 12.0 {
                    self.slots[k] = None;
                }
            }
            if self.job.is_none() {
                // The widest first: something always covers the view.
                for level in (0..levels(p)).rev() {
                    let Some((c, half)) = Self::wanted(p, cam, level) else { continue };
                    let have = self.slots.iter().flatten().any(|s| s.level == level && center(&s.spec).distance(c) * r < half * 0.3);
                    if have || !self.slots.iter().any(|s| s.is_none()) {
                        continue;
                    }
                    // (Until its waters are known, the wider ones stand for it.)
                    let mut under = Vec::new();
                    if let Some(b) = &self.basins {
                        let Some(ready) = b.ready(&b.under(level, c, half)) else { continue };
                        under = ready;
                    }
                    let spec = PatchSpec { center: c.as_vec3().normalize().to_array(), half_tan: (half / r).tan() as f32, size };
                    self.job = Some((level, generator.start_ground_patch(device, queue, p, spec), under));
                    break;
                }
            }
            let Some((level, job, _)) = self.job.as_mut() else { break };
            let level = *level;
            if let Some(t) = generator.advance_patch(device, queue, job, rows) {
                let under = self.job.take().map(|j| j.2).unwrap_or_default();
                let waters = self.basins.as_ref().map(|b| (&b.survey, &under[..]));
                if let Some(k) = self.slots.iter().position(|s| s.is_none()) {
                    self.arrays.as_ref().expect("arrays").fill(device, queue, self.pipes.get().expect("pipes"), p, whole, k as u32, &t, waters);
                    self.serial += 1;
                    self.slots[k] = Some(Slot { level, spec: t.spec, fade: if now { 1.0 } else { 0.0 }, serial: self.serial });
                }
            }
            if !now {
                break;
            }
        }
        planning || flowing || self.job.is_some() || self.slots.iter().flatten().any(|s| s.fade < 1.0)
            // (Its height is found as it is drawn: not where the look from orbit has it all.)
            || (city.is_none() || shown) && (!self.known || self.quiet < 6 || self.stand.is_none() && self.rest.is_none() && ((self.heard_height - self.elevation).abs() > 0.3 || !self.heard_here(p, cam)))
    }

    /// Whether the last height read is that of the ground under this very camera.
    fn heard_here(&self, p: &Preset, cam: &GroundCam) -> bool {
        self.heard_cam.is_some_and(|h| {
            let off = DVec3::from(h.dir).distance(DVec3::from(cam.dir)) * radius(p);
            off <= (cam.altitude * 0.05).max(0.3) && (h.altitude / cam.altitude).ln().abs() < 0.2
        })
    }

    /// How low the camera may go before the height of the ground is known any closer to it, metres.
    pub fn safe_altitude(&self, p: &Preset, cam: &GroundCam) -> f64 {
        let Some(h) = self.heard_cam else { return cam.altitude };
        let off = DVec3::from(h.dir).distance(DVec3::from(cam.dir)) * radius(p);
        (h.altitude * 0.45).max(off * 0.5)
    }

    /// The height of the ground under the camera, as the GPU found it a frame or two ago.
    fn listen(&mut self, device: &wgpu::Device, dt: f32, altitude: f64) {
        // The camera eases over the relief.
        if let Some(rest) = self.rest {
            self.elevation = rest;
        } else if let Some(stand) = self.stand {
            // (It goes by the roofs it was told of: only the lie of the land comes from the GPU.)
            let off = self.heard_height - self.level;
            if off.abs() < 40.0 {
                self.level += off * (1.0 - (-dt as f64 * 2.5).exp());
                self.adrift = 0.0;
            } else {
                self.adrift += dt;
            }
            self.elevation = self.level + stand;
        } else if self.known {
            self.elevation += (self.heard_height - self.elevation) * (1.0 - (-dt as f64 * 5.0).exp());
            // (Never so slowly that the eye would go under it.)
            self.elevation = self.elevation.max(self.heard_height - 0.6 * altitude);
        }
        let Some(pipes) = self.pipes.get() else { return };
        if self.reading == Reading::Recorded {
            let tell = self.tell.clone();
            pipes.probe_read.slice(..).map_async(wgpu::MapMode::Read, move |r| {
                let _ = tell.send(r.is_ok());
            });
            self.reading = Reading::Mapping;
        }
        if self.reading == Reading::Mapping {
            let _ = device.poll(wgpu::PollType::Poll);
            if let Ok(ok) = self.heard.try_recv() {
                self.reading = Reading::Idle;
                if ok {
                    let all = pipes.probe_read.slice(..).get_mapped_range().map(|d| <[f32; PROBED]>::try_from(bytemuck::cast_slice::<u8, f32>(&d[..])).unwrap_or_default()).unwrap_or_default();
                    pipes.probe_read.unmap();
                    let v = all[0];
                    if let (Some((anchor, dir)), true) = (self.asked_at.filter(|_| self.landing), all.iter().all(|x| x.is_finite())) {
                        let (e, n) = compass(anchor);
                        self.standing = Some((dir + (e * all[2] as f64 - n * all[3] as f64) / self.asked_radius).normalize());
                    }
                    if let Some(d) = self.asked_plate.take() {
                        // (It may change a little as the ground is made finer.)
                        self.floors.retain(|f| f.0 != d);
                        self.floors.insert(0, (d, Some(all[1] as f64).filter(|h| *h > 0.0)));
                        self.floors.truncate(16);
                    }
                    if self.feet.len() > 20_000 {
                        self.feet.clear();
                    }
                    for (d, h) in self.asked_walls.drain(..).zip(&all[4..]) {
                        self.feet.insert(key(d), (Some(*h as f64).filter(|h| *h > 0.0), self.tick));
                    }
                    let v = if v.is_finite() { v as f64 } else { 0.0 };
                    self.heard_height = v;
                    self.heard_cam = self.asked_cam;
                    if !self.known {
                        self.level = v;
                        self.elevation = self.rest.unwrap_or(v + self.stand.unwrap_or(0.0));
                        self.known = true;
                    }
                }
            }
        }
    }

    /// Starts or stops looking for a place to stand on.
    pub fn look_for_standing(&mut self, on: bool) {
        if self.landing != on {
            self.landing = on;
            self.standing = None;
        }
    }

    /// A place close by to stand on: dry, nearly level, not in a thicket (once patches are there).
    pub fn standing(&self) -> Option<[f64; 3]> {
        let fine = self.slots.iter().flatten().any(|s| s.level == 0 && s.fade >= 1.0);
        self.standing.filter(|_| fine).map(|d| d.to_array())
    }

    /// How near things are drawn: nearer than a wall one goes along.
    pub(crate) fn near_plane(&self, p: &Preset, cam: &GroundCam) -> f64 {
        near_plane(p, cam.altitude).min(self.solid.filter(|d| *d > 0.0).map_or(f64::INFINITY, |d| (d * 0.35).max(0.06)))
    }

    /// Which way to look from where one stands, if it is a square of a city: clockwise from north.
    pub fn outlook(&self, dir: [f64; 3]) -> Option<f64> {
        let dir = DVec3::from(dir).normalize();
        let to = self.streets.as_ref()?.outlook(dir)? - dir;
        let (e, n) = compass(dir);
        // (Off the middle of the picture.)
        Some(to.dot(e).atan2(to.dot(n)) + 0.12)
    }

    /// Has the altitude over a city count from a surface so many metres over its deck, at once, instead of
    /// what the GPU finds under the camera; None: as usual again, eased.
    pub fn stand_on(&mut self, stand: Option<f64>) {
        if let Some(h) = stand {
            if self.stand.is_none() {
                self.level = self.elevation;
                self.adrift = 0.0;
            }
            self.elevation = self.level + h;
        }
        self.stand = stand;
    }

    /// Has the altitude count from a plate whose deck is so many metres above the sea, at once; None: from the
    /// city again, at once too.
    pub fn rest_on(&mut self, rest: Option<f64>) {
        match rest {
            Some(h) => self.elevation = h,
            None if self.rest.is_some() => self.elevation = self.heard_height,
            None => {}
        }
        self.rest = rest;
    }

    /// Has the buildings of a city stop the camera, the nearest so many metres off (0: it is in one after all, which
    /// draws aside); None: it goes over the low ones and through the others.
    pub fn bump(&mut self, solid: Option<f64>) {
        self.solid = solid;
        if solid.is_none() {
            self.walls.clear();
        }
    }

    /// What the buildings within `reach` metres of a direction fill, those the GPU has told the ground of; it is asked
    /// about the others, the nearest first.
    pub fn walls(&mut self, p: &Preset, dir: [f64; 3], reach: f32) -> Option<town::walls::Walls> {
        let pipes = self.pipes.get().filter(|_| self.known)?;
        let town = pipes.town.lock().unwrap_or_else(|e| e.into_inner()).clone()?;
        let dir = DVec3::from(dir).normalize();
        let mut near: Vec<_> = self.streets.as_ref()?.houses(dir, reach).into_iter().map(|h| (self.feet.get(&key(h.dir)).copied(), h)).collect();
        near.sort_by(|(a, x), (b, y)| a.map(|a| a.1).cmp(&b.map(|b| b.1)).then(x.dir.distance_squared(dir).total_cmp(&y.dir.distance_squared(dir))));
        self.walls = near.iter().take(town::ASKED).map(|(_, h)| (h.dir, h.own, h.hangs())).collect();
        Some(town::walls::Walls::new(near.into_iter().filter_map(|(f, h)| Some((h, f?.0?))), town.solids.clone(), dir, radius(p)))
    }

    /// The level the city lives on under the camera, metres above the sea, whatever one stands on.
    pub fn city_level(&self) -> f64 {
        if self.rest.is_some() { self.heard_height } else { self.elevation }
    }

    pub fn resting(&self) -> Option<f64> {
        self.rest
    }

    /// The plates that hover within `reach` metres of a direction, once the city is planned there.
    pub fn plates(&self, dir: [f64; 3], reach: f32) -> Vec<town::decks::Plate> {
        let Some((pipes, streets)) = self.pipes.get().zip(self.streets.as_ref()) else { return Vec::new() };
        let town = pipes.town.lock().unwrap_or_else(|e| e.into_inner()).clone();
        town.map_or(Vec::new(), |t| streets.plates(&t, DVec3::from(dir).normalize(), reach))
    }

    /// The height of the foot of a plate above the sea, which the GPU is asked for; None until it has answered, or
    /// if none is there.
    pub fn foot_of(&mut self, plate: Option<&town::decks::Plate>) -> Option<f64> {
        self.plate = plate.map(|l| (l.dir, l.own));
        let l = plate?;
        self.floors.iter().find(|f| f.0 == l.dir).and_then(|f| f.1).map(|h| h + l.lift)
    }

    /// For how long the ground has been far below the city one is told to stand on, seconds.
    pub fn adrift(&self) -> f32 {
        if self.stand.is_some() { self.adrift } else { 0.0 }
    }

    /// The buildings of the city within `reach` metres of a direction, once it is planned there.
    pub fn rooftops(&self, dir: [f64; 3], reach: f32) -> Option<town::roofs::Rooftops> {
        let pipes = self.pipes.get()?;
        let town = pipes.town.lock().unwrap_or_else(|e| e.into_inner()).clone()?;
        Some(self.streets.as_ref()?.rooftops(&town, DVec3::from(dir).normalize(), reach)).filter(|r| !r.is_empty())
    }

    /// Whether the height under the camera is settled (for still pictures).
    pub fn settle(&mut self, device: &wgpu::Device) {
        self.known = false;
        for _ in 0..200 {
            self.listen(device, 1.0, f64::INFINITY);
            if self.known || self.reading == Reading::Idle {
                break;
            }
            let _ = device.poll(wgpu::PollType::wait_indefinitely());
        }
    }

    /// Gets ready, on threads of their own, what the ground of `p` needs before it can be drawn:
    /// half a second, and many the first time on a machine. True once nothing is under way.
    pub fn prepare(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, generator: &Generator, p: &Preset) -> bool {
        let v = variant(p);
        let city = p.is_city_world().then(|| Style::of(p));
        if self.asked != Some((v, city)) {
            self.asked = Some((v, city));
            let (pipes, own, queue) = (self.pipes.clone(), device.clone(), queue.clone());
            if let Some(style) = city {
                let (pipes, own, queue) = (pipes.clone(), own.clone(), queue.clone());
                self.under_way.push(std::thread::spawn(move || {
                    pipes.get_or_init(|| Pipes::new(&own, &queue)).town(&own, &queue, style);
                }));
            }
            self.under_way.push(std::thread::spawn(move || {
                pipes.get_or_init(|| Pipes::new(&own, &queue)).programs(&own, v);
            }));
            self.under_way.push(std::thread::spawn(generator.ground_preparation(device, p)));
        }
        // (One that failed counts as done: the work is then tried again on landing.)
        self.under_way.retain(|t| !t.is_finished());
        self.under_way.is_empty()
    }

    /// Compiles in a thread what most worlds need, before one is come near to: the first time a new
    /// version of the program does it, it takes tens of seconds.
    pub fn warm(&self, device: &wgpu::Device, queue: &wgpu::Queue) {
        let (pipes, own, queue) = (self.pipes.clone(), device.clone(), queue.clone());
        std::thread::spawn(move || {
            let pipes = pipes.get_or_init(|| Pipes::new(&own, &queue));
            for v in [0, (flora::CITY + 1 - TROPICAL) as usize, BARREN] {
                pipes.programs(&own, v);
            }
        });
    }

    /// The textures its picture is finished with.
    pub fn looks(&self) -> Option<&Looks> {
        self.pipes.get().map(|p| &p.looks)
    }

    /// How high the clouds begin, metres above the sea: well above the ground one flies over.
    pub fn cloud_base(&self) -> f32 {
        (1650.0 + 0.85 * (self.city_level() - 300.0).max(0.0)) as f32
    }

    /// What its camera sees, planet-fixed.
    pub fn sees(&self, p: &Preset, cam: &GroundCam, aspect: f64) -> Sees {
        let dir = DVec3::from(cam.dir).normalize();
        let (right, up, fore) = cam.axes();
        let ty = (cam.fov() * 0.5).tan();
        Sees { eye: dir * (radius(p) + self.eye_height(p, cam)), right: right * ty * aspect, up: up * ty, fore }
    }

    /// `jitter`: how far the picture is shifted, in clip space.
    fn uniforms(&mut self, p: &Preset, view: &View, cam: &GroundCam, aspect: f64, jitter: [f64; 2]) -> Uniforms {
        let r = radius(p);
        let dir = DVec3::from(cam.dir).normalize();
        let stay = (cam.altitude * 0.5).max(2500.0);
        let anchor = match self.anchor {
            Some(a) if a.distance(dir) * r < stay => a,
            _ => dir,
        };
        let (e, n) = compass(anchor);
        // (Far away, waves of their own.)
        self.laid = Some(match self.laid {
            Some(l) if self.anchor == Some(anchor) => l,
            Some(l) if self.anchor.is_some_and(|a| a.distance(dir) < 0.05) => l.moved(anchor, dir, r),
            _ => Laid::new(anchor, e),
        });
        self.anchor = Some(anchor);
        // x east, z south: right-handed with y up.
        let (t1, t2) = (e, -n);
        let local = |v: DVec3| DVec3::new(v.dot(t1), v.dot(anchor), v.dot(t2));
        let h = self.eye_height(p, cam);
        // dir - anchor is exact in double precision.
        let eye = local(dir - anchor) * r + local(dir) * h;
        let (right, up, fwd) = cam.axes();
        let (right, up, fwd) = (local(right), local(up), local(fwd));
        let ty = (cam.fov() * 0.5).tan();
        let tx = ty * aspect;
        let near = self.near_plane(p, cam);
        // Infinite, reversed depth: precise from the nearest branch to the horizon.
        let row = |v: DVec3, k: f64| (v * k).as_vec3().extend(0.0);
        let vp = Mat4::from_cols(row(right, 1.0 / tx) + row(fwd, jitter[0]), row(up, 1.0 / ty) + row(fwd, jitter[1]), Vec4::new(0.0, 0.0, 0.0, near as f32), row(fwd, 1.0)).transpose();
        let spin = spin_angle(p, view);
        let sun_w = Vec3::from(p.star.direction).normalize_or(Vec3::Z);
        let sun = local(yrot(tilt_inv(p, sun_w), -spin).as_dvec3()).normalize();

        // The star's view of the plants around, moved by whole texels so shadows do not crawl.
        let k = if up_close(p) { (cam.altitude / 150.0).clamp(0.14, 5.0) } else { (cam.altitude / 150.0).max((cam.altitude / 100.0).min(1.0)).clamp(0.14, 5.0) };
        let ahead = DVec3::new(fwd.x, 0.0, fwd.z);
        let shadow = [110.0 * k, 450.0 * k, 1800.0 + 200.0 * k, 8000.0].map(|half: f64| {
            let a = if sun.y.abs() > 0.95 { DVec3::X } else { DVec3::Y };
            let sx = a.cross(sun).normalize();
            let sy = sun.cross(sx);
            let c = eye + ahead * half * 0.75 - DVec3::Y * cam.altitude;
            let texel = 2.0 * half / SHADOW as f64;
            let snap = |v: f64| (v / texel).round() * texel;
            let (cx, cy, cz) = (snap(c.dot(sx)), snap(c.dot(sy)), c.dot(sun));
            let deep = half * 1.5 + if p.is_city_world() { 4500.0 } else { 1500.0 };
            let line = |v: DVec3, o: f64, k: f64, add: f64| Vec4::new((v.x * k) as f32, (v.y * k) as f32, (v.z * k) as f32, (add - o * k) as f32);
            Mat4::from_cols(line(sx, cx, 1.0 / half, 0.0), line(sy, cy, 1.0 / half, 0.0), line(-sun, -cz, 0.5 / deep, 0.5), Vec4::W).transpose().to_cols_array_2d()
        });

        // The plants' cells on the face of the cube under the camera.
        let far = if !p.is_city_world() { FARTHEST * (1.0 - smooth(12_000.0, 30_000.0, cam.altitude)) } else if cam.altitude < town::TOP { FARTHEST } else { 0.0 };
        let (face, right_f, down_f) = cube_face(dir);
        let nf = [DVec3::X, -DVec3::X, DVec3::Y, -DVec3::Y, DVec3::Z, -DVec3::Z][face];
        let w = dir.dot(nf);
        let (fa, fb) = (dir.dot(right_f) / w, dir.dot(down_f) / w);
        let da = CELL / r;
        // Cells get smaller away from the middle of the face.
        let l2 = 1.0 + fa * fa + fb * fb;
        let cells_for = |reach: f64, stride: f64| ((2.0 * reach / (stride * CELL / l2)).ceil() as i32).clamp(0, MOST_CELLS);
        // (Towards the corners of a face the cells are so small that they do not reach as far.)
        let reach = |n: i32, stride: f64| n as f64 * 0.5 * stride * CELL / l2;
        // Where the cells are smallest the rings are narrower, or there would be too many plants;
        // from high up, the inner ones are no use.
        let sown: [f64; RINGS] = std::array::from_fn(|k| {
            let Some(&s) = SOWN.get(k) else { return far };
            let s = s * (l2 / if k < 3 { 1.6 } else { 1.0 }).max(1.0).powf(-0.75);
            (s * (1.0 - smooth(1.2 * s, 2.0 * s, cam.altitude))).min(reach(MOST_CELLS, 2f64.powi(k as i32))).min(far)
        });
        let cells_in: [i32; RINGS] = std::array::from_fn(|k| {
            let from = if k == 0 { 0.0 } else { sown[k - 1] };
            // (Wide enough for the cells that shrink towards the corner of the face.)
            let room = if k < 3 { 1.0 } else { 1.15 };
            if sown[k] > from { cells_for(sown[k] * room, 2f64.powi(k as i32)) } else { 0 }
        });
        let count = cells_in[0];
        // Where the woods turn from trees to the colour of their canopy.
        let canopy = 5000.0 * (1.0 - smooth(3500.0, 8000.0, cam.altitude));
        let i0 = (fa / da).floor() as i64 - count as i64 / 2;
        let j0 = (fb / da).floor() as i64 - count as i64 / 2;
        let d0 = nf + right_f * (i0 as f64 * da) + down_f * (j0 as f64 * da);
        let cells = |t: DVec3, k: f64, w: f64| [(d0.dot(t) * k) as f32, (right_f.dot(t) * da * k) as f32, (down_f.dot(t) * da * k) as f32, w as f32];

        let shown = p.terrain.displacement as f64 * r;
        let far_look = far_look(cam);
        let per_height = per_height(p, cam);
        let base = (anchor * r).to_array().map(|v| v.rem_euclid(PERIOD) as f32);
        let spacing = 2f64.powf((cam.altitude / 180.0).log2().floor().max(if up_close(p) || on_foot(cam) { -4.0 } else { 0.0 }));
        // The small cells, the same way.
        let (small_cell, small_far) = if up_close(p) { (SMALL_CELL, SMALL_FAR) } else { (GRASS_CELL, GRASS_FAR) };
        let small_far = small_far * (1.0 - smooth(25.0, 60.0, cam.altitude));
        let db = small_cell / r;
        let small = ((2.0 * small_far / (small_cell / l2)).ceil() as i32).clamp(0, 1200);
        let (i1, j1) = ((fa / db).floor() as i64 - small as i64 / 2, (fb / db).floor() as i64 - small as i64 / 2);
        let d1 = nf + right_f * (i1 as f64 * db) + down_f * (j1 as f64 * db);
        let small_cells = |t: DVec3, k: f64, w: f64| [(d1.dot(t) * k) as f32, (right_f.dot(t) * db * k) as f32, (down_f.dot(t) * db * k) as f32, w as f32];

        let mut order: Vec<(usize, Slot)> = self.slots.iter().enumerate().filter_map(|(k, s)| s.map(|s| (k, s))).collect();
        order.sort_by(|a, b| a.1.level.cmp(&b.1.level).then(b.1.serial.cmp(&a.1.serial)));
        let mut slots = [SlotU::default(); LAYERS];
        let mut finest = 1e6;
        for (u, (layer, s)) in slots.iter_mut().zip(&order) {
            let (c, x, y) = (center_raw(&s.spec), axis(s.spec.axes().0), axis(s.spec.axes().1));
            let half = s.spec.half_tan as f64;
            // The point (x, z) lies towards anchor + (t1 x + t2 z) / R.
            let line = |v: DVec3, k: f64, w: f64| [(anchor.dot(v) * k) as f32, (t1.dot(v) / r * k) as f32, (t2.dot(v) / r * k) as f32, w as f32];
            let texel = 2.0 * half * r / s.spec.size as f64;
            finest = texel.min(finest);
            *u = SlotU { a: line(x, 1.0 / half, s.fade as f64), b: line(y, 1.0 / half, *layer as f64), c: line(c, 1.0, texel) };
        }
        let rgb = |c: planetgen_core::Rgb, w: f64| {
            let [r, g, b] = c.linear();
            [r, g, b, w as f32]
        };
        let v4 = |v: DVec3, w: f64| [v.x as f32, v.y as f32, v.z as f32, w as f32];
        let pal = &p.palette;
        let known = pal.biomes > 0.3;
        let city = p.is_city_world();
        Uniforms {
            view_proj: vp.to_cols_array_2d(),
            shadow,
            eye: v4(eye, cam.altitude),
            t1: v4(t1, r),
            up: v4(anchor, per_height),
            t2: v4(t2, shown * (p.terrain.bump * (1.0 + p.simulation())) as f64),
            base: [base[0], base[1], base[2], spacing as f32],
            sun: v4(sun, finest),
            cell: [i0 as i32, j0 as i32, count, face as i32 * 7919 + p.seed as i32 % 100_000],
            cell_a: cells(t1, r, sown[0].max(1.0)),
            cell_b: cells(t2, r, sown[1].max(1.0)),
            cell_c: cells(anchor, 1.0, l2.powf(-1.5)),
            rock: rgb(if city { p.city.color } else { pal.rock }, p.liquid.level as f64),
            beach: rgb(if city { p.city.color2 } else { pal.beach }, far.max(1.0)),
            wood: rgb(pal.lowland_wet, if up_close(p) { 430.0 } else { 700.0 }),
            trop: rgb(if city { p.city.accent } else if known { pal.tropical } else { pal.lowland_wet }, order.len() as f64),
            dry: rgb(pal.lowland_dry, 1.0 - far_look),
            right: v4(right, tx),
            fore: v4(fwd, ty),
            slots,
            flora: [kin(p) as f32, canopy.max(1.0) as f32, self.cloud_base(), (self.tick % 64) as f32],
            near: [i1 as i32, j1 as i32, small, face as i32 * 7919 + p.seed as i32 % 100_000 + 13],
            near_a: small_cells(t1, r, small_far.max(1.0)),
            near_b: small_cells(t2, r, planetgen_core::facts(p).km_per_height as f64 * 1000.0),
            near_c: small_cells(anchor, 1.0, self.landing as u32 as f64),
            waves: self.laid.as_ref().expect("waves").uniforms(t1, t2),
            rings: std::array::from_fn(|i| std::array::from_fn(|j| {
                let k = i * 4 + j;
                if k < RINGS { sown[k].max(1.0) as f32 } else { cells_in[k - RINGS] as f32 }
            })),
            lots: {
                // From a point of the tangent plane to its cell.
                let line = |t: DVec3, k: f64| DVec3::new(d0.dot(t) * k, right_f.dot(t) * da * k, down_f.dot(t) * da * k);
                let m = glam::DMat3::from_cols(line(t1, r), line(t2, r), line(anchor, 1.0)).transpose().inverse();
                let row = |i: usize, w: f32| { let v = m.row(i); [v.x as f32, v.y as f32, v.z as f32, w] };
                let c = &p.city;
                [row(1, c.greenery), row(2, if c.oceans >= 0.999 { 1.0 } else if c.coverage < 0.999 { -1.0 } else { 0.0 }), row(0, c.density.clamp(0.0, 1.0) + 4.0 * Style::of(p).number() as f32)]
            },
        }
    }

    /// Keeps the map of a city from above in step with the camera, and gives it.
    pub fn chart(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, p: &Preset, cam: &GroundCam) -> Option<&wgpu::BindGroup> {
        let s = self.streets.as_mut()?;
        // (Lower, nothing shows of it.)
        if cam.altitude > 800.0 {
            s.chart(device, queue, encoder, p, DVec3::from(cam.dir).normalize());
        }
        Some(&s.map.bg)
    }

    /// Marches through the mist of a world without cities, once `draw` has drawn what stands in it: its light, and
    /// what it lets through, at half the `size` of the picture.
    #[allow(clippy::too_many_arguments)]
    pub fn mist(&mut self, device: &wgpu::Device, encoder: &mut wgpu::CommandEncoder, p: &Preset, cam: &GroundCam, planet_bg: &wgpu::BindGroup, hdr: &wgpu::TextureView, size: [u32; 2]) -> Option<wgpu::TextureView> {
        if cam.altitude > 25_000.0 {
            return None;
        }
        let (Some(pipes), Some(arrays), Some(stock)) = (self.pipes.get(), &self.arrays, &self.stock) else { return None };
        let pipe = pipes.programs(device, variant(p)).mist.as_ref()?;
        let half = size.map(|s| s.div_ceil(2));
        if self.mist.as_ref().is_none_or(|m| m.0 != half) {
            let t = device.create_texture(&wgpu::TextureDescriptor {
                label: Some("mist"),
                size: wgpu::Extent3d { width: half[0], height: half[1], depth_or_array_layers: 1 },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: wgpu::TextureFormat::Rgba16Float,
                usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
                view_formats: &[],
            });
            self.mist = Some((half, t.create_view(&Default::default())));
        }
        let to = &self.mist.as_ref()?.1;
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("mist"), layout: &pipes.misty, entries: &[wgpu::BindGroupEntry { binding: 0, resource: wgpu::BindingResource::TextureView(hdr) }] });
        let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("mist"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment { view: to, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::BLACK), store: wgpu::StoreOp::Store } })],
            timestamp_writes: crate::clock::drawn("mist"),
            ..Default::default()
        });
        pass.set_pipeline(pipe);
        for (k, g) in [planet_bg, &arrays.bg, &stock.shadow_bg, &bg].into_iter().enumerate() {
            pass.set_bind_group(k as u32, g, &[]);
        }
        pass.draw(0..3, 0..1);
        drop(pass);
        Some(to.clone())
    }

    /// Draws what the works of a city breathe out over its picture, `scene`, for the buildings `draw` has just set up.
    #[allow(clippy::too_many_arguments)]
    pub fn plumes(&self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, p: &Preset, planet_bg: &wgpu::BindGroup, scene: &wgpu::TextureView, depth: &wgpu::TextureView, air: [&wgpu::TextureView; 2], sight: plumes::Sight) {
        let (Some(pipes), Some(arrays), Some(stock)) = (self.pipes.get(), &self.arrays, &self.stock) else { return };
        let Some(pipe) = &pipes.programs(device, variant(p)).plume else { return };
        let town = pipes.town(device, queue, Style::of(p));
        queue.write_buffer(&town.plumes.sight, 0, bytemuck::bytes_of(&sight));
        let view = wgpu::BindingResource::TextureView;
        let entries: Vec<_> = [town.plumes.sight.as_entire_binding(), view(depth), view(air[0]), view(air[1])].into_iter().enumerate().map(|(k, resource)| wgpu::BindGroupEntry { binding: k as u32, resource }).collect();
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("plumes"), layout: &pipes.sight, entries: &entries });
        let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("plumes"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment { view: scene, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Load, store: wgpu::StoreOp::Store } })],
            timestamp_writes: crate::clock::drawn("plumes"),
            ..Default::default()
        });
        pass.set_pipeline(pipe);
        pass.set_bind_group(0, planet_bg, &[]);
        pass.set_bind_group(1, &arrays.bg, &[]);
        pass.set_bind_group(2, &stock.shadow_bg, &[]);
        pass.set_bind_group(3, &bg, &[]);
        town.plumes.draw(&mut pass, &stock.plants, &town.firsts);
    }

    /// Draws the ground into the HDR target; the distance (km) goes in its alpha.
    #[allow(clippy::too_many_arguments)]
    pub fn draw(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, p: &Preset, view: &View, cam: &GroundCam, planet_bg: &wgpu::BindGroup, hdr: &wgpu::TextureView, depth: &wgpu::TextureView, aspect: f32, jitter: [f64; 2]) {
        if self.pipes.get().is_none() || self.arrays.is_none() || self.stock.is_none() {
            return;
        }
        self.shown = true;
        let mut u = self.uniforms(p, view, cam, aspect as f64, jitter);
        // The wide maps of the shadows change little from one frame to the next: each is drawn anew
        // every few frames, and in between used as it was, from where it was.
        self.tick = self.tick.wrapping_add(1);
        let sown = u.beach[3] > 50.0;
        let mut kept = [false; SHADOWS];
        // (Nothing in a city moves but what flies: its finer maps wait their turn too.)
        for k in if p.is_city_world() { 0 } else { 2 }..SHADOWS {
            let now = Drawn { anchor: self.anchor, altitude: cam.altitude, sun: [u.sun[0], u.sun[1], u.sun[2]], map: u.shadow[k], sown };
            match self.maps[k].as_ref().filter(|old| (self.tick as usize + k) % (k.max(if p.is_city_world() { 1 } else { 0 }) + 1) != 0 && old.serves(&now)) {
                Some(old) => {
                    u.shadow[k] = old.map;
                    kept[k] = true;
                }
                None => self.maps[k] = Some(now),
            }
        }
        self.pipes.get().expect("pipelines").waves.lock().unwrap_or_else(|e| e.into_inner()).update(queue, encoder, Weather::of(p), view.time);
        let (pipes, arrays, stock) = (self.pipes.get().expect("pipelines"), self.arrays.as_ref().expect("arrays"), self.stock.as_ref().expect("stock"));
        let programs = pipes.programs(device, variant(p));
        if self.told_hands.as_deref() != Some(touches::world(p)) {
            queue.write_buffer(&pipes.hands, 0, bytemuck::cast_slice(&self.touches.table(touches::world(p))));
            self.told_hands = Some(touches::world(p).into());
        }
        queue.write_buffer(&pipes.uniforms, 0, bytemuck::bytes_of(&u));
        let town = p.is_city_world().then(|| pipes.town(device, queue, Style::of(p)));
        let town = town.as_deref();
        let all = town.map_or_else(|| draws(&pipes.parts, &pipes.between, &pipes.distant, kin(p)), |t| t.draws(false));
        queue.write_buffer(&stock.args, 0, bytemuck::cast_slice(&all));
        queue.write_buffer(&stock.full, 0, bytemuck::cast_slice(&all));
        let kinds = forms(kin(p));
        let lists: Vec<[u32; 4]> = town.map_or_else(|| pipes.rooms.iter().zip(&kinds).map(|(l, &form)| [l[0], l[1], pipes.girth[form as usize].to_bits(), 0]).collect(), |t| t.rooms.clone());
        let count = lists.len();
        let firsts = town.map_or(&pipes.firsts, |t| &t.firsts);
        let (vertices, indices) = town.map_or((&pipes.flora_vertices, &pipes.flora_indices), |t| (&t.vertices, &t.indices));
        queue.write_buffer(&pipes.lists, 0, bytemuck::cast_slice(&lists));
        // What is at arm's length, as if it were a little further.
        let mut lean = all;
        if let Some(t) = town {
            lean = t.draws(true);
        } else {
            for k in 0..KINDS {
                lean.copy_within(k * 10..k * 10 + 5, (2 * KINDS + k) * 5);
            }
        }
        queue.write_buffer(&stock.lean, 0, bytemuck::cast_slice(&lean));
        encoder.clear_buffer(&pipes.caves, 0, None);
        let plants = u.beach[3] > 50.0;
        // What of the city is in view.
        let streets = self.streets.as_ref().filter(|_| town.is_some()).map(|s| {
            let anchor = self.anchor.expect("anchor");
            let (e, n) = compass(anchor);
            let (right, up, fore) = cam.axes();
            let ty = (cam.fov() * 0.5).tan();
            let look = town::Look { anchor, t1: e, t2: -n, dir: DVec3::from(cam.dir).normalize(), eye: DVec3::new(u.eye[0] as f64, u.eye[1] as f64, u.eye[2] as f64), right, up, fore, open: glam::DVec2::new(ty * aspect as f64, ty), sun: DVec3::new(u.sun[0] as f64, u.sun[1] as f64, u.sun[2] as f64), altitude: cam.altitude, elevation: self.city_level(), told: self.stand.is_some() || self.rest.is_some() || self.solid.is_some(), plate: self.plate, walls: self.walls.clone(), solid: self.solid.is_some_and(|d| d > 0.0) };
            s.light(queue, &pipes.glows, town.expect("town"), &look);
            let seen = s.see(queue, town.expect("town"), &look.framed(), self.landing);
            (s, if plants { seen } else { 0 })
        });
        {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("plants"), timestamp_writes: crate::clock::worked("plants") });
            pass.set_bind_group(0, planet_bg, &[]);
            pass.set_bind_group(1, &arrays.bg, &[]);
            pass.set_bind_group(2, &stock.plants_bg, &[]);
            if let (true, Some(dig)) = (plants, &programs.dig) {
                let g = (u.cell[2] as u32 / 16 + 2).div_ceil(8);
                for step in dig {
                    pass.set_pipeline(step);
                    pass.dispatch_workgroups(g, g, 1);
                }
            }
            if let Some(s) = &streets {
                pass.set_bind_group(3, &s.0.bg, &[]);
                if s.1 > 0 {
                    pass.set_pipeline(&programs.sow);
                    pass.dispatch_workgroups(s.1, 1, 1);
                }
            } else if plants {
                pass.set_pipeline(&programs.sow);
                let side = |n: i32| (n as u32).div_ceil(8);
                let g = side(u.cell[2].max(u.near[2]));
                if g > 0 {
                    pass.dispatch_workgroups(g, g, 1 + (u.near[2] > 0) as u32);
                }
                let g = side(u.rings[2..].iter().flatten().skip(1).fold(0.0, |a: f32, &b| a.max(b)) as i32);
                if let (true, Some(sow_far)) = (g > 0, &programs.sow_far) {
                    pass.set_pipeline(sow_far);
                    pass.dispatch_workgroups(g, g, RINGS as u32 - 1);
                }
            }
            pass.set_pipeline(&programs.sound);
            pass.dispatch_workgroups(1, 1, 1);
        }
        if self.reading == Reading::Idle {
            encoder.copy_buffer_to_buffer(&pipes.probe, 0, &pipes.probe_read, 0, PROBED as u64 * 4);
            self.reading = Reading::Recorded;
            self.asked_plate = self.plate.filter(|_| streets.is_some()).map(|l| l.0);
            self.asked_walls = self.walls.iter().filter(|_| streets.is_some()).map(|w| w.0).collect();
            self.asked_at = self.anchor.filter(|_| u.near_c[3] > 0.5).map(|a| (a, DVec3::from(cam.dir).normalize()));
            self.asked_radius = radius(p);
            self.asked_cam = Some(*cam);
        }
        let greens = town.and_then(|t| t.greens.as_ref()).filter(|_| plants && cam.altitude < 5000.0);
        let greens_bg = greens.map(|g| {
            g.sow(device, queue, encoder, u.eye, &pipes.parts, &pipes.between, &stock.plants, &stock.args);
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("greens"), layout: &pipes.stock_layouts[1], entries: &[wgpu::BindGroupEntry { binding: 3, resource: g.plants.as_entire_binding() }] })
        });
        // Near and far plants lie in lists of their own: the finest map is all among the first, the
        // widest among the others.
        let far_list = |k: usize| k < 2 * KINDS && k % 2 == 1;
        // (What the plants of a list are, whichever its mesh.)
        let forms = forms(kin(p));
        // (Lists with room for one: what its style does not build, and a level small things never have.)
        let holds = |list: usize| town.is_none_or(|t| t.rooms[list][1] > 1);
        let shows = |k: usize, list: usize| if town.is_some() {
            // (Speeders and what stands on the squares are too small for the wide maps.)
            let (kind, lod) = town::list_of(list);
            // (Each map asks for a round of its own, for each list: those of a statue end where one would no longer tell.)
            if crate::flora_city::is_statue(kind) { lod == 1 && k < 2 || lod == 2 && (k == 1 || k == 2) }
            else if crate::flora_city::is_small(kind) && !crate::flora_city::is_plate(kind) && !crate::flora_city::is_ware(kind) { lod == 1 && k < 2 || lod == 2 && k == 1 } else { lod < 4 || k == 3 }
        } else if list >= UNDERFOOT { k == 0 && u.near[2] > 0 } else { list < HORIZON && match k {
            0 => cam.altitude > 160.0 || !(far_list(list) || list >= DISTANT),
            1 => cam.altitude > 600.0 || list < DISTANT,
            // (What is at arm's length lies well within the second.)
            2 => !(2 * KINDS..3 * KINDS).contains(&list),
            _ => far_list(list) || list >= DISTANT,
        } };
        let mut each = vec![0u8; SHADOWS * MOST_LISTS * CAST_STRIDE];
        for k in 0..SHADOWS {
            let line = |r: usize| [0, 1, 2, 3].map(|c| u.shadow[k][c][r]);
            for list in 0..count {
                // (Slimmer, broader, leaning: `stand` in ground_trees.wgsl.)
                let reach = if town.is_some() { 1.3 } else { pipes.reach[forms[list] as usize] * 1.35 + 0.1 };
                let c = Cast { x: line(0), y: line(1), first: firsts[list], list: list as u32, reach, spare: 0 };
                let at = (k * MOST_LISTS + list) * CAST_STRIDE;
                each[at..at + size_of::<Cast>()].copy_from_slice(bytemuck::bytes_of(&c));
            }
        }
        queue.write_buffer(&stock.casts.each, 0, &each);
        // The nearest first: they hide much of the others, which are then never coloured.
        let rank = |k: usize| if town.is_some() { town::list_of(k).1 } else if k >= UNDERFOOT { 0 } else if k >= HORIZON { 4 } else if k >= DISTANT { 3 } else if k >= 2 * KINDS { 0 } else { 1 + k % 2 };
        let ranked = |r| (0..count).filter(move |&k| rank(k) == r && holds(k));
        if plants {
            let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("plants casting shadows"), timestamp_writes: crate::clock::worked("plants casting shadows") });
            pass.set_bind_group(0, &stock.casts.bg, &[]);
            pass.set_bind_group(1, &stock.casts.each_bg, &[0]);
            pass.set_bind_group(2, &stock.casts.groups_bg, &[]);
            pass.set_pipeline(&pipes.casts.measure);
            // (Two hundred and thirty lists at a time.)
            pass.dispatch_workgroups(MOST_LISTS as u32 / 230, 1, 1);
        }
        for k in 0..SHADOWS {
            if kept[k] {
                continue;
            }
            let casts = &stock.casts;
            if plants {
                encoder.copy_buffer_to_buffer(if k == 0 { &stock.full } else { &stock.lean }, 0, &casts.draws, 0, count as u64 * 20);
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("plants casting shadows"), timestamp_writes: crate::clock::worked("plants casting shadows") });
                pass.set_bind_group(0, &casts.bg, &[]);
                pass.set_pipeline(&pipes.casts.choose);
                for list in (0..count).filter(|&list| holds(list) && shows(k, list)) {
                    pass.set_bind_group(1, &casts.each_bg, &[((k * MOST_LISTS + list) * CAST_STRIDE) as u32]);
                    pass.dispatch_workgroups_indirect(&casts.groups, list as u64 * 12);
                }
            }
            let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
                label: Some("plant shadows"),
                depth_stencil_attachment: Some(wgpu::RenderPassDepthStencilAttachment {
                    view: &stock.shadow_views[k],
                    depth_ops: Some(wgpu::Operations { load: wgpu::LoadOp::Clear(1.0), store: wgpu::StoreOp::Store }),
                    stencil_ops: None,
                }),
                timestamp_writes: crate::clock::drawn("plant shadows"), ..Default::default()
            });
            if plants {
                pass.set_pipeline(&programs.shadows[k]);
                pass.set_bind_group(0, planet_bg, &[]);
                pass.set_bind_group(1, &arrays.bg, &[]);
                pass.set_bind_group(2, &casts.plants_bg, &[]);
                pass.set_vertex_buffer(0, vertices.slice(..));
                pass.set_index_buffer(indices.slice(..), wgpu::IndexFormat::Uint32);
                let x = std::env::var("PGX").unwrap_or_default();
                for list in (0..5).flat_map(ranked).filter(|&list| shows(k, list)).filter(|_| !x.contains(&format!("s{k}"))) {
                    pass.set_vertex_buffer(1, casts.kept.slice(firsts[list] as u64 * 4..));
                    pass.draw_indexed_indirect(&casts.draws, list as u64 * 20);
                }
                if let (Some(g), Some(bg), true) = (greens, &greens_bg, k < 2) {
                    pass.set_bind_group(2, bg, &[]);
                    g.draw(&mut pass, &pipes.flora_vertices, &pipes.flora_indices, true);
                }
            }
        }
        let flags = std::env::var("PGX").unwrap_or_default();
        if let (true, Some(t)) = (plants, town) {
            t.beacons.count(queue, encoder, &stock.args);
        }
        if let Some(t) = town {
            t.plumes.count(encoder, &stock.args);
        }
        // (Kind and level of the near squares, where there are trees on them.)
        let square = programs.leafy.as_ref().filter(|_| Style::of(p) == Style::Panes).map(|l| (l, CityForm::Plaza as usize * town::LODS + 1));
        // The depth of the buildings alone first: a wall costs far more to colour than to place, and most
        // of them are hidden. (Not the squares with trees, whose crowns are cut out of their triangles.)
        let first = programs.stand.as_ref().filter(|_| plants && !flags.contains('p'));
        if let Some(stand) = first {
            let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
                label: Some("what stands"),
                depth_stencil_attachment: Some(wgpu::RenderPassDepthStencilAttachment { view: depth, depth_ops: Some(wgpu::Operations { load: wgpu::LoadOp::Clear(0.0), store: wgpu::StoreOp::Store }), stencil_ops: None }),
                timestamp_writes: crate::clock::drawn("what stands"),
                ..Default::default()
            });
            pass.set_bind_group(0, planet_bg, &[]);
            pass.set_bind_group(1, &arrays.bg, &[]);
            pass.set_bind_group(2, &stock.shadow_bg, &[]);
            pass.set_pipeline(stand);
            pass.set_vertex_buffer(0, vertices.slice(..));
            pass.set_index_buffer(indices.slice(..), wgpu::IndexFormat::Uint32);
            for list in (0..5).flat_map(ranked).filter(|&l| square.is_none_or(|s| s.1 != l)) {
                pass.set_vertex_buffer(1, stock.plants.slice(firsts[list] as u64 * 48..));
                pass.draw_indexed_indirect(&stock.args, list as u64 * 20);
            }
        }
        let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("ground"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment {
                view: hdr,
                depth_slice: None,
                resolve_target: None,
                ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::TRANSPARENT), store: wgpu::StoreOp::Store },
            })],
            depth_stencil_attachment: Some(wgpu::RenderPassDepthStencilAttachment {
                view: depth,
                depth_ops: Some(wgpu::Operations { load: if first.is_some() { wgpu::LoadOp::Load } else { wgpu::LoadOp::Clear(0.0) }, store: wgpu::StoreOp::Store }),
                stencil_ops: None,
            }),
            timestamp_writes: crate::clock::drawn("ground"), ..Default::default()
        });
        pass.set_bind_group(0, planet_bg, &[]);
        pass.set_bind_group(1, &arrays.bg, &[]);
        pass.set_bind_group(2, &stock.shadow_bg, &[]);
        if plants {
            pass.set_pipeline(&programs.tree);
            pass.set_vertex_buffer(0, vertices.slice(..));
            pass.set_index_buffer(indices.slice(..), wgpu::IndexFormat::Uint32);
            let x = std::env::var("PGX").unwrap_or_default();
            for list in (0..5).flat_map(ranked).filter(|&l| !x.contains(&format!("r{}", rank(l))) && square.is_none_or(|s| s.1 != l)) {
                pass.set_vertex_buffer(1, stock.plants.slice(firsts[list] as u64 * 48..));
                pass.draw_indexed_indirect(&stock.args, list as u64 * 20);
            }
            if let Some((leafy, list)) = square {
                pass.set_pipeline(leafy);
                pass.set_vertex_buffer(1, stock.plants.slice(firsts[list] as u64 * 48..));
                pass.draw_indexed_indirect(&stock.args, list as u64 * 20);
            }
        }
        if let (true, Some(fade), Some(t), Some((s, _))) = (plants, &programs.fade, town, &streets) {
            pass.set_pipeline(fade);
            for (list, room) in t.fades.iter().enumerate().filter(|(_, f)| f[1] > 0) {
                pass.set_vertex_buffer(1, stock.plants.slice(room[0] as u64 * 48..));
                pass.draw_indexed_indirect(&s.fades, list as u64 * 20);
            }
        }
        if let (Some(g), Some(green)) = (greens, &programs.green) {
            pass.set_pipeline(green);
            g.draw(&mut pass, &pipes.flora_vertices, &pipes.flora_indices, false);
        }
        if let (true, Some(beacon), Some(t)) = (plants, &programs.beacon, town) {
            pass.set_pipeline(beacon);
            t.beacons.draw(&mut pass, &stock.plants, &t.firsts);
        }
        pass.set_pipeline(&programs.land);
        if let Some((s, _)) = &streets {
            pass.set_bind_group(3, &s.map.bg, &[]);
        }
        pass.set_index_buffer(pipes.grid_indices.slice(..), wgpu::IndexFormat::Uint32);
        let grids = GRIDS + (-u.base[3].log2()).max(0.0) as u32;
        let each = TILE * TILE * 6;
        // (The look from orbit stands taller than the real relief.)
        let taller = (u.up[3] as f64 / (planetgen_core::facts(p).km_per_height as f64 * 1000.0).max(1.0)).max(1.0);
        // (Where little weighs, the land stands higher than `HIGH`.)
        let high = HIGH.max(planetgen_core::facts(p).km_per_height as f64 * 1200.0);
        for level in 0..grids {
            for k in tiles_in_view(&u, level, taller, high, town.is_some()).into_iter().filter(|_| !flags.contains('L')) {
                pass.draw_indexed(k * each..(k + 1) * each, 0, level..level + 1);
            }
        }
        if up_close(p) {
            // The sea, a sheet apart (vs_land).
            pass.draw_indexed(pipes.grid_count..pipes.grid_count + 64 * 64 * 6, 0, 32..32 + grids);
        }
        let at = self.pick.take();
        if at.is_none() && self.outlined.is_none() {
            return;
        }
        drop(pass);
        // All of it once more, as kinds and matters: on the few pixels round the pointer, or all over for the outline.
        let picks = pipes.picks(device, variant(p));
        let whole = [hdr.texture().width(), hdr.texture().height()].map(|s| s as f32);
        let size = if at.is_some() { wgpu::Extent3d { width: PICKED, height: PICKED, depth_or_array_layers: 1 } } else { hdr.texture().size() };
        let target = |format, usage| {
            device.create_texture(&wgpu::TextureDescriptor { label: Some("pick"), size, mip_level_count: 1, sample_count: 1, dimension: wgpu::TextureDimension::D2, format, usage: wgpu::TextureUsages::RENDER_ATTACHMENT | usage, view_formats: &[] })
        };
        let [seen, own] = match self.objects.take().filter(|o| o[0].size() == size) {
            Some(kept) => kept,
            None => [target(wgpu::TextureFormat::Rgba32Float, wgpu::TextureUsages::COPY_SRC | wgpu::TextureUsages::TEXTURE_BINDING), target(DEPTH_FORMAT, wgpu::TextureUsages::empty())],
        };
        let (seen_view, own_view) = (seen.create_view(&Default::default()), own.create_view(&Default::default()));
        let mut pass = encoder.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("pick"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment { view: &seen_view, depth_slice: None, resolve_target: None, ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::TRANSPARENT), store: wgpu::StoreOp::Store } })],
            depth_stencil_attachment: Some(wgpu::RenderPassDepthStencilAttachment { view: &own_view, depth_ops: Some(wgpu::Operations { load: wgpu::LoadOp::Clear(0.0), store: wgpu::StoreOp::Discard }), stencil_ops: None }),
            ..Default::default()
        });
        let corner = match at {
            Some(at) => [0, 1].map(|k| (at[k].clamp(0.0, 1.0) * whole[k]).floor().min(whole[k] - 1.0) - (PICKED / 2) as f32),
            // (Without the jitter of the picture, or the line would tremble.)
            None => [0.5 * jitter[0] as f32 * whole[0], -0.5 * jitter[1] as f32 * whole[1]],
        };
        pass.set_viewport(-corner[0], -corner[1], whole[0], whole[1], 0.0, 1.0);
        pass.set_bind_group(0, planet_bg, &[]);
        pass.set_bind_group(1, &arrays.bg, &[]);
        pass.set_bind_group(2, &stock.shadow_bg, &[]);
        if plants {
            pass.set_pipeline(&picks.stands);
            pass.set_vertex_buffer(0, vertices.slice(..));
            pass.set_index_buffer(indices.slice(..), wgpu::IndexFormat::Uint32);
            for list in (0..5).flat_map(ranked) {
                pass.set_vertex_buffer(1, stock.plants.slice(firsts[list] as u64 * 48..));
                pass.draw_indexed_indirect(&stock.args, list as u64 * 20);
            }
            if let (Some(t), Some((s, _))) = (town, &streets) {
                for (list, room) in t.fades.iter().enumerate().filter(|(_, f)| f[1] > 0) {
                    pass.set_vertex_buffer(1, stock.plants.slice(room[0] as u64 * 48..));
                    pass.draw_indexed_indirect(&s.fades, list as u64 * 20);
                }
            }
        }
        if let (Some(g), Some(green)) = (greens, &picks.greens) {
            pass.set_pipeline(green);
            g.draw(&mut pass, &pipes.flora_vertices, &pipes.flora_indices, false);
        }
        if let (true, Some(beacon), Some(t)) = (plants, &picks.beacons, town) {
            pass.set_pipeline(beacon);
            t.beacons.draw(&mut pass, &stock.plants, &t.firsts);
        }
        pass.set_pipeline(&picks.land);
        if let Some((s, _)) = &streets {
            pass.set_bind_group(3, &s.map.bg, &[]);
        }
        pass.set_index_buffer(pipes.grid_indices.slice(..), wgpu::IndexFormat::Uint32);
        for level in 0..grids {
            for k in tiles_in_view(&u, level, taller, high, town.is_some()) {
                pass.draw_indexed(k * each..(k + 1) * each, 0, level..level + 1);
            }
        }
        if up_close(p) {
            pass.draw_indexed(pipes.grid_count..pipes.grid_count + 64 * 64 * 6, 0, 32..32 + grids);
        }
        drop(pass);
        if at.is_none() {
            self.objects = Some([seen, own]);
            return;
        }
        let to = device.create_buffer(&wgpu::BufferDescriptor { label: Some("pick"), size: 256 * (PICKED + 1) as u64, usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        encoder.copy_texture_to_buffer(
            seen.as_image_copy(),
            wgpu::TexelCopyBufferInfo { buffer: &to, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(256), rows_per_image: None } },
            seen.size(),
        );
        // (And the light of the pixel itself.)
        let middle = corner.map(|c| (c + (PICKED / 2) as f32) as u32);
        encoder.copy_texture_to_buffer(
            wgpu::TexelCopyTextureInfo { origin: wgpu::Origin3d { x: middle[0], y: middle[1], z: 0 }, ..hdr.texture().as_image_copy() },
            wgpu::TexelCopyBufferInfo { buffer: &to, layout: wgpu::TexelCopyBufferLayout { offset: 256 * PICKED as u64, bytes_per_row: Some(256), rows_per_image: None } },
            wgpu::Extent3d { width: 1, height: 1, depth_or_array_layers: 1 },
        );
        self.picked = Some(to);
    }
}

/// The parts of the shaders (land, trees, plants) of a `variant`.
/// The tiles of a fine grid that may show, nearest first: those behind the camera and those a
/// finer grid covers are left out. (The same grids as `vs_land`.)
fn tiles_in_view(u: &Uniforms, level: u32, taller: f64, high: f64, city: bool) -> Vec<u32> {
    let (side, across) = (GRID, GRID / TILE);
    let (low, high) = (LOW * taller - if city { town::ABYSS } else { 0.0 }, high * taller);
    let half = side as f64 * 0.5;
    let r = u.t1[3] as f64;
    let eye = DVec3::new(u.eye[0] as f64, u.eye[1] as f64, u.eye[2] as f64);
    let step = |level: u32| u.base[3] as f64 * 2f64.powi(level as i32);
    let centre = |s: f64, v: f64| (v / (2.0 * s) + 0.5).floor() * 2.0 * s;
    let s = step(level);
    let (cx, cz) = (centre(s, eye.x), centre(s, eye.z));
    // Lines of the view matrix: across, up, forward.
    let line = |k: usize| DVec3::new(u.view_proj[0][k] as f64, u.view_proj[1][k] as f64, u.view_proj[2][k] as f64);
    let (x, y, w) = (line(0), line(1), line(3));
    let sides = [w + x, w - x, w + y, w - y, w];
    let place = |qx: f64, qz: f64, e: f64| {
        let l = (1.0 + (qx * qx + qz * qz) / (r * r)).sqrt();
        let k = (1.0 + e / r) / l;
        DVec3::new(qx * k, r * (k - 1.0), qz * k) - eye
    };
    let mut seen = Vec::new();
    for j in 0..across {
        for i in 0..across {
            // Points slide by up to two steps where the grids melt into one another.
            let span = |k: u32, c: f64| (c + ((k * TILE) as f64 - half - 2.0) * s, c + (((k + 1) * TILE) as f64 - half + 2.0) * s);
            let ((x0, x1), (z0, z1)) = (span(i, cx), span(j, cz));
            if level > 0 {
                let f = step(level - 1);
                let (fx, fz) = (centre(f, eye.x), centre(f, eye.z));
                let reach = half * f;
                if x0 > fx - reach && x1 < fx + reach && z0 > fz - reach && z1 < fz + reach {
                    continue;
                }
            }
            // (Very wide tiles bend round the planet: their corners say little.)
            if x0.abs().max(x1.abs()).max(z0.abs()).max(z1.abs()) < 0.3 * r {
                let bend = (x1 - x0).powi(2) / (2.0 * r);
                let corners = [(x0, z0), (x1, z0), (x0, z1), (x1, z1)].map(|(a, b)| [place(a, b, low - bend), place(a, b, high + bend)]);
                if sides.iter().any(|n| corners.iter().flatten().all(|c| n.dot(*c) < 0.0)) {
                    continue;
                }
            }
            let away = DVec3::new((x0 + x1) * 0.5 - eye.x, 0.0, (z0 + z1) * 0.5 - eye.z).length();
            seen.push((away, j * across + i));
        }
    }
    seen.sort_by(|a, b| a.0.total_cmp(&b.0));
    seen.into_iter().map(|t| t.1).collect()
}

fn parts(variant: usize) -> [Vec<&'static str>; 3] {
    let (shared, own, sow, tones) = match variant as u32 {
        0 => ("", NO_TROPIC, NO_TROPIC_SOW, NO_TROPIC_TONES),
        v if v + TROPICAL > flora::CITY => ("", NO_TROPIC, NO_TROPIC_SOW, NO_TROPIC_TONES),
        v if v + TROPICAL > COLD => (DRYLANDS, COLD_LAND, COLD_SOW, COLD_TONES),
        v if v + TROPICAL > GRASS => (DRYLANDS, GRASS_LAND, GRASS_SOW, GRASS_TONES),
        v if v + TROPICAL > ARID => (DRYLANDS, ARID_LAND, ARID_SOW, ARID_TONES),
        v if v + TROPICAL > DESERT => (DRYLANDS, DRY, DRY_SOW, DRY_TONES),
        _ => ("", TROPIC, TROPIC_SOW, TROPIC_TONES),
    };
    // (Caves and arches only where one comes down to eye height.)
    let near = if with_caves(variant) { [CAVES, CLOSE, CAVES_LIT, CAVES, CLOSE, DIG] } else { [FAR, "", "", FAR, "", ""] };
    let [a, b, c, d, e, f] = near;
    let city = of_city(variant);
    let [plan, streets, houses, lots] = if city { CITY_PLAN } else { NO_CITY };
    let mut land = vec![shared, own, a, b, c, SHADE, MATTERS, plan, streets, TOUCHES, LAND];
    let mut trees = vec![shared, own, a, b, c, SHADE, TOUCHES, TONES, OCEAN_TONES, tones, plan, houses, TREES];
    if city {
        land.push(CITY_MAPPED);
        trees.push(beacons::SHADER);
        trees.push(plumes::SHADER);
        // (Nobody asks there where the great rings lie.)
        trees.push("fn giant_table(i: i32) -> vec4f { return vec4f(0.0); }");
    }
    [
        land,
        trees,
        vec![shared, own, d, e, f, SOW, OCEAN_SOW, sow, plan, lots, PLANTS],
    ]
}

/// The shader of the mist over a world: its ground without its colours nor its plants.
fn mist_source(variant: usize) -> String {
    let mist = crate::finish::mist_text();
    let mut parts: Vec<&str> = parts(variant)[0].clone();
    parts.pop();
    parts.push(&mist);
    source(&parts, variant)
}

/// Whether a variant is that of the world seen up close (`up_close`).
fn with_caves(variant: usize) -> bool {
    variant as u32 + TROPICAL == planetgen_core::PROVENCE + 1
}

/// The variant of the worlds without a living ground, after that of the cities.
const BARREN: usize = BIOTAS.len() + 3 - TROPICAL as usize;

/// Whether a variant is that of the cities.
fn of_city(variant: usize) -> bool {
    variant as u32 + TROPICAL == flora::CITY + 1
}

/// The ground of the usual worlds without life: no grass, no plants, no water but its seas, and lava
/// that glows. Written in for them alone: the shaders of the others stay the very same.
fn barren(text: &str) -> String {
    let mut text = text.replace("\r\n", "\n");
    for (a, b) in [
        ("struct Soil {", concat!(include_str!("shaders/ground_bare.wgsl"), "\n// The heat of the lava where `soil_at` last looked, how much of a sea of it, and the slopes the look from orbit has there.\nvar<private> ember: f32;\nvar<private> melt: f32;\nvar<private> lean: vec2f;\nfn lean_axes(d: vec3f) -> mat2x3f {\n    let t1 = normalize(cross(select(vec3f(0.0, 1.0, 0.0), vec3f(1.0, 0.0, 0.0), abs(d.y) > 0.99), d));\n    return mat2x3f(t1, cross(d, t1));\n}\nstruct Soil {")),
        ("o.make += left * vec4f(0.0, 0.5, 0.0, 0.2);", "o.make += left * vec4f(0.0, 0.0, 0.0, 0.3);"),
        ("o.mat += left * vec4f(textureSampleLevel(material_tex, lin, d, lod).r, 0.0, 0.5, 10.0);", "let whole = textureSampleLevel(surface_tex, lin, d, lod).xyz;\n        o.mat += left * vec4f(textureSampleLevel(material_tex, lin, d, lod).rg, -(whole * lean_axes(d)) / max(dot(whole, d), 0.05));"),
        ("    if (urban()) {\n        // (Its fields", "    ember = o.mat.y * step(1e-4, u.planet.z);\n    melt = o.mat.x * step(1e-4, u.planet.z);\n    let sloped = lean_axes(dir_at(q)) * o.mat.zw;\n    lean = vec2f(dot(sloped, G.t1.xyz), dot(sloped, G.t2.xyz));\n    o.mat = vec4f(o.mat.x, 0.0, -1.0, -40.0);\n    if (u.planet.z > 0.0) { o.mat.x = 0.0; }\n    if (urban()) {\n        // (Its fields"),
        ("    let soil = soil_at(q, fp);\n    let stream", "    let soil = soil_at(q, fp);\n    let plates = lava_skin(dir_at(q), fp / G.t1.w, melt);\n    let heat = ember * (1.0 - 0.62 * smoothstep(-0.15, 0.40, plates.x));\n    let slopes = lean;\n    let stream"),
        ("let far_g = big.yz * (G.t2.w / G.up.w);", "let far_g = slopes;"),
        ("var wet = select(0.0, 1.0, h <= 0.0);", "var wet = select(0.0, 1.0, h <= 0.0 && u.planet.z <= 0.0);"),
        ("var alb = soil.albedo;", "var alb = soil.albedo * mix(1.0, plates.y, 1.0 - smoothstep(0.05, 0.35, heat));\n    if (near < 1.0) { alb *= mix(hollows(q, soil.albedo, soil.texel, fp), vec3f(1.0), max(near, step(1e-4, u.planet.z))); }"),
        // (Without air the shade is black: steep triangles lit one by one would be so many holes.)
        ("if (!up_close() && near > 0.0) {\n        let real = ", "if (false) {\n        let real = "),
        ("let gaps = smoothstep(", "let gaps = 0.0 * smoothstep("),
        // (No lichen nor moss on the stones, no green shade round them.)
        ("(0.35 + 1.6 * light_), crust * 0.55);", "(0.35 + 1.6 * light_), 0.0);"),
        ("(0.34 + high * 0.55), moss * 0.75 * on);", "(0.34 + high * 0.55), 0.0);"),
        ("mix(vec3f(1.0), vec3f(0.50, 0.57, 0.42), i.tone.w", "mix(vec3f(1.0), vec3f(1.0), i.tone.w"),
        // (As in planet.wgsl, broken up by the grain of the ground near by.)
        ("    if (mono == GLASS) { col += glass_shine", "    if (heat > 0.0) {\n        let hot = clamp(heat * (1.0 + 0.5 * near * mott), 0.0, 1.0);\n        col += blackbody(mix(0.5, 1.0, hot) * u.thermal.x) * u.planet.z * pow(hot, 2.4) * 1.8 + blackbody(u.thermal.x * 0.72) * u.planet.z * heat * heat * 0.3;\n    }\n    if (mono == GLASS) { col += glass_shine"),
    ] {
        text = text.replace(a, b);
    }
    text
}

/// Which programs a world has: 0 for all but the wet tropical ones, the deserts, the arid
/// lands and the grasslands, each of which has its own.
fn variant(p: &Preset) -> usize {
    if p.has_bare_ground() {
        return BARREN;
    }
    (kin(p) + 1).saturating_sub(TROPICAL) as usize
}

/// A shader of the ground view: what they all share, then its own parts.
fn source(parts: &[&str], variant: usize) -> String {
    let text = format!("{NOISE_WGSL}\n{COMMON_WGSL}\n{LATTICE_NOISE}\n{GROUND}\n{CLOUDS}\n{SEA}\n{MONO}\n{OCEAN}\n{}", parts.join("\n"));
    if variant == 0 {
        return text;
    }
    if variant == BARREN {
        return barren(&text);
    }
    // The one world it is for, known to the compiler: it leaves the others out.
    let which = "fn biota() -> i32 { return i32(G.flora.x + 0.5); }";
    debug_assert!(text.contains(which));
    let mut text = text.replace(which, &format!("fn biota() -> i32 {{ return {}; }}", TROPICAL as usize + variant - 1));
    if of_city(variant) {
        // What only a city does with the ground, written in for it alone: even idle, a line more in
        // these shaders can shift the relief of the other worlds. Between the buildings it lies out of
        // sight; one lands on a square of the plan, at the height of the deck.
        text = text.replace("\r\n", "\n");
        let mut found = 0;
        for (a, b) in [
            ("o.rel = place(q, e) - G.eye.xyz;", "o.rel = place(q, e - select(0.0, sunk(q), e > 0.5)) - G.eye.xyz;"),
            ("if (G.near_c.w > 0.5) {", "if (G.near_c.w > 0.5 && G.lot_b.w < 0.5) {"),
            ("@group(CHART)", "@group(3)"),
            ("let sun_in = cs * mix(1.0, relief_shade(place(q, big.x + 4.0), fp), near) * tree_shade(p, up_l);", "let sun_in = town_sun(cs, q, p, up_l, big.x, fp, near);"),
            ("let old = soil.albedo * (", "let old = town_top(q, p) * soil.albedo * ("),
            ("struct PlantOut {\n    @builtin(position) pos: vec4f,", "struct PlantOut {\n    @builtin(position) @invariant pos: vec4f,"),
            ("    o.normal = pn[1];\n", "    // (Those that pass from one mesh to the next only throw their shadow from here.)\n    if (i.look.w > 900.0) { o.pos = vec4f(0.0, 0.0, 0.0, 0.0); }\n    o.normal = pn[1];\n"),
            ("        o.uv.y += o.model.y - built(i,", "        // (A sign has measures of its own: neon_sign in ground_city_neon.wgsl.)\n        if (is_lump(i)) { o.uv = vec2f(o.model.x + 0.6 * o.model.z, o.model.y + 0.6 * o.model.z); return o; }\n        if ((abs(i.part.x - 42.0) < 0.5 && (city_style() == 2 || city_style() > 6)) || (i.part.x > 43.5 && i.part.x < 99.0)) { o.uv = i.uv * 64.0; return o; }\n        o.uv.y += o.model.y - built(i,"),
            // (Only the plants of the towns to come go through fs_plant there: town/greens.rs.)
            ("    if (part > 19.5) { turn_shade(i.pos.xy); return house(i, uv_x, uv_y, at_x, at_y); }\n", ""),
            ("leaf = city_leaf(tint);", "leaf = i.tone.rgb;"),
            ("    if (foggy(mono)) { let at", "    col += alb * lamps_on(i.at, n, vec3f(0.0), 0.0);\n    if (foggy(mono)) { let at"),
            ("(kind < 14 || kind > 19)", "(kind < 14 || kind == 20 || kind == 21 || kind > 23)"),
            ("array<Args, 47>", "array<Args, 920>"),
            ("array<vec4u, 47>", "array<vec4u, 920>"),
            ("bad += 700.0 * city_shut(q);", "bad += 9000.0 * built_at(q, 0.5);"),
            ("probe[3] = to.y;", "probe[3] = to.y;\n    city_sound(top);"),
        ] {
            found += text.contains(a) as u32;
            text = text.replace(a, b);
        }
        // (Each of them in one of its three shaders.)
        debug_assert!(found > 0);
    }
    if variant as u32 + TROPICAL <= COLD || of_city(variant) {
        return text;
    }
    // The cold lands keep some of their ice and of their warm ground clear of snow.
    text.replace("let ice = max(soil.mat.y, seasonal_cover(dir_at(q), 0.0).y);", "let ice = max(soil.mat.y, seasonal_cover(dir_at(q), 0.0).y) * select(1.0 - swept(soil.mat.z), 1.0, wet > 0.5);")
        .replace("let snow = max(cover.x, soil.mat.y * near) * (1.0 - cliff * 0.8);", "let snow = max(cover.x, soil.mat.y * near) * (1.0 - cliff * 0.9) * (1.0 - 0.85 * swept(soil.mat.z) * near) * (1.0 - 0.9 * snow_free(soil.make.y) * near);")
        .replace("fp < soil.texel * 2.0)", "fp < soil.texel * pool_reach())")
        .replace("vec3f(0.82, 0.85, 0.9) * mix(1.0, 0.8 + 0.14 * mott, near), snow)", "snow_tone(lp, mott, near), snow)")
}

/// The nearest that is drawn, metres. (Towers stand close to one who flies between them.)
fn near_plane(p: &Preset, altitude: f64) -> f64 {
    (altitude * 0.04).clamp(0.06, if p.is_city_world() { 4.0 } else { 5000.0 })
}

/// The draw commands of a world's plants, none sown yet: list by list, the mesh of its flora.
fn draws(parts: &[(u32, u32, i32)], between: &[(u32, u32, i32)], distant: &[(u32, u32, i32)], biota: u32) -> Vec<u32> {
    // (The world seen up close has meshes of its own for the middle distance.)
    let near = |form: flora::Form| if biota == planetgen_core::PROVENCE { parts[form as usize * 2] } else { between[form as usize] };
    flora::middle(biota)
        .iter()
        .flat_map(|&form| [near(form), parts[form as usize * 2 + 1]])
        .chain(flora::close(biota).iter().map(|&form| parts[form as usize * 2]))
        .chain([flora::Form::Cave, flora::Form::Tunnel].map(|form| parts[form as usize * 2]))
        // (Those of a world of its own meshes, by what they stand for.)
        .chain(flora::slots(biota).map(|form| if matches!(form, flora::Form::Lavender | flora::Form::Boulder) { parts[form as usize * 2 + 1] } else { distant[form as usize] }))
        .chain(flora::slots(biota).map(|form| distant[form as usize]))
        .chain(flora::SMALL.map(|form| parts[form as usize * 2]))
        .flat_map(|(first, count, base)| [count, 0, first, base as u32, 0])
        .collect()
}

/// The form of the plants of each list (`draws`).
fn forms(biota: u32) -> Vec<flora::Form> {
    flora::middle(biota)
        .into_iter()
        .zip(flora::middle(biota))
        .flat_map(|(near, far)| [near, far])
        .chain(flora::close(biota))
        .chain([flora::Form::Cave, flora::Form::Tunnel])
        .chain(flora::slots(biota))
        .chain(flora::slots(biota))
        .chain(flora::SMALL)
        .collect()
}

fn axis(v: [f32; 3]) -> DVec3 {
    Vec3::from(v).as_dvec3()
}

fn center_raw(s: &PatchSpec) -> DVec3 {
    axis(s.center)
}

fn center(s: &PatchSpec) -> DVec3 {
    axis(s.center).normalize()
}

/// The cube face a direction falls on, with the face's axes (cube_sphere_mesh in lib.rs).
fn cube_face(d: DVec3) -> (usize, DVec3, DVec3) {
    let a = d.abs();
    let face = if a.x >= a.y && a.x >= a.z { usize::from(d.x < 0.0) } else if a.y >= a.z { 2 + usize::from(d.y < 0.0) } else { 4 + usize::from(d.z < 0.0) };
    let (r, w) = [
        (-DVec3::Z, -DVec3::Y),
        (DVec3::Z, -DVec3::Y),
        (DVec3::X, DVec3::Z),
        (DVec3::X, -DVec3::Z),
        (DVec3::X, -DVec3::Y),
        (-DVec3::X, -DVec3::Y),
    ][face];
    (face, r, w)
}

impl Arrays {
    fn new(device: &wgpu::Device, size: u32, pipes: &Pipes, town: Option<&Town>) -> Self {
        let tex = ["ground make-up", "ground albedo", "ground material", "ground height"].map(|label| {
            let height = label == "ground height";
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some(label),
                size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: LAYERS as u32 },
                mip_level_count: if height { 1 } else { size.ilog2() + 1 },
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                // (The generated height, and what the mountains gain near the ground.)
                format: if height { wgpu::TextureFormat::Rg32Float } else { wgpu::TextureFormat::Rgba16Float },
                usage: wgpu::TextureUsages::TEXTURE_BINDING | if height { wgpu::TextureUsages::STORAGE_BINDING } else { wgpu::TextureUsages::COPY_DST },
                view_formats: &[],
            })
        });
        let views = tex.each_ref().map(|t| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() }));
        let mut entries = vec![wgpu::BindGroupEntry { binding: 0, resource: pipes.uniforms.as_entire_binding() }];
        entries.extend(views.iter().enumerate().map(|(k, v)| wgpu::BindGroupEntry { binding: k as u32 + 1, resource: wgpu::BindingResource::TextureView(v) }));
        let waves = pipes.waves.lock().unwrap_or_else(|e| e.into_inner());
        entries.push(wgpu::BindGroupEntry { binding: 5, resource: wgpu::BindingResource::TextureView(&waves.view) });
        entries.push(wgpu::BindGroupEntry { binding: 6, resource: wgpu::BindingResource::Sampler(&waves.sampler) });
        entries.push(wgpu::BindGroupEntry { binding: 7, resource: wgpu::BindingResource::TextureView(&pipes.looks.tiles) });
        entries.push(wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::TextureView(&pipes.looks.puffs) });
        entries.push(wgpu::BindGroupEntry { binding: 9, resource: wgpu::BindingResource::Sampler(&pipes.looks.sampler) });
        // (On the other worlds something of the same shape, that nothing reads.)
        let [walls, slopes, grain, heights, shops] = town.map_or([&pipes.looks.tiles; 5], |t| [&t.looks.a, &t.looks.b, &t.looks.close, &t.looks.relief, &t.looks.shops]);
        entries.push(wgpu::BindGroupEntry { binding: 10, resource: wgpu::BindingResource::TextureView(walls) });
        entries.push(wgpu::BindGroupEntry { binding: 11, resource: wgpu::BindingResource::TextureView(slopes) });
        entries.push(wgpu::BindGroupEntry { binding: 12, resource: wgpu::BindingResource::TextureView(grain) });
        entries.push(wgpu::BindGroupEntry { binding: 13, resource: wgpu::BindingResource::TextureView(heights) });
        entries.push(wgpu::BindGroupEntry { binding: 14, resource: wgpu::BindingResource::TextureView(shops) });
        entries.push(wgpu::BindGroupEntry { binding: 15, resource: pipes.glows.as_entire_binding() });
        entries.push(wgpu::BindGroupEntry { binding: 16, resource: pipes.hands.as_entire_binding() });
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("ground"), layout: &pipes.layout, entries: &entries });
        Arrays { size, city: town.map(|t| t.style), tex, bg }
    }

    fn fill(&self, device: &wgpu::Device, queue: &wgpu::Queue, pipes: &Pipes, p: &Preset, whole: [&wgpu::TextureView; 2], layer: u32, t: &PatchTextures, waters: Option<(&Survey, &[Arc<Ready>])>) {
        let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("ground patch") });
        // (The streams are added to the colours and the material on the way: `soaked`.)
        let waters = waters.filter(|w| !w.1.is_empty());
        let fields = |label| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some(label),
                size: wgpu::Extent3d { width: self.size, height: self.size, depth_or_array_layers: 1 },
                mip_level_count: self.size.ilog2() + 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: wgpu::TextureFormat::Rgba16Float,
                usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
                view_formats: &[],
            })
        };
        let soaked = waters.map(|_| [fields("albedo with streams"), fields("material with streams")]);
        // The heights, with what the mountains gain.
        let r = radius(p);
        let c = center(&t.spec);
        let (x, y) = t.spec.axes();
        // (Each world has its own.)
        let own = DVec3::new(0.754877666, 0.569840291, 0.438291) * (p.seed % 100_003) as f64 * 5120.0;
        let base = (c * r + own).to_array().map(|v| v.rem_euclid(FAR_PERIOD) as f32);
        let v4 = |v: [f32; 3], w: f32| [v[0], v[1], v[2], w];
        // (The world walked on at eye height has its rock modelled already; table mountains are flat.)
        let strength = strength(p);
        let raise = [
            v4(c.as_vec3().to_array(), r as f32),
            v4(x, t.spec.half_tan),
            v4(y, planetgen_core::facts(p).km_per_height * 1000.0),
            v4(base, p.liquid.level),
            [datum(p) as f32, layer as f32, strength, f32::from(u8::from(p.is_city_world()))],
        ];
        let uniforms = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("raised patch"), contents: bytemuck::cast_slice(&raise), usage: wgpu::BufferUsages::UNIFORM });
        let array = |t: &wgpu::Texture| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() });
        let (raw, material, surface, out) = (array(&t.height), array(&t.material), array(&t.surface), array(&self.tex[3]));
        // One pass over a grid `n` texels a side: what it reads and writes, by binding.
        let run = |enc: &mut wgpu::CommandEncoder, pipe: &wgpu::ComputePipeline, n: u32, step: Option<[f32; 4]>, own: Vec<(u32, &wgpu::TextureView)>, more: &[(u32, &wgpu::Buffer)]| {
            let step = step.map(|s| device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("raised patch"), contents: bytemuck::cast_slice(&s), usage: wgpu::BufferUsages::UNIFORM }));
            let mut entries: Vec<wgpu::BindGroupEntry> = more.iter().map(|&(binding, b)| wgpu::BindGroupEntry { binding, resource: b.as_entire_binding() }).collect();
            // (A pass that lays out nothing of the patch does not ask for it.)
            if let Some(step) = &step {
                entries.push(wgpu::BindGroupEntry { binding: 0, resource: uniforms.as_entire_binding() });
                entries.push(wgpu::BindGroupEntry { binding: 7, resource: step.as_entire_binding() });
            }
            if own.iter().any(|(k, _)| *k == 2 || *k == 3) {
                entries.push(wgpu::BindGroupEntry { binding: 4, resource: wgpu::BindingResource::Sampler(&pipes.raise_sampler) });
            }
            entries.extend(own.into_iter().map(|(binding, view)| wgpu::BindGroupEntry { binding, resource: wgpu::BindingResource::TextureView(view) }));
            let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("raised patch"), layout: &pipe.get_bind_group_layout(0), entries: &entries });
            let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("raised patch"), timestamp_writes: crate::clock::worked("raised patch") });
            pass.set_pipeline(pipe);
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(n.div_ceil(8), n.div_ceil(8), 1);
        };
        let grid = |n: u32| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some("worn ground"),
                size: wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 1 },
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: wgpu::TextureFormat::Rgba32Float,
                usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::STORAGE_BINDING,
                view_formats: &[],
            }).create_view(&Default::default())
        };
        let texel = 2.0 * t.spec.half_tan * r as f32 / self.size as f32;
        let reach = t.spec.half_tan * r as f32;
        let buffer = |n: u64| device.create_buffer(&wgpu::BufferDescriptor { label: Some("waters laid together"), size: n * 16, usage: wgpu::BufferUsages::STORAGE, mapped_at_creation: false });
        let one = |t: &wgpu::Texture, mip: u32, dimension| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(dimension), base_mip_level: mip, mip_level_count: Some(1), base_array_layer: 0, array_layer_count: Some(1), ..Default::default() });
        // The finer ravines, cut in what is there, size after size.
        let carve = |enc: &mut wgpu::CommandEncoder, steps: &[Wear], mut worn: wgpu::TextureView, mut half: f32, mut side: u32| {
            for s in steps {
                let to = grid(s.side);
                let now = s.half / r as f32;
                let (half_way, way) = (grid(side), grid(side));
                run(enc, &pipes.soften[0], side, Some([half, s.lam, half, texel]), vec![(8, &worn), (9, &half_way)], &[]);
                run(enc, &pipes.soften[1], side, Some([half, s.lam, half, texel]), vec![(8, &half_way), (9, &way)], &[]);
                run(enc, &pipes.cut, s.side, Some([now, s.lam, half, texel]), vec![(8, &worn), (9, &to), (10, &way)], &[]);
                (worn, half, side) = (to, now, s.side);
            }
            (worn, half)
        };
        let beds = buffer(if waters.is_some_and(|w| w.1[0].square.scale > 0) { self.size as u64 * self.size as u64 } else { 1 });
        if let (Some((survey, squares)), Some(soaked)) = (waters, &soaked) {
            let cell = survey.cell(squares[0].square.scale) as f32;
            // (The water itself says no more of what is smaller than four cells.)
            let steps = wearing(reach, texel, 4.5 * cell);
            let (wide, side) = steps.first().map_or((reach + 4.0 * texel, None), |s| (s.half, Some(s.side)));
            let side = side.unwrap_or_else(|| (2.0 * wide / texel.max(cell / 3.0)).ceil() as u32);
            let half = wide / r as f32;
            let sum = buffer(side as u64 * side as u64);
            for q in squares {
                let chart = |half: f64, side: u32| {
                    let mut c = [[0.0f32; 4]; 10];
                    c[..9].copy_from_slice(&survey.chart(q.square, &t.spec, half));
                    c[9] = [KEPT as f32, RIM as f32, cell, side as f32];
                    device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("chart"), contents: bytemuck::cast_slice(&c), usage: wgpu::BufferUsages::UNIFORM })
                };
                run(&mut enc, &pipes.waters[0], side, None, vec![(13, &q.height), (14, &q.streams)], &[(12, &chart(half as f64, side)), (15, &sum)]);
                if q.square.scale > 0 {
                    run(&mut enc, &pipes.waters[2], self.size, None, vec![(13, &q.height), (14, &q.streams)], &[(12, &chart(t.spec.half_tan as f64, self.size)), (16, &beds)]);
                }
            }
            let laid = grid(side);
            run(&mut enc, &pipes.waters[1], side, None, vec![(9, &laid)], &[(15, &sum)]);
            let (worn, half) = carve(&mut enc, &steps[steps.len().min(1)..], laid, half, side);
            let nothing = grid(1);
            run(&mut enc, &pipes.raise, self.size, Some([half, 1.0, half, texel]), vec![(1, &raw), (2, &material), (21, &surface), (5, &out), (8, &worn), (11, &nothing)], &[(16, &beds)]);
            // Water in the fields, at every size.
            use wgpu::TextureViewDimension::{D2, D2Array};
            if have_beds(squares) {
                run(&mut enc, &pipes.waters[3], self.size, Some([half, 0.0, half, texel]), vec![(8, &worn), (17, &one(&t.albedo, 0, D2Array)), (18, &one(&t.material, 0, D2Array)), (19, &one(&soaked[0], 0, D2)), (20, &one(&soaked[1], 0, D2))], &[(16, &beds)]);
                for mip in 1..soaked[0].mip_level_count() {
                    run(&mut enc, &pipes.waters[4], (self.size >> mip).max(1), None, vec![(17, &one(&soaked[0], mip - 1, D2Array)), (18, &one(&soaked[1], mip - 1, D2Array)), (19, &one(&soaked[0], mip, D2)), (20, &one(&soaked[1], mip, D2))], &[]);
                }
            }
        } else {
            // The lie of the land, the ridges on it, then what the water cuts, size after size.
            let steps = if strength > 0.0 { wearing(reach, texel, WIDEST_VALLEYS) } else { Vec::new() };
            let widest = steps.first().map_or(reach, |s| s.half) + 2.0 * LIE;
            let (lie_half, lie_side) = (widest / r as f32, (2.0 * widest / LIE).ceil() as u32);
            let lie = grid(if strength > 0.0 { lie_side } else { 1 });
            if strength > 0.0 {
                run(&mut enc, &pipes.lie, lie_side, Some([lie_half, 0.0, lie_half, texel]), vec![(3, whole[0]), (6, whole[1]), (9, &lie)], &[]);
            }
            let (worn, half) = match steps.first() {
                Some(s) => {
                    let (to, half) = (grid(s.side), s.half / r as f32);
                    run(&mut enc, &pipes.stand, s.side, Some([half, 0.0, lie_half, texel]), vec![(9, &to), (11, &lie)], &[]);
                    carve(&mut enc, &steps[1..], to, half, s.side)
                }
                None => (grid(1), t.spec.half_tan),
            };
            run(&mut enc, &pipes.raise, self.size, Some([half, 0.0, lie_half, texel]), vec![(1, &raw), (2, &material), (21, &surface), (5, &out), (8, &worn), (11, &lie)], &[(16, &beds)]);
        }
        let soaked = soaked.filter(|_| waters.is_some_and(|w| have_beds(w.1)));
        let [albedo, material] = soaked.as_ref().map_or([&t.albedo, &t.material], |s| [&s[0], &s[1]]);
        for (from, to) in [&t.surface, albedo, material].into_iter().zip(&self.tex) {
            for mip in 0..to.mip_level_count() {
                let s = (self.size >> mip).max(1);
                enc.copy_texture_to_texture(
                    wgpu::TexelCopyTextureInfo { texture: from, mip_level: mip, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
                    wgpu::TexelCopyTextureInfo { texture: to, mip_level: mip, origin: wgpu::Origin3d { x: 0, y: 0, z: layer }, aspect: wgpu::TextureAspect::All },
                    wgpu::Extent3d { width: s, height: s, depth_or_array_layers: 1 },
                );
            }
        }
        queue.submit([enc.finish()]);
    }
}

/// Whether the streams of these squares are drawn (a whole country's are not: its cells are a
/// kilometre wide).
fn have_beds(squares: &[Arc<Ready>]) -> bool {
    squares[0].square.scale > 0
}

/// A grid on which the water wears the mountains of a patch (ground_raise.wgsl): the size of what it
/// cuts there, metres (0: nothing yet), half-size in metres, texels a side.
struct Wear {
    lam: f32,
    half: f32,
    side: u32,
}

/// How much of the mountains' own relief a world takes. (The one walked on at eye height has its rock
/// modelled already; table mountains are flat.)
fn strength(p: &Preset) -> f32 {
    if up_close(p) || p.is_city_world() || p.has_bare_ground() { 0.0 } else if p.biota() == TEPUIS { 0.35 } else { 1.0 }
}

/// The grids of a patch, from the widest valleys to the finest ravines it can hold. Each spreads past
/// the next one by as far as that one looks.
fn wearing(half: f32, texel: f32, widest: f32) -> Vec<Wear> {
    let sizes: Vec<f32> = (0..7).map(|k| WIDEST_VALLEYS / (1 << k) as f32).filter(|&lam| lam <= widest && lam / texel > 3.0).collect();
    let mut out = Vec::new();
    let mut wide = half + 4.0 * texel;
    for (k, &lam) in sizes.iter().enumerate().rev() {
        let fine = (lam / 32.0).max(texel);
        out.push(Wear { lam, half: wide, side: (2.0 * wide / fine).ceil() as u32 });
        wide += 0.70 * lam + 4.0 * (lam / 16.0).max(texel);
        if k == 0 {
            // The ridges the water starts from.
            out.push(Wear { lam: 0.0, half: wide, side: (2.0 * wide / (lam / 32.0).max(texel)).ceil() as u32 });
        }
    }
    out.reverse();
    out
}

impl Stock {
    fn new(device: &wgpu::Device, pipes: &Pipes) -> Stock {
        let [shadow_layout, cast_layout, plants_layout] = &pipes.stock_layouts;
        use wgpu::BufferUsages as U;
        let buffer = |label, size: u64, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage, mapped_at_creation: false });
        let plants = buffer("plants", pipes.total as u64 * 48, U::STORAGE | U::VERTEX);
        let args = buffer("plant draws", (MOST_LISTS as u64 * 20).next_multiple_of(16), U::STORAGE | U::INDIRECT | U::COPY_DST | U::COPY_SRC);
        let [full, lean] = [(); 2].map(|_| buffer("plant shadow draws", MOST_LISTS as u64 * 20, U::COPY_SRC | U::COPY_DST));
        let casts = Casts::new(device, &pipes.casts, &plants, &args, pipes.total, cast_layout);
        let plants_bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("plants"),
            layout: plants_layout,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: plants.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: args.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 2, resource: pipes.lists.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 3, resource: pipes.probe.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 4, resource: pipes.caves.as_entire_binding() },
            ],
        });
        let shadow = device.create_texture(&wgpu::TextureDescriptor {
            label: Some("plant shadows"),
            size: wgpu::Extent3d { width: SHADOW, height: SHADOW, depth_or_array_layers: SHADOWS as u32 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: DEPTH_FORMAT,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
            view_formats: &[],
        });
        let shadow_views = [0, 1, 2, 3].map(|k| {
            shadow.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2), base_array_layer: k, array_layer_count: Some(1), ..Default::default() })
        });
        let sampler = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("plant shadows"),
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            compare: Some(wgpu::CompareFunction::LessEqual),
            ..Default::default()
        });
        let shadow_bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("plant shadows"),
            layout: shadow_layout,
            entries: &[
                wgpu::BindGroupEntry {
                    binding: 0,
                    resource: wgpu::BindingResource::TextureView(&shadow.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() })),
                },
                wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::Sampler(&sampler) },
                wgpu::BindGroupEntry { binding: 2, resource: pipes.caves.as_entire_binding() },
            ],
        });
        Stock { shadow_views, shadow_bg, plants_bg, plants, args, full, lean, casts }
    }
}

impl CastPrograms {
    fn new(device: &wgpu::Device) -> Self {
        let c = wgpu::ShaderStages::COMPUTE;
        let entry = |binding, ty, has_dynamic_offset| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: c,
            ty: wgpu::BindingType::Buffer { ty, has_dynamic_offset, min_binding_size: None },
            count: None,
        };
        let storage = |read_only| wgpu::BufferBindingType::Storage { read_only };
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("plants casting shadows"),
            entries: &[entry(0, storage(true), false), entry(1, storage(true), false), entry(2, storage(false), false), entry(3, storage(false), false)],
        });
        let each_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("map of the shadows"), entries: &[entry(0, wgpu::BufferBindingType::Uniform, true)] });
        let groups_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("plant shadow groups"), entries: &[entry(0, storage(false), false)] });
        let pl = |l: &[Option<&wgpu::BindGroupLayout>]| device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("plants casting shadows"), bind_group_layouts: l, ..Default::default() });
        // (`choose` is sent out by the groups `measure` writes: they cannot be bound to it.)
        let (first, second) = (pl(&[Some(&layout), Some(&each_layout), Some(&groups_layout)]), pl(&[Some(&layout), Some(&each_layout)]));
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("plants casting shadows"), source: wgpu::ShaderSource::Wgsl(CASTS.into()) });
        let pipeline = |entry: &str, layout: &wgpu::PipelineLayout| planetgen_core::pipelines::compute(device, &format!("casts-{entry}"), CASTS, &module, Some(layout), entry);
        CastPrograms { measure: pipeline("measure", &first), choose: pipeline("choose", &second), layouts: [layout, each_layout, groups_layout] }
    }
}

impl Casts {
    fn new(device: &wgpu::Device, programs: &CastPrograms, plants: &wgpu::Buffer, args: &wgpu::Buffer, total: u32, for_shadows: &wgpu::BindGroupLayout) -> Self {
        let [layout, each_layout, groups_layout] = &programs.layouts;
        use wgpu::BufferUsages as U;
        let buffer = |label, size: u64, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage, mapped_at_creation: false });
        let kept = buffer("plants casting shadows", total as u64 * 4, U::STORAGE | U::VERTEX);
        let draws = buffer("plant shadow draws", (MOST_LISTS as u64 * 20).next_multiple_of(16), U::STORAGE | U::INDIRECT | U::COPY_DST);
        let groups = buffer("plant shadow groups", MOST_LISTS as u64 * 12, U::STORAGE | U::INDIRECT);
        let each = buffer("maps of the shadows", (SHADOWS * MOST_LISTS * CAST_STRIDE) as u64, U::UNIFORM | U::COPY_DST);
        let group = |layout, resources: &[wgpu::BindingResource]| {
            let entries: Vec<_> = resources.iter().enumerate().map(|(k, r)| wgpu::BindGroupEntry { binding: k as u32, resource: r.clone() }).collect();
            device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("plants casting shadows"), layout, entries: &entries })
        };
        let one = wgpu::BufferBinding { buffer: &each, offset: 0, size: wgpu::BufferSize::new(size_of::<Cast>() as u64) };
        Casts {
            // (The draws, five words each, are read as vectors of four: rounded up to whole ones.)
            bg: group(layout, &[plants.as_entire_binding(), args.as_entire_binding(), kept.as_entire_binding(), draws.as_entire_binding()]),
            groups_bg: group(groups_layout, &[groups.as_entire_binding()]),
            each_bg: group(each_layout, &[wgpu::BindingResource::Buffer(one)]),
            plants_bg: device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: Some("plants casting shadows"),
                layout: for_shadows,
                entries: &[wgpu::BindGroupEntry { binding: 3, resource: plants.as_entire_binding() }],
            }),
            each,
            kept,
            draws,
            groups,
        }
    }
}

/// What a thread has compiled; its failure is that of the whole.
fn made<T>(thread: std::thread::ScopedJoinHandle<T>) -> T {
    thread.join().unwrap_or_else(|e| std::panic::resume_unwind(e))
}

/// A corner of a mesh, and one of those it is drawn for.
const MESH: wgpu::VertexBufferLayout = wgpu::VertexBufferLayout {
    array_stride: 40,
    step_mode: wgpu::VertexStepMode::Vertex,
    attributes: &wgpu::vertex_attr_array![0 => Float32x3, 1 => Float32x3, 2 => Float32x2, 6 => Float32x2],
};
const EACH: wgpu::VertexBufferLayout = wgpu::VertexBufferLayout { array_stride: 48, step_mode: wgpu::VertexStepMode::Instance, attributes: &wgpu::vertex_attr_array![3 => Float32x4, 4 => Float32x4, 5 => Float32x4] };

impl Programs {
    fn new(device: &wgpu::Device, [lit, bare, wild, streets, mapped, over, misty]: &[wgpu::PipelineLayout; 7], variant: usize) -> Self {
        let city = of_city(variant);
        let compute = if city { streets } else { wild };
        let [land, trees, plants] = parts(variant);
        let mut texts = [land, trees, plants].map(|p| source(&p, variant)).to_vec();
        if !city {
            texts.push(mist_source(variant));
        }
        let module = |label, text: &str| {
            device.create_shader_module(wgpu::ShaderModuleDescriptor {
                label: Some(label),
                source: wgpu::ShaderSource::Wgsl(text.into()),
            })
        };
        let land_m = module("ground land", &texts[0]);
        let tree_m = module("ground trees", &texts[1]);
        let plants_m = module("ground plants", &texts[2]);
        let mist_m = texts.get(3).map(|t| module("mist", t));
        planetgen_core::pipelines::with_cache(device, &format!("ground-{variant}"), &texts.concat(), |cache| {
            let hdr = [Some(HDR_FORMAT.into())];
            let render = |label, layout: &wgpu::PipelineLayout, m: &wgpu::ShaderModule, vs, fs: &str, shown: bool, buffers: &[Option<wgpu::VertexBufferLayout>]| {
                // (Of a building, solid all round, the back is never seen.)
                let solid = city && label == "ground plants";
                device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                    label: Some(label),
                    layout: Some(layout),
                    vertex: wgpu::VertexState { module: m, entry_point: Some(vs), compilation_options: Default::default(), buffers },
                    fragment: (!fs.is_empty()).then(|| wgpu::FragmentState { module: m, entry_point: Some(fs), compilation_options: Default::default(), targets: if shown { &hdr } else { &[] } }),
                    primitive: wgpu::PrimitiveState { cull_mode: solid.then_some(wgpu::Face::Back), ..Default::default() },
                    depth_stencil: Some(wgpu::DepthStencilState {
                        format: DEPTH_FORMAT,
                        depth_write_enabled: Some(true),
                        depth_compare: Some(if solid { wgpu::CompareFunction::GreaterEqual } else if shown { wgpu::CompareFunction::Greater } else { wgpu::CompareFunction::Less }),
                        stencil: Default::default(),
                        bias: if shown { Default::default() } else { wgpu::DepthBiasState { constant: 2, slope_scale: 2.0, clamp: 0.0 } },
                    }),
                    multisample: Default::default(),
                    multiview_mask: None,
                    cache,
                })
            };
            let number = wgpu::VertexBufferLayout { array_stride: 4, step_mode: wgpu::VertexStepMode::Instance, attributes: &wgpu::vertex_attr_array![3 => Uint32] };
            let cast_buffers = [Some(MESH), Some(number)];
            let plant_buffers = [Some(MESH), Some(EACH)];
            let compute_p = |entry_point| {
                device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
                    label: Some(entry_point),
                    layout: Some(compute),
                    module: &plants_m,
                    entry_point: Some(entry_point),
                    compilation_options: Default::default(),
                    cache,
                })
            };
            // (All at once: one after the other, those of a city take more than a minute the first time.)
            let (render, compute_p) = (&render, &compute_p);
            std::thread::scope(|s| {
                let land = s.spawn(|| render("ground land", if city { mapped } else { lit }, &land_m, "vs_land", "fs_land", true, &[]));
                let tree = s.spawn(|| render("ground plants", lit, &tree_m, "vs_plant", if city { "fs_house" } else { "fs_plant" }, true, &plant_buffers));
                let stand = city.then(|| s.spawn(|| render("ground plants", lit, &tree_m, "vs_plant", "", true, &plant_buffers)));
                let fade = city.then(|| s.spawn(|| render("ground plants", lit, &tree_m, "vs_plant", "fs_fade", true, &plant_buffers)));
                let leafy = city.then(|| s.spawn(|| render("ground plants", lit, &tree_m, "vs_plant", "fs_leafy", true, &plant_buffers)));
                let green = city.then(|| s.spawn(|| render("greens", lit, &tree_m, "vs_plant", "fs_plant", true, &plant_buffers)));
                let beacon = city.then(|| s.spawn(|| render("tower lamps", lit, &tree_m, "vs_beacon", "fs_beacon", true, &[Some(beacons::LAYOUT), plant_buffers[1].clone()])));
                let plume = city.then(|| {
                    s.spawn(|| {
                        device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                            label: Some("plumes"),
                            layout: Some(over),
                            vertex: wgpu::VertexState { module: &tree_m, entry_point: Some("vs_plume"), compilation_options: Default::default(), buffers: &[Some(plumes::LAYOUT), plant_buffers[1].clone()] },
                            fragment: Some(wgpu::FragmentState { module: &tree_m, entry_point: Some("fs_plume"), compilation_options: Default::default(), targets: &[Some(plumes::OVER)] }),
                            primitive: Default::default(),
                            depth_stencil: None,
                            multisample: Default::default(),
                            multiview_mask: None,
                            cache,
                        })
                    })
                });
                let mist = mist_m.as_ref().map(|m| {
                    s.spawn(move || {
                        device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                            label: Some("mist"),
                            layout: Some(misty),
                            vertex: wgpu::VertexState { module: m, entry_point: Some("vs_mist"), compilation_options: Default::default(), buffers: &[] },
                            fragment: Some(wgpu::FragmentState { module: m, entry_point: Some("fs_mist"), compilation_options: Default::default(), targets: &[Some(wgpu::TextureFormat::Rgba16Float.into())] }),
                            primitive: Default::default(),
                            depth_stencil: None,
                            multisample: Default::default(),
                            multiview_mask: None,
                            cache,
                        })
                    })
                });
                let shadows = ["vs_shadow_0", "vs_shadow_1", "vs_shadow_2", "vs_shadow_3"].map(|vs| s.spawn(|| render("plant shadows", bare, &tree_m, vs, "fs_shadow", false, &cast_buffers)));
                let sow = s.spawn(|| compute_p(if city { "sow_city" } else { "sow" }));
                let sow_far = (!city).then(|| s.spawn(|| compute_p("sow_far")));
                let sound = s.spawn(|| compute_p("sound"));
                let dig = with_caves(variant).then(|| ["survey", "dig"].map(|e| s.spawn(move || compute_p(e))));
                Programs {
                    land: made(land),
                    tree: made(tree),
                    stand: stand.map(made),
                    fade: fade.map(made),
                    leafy: leafy.map(made),
                    green: green.map(made),
                    beacon: beacon.map(made),
                    plume: plume.map(made),
                    mist: mist.map(made),
                    shadows: shadows.map(made),
                    sow: made(sow),
                    sow_far: sow_far.map(made),
                    sound: made(sound),
                    dig: dig.map(|d| d.map(made)),
                }
            })
        })
    }
}

/// What draws the kinds and the matters round the pointer, instead of the colours.
struct Picks {
    land: wgpu::RenderPipeline,
    stands: wgpu::RenderPipeline,
    greens: Option<wgpu::RenderPipeline>,
    beacons: Option<wgpu::RenderPipeline>,
}

/// Side of the square it is looked for in, pixels: a lamp is a few wide.
const PICKED: u32 = 9;

impl Picks {
    fn new(device: &wgpu::Device, layouts: &[wgpu::PipelineLayout; 7], variant: usize) -> Self {
        let city = of_city(variant);
        let [land, trees, _] = parts(variant).map(|p| source(&p, variant));
        let [land_m, tree_m] = [&land, &trees].map(|text| device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("pick"), source: wgpu::ShaderSource::Wgsl(text.as_str().into()) }));
        planetgen_core::pipelines::with_cache(device, &format!("pick-{variant}"), &(land + &trees), |cache| {
            let render = |layout: &wgpu::PipelineLayout, module: &wgpu::ShaderModule, vs, fs, solid: bool, buffers: &[Option<wgpu::VertexBufferLayout>]| {
                device.create_render_pipeline(&wgpu::RenderPipelineDescriptor {
                    label: Some("pick"),
                    layout: Some(layout),
                    vertex: wgpu::VertexState { module, entry_point: Some(vs), compilation_options: Default::default(), buffers },
                    fragment: Some(wgpu::FragmentState { module, entry_point: Some(fs), compilation_options: Default::default(), targets: &[Some(wgpu::TextureFormat::Rgba32Float.into())] }),
                    primitive: wgpu::PrimitiveState { cull_mode: solid.then_some(wgpu::Face::Back), ..Default::default() },
                    depth_stencil: Some(wgpu::DepthStencilState { format: DEPTH_FORMAT, depth_write_enabled: Some(true), depth_compare: Some(wgpu::CompareFunction::Greater), stencil: Default::default(), bias: Default::default() }),
                    multisample: Default::default(),
                    multiview_mask: None,
                    cache,
                })
            };
            let plant_buffers = [Some(MESH), Some(EACH)];
            Picks {
                land: render(&layouts[if city { 4 } else { 0 }], &land_m, "vs_land", "fs_pick_land", false, &[]),
                stands: render(&layouts[0], &tree_m, "vs_pick", "fs_pick", city, &plant_buffers),
                greens: city.then(|| render(&layouts[0], &tree_m, "vs_pick", "fs_pick", false, &plant_buffers)),
                beacons: city.then(|| render(&layouts[0], &tree_m, "vs_beacon", "fs_pick_beacon", false, &[Some(beacons::LAYOUT), Some(EACH)])),
            }
        })
    }
}

impl Pipes {
    fn picks(&self, device: &wgpu::Device, variant: usize) -> &Picks {
        self.picks[variant].get_or_init(|| Picks::new(device, &self.layouts, variant))
    }

    fn programs(&self, device: &wgpu::Device, variant: usize) -> &Programs {
        self.programs[variant].get_or_init(|| Programs::new(device, &self.layouts, variant))
    }

    fn new(device: &wgpu::Device, queue: &wgpu::Queue) -> Self {
        let layout0 = crate::planet_layout(device, true);
        let all = wgpu::ShaderStages::VERTEX | wgpu::ShaderStages::FRAGMENT | wgpu::ShaderStages::COMPUTE;
        let entry = |binding, visibility, ty| wgpu::BindGroupLayoutEntry { binding, visibility, ty, count: None };
        let uniform = wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None };
        let storage = wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: false }, has_dynamic_offset: false, min_binding_size: None };
        let array = |filterable| wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable }, view_dimension: wgpu::TextureViewDimension::D2Array, multisampled: false };
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("ground"),
            entries: &[entry(0, all, uniform), entry(1, all, array(true)), entry(2, all, array(true)), entry(3, all, array(true)), entry(4, all, array(false)), entry(5, all, array(true)), entry(6, all, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering)), entry(7, all, array(true)), entry(8, all, wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: true }, view_dimension: wgpu::TextureViewDimension::D3, multisampled: false }), entry(9, all, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering)), entry(10, wgpu::ShaderStages::FRAGMENT, array(true)), entry(11, wgpu::ShaderStages::FRAGMENT, array(true)), entry(12, wgpu::ShaderStages::FRAGMENT, array(true)), entry(13, wgpu::ShaderStages::FRAGMENT, array(true)), entry(14, wgpu::ShaderStages::FRAGMENT, array(true)), entry(15, wgpu::ShaderStages::FRAGMENT, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }), entry(16, wgpu::ShaderStages::VERTEX_FRAGMENT, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None })],
        });
        let shadow_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("plant shadows"),
            entries: &[
                entry(0, wgpu::ShaderStages::FRAGMENT, wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Depth, view_dimension: wgpu::TextureViewDimension::D2Array, multisampled: false }),
                entry(1, wgpu::ShaderStages::FRAGMENT, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Comparison)),
                entry(2, wgpu::ShaderStages::FRAGMENT, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None }),
            ],
        });
        let c = wgpu::ShaderStages::COMPUTE;
        let plants_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("plants"),
            entries: &[entry(0, c, storage), entry(1, c, storage), entry(2, c, uniform), entry(3, c, storage), entry(4, c, storage)],
        });
        let cast_layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("plants casting shadows"),
            entries: &[entry(3, wgpu::ShaderStages::VERTEX, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Storage { read_only: true }, has_dynamic_offset: false, min_binding_size: None })],
        });
        let pl = |third: Option<&wgpu::BindGroupLayout>| {
            let mut l = vec![Some(&layout0), Some(&layout)];
            l.extend(third.map(Some));
            device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("ground"), bind_group_layouts: &l, ..Default::default() })
        };
        let (lit, bare, compute) = (pl(Some(&shadow_layout)), pl(Some(&cast_layout)), pl(Some(&plants_layout)));
        let streets = Streets::layout(device);
        let mapped = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("city ground"), bind_group_layouts: &[Some(&layout0), Some(&layout), Some(&shadow_layout), Some(&town::map::Map::layout(device))], ..Default::default() });
        let planned = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("city"), bind_group_layouts: &[Some(&layout0), Some(&layout), Some(&plants_layout), Some(&streets)], ..Default::default() });
        let sight = plumes::layout(device);
        let over = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("plumes"), bind_group_layouts: &[Some(&layout0), Some(&layout), Some(&shadow_layout), Some(&sight)], ..Default::default() });
        let misty = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("mist"),
            entries: &[entry(0, wgpu::ShaderStages::FRAGMENT, wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: false }, view_dimension: wgpu::TextureViewDimension::D2, multisampled: false })],
        });
        let under_mist = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("mist"), bind_group_layouts: &[Some(&layout0), Some(&layout), Some(&shadow_layout), Some(&misty)], ..Default::default() });
        let f: Flora = flora::flora();
        let mut firsts = Vec::new();
        let mut lists = Vec::new();
        let mut total = 0u32;
        // (Fewer of the far ones where the GPU has no buffer that large.)
        let most = device.limits().max_storage_buffer_binding_size as u64 / 48;
        let wanted: u64 = [ROOM_FAR, ROOM_DISTANT, ROOM_HORIZON].iter().flatten().map(|&n| n as u64).sum();
        let spare = most.saturating_sub(600_000);
        let some = |n: u32| (n as u64 * spare.min(wanted) / wanted).max(1) as u32;
        for k in 0..LISTS {
            let room = if k >= UNDERFOOT { ROOM_UNDERFOOT[k - UNDERFOOT] } else if k >= HORIZON { some(ROOM_HORIZON[k - HORIZON]) } else if k >= DISTANT { some(ROOM_DISTANT[k - DISTANT]) } else if k >= KINDS * 3 { ROOM_CAVES } else if k >= KINDS * 2 { ROOM_CLOSE[k - KINDS * 2] } else if k % 2 == 0 { ROOM_NEAR } else { some(ROOM_FAR[k / 2]) };
            firsts.push(total);
            lists.push([total, room, 0, 0u32]);
            total += room;
        }
        let buffer = |label, size: u64, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage, mapped_at_creation: false });
        use wgpu::BufferUsages as U;
        let mut room = lists.clone();
        room.resize(MOST_LISTS, [0; 4]);
        let lists_u = device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("plant lists"), contents: bytemuck::cast_slice(&room), usage: U::UNIFORM | U::COPY_DST });
        let caves = buffer("caves", 16 + 48 * 32 + 4096 * 4, U::STORAGE | U::COPY_DST);
        let raise_text = format!("{LATTICE_NOISE}\n{RAISE}");
        let raise_module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("raised patch"), source: wgpu::ShaderSource::Wgsl(raise_text.as_str().into()) });
        let [raise, lie, stand, soften_x, soften_y, cut] = [("ground-raise", "raise"), ("ground-lie", "lie"), ("ground-stand", "stand"), ("ground-soften-x", "soften_x"), ("ground-soften-y", "soften_y"), ("ground-cut", "cut")].map(|(name, entry)| planetgen_core::pipelines::compute(device, name, &raise_text, &raise_module, None, entry));
        let waters = [("ground-collect", "collect"), ("ground-pour", "pour"), ("ground-course", "course"), ("ground-soak", "soak"), ("ground-halve", "halve")].map(|(name, entry)| planetgen_core::pipelines::compute(device, name, &raise_text, &raise_module, None, entry));
        let raise_sampler = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("raised patch"),
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            mipmap_filter: wgpu::MipmapFilterMode::Linear,
            ..Default::default()
        });
        let probe = buffer("ground probe", PROBED as u64 * 4, U::STORAGE | U::COPY_SRC);
        let probe_read = buffer("ground probe read", PROBED as u64 * 4, U::MAP_READ | U::COPY_DST);
        let uniforms = buffer("ground uniforms", std::mem::size_of::<Uniforms>() as u64, U::UNIFORM | U::COPY_DST);
        // The grid of the ground, tile after tile (`tiles_in_view`), then the sheet of water.
        let [grid, flat] = [(GRID, TILE), (64, 64)].map(|(side, tile)| {
            let (n, across) = (side + 1, side / tile);
            (0..across * across).flat_map(|t| (0..tile * tile).flat_map(move |k| {
                let (i, j) = (t % across * tile + k % tile, t / across * tile + k / tile);
                let v = j * n + i;
                [v, v + 1, v + n, v + 1, v + n + 1, v + n]
            })).collect::<Vec<u32>>()
        });
        let both = [&grid[..], &flat[..]].concat();
        Pipes {
            programs: std::array::from_fn(|_| Default::default()),
            picks: std::array::from_fn(|_| Default::default()),
            hands: buffer("touches", touches::BYTES, U::STORAGE | U::COPY_DST),
            layouts: [lit, bare, compute, planned, mapped, over, under_mist],
            sight,
            misty,
            streets,
            stock_layouts: [shadow_layout, cast_layout, plants_layout],
            casts: CastPrograms::new(device),
            caves,
            parts: f.parts,
            between: f.between,
            distant: f.distant,
            reach: f.reach,
            girth: f.girth,
            lists: lists_u,
            rooms: lists,
            firsts,
            grid_count: grid.len() as u32,
            grid_indices: buffer_init(device, "ground grid", bytemuck::cast_slice(&both), U::INDEX),
            flora_vertices: buffer_init(device, "flora vertices", bytemuck::cast_slice(&f.vertices), U::VERTEX),
            flora_indices: buffer_init(device, "flora indices", bytemuck::cast_slice(&f.indices), U::INDEX),
            raise,
            waters,
            lie,
            stand,
            soften: [soften_x, soften_y],
            cut,
            raise_sampler,
            probe,
            probe_read,
            uniforms,
            layout,
            waves: Mutex::new(Waves::new(device)),
            glows: buffer("city lights", town::glows::SIZE, U::STORAGE | U::COPY_DST),
            looks: Looks::new(device, queue),
            town: Mutex::new(None),
            total,
        }
    }

    fn town(&self, device: &wgpu::Device, queue: &wgpu::Queue, style: Style) -> Arc<Town> {
        let mut town = self.town.lock().unwrap_or_else(|e| e.into_inner());
        if town.as_ref().is_none_or(|t| t.style != style) {
            // (The other first: there is no need for room for both.)
            *town = None;
            *town = Some(Arc::new(Town::new(device, queue, style, self.total)));
        }
        town.clone().expect("town")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Without a GPU, and at once: a mistake shows here long before the pipelines are compiled.
    #[test]
    fn shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        let city = BIOTAS.len() + 2 - TROPICAL as usize;
        for v in [0, 1, 1 + (DESERT - TROPICAL) as usize, 1 + (ARID - TROPICAL) as usize, 1 + (GRASS - TROPICAL) as usize, BIOTAS.len() + 1 - TROPICAL as usize, city] {
          if v != city {
              let text = mist_source(v);
              let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("mist: {}", e.emit_to_string(&text)));
              if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                  panic!("mist: {}", e.emit_to_string(&text));
              }
          }
          for (name, parts) in ["land", "trees", "plants"].into_iter().zip(parts(v)) {
            // (The lines of a city are written in for it alone.)
            let text = source(&parts, if v == city { v } else { 0 });
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{name}: {}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{name}: {}", e.emit_to_string(&text));
            }
          }
        }
    }

    #[test]
    fn the_low_flight_begins_where_the_orbit_ends() {
        for over in [-0.2, -0.02, 0.0, 0.01, 0.03] {
            assert!((from_afar(0.055, over) - (0.055 - over).min(0.165)).abs() < 1e-9);
            assert_eq!(from_afar(0.001, over), 0.001);
            let all: Vec<f64> = (0..400).map(|k| from_afar(0.06 * 0.98f64.powi(k), over)).collect();
            assert!(all.windows(2).all(|w| w[1] < w[0]));
        }
        assert!(from_afar(0.05, 0.2) > 0.0);
    }

    #[test]
    fn a_bare_world_has_its_own_lines() {
        use wgpu::naga::{front::wgsl, valid};
        let mut all: Vec<String> = parts(BARREN).iter().map(|p| source(p, BARREN)).collect();
        assert!(all[0].contains("let heat = ember * (1.0") && all[0].contains("soil.albedo * mix(1.0, plates.y") && all[0].contains("let far_g = slopes;") && all[0].contains("if (heat > 0.0)") && all[0].contains("h <= 0.0 && u.planet.z") && all[0].contains("0.0 * smoothstep"));
        assert!(all.iter().all(|t| t.contains("ember = o.mat.y") && t.contains("o.mat.x, 0.0, -1.0, -40.0)") && t.contains("let whole =") && t.contains("vec4f(0.0, 0.0, 0.0, 0.3)")));
        assert!(["1.6 * light_), 0.0);", "0.55), 0.0);", "vec3f(1.0), vec3f(1.0), i.tone.w"].iter().all(|line| all.iter().any(|t| t.contains(line))));
        all.push(mist_source(BARREN));
        for text in &all {
            let m = wgsl::parse_str(text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(text)));
            valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m).unwrap_or_else(|e| panic!("{}", e.emit_to_string(text)));
        }
    }

    /// On a small world as on a large one, the view does not jump where the low flight takes over.
    #[test]
    fn leaving_the_orbit_does_not_show() {
        for km in [250.0, 1700.0, 6371.0, 12_000.0] {
            let mut p = Preset::default();
            p.physical.radius_km = km;
            let mut view = View::default();
            view.camera.distance = GROUND_BELOW * 0.999;
            let mut g = GroundCam::from_orbit(&p, &view);
            g.lean(0.0);
            assert!(g.tilt < 0.02 && (g.fov() as f32 - view.camera.fov_y).abs() < 0.02 && far_look(&g) > 0.98, "{km} km: {g:?}");
            let mut last = g.counted();
            while g.altitude > LOWEST {
                g.altitude *= 0.9;
                assert!(g.counted() < last);
                last = g.counted();
            }
            assert!((0..levels(&p)).all(|k| half_size(&p, k) < 1.2 * radius(&p)));
        }
    }

    /// What is written into the shaders of a city is there (a change of the shared ones could lose it).
    #[test]
    fn a_city_has_its_own_lines() {
        let city = BIOTAS.len() + 2 - TROPICAL as usize;
        let [land, trees, plants] = parts(city).map(|p| source(&p, city));
        assert!(land.contains("sunk(q), e > 0.5") && land.contains("town_sun(cs") && land.contains("@group(3) @binding(0) var<uniform> chart"));
        assert!(trees.contains("@invariant pos") && trees.contains("i.look.w > 900.0") && trees.contains("kind == 20 || kind == 21 || kind > 23)"));
        assert!(plants.contains(&format!("const SPEEDERS: u32 = {}u;", town::SPEEDERS)));
        assert!(plants.contains("array<vec4u, 920>") && plants.contains("array<Args, 920>") && plants.contains("city_sound(top);") && plants.contains("9000.0 * built_at"));
    }

    #[test]
    fn the_mountains_shader_is_valid() {
        use wgpu::naga::{front::wgsl, valid};
        let text = format!("{LATTICE_NOISE}\n{RAISE}");
        let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
        valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
        // The lattice of the mountains, the same on both sides.
        assert!(RAISE.contains(&format!("FAR_PERIOD: f32 = {FAR_PERIOD:.1};")));
    }

    #[test]
    fn orbit_and_ground_cameras_agree() {
        let mut p = Preset::default();
        p.rotation.tilt = 23.0;
        let mut view = View { rotation: 1.1, ..Default::default() };
        view.camera.yaw = 0.7;
        view.camera.pitch = -0.4;
        view.camera.distance = 1.05;
        let g = GroundCam::from_orbit(&p, &view);
        let (yaw, pitch, distance) = g.to_orbit(&p, &view);
        assert!((yaw - 0.7).abs() < 1e-4 && (pitch + 0.4).abs() < 1e-4 && (distance - 1.05).abs() < 1e-4);
        // Straight down, the top of the screen where the orbit camera has it.
        let [eye, fwd, up] = Ground::new().camera(&p, &view, &g).gaze.unwrap();
        assert!(eye.normalize().dot(fwd) < -0.9999);
        assert!((up.dot(Vec3::Y) - 0.4f32.cos()).abs() < 1e-3);
    }

    #[test]
    fn rising_comes_back_to_the_orbit_view() {
        let p = Preset::default();
        let view = View::default();
        let mut g = GroundCam { dir: [0.6, 0.3, 0.74], altitude: 200.0, heading: 2.0, tilt: 1.0, small: 1.0 };
        let mut lean = -0.4;
        let mut n = 0;
        while g.rise(&p, &view, 1.15, &mut lean) {
            n += 1;
            assert!(n < 200);
        }
        // Straight down, the top of the screen as the orbit camera has it: no jump.
        let (yaw, pitch, distance) = g.to_orbit(&p, &view);
        let mut above = view;
        above.camera = Camera { yaw, pitch, distance, ..view.camera };
        assert!((GroundCam::from_orbit(&p, &above).heading - g.heading).abs() < 0.02 && g.tilt < 0.02);
        assert!(distance > GROUND_BELOW);
    }

    #[test]
    fn gliding_goes_where_it_says() {
        let p = Preset::default();
        let mut g = GroundCam { dir: [0.0, 0.0, 1.0], altitude: 500.0, heading: 0.0, tilt: 0.0, small: 1.0 };
        g.glide(&p, 0.0, 10_000.0);
        assert!((g.dir[1].asin() * radius(&p) - 10_000.0).abs() < 1.0 && g.heading.abs() < 1e-6);
    }
}
