// Colours of what stands in the deserts of one landscape each. In place of ground_tropic_tones.wgsl.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    // Thorn trees and salt bushes: small grey leaves.
    var c = mix(vec3f(0.095, 0.110, 0.045), vec3f(0.165, 0.165, 0.080), own);
    var k = 0.15;
    let straw = mix(vec3f(0.40, 0.310, 0.135), vec3f(0.245, 0.235, 0.090), own * own);
    switch (b) {
        case SANDSEA: {
            if (kind == 6) { c = straw; k = 0.1; }
        }
        case OASES: {
            if (kind == 0) { c = mix(vec3f(0.070, 0.120, 0.038), vec3f(0.130, 0.165, 0.062), own); k = 0.08; }
            if (kind == 1) { c = mix(vec3f(0.050, 0.095, 0.022), vec3f(0.095, 0.140, 0.034), own); }
            if (kind == 2) { c = mix(vec3f(0.080, 0.105, 0.036), vec3f(0.135, 0.150, 0.056), own); }
            if (kind == 3) { c = mix(vec3f(0.115, 0.165, 0.045), vec3f(0.235, 0.225, 0.090), own); }
            if (kind == 6) { c = mix(straw, vec3f(0.165, 0.195, 0.060), smoothstep(0.35, 0.6, own)); }
        }
        case OUTBACK: {
            if (kind == 0) { c = mix(vec3f(0.092, 0.122, 0.056), vec3f(0.150, 0.170, 0.090), own); }
            if (kind == 1) { c = mix(vec3f(0.098, 0.102, 0.054), vec3f(0.150, 0.150, 0.088), own); }
            if (kind == 4) { c = mix(vec3f(0.125, 0.128, 0.070), vec3f(0.205, 0.205, 0.140), own); }
            if (kind == 6) { c = mix(vec3f(0.235, 0.225, 0.082), vec3f(0.385, 0.300, 0.125), own); k = 0.12; }
        }
        default: {}
    }
    return mix(c, tone, k);
}

fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (b == OASES && kind == 0) { return vec3f(0.215, 0.160, 0.105) * (0.80 + 0.35 * sin(q.y * 11.0)); }
    if (b == OUTBACK && kind == 0) {
        // Smooth white bark, coming off in patches.
        return mix(vec3f(0.60, 0.555, 0.480), vec3f(0.36, 0.265, 0.185), smoothstep(0.08, 0.25, noised(q * vec3f(0.8, 0.45, 0.8) + 3.0, 1024).x));
    }
    // Dead wood, bleached by the sun.
    if ((b == SANDSEA && kind == 1) || (b == OUTBACK && (kind == 3 || kind == 7))) { return vec3f(0.255, 0.215, 0.175); }
    return vec3f(0.125, 0.092, 0.062);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    if (b == OUTBACK) {
        if (kind == 2) { return mix(vec3f(0.330, 0.128, 0.058), vec3f(0.250, 0.092, 0.045), tint) * (1.0 + 1.1 * n); }
        let c = mix(vec3f(0.370, 0.140, 0.062), vec3f(0.250, 0.088, 0.045), tint) * (1.0 + 0.9 * n);
        return mix(c, vec3f(0.075, 0.045, 0.038), smoothstep(0.02, 0.35, n + 0.2 * up) * 0.5);
    }
    if (kind == 3) {
        // Soft beds cut back under hard ones.
        let bed = 0.84 + 0.24 * sin(q.y * 2.1 + 5.0 * noised(q * 0.15 + tint * 9.0, 1024).x);
        return mix(mix(G.rock.rgb, G.beach.rgb, 0.45), alb, 0.3) * bed * (1.0 + 0.6 * n);
    }
    return mix(alb, vec3f(0.070, 0.050, 0.040), smoothstep(-0.05, 0.5, n + 0.35 * up) * 0.55);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
