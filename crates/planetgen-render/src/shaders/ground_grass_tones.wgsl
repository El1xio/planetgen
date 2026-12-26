// Colours of what stands on the grasslands of one landscape each. In place of
// ground_tropic_tones.wgsl. `tone` is the colour the place has from above: the grass keeps close to
// it, so that the plains do not change as the blades take over from them.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    // Grass: the colour of its place, bleached tufts and green ones side by side.
    if (kind == 2) {
        let dry = dot(tone, vec3f(0.35, 0.55, 0.10)) * vec3f(1.32, 1.04, 0.56);
        return mix(tone, dry, 0.12 + 0.30 * own) * mix(1.05, 1.48, own);
    }
    var c = mix(vec3f(0.115, 0.125, 0.055), vec3f(0.185, 0.180, 0.090), own);
    var k = 0.25;
    switch (b) {
        case STEPPE: {
            if (kind == 0) { c = mix(vec3f(0.078, 0.110, 0.034), vec3f(0.135, 0.155, 0.046), own); }
            if (kind == 1) { c = mix(vec3f(0.095, 0.130, 0.046), vec3f(0.150, 0.170, 0.075), own); }
            if (kind == 3) { c = mix(vec3f(0.038, 0.060, 0.030), vec3f(0.250, 0.170, 0.040), step(0.6, own)); }
            if (kind == 4) { c = mix(vec3f(0.190, 0.195, 0.135), vec3f(0.265, 0.255, 0.185), own); }
            if (kind == 6) { c = mix(mix(vec3f(0.560, 0.070, 0.030), vec3f(0.620, 0.420, 0.040), step(0.52, own)), vec3f(0.600, 0.550, 0.480), step(0.86, own)); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.400, 0.070, 0.050), vec3f(0.300, 0.110, 0.055), own); }
        }
        case PRAIRIE: {
            if (kind == 0) { c = mix(vec3f(0.070, 0.105, 0.028), vec3f(0.125, 0.155, 0.040), own); }
            if (kind == 1) { c = mix(vec3f(0.060, 0.092, 0.028), vec3f(0.110, 0.135, 0.036), own); }
            if (kind == 3) { c = mix(vec3f(0.130, 0.165, 0.048), vec3f(0.260, 0.215, 0.085), own); }
            if (kind == 6) { c = mix(mix(vec3f(0.420, 0.140, 0.400), vec3f(0.680, 0.440, 0.025), step(0.42, own)), vec3f(0.640, 0.600, 0.520), step(0.80, own)); k = 0.30; }
        }
        case VELD: {
            if (kind == 0) { c = mix(vec3f(0.090, 0.112, 0.036), vec3f(0.150, 0.155, 0.058), own); }
            if (kind == 1) { c = mix(vec3f(0.620, 0.170, 0.022), vec3f(0.640, 0.330, 0.030), own); k = 0.0; }
            if (kind == 7) { c = mix(vec3f(0.080, 0.125, 0.056), vec3f(0.130, 0.165, 0.080), own); }
        }
        case SAHEL: {
            if (kind == 0) { c = mix(vec3f(0.108, 0.122, 0.048), vec3f(0.170, 0.170, 0.080), own); }
            if (kind == 1) { c = mix(vec3f(0.090, 0.122, 0.036), vec3f(0.140, 0.160, 0.055), own); }
            if (kind == 6) { c = mix(vec3f(0.110, 0.140, 0.070), vec3f(0.180, 0.190, 0.110), own); }
        }
        case ASPENS: {
            // All the trunks of a clone wear its colour.
            if (kind == 0 || kind == 3) { c = mix(vec3f(0.520, 0.330, 0.035), vec3f(0.560, 0.420, 0.080), own); k = 0.72; }
            if (kind == 1) { c = mix(vec3f(0.030, 0.052, 0.030), vec3f(0.056, 0.080, 0.036), own); k = 0.08; }
            if (kind == 6) { c = mix(mix(vec3f(0.200, 0.120, 0.500), vec3f(0.420, 0.200, 0.440), step(0.6, own)), vec3f(0.620, 0.580, 0.500), step(0.85, own)); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.150, 0.180, 0.050), vec3f(0.330, 0.200, 0.060), own); }
        }
        default: {}
    }
    return mix(c, tone * select(1.0, 1.15, kind == 0 || kind == 3), k);
}

// (Of the flowers: their stems and leaves, under the petals.)
fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (kind == 6 && b != SAHEL) { return vec3f(0.105, 0.150, 0.042); }
    if (b == ASPENS && (kind == 0 || kind == 3)) {
        // White bark, black eyes where the branches were.
        let n = noised(q * vec3f(3.2, 5.5, 3.2) + 3.0, 1024).x;
        let line = noised(q * vec3f(1.4, 13.0, 1.4) + 9.0, 1024).x;
        return mix(vec3f(0.640, 0.620, 0.530), vec3f(0.055, 0.050, 0.044), max(smoothstep(0.22, 0.34, n), smoothstep(0.30, 0.40, line) * 0.7));
    }
    // Rosettes of the aloes: thick grey leaves.
    if (b == VELD && kind == 1) { return vec3f(0.150, 0.185, 0.115); }
    if (b == SAHEL && kind == 1) { return mix(vec3f(0.310, 0.255, 0.180), vec3f(0.225, 0.175, 0.118), smoothstep(-0.15, 0.2, noised(q * vec3f(1.2, 0.35, 1.2), 1024).x)); }
    if (b == SAHEL && kind == 3) { return vec3f(0.290, 0.250, 0.205); }
    if (b == SAHEL && kind == 6) { return vec3f(0.215, 0.165, 0.110); }
    return vec3f(0.140, 0.105, 0.075);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    // Stems of the aloes under their dead leaves; mounds of baked earth.
    if (b == VELD && kind == 1) { return vec3f(0.200, 0.145, 0.100) * (0.8 + 0.35 * sin(q.y * 14.0)); }
    if ((b == VELD && kind == 3) || (b == SAHEL && kind == 7)) { return mix(vec3f(0.370, 0.180, 0.092), vec3f(0.285, 0.125, 0.066), tint) * (1.0 + 1.1 * n); }
    // Centres of the flowers.
    if (kind == 6) { return vec3f(0.070, 0.042, 0.022); }
    var pale = vec3f(0.310, 0.285, 0.245);
    var dark = vec3f(0.185, 0.168, 0.150);
    var moss = vec3f(0.260, 0.255, 0.130);
    if (b == VELD) { pale = vec3f(0.370, 0.285, 0.220); dark = vec3f(0.240, 0.165, 0.125); moss = vec3f(0.350, 0.265, 0.070); }
    if (b == SAHEL) { pale = vec3f(0.330, 0.165, 0.100); dark = vec3f(0.170, 0.078, 0.052); moss = dark; }
    if (b == ASPENS) { moss = vec3f(0.130, 0.150, 0.062); }
    let c = mix(pale, dark, tint) * (1.0 + 1.0 * n);
    return mix(c, moss, smoothstep(0.05, 0.40, n + 0.25 * up) * 0.45);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
