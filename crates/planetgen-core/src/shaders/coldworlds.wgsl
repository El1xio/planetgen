// The cold lands of one landscape each (Preset::biota 59 to 61): peaks of ice, crevasses,
// travertine. Appended to landforms.wgsl.
//
// Most of their ground lies under snow, which generate.wgsl lays over what is given here; only
// where `own_ice` says so does the ice under it stay bare (living_source in generate.rs).

const PEAKS: i32 = 59;
const CRACKS: i32 = 60;
const SPRINGS: i32 = 61;

// Bare ice, swept clean by the wind or too steep: no snow on it.
var<private> own_ice: f32 = 0.0;
// Whether the usual thaw ponds and marshes come here.
var<private> own_bog: f32 = 0.0;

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
        default: { return 0.0; }
    }
}

// ---------------------------------------------------------------- the ground

fn usual_plains(b: i32) -> mat2x3f {
    switch (b) {
        case CRACKS: { return mat2x3f(vec3f(0.5776, 0.6867, 0.7758), vec3f(0.4342, 0.5776, 0.6867)); }
        case SPRINGS: { return mat2x3f(vec3f(0.7758, 0.6867, 0.5029), vec3f(0.5776, 0.4793, 0.3231)); }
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
    let lean = vec2f(z3.y - z, z3.z - z) * (select(180.0, 420.0, b == PEAKS) * 9.0 / (gap * WIDE));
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
        default: {}
    }
    let plains = usual_plains(b);
    o.soil *= mix(vec3f(1.0), own_tint(g.v[9].rgb, plains[0]), 0.6);
    let leaf = own_tint(g.v[10].rgb, plains[1]);
    o.herb *= leaf * clamp(1.0 - 0.6 * patch_, 0.55, 1.35);
    o.wood *= leaf;
    o.soil = o.soil * (0.86 / (1.0 + max(luma(o.soil) - 0.30, 0.0) * 0.8));
    o.herb = o.herb * (0.84 / (1.0 + max(luma(o.herb) - 0.15, 0.0) * 1.6));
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
    let col = mix(col0, flour, plume * 0.5);
    gr_make = vec4f(plume, 0.0, 0.0, 0.0);
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
