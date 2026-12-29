// The sea of every world with life: its waves, what it mirrors, what it lets through. The colour
// is the world's own (materials_ground, ocean_water, tropic_water); the rest is water.

// On the lattice of the noise single precision stops at a few millimetres: what is smaller than a
// metre is laid on one that comes back every 64 m instead. Where the point is on it, and which
// way is up there (a lone stone has its own frame).
var<private> fine_at: vec3f;
var<private> rock_up: vec3f;
// The same point on the tangent plane, and the white caps there (swell).
var<private> sea_at: vec2f;
var<private> white_caps: f32;
const FINE_PERIOD: f32 = 64.0;
fn lay_fine(p: vec3f) {
    fine_at = G.base.xyz - floor(G.base.xyz / FINE_PERIOD) * FINE_PERIOD + to_fixed(p);
    rock_up = G.up.xyz;
    sea_at = p.xz;
}
fn lay_stone(model: vec3f) { fine_at = model; rock_up = vec3f(0.0, 1.0, 0.0); }
fn fine_wave(off: f32, lam: f32) -> vec4f { return noised((fine_at + off) / lam, i32(FINE_PERIOD / lam)); }
fn period(size: f32) -> f32 { return select(NOISE_PERIOD, FINE_PERIOD, size <= 0.5); }

// The waves, and the ripples they carry. xy: slope along x and z of the frame; z: the slope left out, too small for a pixel.
fn swell(p: vec3f, fp: f32, calm: f32) -> vec3f {
    let t = u.cam.w;
    var g = vec2f(0.0);
    var lost = 0.0;
    // Gusts darken the water in patches.
    // (Further away only the wide ones, and fainter: the eye runs them together.)
    let gusts = smoothstep(-0.45, 0.45, 0.7 * wave_at(p + G.t1.xyz * t * 1.5, 2048.0).x + 0.7 * wave_at(p + G.t1.xyz * t * 1.5, 512.0).x * smoothstep(12.0, 3.0, fp) + 0.6 * wave_at(p + G.t2.xyz * t, 128.0).x * smoothstep(6.0, 1.5, fp));
    let gust = mix(0.70 + 0.44 * gusts, 0.55 + 0.75 * gusts, smoothstep(8.0, 1.0, fp));
    // The waves of the wind, from their spectrum (waves.rs). What a pixel covers, along the view
    // and across: the tiles are read at that size, and tell how steep what they leave out is.
    let rel = vec3f(sea_at.x, 0.0, sea_at.y) - G.eye.xyz;
    let across = length(rel) * u.screen.z;
    let ahead = rel.xz / max(length(rel.xz), 1e-3);
    let gx = ahead * across / clamp(abs(rel.y) / length(rel), 0.01, 1.0);
    let gy = vec2f(-ahead.y, ahead.x) * across;
    white_caps = 0.0;
    for (var i = 0; i < 3; i++) {
        let w = G.waves[i];
        let tile = mat2x2f(w.x, -w.y, w.y, w.x);
        let s = textureSampleGrad(g_waves, tiled, tile * sea_at + w.zw, i, tile * gx, tile * gy);
        // Stronger here, lost there: the long waves come in groups.
        var k = gust * calm;
        if (i == 0) { k *= 0.75 + 0.5 * smoothstep(-0.35, 0.35, wave_at(p + 77.0, 1024.0).x); }
        let e1 = normalize(w.xy);
        g += (e1 * s.x + vec2f(-e1.y, e1.x) * s.y) * k;
        lost += max(s.z - dot(s.xy, s.xy), 0.0) * k * k;
        // (Only the long waves break; the chop on their back tears the foam, lee side first.)
        if (i == 0) { white_caps = s.w * min(k, 1.2); }
        if (i == 1) { white_caps *= clamp(0.75 - 5.0 * dot(g, e1), 0.0, 1.3); }
    }
    // Then ripples, too small for them.
    var size = 0.25;
    for (var i = 0; i < 2; i++) {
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

// How rough the water is there: storms (whose waves are longer too: waves.rs), and swamps where
// nothing moves.
fn sea_state(b: i32) -> f32 {
    switch (b) {
        case STORMS_: { return 1.25; }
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
    let own = max(mix(vec3f(dot(body, vec3f(0.30, 0.45, 0.25))), body, select(0.76, 1.08, urban())), vec3f(0.0)) * mix(select(0.72, 1.0, urban()), select(0.55, 0.68, urban()), smoothstep(6.0, 90.0, depth));
    return a * left * 0.75 + own * (1.0 - left * left);
}

// The white caps, lace rather than paint: full where the crest breaks, threads behind it.
fn torn(p: vec3f, fp: f32) -> f32 {
    if (white_caps < 0.01) { return 0.0; }
    let t = u.cam.w;
    let a = 1.0 - min(abs(wave_at(p + t * 0.10, 4.0).x) * 2.6, 1.0);
    let b = 1.0 - min(abs(wave_at(p + 3.0 - t * 0.06, 1.0).x) * 2.6, 1.0);
    let c = 1.0 - min(abs(fine_wave(t * 0.05, 0.25).x) * 2.6, 1.0);
    let web = mix(0.55, 0.45 * a + 0.35 * mix(0.55, b, smoothstep(0.5, 0.2, fp)) + 0.20 * mix(0.55, c, smoothstep(0.12, 0.05, fp)), smoothstep(2.0, 0.7, fp));
    return smoothstep(1.0 - web, 1.45 - web, white_caps + 0.22) * smoothstep(0.01, 0.15, white_caps);
}

// Foam: the wave dying on the shore, breakers over the shallows, a white crest offshore.
fn sea_foam(p: vec3f, depth: f32, fp: f32) -> f32 {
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
    // White horses, where a crest breaks (swell), torn.
    f += torn(p, fp) * smoothstep(5.0, 25.0, depth) * 0.72;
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
// (Where from, planet-fixed, metres.)
var<private> sky_from: vec3f;
fn sea_sky(r: vec3f, l: Light) -> vec3f {
    let z = clamp(r.y, 0.0, 1.0);
    // (The light of the whole dome, whiter than a low sun; without what `light_at` gives the open.)
    let all = l.sun + l.sky;
    let e = mix(all, vec3f(dot(all, vec3f(0.30, 0.45, 0.25))), select(0.72, 0.0, urban())) * select(0.86, 1.0, urban());
    let sun = pow(max(dot(r, G.sun.xyz), 0.0), 8.0);
    var low = vec3f(0.66, 0.74, 0.84);
    var high = vec3f(0.20, 0.36, 0.66);
    if (!up_close()) {
        // (As pale as the air of low_composite.wgsl where that sky is not blue.)
        let own = sky_tint();
        let blue = smoothstep(0.1, 0.6, (own.b - own.r) / max(own.b, 1e-3));
        let hue = select(mix(vec3f(dot(own, vec3f(0.3, 0.4, 0.3))), own, mix(0.22, 1.0, blue)), own, urban());
        low = mix(vec3f(0.78), hue, 0.42) * select(0.74, 1.0, urban());
        high = hue * mix(vec3f(0.42), hue, 0.5) + 0.05;
        if (!urban()) { high = mix(high, vec3f(0.19, 0.33, 0.54), 0.65 * blue); }
    }
    var c = mix(low, high, pow(z, 0.42)) * 0.150;
    if (u.cloud.y > 0.0 && closeness() > 0.6 && dot(sky_from, sky_from) > 1.0) {
        // The clouds lie in it too.
        let at = sky_from + to_fixed(r) * (cloud_low() + 500.0) / max(z, 0.10);
        let d = cloud_body(at, 0.25, low_cover(normalize(at)));
        c = mix(c, vec3f(0.235, 0.232, 0.225), d * 0.75 * smoothstep(0.03, 0.15, z));
    }
    return e * (c + vec3f(1.0, 0.9, 0.75) * 0.10 * sun) * u.atm2.y;
}

// What calm water shows: the cliffs across the creek, where the ray meets them, or the sky.
fn mirrored(p: vec3f, r: vec3f, L: Light, sky: vec3f) -> vec3f {
    let d = normalize(vec3f(r.x, max(r.y, 0.03), r.z));
    var t = 4.0;
    // (A pond may lie under the broad relief the ray is marched over: that far under it nothing
    // stands in the way, or half a lake would mirror its own bed.)
    let own = locate(p);
    let woody = !up_close() && !urban();
    var trees = vec3f(0.0);
    var gone = 0.0;
    let sunk_ = select(max(macro_height(own.xy) - own.z, 0.0) * 1.3, 0.0, urban());
    for (var i = 0; i < 15; i++) {
        var c = locate(p + d * t);
        var ground = macro_height(c.xy) - sunk_;
        if (ground > c.z && ground > 0.4) {
            // Where exactly, or the steps of the march would show as bands.
            var a = t / 1.42;
            var b = t;
            for (var j = 0; j < 4; j++) {
                let m = 0.5 * (a + b);
                let k = locate(p + d * m);
                let g = macro_height(k.xy) - sunk_;
                if (g > k.z) { b = m; c = k; ground = g; } else { a = m; }
            }
            // Rock or scrub, lit or not, roughly.
            let soil = soil_at(c.xy, max(t * 0.05, 4.0));
            let e = max(t * 0.06, 3.0);
            let g = vec2f(macro_height(c.xy + vec2f(e, 0.0)) - sunk_ - ground, macro_height(c.xy + vec2f(0.0, e)) - sunk_ - ground) / e;
            let n = slope_normal(c.xy, g);
            let steep = smoothstep(0.7, 1.3, length(g));
            return trees + (1.0 - gone) * mix(soil.albedo, select(G.rock.rgb, soil.albedo, up_close()), steep) * (L.sun / PI * max(dot(n, G.sun.xyz), 0.0) * 0.8 + around(n, L));
        }
        // The woods on the bank, which the relief does not have: where a ray passes among the crowns,
        // it ends in them, more surely the lower it is.
        let over = c.z - max(ground, own.z);
        if (woody && gone < 0.97 && t > 7.0 && over < 18.0) {
            let soil = soil_at(c.xy, max(t * 0.05, 8.0));
            let crowns = 12.0 + 5.0 * wave_at(lattice(c.xy), 16.0).x + 3.0 * wave_at(lattice(c.xy) + 5.0, 8.0).x;
            let k = (1.0 - gone) * smoothstep(0.12, 0.45, soil.make.x) * smoothstep(0.35, 0.15, soil.mat.x) * smoothstep(crowns, crowns - 3.5, over);
            // (Their colour from further in: the fields mix that of the edge with the water's.)
            let leaf = soil_at(c.xy + normalize(d.xz + vec2f(1e-5)) * 30.0, 8.0).albedo;
            trees += k * leaf * mix(0.35, 0.80, smoothstep(0.0, 12.0, over)) * (L.sun / PI * (0.20 + 0.45 * max(dot(-d, G.sun.xyz), 0.0)) * max(G.sun.y + 0.1, 0.0) + around(-d, L) * 0.6);
            gone += k;
        }
        if (c.z > 420.0) { break; }
        t *= 1.42;
    }
    return trees + sky * (1.0 - gone);
}
