// What the ground view of the dry worlds shares, deserts (ground_dry.wgsl) and arid lands
// (ground_arid.wgsl). In place of ground_tropic.wgsl.

const TROPIC: bool = true;
const DRY: bool = true;
// Known to the shared parts; none of them is a desert.
const TEPUIS: i32 = 25;
const ALOFT: i32 = 28;
const GLASS: i32 = 30;
const STORMS: i32 = 31;
const VENTS: i32 = 32;
const ATOLLS: i32 = 23;

// (All but the one whose cliffs are in the relief itself.)
fn stepped(b: i32) -> bool { return b != 46; }
fn towering(b: i32) -> bool { return b != 46; }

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

fn glass_shine(n: vec3f, v: vec3f, L: Light, flow: f32, shade: f32) -> vec3f { return vec3f(0.0); }
fn night_life(b: i32) -> f32 { return 0.0; }
fn ground_glow(p: vec3f, soil: Soil, fp: f32) -> vec3f { return vec3f(0.0); }
fn sea_glow(b: i32, p: vec3f, cover: f32, surf: f32, crest: f32) -> vec3f { return vec3f(0.0); }
