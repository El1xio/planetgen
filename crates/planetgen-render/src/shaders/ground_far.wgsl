// In place of ground_close.wgsl on the worlds seen from a hundred metres up at the lowest.

fn up_close() -> bool { return false; }
fn grid_side() -> f32 { return GRID; }
fn rock_blocks(p: vec3f, make: vec4f, steep: f32, fp: f32) -> vec4f { return vec4f(0.0); }
fn sheet_side(sheet: u32) -> f32 { return GRID; }
fn relief_steps() -> i32 { return 13; }
fn wave_steps() -> i32 { return 6; }
struct Skin { alb: vec3f, n: vec3f }
fn skin(b: i32, alb: vec3f, n: vec3f, p: vec3f, h: f32, cliff: f32, soil: Soil, hidden: f32, fp: f32) -> Skin { return Skin(alb, n); }
fn sea_bottom(b: i32, body: vec3f, p: vec3f, depth: f32, v: vec3f, fp: f32) -> vec3f { return body; }
fn limestone(P: vec3f, h: f32, base: vec3f, up: f32, fp: f32) -> Skin { return Skin(base, vec3f(0.0)); }
fn around(n: vec3f, L: Light) -> vec3f { return L.sky; }
fn hemmed(q: vec2f, h: f32, near: f32) -> f32 { return 1.0; }
fn mirrored(p: vec3f, r: vec3f, L: Light, sky: vec3f) -> vec3f { return sky; }
fn on_the_wall(q: vec2f, z: f32, face: vec3f, reach: f32, fp: f32) -> vec2f { return q; }
fn lay_fine(p: vec3f) {}
fn lay_stone(model: vec3f) {}
fn swell(p: vec3f, fp: f32, calm: f32) -> vec3f { return vec3f(0.0); }
fn clear_water(p: vec3f, depth: f32, v: vec3f, bend: vec2f, fp: f32, ground: vec3f) -> vec3f { return ground; }
fn fine_wave(off: f32, lam: f32) -> vec4f { return vec4f(0.0); }
