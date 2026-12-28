// Stand-in for city.wgsl in the module of the simulated worlds, which have neither cities nor
// gas: the unused branches fall away and the shader compiles several times faster.
const HD: bool = true;

struct CityOut {
    col: vec3f,
    glow: f32,
    warm: f32,
    canal: f32,
    grad: vec3f,
    block: vec3f,
    district: vec3f,
    border: f32,
    trench: f32,
}
fn city_on() -> bool { return false; }
fn total_city() -> bool { return false; }
fn urban_mask(d: vec3f, e: f32) -> f32 { return 0.0; }
fn city_at(d: vec3f, px: f32, sea: f32) -> CityOut {
    return CityOut(vec3f(0.0), 0.0, 0.0, 0.0, vec3f(0.0), vec3f(0.0), vec3f(0.0), 0.0, 0.0);
}
fn built_share(d: vec3f, um: f32, px: f32) -> f32 { return 0.0; }
