// The grasslands of one landscape each (Preset::biota 47 to 58) seen from close by: their turf,
// their stones, and the valleys, tables and kopjes that stand on them. Appended to
// ground_drylands.wgsl; the heights come from grassworlds.wgsl (own_step).

const STEPPE: i32 = 47;
const PRAIRIE: i32 = 48;
const VELD: i32 = 49;
const SAHEL: i32 = 50;
const ASPENS: i32 = 51;
const SANDROCK: i32 = 52;
const COPPER: i32 = 53;
const CHALK: i32 = 54;
const MONSOON: i32 = 55;
const SILVERY: i32 = 56;
const SINKS: i32 = 57;
const HEARTLAND: i32 = 58;

fn evenness(b: i32) -> f32 {
    switch (b) {
        case PRAIRIE, MONSOON: { return 0.40; }
        case ASPENS: { return 0.85; }
        default: { return 0.55; }
    }
}

// Metres the ground is raised by. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    switch (b) {
        case STEPPE: { return z * 130.0; }
        case PRAIRIE: { return z * 75.0; }
        case VELD: { return z * 260.0; }
        case SAHEL: { return z * 150.0; }
        case SANDROCK: { return z * 300.0; }
        case COPPER: { return z * 170.0; }
        case CHALK: { return z * 140.0; }
        case MONSOON: { return z * 330.0; }
        case SILVERY: { return z * 120.0; }
        case SINKS: { return z * 230.0; }
        case HEARTLAND: { return z * 260.0; }
        default: { return z * 190.0; }
    }
}

// Walls no plant holds on.
fn sheer(q: vec2f) -> bool { return length(lift_slope(q, 0.0, 6.0, 8.0)) > 1.1; }

// The same for a plant: as the ground is drawn there (vs_land), coarser further away.
fn lift_seen(b: i32, z: f32, q: vec2f) -> f32 {
    let away = max(abs(q.x - G.eye.x), abs(q.y - G.eye.z)) / (GRID * 0.5);
    let s = G.base.w * exp2(max(ceil(log2(max(away / G.base.w, 1e-3))), 0.0));
    let fp = s * (1.0 + smoothstep(0.72, 0.94, away / s)) * 4.0;
    return lift_of(b, step_at(q, fp), vec3f(0.0));
}

// How much of the usual ground shows: the turf has a pattern of its own.
fn usual_floor() -> f32 { return 0.25; }

fn sandy(z: f32) -> f32 { return 0.0; }
fn on_rock(z: f32) -> f32 { return 0.0; }

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let f1 = smoothstep(1.2, 3.0, 1.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    let m = soil.mat.z;
    let green = soil.make.y;
    let wood = smoothstep(0.20, 0.60, soil.make.x);
    let special = smoothstep(1.0, 1.2, m);
    let turf = smoothstep(0.15, 0.65, green + 0.35 * c);

    // Stones and grit where the grass is thin.
    var bone = mix(G.rock.rgb, alb, 0.45);
    var stony = 0.50 * (1.0 - turf);
    if (b == PRAIRIE) { stony *= 0.35; }
    if (b == VELD) { bone = mix(vec3f(0.300, 0.225, 0.165), vec3f(0.190, 0.105, 0.070), step(0.5, fract(wave_at(p, 64.0).x * 7.0))); stony = max(stony, special * 0.8); }
    if (b == SAHEL) { bone = vec3f(0.225, 0.100, 0.062); stony *= 1.0 - special; }
    if (b == SANDROCK) { bone = vec3f(0.480, 0.220, 0.110); }
    if (b == COPPER) { bone = mix(vec3f(0.330, 0.330, 0.290), vec3f(0.090, 0.380, 0.300), step(0.62, fract(wave_at(p + 5.0, 32.0).x * 9.0))); stony = max(stony, special * 0.8); }
    if (b == CHALK) { bone = vec3f(0.680, 0.660, 0.600); stony = max(stony, special * 0.6); }
    if (b == SINKS) { bone = vec3f(0.540, 0.515, 0.450); stony = max(stony, special * 0.8); }
    if (b == HEARTLAND) { bone = vec3f(0.360, 0.170, 0.100); stony *= 1.0 - special; }
    if (b == SILVERY) { bone = vec3f(0.150, 0.155, 0.160); stony = max(stony, special * 0.8); }
    stony *= smoothstep(-0.30, 0.15, a);
    if (stony > 0.0 && f2 > 0.0) {
        let k = paving(p + wave_at(p, 16.0).yzw * 0.8, 2.0);
        let k2 = paving(p + 7.0, 8.0);
        let stone = smoothstep(0.10, 0.24, k.x) * step(0.52, k.y) * f2;
        let block = smoothstep(0.08, 0.16, k2.x) * step(0.90, k2.y) * f8;
        alb = mix(alb, bone * (0.55 + 0.9 * k.z), stony * max(stone * 0.55, block * 0.75));
        g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.5 * stone + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.7 * block) * stony;
    }
    // Turf: tussocks side by side, each its own tone, leaning with the wind, thatch between them.
    if (turf > 0.0) {
        let t = paving(p + wave_at(p, 8.0).yzw * 0.7, 1.0);
        let t4 = paving(p + 13.0 + wave_at(p, 16.0).yzw, 4.0);
        let lie = noised(p * vec3f(0.5, 0.125, 0.5) + wave_at(p + 5.0, 64.0).yzw * 0.6, i32(NOISE_PERIOD * 0.125));
        alb *= 1.0 + turf * ((0.50 * (t.z - 0.5) - 0.45 * smoothstep(0.18, 0.0, t.x)) * f1 + 0.38 * (t4.y - 0.5) * f2 + 0.70 * lie.x * f2 + 0.38 * a + 0.30 * c);
        g += ((vec3f(t.y, t.z, fract(t.y * 7.0)) - 0.5) * 0.34 * f1 + lie.yzw * 0.22 * f2) * turf;
        // Dry stems in the green, green shoots in the dry.
        let warm = mix(alb * vec3f(1.28, 1.02, 0.70), alb * vec3f(0.72, 0.98, 0.74), step(0.5, t4.z));
        alb = mix(alb, warm, turf * smoothstep(0.05, 0.35, abs(c)) * 0.55);
    }
    switch (b) {
        case STEPPE: {
            // Wormwood in grey rounds on the bare earth; the salt margin, cracked and red.
            let k = paving(p + wave_at(p, 8.0).yzw * 0.8, 4.0);
            let round = smoothstep(0.08, 0.26, k.x) * step(k.y, 0.55) * f2 * (1.0 - turf) * smoothstep(0.05, 0.20, m);
            alb = mix(alb, mix(vec3f(0.205, 0.200, 0.135), vec3f(0.275, 0.250, 0.175), k.z), round * 0.6);
            alb = mix(alb, mix(vec3f(0.390, 0.095, 0.036), vec3f(0.450, 0.300, 0.050), step(0.5, k.y)), special * smoothstep(-0.05, 0.30, c) * 0.40);
            let salt = smoothstep(0.42, 0.55, alb0.b / max(alb0.r, 1e-3)) * smoothstep(0.26, 0.40, l);
            let seam = 1.0 - smoothstep(0.02, 0.09, paving(p + wave_at(p, 32.0).yzw * 1.5, 16.0).x);
            alb = mix(alb, alb * vec3f(0.70, 0.58, 0.50), salt * seam * f8 * 0.6);
        }
        case PRAIRIE: {
            // Heads of flowers, a whole slope of one kind; ash and new shoots after a fire.
            let k = paving(p + 3.0, 1.0);
            let bloom = special * step(0.45, k.y) * smoothstep(0.06, 0.18, k.x);
            alb = mix(alb, alb0 * 1.5, bloom * mix(0.25, 0.6, f1));
            let ash = smoothstep(0.060, 0.034, l);
            alb = mix(alb, vec3f(0.105, 0.155, 0.032), ash * smoothstep(0.10, 0.32, c) * 0.55);
        }
        case VELD: {
            // Red earth between the tussocks.
            alb = mix(alb, vec3f(0.330, 0.135, 0.064), smoothstep(0.05, 0.36, -c) * (1.0 - turf * 0.6) * (1.0 - special) * 0.55);
            // Granite: rounded slabs with lichen, dark cracks between.
            let k = paving(p + wave_at(p, 32.0).yzw * 2.2, 16.0);
            let crack = 1.0 - smoothstep(0.02, 0.09, k.x);
            var slab = mix(vec3f(0.330, 0.255, 0.195), vec3f(0.235, 0.175, 0.135), k.y) * (1.0 + 0.5 * c);
            slab = mix(slab, vec3f(0.365, 0.300, 0.090), smoothstep(0.18, 0.36, wave_at(p + 77.0, 8.0).x + 0.4 * c) * 0.5 * f8);
            alb = mix(alb, slab * (1.0 - 0.65 * crack * f8), special * 0.75);
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.6 * special * f8;
        }
        case SAHEL: {
            // Bare crust, sealed by the rain, with threads of sand; mud split into plates.
            let sealed = (1.0 - turf) * (1.0 - special);
            alb = mix(alb, vec3f(0.510, 0.350, 0.200), sealed * smoothstep(-0.15, 0.50, c) * 0.35);
            let k = paving(p + wave_at(p, 32.0).yzw * 1.2, 8.0);
            let k2 = paving(p + 5.0, 2.0);
            let seam = max((1.0 - smoothstep(0.02, 0.09, k.x)) * f8, (1.0 - smoothstep(0.03, 0.11, k2.x)) * f2 * 0.6);
            alb *= 1.0 + special * (0.14 * (k.y - 0.5) * f8 + 0.12 * smoothstep(0.24, 0.10, k.x) * f8);
            alb = mix(alb, alb * vec3f(0.48, 0.40, 0.34), special * seam * 0.8);
            g += (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.12 * f2 * special;
        }
        case ASPENS: {
            // A carpet of fallen leaves, brightest where they fell last.
            let k = paving(p + wave_at(p, 4.0).yzw * 0.5, 1.0);
            let leaf = mix(vec3f(0.190, 0.120, 0.050), mix(vec3f(0.460, 0.290, 0.040), alb0 * 1.25, 0.5), smoothstep(-0.25, 0.25, c) * mix(0.7, k.z * 1.3, f1));
            alb = mix(alb, leaf, wood * 0.72);
            alb = mix(alb, vec3f(0.115, 0.150, 0.048), wood * smoothstep(0.10, 0.32, -a) * 0.6);
            alb = mix(alb, mix(vec3f(0.185, 0.130, 0.360), vec3f(0.360, 0.320, 0.400), step(0.6, k.y)), special * step(0.45, k.z) * mix(0.25, 0.55, f1));
        }
        case SANDROCK: {
            // Slickrock: thin beds laid down by the wind, curved, one cutting the other.
            let q = p + 22.0 * wave_at(p + 9.0, 64.0).yzw;
            let lam = 0.5 + 0.5 * sin(dot(q, vec3f(0.9, 0.5, 0.7)) * 1.5);
            let k = paving(p + wave_at(p, 64.0).yzw * 3.0, 32.0);
            var slick = mix(vec3f(0.370, 0.140, 0.068), vec3f(0.540, 0.275, 0.135), mix(0.5, lam, 0.30 * f8)) * (0.86 + 0.28 * k.y);
            slick *= 1.0 - 0.45 * (1.0 - smoothstep(0.01, 0.05, k.x)) * f8;
            alb = mix(alb, slick, special * 0.75);
            // Sand drifts, and the dark crust that holds them.
            alb = mix(alb, vec3f(0.500, 0.255, 0.125), (1.0 - special) * (1.0 - turf) * smoothstep(0.08, 0.38, c) * 0.45);
            alb = mix(alb, vec3f(0.130, 0.080, 0.058), (1.0 - special) * (1.0 - turf) * smoothstep(0.12, 0.36, -c) * 0.40);
        }
        case COPPER: {
            // Crusts of malachite in rings, blue in their cracks.
            let k = paving(p + wave_at(p, 8.0).yzw * 1.2, 4.0);
            let ring = 0.5 + 0.22 * sin(k.x * 14.0);
            let crust = mix(vec3f(0.105, 0.270, 0.205), vec3f(0.250, 0.410, 0.340), ring * f2 + 0.5 * (1.0 - f2));
            alb = mix(alb, crust * (0.75 + 0.5 * k.y), special * 0.45);
            alb = mix(alb, vec3f(0.060, 0.135, 0.230), special * smoothstep(0.10, 0.03, k.x) * f2 * 0.4);
            alb = mix(alb, vec3f(0.300, 0.145, 0.065), (1.0 - special) * (1.0 - turf) * smoothstep(0.16, 0.42, -c) * 0.40);
        }
        case CHALK: {
            // Pavement: blocks of white stone parted by dark grikes with ferns in them.
            let bare = (1.0 - turf) * smoothstep(-0.05, 0.25, a);
            let k = paving(p * vec3f(1.0, 1.0, 1.0) + wave_at(p, 16.0).yzw * 0.8, 8.0);
            let k2 = paving(p + 5.0, 2.0);
            let grike = (1.0 - smoothstep(0.03, 0.11, k.x)) * f8;
            alb = mix(alb, vec3f(0.670, 0.650, 0.590) * (0.86 + 0.24 * k.y), bare * 0.6);
            alb = mix(alb, mix(vec3f(0.120, 0.112, 0.090), vec3f(0.130, 0.170, 0.070), step(0.5, k.z)), bare * grike * 0.8);
            alb *= 1.0 - 0.30 * bare * (1.0 - smoothstep(0.03, 0.14, k2.x)) * f2;
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * bare * f8;
        }
        case MONSOON: {
            // Soaked ground: puddles, mud, new blades; streaked rock on the loaves.
            let damp = smoothstep(0.35, 0.65, m) * (1.0 - special);
            alb = mix(alb, vec3f(0.095, 0.070, 0.045), damp * smoothstep(0.14, 0.36, -c) * 0.50);
            alb = mix(alb, vec3f(0.125, 0.205, 0.036), damp * smoothstep(0.02, 0.34, c) * 0.35);
            let run = noised(p * vec3f(0.0625, 0.015625, 0.0625), i32(NOISE_PERIOD * 0.015625)).x;
            alb = mix(alb, mix(vec3f(0.250, 0.215, 0.185), vec3f(0.070, 0.062, 0.058), smoothstep(-0.10, 0.25, run)), special * 0.7);
        }
        case SILVERY: {
            // Slate in leaves, on edge.
            let k = paving(p * vec3f(1.0, 0.3, 1.0) + wave_at(p, 32.0).yzw, 2.0);
            alb = mix(alb, mix(vec3f(0.080, 0.086, 0.094), vec3f(0.190, 0.196, 0.200), k.y), special * 0.7 * mix(0.5, 1.0, f2));
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.6 * special * f2;
            // Gusts, lying one behind the other.
            let gust = noised(p * vec3f(0.03125, 0.0078125, 0.03125) + wave_at(p + 5.0, 256.0).yzw * 0.7, i32(NOISE_PERIOD * 0.0078125)).x;
            alb *= 1.0 + 0.45 * turf * gust;
        }
        case SINKS: {
            let bare = (1.0 - turf) * smoothstep(-0.05, 0.25, a);
            let k = paving(p + wave_at(p, 16.0).yzw * 0.8, 8.0);
            let grike = (1.0 - smoothstep(0.03, 0.11, k.x)) * f8;
            alb = mix(alb, vec3f(0.535, 0.510, 0.445) * (0.84 + 0.28 * k.y), bare * 0.55);
            alb = mix(alb, vec3f(0.115, 0.125, 0.062), bare * grike * 0.8);
            alb = mix(alb, vec3f(0.360, 0.190, 0.105), (1.0 - turf) * smoothstep(0.14, 0.40, -c) * 0.40);
        }
        case HEARTLAND: {
            if (special > 0.0) {
                // Ripples of the great dunes.
                let r = ripples(p, 4.0);
                let r2 = ripples(p + 9.0, 1.0);
                g += (r.yzw * 0.24 * smoothstep(1.5, 4.0, 4.0 / fp) + r2.yzw * 0.20 * f1) * special;
                alb *= 1.0 + special * (0.30 * r.x * smoothstep(1.5, 4.0, 4.0 / fp) + 0.22 * r2.x * f1);
            }
            alb = mix(alb, vec3f(0.345, 0.135, 0.074), (1.0 - special) * (1.0 - turf) * smoothstep(0.06, 0.36, -c) * 0.45);
            alb = mix(alb, vec3f(0.150, 0.095, 0.045), wood * 0.55);
        }
        default: {}
    }
    // Mud by the water.
    alb = mix(alb, vec3f(0.070, 0.056, 0.038), smoothstep(0.02, 0.35, soil.mat.x) * select(0.65, 0.12, b == CHALK || b == COPPER));
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), 0.4);
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

// Steep rock. As ocean_cliff.
fn tropic_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f {
    if (cliff <= 0.0) { return alb; }
    let n = wave_at(p + 63.0, 32.0).x;
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let far = smoothstep(1.5, 4.0, 64.0 / fp);
    // Beds of every thickness, worn into ribs.
    let y = h + 9.0 * wave_at(p, 1024.0).x + 1.2 * n;
    let r0 = mix(0.5, fract(sin(floor(y / 19.0) * 12.9898) * 43758.547), far);
    let r1 = mix(0.5, fract(sin(floor(y / 5.0) * 78.233) * 43758.547), f8);
    let joint = (1.0 - smoothstep(0.03, 0.12, fract(y / 5.0))) * f8 + (1.0 - smoothstep(0.02, 0.07, fract(y / 19.0))) * far;
    let rib = noised(p * vec3f(0.0625, 0.015625, 0.0625), i32(NOISE_PERIOD * 0.015625)).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let grit = 1.0 + 0.6 * wave_at(p, 4.0).x * f2;
    let t = 0.6 * r0 + 0.4 * r1;
    var c = mix(vec3f(0.180, 0.160, 0.140), vec3f(0.310, 0.280, 0.240), t);
    var stain = vec3f(0.070, 0.062, 0.050);
    switch (b) {
        // Loess stands upright, in columns.
        case PRAIRIE: { c = mix(vec3f(0.390, 0.300, 0.180), vec3f(0.480, 0.385, 0.245), t); stain = vec3f(0.230, 0.165, 0.095); }
        case VELD: { c = mix(vec3f(0.150, 0.105, 0.080), vec3f(0.340, 0.230, 0.155), t); stain = vec3f(0.330, 0.250, 0.070); }
        case SAHEL: { c = mix(mix(vec3f(0.440, 0.300, 0.200), vec3f(0.330, 0.140, 0.080), smoothstep(0.35, 0.65, t)), vec3f(0.170, 0.070, 0.045), smoothstep(0.75, 0.90, t)); stain = vec3f(0.095, 0.045, 0.034); }
        case SANDROCK: { c = mix(mix(vec3f(0.310, 0.098, 0.050), vec3f(0.480, 0.195, 0.088), smoothstep(0.1, 0.55, t)), vec3f(0.590, 0.370, 0.220), smoothstep(0.72, 0.92, t)); stain = vec3f(0.095, 0.042, 0.032); }
        case COPPER: { c = mix(vec3f(0.150, 0.170, 0.155), vec3f(0.300, 0.300, 0.255), t); stain = vec3f(0.070, 0.360, 0.290); }
        case CHALK: { c = mix(vec3f(0.560, 0.535, 0.475), vec3f(0.730, 0.715, 0.665), t); stain = vec3f(0.330, 0.310, 0.255); }
        case MONSOON: { c = mix(vec3f(0.165, 0.140, 0.122), vec3f(0.290, 0.250, 0.215), t); stain = vec3f(0.050, 0.046, 0.042); }
        case SINKS: { c = mix(vec3f(0.390, 0.365, 0.310), vec3f(0.600, 0.570, 0.500), t); stain = vec3f(0.120, 0.135, 0.070); }
        case HEARTLAND: { c = mix(mix(vec3f(0.270, 0.092, 0.058), vec3f(0.420, 0.170, 0.095), smoothstep(0.1, 0.6, t)), vec3f(0.500, 0.340, 0.220), smoothstep(0.75, 0.92, t)); stain = vec3f(0.095, 0.045, 0.036); }
        case SILVERY: { c = mix(vec3f(0.078, 0.084, 0.092), vec3f(0.200, 0.206, 0.212), t); stain = vec3f(0.230, 0.240, 0.190); }
        default: {}
    }
    c *= (1.0 - 0.30 * joint) * (1.0 + 0.9 * rib) * grit;
    // Broken into blocks along its joints, down to those a hand could move.
    let k = paving(p + wave_at(p, 32.0).yzw * 1.5, 8.0);
    let k2 = paving(p + 21.0 + wave_at(p, 8.0).yzw * 0.4, 2.0);
    c *= 1.0 + (0.55 * (k.y - 0.5) - 0.55 * smoothstep(0.12, 0.02, k.x)) * f8 + (0.40 * (k2.y - 0.5) - 0.40 * smoothstep(0.14, 0.02, k2.x)) * f2;
    c = mix(c, stain, smoothstep(0.10, 0.42, rib + 0.5 * wave_at(p + 9.0, 64.0).x) * 0.40);
    return mix(alb, c, cliff * 0.88);
}

fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f { return vec4f(body, 0.0); }

fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f {
    if (b == SAHEL || b == STEPPE || b == COPPER || b == CHALK || b == SINKS) { return vec4f(body, 0.0); }
    if (b == MONSOON) {
        // Brown with silt, grass standing in it.
        let drift = wave_at(p + 19.0, 64.0).x + 0.5 * wave_at(p + 7.0, 16.0).x;
        let mud = mix(vec3f(0.150, 0.108, 0.060), vec3f(0.095, 0.088, 0.052), smoothstep(-0.2, 0.3, drift));
        let blades = smoothstep(0.10, 0.34, wave_at(p + 77.0, 32.0).x + 0.4 * wave_at(p + 7.0, 8.0).x);
        return vec4f(mix(mix(body, mud, 0.85), vec3f(0.110, 0.165, 0.038), blades * 0.6), 0.45 * blades);
    }
    // Dark water over peat; pads and weed where it is still.
    let peat = mix(vec3f(0.010, 0.016, 0.016), vec3f(0.026, 0.028, 0.014), smoothstep(-0.2, 0.3, wave_at(p + 3.0, 64.0).x));
    let k = paving(p + wave_at(p, 16.0).yzw, 2.0);
    let mat_ = smoothstep(0.12, 0.34, wave_at(p + 19.0, 32.0).x + 0.4 * wave_at(p + 7.0, 8.0).x);
    let pad = mat_ * mix(0.5, smoothstep(0.08, 0.18, k.x), smoothstep(1.5, 4.0, 2.0 / fp));
    return vec4f(mix(mix(body, peat, 0.86), vec3f(0.060, 0.092, 0.026) * (0.7 + 0.6 * k.y), pad * 0.7), 0.6 * pad);
}
