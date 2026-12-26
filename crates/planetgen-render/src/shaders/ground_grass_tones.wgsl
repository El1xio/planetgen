// Colours of what stands on the grasslands of one landscape each. In place of
// ground_tropic_tones.wgsl. `tone` is the colour the place has from above: the grass keeps close to
// it, so that the plains do not change as the blades take over from them.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    // Grass: the colour of its place, bleached tufts and green ones side by side.
    if (kind == 2 && b == SILVERY) {
        // Metal, from dull to polished.
        let l = dot(tone, vec3f(0.30, 0.55, 0.15));
        return mix(tone, vec3f(0.98, 1.03, 1.00) * l, 0.6) * mix(0.95, 1.75, own * own);
    }
    if (kind == 2 && b == COPPER) { return tone * mix(vec3f(1.05, 1.06, 1.02), vec3f(1.45, 1.36, 1.30), own); }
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
        case SANDROCK: {
            if (kind == 0) { c = mix(vec3f(0.066, 0.086, 0.040), vec3f(0.108, 0.120, 0.058), own); }
            if (kind == 1) { c = mix(vec3f(0.048, 0.076, 0.028), vec3f(0.080, 0.104, 0.036), own); }
            if (kind == 4) { c = mix(vec3f(0.185, 0.190, 0.125), vec3f(0.260, 0.245, 0.170), own); }
            if (kind == 7) { c = mix(vec3f(0.130, 0.170, 0.042), vec3f(0.330, 0.255, 0.050), own * own); }
        }
        case COPPER: {
            if (kind == 0) { c = mix(vec3f(0.040, 0.100, 0.076), vec3f(0.080, 0.150, 0.110), own); }
            if (kind == 1) { c = mix(vec3f(0.036, 0.092, 0.056), vec3f(0.070, 0.140, 0.082), own); }
            if (kind == 3) { c = mix(vec3f(0.034, 0.074, 0.066), vec3f(0.060, 0.112, 0.096), own); }
            if (kind == 4) { c = mix(vec3f(0.090, 0.170, 0.130), vec3f(0.160, 0.235, 0.180), own); }
            if (kind == 6) { c = mix(vec3f(0.150, 0.270, 0.250), vec3f(0.230, 0.330, 0.310), own); }
            if (kind == 7) { c = mix(vec3f(0.070, 0.300, 0.260), vec3f(0.060, 0.180, 0.330), step(0.55, own)); k = 0.10; }
        }
        case CHALK: {
            if (kind == 0) { c = mix(vec3f(0.066, 0.092, 0.042), vec3f(0.110, 0.130, 0.062), own); }
            if (kind == 1) { c = mix(vec3f(0.088, 0.122, 0.040), vec3f(0.145, 0.168, 0.062), own); }
            if (kind == 4) { c = mix(vec3f(0.140, 0.155, 0.080), vec3f(0.215, 0.215, 0.125), own); }
            if (kind == 6) { c = mix(mix(vec3f(0.480, 0.150, 0.380), vec3f(0.640, 0.480, 0.050), step(0.50, own)), vec3f(0.640, 0.620, 0.560), step(0.78, own)); k = 0.05; }
        }
        case MONSOON: {
            if (kind == 0) { c = mix(vec3f(0.050, 0.092, 0.020), vec3f(0.105, 0.145, 0.034), own); }
            if (kind == 1) { c = mix(vec3f(0.070, 0.118, 0.032), vec3f(0.120, 0.160, 0.050), own); }
            if (kind == 3) { c = mix(vec3f(0.034, 0.072, 0.018), vec3f(0.062, 0.100, 0.026), own); }
            if (kind == 4) { c = mix(vec3f(0.075, 0.125, 0.030), vec3f(0.130, 0.165, 0.048), own); }
            if (kind == 6) { c = mix(vec3f(0.125, 0.190, 0.040), vec3f(0.205, 0.225, 0.070), own); }
        }
        case SILVERY: {
            if (kind == 0) { c = mix(vec3f(0.112, 0.150, 0.150), vec3f(0.185, 0.230, 0.232), own); }
            if (kind == 1) { c = mix(vec3f(0.140, 0.180, 0.180), vec3f(0.225, 0.270, 0.275), own); }
            if (kind == 4) { c = mix(vec3f(0.190, 0.210, 0.180), vec3f(0.300, 0.250, 0.320), step(0.62, own)); }
            if (kind == 6) { c = vec3f(0.760, 0.750, 0.710); k = 0.0; }
        }
        case SINKS: {
            if (kind == 0) { c = mix(vec3f(0.070, 0.105, 0.028), vec3f(0.125, 0.152, 0.042), own); }
            if (kind == 1) { c = mix(vec3f(0.062, 0.092, 0.036), vec3f(0.105, 0.128, 0.050), own); }
            if (kind == 3) { c = mix(vec3f(0.036, 0.062, 0.030), vec3f(0.062, 0.088, 0.036), own); }
            if (kind == 6) { c = mix(mix(vec3f(0.640, 0.470, 0.045), vec3f(0.560, 0.540, 0.480), step(0.45, own)), vec3f(0.380, 0.130, 0.330), step(0.78, own)); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.060, 0.125, 0.030), vec3f(0.105, 0.165, 0.046), own); }
        }
        case HEARTLAND: {
            if (kind == 0) { c = mix(vec3f(0.056, 0.108, 0.030), vec3f(0.100, 0.150, 0.044), own); }
            if (kind == 1) { c = mix(vec3f(0.034, 0.066, 0.030), vec3f(0.062, 0.092, 0.038), own); }
            if (kind == 3) { c = mix(vec3f(0.080, 0.128, 0.052), vec3f(0.130, 0.165, 0.075), own); }
            if (kind == 6) { c = mix(vec3f(0.095, 0.155, 0.050), vec3f(0.165, 0.200, 0.080), own); }
        }
        default: {}
    }
    return mix(c, tone * select(1.0, 1.15, kind == 0 || kind == 3), k);
}

// (Of the flowers: their stems and leaves, under the petals.)
fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (kind == 6 && b != SAHEL && b != SANDROCK && b != COPPER && b != MONSOON && b != HEARTLAND) { return vec3f(0.105, 0.150, 0.042); }
    if (b == SILVERY && (kind == 0 || kind == 1)) {
        let n = noised(q * vec3f(3.2, 5.5, 3.2) + 3.0, 1024).x;
        return mix(vec3f(0.480, 0.480, 0.455), vec3f(0.090, 0.090, 0.090), smoothstep(0.18, 0.34, n));
    }
    if (b == MONSOON) { return mix(vec3f(0.215, 0.180, 0.135), vec3f(0.130, 0.105, 0.080), smoothstep(-0.15, 0.2, noised(q * vec3f(1.2, 0.35, 1.2), 1024).x)); }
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
    if ((b == VELD && kind == 3) || (b == SAHEL && kind == 7) || (b == MONSOON && kind == 7)) { return mix(vec3f(0.370, 0.180, 0.092), vec3f(0.285, 0.125, 0.066), tint) * (1.0 + 1.1 * n); }
    if (b == SANDROCK && (kind == 3 || kind == 6)) {
        // The beds go on from one tower to the next.
        let y = h * 0.24 + 0.8 * noised(q * 0.11, 1024).x;
        let t = fract(sin(floor(y) * 12.9898) * 43758.547);
        let c = mix(mix(vec3f(0.350, 0.120, 0.060), vec3f(0.500, 0.215, 0.100), t), vec3f(0.540, 0.300, 0.160), step(0.80, t) * select(1.0, 0.25, kind == 3));
        return mix(c * (1.0 - 0.28 * (1.0 - smoothstep(0.0, 0.15, fract(y)))) * (1.0 + 0.9 * n), vec3f(0.110, 0.050, 0.038), smoothstep(0.10, 0.45, n + 0.2 * up) * 0.35);
    }
    if (b == CHALK && kind == 3) { return mix(vec3f(0.690, 0.670, 0.610), vec3f(0.420, 0.405, 0.360), smoothstep(-0.05, 0.40, n + 0.15 * tint) * 0.8) * (1.0 + 0.6 * n); }
    if (b == SILVERY && kind == 3) { return mix(vec3f(0.195, 0.202, 0.210), vec3f(0.085, 0.090, 0.098), tint) * (1.0 + 1.1 * n); }
    // Centres of the flowers.
    if (kind == 6) { return vec3f(0.070, 0.042, 0.022); }
    var pale = vec3f(0.310, 0.285, 0.245);
    var dark = vec3f(0.185, 0.168, 0.150);
    var moss = vec3f(0.260, 0.255, 0.130);
    if (b == VELD) { pale = vec3f(0.370, 0.285, 0.220); dark = vec3f(0.240, 0.165, 0.125); moss = vec3f(0.350, 0.265, 0.070); }
    if (b == SAHEL) { pale = vec3f(0.330, 0.165, 0.100); dark = vec3f(0.170, 0.078, 0.052); moss = dark; }
    if (b == ASPENS) { moss = vec3f(0.130, 0.150, 0.062); }
    if (b == SANDROCK) { pale = vec3f(0.500, 0.235, 0.115); dark = vec3f(0.340, 0.125, 0.064); moss = vec3f(0.120, 0.055, 0.042); }
    if (b == COPPER) { pale = vec3f(0.330, 0.330, 0.285); dark = vec3f(0.170, 0.190, 0.175); moss = vec3f(0.070, 0.380, 0.300); }
    if (b == CHALK) { pale = vec3f(0.690, 0.670, 0.610); dark = vec3f(0.520, 0.500, 0.440); moss = vec3f(0.330, 0.320, 0.230); }
    if (b == MONSOON) { pale = vec3f(0.260, 0.225, 0.195); dark = vec3f(0.150, 0.128, 0.112); moss = vec3f(0.095, 0.125, 0.045); }
    if (b == SINKS) { pale = vec3f(0.560, 0.535, 0.470); dark = vec3f(0.400, 0.380, 0.325); moss = vec3f(0.230, 0.240, 0.115); }
    if (b == HEARTLAND) { pale = vec3f(0.420, 0.210, 0.125); dark = vec3f(0.260, 0.105, 0.066); moss = vec3f(0.105, 0.052, 0.040); }
    if (b == SILVERY) { pale = vec3f(0.200, 0.206, 0.212); dark = vec3f(0.105, 0.110, 0.118); moss = vec3f(0.310, 0.320, 0.260); }
    let c = mix(pale, dark, tint) * (1.0 + 1.0 * n);
    return mix(c, moss, smoothstep(0.05, 0.40, n + 0.25 * up) * 0.45);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
