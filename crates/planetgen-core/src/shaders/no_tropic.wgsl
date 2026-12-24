// In place of tropicworlds.wgsl on every other living world.

const TROPIC: bool = false;
const DRY: bool = false;
var<private> own_lean: vec3f;
var<private> own_bury: f32;
var<private> own_damp: f32;
var<private> own_wall: f32;
var<private> own_pool: vec4f;
var<private> own_step: f32;
fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f { return col0; }
fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono { return usual; }
