// The wet tropical worlds of one flora (Preset::biota 23 to 33) seen from close by: their
// ground, their water, and the steps of their relief. Appended to ground_ocean.wgsl.

const TROPIC: bool = true;
const DRY: bool = false;
const ATOLLS: i32 = 23;
const MANGROVE: i32 = 24;
const TEPUIS: i32 = 25;
const SINKHOLES: i32 = 26;
const SPORES: i32 = 27;
const ALOFT: i32 = 28;
const LILIES: i32 = 29;
const GLASS: i32 = 30;
const STORMS: i32 = 31;
const VENTS: i32 = 32;
const GLOWING: i32 = 33;

// Whether the third share of the ground's make-up is a step of the relief (tropicworlds.wgsl
// own_step) and not sand.
fn stepped(b: i32) -> bool { return b == TEPUIS || b == SINKHOLES; }

// Whether those steps are high enough to cast shadows; the rest is only for the dry worlds.
fn towering(b: i32) -> bool { return b == TEPUIS; }
struct Added { keep: f32, h: f32, g: vec3f }
fn dry_fine(p: vec3f, z: f32, fp: f32) -> Added { return Added(1.0, 0.0, vec3f(0.0)); }
fn sandy(z: f32) -> f32 { return 0.0; }

// Share of the fine relief left on their plains.
// Walls no plant holds on.
fn sheer(q: vec2f) -> bool { return false; }

// The same for a plant: as the ground is drawn there, coarser further away.
fn lift_seen(b: i32, z: f32, q: vec2f) -> f32 { return lift_of(b, z, lattice(q)); }

// How much of the usual ground shows: bare gaps in the grass, litter under the trees.
fn usual_floor() -> f32 { return 1.0; }

fn evenness(b: i32) -> f32 {
    switch (b) {
        case MANGROVE, LILIES: { return 0.04; }
        case ATOLLS, STORMS, GLOWING, VENTS: { return 0.15; }
        case SINKHOLES, TEPUIS: { return 0.3; }
        default: { return 1.0; }
    }
}

// Metres the ground is raised or sunk by: table mountains, sinkholes. `z`: that share.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    if (b == TEPUIS) { return smoothstep(0.25, 0.75, z) * (470.0 + 330.0 * wave_at(p + 5.0, 8192.0).x + 90.0 * wave_at(p, 1024.0).x); }
    if (b == SINKHOLES) { return -smoothstep(0.3, 0.7, z) * 23.0; }
    return 0.0;
}

fn lift_at(q: vec2f, fp: f32) -> f32 {
    let b = biota();
    if (!stepped(b)) { return 0.0; }
    return lift_of(b, soil_at(q, fp).make.z, lattice(q)) * closeness();
}

// Its slope along x and z.
fn lift_slope(q: vec2f, here: f32, texel: f32, fp: f32) -> vec2f {
    let e = max(texel, fp);
    return vec2f(lift_at(q + vec2f(e, 0.0), fp) - lift_at(q - vec2f(e, 0.0), fp), lift_at(q + vec2f(0.0, e), fp) - lift_at(q - vec2f(0.0, e), fp)) / (2.0 * e);
}

// Round pads side by side, `size` metres a cell. x: distance to the centre over the radius, yz:
// two numbers of the pad, w: 0 in the notch each has.
fn pads(p: vec3f, size: f32) -> vec4f {
    let q = p / size;
    let c = floor(q);
    let n = i32(NOISE_PERIOD / size);
    var o = vec4f(9.0, 0.5, 0.5, 1.0);
    for (var k = 0; k < 27; k++) {
        let i = c + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash_u(vec3<i32>(i), n);
        let r = 0.44 + 0.12 * h.y;
        let l = q - (i + 0.5 + h * 0.2);
        let x = length(l) / r;
        if (x < o.x) { o = vec4f(x, h.zx * 0.5 + 0.5, smoothstep(0.03, 0.10, abs(dot(l, normalize(h.yzx + 0.01))) + max(dot(l, normalize(h.zxy + 0.02)), 0.0))); }
    }
    return o;
}

// Pads of three sizes over the water, small ones in the gaps. rgb, a: how much is covered.
fn pad_cover(p: vec3f, cover: f32, fp: f32) -> vec4f {
    var col = vec3f(0.075, 0.135, 0.032);
    var a = 0.0;
    var size = 32.0;
    let here = smoothstep(0.15, 0.55, cover + 0.45 * wave_at(p + 7.0, 256.0).x + 0.25 * wave_at(p, 64.0).x);
    for (var i = 0; i < 3; i++) {
        let v = smoothstep(1.5, 4.0, size / fp);
        if (v <= 0.0) { break; }
        let c = pads(p + f32(i) * 53.0, size);
        let there = step(c.z, here * mix(0.55, 0.8, f32(i) * 0.5));
        let inside = (1.0 - smoothstep(0.97, 1.0, c.x)) * c.w * there * v;
        var one = mix(vec3f(0.040, 0.100, 0.020), vec3f(0.135, 0.205, 0.045), c.y);
        one = mix(one, vec3f(0.20, 0.065, 0.045), step(0.88, c.y) * 0.8);
        // Ribs from the middle, a red edge turned up.
        one *= 0.85 + 0.3 * c.x * c.x;
        one = mix(one, vec3f(0.23, 0.13, 0.065), smoothstep(0.90, 0.95, c.x) * 0.75);
        let k = inside * (1.0 - a);
        col = mix(col, one, k / max(a + k, 1e-3));
        a = max(a, inside);
        size *= 0.25;
    }
    return vec4f(col, mix(cover * 0.9, a, smoothstep(1.5, 4.0, 32.0 / fp)));
}

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let tide = strand_of(p, h);
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    let step_z = soil.make.z;
    var keep = 0.45;
    // The litter of a rain forest, moss on what lies longest.
    let litter = mix(vec3f(0.115, 0.068, 0.034), vec3f(0.058, 0.090, 0.024), smoothstep(-0.05, 0.3, a - 0.3 * c));
    switch (b) {
        case ATOLLS: {
            // White sand in ripples, rows of broken coral, fallen fronds further in.
            let r = ripples(p, 8.0) * f8;
            alb = mix(alb, vec3f(0.76, 0.70, 0.58), max(tide, smoothstep(0.1, 0.4, c) * 0.55) * 0.7);
            alb = mix(alb, vec3f(0.62, 0.45, 0.39), smoothstep(0.22, 0.4, c + 0.35 * sin(h * 1.3)) * tide * 0.6);
            alb = mix(alb, vec3f(0.23, 0.165, 0.080), smoothstep(0.08, 0.4, a) * (1.0 - tide) * 0.5);
            alb = mix(alb, vec3f(0.125, 0.18, 0.045), smoothstep(0.05, 0.4, -a) * (1.0 - tide) * 0.5);
            g += r.yzw * 0.14 * tide;
        }
        case MANGROVE: {
            // Black mud, holes of crabs, films of water between the roots.
            let wet = max(smoothstep(0.0, 0.3, soil.mat.x), tide * 0.9);
            alb = mix(alb, vec3f(0.092, 0.070, 0.046), 0.45);
            alb = mix(alb, vec3f(0.034, 0.028, 0.021), max(smoothstep(0.02, 0.35, -c), wet * 0.8) * 0.75);
            alb = mix(alb, vec3f(0.17, 0.155, 0.12), smoothstep(0.14, 0.4, a) * 0.6);
            if (f2 > 0.0) {
                let k = paving(p, 4.0);
                alb *= 1.0 - 0.7 * f2 * smoothstep(0.62, 0.72, k.x) * step(0.45, k.y);
            }
            g += wave_at(p + 5.0, 4.0).yzw * 0.25 * f2;
        }
        case TEPUIS: {
            let top = smoothstep(0.7, 0.95, step_z);
            alb = mix(alb, litter, (1.0 - top) * 0.45 * smoothstep(0.2, 0.7, soil.make.x));
            // Sandstone worn into slabs, basins and labyrinths, black where the algae live.
            if (top > 0.0) {
                let k = paving(p + wave_at(p, 64.0).yzw * 5.0, 32.0);
                let k2 = paving(p + 7.0, 8.0);
                let crack = max((1.0 - smoothstep(0.02, 0.12, k.x)) * f32m, (1.0 - smoothstep(0.02, 0.10, k2.x)) * f8 * 0.7);
                var stone = mix(vec3f(0.33, 0.245, 0.20), vec3f(0.23, 0.185, 0.165), k.y) * (0.75 + 0.5 * k2.y);
                stone = mix(stone, vec3f(0.066, 0.060, 0.058), smoothstep(-0.05, 0.3, c) * 0.72);
                stone = mix(stone, vec3f(0.14, 0.16, 0.050), smoothstep(0.1, 0.35, a) * 0.75);
                alb = mix(alb, stone * (1.0 - 0.75 * crack), top * 0.85 * max(f8, 0.4 * f32m));
                g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.45 * f32m + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.25 * f8) * top;
                keep = 0.3;
            }
        }
        case SINKHOLES: {
            // Limestone eaten into blades and holes, leaves in every hollow.
            let lime = smoothstep(-0.10, 0.25, a + 0.3 * c - 0.35 * soil.make.x);
            alb = mix(alb, litter, 0.4 * (1.0 - lime));
            if (f8 > 0.0) {
                let k = paving(p + wave_at(p, 16.0).yzw * 1.5, 8.0);
                let pit = 1.0 - smoothstep(0.02, 0.22, k.x);
                let stone = mix(vec3f(0.44, 0.42, 0.355), vec3f(0.27, 0.26, 0.22), k.y) * (1.0 - 0.7 * pit);
                alb = mix(alb, stone, lime * f8 * 0.85);
                g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.45 * f8 * lime;
            }
        }
        case SPORES: {
            // Nets of yellow slime, threads, rings of young caps on a rusty mat.
            let k = colonies(p);
            let net = max(line_at(p, 128.0, 0.045) * f32m, max(line_at(p + 13.0, 32.0, 0.07) * f8, line_at(p + 31.0, 8.0, 0.10) * f2));
            let crawl = smoothstep(-0.12, 0.2, wave_at(p + 41.0, 512.0).x + 0.4 * a);
            alb = mix(alb, vec3f(0.21, 0.085, 0.050), smoothstep(0.0, 0.4, -a) * 0.55);
            alb = mix(alb, vec3f(0.115, 0.040, 0.085), smoothstep(0.08, 0.4, c) * 0.5);
            alb = mix(alb, alb * vec3f(0.6, 0.5, 0.5), k.y * 0.6);
            alb = mix(alb, vec3f(0.66, 0.43, 0.045), net * crawl * 0.8);
            alb = mix(alb, vec3f(0.62, 0.50, 0.42), max(k.x * 0.7, net * (1.0 - crawl) * 0.45));
        }
        case ALOFT: {
            // Fallen bladders, silver leaves, grass that has seen little sun.
            alb = mix(alb, vec3f(0.115, 0.165, 0.095), smoothstep(-0.1, 0.35, c) * 0.5);
            alb = mix(alb, vec3f(0.33, 0.31, 0.25), smoothstep(0.12, 0.42, a) * 0.5);
            if (f2 > 0.0) {
                let k = pads(p, 8.0);
                alb = mix(alb, vec3f(0.55, 0.40, 0.33), (1.0 - smoothstep(0.35, 0.45, k.x)) * step(0.88, k.y) * f2);
            }
        }
        case LILIES: {
            let wet = smoothstep(0.0, 0.3, soil.mat.x);
            alb = mix(alb, vec3f(0.050, 0.044, 0.026), max(smoothstep(0.05, 0.4, -c), wet) * 0.7);
            alb = mix(alb, vec3f(0.105, 0.165, 0.035), smoothstep(0.0, 0.35, a) * 0.6);
            alb = mix(alb, vec3f(0.42, 0.20, 0.27), smoothstep(0.34, 0.5, c) * 0.45);
        }
        case GLASS: {
            let flow = smoothstep(0.2, 0.7, step_z);
            alb = mix(alb, litter * vec3f(0.7, 0.8, 0.8), (1.0 - flow) * 0.55);
            if (flow > 0.0) {
                // Plates of glass over one another, broken in curves; dust and moss in the cracks.
                let k = paving(p + wave_at(p, 64.0).yzw * 6.0, 16.0);
                let k2 = paving(p + 5.0, 4.0);
                let crack = max((1.0 - smoothstep(0.02, 0.10, k.x)) * f8, (1.0 - smoothstep(0.02, 0.10, k2.x)) * f2 * 0.6);
                var gl = mix(vec3f(0.009, 0.009, 0.012), vec3f(0.035, 0.034, 0.042), k.y * k.y);
                gl = mix(gl, vec3f(0.050, 0.018, 0.010), smoothstep(0.1, 0.4, a) * k.z * 0.8);
                gl += vec3f(0.018, 0.019, 0.022) * smoothstep(0.55, 0.9, k2.y) * f2;
                gl = mix(gl, vec3f(0.045, 0.075, 0.020), crack * smoothstep(-0.2, 0.2, a));
                alb = mix(alb, gl, flow * 0.92);
                g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.55 * f8 + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.35 * f2) * flow;
                keep = 0.45 * (1.0 - flow);
            }
        }
        case STORMS: {
            // Mud, runnels, branches torn off and left in rows.
            alb = mix(alb, litter, 0.35);
            alb = mix(alb, vec3f(0.115, 0.072, 0.040), smoothstep(-0.05, 0.3, c) * 0.6);
            let runnel = max(line_at(p + 5.0, 256.0, 0.035) * f32m, line_at(p, 64.0, 0.05) * f8);
            alb = mix(alb, vec3f(0.070, 0.048, 0.030), runnel * 0.7);
            let rows = noised(p * vec3f(0.5, 0.0625, 0.5) + 3.0 * wave_at(p, 256.0).x, i32(NOISE_PERIOD * 0.0625)).x;
            alb = mix(alb, vec3f(0.225, 0.175, 0.115), smoothstep(0.22, 0.4, rows) * f8 * 0.6);
        }
        case VENTS: {
            // Terraces of sinter with their little rims; crusts of sulphur; jungle litter beyond.
            let crust = smoothstep(0.1, 0.6, step_z);
            alb = mix(alb, litter, (1.0 - crust) * 0.5 * smoothstep(0.15, 0.6, soil.make.x));
            alb = mix(alb, vec3f(0.44, 0.35, 0.095), smoothstep(0.15, 0.4, a) * (1.0 - crust) * (1.0 - soil.make.x) * 0.6);
            let z = wave_at(p, 128.0).x * 5.0 + wave_at(p + 9.0, 32.0).x * 1.3 * f32m;
            let t = fract(z * 2.0);
            let lip = smoothstep(0.80, 0.93, t) * f8;
            alb = mix(alb, alb * 1.10 + 0.02, lip * crust);
            alb *= 1.0 - 0.10 * crust * f8 * (1.0 - smoothstep(0.0, 0.12, t));
            g += wave_at(p, 128.0).yzw * 0.5 * lip * crust;
            keep = 0.2;
        }
        case GLOWING: {
            // Dark humus under blue-green moss, crossed by pale threads.
            let net = max(line_at(p, 128.0, 0.035) * f32m, max(line_at(p + 13.0, 32.0, 0.05) * f8, line_at(p + 31.0, 8.0, 0.07) * f2 * 0.8));
            alb = mix(alb, vec3f(0.032, 0.040, 0.046), smoothstep(0.0, 0.4, c) * 0.6);
            alb = mix(alb, vec3f(0.040, 0.125, 0.105), smoothstep(0.0, 0.35, a) * 0.55);
            alb = mix(alb, vec3f(0.115, 0.060, 0.18), smoothstep(0.1, 0.4, -a) * 0.5);
            alb = mix(alb, vec3f(0.30, 0.55, 0.45), net * 0.65);
        }
        default: {}
    }
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), keep);
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

// Steep rock. As ocean_cliff.
fn tropic_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f {
    let n = wave_at(p + 63.0, 32.0).x;
    let steep = smoothstep(0.35, 0.8, slope);
    if (b == TEPUIS) {
        // Beds of pink sandstone, streaked black and ochre by the water that seeps down them.
        let streak = wave_at(p * vec3f(1.0), 64.0).x + 0.6 * wave_at(p + 9.0, 16.0).x * smoothstep(1.5, 4.0, 16.0 / fp);
        let bed = 0.82 + 0.20 * sin(h * 0.16 + 5.0 * wave_at(p, 512.0).x) + 0.14 * sin(h * 0.75 + 3.0 * n) * smoothstep(1.5, 4.0, 8.0 / fp);
        var c = mix(vec3f(0.36, 0.20, 0.125), vec3f(0.43, 0.29, 0.20), smoothstep(-0.2, 0.3, streak)) * bed;
        c = mix(c, vec3f(0.065, 0.052, 0.048), smoothstep(0.08, 0.38, -streak + 0.2 * n) * 0.8);
        // Plants on the ledges.
        c = mix(c, vec3f(0.050, 0.080, 0.022), smoothstep(0.55, 0.95, sin(h * 0.16 + 5.0 * wave_at(p, 512.0).x + 2.2)) * smoothstep(-0.05, 0.25, n) * 0.7);
        return mix(alb, c, steep * 0.95);
    }
    if (b == SINKHOLES) {
        let bed = 0.88 + 0.12 * sin(h * 0.8 + 2.0 * wave_at(p, 128.0).x) * smoothstep(1.2, 3.0, 8.0 / fp) + 0.35 * wave_at(p + 21.0, 8.0).x * smoothstep(1.2, 3.0, 8.0 / fp);
        var c = vec3f(0.42, 0.395, 0.325) * bed;
        c = mix(c, vec3f(0.050, 0.085, 0.024), smoothstep(-0.05, 0.25, n + 0.5 * wave_at(p, 8.0).x) * 0.75);
        return mix(alb, c, steep * 0.9);
    }
    if (b == GLASS) { return mix(alb, vec3f(0.024, 0.023, 0.028) * (1.0 + 1.3 * n), cliff * 0.85); }
    if (b == VENTS) { return mix(alb, vec3f(0.36, 0.23, 0.10), cliff * smoothstep(-0.2, 0.25, n) * 0.7); }
    if (b == SPORES) { return mix(alb, vec3f(0.36, 0.16, 0.06), cliff * smoothstep(-0.1, 0.25, n) * 0.6); }
    if (b == GLOWING) { return mix(alb, vec3f(0.030, 0.095, 0.085), cliff * smoothstep(-0.2, 0.25, n) * 0.7); }
    return mix(alb, vec3f(0.050, 0.085, 0.024), cliff * smoothstep(-0.2, 0.25, n) * 0.7);
}

// The sea near the camera. As ocean_water. `own`: what the fields say of it.
fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f {
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * f8 + 0.4 * wave_at(p + 3.0, 4.0).x * f2;
    let cover = own.x;
    switch (b) {
        case ATOLLS: {
            let k = paving(p + 5.0 * wave_at(p, 32.0).yzw, 32.0);
            let k2 = paving(p + 11.0 + 2.5 * wave_at(p + 3.0, 8.0).yzw, 4.0);
            let head = smoothstep(0.05, 0.4, k.x + 0.35 * a) * smoothstep(1.05 - cover * 1.4, 1.25 - cover * 1.4, k.y + 0.25);
            var coral = mix(vec3f(0.27, 0.19, 0.075), vec3f(0.40, 0.20, 0.19), smoothstep(-0.15, 0.25, a + 0.3 * (k2.y - 0.5)));
            coral *= mix(0.9, 0.55 + 0.7 * smoothstep(0.0, 0.5, k2.x), smoothstep(1.5, 4.0, 4.0 / fp));
            var c = mix(body * (1.0 + 0.3 * a), mix(coral * 0.8, body, 0.15), head * smoothstep(0.02, 0.25, cover) * f32m * 0.95);
            // The islets: sand above the water, darker where it is wet, grass and litter inland.
            let dry_land = own.y + 0.10 * a;
            let isle = smoothstep(0.36, 0.42, dry_land);
            var sand = mix(vec3f(0.40, 0.35, 0.27), vec3f(0.74, 0.68, 0.56), smoothstep(0.40, 0.50, dry_land)) * (1.0 + 0.10 * a);
            sand = mix(sand, mix(vec3f(0.115, 0.165, 0.045), vec3f(0.25, 0.19, 0.10), smoothstep(-0.2, 0.3, a)), smoothstep(0.66, 0.84, dry_land) * 0.85);
            c = mix(c, vec3f(0.72, 0.78, 0.76), smoothstep(0.30, 0.35, dry_land) * (1.0 - isle) * 0.7);
            c = mix(c, sand, isle);
            return vec4f(c, max(isle, 0.35 * head * smoothstep(0.05, 0.4, cover)));
        }
        case MANGROVE: {
            let mud = mix(vec3f(0.050, 0.046, 0.026), vec3f(0.095, 0.078, 0.045), smoothstep(-0.2, 0.3, a));
            return vec4f(mix(body, mud, smoothstep(0.1, 0.7, cover) * 0.8), 0.25 * cover);
        }
        case SPORES, ALOFT, GLOWING: {
            // Dust, froth or blooms, drawn into streaks.
            let q = p + 14.0 * wave_at(p + 90.0, 256.0).yzw;
            let s = noised(q * vec3f(0.125, 0.03125, 0.125), i32(NOISE_PERIOD * 0.03125)).x + 0.5 * noised(q * vec3f(0.5, 0.125, 0.5), i32(NOISE_PERIOD * 0.125)).x * f8;
            var tint = vec3f(0.44, 0.23, 0.065);
            var k = 0.75;
            if (b == ALOFT) { tint = vec3f(0.42, 0.36, 0.29); k = 0.25; }
            if (b == GLOWING) { tint = vec3f(0.09, 0.40, 0.40); k = 0.55; }
            let m = smoothstep(-0.1, 0.35, s + cover * 0.7 - 0.35) * smoothstep(0.02, 0.3, cover);
            return vec4f(mix(body, tint * (1.0 + 0.5 * a), m * k), m * k * 0.5);
        }
        case LILIES: {
            let c = pad_cover(p, cover, fp);
            return vec4f(mix(body * mix(1.0, 0.7, cover), c.rgb * (1.0 + 0.25 * a), c.a), c.a * 0.9);
        }
        case GLASS: {
            let k = paving(p + wave_at(p, 32.0).yzw * 3.0, 16.0);
            return vec4f(mix(body, body * (0.45 + 0.9 * k.y) * (0.55 + 0.5 * smoothstep(0.0, 0.12, k.x)), exp(-depth / 20.0) * f8), 0.0);
        }
        case STORMS: {
            // Foam in ropes along the wind.
            let q = p + 9.0 * wave_at(p + 90.0, 128.0).yzw;
            let s = noised(q * vec3f(0.25, 0.015625, 0.25), i32(NOISE_PERIOD * 0.015625)).x + 0.4 * noised(q * vec3f(1.0, 0.0625, 1.0), i32(NOISE_PERIOD * 0.0625)).x * f8;
            return vec4f(mix(body * (1.0 + 0.3 * a), vec3f(0.58, 0.60, 0.58), smoothstep(0.24, 0.5, s) * 0.55), 0.15);
        }
        default: {}
    }
    return vec4f(body, 0.0);
}

// Pools inland, their colours as the fields have them. Pads on those of the lily world.
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f {
    if (b != LILIES) { return vec4f(body, 0.0); }
    let c = pad_cover(p, 0.72, fp);
    return vec4f(mix(vec3f(0.016, 0.040, 0.028), c.rgb, c.a), c.a * 0.9);
}

// Black glass mirrors the sun and the sky. Added light. `flow`: how much of the ground is glass.
fn glass_shine(n: vec3f, v: vec3f, L: Light, flow: f32, shade: f32) -> vec3f {
    let f = 0.05 + 0.95 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
    let r = reflect(-v, n);
    let spot = pow(max(dot(r, G.sun.xyz), 0.0), 90.0) * 5.0 + pow(max(dot(r, G.sun.xyz), 0.0), 14.0) * 0.35;
    return flow * min(f, 0.16) * (L.sun * spot * shade + (L.sun * 0.10 + L.sky) * smoothstep(-0.3, 0.6, r.y) * 0.9);
}

// Night on the worlds whose life shines: 0 by day.
fn night_life(b: i32) -> f32 {
    if (b != GLOWING && b != SPORES) { return 0.0; }
    return u.bio.w * u.sun.w * (1.0 - smoothstep(-0.10, 0.12, G.sun.y)) * closeness();
}

// Light given by the ground there (times night_life): threads, mats, rings.
fn ground_glow(p: vec3f, soil: Soil, fp: f32) -> vec3f {
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let net = max(line_at(p, 512.0, 0.03), max(line_at(p, 128.0, 0.05) * f32m, line_at(p + 13.0, 32.0, 0.07) * f8));
    let mats = smoothstep(0.0, 0.5, wave_at(p + 401.0, 1024.0).x + 0.6 * wave_at(p + 19.0, 128.0).x);
    let pulse = 0.75 + 0.25 * sin(u.cam.w * 0.9 + 6.0 * wave_at(p, 2048.0).x);
    return u.bio.rgb * (net * (0.25 + 0.6 * mats) + mats * 0.10 + colonies(p).x * 0.3) * pulse * smoothstep(-6.0, 2.0, soil.mat.w) * 0.05;
}

// And by the sea: blooms, and the crests of the waves that disturb them.
fn sea_glow(b: i32, p: vec3f, cover: f32, surf: f32, crest: f32) -> vec3f {
    let streak = 0.5 + 0.9 * wave_at(p * vec3f(1.0), 16.0).x + 0.5 * wave_at(p + 5.0, 4.0).x;
    let bloom = smoothstep(-0.05, 0.65, wave_at(p + 19.0, 256.0).x + 0.6 * wave_at(p + 3.0, 32.0).x + 0.5 * cover - 0.1);
    return u.bio2.rgb * (bloom * bloom * (0.06 + 0.22 * streak + 0.5 * crest) + surf * 1.4) * 0.05;
}
