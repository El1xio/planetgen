// In place of ground_tropic.wgsl on every other living world.

const TROPIC: bool = false;
const DRY: bool = false;
const TEPUIS: i32 = 25;
const ALOFT: i32 = 28;
const GLASS: i32 = 30;
const STORMS: i32 = 31;
const VENTS: i32 = 32;
const ATOLLS: i32 = 23;

fn towering(b: i32) -> bool { return false; }
struct Added { keep: f32, h: f32, g: vec3f }
fn dry_fine(p: vec3f, z: f32, fp: f32) -> Added { return Added(1.0, 0.0, vec3f(0.0)); }
fn sandy(z: f32) -> f32 { return 0.0; }
fn stepped(b: i32) -> bool { return false; }
// Walls no plant holds on.
fn sheer(q: vec2f) -> bool { return false; }

// The same for a plant: as the ground is drawn there, coarser further away.
fn lift_seen(b: i32, z: f32, q: vec2f) -> f32 { return lift_of(b, z, lattice(q)); }

// How much of the usual ground shows: bare gaps in the grass, litter under the trees.
fn usual_floor() -> f32 { return 1.0; }

fn evenness(b: i32) -> f32 { return 1.0; }
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 { return 0.0; }
fn lift_at(q: vec2f, fp: f32) -> f32 { return 0.0; }
fn lift_slope(q: vec2f, here: f32, texel: f32, fp: f32) -> vec2f { return vec2f(0.0); }
fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor { return Floor(alb0, vec2f(0.0)); }
fn tropic_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f { return alb; }
fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f { return vec4f(body, 0.0); }
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f { return vec4f(body, 0.0); }
fn glass_shine(n: vec3f, v: vec3f, L: Light, flow: f32, shade: f32) -> vec3f { return vec3f(0.0); }
fn night_life(b: i32) -> f32 { return 0.0; }
fn ground_glow(p: vec3f, soil: Soil, fp: f32) -> vec3f { return vec3f(0.0); }
fn sea_glow(b: i32, p: vec3f, cover: f32, surf: f32, crest: f32) -> vec3f { return vec3f(0.0); }
