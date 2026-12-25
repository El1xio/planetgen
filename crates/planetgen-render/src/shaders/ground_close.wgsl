// The ground at arm's length, for the worlds one can come down to at eye height (`up_close`):
// what a rock, a beach, a path and the bottom of a creek are made of, down to the centimetre.
// Each size comes in as a pixel gets small enough to show it.

fn up_close() -> bool { return biota() == 46; }
// (Cliffs need a mesh twice as fine: FINE_GRID.)
fn grid_side() -> f32 { return select(GRID, 2.0 * GRID, up_close()); }
// (The sea is flat: a few wide squares.)
fn sheet_side(sheet: u32) -> f32 { return select(grid_side(), 64.0, sheet >= 32u && up_close()); }
fn relief_steps() -> i32 { return select(13, 16, up_close()); }
fn wave_steps() -> i32 { return select(6, 10, up_close()); }

// The mesh bridges a wall from one row of points to the next, wherever they happen to fall: what
// the fields say at `q` is then the plateau half-way down, or the foot half-way up, and the wall
// shows a comb of teeth. The point of the fields which is really at the height `z` of the mesh,
// at most `reach` metres away. `face`: normal of the triangle.
fn on_the_wall(q: vec2f, z: f32, face: vec3f, reach: f32, fp: f32) -> vec2f {
    if (!up_close()) { return q; }
    let n = face * sign(face.y);
    let flat_ = length(n.xz);
    if (flat_ < 0.62 * max(n.y, 1e-4) || reach < 0.15) { return q; }
    let h0 = max(z, 0.0);
    let off = macro_height(q) - h0;
    if (abs(off) < 1.0 + fp) { return q; }
    // Down from the plateau, or up from the foot.
    let way = n.xz / flat_ * sign(off) * reach;
    var a = 0.0;
    var fa = off;
    var b = 1.0;
    var fb = macro_height(q + way) - h0;
    if (fa * fb > 0.0) { return q; }
    for (var i = 0; i < 4; i++) {
        let m = 0.5 * (a + b);
        let f = macro_height(q + way * m) - h0;
        if (f * fa > 0.0) { a = m; fa = f; } else { b = m; fb = f; }
    }
    return q + way * mix(a, b, fa / (fa - fb));
}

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

struct Skin { alb: vec3f, n: vec3f }

// Stones side by side, `size` metres across. x: how high on its stone (0 at the edge), yz: two
// numbers of the stone; w: 1 where there is a stone. `o`: from its middle, in sizes.
struct Stone { x: f32, id: vec2f, o: vec3f }
fn stones(p: vec3f, size: f32) -> Stone {
    let q = p / size;
    let c = floor(q);
    let n = i32(period(size) / size);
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

// The same among the eight nearest only: three times lighter, for what is drawn over whole cliffs.
fn blocks_at(p: vec3f, size: f32) -> Stone {
    let q = p / size;
    let c = floor(q - 0.5);
    let n = i32(period(size) / size);
    var f1 = 9.0;
    var f2 = 9.0;
    var r = Stone(0.0, vec2f(0.0), vec3f(0.0));
    for (var k = 0; k < 8; k++) {
        let o = c + vec3f(f32(k & 1), f32((k >> 1u) & 1), f32(k >> 2u));
        let h = hash_u(vec3<i32>(o), n);
        let to = q - (o + 0.5 + h * 0.28);
        let l = length(to);
        if (l < f1) { f2 = f1; f1 = l; r.id = h.zx * 0.5 + 0.5; r.o = to; } else if (l < f2) { f2 = l; }
    }
    r.x = f2 - f1;
    return r;
}

fn to_frame(v: vec3f) -> vec3f { return vec3f(dot(v, G.t1.xyz), dot(v, G.up.xyz), dot(v, G.t2.xyz)); }

// Where the rock is bare: on the slopes, and in patches over the flats.
fn bare_rock(p: vec3f, make: vec4f, steep: f32) -> f32 {
    let flats = wave_at(p + 19.0, 128.0).x * 0.6 + 0.5 * wave_at(p + 7.0, 16.0).x + 0.5 * make.w - 0.25 * make.x;
    return clamp(max(smoothstep(0.50, 0.95, steep), smoothstep(0.05, 0.22, flats)), 0.0, 1.0);
}

// Blocks a few metres wide and less, each tilted its own way: what the patches cannot hold.
// x: metres, yzw: slope.
fn rock_blocks(p: vec3f, make: vec4f, steep: f32, fp: f32) -> vec4f {
    var o = vec4f(0.0);
    if (fp > 6.0) { return o; }
    let rock = bare_rock(p, make, steep);
    if (rock <= 0.0) { return o; }
    // Large on the walls, low on the flats.
    let bulk = rock * mix(0.45, 1.0, smoothstep(0.4, 1.0, steep));
    var size = 16.0;
    for (var i = 0; i < 4; i++) {
        let k = smoothstep(2.0, 5.0, size / fp) * select(1.0, 0.75, i == 0);
        if (k <= 0.0) { break; }
        let s = blocks_at(p + wave_at(p + 13.0, size * 2.0).yzw * size * 0.14, size);
        let tilt = (vec3f(s.id, fract(s.id.x * 7.0 + s.id.y * 3.0)) - 0.5) * 0.75;
        let crack = 1.0 - smoothstep(0.0, 0.12, s.x);
        o += k * bulk * vec4f(size * ((s.id.y - 0.5) * 0.30 + dot(tilt, s.o) - 0.12 * crack), tilt);
        size *= 0.25;
    }
    return o;
}

// Limestone of the calanques: broken faces, beds and joints, flutes cut by the rain, pits,
// rust where the water seeps and black streaks where it runs, lichens.
fn limestone(P: vec3f, h: f32, base: vec3f, up: f32, fp: f32) -> Skin {
    var a = base;
    var g = vec3f(0.0);
    let wall = 1.0 - smoothstep(0.45, 0.85, abs(up));
    // Seen as if it were less high: what runs down the wall is drawn out, not what crosses it.
    let tall = P - rock_up * h * 0.25;
    let streaked = P - rock_up * h * 0.85;
    var lam = 64.0;
    var sum = 0.0;
    for (var i = 0; i < 15; i++) {
        let k = smoothstep(1.5, 4.0, lam / fp);
        if (k <= 0.0) { break; }
        let w = noised(select(select(P, fine_at, lam <= 0.5), tall, lam > 3.0) / lam + f32(i) * 7.31, i32(period(lam) / lam));
        sum += w.x * k * select(0.34, 0.30, lam > 3.0);
        g += w.yzw * k * select(select(0.46, 0.60, lam < 0.2), 0.75 * (1.0 - 0.6 * abs(up)), lam > 3.0);
        lam *= 0.5;
    }
    a *= clamp(1.0 + 0.62 * sum, 0.55, 1.40);
    // Faces: each block turned its own way, split from the next by a joint more or less open.
    var j = 0.0;
    var size = 16.0;
    for (var i = 0; i < 4; i++) {
        let k = smoothstep(2.0, 6.0, size * 0.3 / fp);
        if (k <= 0.0) { break; }
        let q = select(select(P, tall, i < 2), fine_at, i == 3);
        let bent = q + noised((q + 13.0) / (size * 2.0), i32(period(size) / (size * 2.0))).yzw * size * 0.42 + noised((q + 29.0) / (size * 0.5), i32(period(size) / (size * 0.5))).yzw * size * 0.05;
        let s = blocks_at(bent, size);
        let face = vec3f(s.id, fract(s.id.x * 7.0 + s.id.y * 3.0)) - 0.5;
        g += face * k * mix(0.45, 1.15, wall);
        a *= 1.0 + 0.13 * (fract(s.id.y * 5.0) - 0.5) * k;
        // Joints open for a while, then close: never a net.
        let open = smoothstep(-0.12, 0.22, wave_at(P + 91.0 + 7.0 * f32(i), size * 2.0).x);
        let thin = mix(0.008, 0.036, open);
        j = max(j, (1.0 - smoothstep(thin * 0.25, thin, s.x)) * mix(0.25, 1.0, open) * k * mix(0.55, 1.0, wall) * select(1.0, 0.55, i == 0));
        size *= 0.25;
    }
    // Beds, seen on the walls: shade under each ledge, a pale edge above.
    if (wall > 0.0) {
        // Thick and thin in turn, broken off, never quite level.
        let y0 = h + 7.0 * wave_at(P, 128.0).x + 1.1 * wave_at(P + 3.0, 16.0).x + 0.16 * wave_at(P + 9.0, 2.0).x;
        let y = y0 + 1.5 * sin(y0 * 0.43) + 0.33 * sin(y0 * 2.1 + 1.0);
        let runs = smoothstep(-0.18, 0.16, wave_at(P + 61.0, 16.0).x + 0.4 * wave_at(P + 5.0, 4.0).x);
        var thick = 4.6;
        for (var i = 0; i < 2; i++) {
            let k = smoothstep(1.5, 5.0, thick * 0.25 / fp) * wall;
            if (k > 0.0) {
                let t = y / thick;
                let b = floor(t);
                let r = fract(sin(b * 12.9898 + 3.0 * f32(i)) * 43758.547);
                let l = fract(t);
                j = max(j, (1.0 - smoothstep(0.012, 0.05 + 0.08 * r, l)) * k * r * r * mix(0.05, 1.0, runs) * select(0.95, 0.55, i == 1));
                a *= 1.0 + k * (0.20 * (r - 0.5) + 0.14 * r * runs * smoothstep(0.80, 0.98, l));
                g -= rock_up * k * (smoothstep(0.78, 0.97, l) - smoothstep(0.12, 0.0, l)) * 0.50 * r * mix(0.2, 1.0, runs);
            }
            thick = 1.10;
        }
    }
    a *= 1.0 - 0.42 * j;
    // Rust and ochre in the hollows, out of the rain; black where it runs down.
    let seep = wave_at(tall + 71.0, 32.0).x + 0.6 * wave_at(tall + 7.0, 8.0).x * smoothstep(1.5, 4.0, 8.0 / fp);
    a = mix(a, a * vec3f(1.22, 0.80, 0.46), smoothstep(0.22, 0.52, seep) * mix(0.30, 0.70, wall));
    let run = wave_at(streaked + 33.0, 8.0).x + 0.6 * wave_at(streaked + 3.0, 2.0).x * smoothstep(1.5, 4.0, 2.0 / fp);
    a = mix(a, a * vec3f(0.42, 0.42, 0.43), smoothstep(0.20, 0.52, run) * wall * 0.40);
    // Pits and runnels of the rain on what lies open to it.
    let k1 = smoothstep(1.5, 4.0, 0.5 / fp) * (1.0 - wall);
    if (k1 > 0.0) {
        let pit = fine_wave(51.0, 0.5).x + 0.6 * fine_wave(17.0, 0.125).x * smoothstep(1.5, 4.0, 0.125 / fp);
        a *= 1.0 - 0.55 * smoothstep(0.16, 0.42, pit) * k1;
        g += fine_wave(51.0, 0.5).yzw * 0.5 * k1;
    }
    let k2 = smoothstep(1.5, 4.0, 0.25 / fp);
    if (k2 > 0.0) {
        let spot = fine_wave(3.0, 0.5).x + 0.6 * fine_wave(9.0, 0.125).x;
        a = mix(a, vec3f(0.330, 0.330, 0.290), smoothstep(0.22, 0.30, spot) * 0.45 * k2);
        let s2 = fine_wave(31.0, 0.25).x + 0.5 * wave_at(P + 5.0, 1.0).x;
        a = mix(a, vec3f(0.500, 0.260, 0.045), smoothstep(0.42, 0.50, s2) * 0.65 * k2 * max(up, 0.0));
        a = mix(a, vec3f(0.075, 0.075, 0.070), smoothstep(0.20, 0.42, -s2) * 0.35 * k2);
    }
    // From a step away: the skin of the stone, pricked with holes, sharp to the touch.
    let k3 = smoothstep(1.5, 4.0, 0.0625 / fp);
    if (k3 > 0.0) {
        let holes = fine_wave(23.0, 0.0625).x + 0.6 * fine_wave(37.0, 0.015625).x * smoothstep(1.5, 4.0, 0.015625 / fp);
        a *= 1.0 - 0.50 * k3 * smoothstep(0.24, 0.42, holes);
        a *= 1.0 + 0.20 * k3 * smoothstep(0.10, 0.40, -holes);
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
        let s = stones(fine_at + 0.10 * wave_at(P, 4.0).yzw, size);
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
    a *= 1.0 + 0.6 * fine_wave(0.0, 0.03125).x * k;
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
        let w = noised(select(P, fine_at, lam <= 0.5) / lam + f32(i) * 3.77, i32(period(lam) / lam));
        a *= 1.0 + 0.42 * w.x * k;
        g += w.yzw * 0.32 * k;
        lam *= 0.5;
    }
    // Stones lying about.
    var size = 0.5;
    for (var i = 0; i < 3; i++) {
        let k = smoothstep(1.5, 4.0, size * 0.6 / fp);
        if (k <= 0.0) { break; }
        let s = blocks_at(fine_at + 5.0 * f32(i), size);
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
            let q = fine_at + 0.03 * fine_wave(0.0, 0.25).yzw;
            let s = noised(vec3f(dot(q, u) * 90.0, dot(q, along) * 7.0, f32(i) * 11.0), 1048576).x;
            a = mix(a, mix(vec3f(0.300, 0.170, 0.080), vec3f(0.420, 0.290, 0.150), fract(f32(i) * 0.37 + 0.2)), smoothstep(0.16, 0.30, s) * 0.75 * k);
        }
    }
    // Thyme and dry moss close to the soil.
    let m = fine_wave(21.0, 0.5).x + 0.6 * fine_wave(2.0, 0.125).x * smoothstep(1.5, 4.0, 0.125 / fp);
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
        let bone = mix(mix(alb, vec3f(0.485, 0.455, 0.395), 0.72), mix(alb, vec3f(0.400, 0.150, 0.075), 0.5), warm);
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

// The swell: long-crested waves spread round the wind, sharp at the top, and the ripples they
// carry. xy: slope along x and z of the frame; z: the slope left out, too small for a pixel.
fn swell(p: vec3f, fp: f32, calm: f32) -> vec3f {
    let t = u.cam.w;
    var g = vec2f(0.0);
    var lost = 0.0;
    // Gusts darken the water in patches.
    let gust = 0.55 + 0.75 * smoothstep(-0.30, 0.35, wave_at(p + G.t1.xyz * t * 1.5, 512.0).x + 0.6 * wave_at(p + G.t2.xyz * t, 128.0).x);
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

// The sea in depth: what is left of the bottom after the way down and back, and the blue the water
// itself sends back. Turquoise over sand, ink over the deeps: nothing is painted.
fn clear_water(p: vec3f, depth: f32, v: vec3f, bend: vec2f, fp: f32, ground: vec3f) -> vec3f {
    let r = refract(-v, normalize(vec3f(-bend.x, 1.0, -bend.y)), 0.75);
    let away = r.xz / max(-r.y, 0.25) * min(depth, 30.0);
    let P = p + G.t1.xyz * away.x + G.t2.xyz * away.y;
    // Sand, pebbles near the shore, meadows of posidonia, boulders.
    let s256 = wave_at(P + 41.0, 256.0).x;
    let s64 = wave_at(P + 11.0, 64.0).x * smoothstep(1.5, 4.0, 64.0 / fp);
    let s16 = wave_at(P + 77.0, 16.0).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let s4 = wave_at(P + 3.0, 4.0).x * smoothstep(1.5, 4.0, 4.0 / fp);
    var a = vec3f(0.600, 0.550, 0.440) * (1.0 + 0.16 * s64 + 0.12 * s16);
    a = mix(a, ground, smoothstep(1.6, 0.2, depth));
    let meadow = smoothstep(0.02, 0.16, s256 + 0.55 * s64 + 0.35 * s16 + 0.22 * s4) * smoothstep(1.5, 5.0, depth);
    a = mix(a, vec3f(0.030, 0.050, 0.020) * (1.0 + 1.1 * s4), meadow * 0.90);
    let rocks = smoothstep(0.20, 0.32, wave_at(P + 133.0, 128.0).x + 0.5 * s16 + 0.45 * s4) * smoothstep(14.0, 4.0, depth);
    a = mix(a, vec3f(0.170, 0.160, 0.110) * (1.0 + 0.9 * s4), rocks * 0.8);
    let show = smoothstep(2.2, 0.8, fp) * smoothstep(20.0, 12.0, depth);
    if (show > 0.0) {
        let keep = fine_at;
        fine_at += G.t1.xyz * away.x + G.t2.xyz * away.y;
        let s = shingle(P, a, fp * 1.3);
        let rib = ripples(P, 1.0).x * smoothstep(1.5, 4.0, 1.0 / fp);
        let stony = smoothstep(4.0, 0.8, depth + 3.0 * s16) * (1.0 - meadow);
        a = mix(a, mix(a * (1.0 + 0.45 * rib * (1.0 - meadow)), s.alb, stony), show);
        let t = u.cam.w;
        // The net of light the waves cast.
        let q = fine_at + G.t1.xyz * t * 0.35 + 0.8 * fine_wave(t * 0.2, 4.0).yzw;
        let n1 = pow(1.0 - min(abs(noised(q / 2.0, 32).x) * 2.6, 1.0), 5.0);
        let n2 = pow(1.0 - min(abs(noised(q + 9.0 - G.t2.xyz * t * 0.5, 64).x) * 2.6, 1.0), 5.0);
        a *= 1.0 + show * (0.75 * (n1 + 0.6 * n2) - 0.16) * exp(-depth * 0.16) * smoothstep(0.05, 0.6, depth);
        fine_at = keep;
    }
    let path = depth * (1.0 + 1.0 / max(-r.y, 0.3));
    let left = exp(-path * vec3f(0.300, 0.052, 0.043));
    let own = mix(vec3f(0.0090, 0.0800, 0.1000), vec3f(0.0035, 0.0230, 0.0640), smoothstep(8.0, 60.0, depth));
    return a * left * 0.92 + own * (1.0 - exp(-path * vec3f(0.12, 0.070, 0.055)));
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
    let before = fine_at;
    fine_at += G.t1.xyz * away.x + G.t2.xyz * away.y - G.up.xyz * depth;
    let s = shingle(P, vec3f(0.520, 0.480, 0.400), fp * 1.3);
    fine_at = before;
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

// ---------------------------------------------------------------- light among the rocks

// Light that comes from everywhere: the sky above, paler towards the horizon, and the sun thrown
// back by the white ground below. Shade is no bluer than it is in the open air.
fn around(n: vec3f, L: Light) -> vec3f {
    let grey = dot(L.sky, vec3f(0.30, 0.45, 0.25));
    let above = mix(L.sky, vec3f(grey), 0.30) * 2.35;
    let below = L.sun * vec3f(0.62, 0.55, 0.44) * 0.135 * max(G.sun.y, 0.0);
    return mix(below + above * 0.30, above + below * 0.35, smoothstep(-0.9, 0.9, n.y));
}

// How open the ground is to that light: less at the foot of the walls and down the gullies.
fn hemmed(q: vec2f, h: f32, near: f32) -> f32 {
    if (near < 0.5) { return 1.0; }
    var shut = 0.0;
    for (var i = 0; i < 4; i++) {
        let a = f32(i) * 1.5708 + 0.4;
        let far = select(26.0, 7.0, (i & 1) == 0);
        shut += clamp((macro_height(q + vec2f(cos(a), sin(a)) * far) - h) / far - 0.15, 0.0, 2.0);
    }
    return 1.0 / (1.0 + 0.39 * shut);
}

// What calm water shows: the cliffs across the creek, where the ray meets them, or the sky.
fn mirrored(p: vec3f, r: vec3f, L: Light, sky: vec3f) -> vec3f {
    let d = normalize(vec3f(r.x, max(r.y, 0.03), r.z));
    var t = 4.0;
    for (var i = 0; i < 15; i++) {
        let c = locate(p + d * t);
        let ground = macro_height(c.xy);
        if (ground > c.z && ground > 0.4) {
            // Rock or scrub, lit or not, roughly.
            let soil = soil_at(c.xy, max(t * 0.05, 4.0));
            let e = max(t * 0.06, 3.0);
            let g = vec2f(macro_height(c.xy + vec2f(e, 0.0)) - ground, macro_height(c.xy + vec2f(0.0, e)) - ground) / e;
            let n = slope_normal(c.xy, g);
            return soil.albedo * (L.sun / PI * max(dot(n, G.sun.xyz), 0.0) * 0.8 + around(n, L));
        }
        if (c.z > 420.0) { break; }
        t *= 1.42;
    }
    return sky;
}
