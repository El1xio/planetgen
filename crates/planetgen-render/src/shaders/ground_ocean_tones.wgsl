// Colours of what stands on the ocean worlds of one flora. As mono_leaf and mono_wood.

// Whether a crown lets the sky through its edges (the needles of the conifers do not).
fn airy(b: i32, kind: i32) -> bool {
    if (b < CASCADE) { return kind != 0 || b == MILD; }
    switch (b) {
        case CASCADE: { return kind != 0; }
        case CLIFFS, TIDES: { return kind != 1; }
        case MISTS, COLUMNS: { return kind != 2; }
        default: { return true; }
    }
}

fn ocean_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    let turf = mix(vec3f(0.12, 0.15, 0.045), vec3f(0.19, 0.175, 0.07), own);
    var c = G.wood.rgb;
    var k = 0.35;
    switch (b) {
        case CASCADE: {
            c = mix(vec3f(0.024, 0.052, 0.030), vec3f(0.045, 0.080, 0.030), own);
            if (kind == 1) { c = mix(vec3f(0.075, 0.115, 0.025), vec3f(0.13, 0.15, 0.035), own); }
            if (kind == 6 || kind == 4) { c = vec3f(0.075, 0.135, 0.03); }
            if (kind == 2) { c = turf; k = 0.0; }
        }
        case CLIFFS: {
            c = mix(vec3f(0.050, 0.068, 0.028), vec3f(0.085, 0.095, 0.036), own);
            if (kind == 1) { c = vec3f(0.032, 0.05, 0.03); }
            if (kind == 6 || kind == 4) { c = mix(vec3f(0.21, 0.09, 0.155), vec3f(0.10, 0.095, 0.045), step(0.55, own)); k = 0.15; }
            if (kind == 7) { c = vec3f(0.21, 0.20, 0.09); }
            if (kind == 2) { c = turf; k = 0.0; }
        }
        case SILT: {
            c = mix(vec3f(0.060, 0.078, 0.028), vec3f(0.095, 0.115, 0.040), own);
            if (kind == 1) { c = mix(vec3f(0.17, 0.185, 0.065), vec3f(0.30, 0.24, 0.11), own); k = 0.15; }
            if (kind == 2) { c = mix(vec3f(0.085, 0.14, 0.03), vec3f(0.15, 0.19, 0.05), own); k = 0.1; }
        }
        case MISTS: {
            c = mix(vec3f(0.055, 0.09, 0.045), vec3f(0.15, 0.17, 0.115), own * own);
            if (kind == 0) { c = mix(vec3f(0.075, 0.13, 0.035), vec3f(0.12, 0.165, 0.045), own); }
            if (kind == 2) { c = vec3f(0.035, 0.06, 0.04); }
            if (kind >= 6) { c = vec3f(0.095, 0.15, 0.035); }
        }
        case KELP: {
            c = mix(vec3f(0.060, 0.075, 0.028), vec3f(0.095, 0.105, 0.036), own);
            if (kind == 2 || kind == 7) { c = mix(vec3f(0.070, 0.052, 0.012), vec3f(0.225, 0.155, 0.030), own); k = 0.1; }
            if (kind == 6) { c = vec3f(0.24, 0.215, 0.10); }
            if (kind == 3) { c = turf; k = 0.0; }
        }
        case PINKSEA: {
            c = mix(vec3f(0.19, 0.045, 0.095), vec3f(0.42, 0.17, 0.22), own);
            if (kind == 1) { c = mix(vec3f(0.30, 0.055, 0.12), vec3f(0.13, 0.03, 0.06), own); }
            if (kind == 2) { c = mix(vec3f(0.36, 0.06, 0.155), vec3f(0.68, 0.30, 0.36), own); k = 0.1; }
            if (kind == 3 || kind == 7) { c = mix(vec3f(0.62, 0.25, 0.31), vec3f(0.44, 0.09, 0.19), own); k = 0.1; }
            if (kind == 6) { c = mix(vec3f(0.38, 0.23, 0.20), vec3f(0.20, 0.165, 0.075), own); }
        }
        case COLUMNS: {
            c = mix(vec3f(0.042, 0.060, 0.026), vec3f(0.070, 0.085, 0.032), own);
            if (kind == 6 || kind == 7) { c = vec3f(0.105, 0.15, 0.028); k = 0.15; }
        }
        case TIDES: {
            c = mix(vec3f(0.070, 0.095, 0.030), vec3f(0.12, 0.14, 0.045), own);
            if (kind == 1) { c = vec3f(0.038, 0.060, 0.032); }
            if (kind == 2) { c = mix(vec3f(0.055, 0.075, 0.018), vec3f(0.11, 0.075, 0.022), own); k = 0.15; }
            if (kind == 3) { c = vec3f(0.12, 0.16, 0.045); }
            if (kind == 4) { c = mix(vec3f(0.15, 0.165, 0.065), vec3f(0.30, 0.085, 0.055), step(0.6, own)); }
            if (kind == 6) { c = vec3f(0.22, 0.205, 0.085); }
            if (kind == 7) { c = turf; k = 0.0; }
        }
        case SHELLS: {
            c = mix(vec3f(0.080, 0.090, 0.042), vec3f(0.14, 0.145, 0.075), own);
            if (kind == 0 || kind == 7) {
                c = mix(vec3f(0.70, 0.64, 0.54), vec3f(0.56, 0.47, 0.43), own);
                c = mix(c, vec3f(0.40, 0.33, 0.40), step(0.86, own) * 0.6);
                k = 0.08;
            }
            if (kind == 3) { c = turf; k = 0.0; }
        }
        case REEFS, ISLES: {
            c = mix(vec3f(0.032, 0.085, 0.026), vec3f(0.072, 0.130, 0.036), own);
            if (kind == 0) { c = mix(vec3f(0.11, 0.165, 0.040), vec3f(0.20, 0.205, 0.060), own); k = 0.15; }
            if (b == REEFS && (kind == 2 || kind == 6)) {
                c = mix(vec3f(0.55, 0.27, 0.21), vec3f(0.46, 0.33, 0.12), step(0.4, own));
                c = mix(c, vec3f(0.30, 0.17, 0.36), step(0.8, own));
                k = 0.05;
            }
            if (b == ISLES && kind == 3) { c = turf; k = 0.0; }
        }
        default: {}
    }
    return mix(c, tone, k);
}

fn ocean_wood(b: i32, kind: i32, grain: f32, q: vec3f) -> vec3f {
    let moss = smoothstep(-0.2, 0.2, noised(q * 0.6 + 7.0, 1024).x);
    switch (b) {
        case CASCADE: { return mix(vec3f(0.115, 0.075, 0.05), vec3f(0.065, 0.10, 0.025), moss * 0.7); }
        case MISTS: { return mix(vec3f(0.085, 0.065, 0.045), vec3f(0.075, 0.11, 0.035), moss * 0.85); }
        case CLIFFS, SHELLS: { return vec3f(0.20, 0.18, 0.155); }
        case PINKSEA: { return vec3f(0.17, 0.075, 0.085); }
        case REEFS, ISLES: { if (kind == 0) { return vec3f(0.26, 0.215, 0.165) * (0.85 + 0.25 * sin(q.y * 9.0)); } }
        case SILT: { return vec3f(0.115, 0.10, 0.08); }
        case KELP: { if (kind == 2) { return vec3f(0.20, 0.14, 0.03); } }
        default: {}
    }
    if (kind == 3) { return vec3f(0.27, 0.25, 0.22); }
    return vec3f(0.13, 0.10, 0.07);
}

// Stone: `alb` as a boulder of any world, `n` its fine noise, `q` metres on it, `h` above the sea.
fn ocean_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    if (b >= ATOLLS) { return tropic_stone(b, kind, alb, tint, n, q, h, up); }
    var c = alb;
    let pillar = kind < 4 || kind == 7;
    if (b == COLUMNS) {
        // Drums one over the other; lichen on the heads.
        let drum = smoothstep(0.93, 1.0, sin(q.y * 2.4 + 3.0 * tint + 2.0 * noised(q * 0.4, 1024).x));
        c = vec3f(0.078, 0.074, 0.075) * (0.75 + 0.5 * tint + 0.7 * n) * (1.0 - 0.5 * drum);
        c = mix(c, vec3f(0.15, 0.16, 0.12), smoothstep(0.6, 0.9, up) * 0.6);
    } else if (pillar) {
        // Beds of rock, not the colour of the sea around.
        let warp = noised(q * 0.13 + tint * 9.0, 1024).x;
        let bed = 0.92 + 0.14 * sin(q.y * 0.55 + 9.0 * warp) + 0.12 * sin(q.y * 1.9 + 14.0 * warp) + 0.7 * warp;
        c = (G.rock.rgb * 1.1 + vec3f(0.085, 0.078, 0.066)) * bed * (1.0 + 0.8 * n);
        c = mix(c, vec3f(0.50, 0.49, 0.44), smoothstep(0.1, 0.4, n) * smoothstep(0.35, 0.8, up) * 0.7);
    } else if (b == CASCADE || b == MISTS) {
        c = mix(c, vec3f(0.07, 0.11, 0.025), smoothstep(-0.1, 0.5, up + n) * 0.8);
    }
    // What the tide covers: weed, then shells.
    let low = smoothstep(3.6, 1.2, h + 2.0 * n);
    if (b == SHELLS) { return mix(c, vec3f(0.62, 0.56, 0.47) * (0.8 + 0.9 * n), max(low, 0.35 * smoothstep(0.0, 0.3, n))); }
    return mix(c, vec3f(0.060, 0.058, 0.026), low * 0.55);
}
