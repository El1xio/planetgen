// In place of ground_close.wgsl on the worlds seen from a hundred metres up at the lowest.

fn up_close() -> bool { return false; }
fn grid_side() -> f32 { return GRID; }
fn rock_blocks(p: vec3f, make: vec4f, steep: f32, fp: f32) -> vec4f { return vec4f(0.0); }
fn sheet_side(sheet: u32) -> f32 { return GRID; }
fn relief_steps() -> i32 { return 13; }
struct Skin { alb: vec3f, n: vec3f }
fn skin(b: i32, alb: vec3f, n: vec3f, p: vec3f, h: f32, cliff: f32, soil: Soil, hidden: f32, fp: f32) -> Skin { return Skin(alb, n); }
fn sea_bottom(b: i32, body: vec3f, p: vec3f, depth: f32, v: vec3f, fp: f32) -> vec3f { return body; }
fn limestone(P: vec3f, h: f32, base: vec3f, up: f32, fp: f32) -> Skin { return Skin(base, vec3f(0.0)); }
fn around(n: vec3f, L: Light) -> vec3f { return all_round(n, L, 1.75); }
// How open the ground is to that light: less at the foot of the slopes and down the valleys.
fn hemmed(q: vec2f, h: f32, near: f32) -> f32 {
    if (near < 0.05) { return 1.0; }
    var shut = 0.0;
    for (var i = 0; i < 6; i++) {
        let a = f32(i) * 2.399963 + 0.4;
        let far = select(180.0, 35.0, (i & 1) == 0);
        shut += clamp((macro_height(q + vec2f(cos(a), sin(a)) * far) - h) / far - 0.10, 0.0, 2.0);
    }
    return mix(1.0, 1.0 / (1.0 + 0.35 * shut), near);
}
fn on_the_wall(q: vec2f, z: f32, face: vec3f, reach: f32, fp: f32) -> vec2f { return q; }
fn clear_water(p: vec3f, depth: f32, v: vec3f, bend: vec2f, fp: f32, ground: vec3f) -> vec3f { return ground; }
const CAVE_LONG: f32 = 3.0;
fn cave_at(p: vec3f, h: f32, room: f32) -> vec4f { return vec4f(0.0); }
fn cave_light(p: vec3f, n: vec3f, h: f32, open: f32, L: Light) -> vec3f { return vec3f(0.0); }
fn under_vault() -> f32 { return -1.0; }
fn dug(q: vec2f, h: f32) -> bool { return false; }
