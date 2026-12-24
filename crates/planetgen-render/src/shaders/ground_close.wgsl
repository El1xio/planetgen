// The ground at arm's length, for the worlds one can come down to at eye height (`up_close`):
// what a rock, a beach, a path and the bottom of a creek are made of, down to the centimetre.
// Each size comes in as a pixel gets small enough to show it.

fn up_close() -> bool { return biota() == 46; }
// (Cliffs need a mesh twice as fine.)
fn grid_side() -> f32 { return select(GRID, 2.0 * GRID, up_close()); }
fn relief_steps() -> i32 { return select(13, 16, up_close()); }
fn wave_steps() -> i32 { return select(6, 10, up_close()); }

struct Skin { alb: vec3f, n: vec3f }

// Stones side by side, `size` metres across. x: how high on its stone (0 at the edge), yz: two
// numbers of the stone; w: 1 where there is a stone. `o`: from its middle, in sizes.
struct Stone { x: f32, id: vec2f, o: vec3f }
fn stones(p: vec3f, size: f32) -> Stone {
    let q = p / size;
    let c = floor(q);
    let n = i32(NOISE_PERIOD / size);
    var f1 = 9.0;
    var f2 = 9.0;
    var r = Stone(0.0, vec2f(0.0), vec3f(0.0));
    for (var k = 0; k < 27; k++) {
        let o = c + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash_u(vec3<i32>(o), n);
        let to = q - (o + 0.5 + h * 0.42);
        let l = length(to);
        if (l < f1) { f2 = f1; f1 = l; r.id = h.zx * 0.5 + 0.5; r.o = to; } else if (l < f2) { f2 = l; }
    }
    r.x = f2 - f1;
    return r;
}

fn to_frame(v: vec3f) -> vec3f { return vec3f(dot(v, G.t1.xyz), dot(v, G.up.xyz), dot(v, G.t2.xyz)); }

// Limestone: blocks split by joints, flutes cut by the rain, pits, lichens.
fn limestone(P: vec3f, h: f32, base: vec3f, up: f32, fp: f32) -> Skin {
    var a = base;
    var g = vec3f(0.0);
    var lam = 64.0;
    var sum = 0.0;
    // The great ribs and flutes run down the wall: seen as if it were less high.
    let tall = P - G.up.xyz * h * 0.68;
    for (var i = 0; i < 11; i++) {
        let k = smoothstep(1.5, 4.0, lam / fp);
        if (k <= 0.0) { break; }
        let w = noised(select(P, tall, lam > 3.0) / lam + f32(i) * 7.31, i32(NOISE_PERIOD / lam));
        sum += w.x * k * select(0.42, 0.34, lam > 3.0);
        g += w.yzw * k * select(0.62, 0.85 * (1.0 - 0.6 * abs(up)), lam > 3.0);
        lam *= 0.5;
    }
    a *= clamp(1.0 + 0.95 * sum, 0.35, 1.6);
    // Joints: two families across one another, opened here, closed there.
    var j = 0.0;
    var size = 4.0;
    for (var i = 0; i < 4; i++) {
        let k = smoothstep(1.5, 4.0, size * 0.10 / fp);
        if (k <= 0.0) { break; }
        let bent = P + wave_at(P + 13.0, size).yzw * size * 0.05 + wave_at(P + 29.0, size * 0.25).yzw * size * 0.012;
        let one = noised(bent * vec3f(1.0, 0.25, 0.5) / size + 5.0 * f32(i), i32(NOISE_PERIOD * 0.25 / size));
        let two = noised(bent * vec3f(0.25, 0.5, 1.0) / size + 9.0 * f32(i) + 40.0, i32(NOISE_PERIOD * 0.25 / size));
        let open = smoothstep(-0.10, 0.25, wave_at(P + 91.0, size).x);
        let thin = 0.012 + 0.020 * open;
        let c = max(1.0 - smoothstep(thin * 0.3, thin, abs(one.x)), (1.0 - smoothstep(thin * 0.3, thin, abs(two.x))) * 0.8) * open;
        j = max(j, c * k);
        // One side stands higher than the other.
        a *= 1.0 + 0.10 * sign(one.x) * k * open;
        size *= 0.25;
    }
    // Beds: ledges that go round the cliff.
    let y = h + 1.4 * wave_at(P, 64.0).x + 0.10 * wave_at(P, 4.0).x;
    let ledge = fract(y / 1.7 + 0.35 * wave_at(P + 17.0, 32.0).x);
    let shows = smoothstep(1.2, 4.0, 0.5 / fp) * (1.0 - abs(up));
    j = max(j, (1.0 - smoothstep(0.02, 0.07, ledge)) * shows * 0.8);
    a *= 1.0 + 0.18 * (ledge - 0.5) * shows;
    a *= 1.0 - 0.48 * j;
    // Ochre where water seeps, grey and orange lichens, black crusts on top.
    let seep = wave_at(P * vec3f(1.0) + 71.0, 16.0).x + 0.5 * wave_at(P + 7.0, 4.0).x * smoothstep(1.5, 4.0, 4.0 / fp);
    a = mix(a, a * vec3f(1.10, 0.80, 0.55), smoothstep(0.10, 0.40, seep) * 0.55);
    let k2 = smoothstep(1.5, 4.0, 0.25 / fp);
    if (k2 > 0.0) {
        let spot = wave_at(P + 3.0, 0.5).x + 0.6 * wave_at(P + 9.0, 0.125).x;
        a = mix(a, vec3f(0.330, 0.330, 0.290), smoothstep(0.22, 0.30, spot) * 0.55 * k2);
        let s2 = wave_at(P + 31.0, 0.25).x + 0.5 * wave_at(P + 5.0, 1.0).x;
        a = mix(a, vec3f(0.500, 0.260, 0.045), smoothstep(0.42, 0.50, s2) * 0.65 * k2 * max(up, 0.0));
        a = mix(a, vec3f(0.075, 0.075, 0.070), smoothstep(0.20, 0.42, -s2) * 0.35 * k2);
    }
    return Skin(a, g);
}

// Pebbles rolled by the sea, of three sizes; coarse sand between the smallest.
fn shingle(P: vec3f, base: vec3f, fp: f32) -> Skin {
    var a = base;
    var g = vec3f(0.0);
    var size = 0.5;
    for (var i = 0; i < 4; i++) {
        let k = smoothstep(1.5, 4.0, size * 0.6 / fp);
        if (k <= 0.0) { break; }
        let s = stones(P + 0.10 * wave_at(P, 4.0).yzw, size);
        let here = step(select(0.55, 0.18, i > 0), s.id.x) * k;
        let body = smoothstep(0.03, 0.14, s.x) * here;
        var tone = mix(vec3f(0.420, 0.395, 0.350), vec3f(0.690, 0.655, 0.590), s.id.y);
        tone = mix(tone, vec3f(0.340, 0.330, 0.325), step(0.84, fract(s.id.y * 9.0)) * 0.8);
        tone = mix(tone, vec3f(0.500, 0.310, 0.220), step(0.91, fract(s.id.x * 13.0)) * 0.7);
        a = mix(a * mix(1.0, 0.55, here * (1.0 - smoothstep(0.0, 0.08, s.x))), tone, body * 0.92);
        g = mix(g, -s.o * 1.5, body);
        size *= 0.4;
        size = select(select(0.0625, 0.03125, i > 1), 0.1875, i == 0);
        if (i == 0) { size = 0.25; }
        if (i == 1) { size = 0.125; }
        if (i == 2) { size = 0.03125; }
    }
    let k = smoothstep(1.5, 4.0, 0.03 / fp);
    a *= 1.0 + 0.6 * wave_at(P, 0.03125).x * k;
    return Skin(a, g);
}

// Red and grey earth: crumbs, small stones, needles and dead leaves.
fn earth(P: vec3f, base: vec3f, litter: f32, green: f32, fp: f32) -> Skin {
    var a = base;
    var g = vec3f(0.0);
    var lam = 2.0;
    for (var i = 0; i < 6; i++) {
        let k = smoothstep(1.5, 4.0, lam / fp);
        if (k <= 0.0) { break; }
        let w = noised(P / lam + f32(i) * 3.77, i32(NOISE_PERIOD / lam));
        a *= 1.0 + 0.42 * w.x * k;
        g += w.yzw * 0.32 * k;
        lam *= 0.5;
    }
    // Stones lying about.
    var size = 0.5;
    for (var i = 0; i < 3; i++) {
        let k = smoothstep(1.5, 4.0, size * 0.6 / fp);
        if (k <= 0.0) { break; }
        let s = stones(P + 5.0 * f32(i), size);
        let here = step(0.70 + 0.18 * litter, s.id.x) * smoothstep(0.10, 0.22, s.x) * k;
        a = mix(a, mix(vec3f(0.400, 0.370, 0.310), vec3f(0.600, 0.560, 0.480), s.id.y), here * 0.85);
        g = mix(g, -s.o * 1.7, here);
        size *= 0.25;
        size = max(size, 0.03125);
    }
    // Needles: thin strokes, every way.
    let k = smoothstep(1.2, 3.0, 0.03 / fp) * litter;
    if (k > 0.0) {
        for (var i = 0; i < 4; i++) {
            let c = f32(i) * 0.8;
            let u = G.t1.xyz * cos(c) + G.t2.xyz * sin(c);
            let along = G.t2.xyz * cos(c) - G.t1.xyz * sin(c);
            let q = P + 0.03 * wave_at(P, 0.25).yzw;
            let s = noised(vec3f(dot(q, u) * 90.0, dot(q, along) * 7.0, f32(i) * 11.0), 1048576).x;
            a = mix(a, mix(vec3f(0.300, 0.170, 0.080), vec3f(0.420, 0.290, 0.150), fract(f32(i) * 0.37 + 0.2)), smoothstep(0.16, 0.30, s) * 0.75 * k);
        }
    }
    // Thyme and dry moss close to the soil.
    let m = wave_at(P + 21.0, 0.5).x + 0.6 * wave_at(P + 2.0, 0.125).x * smoothstep(1.5, 4.0, 0.125 / fp);
    a = mix(a, vec3f(0.130, 0.140, 0.060) * (1.0 + 0.8 * m), smoothstep(0.12, 0.35, m) * green * 0.55 * smoothstep(1.5, 4.0, 0.5 / fp));
    return Skin(a, g);
}

// `n`: normal of the ground, in the frame; `hidden`: under a canopy seen from afar.
fn skin(b: i32, alb: vec3f, n: vec3f, p: vec3f, h: f32, cliff: f32, soil: Soil, hidden: f32, fp: f32) -> Skin {
    if (!up_close()) { return Skin(alb, n); }
    let show = (1.0 - hidden) * smoothstep(3.0, 1.0, fp);
    if (show <= 0.0) { return Skin(alb, n); }
    // The rock in three dimensions: nothing is drawn out down the walls.
    let P = p;
    // Shingle near the water, where it is not too steep.
    let shore = smoothstep(3.4, 1.8, h + 1.2 * wave_at(p, 32.0).x) * (1.0 - cliff) * smoothstep(0.55, 0.80, n.y);
    let slab = max(cliff, max(smoothstep(0.82, 0.62, n.y), smoothstep(0.05, 0.22, wave_at(p + 19.0, 128.0).x * 0.6 + 0.5 * wave_at(p + 7.0, 16.0).x + 0.5 * soil.make.w - 0.25 * soil.make.x)));
    let rocky = clamp(slab, 0.0, 1.0) * (1.0 - shore);
    var a = alb;
    var g = vec3f(0.0);
    if (rocky < 1.0 && shore < 1.0) {
        let e = earth(P, alb, smoothstep(0.15, 0.55, soil.make.x), smoothstep(0.2, 0.7, soil.make.y), fp);
        a = e.alb;
        g = e.n;
    }
    if (rocky > 0.0) {
        // Its own colour, white or red, brought together from what is around.
        let warm = smoothstep(2.2, 3.4, alb.r / max(alb.b, 1e-3));
        let bone = mix(mix(alb, vec3f(0.455, 0.425, 0.365), 0.62), mix(alb, vec3f(0.400, 0.150, 0.075), 0.5), warm);
        let r = limestone(P, h, bone, n.y, fp);
        a = mix(a, r.alb, rocky);
        g = mix(g, r.n, rocky);
    }
    if (shore > 0.0) {
        let s = shingle(P, mix(alb, vec3f(0.560, 0.510, 0.430), 0.5), fp);
        a = mix(a, s.alb, shore);
        g = mix(g, s.n, shore);
        // Wet by the last wave: dark and glossy.
        a *= mix(1.0, 0.52, smoothstep(0.55, 0.15, h));
    }
    let gl = to_frame(g);
    let bump = normalize(n - (gl - n * dot(gl, n)) * 0.55);
    return Skin(mix(alb, a, show), normalize(mix(n, bump, show)));
}

// Through clear water: the bottom, with the net of light the waves cast on it, bluer and dimmer
// with the depth. `v`: towards the eye.
fn sea_bottom(b: i32, body: vec3f, p: vec3f, depth: f32, v: vec3f, fp: f32) -> vec3f {
    if (!up_close()) { return body; }
    let show = smoothstep(4.0, 1.5, fp);
    if (show <= 0.0 || depth > 22.0) { return body; }
    // Bent at the surface: where the line of sight meets the bottom.
    let r = refract(-v, vec3f(0.0, 1.0, 0.0), 0.75);
    let away = r.xz / max(-r.y, 0.2) * depth;
    let P = p + G.t1.xyz * away.x + G.t2.xyz * away.y - G.up.xyz * depth;
    let sand = smoothstep(-0.10, 0.18, wave_at(P + 5.0, 32.0).x + 0.4 * wave_at(P, 8.0).x);
    let s = shingle(P, vec3f(0.520, 0.480, 0.400), fp * 1.3);
    let rib = ripples(P, 1.0).x * smoothstep(1.5, 4.0, 1.0 / fp);
    var a = mix(s.alb * (0.75 + 0.35 * clamp(1.0 - dot(s.n, s.n) * 0.3, 0.0, 1.0)), vec3f(0.560, 0.520, 0.430) * (1.0 + 0.5 * rib), sand);
    // Weeds and rocks.
    let weed = smoothstep(0.14, 0.30, wave_at(P + 77.0, 16.0).x + 0.5 * wave_at(P + 3.0, 2.0).x * smoothstep(1.5, 4.0, 2.0 / fp)) * smoothstep(0.6, 2.5, depth) * smoothstep(-0.05, 0.22, wave_at(P + 41.0, 256.0).x + 0.4 * wave_at(P + 11.0, 64.0).x);
    a = mix(a, vec3f(0.060, 0.070, 0.028) * (1.0 + 1.2 * wave_at(P, 0.5).x * smoothstep(1.5, 4.0, 0.5 / fp)), weed * 0.85);
    let t = u.cam.w;
    let q = P + G.t1.xyz * t * 0.35 + 0.8 * wave_at(P + t * 0.2, 4.0).yzw;
    let k = smoothstep(1.5, 4.0, 1.0 / fp);
    let net = pow(1.0 - min(abs(wave_at(q, 2.0).x) * 2.6, 1.0), 5.0) + 0.6 * pow(1.0 - min(abs(wave_at(q * 1.0 + 9.0 - G.t2.xyz * t * 0.5, 1.0).x) * 2.6, 1.0), 5.0);
    a *= 0.88 + 0.65 * net * k * exp(-depth * 0.22) * smoothstep(0.05, 0.6, depth);
    let path = depth * (1.0 + 1.0 / max(-r.y, 0.3));
    let through = exp(-path * vec3f(0.210, 0.042, 0.034));
    let open = vec3f(0.0120, 0.1150, 0.1550);
    let c = a * through * 0.80 + open * (1.0 - exp(-path * vec3f(0.10, 0.075, 0.070)));
    return mix(body, mix(c, body, smoothstep(8.0, 22.0, depth)), show);
}
