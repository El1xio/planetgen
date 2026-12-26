// Coasts of the Provençale (Preset::biota 46), appended to the passes that raise its relief, and to
// no others: merely sharing a shader with this code changed how the compiler rounds the relief of
// every other world, and erosion made that show. generate.rs, with_calanques, renames the usual
// terrain_height to raw_height.

// Where the coast is of bare rock, cut into cliffs and calanques: most of it, beaches between.
fn bold_coast(d: vec3f) -> f32 {
    return smoothstep(-0.34, -0.10, fbm(d * 44.0 + g.v[5].zxy, 5, 2.1, 0.55));
}

// A noise of this world's rock.
fn rock_noise(d: vec3f, f: f32, s: vec3f, oct: f32) -> f32 {
    return fbm_f(d * f + s, octaves_for(f, max_freq(), 2.1, oct), 2.1, 0.52);
}

// What the rock adds to the ground `e` above the sea: cliffs out of the water, shelves and combs
// of bare stone behind them, hills. Units of height (some 21 km).
fn cliff_rise(d: vec3f, e: f32, bold: f32, s: vec3f) -> f32 {
    let texel = 2.0 / g.v[0].w;
    // Shelves: walls where a noise passes a few levels.
    var shelf = 0.0;
    let n = rock_noise(d, 620.0, s.zxy, 4.0);
    let w = max(0.040, 3.2 * 620.0 * texel);
    for (var i = 0; i < 3; i++) {
        let at = -0.02 + 0.105 * f32(i);
        shelf += 0.17 * (0.40 * smoothstep(at - 3.0 * w, at, n) + 0.60 * smoothstep(at, at + w, n));
    }
    let hill = smoothstep(-0.10, 0.45, rock_noise(d, 900.0, s.yzx, 5.0));
    let back = (shelf + 0.75 * hill) * smoothstep(0.0010, 0.009, e);
    // The rim of the coast: high and low in turn. How steep it stands is not said here: the ground
    // patches are carved to what the rock can hold (carve.wgsl).
    let rough = 0.62 + 0.70 * rock_noise(d, 520.0, s.yzx, 4.0) + 0.30 * rock_noise(d, 3100.0, s, 2.0);
    let soft = smoothstep(-0.12, 0.25, rock_noise(d, 5200.0, s.xzy, 3.0));
    let edge = bold * smoothstep(0.00010, mix(0.0009, 0.0026, soft), e) * (1.0 - 0.60 * smoothstep(0.006, 0.030, e)) * max(rough, 0.12);
    // Off the bold coasts the ground comes up gently from the beach.
    // (From high up, slopes are drawn some ten times too steep: there the rock only shows.)
    let up = 0.0118 * mix(0.22, 1.0, smoothstep(9.0e-5, 1.5e-5, texel)) * clamp(max(back, edge), 0.0, 1.1);
    return broken_rock(d, up, bold * mix(1.0, 0.55, soft), s);
}

// Limestone does not come rounded: it breaks along its joints. `up`: height of the rock, units of
// height; the same, in blocks some forty metres wide, then fifteen, each moved a little on its own.
fn broken_rock(d: vec3f, up: f32, bold: f32, s: vec3f) -> f32 {
    if (seen(1.0 / 60000.0) <= 0.0 || up <= 0.0) { return up; }
    var m = up * 21000.0;
    // (Not down on the beach.)
    let rock = smoothstep(6.0, 30.0, m) * bold;
    var f = 170000.0;
    var size = 43.0;
    for (var i = 0; i < 2; i++) {
        let v = seen(0.55 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zxy;
        let c = cells_id(q + vec3f(snoise(q * 1.3), snoise(q * 1.3 + 5.0), snoise(q * 1.3 + 11.0)) * 0.16);
        m += rock * v * size * (c.y - 0.5) * 0.17;
        f *= 2.9;
        size /= 2.9;
    }
    return max(m, 0.4) / 21000.0;
}

// The valleys. `e0`: height above the sea. x: the same once they are cut, which says where the
// water is; y: what to put back in those that stay dry, or the land behind would be a maze of pits.
fn drowned_valleys(d: vec3f, e0: f32, bold: f32, s: vec3f) -> vec2f {
    var e = e0;
    var back = 0.0;
    var f = 105.0;
    var depth = 0.0210;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.12 / f) * mix(0.25, 1.0, bold);
        if (v <= 0.0) { break; }
        let q = d * f + s.yxz + f32(i) * 5.1;
        // Winding, and pinched here and there.
        let w = q + vec3f(snoise(q * 1.7), snoise(q * 1.7 + 4.4), snoise(q * 1.7 + 9.1)) * 0.22;
        let a = abs(snoise(w) + 0.30 * snoise(w * 2.3 + 3.0));
        let wide = 0.10 + 0.07 * snoise(q * 0.6 + 7.7);
        // Broken off here and there: valleys, not rings.
        let runs = smoothstep(-0.30, 0.05, snoise(q * 0.55 + 21.0));
        let cut = (1.0 - smoothstep(wide * 0.45, wide, a)) * v * runs;
        let drop = depth * cut;
        // Only near the sea: inland the same valleys stay shallow and dry.
        let near = 1.0 - smoothstep(depth, depth * 3.0, e);
        let floor_ = -min(0.22 * drop, 0.0016);
        e = select(min(e, floor_), max(e - drop * near, floor_), e > 0.0);
        back += 0.88 * drop * near * smoothstep(0.0, 0.30 * depth, e);
        f *= 4.4;
        depth *= 0.47;
    }
    return vec2f(e, back * smoothstep(0.0, 0.0010, e));
}

// Calanques: valleys cut in the rock down to the sea, then drowned. They run in from the coast,
// narrower and narrower, to a beach at the head; bays hold inlets, inlets hold creeks. Islets off
// the capes, deep water at the foot of the rock. `h`: the height as any world has it.
fn calanques(d: vec3f, h: f32) -> f32 {
    let level = g.v[3].x;
    if (level < -0.4 || abs(h - level) > 0.075) { return h; }
    let s = g.v[5].xyz;
    let bold = bold_coast(d);
    let cut = drowned_valleys(d, h - level, bold, s);
    var e = cut.x;
    if (e < 0.0) {
        // Islets and stacks, in strings off the capes.
        var k = 900.0;
        for (var i = 0; i < 3; i++) {
            let v = seen(0.25 / k) * bold;
            if (v <= 0.0) { break; }
            let n = fbm_f(d * k + s.xzy + f32(i) * 3.7, octaves_for(k, max_freq(), 2.1, 6.0), 2.1, 0.5);
            let rock = smoothstep(0.40, 0.455, n) * smoothstep(-0.0040, -0.0012, e) * v;
            e = mix(e, 0.0024 / (1.0 + f32(i)), rock);
            k *= 3.7;
        }
    }
    if (e > 0.0) { e += select(0.0, cut.y, cut.x > 0.0); }
    if (e > 0.0) { e += cliff_rise(d, e, bold, s) * (1.0 - smoothstep(0.045, 0.070, e)); }
    // The bottom falls away under the cliffs, gently off the beaches.
    if (e < 0.0) { e *= 1.0 + 1.6 * bold * smoothstep(0.0002, 0.0016, -e) * (1.0 - smoothstep(0.02, 0.06, -e)); }
    return level + e;
}

// Height of the ground. One kind of world has coasts of its own (Preset::biota).
fn terrain_height(dir: vec3f) -> f32 {
    let h = raw_height(dir);
    if (g.city[5].w < 45.5 || g.city[5].w > 46.5) { return h; }
    return calanques(dir, h);
}
