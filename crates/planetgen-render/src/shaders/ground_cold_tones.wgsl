// Colours of what stands on the cold lands of one landscape each. In place of
// ground_tropic_tones.wgsl.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    if (kind == 2) { return tone * mix(vec3f(1.10, 1.06, 0.96), vec3f(1.65, 1.45, 1.20), own); }
    // The snow on the heads of the towers of ice.
    if (kind == 3) { return vec3f(0.780, 0.830, 0.870); }
    var c = mix(vec3f(0.085, 0.105, 0.045), vec3f(0.190, 0.120, 0.055), own);
    var k = 0.25;
    if (kind == 0) { c = mix(vec3f(0.050, 0.070, 0.036), vec3f(0.400, 0.245, 0.040), smoothstep(0.30, 0.60, own)); k = 0.45; }
    if (kind == 6) { c = mix(mix(vec3f(0.480, 0.130, 0.360), vec3f(0.640, 0.560, 0.400), step(0.45, own)), vec3f(0.620, 0.430, 0.040), step(0.76, own)); k = 0.05; }
    if (kind == 7) { c = mix(vec3f(0.130, 0.155, 0.050), mix(vec3f(0.270, 0.080, 0.045), vec3f(0.420, 0.180, 0.330), step(0.78, own)), step(0.50, own)); }
    return mix(c, tone, k);
}

fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (kind == 6) { return vec3f(0.095, 0.125, 0.045); }
    return vec3f(0.130, 0.105, 0.085);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    if (b == SPRINGS && kind == 1) { return mix(vec3f(0.680, 0.630, 0.530), vec3f(0.480, 0.250, 0.095), smoothstep(-0.1, 0.35, n)); }
    if (kind == 0 || kind == 3) {
        // Ice: blue within, white where the sun has worked it.
        let y = 0.5 + 0.5 * sin(q.y * 1.7 + 3.0 * noised(q * 0.2 + tint * 9.0, 1024).x);
        let c = mix(vec3f(0.250, 0.470, 0.620), vec3f(0.560, 0.710, 0.780), clamp(0.35 + 0.35 * y + 0.8 * n, 0.0, 1.0));
        return mix(c, vec3f(0.780, 0.840, 0.880), smoothstep(0.1, 0.8, up) * 0.6);
    }
    let c = mix(vec3f(0.290, 0.280, 0.270), vec3f(0.140, 0.140, 0.148), tint) * (1.0 + 1.0 * n);
    return mix(c, vec3f(0.340, 0.240, 0.070), smoothstep(0.10, 0.40, n + 0.2 * up) * 0.35);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
