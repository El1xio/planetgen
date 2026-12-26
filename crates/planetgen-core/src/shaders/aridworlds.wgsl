// The arid lands of one landscape each (Preset::biota 37 to 46): mesas, fog desert, Mediterranean
// hills, badlands, succulents, striped rocks, amethyst, young volcanoes, fossil reefs, Provence. Appended to
// drylands.wgsl.

const MESAS: i32 = 37;
const FOGLAND: i32 = 38;
const MIDSEA: i32 = 39;
const GULLIED: i32 = 40;
const FLESHY: i32 = 41;
const STRIPED: i32 = 42;
const VIOLET: i32 = 43;
const YOUNG: i32 = 44;
const FOSSIL: i32 = 45;
const PROVENCE: i32 = 46;

// About the metres in a unit of height, and in a radian on the ground.
const TALL: f32 = 21000.0;
const WIDE: f32 = 7.3e6;

// ---------------------------------------------------------------- what stands on the ground

// Broad country whose contour lines are ragged at every size: the edges of the plateaus.
fn contour(d: vec3f, f: f32, s: vec3f) -> f32 {
    let q = d * f + s;
    return fbm_f(q + warp3(q * 0.7) * 0.35, octaves_for(f, max_freq(), 2.1, 16.0), 2.1, 0.5);
}

// A scarp where the field n passes `at`: scree first, then the wall. As steep as texels can hold.
fn scarp(n: f32, at: f32, f: f32) -> f32 {
    let w = max(5.5e-5 * f, 3.2 * f * 2.0 / g.v[0].w);
    return 0.34 * smoothstep(at - 6.0 * w, at, n) + 0.66 * smoothstep(at, at + w, n);
}

// Lone blocks cut off from the plateaus, from hills down to spires: flat heads, scree at the foot.
fn buttes(d: vec3f, s: vec3f, first: f32, share: f32) -> f32 {
    var h = 0.0;
    var f = first;
    var high = 1.0;
    let texel = 2.0 / g.v[0].w;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.14 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 4.3;
        let c = discs(q + warp3(q * 2.1) * 0.09, share, 0.07, 0.26);
        if (c.x < 2.0) {
            let x = c.x + 0.20 * noise_at(d, f * 6.0, s, 6.0);
            let w = max(9.0e-6, 2.0 * texel) * f / c.w;
            h = max(h, high * (0.55 + 0.45 * c.y) * (0.36 * smoothstep(1.75, 1.0, x) + 0.64 * smoothstep(1.0 + w * 0.5, 1.0 - w * 0.5, x)) * v);
        }
        f *= 3.6;
        high *= 0.86;
    }
    return h;
}

// Gullies that branch and branch again, down to those a walker steps over: 1 on the crests.
fn ravines(d: vec3f, s: vec3f, first: f32) -> f32 {
    var h = 0.0;
    var sum = 0.0;
    var k = 0.5;
    var f = first;
    var near = 1.0;
    for (var i = 0; i < 7; i++) {
        let v = seen(0.7 / f);
        sum += k;
        if (v <= 0.0) { h += k * 0.55 * near; f *= 2.3; k *= 0.56; continue; }
        let q = d * f + s.zxy + f32(i) * 3.1;
        // Sharp floors, rounded spurs.
        let r = min(abs(snoise(q + warp3(q * 0.5) * 0.30)) * 1.75, 1.0);
        let one = mix(0.55, sqrt(r), v);
        h += k * one * near;
        near = mix(1.0, 0.35 + 0.65 * one, 0.7);
        f *= 2.3;
        k *= 0.56;
    }
    return h / sum * 1.25;
}

// Where the gullies have eaten into the plateaus.
fn eaten(d: vec3f, s: vec3f) -> f32 {
    return smoothstep(-0.085, -0.045, contour(d, 8.0, s.yzx) + 0.16 * noise_at(d, 60.0, s, 12.0) + 0.22 * noise_at(d, 900.0, s, 8.0) * seen(1.0 / 900.0) + 0.10);
}

// Beds of torrents, dry most of the year: thin threads that gather into a few wide ones, all of
// them where water was. x: the bed, y: what its floods water.
fn torrents(d: vec3f, s: vec3f) -> vec2f {
    var o = vec2f(0.0);
    var f = 17.0;
    var wide = 1.3e-4;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.05 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.yzx + f32(i) * 4.7;
        let n = abs(fbm_f(q + warp3(q * 0.9) * 0.35 + warp3(q * 5.0) * 0.06, octaves_for(f, max_freq(), 2.1, 9.0), 2.1, 0.47));
        let w = wide * f * smoothstep(-0.45, 0.8, snoise(q * 0.45 + 7.0));
        o = max(o, vec2f(1.0 - smoothstep(w * 0.6, w, n), (1.0 - smoothstep(w, w * 6.0, n)) * smoothstep(0.0, 0.1 * wide * f, w)) * v);
        f *= 5.0;
        wide *= 0.36;
    }
    return o;
}

// Rings of old reefs. x: rim, y: inside, z: where on its rim or slope, 9 far from any.
fn old_reefs(d: vec3f, s: vec3f, first: f32, share: f32) -> vec3f {
    var o = vec3f(0.0, 0.0, 9.0);
    var f = first;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.22 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s + f32(i) * 5.3;
        let c = discs(q + warp3(q * 1.6) * 0.13, share, 0.10, 0.42);
        if (c.x < 1.7) {
            let x = c.x + 0.13 * noise_at(d, f * 8.0, s.yzx, 8.0);
            let gap = smoothstep(0.02, 0.08, abs(noise_at(d, f * 3.0, s.yxz, 3.0)));
            let rim = smoothstep(0.70, 0.84, x) * smoothstep(1.16, 0.97, x) * gap;
            if (rim * v > o.x) { o.x = rim * v; }
            o.y = max(o.y, (1.0 - smoothstep(0.70, 0.84, x)) * v);
            if (x < o.z) { o.z = x; }
        }
        f *= 3.4;
    }
    return o;
}

// Craters lined with crystals. x: rim, y: hollow, z: number of the crater.
fn geodes(d: vec3f, s: vec3f) -> vec3f {
    var o = vec3f(0.0);
    var f = 70.0;
    for (var i = 0; i < 6; i++) {
        let v = seen(0.18 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zxy + f32(i) * 6.7;
        let c = discs(q + warp3(q * 2.4) * 0.05, 0.13, 0.06, 0.30);
        if (c.x < 1.8) {
            let x = c.x + 0.09 * noise_at(d, f * 9.0, s, 7.0);
            let rim = smoothstep(0.74, 0.90, x) * smoothstep(1.55, 0.96, x) * v;
            let bowl = (1.0 - smoothstep(0.76, 0.86, x)) * v;
            if (max(rim, bowl) > max(o.x, o.y)) { o = vec3f(rim, bowl, c.y); }
        }
        f *= 3.2;
    }
    return o;
}

// Young cones of cinders. x: height, y: crater.
fn cones(d: vec3f, s: vec3f) -> vec2f {
    var o = vec2f(0.0);
    var f = 380.0;
    let row = smoothstep(0.16, 0.0, abs(noise_at(d, 6.0, s.zyx, 6.0)));
    for (var i = 0; i < 4; i++) {
        let v = seen(0.20 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.yxz + f32(i) * 7.9;
        let c = discs(q, 0.09 + 0.30 * row, 0.10, 0.27);
        if (c.x < 1.0) {
            let x = c.x + 0.05 * noise_at(d, f * 8.0, s, 6.0);
            let slope = pow(clamp(1.0 - x, 0.0, 1.0), 1.25);
            let pit = 1.0 - smoothstep(0.13, 0.21, x);
            let h = (0.62 + 0.38 * c.y) * min(slope, 0.79) * (1.0 - 0.32 * pit) * v;
            if (h > o.x) { o = vec2f(h, pit * v); }
        }
        f *= 3.3;
    }
    return o;
}

// Flows of lava, lobe over lobe. x: how far from their edge, y: how young.
fn flows(d: vec3f, s: vec3f) -> vec2f {
    let q = d * 15.0 + s;
    let t = fbm_f(q + warp3(q * 0.6) * 0.8 + warp3(q * 3.0) * 0.12, octaves_for(15.0, max_freq(), 2.1, 13.0), 2.1, 0.52);
    return vec2f(t, smoothstep(-0.1, 0.35, noise_at(d, 9.0, s.xzy, 7.0)));
}

// Hills a few kilometres wide, in groups with plains between them. 0..1.
fn hills(d: vec3f, s: vec3f) -> f32 {
    let v = seen(1.0 / 1500.0);
    if (v <= 0.0) { return 0.0; }
    let group = smoothstep(-0.34, 0.12, noise_at(d, 90.0, s.yzx, 5.0));
    // Rounded tops, ravines between them.
    let n = noise_at(d, 1100.0, s.zxy, 4.0) + 0.22 * abs(noise_at(d, 3600.0, s.xzy, 3.0));
    return smoothstep(-0.16, 0.52, n) * group * v;
}

// Height above the ground the fields give, 0..1 (the ground view knows the metres).
fn rise(b: i32, d: vec3f, e: f32, s: vec3f) -> f32 {
    let shore = smoothstep(0.0008, 0.006, e);
    switch (b) {
        case MESAS: {
            let n = contour(d, 9.0, s.yzx);
            let near = smoothstep(-0.26, -0.02, n) * smoothstep(0.30, 0.10, n);
            let m = contour(d, 620.0, s.zxy) + 0.45 * smoothstep(-0.3, 0.3, n) - 0.20;
            let broad = scarp(n, 0.02, 9.0) * 0.55 + scarp(n, 0.14, 9.0) * 0.45;
            let local = scarp(m, 0.05, 620.0) * 0.50 + scarp(m, 0.17, 620.0) * 0.50;
            return max(0.30 * broad + 0.70 * local, buttes(d, s, 2600.0, 0.05 + 0.22 * smoothstep(-0.14, 0.03, m)) * mix(0.62, 0.92, near)) * shore;
        }
        case MIDSEA: {
            // Shelves of limestone, and cliffs straight into the sea.
            let lime = smoothstep(-0.05, 0.06, noise_at(d, 6.5, s.yzx, 9.0));
            let n = contour(d, 480.0, s.zxy);
            let shelf = scarp(n, 0.02, 480.0) * 0.34 + scarp(n, 0.13, 480.0) * 0.32 + scarp(n, 0.24, 480.0) * 0.34;
            let bold = smoothstep(0.03, 0.10, noise_at(d, 48.0, s.xzy, 6.0));
            let edge = bold * (1.0 - smoothstep(0.006, 0.018, e)) * smoothstep(0.00015, 0.00075, e);
            return max((0.75 * shelf * lime + 0.85 * hills(d, s) * (1.0 - 0.5 * lime)) * smoothstep(0.003, 0.02, e), 0.50 * edge * (0.75 + 0.8 * noise_at(d, 900.0, s, 6.0)));
        }
        // (Its rock is in the relief itself: calanques.wgsl, cliff_rise. Read back for the colours.)
        case PROVENCE: { return max(height_at(d) - g.v[3].x, 0.0) * TALL / 250.0; }
        case GULLIED: {
            let k = eaten(d, s);
            // Flat grass above, carved country below it.
            return mix(0.72 + 0.28 * hills(d, s), ravines(d, s, 4200.0) * 0.95, k) * shore;
        }
        case FLESHY: { return max(lone_rocks(d, s, 0.20), 0.55 * hills(d, s)) * shore; }
        case STRIPED: {
            // Beds that step down, one after the other, into deep canyons.
            let n = contour(d, 6.0, s.yzx) * 9.0;
            let k = floor(n);
            let t = n - k;
            let w = clamp(max(0.0032, 180.0 / g.v[0].w), 0.0, 0.5);
            let t2 = fract(t * 4.0);
            let step2 = (floor(t * 4.0) + mix(0.25 * t2, 1.0, smoothstep(1.0 - min(w * 5.0, 0.8), 1.0, t2))) / 4.0;
            // Up over some beds, down over the others: ridges and canyons.
            let up = mix(step2, 1.0 - step2, abs(k - 2.0 * floor(k * 0.5)));
            // And hills of thin beds over them, in steps.
            let m = contour(d, 850.0, s.zxy) * 13.0;
            let c = fract(m);
            let hill = clamp((floor(m) + mix(0.35 * c, 1.0, smoothstep(1.0 - clamp(w * 9.0, 0.10, 0.8), 1.0, c)) + 3.0) / 8.0, 0.0, 1.0);
            return (0.25 * up + 0.75 * hill) * shore;
        }
        case VIOLET: {
            let o = geodes(d, s);
            return max(o.x * 0.75, max(0.16 * (o.x + o.y), max(lone_rocks(d, s.yzx, 0.10), 0.70 * hills(d, s)))) * shore;
        }
        case YOUNG: {
            let c = cones(d, s);
            let l = flows(d, s);
            return max(max(c.x, 0.32 * hills(d, s)), 0.06 * smoothstep(-0.095, -0.087, l.x) + 0.05 * smoothstep(0.05, 0.058, l.x) + 0.05 * smoothstep(0.15, 0.158, l.x)) * smoothstep(0.0, 0.002, e);
        }
        case FOSSIL: {
            let r = old_reefs(d, s, 15.0, 0.44);
            let n = contour(d, 420.0, s.zxy);
            let steps = scarp(n, 0.00, 420.0) * 0.26 + scarp(n, 0.09, 420.0) * 0.20 + scarp(n, 0.19, 420.0) * 0.16;
            return max((steps + 0.45 * hills(d, s)) * (1.0 - 0.8 * r.y), r.x) * shore;
        }
        default: { return 0.0; }
    }
}

// ---------------------------------------------------------------- beds of rock

fn draw(k: f32, salt: f32) -> f32 { return fract(sin(k * 12.9898 + salt * 7.77) * 43758.547); }

// Beds `thick` metres thick at the height y: a number for each, their mean where a texel climbs
// through several (`run` metres to a texel).
fn bed(y: f32, thick: f32, run: f32, salt: f32) -> f32 {
    let t = y / thick;
    let k = floor(t);
    return mix(mix(draw(k, salt), draw(k + 1.0, salt), smoothstep(0.80, 1.0, t - k)), 0.5, smoothstep(0.35, 1.1, run / thick));
}

fn ramp(x: f32, a: vec3f, b: vec3f, c: vec3f, e: vec3f) -> vec3f {
    let t = clamp(x, 0.0, 1.0) * 3.0;
    return mix(mix(mix(a, b, smoothstep(0.1, 0.9, t)), c, smoothstep(1.1, 1.9, t)), e, smoothstep(2.1, 2.9, t));
}

// The two plains of each kind in the catalogue: what a planet's own palette departs from, by its
// seed or by hand, tints its ground and its plants.
fn usual_plains(b: i32) -> mat2x3f {
    switch (b) {
        case MESAS: { return mat2x3f(vec3f(0.5776, 0.1441, 0.0423), vec3f(0.3916, 0.1022, 0.0343)); }
        case FOGLAND: { return mat2x3f(vec3f(0.6308, 0.3813, 0.1441), vec3f(0.5271, 0.2664, 0.0908)); }
        case MIDSEA: { return mat2x3f(vec3f(0.4342, 0.3515, 0.1170), vec3f(0.1441, 0.1946, 0.0423)); }
        case GULLIED: { return mat2x3f(vec3f(0.3916, 0.1946, 0.1441), vec3f(0.2542, 0.1022, 0.0762)); }
        case FLESHY: { return mat2x3f(vec3f(0.2462, 0.3916, 0.1878), vec3f(0.0685, 0.1946, 0.1022)); }
        case STRIPED: { return mat2x3f(vec3f(0.6308, 0.2542, 0.1441), vec3f(0.3916, 0.1022, 0.0685)); }
        case VIOLET: { return mat2x3f(vec3f(0.3231, 0.1620, 0.4793), vec3f(0.1441, 0.0685, 0.2789)); }
        case YOUNG: { return mat2x3f(vec3f(0.1441, 0.1946, 0.0423), vec3f(0.0273, 0.1022, 0.0232)); }
        case PROVENCE: { return mat2x3f(vec3f(0.4793, 0.3613, 0.1746), vec3f(0.1144, 0.1620, 0.0395)); }
        case FOSSIL: { return mat2x3f(vec3f(0.8070, 0.3231, 0.2542), vec3f(0.5776, 0.1441, 0.1441)); }
        default: { return mat2x3f(g.v[9].rgb, g.v[10].rgb); }
    }
}

fn own_tint(now: vec3f, usual: vec3f) -> vec3f {
    // Lightly for what the seed draws, in full for colours chosen on purpose.
    let l = clamp(log((now + 0.01) / (usual + 0.01)), vec3f(-1.6), vec3f(1.6));
    let far = max(max(abs(l.x), abs(l.y)), abs(l.z));
    let r = exp(l * mix(0.30, 0.95, smoothstep(0.7, 1.6, far)));
    // More in the hue than in the light.
    return r / pow(max(luma(r), 0.05), 0.5);
}

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let beach = g.v[8].rgb;
    let dry = g.v[9].rgb;
    let wet = g.v[10].rgb;
    let high = g.v[11].rgb;
    let rock = g.v[12].rgb;
    let n_big = p.n.x;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    let texel = 2.0 / g.v[0].w;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.16 * n_fine + 0.10 * stand2;
    // (Slopes here are those of the look from orbit, some ten times the real ones.)
    var rocky = smoothstep(0.12, 0.40, p.slope + 0.06 * n_mid);
    var flat_g = 1.0 - smoothstep(0.10, 0.26, p.slope);
    let damp = old_damp(d, p.tc);
    let bed_ = torrents(d, s);
    let dry_bed = max(bed_.x, stream * 0.8);
    let near_bed = max(bed_.y, stream);

    // What stands on the ground, and the light on its flanks.
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    let gap = texel * 1.2;
    // (In a loop whose length the driver cannot know: one copy of the code to compile, not three.)
    var z3 = vec3f(0.0);
    let last = 3 + i32(min(g.v[0].w, 0.0));
    for (var i = 0; i < last; i++) {
        z3[i] = rise(b, normalize(d + (t1 * f32(i & 1) + t2 * f32(i >> 1u)) * gap), p.e, s);
    }
    let z = z3.x;
    let zx = z3.y - z;
    let zy = z3.z - z;
    own_step = select(z, 0.0, b == PROVENCE);
    let lean = vec2f(zx, zy) * (250.0 * 9.0 / (gap * WIDE));
    let steep = length(lean);
    own_lean = (t1 * lean.x + t2 * lean.y) * min(1.0, 0.62 / max(steep, 1e-3)) * select(1.0, 0.0, b == PROVENCE);
    // Walls, for the colours (real slopes from about 40 %).
    var wall = smoothstep(2.2, 6.5, steep) * seen(1.0 / 5000.0);
    if (b == PROVENCE) {
        // By the real slope: soil and pines hold on to seventy per cent.
        let real = steep / 9.0;
        let known = seen(1.0 / 5000.0);
        rocky = mix(rocky * 0.6, smoothstep(0.55, 1.05, real + 0.25 * stand2 + 0.10 * n_fine), known);
        wall = smoothstep(0.85, 1.35, real) * known;
        flat_g = mix(flat_g, 1.0 - smoothstep(0.12, 0.35, real), known);
    }
    let run = texel * WIDE * (0.1 * sqrt(max(2.0 * p.slope, 0.0)) + steep / 9.0);
    let y = p.e * TALL + select(z * 250.0, 0.0, b == PROVENCE) + 45.0 * n_mid + 380.0 * n_big;

    o.open = 0.0;
    o.falls = 0.0;
    o.trees = 0.0;
    o.forest = 0.0;
    o.bare = rocky * 0.15;
    own_wall = max(rocky * 0.5, wall * 0.9);
    let lush = smoothstep(0.42, 0.62, damp + 0.14 * stand + 0.10 * n_mid);
    switch (b) {
        case MESAS: {
            // Tables of red sandstone over plains of sand and sage; juniper woods on their heads,
            // every wall in the same beds.
            let n = contour(d, 9.0, s.yzx);
            let m2 = contour(d, 620.0, s.zxy) + 0.45 * smoothstep(-0.3, 0.3, n) - 0.20;
            let head = smoothstep(0.25, 0.42, z) * (1.0 - wall);
            let foot = max(smoothstep(0.02, 0.10, z) * (1.0 - smoothstep(0.22, 0.34, z)), smoothstep(-0.14, 0.03, m2) * smoothstep(0.05, 0.03, m2) * 0.7);
            // Sand of the plains: rose, orange, brick, one country after the other.
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.25 * stand;
            var plain = ramp(hue, vec3f(0.270, 0.075, 0.042), vec3f(0.400, 0.125, 0.056), vec3f(0.480, 0.185, 0.080), vec3f(0.530, 0.300, 0.165));
            plain = mix(plain, vec3f(0.235, 0.105, 0.080), smoothstep(0.08, 0.32, stand2 + 0.4 * n_mid) * 0.5);
            plain = mix(plain, vec3f(0.600, 0.420, 0.260), dry_bed * 0.8);
            // Shale at the foot: mauve, grey green, chocolate.
            let shale = ramp(0.5 * bed(y, 260.0, run, 3.0) + 0.5 * bed(y, 60.0, run, 5.0), vec3f(0.250, 0.105, 0.080), vec3f(0.350, 0.170, 0.130), vec3f(0.330, 0.255, 0.215), vec3f(0.440, 0.215, 0.120));
            let stone = ramp(0.55 * bed(y, 340.0, run, 1.0) + 0.45 * bed(y, 70.0, run, 2.0), vec3f(0.290, 0.085, 0.042), vec3f(0.430, 0.145, 0.062), vec3f(0.540, 0.235, 0.105), vec3f(0.620, 0.420, 0.270));
            var top = mix(vec3f(0.340, 0.115, 0.062), vec3f(0.450, 0.220, 0.125), smoothstep(-0.2, 0.3, n_mid + stand2));
            // Pale caps on the highest.
            top = mix(top, vec3f(0.580, 0.470, 0.350), max(smoothstep(0.20, 0.27, n), smoothstep(0.17, 0.19, m2)) * 0.7);
            var soil = mix(plain, shale, foot * 0.75);
            soil = mix(soil, top, head);
            soil = mix(soil, stone, max(wall, rocky * 0.75));
            o.soil = soil * grain;
            let sage = smoothstep(-0.15, 0.25, stand + 0.5 * stand2 + 0.35 * (damp - 0.4));
            o.herb = mix(vec3f(0.235, 0.205, 0.115), vec3f(0.330, 0.255, 0.110), smoothstep(-0.2, 0.3, n_mid)) * grain;
            o.sward = max(sage * mix(0.30, 0.55, lush), near_bed * 0.5) * (1.0 - wall) * (1.0 - 0.7 * rocky) * (1.0 - 0.6 * foot);
            let wood = smoothstep(-0.10, 0.20, stand2 + 0.4 * stand + 0.5 * (damp - 0.5));
            o.trees = max(head * wood * mix(0.45, 0.82, lush), max(near_bed * smoothstep(0.0, 0.3, stand2 + 0.1) * 0.45, lush * wood * 0.30)) * (1.0 - wall) * (1.0 - 0.8 * rocky) * (1.0 - dry_bed);
            o.wood = mix(vec3f(0.070, 0.085, 0.040), vec3f(0.125, 0.150, 0.055), near_bed * (1.0 - head)) * grain;
            own_damp = max(max(head * 0.6, near_bed * 0.9), 0.15 + 0.3 * lush);
        }
        case FOGLAND: {
            // No rain, but the fog comes in from the sea every night: lichens and strange plants
            // live on it, thickest where the slopes face it; pale gravel and dunes behind.
            let far = air.z + 0.05 * stand + 0.03 * n_mid;
            let belt = max(smoothstep(0.55, 0.10, far), smoothstep(0.05, 0.004, p.e + 0.006 * stand) * 0.9);
            let e = erg_at(d, s, 5.0);
            let sea = smoothstep(0.00, 0.06, noise_at(d, 3.6, s.zxy, 8.0) + 0.18 * noise_at(d, 24.0, s, 8.0)) * (1.0 - rocky) * (1.0 - smoothstep(0.26, 0.55, p.slope)) * smoothstep(0.0, 0.09, e.edge + 0.03 * stand2) * smoothstep(0.0006, 0.004, p.e);
            let r = sand_at(d, e, s, 3600.0, 0.80);
            own_step = r.lift * sea;
            own_lean = r.lean * sea * 0.60;
            own_bury = sea * 0.85;
            var grit = ramp(0.40 + 0.9 * noise_at(d, 4.2, s.xzy, 8.0) + 0.35 * far, vec3f(0.560, 0.480, 0.360), vec3f(0.600, 0.455, 0.280), vec3f(0.580, 0.340, 0.165), vec3f(0.480, 0.230, 0.110));
            grit *= 0.45 + 1.35 * r.tone;
            // Plains of quartz pebbles and black dolerite, seamed by old rivers.
            var plain = mix(vec3f(0.440, 0.385, 0.310), vec3f(0.235, 0.200, 0.170), smoothstep(-0.15, 0.30, stand + 0.5 * stand2));
            plain = mix(plain, vec3f(0.430, 0.310, 0.220), smoothstep(0.0, 0.35, n_big + 0.5 * n_mid) * 0.6);
            let dyke = 1.0 - smoothstep(0.004, 0.012, abs(noise_at(d, 46.0, s.zyx, 7.0)));
            plain = mix(plain, vec3f(0.105, 0.090, 0.085), max(rocky * 0.75, dyke * 0.7 * seen(1.0 / 900.0)));
            plain = mix(plain, vec3f(0.590, 0.530, 0.440), dry_bed * 0.8);
            // White pans behind the shore.
            let pan = salt_lakes(d, s, 60.0, 0.24, 0.30) * flat_g * smoothstep(0.03, 0.006, p.e) * (1.0 - sea);
            plain = mix(plain, vec3f(0.700, 0.665, 0.610), pan.x * 0.9);
            // Lichens: orange on the stones, grey green on the gypsum.
            let film = belt * (1.0 - sea) * (1.0 - pan.x) * smoothstep(-0.25, 0.15, stand + 0.6 * stand2);
            let rust = smoothstep(0.02, 0.22, noise_at(d, 160.0, s.yxz, 8.0) + 0.3 * fray);
            let lichen = mix(mix(vec3f(0.265, 0.290, 0.205), vec3f(0.180, 0.225, 0.125), smoothstep(-0.2, 0.3, stand2)), vec3f(0.430, 0.215, 0.060), rust * 0.75);
            plain = mix(plain, lichen, film * 0.85);
            o.soil = mix(plain, grit, sea) * grain;
            // Green hills where the slopes stop the fog.
            let hill = belt * smoothstep(0.004, 0.016, p.e) * smoothstep(0.090, 0.045, p.e) * smoothstep(0.02, 0.10, p.slope + 0.05 * stand) * (1.0 - sea);
            o.herb = mix(vec3f(0.150, 0.170, 0.070), vec3f(0.225, 0.215, 0.100), smoothstep(-0.2, 0.3, stand2)) * grain;
            o.sward = max(hill * 0.85, max(film * 0.22, near_bed * 0.35 * (1.0 - sea))) * (1.0 - 0.6 * rocky);
            o.trees = max(hill * smoothstep(0.05, 0.3, stand2) * 0.55, near_bed * smoothstep(0.05, 0.3, stand2) * 0.35 * (1.0 - sea)) * (1.0 - rocky);
            o.wood = vec3f(0.095, 0.115, 0.052) * grain;
            own_damp = max(max(hill, film * 0.55), near_bed * 0.4 * (1.0 - sea));
        }
        case MIDSEA, PROVENCE: {
            // Limestone and schist under a dry summer: pine woods and holm oaks, dark maquis, pale
            // garrigue, golden grass with its scattered trees, white crests, and clear coves.
            // (Provence: more rock, more scrub, more pines, and red cliffs here and there.)
            let prov = b == PROVENCE;
            let chalk = noise_at(d, 6.5, s.yzx, 9.0) + select(0.0, 0.20, prov);
            let lime = smoothstep(-0.05, 0.06, chalk + 0.03 * stand);
            let clay = smoothstep(0.02, 0.14, noise_at(d, 10.0, s.xzy, 9.0) + 0.06 * stand - select(0.0, 0.19, prov)) * flat_g;
            let coast = smoothstep(0.022, 0.002, p.e + 0.006 * stand - select(0.0, 0.008, b == PROVENCE));
            let water = damp + 0.30 * (clamp(p.m, 0.0, 1.0) - 0.35) + 0.20 * stand + 0.14 * n_mid + 0.30 * near_bed + 0.10 * coast + 0.16 * smoothstep(0.02, 0.10, p.e + 0.02 * n_mid) + 0.12 * smoothstep(0.05, 0.25, p.slope) - 0.07 + select(0.0, 0.24, prov);
            let summit = smoothstep(0.17, 0.27, p.e + 0.05 * n_mid + 0.02 * stand);
            // Ground: white stone, red earth in its hollows, brown schist, ochre clay.
            let pale = mix(vec3f(0.600, 0.555, 0.465), vec3f(0.455, 0.410, 0.335), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine));
            let red = mix(vec3f(0.345, 0.150, 0.072), vec3f(0.420, 0.225, 0.120), smoothstep(-0.2, 0.3, stand));
            let schist = mix(vec3f(0.290, 0.225, 0.155), vec3f(0.215, 0.180, 0.140), smoothstep(-0.2, 0.3, stand2));
            var soil = mix(schist, pale, lime);
            soil = mix(soil, red, lime * smoothstep(0.02, 0.24, noise_at(d, 210.0, s.zxy, 8.0) + 0.15 * n_mid) * select(0.85, 0.50, prov) * (1.0 - rocky));
            soil = mix(soil, vec3f(0.460, 0.335, 0.190), clay * 0.7);
            soil = mix(soil, vec3f(0.570, 0.525, 0.445), dry_bed * 0.85);
            // Porphyry: a red coast now and then.
            let ember = select(0.0, smoothstep(0.24, 0.30, noise_at(d, 17.0, s.zyx, 7.0)), prov);
            soil = mix(soil, mix(vec3f(0.360, 0.120, 0.060), vec3f(0.460, 0.205, 0.090), smoothstep(-0.2, 0.3, stand2)), ember * 0.85);
            var stone = mix(schist * 0.85, mix(vec3f(0.620, 0.580, 0.500), vec3f(0.440, 0.405, 0.350), bed(y, 45.0, run, 4.0)), max(lime, 0.35));
            stone = mix(stone, vec3f(0.400, 0.130, 0.062), ember);
            soil = mix(soil, stone, max(wall, max(rocky * 0.8, summit * 0.85)));
            o.soil = soil * grain;
            // Who takes the ground, from the wettest to the driest; ragged down to single stands.
            let rag = 0.16 * stand2 + 0.10 * n_fine + 0.10 * fray;
            let forest = smoothstep(0.60, 0.70, water + rag) * (1.0 - 0.75 * clay);
            let maquis = smoothstep(0.40, 0.50, water + 0.8 * rag - 0.05 * lime) * (1.0 - forest);
            let gold = clay * (1.0 - forest) * smoothstep(0.72, 0.50, water + 0.4 * rag);
            let low = (1.0 - forest) * (1.0 - maquis) * (1.0 - gold);
            // Fires: black, then green again, then as if nothing had been.
            let fire = burns(d, s) * vec2f(max(forest, maquis), 1.0);
            let fresh = fire.x * smoothstep(0.40, 0.20, fire.y);
            let young = fire.x * smoothstep(0.75, 0.45, fire.y) * (1.0 - fresh);
            let open = (1.0 - wall) * (1.0 - 0.85 * rocky) * (1.0 - 0.95 * summit) * (1.0 - dry_bed);
            // Pines by the sea and on the poor ground, holm oaks inland, deciduous oaks and cedars
            // up where it still rains.
            let pine = smoothstep(-0.10, 0.12, noise_at(d, 33.0, s.yxz, 8.0) + 0.5 * coast - 0.15 * lush + select(0.0, 0.10, prov));
            let cool = smoothstep(0.075, 0.140, p.e + 0.02 * stand);
            var canopy = mix(vec3f(0.046, 0.066, 0.027), vec3f(0.082, 0.112, 0.036), pine);
            canopy = mix(canopy, mix(vec3f(0.072, 0.108, 0.034), vec3f(0.036, 0.062, 0.040), smoothstep(-0.05, 0.15, stand)), cool);
            let olive = vec3f(0.150, 0.165, 0.098);
            // Lone oaks over the grass, olives on the stony slopes.
            let dots = mix(0.30, smoothstep(0.10, 0.30, noise_at(d, 5200.0, s.zyx, 4.0) + 0.2 * stand2), seen(1.0 / 5200.0));
            let groves = smoothstep(0.02, 0.22, stand2 + 0.5 * n_mid) * low;
            let gallery = near_bed * smoothstep(-0.2, 0.05, stand2 + 0.1);
            let trees = max(max(forest * 0.93, gallery * 0.8), max(gold * dots * 0.42, groves * 0.40)) * open * (1.0 - fresh) * (1.0 - 0.7 * young);
            o.trees = trees;
            o.forest = trees;
            o.wood = mix(mix(canopy, olive, groves * (1.0 - forest)), vec3f(0.080, 0.125, 0.036), gallery * 0.7) * grain;
            // Under and between them.
            let heath = mix(mix(vec3f(0.060, 0.074, 0.035), vec3f(0.096, 0.102, 0.050), smoothstep(-0.2, 0.3, stand2)), vec3f(0.125, 0.150, 0.044), young);
            let thyme = mix(vec3f(0.235, 0.195, 0.148), vec3f(0.168, 0.155, 0.112), smoothstep(-0.15, 0.25, stand2 + 0.3 * n_mid));
            let straw = mix(vec3f(0.500, 0.330, 0.170), vec3f(0.380, 0.265, 0.140), smoothstep(-0.2, 0.3, stand + 0.4 * n_fine));
            // Broom and lavender in flower, by whole hillsides.
            let bloom = smoothstep(0.15, 0.25, noise_at(d, 130.0, s.xyz + 9.0, 8.0) + 0.10 * fray) * low * lime * select(1.0, smoothstep(0.008, 0.02, p.e), prov);
            let gorse = smoothstep(0.19, 0.29, noise_at(d, 170.0, s.zyx + 5.0, 8.0) + 0.10 * fray) * max(maquis, young);
            var herb = heath * max(maquis, max(forest, young)) + thyme * low + straw * gold;
            herb /= max(max(maquis, max(forest, young)) + low + gold, 0.5);
            herb = mix(herb, vec3f(0.225, 0.160, 0.330), bloom * 0.80);
            herb = mix(herb, vec3f(0.420, 0.330, 0.045), gorse * 0.55);
            o.herb = herb * grain;
            let tuft = mix(0.5, smoothstep(-0.12, 0.20, noise_at(d, 3300.0, s.yzx, 5.0) + 0.3 * stand2), seen(1.0 / 3300.0));
            o.sward = max(max(maquis * 0.92, gold * 0.93), max(max(low * mix(0.25, 0.78, tuft), bloom * 0.80), max(forest * 0.75, gallery * 0.8))) * open;
            o.soil = mix(o.soil, vec3f(0.060, 0.050, 0.043), fresh * 0.75);
            o.sward *= 1.0 - 0.85 * fresh;
            o.grass = o.sward;
            // Lagoons behind the beaches: blue, or pink where the salt gathers.
            let lag = salt_lakes(d, s, 150.0, 0.16, 0.18) * smoothstep(0.0050, 0.0025, p.e) * flat_g * (1.0 - wall) * smoothstep(0.06, 0.01, z) * select(1.0, 0.0, prov);
            o.pond = smoothstep(0.42, 0.58, lag.x * smoothstep(0.0002, 0.0005, p.e));
            let brine = smoothstep(0.02, 0.14, noise_at(d, 210.0, s.xzy, 5.0));
            own_pool = vec4f(1.0, mix(vec3f(0.040, 0.145, 0.165), vec3f(0.400, 0.170, 0.180), brine * 0.85));
            o.soil = mix(o.soil, vec3f(0.620, 0.570, 0.490), lag.y * 0.5 * (1.0 - o.pond));
            o.trees *= 1.0 - lag.y;
            o.forest = o.trees;
            own_wall = max(rocky * 0.6, max(wall * 0.9, summit * 0.5));
            // The ground view reads who lives here: grass, garrigue, maquis, woods, then lavender.
            own_damp = (0.10 * gold + 0.35 * low + 0.60 * max(maquis, young * (1.0 - forest)) + 0.90 * forest) * open;
            own_damp = mix(own_damp, 0.98, gallery * open);
            own_damp = mix(own_damp, 1.35, smoothstep(0.35, 0.65, bloom) * open);
            own_damp *= 1.0 - 0.9 * fresh;
        }
        case GULLIED: {
            // High prairie cut to pieces: hills of bare clay in even stripes, not a plant on them.
            let k = eaten(d, s);
            let deep = smoothstep(0.25, 0.75, k) * (1.0 - 0.4 * rocky);
            let country = noise_at(d, 4.4, s.xzy, 8.0) + 0.1 * stand;
            let level = p.e * TALL + z * 150.0 + 120.0 * n_big;
            let mix_ = (0.20 * bed(level, 230.0, run, 11.0) + 0.50 * bed(level, 44.0, run, 13.0) + 0.30 * bed(level, 13.0, run, 17.0) - 0.5) * 1.35 + 0.5;
            // Three families of clays, one country to each.
            let grey = ramp(mix_ * 1.2 - 0.1, vec3f(0.180, 0.150, 0.150), vec3f(0.400, 0.330, 0.275), vec3f(0.590, 0.535, 0.460), vec3f(0.420, 0.205, 0.150));
            let rose = ramp(mix_ * 1.2 - 0.1, vec3f(0.300, 0.105, 0.080), vec3f(0.500, 0.260, 0.190), vec3f(0.620, 0.480, 0.380), vec3f(0.330, 0.215, 0.235));
            let gold = ramp(mix_ * 1.2 - 0.1, vec3f(0.400, 0.170, 0.075), vec3f(0.570, 0.390, 0.185), vec3f(0.620, 0.525, 0.370), vec3f(0.330, 0.140, 0.100));
            var clay = mix(mix(grey, rose, smoothstep(-0.10, 0.0, country)), gold, smoothstep(0.10, 0.20, country));
            // Shade gathers in the ravines, crests bleach.
            clay *= mix(1.0, 0.62 + 0.62 * smoothstep(0.15, 0.80, z), deep);
            var turf = mix(vec3f(0.380, 0.265, 0.150), vec3f(0.290, 0.190, 0.125), smoothstep(-0.2, 0.3, stand));
            turf = mix(turf, vec3f(0.480, 0.390, 0.280), dry_bed * 0.7);
            o.soil = mix(turf, clay, max(deep, rocky * 0.8)) * grain;
            // Wash plains between the hills, white with dry mud.
            let wash = deep * smoothstep(0.30, 0.16, z) * seen(1.0 / 6000.0);
            o.soil = mix(o.soil, vec3f(0.560, 0.490, 0.405) * grain, wash * 0.6);
            let plain = (1.0 - deep) * (1.0 - 0.8 * rocky);
            o.herb = mix(vec3f(0.300, 0.190, 0.108), vec3f(0.180, 0.150, 0.082), smoothstep(-0.15, 0.3, stand2 + 0.6 * (damp - 0.45))) * grain;
            o.sward = max(plain * mix(0.62, 0.90, lush), near_bed * 0.35 * (1.0 - rocky));
            o.trees = max(plain * lush * smoothstep(0.10, 0.32, stand2) * 0.5, deep * near_bed * smoothstep(0.10, 0.32, stand2) * 0.35) * (1.0 - rocky);
            o.wood = vec3f(0.075, 0.092, 0.042) * grain;
            own_wall = rocky * 0.4;
            own_damp = max(plain * mix(0.3, 0.75, lush), near_bed * 0.5);
        }
        case FLESHY: {
            // Fat plants of every colour: jade, blue grey, wine red where the sun is hardest,
            // whole plains in flower; cactus woods between them.
            let dome = smoothstep(0.02, 0.10, z - 0.55 * hills(d, s));
            let quilt = noise_at(d, 28.0, s.yzx, 9.0);
            let quilt2 = noise_at(d, 150.0, s.xzy, 8.0);
            var soil = ramp(0.45 + 0.9 * n_big + 0.4 * stand, vec3f(0.360, 0.190, 0.105), vec3f(0.480, 0.310, 0.180), vec3f(0.560, 0.430, 0.290), vec3f(0.490, 0.375, 0.300));
            soil = mix(soil, vec3f(0.600, 0.530, 0.430), dry_bed * 0.8);
            let pan = salt_lakes(d, s, 30.0, 0.24, 0.40) * flat_g;
            soil = mix(soil, vec3f(0.700, 0.665, 0.620), pan.x);
            let granite = mix(vec3f(0.430, 0.335, 0.275), vec3f(0.270, 0.215, 0.185), smoothstep(-0.2, 0.3, n_fine + 0.6 * fray));
            soil = mix(soil, granite, max(rocky * 0.75, dome));
            o.soil = soil * grain;
            var pad = mix(vec3f(0.150, 0.225, 0.120), vec3f(0.215, 0.300, 0.245), smoothstep(-0.06, 0.08, quilt + 0.2 * stand2));
            pad = mix(pad, vec3f(0.255, 0.265, 0.110), smoothstep(0.08, 0.18, quilt2) * 0.75);
            // Red where they are short of water: the driest ground, the shores of the salt.
            let thirst = max(smoothstep(0.42, 0.22, damp + 0.18 * quilt2 + 0.1 * stand), pan.y);
            pad = mix(pad, mix(vec3f(0.365, 0.085, 0.070), vec3f(0.430, 0.165, 0.085), smoothstep(-0.2, 0.3, stand2)), thirst * 0.80);
            let flower = smoothstep(0.13, 0.22, noise_at(d, 75.0, s.zxy + 4.0, 9.0) + 0.12 * fray) * (1.0 - thirst);
            let which = noise_at(d, 14.0, s.yxz, 4.0);
            pad = mix(pad, mix(vec3f(0.520, 0.105, 0.300), vec3f(0.600, 0.360, 0.050), smoothstep(-0.02, 0.06, which)), flower * 0.72);
            o.herb = pad * grain;
            // Cushions in spots, bare rings between.
            let spot = mix(0.62, smoothstep(-0.16, 0.10, noise_at(d, 2400.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 2400.0));
            let clear = (1.0 - pan.x) * (1.0 - dome) * (1.0 - 0.7 * rocky) * (1.0 - 0.8 * dry_bed);
            o.sward = mix(0.45, 0.95, smoothstep(0.20, 0.55, damp + 0.2 * stand)) * spot * clear;
            let wood = smoothstep(0.42, 0.56, damp + 0.22 * stand + 0.12 * stand2);
            o.trees = max(wood * 0.72, near_bed * smoothstep(-0.05, 0.2, stand2) * 0.5) * clear;
            o.wood = mix(vec3f(0.066, 0.108, 0.052), vec3f(0.095, 0.135, 0.085), smoothstep(-0.1, 0.1, quilt)) * grain;
            own_wall = max(rocky * 0.5, dome * 0.9);
            own_damp = (0.38 + 0.62 * wood) * clear;
            own_damp = mix(own_damp, 1.35, smoothstep(0.4, 0.7, flower) * clear);
        }
        case STRIPED: {
            // Old sea beds folded, then cut: stripes of every colour from one horizon to the other.
            let n = contour(d, 6.0, s.yzx) * 9.0;
            let k = floor(n);
            // The great beds, then those inside them, each finer than the last.
            let a = draw(k, 21.0);
            let t = n - k;
            let near2 = seen(0.030);
            let j = floor(t * 4.0);
            let a2 = draw(k * 4.0 + j, 23.0);
            let u2 = contour(d, 850.0, s.zxy) * 13.0;
            // (From orbit, the edges of the great beds.)
            let high_ = mix(0.5, draw(k * 24.0 + floor(t * 24.0), 33.0), seen(0.0035));
            let a3 = mix(high_, draw(floor(u2), 27.0), seen(0.00040));
            let u3 = u2 * 6.0;
            let a4 = mix(mix(0.5, draw(k * 170.0 + floor(t * 170.0), 35.0), seen(0.0006)), draw(floor(u3), 29.0), seen(0.00008));
            let tone = 0.5 + 1.35 * (0.26 * a + 0.20 * mix(0.5, a2, near2) + 0.36 * a3 + 0.18 * a4 - 0.5);
            var stone = ramp(tone * 1.7 - 0.35, vec3f(0.270, 0.075, 0.048), vec3f(0.510, 0.190, 0.095), vec3f(0.640, 0.480, 0.320), vec3f(0.440, 0.300, 0.245));
            // Here and there a bed of green or violet marl.
            stone = mix(stone, vec3f(0.290, 0.310, 0.225), step(0.88, a3) * seen(0.0004) * 0.75);
            stone = mix(stone, vec3f(0.300, 0.165, 0.205), step(a3, 0.08) * seen(0.0004) * 0.70);
            // A dark joint on top of each.
            stone *= 1.0 - 0.35 * smoothstep(0.86, 0.97, fract(t * 4.0)) * seen(0.010);
            // Sand and dust over the flats.
            let dust = smoothstep(0.12, 0.40, noise_at(d, 11.0, s.xzy, 9.0) + 0.12 * stand2) * flat_g * (1.0 - wall);
            stone = mix(stone, mix(vec3f(0.560, 0.350, 0.215), vec3f(0.600, 0.450, 0.310), smoothstep(-0.2, 0.3, stand)), dust * 0.70);
            stone = mix(stone, vec3f(0.590, 0.460, 0.330), dry_bed * 0.7);
            o.soil = stone * grain;
            o.herb = mix(vec3f(0.245, 0.215, 0.110), vec3f(0.340, 0.265, 0.125), smoothstep(-0.2, 0.3, n_mid)) * grain;
            // Plants follow the soft beds: stripes too.
            let soft = mix(0.45, smoothstep(0.35, 0.65, a3), seen(0.00040));
            o.sward = max(soft * mix(0.18, 0.62, lush), max(dust * 0.30, near_bed * 0.5)) * (1.0 - wall) * (1.0 - 0.7 * rocky);
            o.trees = max(lush * soft * smoothstep(-0.05, 0.22, stand2) * 0.62, near_bed * smoothstep(0.0, 0.25, stand2) * 0.5) * (1.0 - wall) * (1.0 - rocky);
            o.wood = vec3f(0.076, 0.092, 0.042) * grain;
            own_wall = max(rocky * 0.3, wall * 0.9);
            own_damp = max(max(lush * 0.7, near_bed * 0.8), 0.14) * (1.0 - wall);
        }
        case VIOLET: {
            // Ground stained by iron and quartz: lilac sand, violet rock, white veins that run for
            // days, craters lined with crystals.
            let o_ = geodes(d, s);
            let hue = 0.45 + 0.9 * noise_at(d, 4.6, s.xzy, 9.0) + 0.35 * stand;
            var soil = ramp(hue, vec3f(0.185, 0.105, 0.240), vec3f(0.330, 0.205, 0.400), vec3f(0.500, 0.365, 0.540), vec3f(0.600, 0.480, 0.560));
            soil = mix(soil, vec3f(0.400, 0.235, 0.270), smoothstep(0.02, 0.30, n_big + 0.4 * stand2) * 0.45);
            soil = mix(soil, vec3f(0.640, 0.565, 0.640), dry_bed * 0.75);
            let hard = max(rocky * 0.85, smoothstep(0.10, 0.22, noise_at(d, 21.0, s.zyx, 9.0)) * 0.7);
            let stone = mix(vec3f(0.115, 0.066, 0.155), vec3f(0.215, 0.130, 0.270), smoothstep(-0.2, 0.3, n_fine + stand2));
            soil = mix(soil, stone, hard);
            // Veins of milky quartz, crossing, thinner and thinner.
            var vein = 0.0;
            var f = 24.0;
            for (var i = 0; i < 4; i++) {
                let v = seen(0.10 / f);
                if (v <= 0.0) { break; }
                let q = d * f + s.yxz + f32(i) * 3.3;
                let l = abs(noise_at(d, f, s.yxz + f32(i) * 3.3, 7.0));
                let w = 0.016 * smoothstep(-0.3, 0.6, snoise(q * 0.6));
                vein = max(vein, (1.0 - smoothstep(w * 0.6, w, l)) * v);
                f *= 4.7;
            }
            soil = mix(soil, vec3f(0.660, 0.590, 0.690), vein * 0.75);
            // The geodes: grey bark, a white band, violet points inside.
            let gem = mix(vec3f(0.190, 0.060, 0.330), vec3f(0.380, 0.190, 0.560), smoothstep(-0.15, 0.25, noise_at(d, 5200.0, s, 5.0) + 0.5 * stand2));
            soil = mix(soil, vec3f(0.265, 0.225, 0.270), o_.x * 0.8);
            soil = mix(soil, vec3f(0.690, 0.630, 0.710), smoothstep(0.25, 0.7, o_.x) * smoothstep(0.02, 0.4, o_.y) * 0.8);
            soil = mix(soil, gem, o_.y * 0.9);
            o.soil = soil * grain;
            // Plum and silver scrub.
            let clear = (1.0 - o_.y) * (1.0 - 0.8 * hard) * (1.0 - vein);
            o.herb = mix(vec3f(0.225, 0.135, 0.240), vec3f(0.290, 0.265, 0.290), smoothstep(-0.15, 0.3, stand2 + 0.3 * n_mid)) * grain;
            o.sward = mix(0.20, 0.75, lush) * smoothstep(-0.25, 0.15, stand2 + 0.3 * stand) * clear;
            o.trees = max(lush * smoothstep(-0.05, 0.2, stand2) * 0.68, near_bed * smoothstep(0.0, 0.2, stand2) * 0.5) * clear;
            o.wood = mix(vec3f(0.105, 0.052, 0.125), vec3f(0.150, 0.070, 0.110), smoothstep(-0.1, 0.2, stand)) * grain;
            own_wall = max(hard * 0.55, vein * 0.5);
            own_damp = (0.15 + 0.7 * lush) * clear;
            // Crystals stand in the craters and along the veins.
            own_damp = mix(own_damp, 1.35, max(smoothstep(0.35, 0.7, o_.y), smoothstep(0.4, 0.7, vein)));
        }
        case YOUNG: {
            // Barely cooled: black flows on rusty plains, cones in rows, and the first life, mats
            // of microbes round every warm pool.
            let c = cones(d, s);
            let l = flows(d, s);
            let lava = smoothstep(-0.095, -0.078, l.x + 0.03 * stand2);
            let new_ = smoothstep(0.35, 0.65, l.y + 0.2 * stand);
            let rope = 0.5 + 0.5 * sin(l.x * 240.0 + 4.0 * stand2);
            var plain = ramp(0.42 + 0.9 * noise_at(d, 5.4, s.zxy, 9.0) + 0.3 * stand, vec3f(0.095, 0.070, 0.060), vec3f(0.175, 0.090, 0.060), vec3f(0.245, 0.125, 0.074), vec3f(0.190, 0.155, 0.120));
            plain = mix(plain, vec3f(0.080, 0.068, 0.064), rocky * 0.7);
            plain = mix(plain, vec3f(0.105, 0.090, 0.082), dry_bed * 0.6);
            var crust = mix(vec3f(0.030, 0.027, 0.028), vec3f(0.066, 0.058, 0.057), rope * 0.6 + 0.4 * smoothstep(-0.2, 0.3, n_fine));
            crust = mix(vec3f(0.115, 0.072, 0.055) * (0.8 + 0.5 * rope), crust, new_);
            var soil = mix(plain, crust, lava);
            // Cinders, red round the craters, yellow with sulphur.
            let ash = smoothstep(0.02, 0.16, c.x);
            soil = mix(soil, mix(vec3f(0.070, 0.056, 0.054), vec3f(0.235, 0.075, 0.042), smoothstep(0.35, 0.75, c.x + 0.3 * stand2)), ash);
            soil = mix(soil, vec3f(0.500, 0.400, 0.080), c.y * smoothstep(-0.1, 0.2, stand2 + 0.2 * n_fine) * 0.7);
            // Warm pools, each ringed by its mats: blue eye, green, orange, rust.
            let hot = smoothstep(0.10, -0.12, abs(noise_at(d, 6.0, s.zyx, 6.0)) - 0.05 + 0.10 * stand);
            let w = round_pools(d, s, 95.0, 0.10 + 0.34 * hot);
            let can = flat_g * (1.0 - ash) * (1.0 - lava * new_);
            let x = w.x + 0.14 * stand2 + 0.10 * n_fine;
            o.pond = (1.0 - smoothstep(0.62, 0.66, x)) * can;
            own_pool = vec4f(1.0, mix(mix(vec3f(0.070, 0.220, 0.120), vec3f(0.200, 0.190, 0.040), smoothstep(0.42, 0.62, x)), vec3f(0.018, 0.150, 0.190), smoothstep(0.46, 0.22, x)));
            let ring = (1.0 - smoothstep(1.35, 1.95, x)) * can;
            var mat_ = ramp((x - 0.62) * 1.05, vec3f(0.300, 0.220, 0.035), vec3f(0.340, 0.125, 0.026), vec3f(0.200, 0.062, 0.028), vec3f(0.120, 0.090, 0.038));
            soil = mix(soil, mat_, ring * 0.85);
            o.soil = soil * grain;
            // Green films in the damp lowlands, over whole countries.
            let film = smoothstep(0.32, 0.54, damp + 0.18 * stand + 0.14 * stand2 + 0.35 * near_bed) * (1.0 - ring) * (1.0 - ash) * (1.0 - lava * mix(0.60, 0.97, new_)) * (1.0 - 0.7 * rocky);
            o.herb = mix(mix(vec3f(0.062, 0.080, 0.034), vec3f(0.112, 0.108, 0.044), smoothstep(-0.15, 0.25, stand2)), vec3f(0.215, 0.120, 0.045), smoothstep(0.08, 0.28, noise_at(d, 120.0, s.yxz, 8.0)) * 0.7) * grain;
            o.sward = film * 0.88;
            o.wood = vec3f(0.115, 0.108, 0.056) * grain;
            o.trees = film * smoothstep(0.18, 0.34, stand2 + 0.3 * n_mid) * 0.35;
            own_wall = max(rocky * 0.4, ash * 0.4);
            // Lava, cones, steaming ground, mats.
            own_damp = mix(film * 0.7, 1.35, smoothstep(0.3, 0.8, ring));
            own_damp *= 1.0 - max(ash, lava * new_);
        }
        case FOSSIL: {
            // The floor of a sea long gone: rings of pink reef over chalk basins, terraces of
            // shells, brain corals wide as counties.
            let r = old_reefs(d, s, 15.0, 0.44);
            let n = contour(d, 420.0, s.zxy);
            let shelf = smoothstep(0.0, 0.02, n);
            // Meanders of coral, at every size.
            var maze = 0.0;
            var sum = 0.0;
            var f = 260.0;
            var k = 1.0;
            for (var i = 0; i < 4; i++) {
                let v = seen(0.45 / f);
                if (v <= 0.0) { break; }
                let q = d * f + s.yzx + f32(i) * 2.9;
                maze += k * v * (smoothstep(0.05, 0.22, abs(snoise(q + warp3(q * 0.6) * 0.45))) - 0.62);
                f *= 6.0;
                k *= 0.8;
            }
            let hue = 0.45 + 0.9 * noise_at(d, 5.2, s.xzy, 9.0) + 0.3 * stand;
            let coral = ramp(hue, vec3f(0.470, 0.175, 0.140), vec3f(0.580, 0.285, 0.215), vec3f(0.640, 0.430, 0.330), vec3f(0.660, 0.530, 0.430));
            let marl = mix(vec3f(0.540, 0.400, 0.320), vec3f(0.430, 0.265, 0.215), smoothstep(-0.2, 0.3, stand));
            let chalk = mix(vec3f(0.690, 0.650, 0.580), vec3f(0.560, 0.545, 0.500), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine));
            var soil = mix(marl, coral, max(shelf * 0.75, 0.25));
            // White where the lagoons lay, whole countries of it.
            let sea_bed = smoothstep(0.03, 0.10, noise_at(d, 6.0, s.zxy, 11.0) + 0.05 * stand2);
            soil = mix(soil, chalk, max(max(r.y * 0.85, sea_bed * 0.72 * (1.0 - 0.5 * shelf)), salt_lakes(d, s, 40.0, 0.28, 0.30).x * flat_g * (1.0 - shelf)));
            soil = mix(soil, mix(coral, vec3f(0.680, 0.500, 0.400), 0.45), r.x * 0.9);
            // Dark weathered heads, pale grooves.
            soil *= 1.0 + 0.42 * maze * mix(0.35, 1.0, max(shelf, r.x)) * (1.0 - 0.8 * r.y);
            // Purple and ochre algae turned to stone.
            soil = mix(soil, vec3f(0.350, 0.200, 0.250), smoothstep(0.14, 0.30, noise_at(d, 60.0, s.zyx, 8.0)) * 0.55 * (1.0 - r.y));
            soil = mix(soil, vec3f(0.640, 0.570, 0.470), dry_bed * 0.7);
            soil = mix(soil, mix(vec3f(0.620, 0.480, 0.390), vec3f(0.400, 0.245, 0.200), bed(y, 38.0, run, 31.0)), max(wall, rocky * 0.7));
            o.soil = soil * grain;
            // Salt bushes and grey grass in the hollows.
            let clear = (1.0 - wall) * (1.0 - 0.8 * rocky) * (1.0 - 0.8 * r.y) * (1.0 - r.x);
            o.herb = mix(vec3f(0.230, 0.235, 0.130), vec3f(0.355, 0.285, 0.170), smoothstep(-0.2, 0.3, stand2)) * grain;
            o.sward = max(mix(0.10, 0.66, lush) * smoothstep(-0.2, 0.2, stand2 + 0.3 * stand), near_bed * 0.45) * clear;
            o.trees = max(lush * smoothstep(0.0, 0.25, stand2) * 0.52, near_bed * smoothstep(0.0, 0.25, stand2) * 0.45) * clear;
            o.wood = vec3f(0.100, 0.118, 0.052) * grain;
            own_wall = max(rocky * 0.5, wall * 0.9);
            own_damp = max(lush * 0.7, near_bed * 0.7) * clear;
            // Corals still stand on the rims and the shelves.
            own_damp = mix(own_damp, 1.35, smoothstep(0.35, 0.6, max(r.x, 0.75 * shelf * smoothstep(-0.05, 0.15, stand2))) * (1.0 - wall));
        }
        default: {}
    }
    let plains = usual_plains(b);
    o.soil *= own_tint(g.v[9].rgb, plains[0]);
    let leaf = own_tint(g.v[10].rgb, plains[1]);
    o.herb *= leaf;
    o.wood *= leaf;
    // The palest ground keeps some body in full sun.
    o.soil = sat(o.soil, 1.16) * (select(0.86, 0.98, b == FOSSIL) / (1.0 + max(luma(o.soil) - 0.16, 0.0) * 1.7));
    o.herb = sat(o.herb, 1.12) * (0.85 / (1.0 + max(luma(o.herb) - 0.14, 0.0) * 1.7));
    o.grass = o.sward;
    o.forest = o.trees;
    return o;
}

// ---------------------------------------------------------------- their seas

fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let near = exp(-depth / 0.004);
    let shelf = exp(-depth / 0.02);
    let fine = noise_at(d, 1900.0, s.zyx, 9.0) * seen(1.0 / 1900.0);
    let bar = noise_at(d, 260.0, s, 9.0);
    var col = col0;
    var make = vec4f(0.0);
    switch (b) {
        case MIDSEA, PROVENCE: {
            // Clear, poor water: ink over the deeps, then blue, then green glass over pale sand,
            // with dark meadows of seagrass down to forty metres.
            let drift = swirl(d, 7.0, s.yzx);
            col = mix(vec3f(0.0060, 0.0300, 0.0900), vec3f(0.0085, 0.0430, 0.1150), smoothstep(-0.7, 0.9, drift));
            col = mix(col, vec3f(0.0120, 0.0850, 0.1650), exp(-depth / 0.017) * 0.85);
            col = mix(col, vec3f(0.0300, 0.2050, 0.2550), exp(-depth / 0.0052) * 0.85);
            let sand = mix(vec3f(0.1300, 0.3700, 0.3500), vec3f(0.2600, 0.4700, 0.3950), smoothstep(-0.1, 0.3, bar));
            col = mix(col, sand, exp(-depth / 0.0014) * 0.85);
            let bed_ = smoothstep(-0.10, 0.02, noise_at(d, 420.0, s.zxy, 9.0) + 0.25 * bar - 0.05) * smoothstep(0.0004, 0.0009, depth) * smoothstep(0.0036, 0.0020, depth);
            // Lanes of sand through the meadows.
            let lane = smoothstep(0.03, 0.08, abs(noise_at(d, 900.0, s.yxz, 5.0)));
            let meadow = bed_ * mix(0.75, lane, seen(1.0 / 900.0));
            col = mix(col, vec3f(0.0090, 0.0620, 0.0700), meadow * 0.82);
            // Rocks awash at the foot of the cliffs.
            let reef = smoothstep(0.16, 0.24, noise_at(d, 1500.0, s.xzy, 6.0)) * smoothstep(0.0009, 0.0002, depth) * seen(1.0 / 1500.0);
            col = mix(col, vec3f(0.0800, 0.0900, 0.0600), reef * 0.7);
            if (b == PROVENCE) {
                // Emerald over white pebbles in the creeks.
                col = mix(col, vec3f(0.0550, 0.3300, 0.2900), exp(-depth / 0.00055) * 0.55 * (1.0 - meadow));
            }
            make.x = meadow;
        }
        case FOGLAND: {
            // Cold water welling up along the coast, thick with plankton.
            let bloom = smoothstep(-0.05, 0.35, swirl(d, 13.0, s) + 0.35 * swirl(d, 90.0, s.zxy) + 0.40 * exp(-depth / 0.05) - 0.15);
            col = mix(sat(col, 0.65) * 0.85, vec3f(0.030, 0.105, 0.085), bloom * 0.62);
            col = mix(col, vec3f(0.105, 0.150, 0.100), near * smoothstep(-0.2, 0.3, bar) * 0.6);
            let weed = smoothstep(0.02, 0.18, bar + 0.4 * fine) * smoothstep(0.0003, 0.0007, depth) * smoothstep(0.0022, 0.0012, depth);
            col = mix(col, vec3f(0.040, 0.038, 0.014), weed * 0.7);
            make.x = weed;
        }
        case YOUNG: {
            // Water full of iron: green, and red where the first oxygen meets it.
            let plume = swirl(d, 9.0, s) + 0.4 * swirl(d, 70.0, s.yzx);
            col = mix(vec3f(0.012, 0.062, 0.050), vec3f(0.030, 0.115, 0.070), smoothstep(-0.3, 0.35, plume));
            col = mix(col, vec3f(0.070, 0.190, 0.110), shelf * 0.7);
            let rust = smoothstep(0.0, 0.35, plume + 0.65 * exp(-depth / 0.007) - 0.22 + 0.2 * bar);
            col = mix(col, vec3f(0.250, 0.085, 0.032), rust * 0.60 * (0.35 + 0.65 * shelf));
            let domes = smoothstep(0.10, 0.20, noise_at(d, 2100.0, s.xzy, 5.0)) * smoothstep(0.0010, 0.0004, depth) * seen(1.0 / 2100.0);
            col = mix(col, vec3f(0.125, 0.095, 0.052), domes * 0.8);
            make.x = domes;
        }
        case FOSSIL: {
            // The last living reefs, round what is left of the sea.
            let q = d * 700.0 + s.yzx;
            let maze = smoothstep(0.05, 0.25, abs(snoise(q + warp3(q * 0.6) * 0.45)));
            let bank = exp(-depth / 0.007) * smoothstep(-0.35, 0.15, bar + 0.1);
            col = mix(col, vec3f(0.050, 0.310, 0.330), exp(-depth / 0.012) * 0.6);
            col = mix(col, vec3f(0.180, 0.480, 0.430), bank * 0.75);
            let reef = bank * mix(0.4, maze, seen(1.0 / 700.0)) * smoothstep(-0.05, 0.2, bar);
            col = mix(col, mix(vec3f(0.300, 0.145, 0.130), vec3f(0.230, 0.200, 0.090), smoothstep(-0.1, 0.2, fine)), reef * 0.62);
            make.x = reef;
        }
        default: {
            // Shallow seas of dry countries: green over the sand, clouded by the colour of the land.
            var mud = g.v[9].rgb;
            if (b == FLESHY) { mud = vec3f(0.42, 0.36, 0.24); }
            if (b == VIOLET) { mud = vec3f(0.36, 0.27, 0.44); }
            let plume = smoothstep(-0.25, 0.35, swirl(d, 26.0, s) + 0.25 * bar) * exp(-depth / 0.011);
            col = mix(sat(col, 0.9) * 0.85, vec3f(0.040, 0.185, 0.195), exp(-depth / 0.016) * 0.65);
            col = mix(col, vec3f(0.130, 0.330, 0.290), exp(-depth / 0.0030) * smoothstep(-0.3, 0.3, bar) * 0.7);
            col = mix(col, mud * 0.62, plume * 0.55);
            make.x = plume;
        }
    }
    gr_make = make;
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
