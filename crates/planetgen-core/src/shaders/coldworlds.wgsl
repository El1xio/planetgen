// The cold lands of one landscape each (Preset::biota 59 to 66): peaks of ice, crevasses,
// travertine; the boreal forest, the snows, the high tablelands, the wooded dunes, the fjords.
// Appended to landforms.wgsl.
//
// Most of their ground lies under snow, which generate.wgsl lays over what is given here; only
// where `own_ice` says so does the ice under it stay bare (living_source in generate.rs).

const PEAKS: i32 = 59;
const CRACKS: i32 = 60;
const SPRINGS: i32 = 61;
const BOREAL: i32 = 62;
const SNOWS: i32 = 63;
const HIGHLAND: i32 = 64;
const DUNEWOOD: i32 = 65;
const FJORDS: i32 = 66;

// Bare ice, swept clean by the wind or too steep: no snow on it.
var<private> own_ice: f32 = 0.0;
// Whether the usual thaw ponds and marshes come here.
var<private> own_bog: f32 = 0.0;
// Snow that stays where the climate alone would leave none.
var<private> own_snow: f32 = 0.0;

// ---------------------------------------------------------------- what stands on the ground

// Horns and blades: ridges that fork on ridges, sharp all the way up. 0..1.
fn horns(d: vec3f, s: vec3f, first: f32) -> f32 {
    var h = 0.0;
    var sum = 0.0;
    var k = 0.5;
    var near = 1.0;
    var f = first;
    for (var i = 0; i < 6; i++) {
        let v = seen(0.7 / f);
        sum += k;
        if (v <= 0.0) { h += k * 0.35 * near; f *= 2.15; k *= 0.48; continue; }
        let q = d * f + s.zxy + f32(i) * 3.7;
        let r = 1.0 - min(abs(snoise(q + warp3(q * 0.5) * 0.25)) * 1.5, 1.0);
        let one = mix(0.35, r * r, v);
        h += k * one * near;
        near = 0.25 + 0.75 * one;
        f *= 2.15;
        k *= 0.48;
    }
    return h / sum;
}

// Cracks in a sheet that flows: sets of them side by side, across its way, wide ones and narrow.
// x: how deep, y: how near.
fn cracks(d: vec3f, s: vec3f) -> vec2f {
    let e = erg_at(d, s.yxz, 7.0);
    var o = vec2f(0.0);
    var f = 2400.0;
    var deep = 1.0;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.14 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s + f32(i) * 5.3;
        let along = q - e.b * dot(q, e.b) * 0.90;
        let n = abs(snoise(along + warp3(q * 0.23) * 0.40) + 0.12 * snoise(q * 1.7));
        let field_ = smoothstep(-0.25, 0.35, snoise(q * 0.11 + 3.0));
        let w = 0.085 * field_ * smoothstep(-0.55, 0.45, snoise(q * 0.43 + 9.0));
        o = max(o, vec2f((1.0 - smoothstep(w * 0.55, w, n)) * step(0.004, w) * deep, (1.0 - smoothstep(w, w * 4.0 + 0.02, n)) * field_) * v * smoothstep(0.0, 0.03, e.edge));
        f *= 3.1;
        deep *= 0.55;
    }
    return o;
}

// Steps built by hot water: x: height (whole steps), y: where on its tread (0 at the foot of the
// next one, 1 at its rim), z: whether there are any here.
fn terraces(d: vec3f, s: vec3f) -> vec3f {
    let here = smoothstep(-0.10, -0.01, noise_at(d, 24.0, s.xyz, 7.0) + 0.10 * noise_at(d, 210.0, s.zxy, 5.0));
    let q = d * 1500.0 + s.zxy;
    let n = fbm_f(q + warp3(q * 0.7) * 0.30, octaves_for(1500.0, max_freq(), 2.1, 6.0), 2.1, 0.42) * 15.0 + 8.0;
    let k = floor(n);
    return vec3f(k, 1.0 - (n - k), here * seen(1.0 / 6000.0));
}

// Backs left by the ice, one behind the other, all one way. x: height, y: how low between them.
fn drumlins(d: vec3f, s: vec3f) -> vec2f {
    let v = seen(0.5 / 3600.0);
    if (v <= 0.0) { return vec2f(0.0); }
    let e = erg_at(d, s.yxz, 5.0);
    let q = d * 3600.0 + s;
    let along = q - e.b * dot(q, e.b) * 0.82;
    let n = snoise(along + warp3(q * 0.09) * 0.55) + 0.32 * snoise(along * 2.3 + 5.0);
    let edge = smoothstep(0.01, 0.10, e.edge);
    return vec2f(smoothstep(-0.10, 0.85, n), smoothstep(-0.34, -0.50, n)) * v * edge;
}

// Old mountains worn round. 0..1.
fn fells(d: vec3f, s: vec3f) -> f32 {
    let v = seen(0.5 / 420.0);
    let where_ = smoothstep(0.00, 0.20, noise_at(d, 16.0, s.zxy, 5.0));
    return smoothstep(0.02, 0.52, noise_at(d, 420.0, s.yzx, 4.0)) * where_ * v;
}

// Drifts: snow heaped by the wind in long backs. 0..1.
fn drifts(d: vec3f, s: vec3f) -> f32 {
    let v = seen(1.0 / 7200.0);
    if (v <= 0.0) { return 0.0; }
    let e = erg_at(d, s.yxz, 9.0);
    let h = dune_row(d, e.a, e.b, 7200.0, 0.66, 3.4, 0.9, s);
    let k = dune_row(d, e.a, e.b, 29000.0, 0.70, 3.0, 0.8, s.zxy) * seen(1.0 / 29000.0);
    return (0.74 * h + 0.26 * k) * v * smoothstep(0.0, 0.08, e.edge);
}

// Dunes that woods hold in place. x: height, y: how far from the edge of their country.
fn old_dunes(d: vec3f, s: vec3f) -> vec2f {
    let v = seen(1.0 / 4600.0);
    if (v <= 0.0) { return vec2f(0.0); }
    let e = erg_at(d, s.yxz, 8.0);
    let h = dune_height(d, e, 4600.0, s);
    let k = dune_height(d, e, 17000.0, s + 7.3) * seen(1.0 / 17000.0);
    return vec2f((0.74 * h + 0.26 * k) * smoothstep(0.0, 0.05, e.edge), e.edge) * v;
}

// Gorges sawn through a tableland by its rivers, forking. x: how deep, y: near the rim.
fn gorges(d: vec3f, s: vec3f) -> vec2f {
    var o = vec2f(0.0);
    var f = 64.0;
    var deep = 1.0;
    var w = 0.017;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.10 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 5.9;
        let n = abs(fbm_f(q + warp3(q * 0.8) * 0.35 + warp3(q * 9.0) * 0.030, octaves_for(f, max_freq(), 2.1, 8.0), 2.1, 0.44));
        // The lesser ones in some countries only.
        let there = select(smoothstep(-0.02, 0.14, snoise(q * 0.19 + 9.0)), 1.0, i == 0);
        if (there <= 0.0) { f *= 4.4; deep *= 0.62; w *= 1.35; continue; }
        let a = there * w * (0.35 + 0.65 * smoothstep(-0.4, 0.5, snoise(q * 0.31 + 3.0)));
        // A wall, a bench, a wall.
        let cut = 0.55 * smoothstep(a * 2.0, a * 1.5, n) + 0.45 * smoothstep(a * 1.05, a * 0.55, n);
        o = max(o, vec2f(cut * deep, smoothstep(a * 5.0, a * 1.8, n)) * v);
        f *= 4.4;
        deep *= 0.62;
        w *= 1.35;
    }
    return o;
}

// Troughs the glaciers dug: steep sides, a flat floor, side valleys left hanging. x: how deep,
// y: where across the floor of the deepest (0 in its middle, 1 at the foot of the wall, more
// outside), z: a number along it.
fn troughs(d: vec3f, s: vec3f) -> vec3f {
    var o = vec3f(0.0, 9.0, 0.0);
    var f = 36.0;
    var deep = 1.0;
    var w = 0.055;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.12 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zyx + f32(i) * 4.7;
        let n = abs(fbm_f(q + warp3(q * 0.7) * 0.30, octaves_for(f, max_freq(), 2.1, 5.0), 2.1, 0.40));
        let a = w * (0.55 + 0.45 * smoothstep(-0.5, 0.5, snoise(q * 0.4 + 7.0)));
        let x = n / a;
        let cut = deep * v * (1.0 - smoothstep(1.0, 1.75, x) * 0.86 - smoothstep(1.75, 3.2, x) * 0.14);
        if (cut > o.x) { o = vec3f(cut, x, snoise(q * 0.9 + 11.0)); }
        f *= 3.4;
        deep *= 0.62;
        w *= 1.10;
    }
    return o;
}

fn rise(b: i32, d: vec3f, e: f32, s: vec3f) -> f32 {
    let shore = smoothstep(0.0008, 0.006, e);
    switch (b) {
        case PEAKS: {
            let range = smoothstep(-0.30, 0.06, noise_at(d, 17.0, s.zxy, 6.0));
            return (0.06 * swells(d, s) + mix(0.34, 1.0, range) * horns(d, s, 900.0)) * shore;
        }
        case CRACKS: {
            return max(0.66 + 0.24 * swells(d, s) - 0.62 * cracks(d, s).x, 0.0) * shore;
        }
        case SPRINGS: {
            let t = terraces(d, s);
            let step_ = clamp((t.x + smoothstep(1.0, 0.86, t.y)) / 15.0, 0.0, 1.0);
            return mix(0.42 * swells(d, s), step_, t.z) * shore;
        }
        case BOREAL: { return max(0.24 * drumlins(d, s).x, fells(d, s)) * shore; }
        case SNOWS: {
            let hill = smoothstep(-0.30, 0.55, noise_at(d, 760.0, s.zxy, 4.0)) * seen(0.5 / 760.0);
            let range = smoothstep(-0.16, 0.08, noise_at(d, 15.0, s.zxy, 6.0));
            return max(0.17 * hill + 0.11 * drifts(d, s), range * horns(d, s, 640.0) * 1.10 - 0.14) * shore;
        }
        case HIGHLAND: {
            let m = noise_at(d, 120.0, s.zxy, 9.0);
            let steps = 0.16 * scarp(m, 0.10, 120.0) + 0.14 * scarp(m, 0.26, 120.0);
            return max(0.62 + steps + 0.08 * swells(d, s) - 0.62 * gorges(d, s).x, 0.0) * shore;
        }
        case DUNEWOOD: { return old_dunes(d, s).x * shore; }
        case FJORDS: {
            let t = troughs(d, s);
            let top_ = 0.74 + 0.26 * smoothstep(-0.35, 0.45, noise_at(d, 900.0, s.xyz, 6.0)) * seen(0.5 / 900.0);
            return top_ * (1.0 - t.x) * smoothstep(0.0003, 0.0030, e);
        }
        default: { return 0.0; }
    }
}

// How high it is raised, about, for the light on its flanks.
fn reach_of(b: i32) -> f32 {
    switch (b) {
        case PEAKS: { return 420.0; }
        case BOREAL: { return 150.0; }
        case SNOWS: { return 380.0; }
        case HIGHLAND: { return 320.0; }
        case DUNEWOOD: { return 100.0; }
        case FJORDS: { return 460.0; }
        default: { return 180.0; }
    }
}

// ---------------------------------------------------------------- the ground

fn usual_plains(b: i32) -> mat2x3f {
    switch (b) {
        case CRACKS: { return mat2x3f(vec3f(0.5776, 0.6867, 0.7758), vec3f(0.4342, 0.5776, 0.6867)); }
        case SPRINGS: { return mat2x3f(vec3f(0.7758, 0.6867, 0.5029), vec3f(0.5776, 0.4793, 0.3231)); }
        case BOREAL: { return mat2x3f(vec3f(0.0423, 0.1022, 0.0343), vec3f(0.0086, 0.0423, 0.0160)); }
        case HIGHLAND: { return mat2x3f(vec3f(0.1946, 0.1946, 0.0802), vec3f(0.0685, 0.1441, 0.0343)); }
        case DUNEWOOD: { return mat2x3f(vec3f(0.5776, 0.3916, 0.1620), vec3f(0.0273, 0.1022, 0.0232)); }
        case SNOWS, FJORDS: { return mat2x3f(vec3f(0.3712, 0.2542, 0.1070), vec3f(0.0467, 0.1470, 0.0273)); }
        default: { return mat2x3f(vec3f(0.4851, 0.5520, 0.6038), vec3f(0.3968, 0.4793, 0.5395)); }
    }
}

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let n_big = p.n.x;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    let texel = 2.0 / g.v[0].w;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.16 * n_fine + 0.10 * stand2;
    let rocky = smoothstep(0.14, 0.42, p.slope + 0.06 * n_mid);
    let flat_g = 1.0 - smoothstep(0.10, 0.26, p.slope);

    // What stands on the ground, and the light on its flanks (as grassworlds.wgsl).
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    let gap = texel * 1.2;
    var z3 = vec3f(0.0);
    let last = 3 + i32(min(g.v[0].w, 0.0));
    for (var i = 0; i < last; i++) {
        z3[i] = rise(b, normalize(d + (t1 * f32(i & 1) + t2 * f32(i >> 1u)) * gap), p.e, s);
    }
    let z = z3.x;
    own_step = z;
    let lean = vec2f(z3.y - z, z3.z - z) * (reach_of(b) * 9.0 / (gap * WIDE));
    let steep = length(lean);
    own_lean = (t1 * lean.x + t2 * lean.y) * min(1.0, 0.55 / max(steep, 1e-3));
    let wall = smoothstep(4.0, 9.0, steep) * seen(1.0 / 5000.0);
    let level = smoothstep(1.7, 0.9, steep);

    let patch_ = noise_at(d, 9000.0, s.zyx + 2.0, 7.0) * seen(1.0 / 9000.0) + 0.55 * noise_at(d, 52000.0, s.xzy + 5.0, 5.0) * seen(1.0 / 52000.0);
    let rag = 0.16 * stand2 + 0.10 * n_fine + 0.12 * fray;
    // Where the ground thaws in summer, and how well things grow there.
    let thaw = smoothstep(-8.5, -4.5, p.tc + 2.0 * n_mid + 1.5 * stand2);
    let clear = (1.0 - wall) * (1.0 - 0.85 * rocky);
    let water = clamp(p.m, 0.0, 1.5) + 0.13 * stand + 0.10 * n_mid + 0.08 * stand2;
    let sky_ice = mix(vec3f(0.300, 0.480, 0.600), vec3f(0.460, 0.620, 0.700), smoothstep(-0.25, 0.30, stand2 + 0.5 * patch_));

    o.open = 0.0;
    o.falls = 0.0;
    o.trees = 0.0;
    o.forest = 0.0;
    o.pond = 0.0;
    o.bare = rocky * 0.10;
    own_wall = max(rocky * 0.4, wall * 0.9);
    // Gravel, moss in every tone from olive to blood red, cushions in flower.
    let gravel = mix(vec3f(0.215, 0.210, 0.205), vec3f(0.320, 0.305, 0.285), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine));
    var moss = mix(vec3f(0.135, 0.150, 0.058), vec3f(0.225, 0.205, 0.088), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
    moss = mix(moss, vec3f(0.250, 0.092, 0.052), smoothstep(0.06, 0.24, stand + 0.4 * patch_) * 0.75);
    let bloom = smoothstep(0.08, 0.18, noise_at(d, 110.0, s.xyz + 9.0, 8.0) + 0.45 * fray + 0.35 * patch_) * thaw;
    switch (b) {
        case PEAKS: {
            // Horns of ice over black rock; between them glaciers, tarns, and in the belt that
            // thaws a floor of moss.
            let high = smoothstep(0.24, 0.42, z);
            let blue = smoothstep(-0.08, 0.10, noise_at(d, 70.0, s.zyx, 8.0) + 0.25 * stand2) * (1.0 - thaw * 0.85);
            var soil = mix(gravel, sky_ice, max(blue * 0.85, high * 0.8) * (1.0 - 0.55 * thaw * (1.0 - high)));
            soil = mix(soil, vec3f(0.105, 0.110, 0.122), max(wall * smoothstep(-0.05, 0.15, stand2 + 0.3 * n_fine), rocky * 0.45));
            let tarn = potholes(d, s + 2.2);
            let x = tarn.x + 0.10 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * (1.0 - high) * smoothstep(-13.0, -7.0, p.tc) * smoothstep(0.0015, 0.005, p.e);
            o.pond = (1.0 - smoothstep(0.66, 1.04, x)) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.030, 0.200, 0.290), vec3f(0.150, 0.390, 0.430), smoothstep(0.35, 0.85, x)));
            o.soil = soil * grain;
            let live = thaw * (1.0 - high) * clear * (1.0 - smoothstep(1.4, 1.0, x) * ok);
            o.herb = mix(moss, vec3f(0.330, 0.170, 0.300), bloom * 0.35) * grain;
            o.sward = live * smoothstep(0.05, 0.40, water + 0.8 * rag) * 0.82;
            // (Dark moss melts its way out.)
            own_ice = max(max(max(blue * 0.65 * flat_g, wall * 0.85), o.pond), smoothstep(0.15, 0.5, o.sward) * 0.92);
            own_damp = mix(mix(0.12 + 0.12 * live, 1.20, bloom * live), 2.6, max(high, blue * (1.0 - live)) * (1.0 - 0.9 * live));
        }
        case CRACKS: {
            // A sheet of ice pulled apart: crevasses side by side by the hundred, blue all the way
            // down, dirt in bands, rivers and pools of melt on its back.
            let c = cracks(d, s);
            let blue = smoothstep(-0.02, 0.14, noise_at(d, 48.0, s.zyx, 8.0) + 0.22 * stand2);
            var soil = mix(vec3f(0.560, 0.690, 0.750), sky_ice, blue);
            // Moraines, folded with the flow.
            let q = d * 420.0 + s.yzx;
            let band = smoothstep(0.10, 0.02, abs(snoise(q + warp3(q * 0.35) * 0.9))) * smoothstep(0.05, 0.25, noise_at(d, 33.0, s.xzy, 6.0)) * seen(1.0 / 2600.0);
            soil = mix(soil, vec3f(0.230, 0.215, 0.205), band * 0.6);
            soil = mix(soil, vec3f(0.150, 0.390, 0.560), c.y * 0.55);
            soil = mix(soil, vec3f(0.018, 0.120, 0.240), smoothstep(0.10, 0.45, c.x));
            let warm = smoothstep(-15.0, -8.0, p.tc);
            let tarn = potholes(d, s + 8.1);
            let x = tarn.x + 0.12 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * warm * (1.0 - smoothstep(0.0, 0.15, c.x)) * smoothstep(0.0015, 0.005, p.e);
            let rill = channels(d, s.yxz).x * smoothstep(-0.05, 0.20, noise_at(d, 26.0, s.zxy, 5.0));
            o.pond = max((1.0 - smoothstep(0.66, 1.04, x)), rill * 0.95) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.012, 0.170, 0.380), vec3f(0.060, 0.390, 0.560), smoothstep(0.35, 0.85, x)));
            // Islands of rock in the ice, green with moss where it thaws.
            let isle = smoothstep(0.17 - 0.16 * thaw, 0.23 - 0.16 * thaw, noise_at(d, 38.0, s.xyz + 4.0, 9.0) + 0.10 * stand2) * (1.0 - smoothstep(0.0, 0.1, c.x));
            soil = mix(soil, gravel, isle);
            soil = mix(soil, vec3f(0.130, 0.140, 0.155), rocky * isle * 0.8);
            o.soil = soil * grain;
            let live = isle * thaw * clear * (1.0 - o.pond);
            o.herb = mix(moss, vec3f(0.360, 0.330, 0.200), bloom * 0.30) * grain;
            o.sward = live * smoothstep(0.02, 0.30, water + 0.8 * rag) * 0.85;
            own_ice = max(max(blue * 0.80, max(smoothstep(0.02, 0.2, c.x), c.y * 0.6)) * (1.0 - isle), max(o.pond, smoothstep(0.15, 0.5, o.sward) * 0.92));
            own_damp = mix(mix(0.12 + 0.12 * live, 1.20, bloom * live), 2.6, (1.0 - isle) * max(blue, c.y));
        }
        case SPRINGS: {
            // Hot water out of the frozen ground, building as it cools: white steps by the
            // thousand, each with its pool, stained orange where life holds on; tundra around.
            let t = terraces(d, s);
            let cv = seen(0.35 / 52000.0);
            var pan = 0.45;
            var id = 0.5;
            if (cv > 0.0 && t.z > 0.0) {
                let q = d * 52000.0 + s;
                let c = cells_id(q + warp3(q * 0.9) * 0.25);
                pan = mix(pan, smoothstep(0.07, 0.20, c.x), cv);
                id = c.y;
            }
            let tread = smoothstep(0.12, 0.26, t.y) * smoothstep(0.97, 0.88, t.y);
            let warm = smoothstep(-0.10, 0.12, stand + 0.4 * n_big);
            var stone = mix(vec3f(0.690, 0.655, 0.575), vec3f(0.610, 0.520, 0.395), smoothstep(-0.2, 0.3, stand2 + 0.5 * n_fine));
            stone = mix(stone, vec3f(0.520, 0.265, 0.090), smoothstep(0.02, 0.24, noise_at(d, 420.0, s.zxy, 7.0) + 0.3 * patch_) * mix(0.75, 0.30, tread));
            stone = mix(stone, vec3f(0.320, 0.330, 0.130), smoothstep(0.16, 0.34, noise_at(d, 260.0, s.yzx, 7.0) + 0.2 * patch_) * 0.55);
            let here = t.z * (1.0 - 0.8 * rocky);
            let tundra_ = mix(gravel, vec3f(0.360, 0.300, 0.215), smoothstep(-0.2, 0.3, n_big + 0.5 * stand));
            var soil = mix(tundra_, stone, here);
            soil = mix(soil, vec3f(0.250, 0.225, 0.195), max(rocky * 0.7, wall * (1.0 - here)));
            o.soil = soil * grain;
            o.pond = here * tread * pan * smoothstep(0.0012, 0.004, p.e);
            own_pool = vec4f(1.0, mix(mix(vec3f(0.060, 0.330, 0.370), vec3f(0.230, 0.500, 0.480), id), vec3f(0.180, 0.260, 0.130), smoothstep(0.80, 0.90, id)));
            let live = thaw * clear * (1.0 - smoothstep(0.05, 0.35, here));
            let grass = mix(vec3f(0.330, 0.255, 0.115), vec3f(0.205, 0.200, 0.080), smoothstep(0.30, 0.60, water + rag));
            o.herb = mix(mix(moss, grass, smoothstep(-2.0, 5.0, p.tc + 2.0 * stand2)), vec3f(0.340, 0.190, 0.310), bloom * 0.35) * grain;
            o.sward = live * max(smoothstep(0.02, 0.32, water + 0.6 * rag) * 0.92, 0.30);
            let groves = smoothstep(0.02, 0.18, noise_at(d, 1900.0, s.xyz, 5.0) + 0.5 * stand2 + 0.30 * (water - 0.6));
            o.trees = smoothstep(-4.5, 1.5, p.tc + 1.5 * n_mid) * smoothstep(0.32, 0.60, water) * mix(0.40, groves, seen(1.0 / 1900.0)) * 0.88 * live;
            // Larches in their autumn, birches knee-high.
            o.wood = mix(vec3f(0.066, 0.080, 0.036), vec3f(0.330, 0.200, 0.036), smoothstep(-0.05, 0.15, stand + 0.3 * stand2)) * grain;
            // (Warm ground keeps no snow.)
            own_ice = here * 0.94;
            own_bog = live * 0.8;
            own_damp = mix(mix(0.16 + 0.34 * live * clamp(water, 0.0, 1.0), 1.20, bloom * live * smoothstep(0.1, -0.05, groves - 0.4)), 1.60, smoothstep(0.2, 0.6, here));
        }
        case BOREAL: {
            // Spruce without end over the backs the ice left, long lakes between them; mires in
            // ribbons of rust and gold, pale lichen under open pines, old fires turning to birch,
            // and red fells above the last trees.
            let dr = drumlins(d, s);
            let fell = fells(d, s);
            let live = smoothstep(-10.5, -6.5, p.tc + 2.0 * n_mid);
            let bald = max(smoothstep(0.30, 0.52, fell + 0.10 * stand2), smoothstep(-5.0, -8.5, p.tc + 2.5 * n_mid));
            // Water: round tarns, and long lakes that follow the ice.
            let tarn = potholes(d, s + 2.2);
            let x = tarn.x + 0.12 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * smoothstep(0.0012, 0.004, p.e) * (1.0 - bald);
            let lake_land = smoothstep(-0.04, 0.14, noise_at(d, 23.0, s.zyx, 6.0));
            let lake = max(1.0 - smoothstep(0.66, 1.04, x), smoothstep(0.25, 0.80, dr.y * lake_land + 0.15 * stand2)) * ok;
            let edge = max(smoothstep(1.7, 1.05, x), smoothstep(0.02, 0.3, dr.y * lake_land)) * ok;
            // Mires: hummocks in long strings, wet between them.
            let mire = smoothstep(0.13, 0.21, noise_at(d, 150.0, s.yxz + 4.0, 7.0) + 0.10 * fray) * smoothstep(0.24, 0.46, water) * ok * (1.0 - lake) * smoothstep(0.30, 0.05, dr.x);
            let q = d * 21000.0 + s;
            let cord = snoise(q + warp3(q * 0.21) * 1.7) * seen(0.6 / 21000.0);
            let hollow = smoothstep(0.10, 0.34, cord);
            // Fires, and what came after.
            let fire = burns(d + warp3(d * 700.0 + s) * 0.00035 + warp3(d * 4300.0 + s.yzx) * 0.00007 * seen(1.0 / 4300.0), s);
            let black = fire.x * smoothstep(0.24, 0.14, fire.y) * (1.0 - bald) * (1.0 - mire);
            let weed = fire.x * smoothstep(0.20, 0.27, fire.y) * smoothstep(0.52, 0.42, fire.y) * (1.0 - mire);
            let young = fire.x * smoothstep(0.44, 0.54, fire.y) * smoothstep(-0.06, 0.12, stand2 + 0.4 * n_fine);
            let open_ = smoothstep(0.12, 0.30, noise_at(d, 54.0, s.xzy + 8.0, 8.0) + 0.30 * stand2) * smoothstep(0.55, 0.30, water);
            let lichen = mix(vec3f(0.345, 0.350, 0.225), vec3f(0.455, 0.450, 0.330), smoothstep(-0.2, 0.3, stand2 + 0.5 * patch_));
            var soil = mix(vec3f(0.165, 0.125, 0.085), vec3f(0.240, 0.190, 0.130), smoothstep(-0.2, 0.3, stand2));
            soil = mix(soil, gravel, bald * 0.7);
            soil = mix(soil, vec3f(0.200, 0.195, 0.190), max(wall, rocky * 0.8));
            soil = mix(soil, vec3f(0.032, 0.028, 0.026), black * 0.85);
            soil = mix(soil, vec3f(0.085, 0.060, 0.038), max(mire, edge) * 0.9);
            o.soil = soil * grain;
            var herb = mix(vec3f(0.130, 0.140, 0.052), vec3f(0.185, 0.165, 0.070), smoothstep(-0.2, 0.3, stand2));
            herb = mix(herb, lichen, open_ * 0.85);
            let sedge = mix(mix(vec3f(0.300, 0.222, 0.096), vec3f(0.240, 0.112, 0.056), smoothstep(-0.12, 0.10, stand + 0.5 * patch_)), vec3f(0.160, 0.165, 0.066), smoothstep(0.02, 0.20, stand2 - 0.3 * patch_));
            herb = mix(herb, mix(sedge, vec3f(0.130, 0.085, 0.040), hollow * 0.6), mire);
            // Heath of the fells, turned by the first frosts.
            herb = mix(herb, mix(vec3f(0.270, 0.085, 0.040), vec3f(0.225, 0.155, 0.082), smoothstep(-0.15, 0.15, stand2 + 0.5 * patch_)), bald * (1.0 - mire));
            herb = mix(herb, vec3f(0.330, 0.105, 0.270), weed * 0.26);
            o.herb = herb * grain;
            o.sward = live * clear * (1.0 - lake) * (1.0 - 0.9 * black) * max(smoothstep(-8.0, -4.5, p.tc) * 0.92, 0.25);
            o.pond = max(lake, mire * hollow * 0.97 * seen(0.6 / 21000.0));
            own_pool = vec4f(1.0, mix(vec3f(0.012, 0.022, 0.030), vec3f(0.018, 0.024, 0.026), mire));
            let wood = smoothstep(0.10, 0.26, water + 0.5 * rag);
            let gaps = mix(1.0, smoothstep(-0.02, 0.20, noise_at(d, 5200.0, s.zyx, 4.0) + 0.3 * stand2), seen(1.0 / 5200.0) * open_ * 0.8);
            o.trees = live * wood * (1.0 - 0.94 * bald) * (1.0 - 0.80 * mire) * (1.0 - lake) * (1.0 - 0.97 * black) * (1.0 - 0.75 * weed) * mix(0.97, 0.50, open_) * gaps * (1.0 - 0.8 * wall);
            let birch = max(young, smoothstep(0.33, 0.44, stand + 0.5 * stand2) * smoothstep(-6.0, 0.0, p.tc) * 0.8);
            let spruce = mix(vec3f(0.024, 0.044, 0.030), vec3f(0.042, 0.062, 0.036), smoothstep(-0.2, 0.25, stand2 + 0.4 * n_fine));
            o.wood = mix(spruce, mix(vec3f(0.092, 0.118, 0.040), vec3f(0.205, 0.165, 0.046), smoothstep(-0.02, 0.20, stand2)), birch * 0.80) * grain;
            // (The dark of the spruces shows through the snow; so do the lakes, for a while.)
            own_ice = max(o.trees * 0.62, 0.4 * lake * smoothstep(-11.0, -8.0, p.tc));
            own_damp = mix(mix(mix(mix(0.60, 0.88, birch), 0.16, open_ * (1.0 - birch)), 1.25, weed), 1.60, mire);
        }
        case SNOWS: {
            // Snow most of the year: drifts in long backs, lakes of blue ice, firs buried on their
            // feet; along the equator it opens over red dwarf birch, moss and meltwater.
            let warm = smoothstep(-6.5, 0.5, p.tc + 2.0 * n_mid);
            let back = drifts(d, s);
            // Rock the snow does not hold on.
            let crag = smoothstep(0.20, 0.34, z) * smoothstep(1.2, 2.4, steep + 1.2 * stand2) * seen(1.0 / 2600.0);
            // What is left of the snow where it thaws: the shelter of the drifts, the hollows.
            let kept = smoothstep(-0.20, 0.10, 0.72 - 1.10 * warm + 0.75 * (back - 0.30) + 0.9 * smoothstep(0.30, 0.60, z) + 0.55 * noise_at(d, 1700.0, s.yzx, 6.0) + 0.30 * stand2 + 0.25 * patch_);
            let tarn = potholes(d, s + 5.7);
            let x = tarn.x + 0.10 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * smoothstep(0.0012, 0.004, p.e);
            let lake = (1.0 - smoothstep(0.80, 1.02, x)) * ok;
            // Ice on the lakes, gone from the middle of the warmest ones.
            let frozen = lake * max(smoothstep(0.75, 0.35, warm), smoothstep(0.45, 0.75, x));
            // The wind has bared old ice.
            let glaze = smoothstep(0.12, 0.26, noise_at(d, 62.0, s.zyx, 8.0) + 0.25 * stand2 - 0.35 * back) * smoothstep(-7.0, -12.0, p.tc) * flat_g;
            var soil = mix(gravel, vec3f(0.105, 0.108, 0.118), max(max(wall, crag), rocky * 0.8));
            let blue = mix(vec3f(0.250, 0.430, 0.560), vec3f(0.440, 0.600, 0.690), smoothstep(-0.25, 0.30, stand2 + 0.6 * patch_));
            soil = mix(soil, blue * 1.25, max(frozen, glaze * 0.85));
            o.soil = soil * grain;
            o.pond = lake * (1.0 - frozen);
            own_pool = vec4f(1.0, vec3f(0.040, 0.215, 0.290));
            let dwarf = mix(mix(vec3f(0.300, 0.080, 0.040), vec3f(0.345, 0.190, 0.050), smoothstep(-0.10, 0.12, stand + 0.4 * patch_)), moss, smoothstep(0.0, 0.18, stand2));
            o.herb = mix(dwarf, vec3f(0.330, 0.290, 0.190), bloom * 0.25) * grain;
            let bare_ = warm * smoothstep(-6.5, -3.5, p.tc) * (1.0 - kept) * clear * (1.0 - lake);
            o.sward = bare_ * smoothstep(-0.05, 0.25, water + 0.5 * rag) * 0.92;
            let groves = smoothstep(-0.12, 0.04, noise_at(d, 130.0, s.xyz, 8.0) + 0.35 * stand2 + 0.35 * (water - 0.40)) * smoothstep(0.62, 0.42, z);
            let firs = groves * smoothstep(-24.0, -17.0, p.tc + 3.0 * n_mid) * clear * (1.0 - lake) * (1.0 - glaze) * (1.0 - 0.9 * crag) * mix(0.85, 1.0, smoothstep(-0.1, 0.2, stand2));
            o.trees = firs * 0.80;
            o.wood = mix(mix(vec3f(0.210, 0.250, 0.270), vec3f(0.105, 0.140, 0.140), smoothstep(-0.2, 0.25, stand2 + 0.5 * n_fine)), vec3f(0.040, 0.062, 0.042), smoothstep(-4.5, 1.0, p.tc)) * grain;
            own_snow = max(max(kept, smoothstep(-3.5, -6.5, p.tc)), firs * smoothstep(0.55, 0.25, warm)) * (1.0 - lake) * (1.0 - glaze) * (1.0 - 0.95 * crag) * (1.0 - 0.9 * wall) * (1.0 - 0.55 * rocky);
            own_ice = max(max(firs * 0.45, max(frozen, crag) * 0.92), max(glaze * 0.80, bare_ * 0.85));
            own_damp = mix(mix(mix(0.30 + 0.35 * bare_, 1.25, bloom * bare_), 3.2, own_snow), 2.6, max(frozen, glaze));
        }
        case HIGHLAND: {
            // Tablelands of straw-coloured grass under a hard light, sawn through by gorges;
            // painted hills, blue lakes in white rims, bogs like green cushions.
            let g_ = gorges(d, s);
            let deep = smoothstep(0.12, 0.42, g_.x);
            let live = smoothstep(-11.0, -5.5, p.tc + 2.0 * n_mid);
            let wet = water - 0.10 + 0.22 * deep;
            // Beds of every colour, folded, laid bare in some countries.
            let show = smoothstep(0.02, 0.12, noise_at(d, 19.0, s.zxy + 3.0, 7.0) + 0.12 * stand2);
            let fold = noise_at(d, 75.0, s.yzx + 6.0, 6.0) * 120.0 + z * 16.0 + 1.2 * stand2;
            let run = texel * 75.0 * 120.0 * 1.1;
            let k = bed(fold, 1.0, run, 3.0) + 0.55 * noise_at(d, 40.0, s.xyz + 1.0, 7.0);
            let paint = ramp(k, vec3f(0.420, 0.155, 0.090), vec3f(0.480, 0.330, 0.140), vec3f(0.270, 0.285, 0.190), vec3f(0.520, 0.435, 0.330));
            let hue = 0.5 + 0.9 * noise_at(d, 6.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.330, 0.235, 0.150), vec3f(0.400, 0.305, 0.190), vec3f(0.285, 0.185, 0.125), vec3f(0.375, 0.320, 0.245));
            soil = mix(soil, paint, max(show * 0.85, max(wall, deep * smoothstep(0.95, 0.70, g_.x)) * 0.80));
            soil = mix(soil, vec3f(0.225, 0.195, 0.170), rocky * 0.55);
            let salt = basins(d, s, 70.0, 0.19, 0.22) * flat_g * level * (1.0 - deep) * smoothstep(0.0012, 0.004, p.e);
            soil = mix(soil, vec3f(0.350, 0.255, 0.170), salt.z * 0.6);
            soil = mix(soil, vec3f(0.700, 0.675, 0.625), salt.y * 0.92);
            // A river on the floor of the gorges.
            let river = smoothstep(0.94, 1.0, g_.x) * smoothstep(0.10, 0.28, water) * seen(1.0 / 9000.0);
            o.soil = soil * grain;
            o.pond = max(salt.x, river * 0.9);
            let tone_ = smoothstep(-0.10, 0.14, noise_at(d, 28.0, s.zyx, 4.0));
            own_pool = vec4f(1.0, mix(mix(vec3f(0.020, 0.150, 0.270), vec3f(0.060, 0.310, 0.340), tone_), vec3f(0.330, 0.120, 0.095), smoothstep(0.24, 0.30, noise_at(d, 47.0, s.xzy, 3.0)) * salt.y));
            let bog = smoothstep(0.02, 0.16, noise_at(d, 420.0, s.yxz + 2.0, 7.0) + 0.5 * (wet - 0.55)) * flat_g * level * (1.0 - salt.z) * smoothstep(0.24, 0.42, wet);
            let ichu = mix(vec3f(0.420, 0.320, 0.140), vec3f(0.345, 0.245, 0.115), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine + 0.4 * patch_));
            var herb = mix(ichu, vec3f(0.300, 0.265, 0.110), smoothstep(0.40, 0.70, wet + 0.4 * rag));
            herb = mix(herb, mix(vec3f(0.082, 0.104, 0.040), vec3f(0.138, 0.142, 0.058), smoothstep(-0.2, 0.25, stand2 + 0.5 * patch_)), max(bog, stream * 0.8));
            herb = mix(herb, vec3f(0.330, 0.150, 0.230), bloom * bog * 0.3);
            o.herb = herb * grain;
            o.sward = live * smoothstep(-6.8, -3.8, p.tc) * clear * (1.0 - salt.y) * (1.0 - 0.7 * salt.z) * (1.0 - 0.80 * show * (1.0 - bog)) * max(smoothstep(0.02, 0.26, wet + 0.5 * rag) * 0.92, 0.42);
            // Woods only where the wind does not reach.
            let glen = max(deep * smoothstep(0.22, 0.45, water), smoothstep(0.62, 0.84, water + 0.5 * rag) * smoothstep(-0.02, 0.16, stand2 + 0.1));
            o.trees = glen * 0.78 * smoothstep(-6.0, -1.5, p.tc + 1.5 * n_mid) * clear * (1.0 - o.pond) * (1.0 - salt.z) * (1.0 - 0.7 * show);
            o.wood = mix(vec3f(0.070, 0.088, 0.038), vec3f(0.115, 0.118, 0.050), smoothstep(-0.2, 0.2, stand2)) * grain;
            own_ice = max(salt.y * 0.5, 0.30 * show) * smoothstep(-12.0, -8.0, p.tc);
            own_damp = mix(mix(0.14 + 0.46 * clamp(wet, 0.0, 1.0), 1.30, show * (1.0 - bog)), 1.62, bog);
        }
        case DUNEWOOD: {
            // Dunes that pines have caught: dark woods on their backs, heather and pools between,
            // and bare sand wherever the wind has torn the cover open again.
            let od = old_dunes(d, s);
            let live = smoothstep(-9.0, -4.5, p.tc + 2.0 * n_mid);
            let zs = mix(0.36, z, seen(1.0 / 4600.0));
            let low_ = smoothstep(0.24, 0.06, zs + 0.05 * stand2);
            let torn = smoothstep(0.02, 0.15, noise_at(d, 20.0, s.zxy + 5.0, 8.0) + 0.14 * stand2 + 0.5 * (0.30 - water));
            let gash = smoothstep(0.30, 0.42, zs + 0.55 * noise_at(d, 1500.0, s.yxz, 6.0) + 0.45 * torn - 0.10) * mix(0.06, 1.0, torn);
            let sand_ = max(gash, torn * smoothstep(0.02, 0.20, zs + 0.3 * torn)) * (1.0 - 0.6 * rocky);
            var sand = mix(vec3f(0.540, 0.400, 0.220), vec3f(0.620, 0.495, 0.320), smoothstep(-0.25, 0.30, 0.8 * noise_at(d, 9.0, s.xzy, 7.0) + 0.4 * stand2));
            sand *= 0.90 + 0.22 * z;
            var soil = mix(vec3f(0.330, 0.255, 0.165), vec3f(0.250, 0.190, 0.125), smoothstep(-0.2, 0.3, stand2));
            soil = mix(soil, sand, max(sand_, 0.25));
            soil = mix(soil, vec3f(0.225, 0.200, 0.170), max(rocky * 0.7, wall * 0.3));
            // Water in the slacks.
            let pools = smoothstep(0.02, 0.12, noise_at(d, 260.0, s.zyx + 7.0, 6.0) + 0.55 * (water - 0.50)) * smoothstep(0.075, 0.030, zs + 0.03 * stand2) * flat_g * level * smoothstep(0.0012, 0.004, p.e) * smoothstep(0.03, 0.10, od.y);
            soil = mix(soil, vec3f(0.095, 0.072, 0.048), smoothstep(0.02, 0.35, pools) * 0.8);
            o.soil = soil * grain;
            o.pond = pools;
            own_pool = vec4f(1.0, mix(vec3f(0.022, 0.050, 0.058), vec3f(0.055, 0.105, 0.095), smoothstep(-0.1, 0.2, stand)));
            // Heather in flower, lichen as pale as the sand, marram on the crests.
            let heath = smoothstep(-0.10, 0.12, noise_at(d, 240.0, s.xyz + 9.0, 8.0) + 0.5 * low_ - 0.26 + 0.2 * patch_);
            let marram = mix(vec3f(0.300, 0.280, 0.140), vec3f(0.395, 0.345, 0.190), smoothstep(-0.2, 0.3, stand2));
            let lichen = mix(vec3f(0.330, 0.335, 0.235), vec3f(0.420, 0.415, 0.320), smoothstep(-0.2, 0.3, stand2 + 0.5 * patch_));
            var herb = mix(mix(marram, lichen, smoothstep(0.0, 0.2, stand2)), mix(vec3f(0.215, 0.105, 0.160), vec3f(0.290, 0.165, 0.225), smoothstep(-0.2, 0.3, stand2 + patch_)), heath * 0.85);
            herb = mix(herb, vec3f(0.175, 0.185, 0.062), smoothstep(0.02, 0.4, pools) * 0.8);
            o.herb = herb * grain;
            o.sward = live * clear * (1.0 - o.pond) * (1.0 - 0.94 * sand_) * max(smoothstep(0.02, 0.24, water + 0.5 * rag) * 0.90, 0.45);
            let wood = smoothstep(0.20, 0.38, water + 0.5 * rag + 0.10 * z) * (1.0 - 0.72 * heath * low_);
            // Tongues of trees left standing in the sand.
            let isles = smoothstep(0.16, 0.30, noise_at(d, 1100.0, s.xzy, 6.0) + 0.3 * stand2) * smoothstep(0.12, 0.3, water);
            o.trees = max(wood * (1.0 - sand_) * 0.95, isles * sand_ * 0.75) * live * clear * (1.0 - o.pond);
            o.wood = mix(vec3f(0.034, 0.058, 0.026), vec3f(0.066, 0.088, 0.032), smoothstep(-0.2, 0.25, stand2 + 0.5 * z)) * grain;
            own_ice = o.trees * 0.55;
            own_wall *= 0.4;
            own_damp = mix(mix(0.22 + 0.46 * clamp(water, 0.0, 1.0), 1.25, heath * (1.0 - sand_)), 1.62, sand_ * (1.0 - isles));
        }
        case FJORDS: {
            // Troughs a kilometre deep with long still lakes on their floor, white threads of water
            // down their walls; green meadows below, birch on the slopes, bare rock, heath and
            // old snow on top.
            let t = troughs(d, s);
            let live = smoothstep(-10.0, -5.0, p.tc + 2.0 * n_mid);
            let floor_ = smoothstep(1.12, 0.90, t.y) * smoothstep(0.02, 0.12, t.x);
            let high = smoothstep(0.52, 0.72, z) * smoothstep(-0.30, -0.05, stand2 + 0.6 * patch_);
            let side = smoothstep(0.05, 0.16, z) * (1.0 - high);
            let fill = smoothstep(-0.30, -0.12, t.z + 0.12 * stand2);
            let lake = (1.0 - smoothstep(0.70, 0.86, t.y + 0.05 * stand2)) * fill * smoothstep(0.02, 0.12, t.x) * flat_g * smoothstep(0.0006, 0.002, p.e);
            // Tarns on the heights.
            let tarn = potholes(d, s + 1.9);
            let x = tarn.x + 0.12 * stand2 + 0.05 * n_fine;
            let upper = (1.0 - smoothstep(0.66, 1.04, x)) * high * flat_g * level;
            let gneiss = mix(vec3f(0.150, 0.150, 0.152), vec3f(0.270, 0.262, 0.250), smoothstep(-0.25, 0.30, stand2 + 0.5 * n_fine));
            var soil = mix(gravel * 0.9, gneiss, max(max(wall, rocky * 0.8), high * 0.5));
            soil = mix(soil, vec3f(0.115, 0.090, 0.062), floor_ * 0.8);
            o.soil = soil * grain;
            o.pond = max(lake, upper);
            own_pool = vec4f(1.0, mix(vec3f(0.008, 0.050, 0.062), vec3f(0.030, 0.165, 0.175), smoothstep(0.0, 0.30, noise_at(d, 40.0, s.zyx, 3.0) + 0.15 * upper)));
            o.falls = stream * smoothstep(0.35, 0.8, wall + 0.6 * side * smoothstep(1.0, 2.5, steep)) * live * (1.0 - lake);
            let meadow = mix(vec3f(0.078, 0.122, 0.038), vec3f(0.128, 0.152, 0.050), smoothstep(-0.2, 0.3, stand2 + 0.5 * patch_));
            let mossy = mix(vec3f(0.095, 0.120, 0.044), vec3f(0.155, 0.152, 0.066), smoothstep(-0.2, 0.3, stand2));
            let heath = mix(mix(vec3f(0.205, 0.125, 0.060), vec3f(0.190, 0.175, 0.080), smoothstep(-0.20, 0.05, stand + 0.4 * patch_)), vec3f(0.118, 0.138, 0.052), smoothstep(-0.12, 0.10, stand2 + 0.5 * n_mid));
            var herb = mix(mix(mossy, meadow, floor_), heath, high);
            herb = mix(herb, vec3f(0.260, 0.150, 0.380), bloom * floor_ * 0.38);
            o.herb = herb * grain;
            // (Moss and grass hold on the walls as far as a blade can.)
            let hold = (1.0 - 0.72 * wall) * (1.0 - 0.75 * rocky);
            o.sward = live * smoothstep(-6.8, -3.8, p.tc) * hold * (1.0 - o.pond) * mix(0.95, smoothstep(-0.02, 0.24, water + 0.7 * rag) * 0.88, high);
            // Old snow in the lee of the heights.
            own_snow = high * smoothstep(0.02, 0.16, noise_at(d, 1500.0, s.xzy, 6.0) + 0.30 * stand2 + 0.045 * (1.5 - p.tc)) * level * (1.0 - upper) * smoothstep(9.0, 4.0, p.tc);
            let groves = smoothstep(-0.10, 0.10, noise_at(d, 900.0, s.zxy, 7.0) + 0.3 * stand2 + 0.4 * (water - 0.5));
            o.trees = max(side * 0.95, floor_ * 0.55) * groves * smoothstep(0.12, 0.34, water + 0.3 * side) * smoothstep(-7.5, -3.0, p.tc + 1.5 * n_mid) * (1.0 - 0.85 * wall) * (1.0 - 0.8 * rocky) * (1.0 - o.pond) * (1.0 - bloom * floor_ * 0.8);
            let firs = smoothstep(-0.06, 0.10, stand + 0.4 * stand2 + 0.25 * (0.35 - z));
            o.wood = mix(mix(vec3f(0.095, 0.130, 0.036), vec3f(0.155, 0.160, 0.046), smoothstep(-0.2, 0.2, stand2)), vec3f(0.028, 0.050, 0.030), firs) * grain;
            own_ice = max(o.trees * 0.50, max(o.falls * 0.6, wall * 0.35));
            own_wall = max(own_wall, high * 0.25);
            own_damp = mix(mix(mix(0.30 + 0.30 * floor_, 0.88, firs), 1.25, bloom * floor_), 1.62, high) + own_snow * 1.6;
        }
        default: {}
    }
    let plains = usual_plains(b);
    o.soil *= mix(vec3f(1.0), own_tint(g.v[9].rgb, plains[0]), 0.6);
    let leaf = own_tint(g.v[10].rgb, plains[1]);
    o.herb *= leaf * clamp(1.0 - 0.6 * patch_, 0.55, 1.35);
    o.wood *= leaf;
    o.soil = o.soil * (0.86 / (1.0 + max(luma(o.soil) - 0.30, 0.0) * 0.8));
    o.herb = o.herb * (0.84 / (1.0 + max(luma(o.herb) - 0.15, 0.0) * 1.6));
    if (own_snow > 0.0) {
        o.soil = mix(o.soil, vec3f(0.800, 0.835, 0.880) * (0.95 + 0.06 * stand2), own_snow);
        o.sward *= 1.0 - own_snow;
        o.trees *= 1.0 - 0.75 * own_snow;
    }
    o.grass = o.sward;
    o.forest = o.trees;
    return o;
}

// ---------------------------------------------------------------- their seas

fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let bar = noise_at(d, 260.0, s, 9.0);
    // Flour ground by the glaciers clouds the shallows.
    let plume = smoothstep(-0.20, 0.40, swirl(d, 24.0, s) + 0.25 * bar) * exp(-depth / 0.012);
    var flour = vec3f(0.180, 0.330, 0.360);
    if (b == SPRINGS) { flour = vec3f(0.290, 0.440, 0.420); }
    let col = mix(col0, flour, plume * select(0.5, 0.25, b >= BOREAL));
    gr_make = vec4f(plume, 0.0, 0.0, 0.0);
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
