// Colours of what stands on the cold lands of one landscape each. In place of
// ground_tropic_tones.wgsl.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    if (kind == 2) { return tone * mix(vec3f(1.10, 1.06, 0.96), vec3f(1.65, 1.45, 1.20), own); }
    // The snow on the heads of the towers of ice.
    if (kind == 3 && b < BOREAL) { return vec3f(0.780, 0.830, 0.870); }
    var c = mix(vec3f(0.085, 0.105, 0.045), vec3f(0.190, 0.120, 0.055), own);
    var k = 0.25;
    if (kind == 0) { c = mix(vec3f(0.050, 0.070, 0.036), vec3f(0.400, 0.245, 0.040), smoothstep(0.30, 0.60, own)); k = 0.45; }
    if (kind == 6) { c = mix(mix(vec3f(0.480, 0.130, 0.360), vec3f(0.640, 0.560, 0.400), step(0.45, own)), vec3f(0.620, 0.430, 0.040), step(0.76, own)); k = 0.05; }
    if (kind == 7) { c = mix(vec3f(0.130, 0.155, 0.050), mix(vec3f(0.270, 0.080, 0.045), vec3f(0.420, 0.180, 0.330), step(0.78, own)), step(0.50, own)); }
    switch (b) {
        case BOREAL: {
            if (kind == 0) { c = mix(vec3f(0.028, 0.048, 0.030), vec3f(0.056, 0.076, 0.040), own); k = 0.10; }
            if (kind == 1) { c = mix(vec3f(0.120, 0.145, 0.040), vec3f(0.290, 0.215, 0.040), own); k = 0.65; }
            if (kind == 6) { c = mix(vec3f(0.400, 0.085, 0.300), vec3f(0.470, 0.200, 0.370), own); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.400, 0.405, 0.300), vec3f(0.500, 0.490, 0.390), own); }
        }
        case SNOWS: {
            if (kind == 0) { c = mix(vec3f(0.040, 0.058, 0.046), vec3f(0.070, 0.088, 0.066), own); k = 0.08; }
            if (kind == 1) { c = mix(vec3f(0.030, 0.050, 0.034), vec3f(0.056, 0.076, 0.046), own); k = 0.08; }
            if (kind == 4) { c = mix(vec3f(0.340, 0.080, 0.035), vec3f(0.380, 0.210, 0.045), own); k = 0.35; }
        }
        case HIGHLAND: {
            if (kind == 0) { c = mix(vec3f(0.130, 0.170, 0.078), vec3f(0.200, 0.225, 0.120), own); k = 0.10; }
            if (kind == 1) { c = mix(vec3f(0.075, 0.095, 0.040), vec3f(0.125, 0.135, 0.062), own); }
            if (kind == 3) { c = mix(vec3f(0.260, 0.290, 0.250), vec3f(0.330, 0.310, 0.420), own); k = 0.0; }
            if (kind == 4) { c = mix(vec3f(0.150, 0.160, 0.082), vec3f(0.230, 0.215, 0.120), own); }
            if (kind == 7) { c = mix(vec3f(0.130, 0.205, 0.036), vec3f(0.205, 0.255, 0.062), own); k = 0.10; }
        }
        case DUNEWOOD: {
            if (kind == 0) { c = mix(vec3f(0.036, 0.060, 0.026), vec3f(0.070, 0.090, 0.036), own); k = 0.08; }
            if (kind == 1) { c = mix(vec3f(0.032, 0.054, 0.028), vec3f(0.058, 0.080, 0.034), own); k = 0.08; }
            if (kind == 4) { c = mix(vec3f(0.090, 0.115, 0.042), vec3f(0.170, 0.175, 0.075), own); }
            if (kind == 6) { c = mix(vec3f(0.340, 0.110, 0.290), vec3f(0.460, 0.220, 0.390), own); k = 0.15; }
        }
        case FJORDS: {
            if (kind == 0) { c = mix(vec3f(0.030, 0.052, 0.030), vec3f(0.056, 0.080, 0.038), own); k = 0.10; }
            if (kind == 1) { c = mix(vec3f(0.100, 0.140, 0.034), vec3f(0.175, 0.185, 0.050), own); }
            if (kind == 6) { c = mix(mix(vec3f(0.250, 0.110, 0.520), vec3f(0.420, 0.180, 0.520), own), vec3f(0.600, 0.420, 0.520), step(0.82, own)); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.095, 0.150, 0.034), vec3f(0.160, 0.185, 0.050), own); }
        }
        default: {}
    }
    return mix(c, tone, k);
}

fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (kind == 1 && (b == BOREAL || b == FJORDS)) {
        // Birch: white bark, black eyes.
        let n = noised(q * vec3f(3.2, 5.5, 3.2) + 3.0, 1024).x;
        let line = noised(q * vec3f(1.4, 13.0, 1.4) + 9.0, 1024).x;
        return mix(vec3f(0.600, 0.575, 0.520), vec3f(0.055, 0.050, 0.046), max(smoothstep(0.20, 0.34, n), smoothstep(0.28, 0.40, line) * 0.7));
    }
    if (kind == 3 && b >= BOREAL && b != HIGHLAND) { return vec3f(0.250, 0.235, 0.215); }
    if (b == HIGHLAND) {
        if (kind == 0) { return mix(vec3f(0.150, 0.100, 0.066), vec3f(0.085, 0.060, 0.044), smoothstep(-0.2, 0.25, noised(q * vec3f(3.0, 7.0, 3.0), 1024).x)); }
        // Red bark, in papery sheets.
        if (kind == 1) { return mix(vec3f(0.330, 0.140, 0.075), vec3f(0.180, 0.080, 0.050), smoothstep(-0.1, 0.25, noised(q * vec3f(2.0, 5.0, 2.0), 1024).x)); }
        if (kind == 3) { return vec3f(0.135, 0.180, 0.120); }
    }
    if (b == DUNEWOOD && kind < 2) { return mix(vec3f(0.290, 0.145, 0.080), vec3f(0.130, 0.092, 0.070), smoothstep(-0.15, 0.25, noised(q * vec3f(1.5, 0.5, 1.5), 1024).x)); }
    if (kind == 6) { return vec3f(0.095, 0.125, 0.045); }
    return vec3f(0.130, 0.105, 0.085);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    if (b == SPRINGS && kind == 1) { return mix(vec3f(0.680, 0.630, 0.530), vec3f(0.480, 0.250, 0.095), smoothstep(-0.1, 0.35, n)); }
    if (b == SNOWS && kind == 0) { return mix(vec3f(0.640, 0.700, 0.770), vec3f(0.830, 0.855, 0.890), smoothstep(-0.4, 0.6, up + 0.8 * n)); }
    if (b == HIGHLAND && kind == 3) { return vec3f(0.180, 0.140, 0.095) * (0.8 + 0.35 * sin(q.y * 14.0)); }
    if (kind == 6 && b >= BOREAL) { return vec3f(0.070, 0.042, 0.022); }
    if (b < BOREAL && (kind == 0 || kind == 3)) {
        // Ice: blue within, white where the sun has worked it.
        let y = 0.5 + 0.5 * sin(q.y * 1.7 + 3.0 * noised(q * 0.2 + tint * 9.0, 1024).x);
        let c = mix(vec3f(0.250, 0.470, 0.620), vec3f(0.560, 0.710, 0.780), clamp(0.35 + 0.35 * y + 0.8 * n, 0.0, 1.0));
        return mix(c, vec3f(0.780, 0.840, 0.880), smoothstep(0.1, 0.8, up) * 0.6);
    }
    if (b == HIGHLAND) { return mix(vec3f(0.360, 0.270, 0.190), vec3f(0.215, 0.140, 0.100), tint) * (1.0 + 1.0 * n); }
    let c = mix(vec3f(0.290, 0.280, 0.270), vec3f(0.140, 0.140, 0.148), tint) * (1.0 + 1.0 * n);
    return mix(c, vec3f(0.340, 0.240, 0.070), smoothstep(0.10, 0.40, n + 0.2 * up) * 0.35);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
