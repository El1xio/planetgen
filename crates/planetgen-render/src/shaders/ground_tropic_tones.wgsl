// Colours of what stands on the wet tropical worlds of one flora. As ocean_leaf, ocean_wood and
// ocean_stone.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    let turf = mix(vec3f(0.10, 0.14, 0.04), vec3f(0.17, 0.165, 0.06), own);
    // Broadleaved crowns of a rain forest, one in many in flower.
    var c = mix(vec3f(0.024, 0.066, 0.020), vec3f(0.070, 0.125, 0.030), own);
    var k = 0.28;
    let palm = mix(vec3f(0.085, 0.145, 0.034), vec3f(0.165, 0.19, 0.055), own);
    let fern = mix(vec3f(0.070, 0.145, 0.030), vec3f(0.12, 0.185, 0.045), own);
    switch (b) {
        case ATOLLS: {
            if (kind == 0) { c = palm; k = 0.12; }
            if (kind == 6) { c = fern; }
            if (kind == 2) { c = mix(vec3f(0.55, 0.27, 0.21), vec3f(0.46, 0.33, 0.12), step(0.4, own)); k = 0.05; }
        }
        case MANGROVE: {
            if (kind == 0) { c = mix(vec3f(0.040, 0.085, 0.022), vec3f(0.095, 0.140, 0.032), own); }
            if (kind == 2) { c = palm; }
            if (kind == 6) { c = fern; }
        }
        case TEPUIS: {
            if (kind == 2 || kind == 6) { c = fern; }
            if (kind == 7) { c = mix(vec3f(0.17, 0.20, 0.055), vec3f(0.36, 0.085, 0.055), step(0.55, own)); k = 0.05; }
            if (kind == 3) { c = turf; k = 0.0; }
            if (kind < 2 && fract(tint * 23.7) > 0.965) { c = vec3f(0.42, 0.25, 0.045); k = 0.05; }
        }
        case SINKHOLES: {
            c = mix(vec3f(0.040, 0.078, 0.024), vec3f(0.095, 0.130, 0.038), own);
            if (kind == 2) { c = palm; }
            if (kind == 6) { c = fern; }
        }
        case SPORES: {
            c = mix(vec3f(0.46, 0.115, 0.045), vec3f(0.36, 0.055, 0.115), smoothstep(0.2, 0.45, own));
            c = mix(c, vec3f(0.54, 0.29, 0.060), smoothstep(0.55, 0.65, own));
            c = mix(c, vec3f(0.155, 0.075, 0.23), smoothstep(0.80, 0.88, own));
            c = mix(vec3f(dot(c, vec3f(0.2126, 0.7152, 0.0722))), c, 0.86) * 0.62;
            k = 0.22;
            if (kind == 3) { c = fern * 0.8; }
            if (kind == 4) { c = mix(vec3f(0.44, 0.21, 0.06), vec3f(0.22, 0.10, 0.17), own); }
            if (kind == 6) { c = mix(vec3f(0.66, 0.36, 0.05), vec3f(0.60, 0.16, 0.13), step(0.5, own)); }
            if (kind == 7) { c = mix(vec3f(0.40, 0.13, 0.25), vec3f(0.56, 0.33, 0.10), own); }
        }
        case ALOFT: {
            c = mix(vec3f(0.060, 0.120, 0.080), vec3f(0.135, 0.195, 0.125), own);
            if (kind == 1 || kind == 6) { c = mix(vec3f(0.115, 0.20, 0.12), vec3f(0.17, 0.24, 0.15), own); }
            if (kind == 2 || kind == 3) { c = mix(vec3f(0.64, 0.42, 0.32), vec3f(0.55, 0.53, 0.36), own); k = 0.0; }
            if (kind == 7) { c = vec3f(0.33, 0.27, 0.23); }
        }
        case LILIES: {
            if (kind == 0) { c = mix(vec3f(0.050, 0.120, 0.024), vec3f(0.125, 0.200, 0.045), own); c = mix(c, vec3f(0.20, 0.070, 0.045), step(0.92, own)); k = 0.0; }
            if (kind == 1) { c = mix(vec3f(0.70, 0.30, 0.42), vec3f(0.78, 0.68, 0.64), step(0.55, own)); k = 0.0; }
            if (kind == 2) { c = mix(vec3f(0.105, 0.180, 0.040), vec3f(0.20, 0.235, 0.075), own); k = 0.1; }
            if (kind == 6) { c = palm; }
            if (kind == 7) { c = fern; }
        }
        case GLASS: {
            c = mix(vec3f(0.018, 0.070, 0.022), vec3f(0.046, 0.125, 0.032), own);
            if (kind == 1 || kind == 6) { c = mix(vec3f(0.050, 0.155, 0.030), vec3f(0.095, 0.195, 0.040), own); }
        }
        case STORMS: {
            c = mix(vec3f(0.034, 0.066, 0.030), vec3f(0.080, 0.115, 0.040), own);
            if (kind == 6) { c = fern * 0.85; }
            if (kind == 7) { c = vec3f(0.17, 0.175, 0.07); }
        }
        case VENTS: {
            if (kind == 1) { c = palm; }
            if (kind == 2 || kind == 6) { c = fern; }
        }
        case GLOWING: {
            c = mix(vec3f(0.014, 0.065, 0.070), vec3f(0.040, 0.135, 0.110), own);
            c = mix(c, vec3f(0.080, 0.045, 0.160), step(0.68, own));
            if (kind == 1) { c = mix(vec3f(0.22, 0.52, 0.46), vec3f(0.36, 0.30, 0.62), step(0.6, own)); k = 0.0; }
            if (kind == 2) { c = mix(vec3f(0.070, 0.24, 0.26), vec3f(0.21, 0.13, 0.36), step(0.5, own)); k = 0.05; }
            if (kind == 3 || kind == 7) { c = mix(vec3f(0.035, 0.165, 0.135), vec3f(0.060, 0.10, 0.21), own); }
            if (kind == 4 || kind == 6) { c = mix(vec3f(0.11, 0.36, 0.34), vec3f(0.29, 0.17, 0.46), step(0.5, own)); k = 0.05; }
        }
        default: {}
    }
    return mix(c, tone, k);
}

fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    let moss = smoothstep(-0.2, 0.2, noised(q * 0.6 + 7.0, 1024).x);
    if (kind == 0 && b == ATOLLS || kind == 6 && b == LILIES || kind == 2 && (b == MANGROVE || b == SINKHOLES)) {
        return vec3f(0.26, 0.215, 0.165) * (0.85 + 0.25 * sin(q.y * 9.0));
    }
    switch (b) {
        case MANGROVE: {
            // What the tide covers is black.
            if (kind == 7) { return vec3f(0.105, 0.080, 0.055); }
            return mix(vec3f(0.050, 0.038, 0.027), vec3f(0.185, 0.145, 0.105), smoothstep(0.3, 1.4, q.y));
        }
        case SPORES: { return vec3f(0.20, 0.12, 0.09); }
        case ALOFT: { if (kind == 2 || kind == 3) { return vec3f(0.23, 0.25, 0.14); } return vec3f(0.24, 0.225, 0.19); }
        case GLASS: { return mix(vec3f(0.10, 0.075, 0.055), vec3f(0.050, 0.095, 0.022), moss * 0.8); }
        case STORMS: { return vec3f(0.185, 0.155, 0.120); }
        case GLOWING: { return vec3f(0.050, 0.060, 0.080); }
        case LILIES: { return vec3f(0.14, 0.12, 0.09); }
        default: {}
    }
    if (kind == 3 && b == SINKHOLES) { return vec3f(0.30, 0.28, 0.24); }
    return mix(vec3f(0.155, 0.125, 0.095), vec3f(0.070, 0.095, 0.030), moss * 0.55);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    var c = alb;
    switch (b) {
        case TEPUIS: {
            let bed = 0.86 + 0.22 * sin(q.y * 1.7 + 6.0 * noised(q * 0.2 + tint * 9.0, 1024).x);
            c = mix(vec3f(0.34, 0.225, 0.165), vec3f(0.24, 0.185, 0.160), tint) * bed * (1.0 + 0.7 * n);
            c = mix(c, vec3f(0.058, 0.052, 0.050), smoothstep(-0.05, 0.35, n + 0.3 * up) * 0.7);
        }
        case SINKHOLES, ATOLLS: {
            c = vec3f(0.43, 0.41, 0.35) * (0.75 + 0.3 * tint + 0.8 * n);
            c = mix(c, vec3f(0.085, 0.105, 0.040), smoothstep(0.1, 0.8, up - n) * 0.5);
        }
        case GLASS: { c = vec3f(0.020, 0.019, 0.024) * (1.0 + 1.6 * tint + 2.0 * n); }
        case VENTS: {
            // Sinter, laid down in sheets, stained by the water that runs over it.
            let sheet = 0.88 + 0.14 * sin(q.y * 7.0 + 3.0 * n);
            c = mix(vec3f(0.60, 0.555, 0.48), vec3f(0.47, 0.27, 0.10), smoothstep(-0.05, 0.3, n + 0.25 * (tint - 0.5))) * sheet;
            if (kind == 5) { c = mix(c, alb, 0.6); }
        }
        case SPORES: { c = mix(c, vec3f(0.34, 0.15, 0.06), smoothstep(-0.1, 0.5, up + n) * 0.7); }
        case GLOWING: { c = mix(c * 0.7, vec3f(0.035, 0.11, 0.095), smoothstep(-0.1, 0.5, up + n) * 0.8); }
        default: { c = mix(c, vec3f(0.065, 0.105, 0.025), smoothstep(-0.1, 0.5, up + n) * 0.7); }
    }
    let low = smoothstep(3.0, 1.0, h + 2.0 * n);
    return mix(c, vec3f(0.060, 0.058, 0.026), low * 0.5);
}

// Light given by the plants at night, over that of night_life. `part`, `light`: as in the mesh.
fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    var k = 0.0;
    if (b == GLOWING) {
        if (part > 8.5) { k = 5.0; }                                   // lanterns
        else if (part > 5.5) { k = 0.35 + 1.3 * light * light; }        // fronds, brightest at the tips
        else if (part > 3.5) { k = 2.0; }                              // gills
        else if (part > 2.5) { k = 0.5 + 0.8 * smoothstep(0.1, 0.3, noised(q * 2.3, 1024).x); }
        else if (part > 0.5) { k = 0.10 * light + 0.8 * smoothstep(0.05, 0.35, noised(q * 1.3 + tint * 31.0, 1024).x) * light; }
        else { k = 0.35 * smoothstep(0.1, 0.02, abs(noised(q * vec3f(1.4, 0.35, 1.4) + tint * 9.0, 1024).x)); }
    } else {
        if (part > 3.5 && part < 4.5) { k = 2.2; }
        else if (part > 2.5 && part < 3.5) { k = 0.9 * smoothstep(0.18, 0.32, noised(q * 1.9 + tint * 17.0, 1024).x); }
        else if (part > 5.5 && kind == 7) { k = 0.7 * light; }
    }
    let pulse = 0.75 + 0.25 * sin(u.cam.w * 0.9 + tint * 40.0);
    return mix(u.bio.rgb, u.bio2.rgb, step(0.72, own) * 0.8) * k * pulse * 0.035;
}
