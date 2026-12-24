// The arid lands of one landscape each (Preset::biota 37 to 46) seen from close by: their stones
// and soils, and the mesas, ravines, reefs and craters that stand on them. Appended to
// ground_drylands.wgsl; the heights come from aridworlds.wgsl (own_step).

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

fn medi(b: i32) -> bool { return b == MIDSEA || b == PROVENCE; }

fn evenness(b: i32) -> f32 {
    switch (b) {
        case MIDSEA, PROVENCE: { return 1.35; }
        case FOGLAND, STRIPED, GULLIED: { return 0.60; }
        case YOUNG: { return 0.70; }
        default: { return 1.0; }
    }
}

// Metres the ground is raised by. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    switch (b) {
        case MESAS: { return z * 390.0; }
        case FOGLAND: { return z * 225.0; }
        case MIDSEA: { return z * 175.0; }
        case PROVENCE: { return z * 240.0; }
        case GULLIED: { return z * 150.0; }
        case FLESHY: { return z * 230.0; }
        case STRIPED: { return z * 400.0; }
        case VIOLET: { return z * 190.0; }
        case YOUNG: { return z * 340.0; }
        default: { return z * 135.0; }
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

// How much of the usual ground shows: these woods let the sun in, and their soils have a pattern
// of their own.
fn usual_floor() -> f32 { return 0.30; }

fn sandy(z: f32) -> f32 { return select(0.0, smoothstep(0.012, 0.07, z), biota() == FOGLAND); }
fn on_rock(z: f32) -> f32 { return 0.0; }

// Coral turned to stone: walls that wind, grooves between them. x: 0 groove, 1 wall; yzw: slope.
fn brain(p: vec3f, lam: f32) -> vec4f {
    let n = wave_at(p + wave_at(p + 40.0, lam * 2.0).yzw * lam * 0.35, lam);
    let a = sqrt(n.x * n.x + 0.0016);
    let t = smoothstep(0.03, 0.20, a);
    return vec4f(t, n.yzw * sign(n.x) * step(a, 0.20));
}

// The beds of the clay hills, level from one to the next: a tint for each.
fn clay_beds(h: f32, p: vec3f, fp: f32) -> vec3f {
    let y = h + 14.0 * wave_at(p, 2048.0).x + 3.0 * wave_at(p + 5.0, 256.0).x;
    var c = vec3f(1.0);
    var thick = 21.0;
    for (var i = 0; i < 2; i++) {
        let t = y / thick;
        let k = floor(t) + f32(i) * 57.0;
        let e = clamp(2.0 * fp / thick, 0.10, 1.0);
        let r = mix(fract(sin(k * 12.9898) * 43758.547), fract(sin((k + 1.0) * 12.9898) * 43758.547), smoothstep(1.0 - e, 1.0, fract(t)));
        let show = smoothstep(0.7, 0.2, fp / thick) * select(0.6, 1.0, i == 0);
        var tint = mix(vec3f(0.62, 0.50, 0.50), vec3f(1.18, 0.86, 0.74), smoothstep(0.10, 0.40, r));
        tint = mix(tint, vec3f(1.30, 1.28, 1.20), smoothstep(0.55, 0.75, r));
        tint = mix(tint, vec3f(0.86, 0.92, 0.92), smoothstep(0.88, 0.95, r));
        c *= mix(vec3f(1.0), tint, show);
        thick = 5.3;
    }
    return c;
}

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    let z = soil.make.z;
    let m = soil.mat.z;
    let green = soil.make.y;
    let sand = sandy(z);
    let firm = 1.0 - sand;
    if (sand > 0.0) {
        let r = ripples(p, 4.0);
        let r2 = ripples(p + 9.0, 1.0);
        let r1 = smoothstep(1.5, 4.0, 4.0 / fp);
        let rs = smoothstep(1.2, 3.0, 1.0 / fp);
        g += (r.yzw * 0.24 * r1 + r2.yzw * 0.20 * rs) * sand;
        alb *= 1.0 + sand * (0.30 * r.x * r1 + 0.22 * r2.x * rs + 0.05 * a);
    }
    // Stones on the bare ground, each its own tone.
    var stony = 0.55;
    if (medi(b)) { stony = 0.75 * smoothstep(0.75, 0.30, m) * smoothstep(0.05, 0.25, m); }
    if (b == GULLIED) { stony = 0.18; }
    if (b == STRIPED || b == FOSSIL) { stony = 0.40; }
    if (b == YOUNG) { stony = 0.65 * (1.0 - smoothstep(0.9, 1.2, m)); }
    stony *= firm * smoothstep(-0.30, 0.15, a) * (1.0 - 0.6 * green);
    if (stony > 0.0 && f2 > 0.0) {
        let k = paving(p + wave_at(p, 16.0).yzw * 0.8, 2.0);
        let k2 = paving(p + 7.0, 8.0);
        let stone = smoothstep(0.10, 0.24, k.x) * step(0.42, k.y) * f2;
        let block = smoothstep(0.08, 0.16, k2.x) * step(0.88, k2.y) * f8;
        var bone = mix(G.rock.rgb, alb, 0.45);
        if (medi(b)) { bone = vec3f(0.520, 0.480, 0.405); }
        if (b == FOGLAND) { bone = mix(vec3f(0.560, 0.520, 0.450), vec3f(0.130, 0.110, 0.100), step(0.62, k.y)); }
        if (b == FOSSIL) { bone = vec3f(0.600, 0.450, 0.370); }
        if (b == YOUNG) { bone = vec3f(0.075, 0.064, 0.060); }
        alb = mix(alb, bone * (0.55 + 0.9 * k.z), stony * max(stone * 0.60, block * 0.75));
        g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.5 * stone + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.7 * block) * stony;
    }
    switch (b) {
        case MESAS: {
            // Red sand in drifts, slickrock laid in thin curved beds.
            alb = mix(alb, vec3f(0.480, 0.210, 0.095), smoothstep(0.08, 0.38, c) * 0.5 * (1.0 - 0.5 * green));
            let slick = smoothstep(0.10, 0.35, a) * smoothstep(0.25, 0.5, z);
            let q = p + 18.0 * wave_at(p + 9.0, 64.0).yzw;
            alb = mix(alb, mix(vec3f(0.520, 0.250, 0.125), vec3f(0.390, 0.145, 0.065), 0.5 + 0.5 * sin(dot(q, vec3f(0.9, 0.5, 0.7)) * 1.6) * f8), slick * 0.55);
            alb = mix(alb, vec3f(0.260, 0.225, 0.110), green * smoothstep(0.05, 0.3, -c) * 0.55);
        }
        case FOGLAND: {
            // Crusts of lichen: orange and grey green, in rounds that touch.
            let film = firm * smoothstep(0.20, 0.55, m);
            let k = paving(p + wave_at(p, 8.0).yzw * 0.8, 4.0);
            let round = smoothstep(0.05, 0.22, k.x) * f2;
            let tone = mix(mix(vec3f(0.260, 0.290, 0.200), vec3f(0.160, 0.200, 0.105), k.z), vec3f(0.470, 0.215, 0.050), step(0.60, k.y));
            alb = mix(alb, tone, film * mix(0.45, round * 0.95, f2) * smoothstep(-0.30, 0.10, a));
        }
        case MIDSEA, PROVENCE: {
            let wood = smoothstep(0.20, 0.60, soil.make.x);
            let gold = smoothstep(0.28, 0.14, m) * smoothstep(0.35, 0.75, green);
            let scrub = smoothstep(0.42, 0.56, m) * smoothstep(1.05, 0.85, m);
            let bloom = smoothstep(1.02, 1.25, m);
            // Red earth between the white stones.
            alb = mix(alb, vec3f(0.360, 0.170, 0.085), smoothstep(0.05, 0.35, -c) * (1.0 - gold) * (1.0 - wood) * smoothstep(0.7, 0.3, green) * 0.50);
            // Slabs of limestone breaking the surface, furrowed by the rain.
            let slab = smoothstep(0.16, 0.34, a) * (1.0 - gold) * (1.0 - bloom) * (1.0 - 0.6 * wood) * smoothstep(0.02, 0.2, m);
            let rill = noised(p * vec3f(0.5, 0.0625, 0.5), i32(NOISE_PERIOD * 0.0625));
            alb = mix(alb, vec3f(0.570, 0.535, 0.460) * (1.0 + 0.9 * rill.x * f2), slab * 0.70);
            g += rill.yzw * 0.35 * slab * f2;
            // Straw lying over, still green in the hollows.
            alb = mix(alb, mix(vec3f(0.470, 0.350, 0.145), vec3f(0.300, 0.265, 0.105), smoothstep(-0.2, 0.3, c)), gold * 0.60);
            // Thyme and rosemary close to the ground.
            alb = mix(alb, mix(vec3f(0.090, 0.105, 0.045), vec3f(0.165, 0.175, 0.090), smoothstep(-0.25, 0.25, a)), smoothstep(-0.05, 0.25, c) * (1.0 - gold) * (1.0 - bloom) * max(scrub, 0.35) * 0.65);
            // Needles and dead leaves under the trees.
            alb = mix(alb, mix(vec3f(0.225, 0.125, 0.060), vec3f(0.135, 0.095, 0.050), smoothstep(-0.2, 0.3, c)), wood * 0.75);
            alb = mix(alb, vec3f(0.215, 0.145, 0.310), bloom * smoothstep(-0.15, 0.15, a + 0.5 * c) * 0.50);
        }
        case GULLIED: {
            // Clay swollen and dried again: a skin like popcorn, rills down every side.
            let clay = smoothstep(0.35, 0.10, green);
            let k = paving(p + wave_at(p, 8.0).yzw, 1.0);
            let crumb = smoothstep(1.2, 3.0, 1.0 / fp);
            alb *= 1.0 + clay * (0.28 * (k.z - 0.5) - 0.30 * (1.0 - smoothstep(0.02, 0.12, k.x))) * crumb;
            let r = wave_at(p + 23.0, 8.0);
            let rill = 1.0 - smoothstep(0.02, 0.10, abs(r.x));
            alb *= 1.0 - 0.07 * rill * clay * f2;
            g += (r.yzw * sign(r.x) * 0.12 * smoothstep(0.25, 0.0, abs(r.x)) * f2 + (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * crumb) * clay;
            // Fine beds, level from hill to hill.
            alb *= mix(vec3f(1.0), clay_beds(h, p, fp), clay);
            alb = mix(alb, vec3f(0.350, 0.275, 0.130), (1.0 - clay) * smoothstep(-0.1, 0.3, c) * 0.45);
        }
        case FLESHY: {
            // Mats of stonecrop, each its own colour, over coarse sand.
            let k = paving(p + wave_at(p, 16.0).yzw * 1.2, 4.0);
            let mats = smoothstep(0.06, 0.20, k.x) * step(k.y, 0.15 + 0.80 * green) * f2;
            var tone = mix(vec3f(0.120, 0.215, 0.100), vec3f(0.200, 0.290, 0.240), k.z);
            tone = mix(tone, vec3f(0.400, 0.095, 0.070), step(0.80, fract(k.y * 9.0)));
            tone = mix(tone, vec3f(0.520, 0.110, 0.300), step(0.70, fract(k.z * 7.0)) * smoothstep(1.0, 1.25, m));
            alb = mix(alb, mix(tone, alb, 0.35), mats * 0.75);
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * mats;
            alb = mix(alb, vec3f(0.460, 0.330, 0.210), smoothstep(0.12, 0.42, c) * (1.0 - green) * 0.4);
        }
        case STRIPED: {
            // The edges of the beds: thin lines that follow the height.
            alb *= mix(vec3f(1.0), clay_beds(h * 0.8, p, fp), 0.8 * (1.0 - 0.8 * green));
            let y = h + 6.0 * wave_at(p, 512.0).x + 1.2 * wave_at(p + 5.0, 64.0).x;
            let k = floor(y * 0.35);
            let r = fract(sin(k * 12.9898) * 43758.547);
            alb *= 1.0 + (0.42 * (r - 0.5) * f8 + 0.12 * sin(y * 6.0) * smoothstep(1.2, 3.0, 1.0 / fp)) * (1.0 - 0.7 * green);
            alb = mix(alb, vec3f(0.540, 0.350, 0.215), smoothstep(0.10, 0.42, c) * 0.45);
        }
        case VIOLET: {
            let gem = smoothstep(1.0, 1.25, m);
            // Glittering points of quartz in the lilac sand.
            let k = paving(p + 3.0, 1.0);
            let spark = step(0.90, k.y) * smoothstep(1.2, 3.0, 1.0 / fp);
            alb = mix(alb, mix(vec3f(0.700, 0.620, 0.760), vec3f(0.300, 0.110, 0.480), k.z), spark * mix(0.40, 0.75, gem));
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * (0.25 + 0.9 * gem) * smoothstep(1.2, 3.0, 1.0 / fp);
            alb = mix(alb, vec3f(0.160, 0.090, 0.215), smoothstep(0.10, 0.40, -c) * 0.40 * (1.0 - gem));
            alb = mix(alb, vec3f(0.520, 0.400, 0.560), smoothstep(0.15, 0.45, c) * 0.35 * (1.0 - gem));
        }
        case YOUNG: {
            let mats = smoothstep(0.95, 1.2, m);
            let film = smoothstep(0.15, 0.5, green) * (1.0 - mats);
            let lava = smoothstep(0.085, 0.050, l) * (1.0 - film) * (1.0 - mats);
            // Ropes and slabs of cooled lava.
            let q = p + 22.0 * wave_at(p + 90.0, 64.0).yzw;
            let rope = noised(q * vec3f(0.5, 0.125, 0.5), i32(NOISE_PERIOD * 0.125));
            let k = paving(p + wave_at(p, 32.0).yzw * 2.0, 16.0);
            let crack = 1.0 - smoothstep(0.015, 0.05, k.x);
            alb *= 1.0 + lava * (1.1 * rope.x * f2 + 0.4 * (k.y - 0.5) * f8);
            alb = mix(alb, vec3f(0.012, 0.010, 0.010), lava * crack * f8 * 0.8);
            g += rope.yzw * 0.55 * lava * f2 + (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * lava * f8;
            // Mats in terraced rounds, slimy green elsewhere.
            let w = 0.5 + 0.5 * sin(a * 26.0 + 6.0 * c);
            alb = mix(alb, mix(vec3f(0.300, 0.115, 0.024), vec3f(0.250, 0.200, 0.034), w), mats * 0.45);
            alb = mix(alb, mix(vec3f(0.050, 0.076, 0.026), vec3f(0.116, 0.118, 0.044), smoothstep(-0.2, 0.3, c)), film * 0.6);
            alb = mix(alb, vec3f(0.250, 0.110, 0.050), (1.0 - lava) * (1.0 - film) * (1.0 - mats) * smoothstep(0.05, 0.4, c) * 0.4);
        }
        case FOSSIL: {
            // Heads of brain coral, pocked slabs, broken branches.
            let reef = smoothstep(0.85, 1.2, m);
            let show = max(reef, smoothstep(0.02, 0.30, a) * 0.45) * (1.0 - 0.8 * green);
            let r = brain(p, 16.0);
            let r2 = brain(p + 31.0, 4.0);
            alb *= 1.0 + show * ((0.45 * r.x - 0.30) * f8 + (0.40 * r2.x - 0.28) * f2);
            g += (r.yzw * 1.1 * f8 + r2.yzw * 0.8 * f2) * show;
            let k = paving(p + 11.0, 32.0);
            alb = mix(alb, alb * mix(vec3f(1.15, 0.86, 0.80), vec3f(0.95, 1.0, 0.98), k.y), show * 0.7 * f8);
            alb = mix(alb, vec3f(0.660, 0.590, 0.500), smoothstep(0.12, 0.40, c) * 0.45);
        }
        default: {}
    }
    // Mud by the water.
    alb = mix(alb, alb * vec3f(0.50, 0.46, 0.42), smoothstep(0.02, 0.35, soil.mat.x) * select(0.7, 0.15, b == YOUNG));
    if (b == GULLIED || b == STRIPED) { return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz))); }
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
    // Beds of every thickness, hard ones standing out, worn into ribs.
    let y = h + 9.0 * wave_at(p, 1024.0).x + 1.2 * n;
    let k0 = floor(y / 23.0);
    let k1 = floor(y / 6.0);
    let r0 = mix(0.5, fract(sin(k0 * 12.9898) * 43758.547), far);
    let r1 = mix(0.5, fract(sin(k1 * 78.233) * 43758.547), f8);
    let joint = (1.0 - smoothstep(0.03, 0.12, fract(y / 6.0))) * f8 + (1.0 - smoothstep(0.02, 0.07, fract(y / 23.0))) * far;
    let rib = noised(p * vec3f(0.0625, 0.015625, 0.0625), i32(NOISE_PERIOD * 0.015625)).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let grit = 1.0 + 0.6 * wave_at(p, 4.0).x * f2;
    let t = 0.6 * r0 + 0.4 * r1;
    var c = G.rock.rgb;
    var stain = vec3f(0.060, 0.044, 0.036);
    var wash = 0.55;
    switch (b) {
        case MESAS: {
            c = mix(mix(vec3f(0.300, 0.085, 0.040), vec3f(0.480, 0.175, 0.075), smoothstep(0.1, 0.6, t)), vec3f(0.600, 0.360, 0.210), smoothstep(0.70, 0.92, t));
            stain = vec3f(0.085, 0.036, 0.028);
        }
        case MIDSEA, PROVENCE: {
            c = mix(vec3f(0.440, 0.405, 0.340), vec3f(0.660, 0.620, 0.540), t);
            // Rust and grey where the water seeps.
            c = mix(c, vec3f(0.460, 0.280, 0.150), smoothstep(0.10, 0.34, wave_at(p + 131.0, 64.0).x) * 0.45);
            if (b == PROVENCE) {
                // Whiter, and red where the ground is.
                c = c * 1.06 + 0.02;
                let warm = smoothstep(2.0, 3.2, alb.r / max(alb.b, 1e-3));
                c = mix(c, mix(vec3f(0.300, 0.085, 0.045), vec3f(0.470, 0.180, 0.085), t), warm);
            }
            stain = vec3f(0.200, 0.190, 0.170);
            wash = 0.40;
        }
        case GULLIED: { return mix(alb, alb * (0.80 + 0.40 * t) * (1.0 - 0.25 * joint) * (1.0 + 0.7 * rib), cliff); }
        case STRIPED: {
            c = mix(mix(vec3f(0.290, 0.080, 0.050), vec3f(0.540, 0.215, 0.110), smoothstep(0.1, 0.5, t)), vec3f(0.660, 0.500, 0.340), smoothstep(0.55, 0.85, t));
            c = mix(c, vec3f(0.290, 0.300, 0.220), step(0.90, r1) * f8 * 0.7);
            wash = 0.25;
        }
        case VIOLET: {
            c = mix(vec3f(0.115, 0.062, 0.160), vec3f(0.330, 0.200, 0.400), t);
            c = mix(c, vec3f(0.640, 0.560, 0.680), smoothstep(0.90, 0.96, r0) * 0.7);
            stain = vec3f(0.045, 0.025, 0.065);
        }
        case YOUNG: {
            c = mix(vec3f(0.045, 0.038, 0.038), vec3f(0.150, 0.075, 0.050), t);
            stain = vec3f(0.330, 0.260, 0.050);
            wash = 0.25;
        }
        case FOSSIL: {
            c = mix(vec3f(0.460, 0.260, 0.205), vec3f(0.660, 0.510, 0.410), t);
            c *= 1.0 + 0.35 * (brain(p, 8.0).x - 0.6) * f2;
            wash = 0.35;
        }
        case FLESHY: { c = mix(vec3f(0.270, 0.200, 0.160), vec3f(0.430, 0.330, 0.265), t); }
        default: { c = mix(vec3f(0.150, 0.125, 0.110), vec3f(0.360, 0.290, 0.225), t); }
    }
    c *= (1.0 - 0.35 * joint) * (1.0 + 0.9 * rib) * grit;
    c = mix(c, stain, smoothstep(0.08, 0.40, rib + 0.5 * wave_at(p + 9.0, 64.0).x) * wash);
    return mix(alb, c, cliff * 0.92);
}

fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f {
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let clear = exp(-depth / 16.0);
    let k = smoothstep(0.25, 0.7, own.x + 0.6 * a);
    switch (b) {
        case MIDSEA, PROVENCE: {
            // Meadows of seagrass with sharp edges over the sand, the net of light on the bottom.
            let net = pow(1.0 - min(abs(wave_at(p + 5.0 * wave_at(p, 32.0).yzw + u.cam.w * 0.4, 8.0).x) * 3.0, 1.0), 4.0) * f8;
            var c = mix(body, vec3f(0.180, 0.420, 0.380), clear * (1.0 - k) * 0.45);
            c *= 1.0 + 0.5 * net * exp(-depth / 7.0);
            c = mix(c, vec3f(0.010, 0.055, 0.055), k * 0.75);
            return vec4f(c, 0.0);
        }
        case FOSSIL: {
            let r = brain(p, 32.0).x;
            return vec4f(mix(body, mix(vec3f(0.250, 0.130, 0.110), vec3f(0.120, 0.330, 0.310), r), clear * k * 0.6), 0.0);
        }
        case FOGLAND: { return vec4f(mix(body, vec3f(0.045, 0.040, 0.015), k * 0.65), 0.35 * k); }
        case YOUNG: { return vec4f(mix(body, vec3f(0.130, 0.090, 0.045), k * clear * 0.7), 0.0); }
        default: { return vec4f(body, 0.0); }
    }
}

fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f {
    if (b == YOUNG) {
        // Too hot at the heart for anything but blue; bubbles rise there.
        let k = paving(p + u.cam.w * 0.15, 2.0);
        return vec4f(body * (1.0 + 0.35 * smoothstep(0.25, 0.4, k.x) * smoothstep(1.5, 4.0, 2.0 / fp)), 0.0);
    }
    return vec4f(body, 0.0);
}
