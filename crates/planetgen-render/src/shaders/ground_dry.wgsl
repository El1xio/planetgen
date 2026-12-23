// The deserts of one landscape each (Preset::biota 34 to 36) seen from close by: their sand, their
// stone, and the dunes and lone rocks that stand on them. In place of ground_tropic.wgsl; the
// heights come from dryworlds.wgsl (own_step).

const TROPIC: bool = true;
const DRY: bool = true;
const SANDSEA: i32 = 34;
const OASES: i32 = 35;
const OUTBACK: i32 = 36;
// Known to the shared parts; none of them is a desert.
const TEPUIS: i32 = 25;
const ALOFT: i32 = 28;
const GLASS: i32 = 30;
const STORMS: i32 = 31;
const VENTS: i32 = 32;
const ATOLLS: i32 = 23;

fn stepped(b: i32) -> bool { return true; }
fn towering(b: i32) -> bool { return true; }

fn evenness(b: i32) -> f32 { return select(0.30, 0.18, b == OUTBACK); }

// Metres the ground is raised by: dunes, lone rocks. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    if (b == SANDSEA) { return z * 235.0; }
    if (b == OASES) { return z * 78.0; }
    return min(z * 4.0, 1.0) * 17.0 + 345.0 * pow(max(z - 0.25, 0.0) / 0.75, 0.85);
}

// `soil_at`, the third share alone: it is looked up many times a pixel.
fn step_at(q: vec2f, fp: f32) -> f32 {
    var z = 0.0;
    var left = 1.0;
    let used = i32(G.trop.w);
    for (var k = 0; k < used; k++) {
        let s = slot_at(k, q);
        if (s.w <= 0.001) { continue; }
        z += left * s.w * textureSampleLevel(g_make, lin, s.uv * 0.5 + 0.5, s.layer, max(log2(fp / s.texel), 0.0)).z;
        left *= 1.0 - s.w;
        if (left < 0.002) { break; }
    }
    return z;
}

fn lift_at(q: vec2f, fp: f32) -> f32 {
    let near = closeness();
    if (near <= 0.0) { return 0.0; }
    return lift_of(biota(), step_at(q, fp), vec3f(0.0)) * near;
}

fn lift_slope(q: vec2f, here: f32, texel: f32, fp: f32) -> vec2f {
    let e = max(texel * 0.9, fp);
    return vec2f(lift_at(q + vec2f(e, 0.0), fp) - lift_at(q - vec2f(e, 0.0), fp), lift_at(q + vec2f(0.0, e), fp) - lift_at(q - vec2f(0.0, e), fp)) / (2.0 * e);
}

// How much of the ground is loose sand, and how much a lone rock.
fn sandy(z: f32) -> f32 {
    if (biota() == OUTBACK) { return smoothstep(0.015, 0.09, z) * smoothstep(0.262, 0.252, z); }
    return smoothstep(0.012, 0.07, z);
}
fn on_rock(z: f32) -> f32 { return select(0.0, smoothstep(0.262, 0.32, z), biota() == OUTBACK); }

struct Added { keep: f32, h: f32, g: vec3f }

// The small dunes the wind piles on the large ones, in place of the stones and spurs of the
// usual relief (of which `keep` is left).
fn dry_fine(p: vec3f, z: f32, fp: f32) -> Added {
    let sand = sandy(z);
    var o = Added(mix(1.0, 0.10, max(sand, on_rock(z) * 0.6)), 0.0, vec3f(0.0));
    if (sand <= 0.0) { return o; }
    var lam = 64.0;
    var amp = 2.3 * sand;
    for (var i = 0; i < 2; i++) {
        let fade = smoothstep(2.0, 6.0, lam / fp);
        if (fade <= 0.0) { break; }
        let s = vec3f(1.0, 0.25, 1.0);
        let bend = wave_at(p + 31.0, lam * 8.0);
        let n = noised(p * s / lam + vec3f(bend.x * 1.5, 0.0, 0.0), i32(NOISE_PERIOD * 0.25 / lam));
        // Sharp along their crests.
        let a = sqrt(n.x * n.x + 0.0009);
        let v = max(1.0 - a * 2.6, 0.0);
        o.h += fade * amp * v * v;
        o.g += fade * amp * 2.0 * v * (-2.6) * (n.x / a) * n.yzw * s / lam;
        lam *= 0.25;
        amp *= 0.16;
    }
    return o;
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
    let sand = sandy(z);
    let crag = on_rock(z);
    let firm = (1.0 - sand) * (1.0 - crag);
    // Salt and clay are the only pale ground without colour.
    let pan = firm * smoothstep(0.40, 0.58, alb0.b / max(alb0.r, 1e-3)) * smoothstep(0.24, 0.40, l);
    if (sand > 0.0) {
        // Ripples across the wind, coarse dark grains in their troughs.
        let r = ripples(p, 4.0);
        let r2 = ripples(p + 9.0, 1.0);
        let r1 = smoothstep(1.5, 4.0, 4.0 / fp);
        let rs = smoothstep(1.2, 3.0, 1.0 / fp);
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
    let n = wave_at(p + 63.0, 32.0).x;
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let far = smoothstep(1.5, 4.0, 64.0 / fp);
    // Beds laid one on the other, hard ones standing out.
    let fold = 6.0 * wave_at(p, 1024.0).x + 1.5 * n;
    let bed = 0.82 + 0.20 * sin(h * 0.11 + fold) * far + 0.15 * sin(h * 0.62 + 2.0 * fold) * f8;
    if (b == OUTBACK) {
        // Standing beds, worn into ribs down the sides.
        let rib = noised(p * vec3f(0.0625, 0.015625, 0.0625), i32(NOISE_PERIOD * 0.015625)).x * smoothstep(1.5, 4.0, 16.0 / fp);
        var c = mix(vec3f(0.345, 0.112, 0.045), vec3f(0.235, 0.075, 0.038), smoothstep(-0.2, 0.3, n)) * (0.92 + 0.7 * rib) * (0.7 + 0.35 * bed);
        c = mix(c, vec3f(0.060, 0.036, 0.034), smoothstep(0.16, 0.38, rib + 0.3 * n) * 0.65);
        return mix(alb, c, max(cliff, smoothstep(0.55, 0.9, slope)) * 0.9);
    }
    var c = mix(mix(G.rock.rgb, G.beach.rgb, 0.30), G.rock.rgb * 0.62, smoothstep(-0.25, 0.3, n)) * bed * 1.05;
    // Desert varnish.
    c = mix(c, vec3f(0.060, 0.044, 0.036), smoothstep(0.05, 0.38, wave_at(p + 9.0, 64.0).x + 0.5 * n) * 0.6);
    return mix(alb, c, cliff * 0.92);
}

fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f {
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * smoothstep(1.5, 4.0, 16.0 / fp);
    let reed = smoothstep(0.25, 0.7, own.x + 0.5 * a);
    return vec4f(mix(body, vec3f(0.050, 0.062, 0.024), reed * 0.6), 0.3 * reed);
}
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f { return vec4f(body, 0.0); }

fn glass_shine(n: vec3f, v: vec3f, L: Light, flow: f32, shade: f32) -> vec3f { return vec3f(0.0); }
fn night_life(b: i32) -> f32 { return 0.0; }
fn ground_glow(p: vec3f, soil: Soil, fp: f32) -> vec3f { return vec3f(0.0); }
fn sea_glow(b: i32, p: vec3f, cover: f32, surf: f32, crest: f32) -> vec3f { return vec3f(0.0); }
