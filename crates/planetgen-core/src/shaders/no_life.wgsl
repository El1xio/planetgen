// Stand-in for biomes.wgsl in the modules of the worlds without a living ground.
const LIVING: bool = false;
struct Ground { col: vec3f, normal: vec3f, pond: f32, forest: f32 }
fn living_air(d: vec3f, temp: f32, tnoise: f32) -> vec2f { return vec2f(0.0); }
fn living_sea(d: vec3f, depth: f32, temp: f32, col: vec3f) -> vec3f { return col; }
fn living_ground(d: vec3f, nrm: vec3f, t1: vec3f, t2: vec3f, e: f32, alt: f32, temp: f32, slope: f32, curv: f32) -> Ground {
    return Ground(vec3f(0.0), d, 0.0, 0.0);
}
