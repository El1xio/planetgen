// Colours of what stands on the arid lands of one landscape each. In place of
// ground_tropic_tones.wgsl.

fn tropic_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    let own = fract(tint * 7.31);
    // Sage and salt bush; dry grass; juniper.
    var c = mix(vec3f(0.130, 0.140, 0.080), vec3f(0.215, 0.215, 0.150), own);
    var k = 0.12;
    let straw = mix(vec3f(0.430, 0.330, 0.145), vec3f(0.270, 0.245, 0.100), own * own);
    let juniper = mix(vec3f(0.052, 0.072, 0.034), vec3f(0.090, 0.105, 0.052), own);
    if (kind == 6) { c = straw; }
    switch (b) {
        case MESAS, STRIPED: {
            if (kind == 0) { c = juniper; }
            if (kind == 7) { c = mix(vec3f(0.130, 0.160, 0.085), vec3f(0.235, 0.230, 0.110), own); }
        }
        case FOGLAND: {
            if (kind == 1) { c = mix(vec3f(0.115, 0.155, 0.080), vec3f(0.175, 0.200, 0.120), own); }
            if (kind == 2) { c = mix(vec3f(0.095, 0.125, 0.048), vec3f(0.200, 0.140, 0.062), own * own); }
            if (kind == 7) { c = mix(vec3f(0.230, 0.270, 0.180), vec3f(0.460, 0.205, 0.045), step(0.52, own)); }
        }
        case MIDSEA, PROVENCE: {
            if (kind == 0) { c = mix(vec3f(0.052, 0.082, 0.022), vec3f(0.092, 0.122, 0.034), own); }
            if (kind == 1) { c = mix(vec3f(0.135, 0.155, 0.088), vec3f(0.215, 0.230, 0.155), own); }
            if (kind == 2) { c = mix(vec3f(0.022, 0.040, 0.018), vec3f(0.040, 0.062, 0.026), own); }
            if (kind == 3) { c = mix(vec3f(0.036, 0.054, 0.020), vec3f(0.066, 0.086, 0.030), own); }
            if (kind == 4) {
                // Mastic, myrtle, rosemary; broom and rockrose in flower.
                c = mix(vec3f(0.050, 0.072, 0.025), vec3f(0.110, 0.125, 0.056), own);
                c = mix(c, vec3f(0.470, 0.370, 0.040), step(0.90, own) * 0.75);
                c = mix(c, vec3f(0.420, 0.230, 0.330), step(own, 0.06) * 0.60);
            }
            if (kind == 6) { c = mix(vec3f(0.190, 0.105, 0.330), vec3f(0.320, 0.205, 0.470), own); k = 0.05; }
            if (kind == 7) { c = mix(vec3f(0.500, 0.375, 0.155), vec3f(0.350, 0.290, 0.110), own); }
            if (b == PROVENCE) {
                // In the full light: Aleppo pines almost yellow, holm oaks grey-green.
                if (kind == 0) { c = mix(vec3f(0.088, 0.128, 0.034), vec3f(0.165, 0.195, 0.058), own); }
                if (kind == 2) { c = mix(vec3f(0.040, 0.066, 0.028), vec3f(0.066, 0.094, 0.036), own); }
                if (kind == 3) { c = mix(vec3f(0.070, 0.095, 0.036), vec3f(0.125, 0.145, 0.060), own); }
                if (kind == 4 && own > 0.06 && own < 0.90) { c = mix(vec3f(0.078, 0.108, 0.038), vec3f(0.165, 0.178, 0.085), own); }
            }
        }
        case GULLIED: { if (kind == 0) { c = juniper; } }
        case FLESHY: {
            k = 0.10;
            if (kind == 0) { c = mix(vec3f(0.070, 0.120, 0.050), vec3f(0.110, 0.160, 0.085), own); }
            if (kind == 1) { c = mix(vec3f(0.085, 0.140, 0.075), vec3f(0.150, 0.200, 0.140), own); }
            if (kind == 2) { c = mix(vec3f(0.095, 0.155, 0.062), vec3f(0.175, 0.200, 0.100), own); }
            if (kind == 3) { c = mix(mix(vec3f(0.150, 0.225, 0.195), vec3f(0.230, 0.290, 0.250), own), vec3f(0.400, 0.120, 0.085), step(0.72, own) * 0.8); }
            if (kind == 4) {
                c = mix(vec3f(0.120, 0.215, 0.095), vec3f(0.210, 0.290, 0.190), own);
                c = mix(c, vec3f(0.420, 0.090, 0.070), step(0.55, own));
                c = mix(c, vec3f(0.560, 0.115, 0.320), step(0.75, own));
                c = mix(c, vec3f(0.620, 0.400, 0.050), step(0.90, own));
                k = 0.30;
            }
            if (kind == 7) { c = mix(vec3f(0.120, 0.165, 0.075), vec3f(0.330, 0.120, 0.090), step(0.7, own)); }
        }
        case VIOLET: {
            if (kind == 1) { c = mix(vec3f(0.125, 0.052, 0.150), vec3f(0.215, 0.090, 0.165), own); }
            if (kind == 2) { c = mix(vec3f(0.150, 0.110, 0.200), vec3f(0.215, 0.180, 0.260), own); }
            if (kind == 3) { c = mix(vec3f(0.250, 0.230, 0.300), vec3f(0.330, 0.150, 0.330), own); }
            if (kind == 4) { c = mix(vec3f(0.185, 0.115, 0.215), vec3f(0.330, 0.290, 0.350), own); }
            if (kind == 6) { c = mix(vec3f(0.420, 0.320, 0.420), vec3f(0.290, 0.180, 0.330), own); }
        }
        case YOUNG: {
            if (kind == 0) { c = mix(vec3f(0.310, 0.250, 0.170), vec3f(0.210, 0.165, 0.120), own); k = 0.05; }
            if (kind == 1) { c = mix(vec3f(0.190, 0.140, 0.080), vec3f(0.125, 0.130, 0.052), own); }
            if (kind == 4 || kind == 6) { c = mix(vec3f(0.060, 0.092, 0.028), vec3f(0.140, 0.130, 0.042), own); }
            if (kind == 3) { c = mix(vec3f(0.480, 0.250, 0.060), vec3f(0.560, 0.450, 0.300), own); }
        }
        case FOSSIL: {
            if (kind <= 2 || kind == 7) {
                c = mix(vec3f(0.660, 0.470, 0.380), vec3f(0.540, 0.255, 0.205), own);
                c = mix(c, vec3f(0.680, 0.620, 0.540), step(0.66, own) * 0.85);
                c = mix(c, vec3f(0.400, 0.250, 0.300), step(own, 0.14) * 0.7);
                k = 0.10;
            }
        }
        default: {}
    }
    return mix(c, tone, k);
}

fn tropic_wood(b: i32, kind: i32, q: vec3f) -> vec3f {
    if (b == PROVENCE) {
        // Bark in plates, long ones on the pines, small squares on the oaks; deep cracks between.
        let long = select(0.55, 0.30, kind == 0);
        let q1 = vec3f(q.x, q.y * long, q.z) + 0.02 * noised(q * 3.0, 1024).yzw;
        let k = paving(q1, 0.125);
        let k2 = paving(q1 + 3.0, 0.03125);
        var c = mix(vec3f(0.190, 0.165, 0.135), vec3f(0.120, 0.100, 0.080), k.y);
        if (kind == 0) { c = mix(vec3f(0.330, 0.190, 0.120), vec3f(0.225, 0.150, 0.110), k.y); c = mix(c, vec3f(0.230, 0.205, 0.180), step(0.6, k.z) * 0.6); }
        if (kind == 1) { c = mix(vec3f(0.250, 0.230, 0.200), vec3f(0.150, 0.135, 0.115), k.y); }
        // Flaking, grained along the trunk, lichen on some.
        let n = noised(q * vec3f(9.0, 2.5, 9.0), 1024).x + 0.7 * noised(q * vec3f(31.0, 9.0, 31.0), 1024).x + 0.5 * noised(q * 80.0, 4096).x;
        c = mix(vec3f(dot(c, vec3f(0.33))), c, 0.75) * (0.88 + 0.24 * k2.y) * clamp(1.0 + 1.3 * n, 0.35, 1.8);
        c = mix(c, vec3f(0.250, 0.250, 0.200), smoothstep(0.18, 0.40, noised(q * 4.0 + 7.0, 1024).x) * 0.5);
        return c * mix(0.42, 1.0, smoothstep(0.0, 0.22, k.x + 0.16 * n));
    }
    if (medi(b)) {
        // Plates of red bark on the pines, grey twisted olive wood.
        if (kind == 0) {
            let n = noised(q * vec3f(2.4, 0.9, 2.4), 1024).x;
            return mix(vec3f(0.290, 0.145, 0.080), vec3f(0.120, 0.075, 0.052), smoothstep(0.02, 0.22, abs(n) * 1.6 - 0.05));
        }
        if (kind == 1) { return vec3f(0.215, 0.195, 0.165); }
        return vec3f(0.130, 0.105, 0.080);
    }
    if (b == GULLIED && (kind == 3 || kind == 7)) {
        // Agate where there was wood.
        let n = noised(q * 0.9, 1024).x;
        return mix(mix(vec3f(0.420, 0.130, 0.060), vec3f(0.560, 0.400, 0.220), smoothstep(-0.1, 0.2, n)), vec3f(0.230, 0.160, 0.170), smoothstep(0.20, 0.35, n));
    }
    if (b == FOGLAND && kind == 1) { return vec3f(0.420, 0.330, 0.200); }
    if ((b == FOGLAND || b == STRIPED) && kind == 3 || (b == MESAS || b == GULLIED) && kind == 1) { return vec3f(0.290, 0.250, 0.205); }
    if (b == VIOLET) { return vec3f(0.120, 0.080, 0.110); }
    return vec3f(0.150, 0.105, 0.070);
}

fn tropic_stone(b: i32, kind: i32, alb: vec3f, tint: f32, n: f32, q: vec3f, h: f32, up: f32) -> vec3f {
    var pale = mix(G.rock.rgb, alb, 0.4);
    var dark = pale * 0.6;
    var varnish = 0.45;
    switch (b) {
        case MESAS: { pale = vec3f(0.460, 0.185, 0.085); dark = vec3f(0.310, 0.100, 0.050); }
        case FOGLAND: { pale = vec3f(0.420, 0.350, 0.280); dark = vec3f(0.140, 0.115, 0.105); }
        case MIDSEA, PROVENCE: { pale = vec3f(0.600, 0.560, 0.480); dark = vec3f(0.400, 0.365, 0.300); varnish = 0.15; }
        case GULLIED: { pale = vec3f(0.540, 0.450, 0.360); dark = vec3f(0.380, 0.230, 0.180); varnish = 0.2; }
        case FLESHY: { pale = vec3f(0.430, 0.330, 0.265); dark = vec3f(0.290, 0.215, 0.175); }
        case STRIPED: { pale = vec3f(0.600, 0.420, 0.280); dark = vec3f(0.420, 0.150, 0.085); varnish = 0.2; }
        case VIOLET: { pale = vec3f(0.310, 0.195, 0.380); dark = vec3f(0.120, 0.070, 0.165); }
        case YOUNG: { pale = vec3f(0.120, 0.080, 0.066); dark = vec3f(0.042, 0.037, 0.037); varnish = 0.2; }
        case FOSSIL: { pale = vec3f(0.640, 0.500, 0.410); dark = vec3f(0.470, 0.270, 0.215); varnish = 0.12; }
        default: {}
    }
    var c = mix(pale, dark, tint);
    if (kind == 2 && (b == MESAS || b == GULLIED || b == STRIPED)) {
        // The beds go on from one pillar to the next.
        let y = h * 0.9 + 0.6 * noised(q * 0.3, 1024).x;
        c = mix(dark, pale, fract(sin(floor(y) * 12.9898) * 43758.547)) * (1.0 - 0.25 * (1.0 - smoothstep(0.0, 0.15, fract(y))));
        varnish = 0.1;
    }
    c *= 1.0 + 1.0 * n;
    if (medi(b)) { c = mix(c, vec3f(0.330, 0.300, 0.140), smoothstep(0.10, 0.35, n) * 0.4); }
    return mix(c, dark * 0.35, smoothstep(-0.05, 0.5, n + 0.35 * up) * varnish);
}

fn plant_glow(b: i32, kind: i32, part: f32, light: f32, tint: f32, q: vec3f) -> vec3f { return vec3f(0.0); }
