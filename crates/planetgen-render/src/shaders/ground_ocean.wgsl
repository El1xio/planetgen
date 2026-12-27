// The ocean worlds of one flora (Preset::biota 12 to 22) seen from close by: their ground and
// their water, too fine for the generated fields. Appended to ground_mono.wgsl.

const CASCADE: i32 = 12;
const CLIFFS: i32 = 13;
const SILT: i32 = 14;
const MISTS: i32 = 15;
const KELP: i32 = 16;
const PINKSEA: i32 = 17;
const COLUMNS: i32 = 18;
const TIDES: i32 = 19;
const SHELLS: i32 = 20;
const REEFS: i32 = 21;
const ISLES: i32 = 22;

// Cells of `size` metres (a power of two). x: distance to the border, yz: two numbers of the cell.
fn paving(p0: vec3f, size: f32) -> vec3f {
    // Basalt columns and the like are cut straight. All else is worn: outlines that wander, joints
    // that open and close, so that nothing looks tiled.
    let cut = biota() == COLUMNS || up_close();
    var p = p0;
    var shut = 0.0;
    if (!cut) {
        let a = noised(p0 / size, i32(NOISE_PERIOD / size));
        let b = noised(p0 / size * 4.0 + 5.3, i32(NOISE_PERIOD / size * 4.0));
        p += (a.yzw * 0.17 + b.yzw * 0.045) * size;
        shut = 0.20 * smoothstep(-0.20, 0.30, wave_at(p0 + 77.0, size * 4.0).x);
    }
    let q = p / size;
    let c = floor(q);
    let n = i32(NOISE_PERIOD / size);
    var f1 = 9.0;
    var f2 = 9.0;
    var id = vec2f(0.0);
    for (var k = 0; k < 27; k++) {
        let o = c + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash_u(vec3<i32>(o), n);
        // Nearly even: the cells stay close to hexagons.
        let l = distance(q, o + 0.5 + h * 0.32);
        if (l < f1) { f2 = f1; f1 = l; id = h.zx * 0.5 + 0.5; } else if (l < f2) { f2 = l; }
    }
    let x = f2 - f1 + shut;
    // (Each melts into the next one's tone.)
    if (!cut) { id = mix(vec2f(0.5), id, smoothstep(0.0, 0.40, f2 - f1)); }
    return vec3f(x, id);
}

// The tide's ground, as strand_at in oceanworlds.wgsl.
fn strand_of(p: vec3f, h: f32) -> f32 {
    let b = biota();
    let reach = select(select(0.0005, 0.0010, b == SHELLS), 0.0021, b == TIDES);
    return 1.0 - smoothstep(0.4 * reach, reach, h / G.up.w + 0.25 * reach * wave_at(p + 77.0, 512.0).x);
}

// Ripples left in the sand by the water, across `lam` metres: height, slope.
fn ripples(p: vec3f, lam: f32) -> vec4f {
    let bend = wave_at(p + 15.0, lam * 8.0);
    let n = noised(p * vec3f(1.0, 0.25, 1.0) / lam + vec3f(bend.x * 1.4, 0.0, 0.0), i32(NOISE_PERIOD / lam * 0.25));
    return n;
}

fn ocean_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = shows(32.0 / fp);
    let f8 = shows(8.0 / fp);
    let f2 = shows(2.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let tide = strand_of(p, h);
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    switch (b) {
        case CASCADE, MISTS: {
            // Moss over everything, ferns, rotten wood, black pools of peat.
            alb = mix(alb, vec3f(0.075, 0.12, 0.025), smoothstep(-0.15, 0.3, c) * 0.6);
            alb = mix(alb, vec3f(0.085, 0.058, 0.032), smoothstep(0.1, 0.42, a) * 0.55);
            alb = mix(alb, vec3f(0.17, 0.19, 0.13), smoothstep(0.3, 0.48, -c) * select(0.3, 0.65, b == MISTS));
            g += wave_at(p + 5.0, 8.0).yzw * 0.3 * f8;
        }
        case CLIFFS: {
            // Slabs showing through the turf, heather in drifts.
            alb = mix(alb, vec3f(0.17, 0.085, 0.125), smoothstep(0.08, 0.35, a + 0.3 * c) * 0.55);
            if (f8 > 0.0) {
                let k = paving(p + wave_at(p, 32.0).yzw * 2.0, 16.0);
                let slab = smoothstep(0.55, 0.75, k.y + 0.5 * c) * f8;
                let stone = G.rock.rgb * (1.15 + 0.7 * k.z) * (1.0 - 0.6 * (1.0 - smoothstep(0.0, 0.1, k.x)));
                alb = mix(alb, mix(stone, alb, 0.35) + vec3f(0.04, 0.04, 0.025) * smoothstep(0.1, 0.3, -c), slab * 0.7);
            }
        }
        case SILT: {
            let wet = max(smoothstep(0.0, 0.3, soil.mat.x), tide * 0.8);
            alb = mix(alb, vec3f(0.20, 0.17, 0.085), smoothstep(0.02, 0.35, a) * 0.5);
            alb = mix(alb, vec3f(0.050, 0.042, 0.028), max(smoothstep(0.1, 0.4, -c), wet * 0.8) * 0.75);
            alb = mix(alb, vec3f(0.10, 0.145, 0.03), smoothstep(0.18, 0.4, c) * 0.45);
            g += wave_at(p + 5.0, 4.0).yzw * 0.2 * f2;
        }
        case KELP: {
            // Wrack in heaps and lines, sand between.
            let line = smoothstep(0.05, 0.3, sin(h * 1.1 + 5.0 * wave_at(p, 128.0).x) * 0.5 + c * 0.9);
            alb = mix(alb, mix(vec3f(0.045, 0.036, 0.014), vec3f(0.125, 0.085, 0.025), smoothstep(-0.3, 0.3, mott)), line * tide * 0.85);
            alb = mix(alb, vec3f(0.27, 0.235, 0.13), smoothstep(0.1, 0.4, a) * 0.4 * (1.0 - tide));
        }
        case PINKSEA: {
            let mat = smoothstep(-0.12, 0.28, c + 0.4 * a);
            alb = mix(alb, mix(vec3f(0.50, 0.19, 0.25), vec3f(0.30, 0.055, 0.12), smoothstep(-0.2, 0.3, mott)), mat * (0.35 + 0.5 * tide));
            alb = mix(alb, vec3f(0.60, 0.47, 0.43), smoothstep(0.2, 0.45, -a) * 0.45);
            g += wave_at(p + 5.0, 4.0).yzw * 0.18 * f2 * mat;
        }
        case COLUMNS: {
            // The heads of the columns: a pavement, each stone at its own level.
            if (f8 > 0.0) {
                let bare = clamp(1.15 - soil.make.y, 0.25, 1.0);
                let far_k = paving(p, 8.0);
                var k = far_k;
                if (f2 > 0.0) { k = mix(k, paving(p + 9.0, 4.0), step(0.0, wave_at(p + 40.0, 256.0).x)); }
                let joint = 1.0 - smoothstep(0.03, 0.14, k.x);
                let head = vec3f(0.075, 0.073, 0.076) * (0.45 + 1.1 * k.y) + vec3f(0.035, 0.04, 0.025) * smoothstep(0.05, 0.35, c);
                alb = mix(alb, mix(head, vec3f(0.055, 0.085, 0.018), joint * smoothstep(-0.25, 0.1, a)), f8 * bare);
                alb *= 1.0 - 0.6 * joint * f8;
                g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * f8 * bare;
            }
        }
        case TIDES: {
            // Ripples in the wet sand, casts of worms, green slime.
            let r = ripples(p, 4.0) * f2 + ripples(p + 31.0, 16.0) * f8 * 0.8;
            alb = mix(alb, alb * vec3f(0.62, 0.6, 0.56), smoothstep(0.0, 0.35, -r.x) * tide * 0.8);
            alb = mix(alb, vec3f(0.095, 0.135, 0.035), smoothstep(0.2, 0.42, c + 0.3 * a) * tide * 0.6);
            g += r.yzw * vec3f(1.0, 0.25, 1.0) * 0.28 * tide;
            // Salt meadows: samphire turning red.
            alb = mix(alb, vec3f(0.30, 0.085, 0.055), smoothstep(0.12, 0.38, a) * (1.0 - tide) * smoothstep(0.009, 0.005, h / G.up.w) * 0.6);
        }
        case SHELLS: {
            // Crusts of shells, broken ones between them.
            let crust = smoothstep(-0.12, 0.25, a + 0.3 * c) * mix(0.45, 1.0, tide);
            if (f8 > 0.0) {
                let k = paving(p, 8.0);
                let k2 = paving(p + 3.0, 2.0);
                let cone = mix(1.0, smoothstep(0.0, 0.35, k.x), f8) * mix(1.0, 0.55 + 0.6 * smoothstep(0.0, 0.3, k2.x), f2);
                alb = mix(alb, mix(vec3f(0.66, 0.60, 0.50), vec3f(0.42, 0.37, 0.34), k.y) * (0.45 + 0.65 * cone), crust * 0.85 * f8);
                g += (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.4 * f2 * crust;
            }
        }
        case REEFS, ISLES: {
            // Coral sand with its lines of broken coral; litter of palms further in.
            let r = ripples(p, 8.0) * f8;
            alb = mix(alb, vec3f(0.74, 0.68, 0.56), tide * 0.5);
            alb = mix(alb, vec3f(0.58, 0.40, 0.34), smoothstep(0.22, 0.4, c + 0.35 * sin(h * 1.3)) * tide * 0.5);
            g += r.yzw * 0.12 * tide;
            alb = mix(alb, vec3f(0.22, 0.155, 0.075), smoothstep(0.1, 0.4, a) * (1.0 - tide) * 0.45);
            alb = mix(alb, vec3f(0.12, 0.17, 0.04), smoothstep(0.1, 0.4, -c) * (1.0 - tide) * 0.45);
        }
        default: {}
    }
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), 0.45);
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

// The banks of fog of the misty world: they lie on the sea and in the woods, some ninety metres
// deep. How much of what is at `rel` from the eye they hide, `h1` metres above the sea.
fn fog_bank(b: i32, rel: vec3f, h1: f32, p: vec3f) -> f32 {
    if (!foggy(b)) { return 0.0; }
    var deep = 90.0;
    var thick = 1.0;
    // Steam lying over the hot ground; rain that never stops; damp air under the floating meadows.
    if (b == VENTS) { deep = 45.0; thick = 0.22; }
    if (b == STORMS) { deep = 900.0; thick = 0.09; }
    if (b == ALOFT) { deep = 260.0; thick = 0.13; }
    // The fog of a cold sea, lying on a desert.
    if (b == 38) { deep = 130.0; thick = 0.20; }
    let h0 = locate(G.eye.xyz).z;
    let base = max(macro_height(G.eye.xz) - 20.0, 0.0);
    let a = max(h0 - base, 0.0) / deep;
    let z = max(h1 - base, 0.0) / deep;
    // Mean density along the way.
    let mean = select((exp(-z) - exp(-a)) / (a - z), exp(-a), abs(a - z) < 0.01);
    let bank = 0.35 + 1.1 * smoothstep(-0.25, 0.3, wave_at(p + 501.0, 1024.0).x + 0.5 * wave_at(p + 77.0, 256.0).x);
    return (1.0 - exp(-length(rel) * mean * bank * thick / 750.0)) * 0.88 * G.dry.w;
}

fn foggy(b: i32) -> bool { return b == MISTS || b == VENTS || b == STORMS || b == ALOFT || b == 38; }

fn fog_light(L: Light) -> vec3f { return (L.sun * 0.5 / PI + L.sky) * vec3f(0.62, 0.65, 0.67); }

// Steep rock: the flanks of the columns, or what clings to the cliffs. `alb`: as on any world.
fn ocean_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f {
    if (TROPIC) { return tropic_cliff(b, alb, p, h, slope, cliff, fp); }
    let n = wave_at(p + 63.0, 32.0).x;
    if (b == COLUMNS) {
        let steep = smoothstep(0.3, 0.6, slope);
        if (steep <= 0.0) { return alb; }
        let show = shows(8.0 / fp);
        let k = paving(p, 8.0);
        let joint = 1.0 - smoothstep(0.02, 0.16, k.x);
        // Broken across here and there.
        let cut = smoothstep(0.9, 1.0, sin(h * 0.9 + k.y * 40.0));
        let side = vec3f(0.070, 0.067, 0.068) * mix(1.0, (0.4 + 1.2 * k.y) * (1.0 - 0.75 * joint) * (1.0 - 0.5 * cut), show);
        return mix(alb, side, steep * 0.95);
    }
    if (b == CASCADE || b == MISTS) { return mix(alb, vec3f(0.05, 0.08, 0.025), cliff * smoothstep(-0.2, 0.25, n) * 0.7); }
    if (b == SHELLS) { return mix(alb, vec3f(0.60, 0.55, 0.46), cliff * smoothstep(60.0, 15.0, h + 40.0 * n) * 0.8); }
    if (b == CLIFFS || b == ISLES) {
        // Whitened by the birds.
        return mix(alb, vec3f(0.55, 0.54, 0.49), cliff * smoothstep(0.1, 0.35, n) * 0.5);
    }
    return alb;
}

// The sea near the camera. `body`: its colour, `depth` metres, `cover` what the fields say grows
// there. rgb: colour, a: how much of the surface is matted over, and no longer mirrors.
fn ocean_water(b: i32, body: vec3f, p: vec3f, depth: f32, cover: f32, fp: f32) -> vec4f {
    let f32m = shows(32.0 / fp);
    let f8 = shows(8.0 / fp);
    let f2 = shows(2.0 / fp);
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * f8 + 0.4 * wave_at(p + 3.0, 4.0).x * f2;
    let clear = exp(-depth / 22.0);
    switch (b) {
        case CASCADE, KELP, PINKSEA, SILT: {
            // Blades side by side, all drawn the same way.
            let q = p + 9.0 * wave_at(p + 90.0, 128.0).yzw;
            let blade = noised(q * vec3f(0.5, 0.125, 0.5), i32(NOISE_PERIOD * 0.125)).x * f8 + 0.7 * noised(q * vec3f(2.0, 0.25, 2.0), i32(NOISE_PERIOD * 0.25)).x * f2;
            let mat = smoothstep(-0.14, 0.2, cover * 1.25 - 0.55 + 0.75 * a * f32m + 0.3 * blade) * smoothstep(0.03, 0.2, cover);
            var dark = vec3f(0.050, 0.042, 0.010);
            var pale = vec3f(0.185, 0.135, 0.030);
            if (b == PINKSEA) { dark = vec3f(0.27, 0.045, 0.115); pale = vec3f(0.66, 0.30, 0.36); }
            if (b == SILT) { dark = vec3f(0.045, 0.075, 0.018); pale = vec3f(0.135, 0.185, 0.045); }
            let weed = mix(dark, pale, smoothstep(-0.35, 0.4, blade + 0.35 * a));
            // Some of it stays under the surface.
            let sunk = mix(body, mix(body, dark, 0.6), smoothstep(-0.3, 0.1, a) * smoothstep(0.02, 0.3, cover));
            return vec4f(mix(sunk, weed, mat * 0.92), mat * 0.85);
        }
        case COLUMNS: {
            let k = paving(p, 8.0);
            let joint = 1.0 - smoothstep(0.02, 0.15, k.x);
            return vec4f(mix(body, body * (0.5 + 0.9 * k.y) * (1.0 - 0.5 * joint), clear * f8), 0.0);
        }
        case TIDES: {
            let r = ripples(p, 16.0).x * f8 + 0.6 * ripples(p + 31.0, 4.0).x * f2;
            let c = body * (1.0 + 0.9 * r * clear);
            return vec4f(mix(c, vec3f(0.05, 0.075, 0.025), cover * smoothstep(-0.1, 0.25, a) * 0.7), 0.0);
        }
        case SHELLS: {
            let k = paving(p, 8.0);
            return vec4f(mix(body, body * (0.55 + 0.9 * k.y) * (0.6 + 0.5 * smoothstep(0.0, 0.25, k.x)), max(cover, 0.3 * clear) * f8), 0.0);
        }
        case REEFS, ISLES: {
            // Heads and plates of coral, sand between them.
            let k = paving(p + 5.0 * wave_at(p, 32.0).yzw, 32.0);
            let k2 = paving(p + 11.0 + 2.5 * wave_at(p + 3.0, 8.0).yzw, 4.0);
            let head = smoothstep(0.05, 0.4, k.x + 0.35 * a) * smoothstep(1.05 - cover * 1.4, 1.25 - cover * 1.4, k.y + 0.25);
            var coral = mix(vec3f(0.27, 0.19, 0.075), vec3f(0.40, 0.20, 0.19), smoothstep(-0.15, 0.25, a + 0.3 * (k2.y - 0.5)));
            coral = mix(coral, vec3f(0.16, 0.22, 0.13), smoothstep(0.1, 0.35, -a + 0.4 * (k2.z - 0.5)));
            coral *= mix(0.9, 0.55 + 0.7 * smoothstep(0.0, 0.5, k2.x), shows(4.0 / fp));
            let floor_col = mix(body * (1.0 + 0.35 * a), body, 1.0 - f32m);
            // Seen through a few metres of water.
            return vec4f(mix(floor_col, mix(coral * 0.8, body, 0.15), head * smoothstep(0.02, 0.25, cover) * f32m * 0.95), 0.35 * head * smoothstep(0.05, 0.4, cover));
        }
        default: {}
    }
    return vec4f(body, 0.0);
}
