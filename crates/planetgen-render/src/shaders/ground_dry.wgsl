// The deserts of one landscape each (Preset::biota 34 to 36) seen from close by: their sand, their
// stone, and the dunes and lone rocks that stand on them. Appended to ground_drylands.wgsl; the
// heights come from dryworlds.wgsl (own_step).

const SANDSEA: i32 = 34;
const OASES: i32 = 35;
const OUTBACK: i32 = 36;
// Walls no plant holds on.
fn sheer(q: vec2f) -> bool { return false; }

// The same for a plant: as the ground is drawn there, coarser further away.
fn lift_seen(b: i32, z: f32, q: vec2f) -> f32 { return lift_of(b, z, lattice(q)); }

// How much of the usual ground shows: bare gaps in the grass, litter under the trees.
fn usual_floor() -> f32 { return 1.0; }

fn evenness(b: i32) -> f32 { return select(0.30, 0.18, b == OUTBACK); }

// Metres the ground is raised by: dunes, lone rocks. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    if (b == SANDSEA) { return z * 235.0; }
    if (b == OASES) { return z * 78.0; }
    return min(z * 4.0, 1.0) * 17.0 + 345.0 * pow(max(z - 0.25, 0.0) / 0.75, 0.85);
}

// How much of the ground is loose sand, and how much a lone rock.
fn sandy(z: f32) -> f32 {
    if (biota() == OUTBACK) { return smoothstep(0.015, 0.09, z) * smoothstep(0.262, 0.252, z); }
    return smoothstep(0.012, 0.07, z);
}
fn on_rock(z: f32) -> f32 { return select(0.0, smoothstep(0.262, 0.32, z), biota() == OUTBACK); }

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = shows(32.0 / fp);
    let f8 = shows(8.0 / fp);
    let f2 = shows(2.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    let z = soil.make.z;
    let sand = sandy(z);
    let crag = on_rock(z);
    let firm = (1.0 - sand) * (1.0 - crag);
    // Salt and clay are the only pale ground without colour.
    let pan = firm * smoothstep(0.40, 0.58, alb0.b / max(alb0.r, 1e-3)) * smoothstep(0.24, 0.40, l);
    if (sand > 0.0) {
        // Ripples across the wind, coarse dark grains in their troughs.
        let r = ripples(p, 4.0);
        let r2 = ripples(p + 9.0, 1.0);
        let r1 = shows(4.0 / fp);
        let rs = shows(1.0 / fp);
        g += (r.yzw * 0.24 * r1 + r2.yzw * 0.20 * rs) * sand;
        alb *= 1.0 + sand * (0.30 * r.x * r1 + 0.22 * r2.x * rs + 0.05 * a);
        alb = mix(alb, alb * vec3f(0.80, 0.70, 0.62), sand * smoothstep(0.12, 0.42, c) * 0.35);
    }
    if (firm > 0.0) {
        var stony = 0.75;
        if (b == OASES) { stony = 0.45 * (1.0 - smoothstep(0.2, 0.6, soil.make.y)); }
        if (b == OUTBACK) { stony = 0.40 + 0.35 * smoothstep(0.16, 0.06, l); }
        stony *= firm * (1.0 - pan) * smoothstep(-0.30, 0.15, a);
        if (stony > 0.0 && f2 > 0.0) {
            // A pavement of stones, each its own tone, set in sand.
            let k = paving(p + wave_at(p, 16.0).yzw * 0.8, 2.0);
            let k2 = paving(p + 7.0, 8.0);
            let stone = smoothstep(0.10, 0.24, k.x) * step(0.30, k.y) * f2;
            let block = smoothstep(0.08, 0.16, k2.x) * step(0.90, k2.y) * f8;
            let tone = mix(G.rock.rgb, alb, 0.35) * (0.55 + 0.9 * k.z);
            alb = mix(alb, tone, stony * max(stone * 0.62, block * 0.75));
            g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.5 * stone + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.7 * block) * stony;
        }
        // Drifts of sand between the stones.
        alb = mix(alb, mix(G.beach.rgb, alb, 0.45), firm * (1.0 - pan) * smoothstep(0.10, 0.42, c) * 0.38);
        if (pan > 0.0) {
            // Dried mud and salt, split into polygons, their edges turned up.
            let k = paving(p + wave_at(p, 32.0).yzw * 1.5, 16.0);
            let k2 = paving(p + 5.0, 4.0);
            let seam = max((1.0 - smoothstep(0.02, 0.09, k.x)) * f8, (1.0 - smoothstep(0.03, 0.10, k2.x)) * f2 * 0.65);
            let rim = smoothstep(0.22, 0.10, k.x) * f8;
            alb *= 1.0 + pan * (0.10 * (k.y - 0.5) * f8 + 0.10 * a + 0.10 * rim);
            alb = mix(alb, alb * vec3f(0.62, 0.52, 0.44), pan * seam * 0.75);
            g += (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.10 * f2 * pan;
        }
    }
    if (b == OASES) {
        let wet = smoothstep(0.0, 0.3, soil.mat.x);
        let green = smoothstep(0.35, 0.8, soil.make.y) * (1.0 - sand);
        // Grass, dead fronds under the palms, black mud by the water.
        alb = mix(alb, mix(vec3f(0.085, 0.112, 0.036), vec3f(0.205, 0.180, 0.080), smoothstep(-0.2, 0.3, c)), green * smoothstep(-0.15, 0.2, a) * 0.6);
        alb = mix(alb, vec3f(0.225, 0.165, 0.090), smoothstep(0.15, 0.6, soil.make.x) * smoothstep(0.0, 0.35, -a) * 0.6);
        alb = mix(alb, vec3f(0.070, 0.060, 0.036), wet * 0.7);
        alb = mix(alb, vec3f(0.66, 0.62, 0.53), smoothstep(0.24, 0.42, c) * (1.0 - green) * (1.0 - sand) * smoothstep(0.35, 0.8, soil.mat.z) * 0.5);
    }
    if (b == OUTBACK) {
        // Rust-red earth, bare rings between the hummocks, dry grass.
        alb = mix(alb, vec3f(0.300, 0.098, 0.040), firm * (1.0 - pan) * smoothstep(-0.05, 0.3, -c) * 0.45);
        alb = mix(alb, vec3f(0.330, 0.245, 0.105), firm * (1.0 - pan) * smoothstep(0.12, 0.42, a) * smoothstep(0.1, 0.5, soil.make.y) * 0.45);
        // The skin of the lone rocks: scales, and black where the rain runs.
        if (crag > 0.0) {
            let k = paving(p + wave_at(p, 32.0).yzw * 3.0, 8.0);
            alb = mix(alb, vec3f(0.300, 0.098, 0.044) * (0.78 + 0.45 * k.y) * (1.0 - 0.35 * (1.0 - smoothstep(0.02, 0.12, k.x)) * f8), crag * 0.8);
            alb = mix(alb, vec3f(0.085, 0.042, 0.034), crag * smoothstep(0.10, 0.36, a) * 0.6);
        }
    }
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), 0.4);
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

// Steep rock. As ocean_cliff.
fn tropic_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f {
    let f8 = shows(8.0 / fp);
    let far = shows(64.0 / fp);
    // What runs down the wall is drawn out along it, what is laid across it follows its height.
    let down = p - G.up.xyz * h * 0.88;
    let run = 0.7 * wave_at(down + 9.0, 256.0).x + 0.5 * wave_at(down + 63.0, 64.0).x * far + 0.35 * wave_at(down + 5.0, 16.0).x * shows(16.0 / fp);
    let broad = 0.8 * wave_at(p + 31.0, 1024.0).x + 0.4 * wave_at(p + 7.0, 256.0).x;
    // Beds laid one on the other, thick and thin, hard ones standing out.
    let y = h + 16.0 * wave_at(p, 1024.0).x + 5.0 * wave_at(p + 3.0, 256.0).x + 0.8 * wave_at(p + 11.0, 32.0).x;
    let t0 = y / 74.0 + 0.35 * sin(y * 0.021);
    let t1 = y / 15.0 + 0.30 * sin(y * 0.11);
    let r0 = mix(fract(sin(floor(t0) * 12.9898) * 43758.547), fract(sin((floor(t0) + 1.0) * 12.9898) * 43758.547), smoothstep(0.80, 1.0, fract(t0)));
    let r1 = mix(fract(sin(floor(t1) * 78.233) * 43758.547), fract(sin((floor(t1) + 1.0) * 78.233) * 43758.547), smoothstep(0.70, 1.0, fract(t1)));
    let bed = 0.80 + 0.26 * r0 + 0.20 * (r1 - 0.5) * shows(15.0 / fp);
    if (b == OUTBACK) {
        // Worn into ribs down the sides.
        var c = mix(vec3f(0.345, 0.112, 0.045), vec3f(0.235, 0.075, 0.038), smoothstep(-0.3, 0.4, broad + 0.5 * (r0 - 0.5))) * bed * (1.0 + 0.45 * run);
        c = mix(c, vec3f(0.085, 0.045, 0.036), smoothstep(0.12, 0.60, run) * 0.50);
        return mix(alb, c, max(cliff, smoothstep(0.55, 0.9, slope)) * 0.9);
    }
    var c = mix(mix(G.rock.rgb, G.beach.rgb, 0.30), G.rock.rgb * 0.70, smoothstep(-0.35, 0.45, broad + 0.6 * (r0 - 0.5))) * bed * (1.0 + 0.30 * run) * 1.05;
    // Desert varnish, in curtains.
    c = mix(c, vec3f(0.095, 0.062, 0.045), smoothstep(0.12, 0.65, run) * 0.45);
    return mix(alb, c, cliff * 0.92);
}

fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f {
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * shows(16.0 / fp);
    let reed = smoothstep(0.25, 0.7, own.x + 0.5 * a);
    return vec4f(mix(body, vec3f(0.050, 0.062, 0.024), reed * 0.6), 0.3 * reed);
}
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f { return vec4f(body, 0.0); }
