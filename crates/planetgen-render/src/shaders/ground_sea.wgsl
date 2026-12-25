// The sea of every world with life: its waves, what it mirrors, what it lets through. The colour
// is the world's own (materials_ground, ocean_water, tropic_water); the rest is water.

// On the lattice of the noise single precision stops at a few millimetres: what is smaller than a
// metre is laid on one that comes back every 64 m instead. Where the point is on it, and which
// way is up there (a lone stone has its own frame).
var<private> fine_at: vec3f;
var<private> rock_up: vec3f;
const FINE_PERIOD: f32 = 64.0;
fn lay_fine(p: vec3f) {
    fine_at = G.base.xyz - floor(G.base.xyz / FINE_PERIOD) * FINE_PERIOD + to_fixed(p);
    rock_up = G.up.xyz;
}
fn lay_stone(model: vec3f) { fine_at = model; rock_up = vec3f(0.0, 1.0, 0.0); }
fn fine_wave(off: f32, lam: f32) -> vec4f { return noised((fine_at + off) / lam, i32(FINE_PERIOD / lam)); }
fn period(size: f32) -> f32 { return select(NOISE_PERIOD, FINE_PERIOD, size <= 0.5); }

// The swell: long-crested waves spread round the wind, sharp at the top, and the ripples they
// carry. xy: slope along x and z of the frame; z: the slope left out, too small for a pixel.
fn swell(p: vec3f, fp: f32, calm: f32) -> vec3f {
    let t = u.cam.w;
    var g = vec2f(0.0);
    var lost = 0.0;
    // Gusts darken the water in patches.
    // (Further away only the wide ones, and fainter: the eye runs them together.)
    let gusts = smoothstep(-0.45, 0.45, 0.7 * wave_at(p + G.t1.xyz * t * 1.5, 2048.0).x + 0.7 * wave_at(p + G.t1.xyz * t * 1.5, 512.0).x * smoothstep(12.0, 3.0, fp) + 0.6 * wave_at(p + G.t2.xyz * t, 128.0).x * smoothstep(6.0, 1.5, fp));
    let gust = mix(0.70 + 0.44 * gusts, 0.55 + 0.75 * gusts, smoothstep(8.0, 1.0, fp));
    // A few trains of long waves, each strong here and lost there.
    let wide = FINE_PERIOD * 4.0;
    let q = p - floor(p / wide) * wide;
    var lam = 41.0;
    for (var i = 0; i < 4; i++) {
        let side = f32(i) * 2.399963;
        let a = 0.7 + 0.55 * sin(side * 1.7 + 1.0);
        let dir = vec2f(cos(a), sin(a));
        let k3 = round((G.t1.xyz * dir.x + G.t2.xyz * dir.y) * wide / lam) / wide;
        let k = 6.28318 / lam;
        let own = wave_at(p + 77.0 * f32(i + 1), 256.0).x;
        let f = 6.28318 * fract(dot(k3, q)) - sqrt(9.81 * k) * t + side + 2.4 * wave_at(p + 31.0 * f32(i + 1), 128.0).x;
        let steep = 0.050 * calm * gust * smoothstep(-0.35, 0.30, own);
        let show = smoothstep(3.0, 9.0, lam / fp);
        g += dir * steep * show * cos(f) * exp(sin(f) - 0.6);
        lost += (1.0 - show * show) * steep * steep * 0.6;
        lam *= 0.71;
    }
    // Then the chop, crossed and never twice the same.
    var chop = 16.0;
    for (var i = 0; i < 4; i++) {
        let show = smoothstep(2.5, 7.0, chop / fp);
        let s = 0.085 * gust * calm;
        if (show > 0.0) {
            let way = G.t1.xyz * (0.8 - 0.5 * f32(i & 1)) + G.t2.xyz * 0.6 * (1.0 - 2.0 * f32(i & 1));
            let w = noised((p + fract(way * t * sqrt(chop) * 0.9 / NOISE_PERIOD) * NOISE_PERIOD) / chop + f32(i) * 5.3, i32(NOISE_PERIOD / chop)).yzw;
            g += vec2f(dot(w, G.t1.xyz), dot(w, G.t2.xyz)) * s * show;
        }
        lost += (1.0 - show * show) * s * s * 0.5;
        chop *= 0.5;
    }
    var size = 1.0;
    for (var i = 0; i < 4; i++) {
        let show = smoothstep(2.0, 5.0, size / fp);
        let s = 0.105 * gust * mix(0.55, 1.0, calm);
        if (show > 0.0) {
            let w = noised((fine_at + (G.t1.xyz * (0.55 - 0.2 * f32(i & 1)) + G.t2.xyz * 0.35 * (1.0 - 2.0 * f32(i & 1))) * t * sqrt(size)) / size, i32(FINE_PERIOD / size)).yzw;
            g += vec2f(dot(w, G.t1.xyz), dot(w, G.t2.xyz)) * s * show;
        }
        lost += (1.0 - show * show) * s * s * 0.5;
        size *= 0.5;
    }
    return vec3f(g, lost);
}

// How rough the water is there: storms, and swamps where nothing moves.
fn sea_state(b: i32) -> f32 {
    switch (b) {
        case STORMS_: { return 1.55; }
        case MARSH, SILT, MANGROVE_, LILIES_, MISTS: { return 0.45; }
        default: { return 1.0; }
    }
}
const STORMS_: i32 = 31;
const MANGROVE_: i32 = 24;
const LILIES_: i32 = 29;

// Seen through `depth` metres of water of the colour `body`: the bottom near the shore, then the
// water alone, deeper and deeper. What a water does not send back it swallows.
fn through_water(p: vec3f, body: vec3f, depth: f32, v: vec3f, bend: vec2f, fp: f32) -> vec3f {
    let top = max(max(body.r, body.g), max(body.b, 1e-3));
    let hue = body / top;
    let r = refract(-v, normalize(vec3f(-bend.x, 1.0, -bend.y)), 0.75);
    let away = r.xz / max(-r.y, 0.25) * min(depth, 30.0);
    let P = p + G.t1.xyz * away.x + G.t2.xyz * away.y;
    let s256 = wave_at(P + 41.0, 256.0).x;
    let s64 = wave_at(P + 11.0, 64.0).x * smoothstep(1.5, 4.0, 64.0 / fp);
    let s16 = wave_at(P + 77.0, 16.0).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let s4 = wave_at(P + 3.0, 4.0).x * smoothstep(1.5, 4.0, 4.0 / fp);
    var a = G.beach.rgb * (1.0 + 0.22 * s64 + 0.18 * s16 + 0.12 * s4);
    // Banks of weed and rock.
    let bank = smoothstep(0.04, 0.20, s256 + 0.55 * s64 + 0.40 * s16 + 0.25 * s4) * smoothstep(1.0, 4.0, depth);
    a = mix(a, G.rock.rgb * 0.30 * (1.0 + 0.9 * s4), bank * 0.85);
    // The net of light the waves cast on it.
    let show = smoothstep(1.2, 0.4, fp) * smoothstep(14.0, 6.0, depth);
    if (show > 0.0) {
        let t = u.cam.w;
        let q = P + G.t1.xyz * t * 0.4 + 1.2 * wave_at(P + t * 0.25, 8.0).yzw;
        let n1 = pow(1.0 - min(abs(wave_at(q, 4.0).x) * 2.6, 1.0), 5.0);
        let n2 = pow(1.0 - min(abs(wave_at(q + 9.0 - G.t2.xyz * t * 0.5, 2.0).x) * 2.6, 1.0), 5.0);
        a *= 1.0 + show * (0.8 * (n1 + 0.6 * n2) - 0.18) * exp(-depth * 0.15);
    }
    let path = depth * (1.0 + 1.0 / max(-r.y, 0.3));
    let left = exp(-path * (0.030 + 0.170 * (1.0 - hue)));
    // Ink over the deeps, and richer than paint.
    let own = max(mix(vec3f(dot(body, vec3f(0.30, 0.45, 0.25))), body, 1.08), vec3f(0.0)) * mix(1.0, 0.68, smoothstep(6.0, 90.0, depth));
    return a * left * 0.75 + own * (1.0 - left * left);
}

// Foam: the wave dying on the shore, breakers over the shallows, a white crest offshore.
// `rough`: sea_state.
fn sea_foam(p: vec3f, depth: f32, fp: f32, rough: f32) -> f32 {
    let t = u.cam.w;
    let beat = t * 0.55 + wave_at(p, 64.0).x * 6.0;
    let n16 = wave_at(p + 5.0, 16.0).x;
    let n4 = wave_at(p + t * 0.10, 4.0).x * smoothstep(1.5, 4.0, 4.0 / fp);
    let n1 = wave_at(p + 3.0 + t * 0.06, 1.0).x * smoothstep(1.5, 4.0, 1.0 / fp);
    let web = clamp(0.55 + 1.3 * n4 + 1.1 * n1, 0.0, 1.0);
    var f = smoothstep(0.75, 0.05, depth + 0.18 * sin(beat) + 0.8 * n16) * web;
    // Lines of surf, each following the bottom, broken along their length.
    let line = fract(depth * 0.55 + t * 0.07 + 0.5 * wave_at(p, 32.0).x);
    f += smoothstep(0.80, 0.97, line) * smoothstep(1.0, 0.985, line) * smoothstep(4.5, 1.5, depth) * smoothstep(-0.10, 0.20, wave_at(p + 9.0, 64.0).x + 0.4 * n16) * web * 0.8;
    // White horses, small and torn.
    let crest = wave_at(p + G.t1.xyz * t * 2.2, 32.0).x * 0.45 + wave_at(p + G.t1.xyz * t * 2.6, 8.0).x * 0.55 + 0.45 * n1 * n1 + 0.25 * n4;
    f += smoothstep(0.40, 0.52, crest * rough) * smoothstep(12.0, 40.0, depth) * smoothstep(3.0, 0.8, fp) * smoothstep(1.05, 1.45, rough) * 0.65;
    return clamp(f, 0.0, 0.9) * smoothstep(14.0, 3.0, fp);
}

// The sun on the water, for a slope already counted (n) and what is left out of it.
fn sun_path(n: vec3f, v: vec3f, left_out: f32) -> f32 {
    let hv = normalize(v + G.sun.xyz);
    let a2 = clamp(0.0009 + 0.9 * left_out, 0.0009, 0.05);
    let ndh = max(dot(n, hv), 0.0);
    let dd = ndh * ndh * (a2 - 1.0) + 1.0;
    return min(a2 / (PI * dd * dd), 220.0) * (0.02 + 0.98 * pow(1.0 - max(dot(v, hv), 0.0), 5.0)) * max(dot(n, G.sun.xyz), 0.0) * 0.085 / max(dot(n, v), 0.3);
}

// The sky as the sea shows it: pale at the horizon, deeper above, of the colour of that air.
fn sea_sky(r: vec3f, l: Light) -> vec3f {
    let z = clamp(r.y, 0.0, 1.0);
    let e = l.sun + l.sky;
    let sun = pow(max(dot(r, G.sun.xyz), 0.0), 8.0);
    var low = vec3f(0.66, 0.74, 0.84);
    var high = vec3f(0.20, 0.36, 0.66);
    if (!up_close()) {
        low = mix(vec3f(0.78), sky_tint(), 0.42);
        high = sky_tint() * mix(vec3f(0.42), sky_tint(), 0.5) + 0.05;
    }
    return e * (mix(low, high, pow(z, 0.42)) * 0.150 + vec3f(1.0, 0.9, 0.75) * 0.10 * sun) * u.atm2.y;
}

// What calm water shows: the cliffs across the creek, where the ray meets them, or the sky.
fn mirrored(p: vec3f, r: vec3f, L: Light, sky: vec3f) -> vec3f {
    let d = normalize(vec3f(r.x, max(r.y, 0.03), r.z));
    var t = 4.0;
    for (var i = 0; i < 15; i++) {
        var c = locate(p + d * t);
        var ground = macro_height(c.xy);
        if (ground > c.z && ground > 0.4) {
            // Where exactly, or the steps of the march would show as bands.
            var a = t / 1.42;
            var b = t;
            for (var j = 0; j < 4; j++) {
                let m = 0.5 * (a + b);
                let k = locate(p + d * m);
                let g = macro_height(k.xy);
                if (g > k.z) { b = m; c = k; ground = g; } else { a = m; }
            }
            // Rock or scrub, lit or not, roughly.
            let soil = soil_at(c.xy, max(t * 0.05, 4.0));
            let e = max(t * 0.06, 3.0);
            let g = vec2f(macro_height(c.xy + vec2f(e, 0.0)) - ground, macro_height(c.xy + vec2f(0.0, e)) - ground) / e;
            let n = slope_normal(c.xy, g);
            let steep = smoothstep(0.7, 1.3, length(g));
            return mix(soil.albedo, select(G.rock.rgb, soil.albedo, up_close()), steep) * (L.sun / PI * max(dot(n, G.sun.xyz), 0.0) * 0.8 + around(n, L));
        }
        if (c.z > 420.0) { break; }
        t *= 1.42;
    }
    return sky;
}
