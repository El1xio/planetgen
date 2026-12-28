// Where the water stands on the floors and roofs of the worlds of neon: for what shades them
// (ground_city_tones.wgsl) and for what mirrors the town in them (low_city.wgsl) alike.

fn wet_hash(c: vec3f, n: f32) -> f32 {
    var q = fract((c - n * floor(c / n)) * vec3f(0.1031, 0.1030, 0.0973) + 0.137);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
fn wet_noise(p: vec3f, n: f32) -> f32 {
    let i = floor(p);
    let f = p - i;
    let w = f * f * (3.0 - 2.0 * f);
    let e = vec2f(0.0, 1.0);
    let a = mix(wet_hash(i, n), wet_hash(i + e.yxx, n), w.x);
    let b = mix(wet_hash(i + e.xyx, n), wet_hash(i + e.yyx, n), w.x);
    let c = mix(wet_hash(i + e.xxy, n), wet_hash(i + e.yxy, n), w.x);
    let d = mix(wet_hash(i + e.xyy, n), wet_hash(i + e.yyy, n), w.x);
    return mix(mix(a, b, w.y), mix(c, d, w.y), w.z);
}
// 1 in a puddle, 0 where the stone is but damp. `p`: planet-fixed, on its lattice of 32768 m; `fp`: metres a
// pixel covers there.
fn puddle(p: vec3f, fp: f32) -> f32 {
    let n = wet_noise(p / 8.0, 4096.0) * 0.62 + wet_noise(p / 2.0, 16384.0) * 0.28 * smoothstep(3.0, 1.0, fp) + 0.14 * smoothstep(1.0, 3.0, fp) + wet_noise(p * 2.0, 65536.0) * 0.022 * smoothstep(0.5, 0.1, fp);
    let soft_ = 0.012 + 0.10 * smoothstep(0.05, 2.0, fp);
    return smoothstep(0.43 - soft_, 0.43 + soft_, n);
}
