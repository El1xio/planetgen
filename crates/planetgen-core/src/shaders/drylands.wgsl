// What the dry worlds share, deserts (dryworlds.wgsl) and arid lands (aridworlds.wgsl): their
// sand, their salt, their dry rivers. In place of tropicworlds.wgsl. As there, coasts, heights and
// rivers are left alone, and what a texel cannot hold is replaced by its mean.
//
// What stands on their ground is the same from orbit to the ground: the height worked out here is
// what the ground view raises (own_step, `lift_of` in ground_dry.wgsl and ground_arid.wgsl).

const TROPIC: bool = true;
const DRY: bool = true;

var<private> own_pool: vec4f = vec4f(0.0);
// What the ground view raises: 0..1.
var<private> own_step: f32 = 0.0;
// Tilt the dunes give the ground, along it.
var<private> own_lean: vec3f = vec3f(0.0);
// How much of the small relief the sand buries.
var<private> own_bury: f32 = 0.0;
// The water plants find here.
var<private> own_damp: f32 = 0.0;
// Bare rock of their own colour, where nothing holds.
var<private> own_wall: f32 = 0.0;
var<private> ash_left: f32 = 0.45;

// ---------------------------------------------------------------- sand

// A sand sea: a country under one wind.
struct Erg {
    edge: f32,    // distance to its border, 0 on it
    kind: f32,    // 0..1: crescents, then long ridges, then stars
    tint: f32,
    a: vec3f,     // where the wind blows
    b: vec3f,     // along the crests
}

fn erg_at(d: vec3f, s: vec3f, f: f32) -> Erg {
    let p = d * f + s + warp3(d * f * 0.8 + s.zxy) * 0.24 + warp3(d * f * 3.7 + s.yzx) * 0.07;
    let cell = floor(p);
    var f1 = 9.0;
    var f2 = 9.0;
    var at = vec3f(0.0);
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let q = c + 0.15 + 0.7 * hash33(c);
        let l = length(p - q);
        if (l < f1) { f2 = f1; f1 = l; at = q; } else if (l < f2) { f2 = l; }
    }
    let h = hash33(at * 13.7 + vec3f(3.1, 0.7, 5.9));
    let up = normalize(at - s);
    // Winds blow mostly along the parallels.
    let e = normalize(vec3f(up.z, 0.0, -up.x) + vec3f(1e-4, 0.0, 0.0));
    let n = cross(up, e);
    let t = (h.x - 0.5) * 1.7;
    let a = e * cos(t) + n * sin(t);
    return Erg(f2 - f1, h.y, h.z, a, cross(up, a));
}

// One set of dunes, f to the radian: gentle up the wind, steep down it, their crests wandering,
// broken where sand is short. 0..1. `lee`: where along the wave the crest is, `len`: how much
// longer than wide, `w`: how much the crests wander.
fn dune_row(d: vec3f, a: vec3f, b: vec3f, f: f32, lee: f32, len: f32, w: f32, s: vec3f) -> f32 {
    let q = (d - b * dot(d, b) * (1.0 - 1.0 / len)) * f;
    let bend = w * (snoise(q * 0.27 + s) + 0.35 * snoise(q * 0.85 + s.yzx));
    let t = fract(dot(d, a) * f + bend);
    let most = smoothstep(-0.55, 0.30, snoise(q * 0.36 + s.zxy));
    let up = t / lee;
    let down = (1.0 - t) / (1.0 - lee);
    return most * min(up * sqrt(up), down * (0.7 + 0.3 * down));
}

fn dune_height(d: vec3f, e: Erg, f: f32, s: vec3f) -> f32 {
    if (e.kind < 0.45) { return dune_row(d, e.a, e.b, f, 0.74, 2.6, 0.75, s); }
    if (e.kind < 0.80) { return dune_row(d, e.a, e.b, f, 0.56, 9.0, 0.55, s); }
    // Stars: three winds in turn, arms that meet in a peak.
    let r0 = dune_row(d, e.a, e.b, f * 0.8, 0.56, 1.8, 0.7, s);
    let r1 = dune_row(d, e.a * 0.5 + e.b * 0.866, e.b * 0.5 - e.a * 0.866, f * 0.8, 0.56, 1.8, 0.7, s.yzx);
    let r2 = dune_row(d, e.a * 0.5 - e.b * 0.866, e.b * 0.5 + e.a * 0.866, f * 0.8, 0.56, 1.8, 0.7, s.zxy);
    return 0.62 * max(r0, max(r1, r2)) + 0.17 * (r0 + r1 + r2);
}

struct Sand {
    tone: f32,    // 0..1, the height of all the sets together
    lift: f32,    // that of the two sets the ground view raises
    lean: vec3f,
}

// Every set of dunes, from the swells seen from orbit to those a walker climbs. `first`: the
// first of the two sets with a height of its own, to the radian; `share`: that of the larger one.
fn sand_at(d: vec3f, e: Erg, s: vec3f, first: f32, share: f32) -> Sand {
    var o = Sand(0.0, 0.0, vec3f(0.0));
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    for (var i = 0; i < 4; i++) {
        var f = first;
        var k = 0.30;
        if (i == 0) { f = first * 0.026; k = 0.27; }
        if (i == 1) { f = first * 0.125; k = 0.25; }
        if (i == 3) { f = first * 4.3; k = 0.18; }
        let v = seen(1.0 / f);
        o.tone += k * 0.40;
        if (v <= 0.0) { continue; }
        let salt = s + f32(i) * 7.3;
        let h = dune_height(d, e, f, salt);
        let step = 0.035 / f;
        let hx = dune_height(normalize(d + t1 * step), e, f, salt);
        let hy = dune_height(normalize(d + t2 * step), e, f, salt);
        o.tone += k * v * (h - 0.40);
        // (Not the jump from one crest to the next trough.)
        o.lean += (t1 * clamp(hx - h, -0.2, 0.2) + t2 * clamp(hy - h, -0.2, 0.2)) / 0.035 * v * k;
        if (i == 2) { o.lift += share * h * v; }
        if (i == 3) { o.lift += (1.0 - share) * h * v * (0.45 + 0.55 * o.lift / max(share, 1e-3)); }
    }
    return o;
}

// ---------------------------------------------------------------- water and stone

// Basins where salt was left, branching along their old shores. x: the floor, y: its margin.
fn salt_lakes(d: vec3f, s: vec3f, first: f32, th0: f32, spread: f32) -> vec2f {
    // They gather in the same few basins.
    let th = th0 + spread * smoothstep(0.22, -0.12, noise_at(d, 3.7, s.yxz, 5.0));
    var o = vec2f(0.0);
    var f = first;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.4 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 0.62, d.z) * f + s.zxy + f32(i) * 5.7;
        let n = fbm_f(q + warp3(q * 0.8) * 0.42 + warp3(q * 4.0) * 0.05, octaves_for(f, max_freq(), 2.1, 9.0), 2.1, 0.5);
        o = max(o, vec2f(smoothstep(th, th + 0.018, n), smoothstep(th - 0.10, th, n)) * v);
        f *= 3.6;
    }
    return o;
}

// Dry rivers: braided beds that gather. x: the bed, y: the ground its floods reach.
fn dry_rivers(d: vec3f, s: vec3f) -> vec2f {
    let c = channels(d, s) * smoothstep(-0.10, 0.22, noise_at(d, 21.0, s.xzy, 5.0));
    let v = seen(1.0 / 300.0);
    let q = d * 17.0 + s.yzx;
    let n = abs(fbm_f(q + warp3(q * 0.9) * 0.35 + warp3(q * 5.0) * 0.06, octaves_for(17.0, max_freq(), 2.1, 8.0), 2.1, 0.47));
    let w = 0.0085 * smoothstep(-0.30, 0.7, snoise(q * 0.4 + 7.0));
    // Several arms side by side.
    let arms = smoothstep(-0.12, 0.12, noise_at(d, 900.0, s.zyx, 6.0));
    return max(c, vec2f((1.0 - smoothstep(w * 0.6, w, n)) * mix(0.6, arms, seen(1.0 / 900.0)), 1.0 - smoothstep(w, w * 7.0, n)) * v);
}

// Lone rocks standing out of the plain. 0..1 of their height.
fn lone_rocks(d: vec3f, s: vec3f, share: f32) -> f32 {
    var h = 0.0;
    var f = 330.0;
    var high = 1.0;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.10 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 4.3;
        let c = discs(q + warp3(q * 2.3) * 0.05, share, 0.10, 0.30);
        if (c.x < 1.4) {
            // Rounded shoulders, gullies down the sides.
            let x = c.x * (0.92 + 0.13 * c.y) + 0.16 * noise_at(d, f * 7.0, s, 5.0);
            h = max(h, high * (0.55 + 0.45 * c.y) * smoothstep(1.0, 0.62, x) * v);
        }
        f *= 3.0;
        high *= 0.55;
    }
    return h;
}

// Fires of several years: ragged tongues down the wind. x: burnt, y: how long ago.
fn burns(d: vec3f, s: vec3f) -> vec2f {
    var o = vec2f(0.0);
    var f = 13.0;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.3 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 2.1, d.z) * f + s.yxz + f32(i) * 6.7;
        let c = cells_id(q + warp3(q * 0.9) * 0.3 + 0.22 * noise_at(d, f * 9.0, s, 9.0));
        let one = step(c.y, 0.17) * smoothstep(0.03, 0.06, c.x) * v;
        if (one > o.x) { o = vec2f(one, c.z); }
        f *= 3.7;
    }
    return o;
}

// The dampness their provinces were first drawn with (generate.wgsl): what was green stays so.
fn old_damp(d: vec3f, tc: f32) -> f32 {
    let s = g.v[5].xyz;
    let mf = max_freq();
    let patches = fbm_f(d * 11.0 + s, octaves_for(11.0, mf, 2.1, 6.0), 2.1, 0.55);
    let mottle = fbm_f(d * 45.0 + s.zxy, octaves_for(45.0, mf, 2.2, 5.0), 2.2, 0.55);
    let boiling = g.v[25].x;
    let temp = (tc + 8.0) / 35.0 + g.v[4].w;
    return clamp(fbm(d * g.v[3].z + s.zxy, 5, 2.0, 0.5) * 1.6 + 0.5 + patches * 0.5 + mottle * 0.25, 0.0, 1.0) * (1.0 - smoothstep(boiling - 0.7, boiling, temp));
}
