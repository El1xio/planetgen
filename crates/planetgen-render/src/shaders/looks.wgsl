// The matters and the foliage of the ground view, drawn once when the program starts (looks.rs):
// a tile of each, which repeats without a seam.
//
// Matters (turf, soil, rock...): red: tone, green: height, blue and alpha: slope of the height.
// Foliage (sprays, boughs, tufts): red: tone, green and blue: way the leaf leans, alpha: cover.

@group(0) @binding(0) var out: texture_storage_2d_array<rgba8unorm, write>;
@group(0) @binding(1) var<uniform> which: vec4u;   // layer

const SIDE: f32 = 1024.0;
const TAU: f32 = 6.2831853;

fn h2(p: vec2<i32>, n: i32, salt: u32) -> vec4f {
    let q = ((p % n) + n) % n;
    var v = vec4u(u32(q.x), u32(q.y), salt, u32(n)) * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}
fn h1(k: i32, salt: u32) -> vec4f { return h2(vec2<i32>(k, 0), 65536, salt); }

// Noise over n cells a side, about -1 to 1.
fn pn(uv: vec2f, n: i32, salt: u32) -> f32 {
    let p = uv * f32(n);
    let i = vec2<i32>(floor(p));
    let f = fract(p);
    let w = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    let a = (h2(i, n, salt).xy - 0.5) * 2.0;
    let b = (h2(i + vec2<i32>(1, 0), n, salt).xy - 0.5) * 2.0;
    let c = (h2(i + vec2<i32>(0, 1), n, salt).xy - 0.5) * 2.0;
    let d = (h2(i + vec2<i32>(1, 1), n, salt).xy - 0.5) * 2.0;
    return 1.5 * mix(mix(dot(a, f), dot(b, f - vec2f(1.0, 0.0)), w.x), mix(dot(c, f - vec2f(0.0, 1.0)), dot(d, f - vec2f(1.0, 1.0)), w.x), w.y);
}
fn fbm2(uv: vec2f, n0: i32, octaves: i32, salt: u32) -> f32 {
    var s = 0.0; var a = 0.5; var n = n0;
    for (var i = 0; i < octaves; i++) { s += a * pn(uv, n, salt + u32(i)); a *= 0.5; n *= 2; }
    return s;
}
fn ridged(uv: vec2f, n0: i32, octaves: i32, salt: u32) -> f32 {
    var s = 0.0; var a = 0.5; var n = n0;
    for (var i = 0; i < octaves; i++) { let v = 1.0 - abs(pn(uv, n, salt + u32(i))) * 1.6; s += a * v * v; a *= 0.5; n *= 2; }
    return s;
}

struct Cell { f1: f32, f2: f32, id: vec4f, to: vec2f }
fn cells(uv: vec2f, n: i32, salt: u32, loose: f32) -> Cell {
    let p = uv * f32(n);
    let i = vec2<i32>(floor(p));
    var c = Cell(9.0, 9.0, vec4f(0.0), vec2f(0.0));
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let o = i + vec2<i32>(x, y);
        let h = h2(o, n, salt);
        let to = p - (vec2f(o) + 0.5 + (h.xy - 0.5) * loose);
        let d = length(to);
        if (d < c.f1) { c.f2 = c.f1; c.f1 = d; c.id = h2(o, n, salt + 91u); c.to = to; } else if (d < c.f2) { c.f2 = d; }
    } }
    return c;
}

// ---------------------------------------------------------------- matters: height and tone

// Strokes laid over one another, each in a cell: blades, straw, twigs. x: height, y: tone.
fn strokes(uv: vec2f, n: i32, salt: u32, long: f32, thin: f32, comb: f32) -> vec2f {
    let p = uv * f32(n);
    let i = vec2<i32>(floor(p));
    var best = vec2f(0.0);
    for (var y = -2; y <= 2; y++) { for (var x = -2; x <= 2; x++) {
        let o = i + vec2<i32>(x, y);
        let h = h2(o, n, salt);
        let k = h2(o, n, salt + 7u);
        // Combed: neighbours lie the same way.
        let a = mix(h.z * TAU, 2.2 * pn(vec2f(o) / f32(n), max(n / 16, 2), salt + 3u) * 2.0 + 0.9 * (h.z - 0.5), comb);
        let d = vec2f(cos(a), sin(a));
        let to = p - (vec2f(o) + h.xy);
        let len = long * (0.6 + 0.8 * k.x);
        let t = dot(to, d) / len;
        if (t < 0.0 || t > 1.0) { continue; }
        let bend = (k.y - 0.5) * 0.9 * t * t;
        let s = abs(dot(to, vec2f(-d.y, d.x)) - bend) / (thin * (1.0 - 0.75 * t * t));
        if (s > 1.0) { continue; }
        let up = (0.25 + 0.75 * t) * (0.6 + 0.4 * k.z) + 0.10 * (1.0 - s * s);
        if (up > best.x) { best = vec2f(up, 0.45 + 0.35 * t + 0.35 * (k.w - 0.5)); }
    } }
    return best;
}

fn pebbles(uv: vec2f, n: i32, salt: u32, share: f32) -> vec3f {
    let w = uv + vec2f(pn(uv, n * 2, salt + 5u), pn(uv, n * 2, salt + 6u)) * 0.12 / f32(n);
    let c = cells(w, n, salt, 0.75);
    if (c.id.x > share) { return vec3f(0.0); }
    let r = (c.f2 - c.f1) * (0.7 + 0.5 * c.id.y);
    let dome = smoothstep(0.03, 0.45, r);
    // Broken, not blown: a facet or two.
    let facet = dot(c.to, vec2f(cos(c.id.z * TAU), sin(c.id.z * TAU))) * 0.6;
    return vec3f(sqrt(dome) * (0.55 + 0.45 * c.id.w) + facet * dome, smoothstep(0.02, 0.10, r), c.id.w);
}

// Stones one by one, each a rounded block turned its own way, worn at the corners, lying over its
// neighbours. x: height, y: cover, z: a number of its own.
fn rubble(uv: vec2f, n: i32, salt: u32, share: f32) -> vec3f {
    let w = uv + vec2f(pn(uv, n * 2, salt + 5u), pn(uv, n * 2, salt + 6u)) * 0.10 / f32(n);
    let p = w * f32(n);
    let i = vec2<i32>(floor(p));
    var best = vec3f(0.0);
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let o = i + vec2<i32>(x, y);
        let h = h2(o, n, salt);
        if (h.w > share) { continue; }
        let k = h2(o, n, salt + 31u);
        let to = p - (vec2f(o) + 0.5 + (h.xy - 0.5) * 0.9);
        let a = h.z * TAU;
        let q = vec2f(cos(a) * to.x + sin(a) * to.y, cos(a) * to.y - sin(a) * to.x);
        let size = 0.34 + 0.42 * k.x;
        let r = abs(q) / (size * vec2f(1.0, 0.55 + 0.40 * k.y));
        // Between a square and a disc, one corner cut.
        let m = 2.4 + 1.8 * k.z;
        var d = pow(pow(r.x, m) + pow(r.y, m), 1.0 / m);
        d = max(d, (q.x * 0.8 + q.y * 0.6) / size * (1.05 + 0.5 * k.w));
        if (d >= 1.0) { continue; }
        let top = pow(1.0 - pow(d, 3.0), 0.5) * (0.55 + 0.45 * k.x) + 0.22 * dot(q, vec2f(k.z - 0.5, k.w - 0.5));
        if (top + 0.5 > best.x) { best = vec3f(max(top, 0.02), smoothstep(1.0, 0.78, d), k.y); }
    } }
    return best;
}

fn matter(layer: u32, uv: vec2f) -> vec2f {
    switch layer {
        case 0u: {
            // Turf: soft tussocks grown into one another, fine blades combed over them.
            let t = cells(uv + 0.02 * vec2f(pn(uv, 16, 1u), pn(uv, 16, 2u)), 13, 3u, 1.0);
            let hump = 1.0 - smoothstep(0.0, 0.95, t.f1);
            let a = strokes(uv, 88, 11u, 2.7, 0.15, 0.80);
            let b = strokes(uv + 0.31, 64, 23u, 2.8, 0.11, 0.70);
            let c = strokes(uv + 0.17, 120, 37u, 2.4, 0.17, 0.60);
            var s = vec2f(0.0, 0.30);
            if (c.x > 0.05) { s = vec2f(c.x * 0.6, 0.12 + c.y * 0.72); }
            if (a.x > s.x) { s = a; }
            if (b.x * 1.05 > s.x) { s = b; }
            let big = fbm2(uv, 5, 4, 50u);
            let h = 0.30 * hump + 0.40 * s.x + 0.22 * big;
            return vec2f(h, (0.10 + 0.86 * s.y) * (0.78 + 0.30 * hump) * (1.0 + 0.30 * big));
        }
        case 1u: {
            // Soil: crumbs of every size grown into one another, a stone here and there.
            let big = fbm2(uv, 5, 6, 60u);
            let crumbs = ridged(uv + 0.01 * vec2f(pn(uv, 30, 71u), pn(uv, 30, 72u)), 26, 4, 70u);
            let grit = fbm2(uv, 70, 3, 75u);
            let p1 = rubble(uv, 15, 80u, 0.10);
            let p2 = rubble(uv + 0.4, 46, 85u, 0.16);
            var h = 0.42 + 0.50 * big + 0.16 * (crumbs - 0.45) + 0.09 * grit;
            var tone = 0.46 + 0.26 * big + 0.16 * (crumbs - 0.45) + 0.16 * grit;
            h = mix(h, h + 0.05 + 0.13 * p2.x, p2.y); tone = mix(tone, 0.46 + 0.16 * p2.z, p2.y * 0.8);
            h = mix(h, h + 0.08 + 0.26 * p1.x, p1.y); tone = mix(tone, 0.46 + 0.20 * p1.z, p1.y * 0.9);
            return vec2f(h * 0.62, tone);
        }
        case 2u: {
            // Rock: worn beds and spurs, split along two ways, chipped where they broke.
            let w = uv + 0.05 * vec2f(fbm2(uv, 4, 5, 100u), fbm2(uv, 4, 5, 110u));
            let r = ridged(w, 4, 7, 160u);
            let r2 = ridged(vec2f(w.x * 1.0, w.y * 3.0), 5, 5, 170u);
            let grain = fbm2(uv, 24, 6, 150u);
            var h = 0.62 * r + 0.42 * r2 + 0.20 * grain;
            var tone = 0.40 + 0.26 * (r - 0.4) + 0.18 * (r2 - 0.4) + 0.26 * grain;
            var cr = 0.0;
            var a = 0.20; var n = 7;
            for (var k = 0; k < 3; k++) {
                let q = w + 0.03 * vec2f(fbm2(uv, n * 2, 3, 130u + u32(k)), fbm2(uv, n * 2, 3, 140u + u32(k)));
                let c = cells(vec2f(q.x, q.y * 2.0) + f32(k) * 0.13, n, 120u + u32(k) * 7u, 1.0);
                h += a * (c.id.z - 0.5 + 0.8 * dot(c.to, c.id.xy - 0.5));
                tone += a * (c.id.w - 0.5) * 0.7;
                cr = max(cr, smoothstep(0.05, 0.0, c.f2 - c.f1) * smoothstep(0.05, 0.45, pn(uv, n, 180u + u32(k))) * (1.0 - 0.2 * f32(k)));
                a *= 0.6; n = n * 2 + 3;
            }
            return vec2f((h - 0.22 * cr) * 0.72, tone + 0.10 - 0.24 * cr);
        }
        case 3u: {
            // Sand: ripples that fork and die, steep on one side.
            let w = 0.055 * fbm2(uv, 3, 4, 200u) + 0.012 * pn(uv, 14, 210u);
            let ph = fract((uv.y + w) * 34.0);
            let saw = select((1.0 - ph) / 0.32, ph / 0.68, ph < 0.68);
            let s = saw * saw * (3.0 - 2.0 * saw);
            let amp = 0.45 + 0.55 * smoothstep(-0.3, 0.3, fbm2(uv, 4, 3, 220u));
            let ph2 = fract((uv.y * 1.0 + uv.x * 1.0 + w * 1.8) * 9.0);
            let grain = fbm2(uv, 160, 2, 230u);
            return vec2f(0.30 * s * amp + 0.10 * sin(ph2 * TAU) + 0.02 * grain + 0.25 * fbm2(uv, 4, 4, 240u) + 0.3, 0.50 + 0.10 * (s - 0.5) * amp + 0.10 * grain + 0.10 * fbm2(uv, 5, 4, 245u));
        }
        case 4u: {
            // Under the trees: dead leaves over one another, twigs, moss between.
            var h = 0.25 + 0.3 * fbm2(uv, 8, 5, 300u);
            var tone = 0.30 + 0.20 * fbm2(uv, 30, 3, 310u);
            for (var k = 0; k < 4; k++) {
                let n = 44 + k * 9;
                let p = uv * f32(n);
                let i = vec2<i32>(floor(p));
                for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
                    let o = i + vec2<i32>(x, y);
                    let q = h2(o, n, 320u + u32(k) * 5u);
                    let r = h2(o, n, 340u + u32(k) * 5u);
                    if (r.w > 0.72) { continue; }
                    let ang = q.z * TAU;
                    let d = vec2f(cos(ang), sin(ang));
                    let to = p - (vec2f(o) + q.xy);
                    let t = dot(to, d) / 0.62;
                    let s = dot(to, vec2f(-d.y, d.x)) / 0.26;
                    let edge = abs(s) - (1.0 - t * t) * (1.0 - 0.25 * t);
                    if (abs(t) > 1.0 || edge > 0.0) { continue; }
                    h += 0.10;
                    tone = mix(0.36, 0.66, r.x * r.x) * (0.80 + 0.28 * smoothstep(0.0, 0.25, abs(s)) + 0.16 * sign(s) * (r.y - 0.5));
                } }
            }
            let tw = strokes(uv, 14, 360u, 1.9, 0.035, 0.0);
            if (tw.x > 0.0) { h += 0.18; tone = 0.30 + 0.25 * tw.y; }
            return vec2f(h * 0.75, tone);
        }
        case 5u: {
            // Scree: broken stones lying on one another, small ones in the gaps, earth below.
            var h = 0.14 + 0.18 * fbm2(uv, 12, 5, 400u);
            var tone = 0.30 + 0.16 * fbm2(uv, 40, 3, 405u);
            var n = 96;
            for (var k = 0; k < 4; k++) {
                let p = rubble(uv + f32(k) * 0.23, n, 410u + u32(k) * 9u, 0.46 - 0.07 * f32(k));
                let up = 0.12 + 0.05 * f32(k) + p.x * (0.10 + 3.4 / f32(n));
                if (p.y > 0.0) {
                    let over = smoothstep(-0.05, 0.06, up - h) * p.y;
                    h = mix(h, up, over);
                    tone = mix(tone, (0.42 + 0.20 * p.z) * (0.80 + 0.26 * p.x), over);
                }
                n = n / 2 + 1;
            }
            return vec2f(h, tone * (1.0 + 0.22 * fbm2(uv, 60, 3, 440u)));
        }
        case 6u: {
            // Snow, carved by the wind.
            let w = vec2f(uv.x, uv.y) + 0.05 * vec2f(fbm2(uv, 4, 3, 500u), fbm2(uv, 4, 3, 505u));
            let s = ridged(vec2f(w.x, w.y * 3.0), 3, 5, 510u);
            let f = fbm2(vec2f(w.x * 1.0, w.y * 4.0), 12, 4, 520u);
            let d = fbm2(uv, 3, 4, 530u);
            return vec2f(0.35 * s + 0.25 * f + 0.45 * d + 0.3, 0.50 + 0.10 * (s - 0.45) + 0.08 * f + 0.05 * pn(uv, 256, 540u));
        }
        default: {
            // Bark: long plates up the trunk, parted by furrows that split and join, fibres along them.
            let w = vec2f(uv.x + 0.012 * pn(uv, 4, 600u) + 0.0035 * pn(uv, 22, 601u), uv.y + 0.13 * pn(uv, 8, 602u) + 0.05 * pn(uv, 19, 603u));
            let a = abs(pn(vec2f(w.x * 5.0, w.y), 5, 610u));
            let b = abs(pn(vec2f(w.x * 4.0, w.y + 0.37), 11, 611u));
            let f1_ = smoothstep(0.02, 0.26, a);
            let f2_ = smoothstep(0.0, 0.22, b);
            let plate = f1_ * (0.72 + 0.28 * f2_);
            let fibre = fbm2(vec2f(w.x * 5.0, w.y), 18, 5, 620u);
            let big = fbm2(uv, 4, 4, 625u);
            return vec2f(0.12 + 0.62 * plate + 0.16 * fibre, 0.20 + 0.26 * plate + 0.22 * fibre + 0.14 * big);
        }
    }
}

// ---------------------------------------------------------------- foliage

struct Leaf { tone: f32, lean: vec2f, cover: f32 }

// A leaf from `at` along the unit vector `d`: over what is there already.
fn leaf(acc: Leaf, p: vec2f, at: vec2f, d: vec2f, long: f32, wide: f32, tone: f32, roll: f32) -> Leaf {
    let to = p - at;
    let t = dot(to, d) / long;
    if (t < 0.0 || t > 1.0) { return acc; }
    let s = dot(to, vec2f(-d.y, d.x)) / wide;
    let half_ = sin(3.14159 * pow(t, 0.72));
    if (abs(s) > half_) { return acc; }
    let rib = smoothstep(0.10, 0.02, abs(s)) * 0.10;
    let fold = sign(s) * 0.16;
    return Leaf(tone * (1.0 + fold * (0.6 + roll) + rib - 0.10 * (1.0 - t)), clamp(d * (t - 0.5) * 0.8 + vec2f(-d.y, d.x) * (sign(s) * 0.35 + roll), vec2f(-0.95), vec2f(0.95)), 1.0);
}

fn twig(acc: Leaf, p: vec2f, a: vec2f, b: vec2f, w: f32) -> Leaf {
    let ab = b - a;
    let t = clamp(dot(p - a, ab) / dot(ab, ab), 0.0, 1.0);
    if (length(p - a - ab * t) > w * (1.0 - 0.6 * t)) { return acc; }
    return Leaf(0.20, vec2f(0.0), 1.0);
}

// A spray: twigs all over the card, each its own way but outwards on the whole, leaves on both
// sides. The deepest first, dark; the last ones lie on top, in the light.
fn spray(p: vec2f, twigs: i32, leaves: i32, long: f32, wide: f32, salt: u32) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    // Boughs behind, seen through the gaps.
    for (var k = 0; k < 7; k++) {
        let a = f32(k) * 0.9 + 0.3;
        acc = twig(acc, p, vec2f(0.5, 0.38), vec2f(0.5) + vec2f(cos(a), sin(a)) * 0.36, 0.0055);
    }
    let span = long * 2.6;
    for (var k = 0; k < twigs; k++) {
        let h = h1(k, salt);
        let depth = (f32(k) + 0.5) / f32(twigs);
        // Spread evenly, whichever comes first; ragged at the rim.
        let a = h.x * TAU;
        let r = 0.40 * sqrt(h.y) * (0.86 + 0.14 * sin(a * 5.0 + 1.3) * sin(a * 3.0));
        let mid = vec2f(0.5) + vec2f(cos(a), sin(a)) * r;
        if (length(p - mid) > span * 1.05) { continue; }
        let b = a + (h.z - 0.5) * 2.4;
        let d = vec2f(cos(b), sin(b));
        let root = mid - d * span * 0.45;
        let tip = mid + d * span * 0.35;
        acc = twig(acc, p, root, tip, 0.0022);
        // Heads of leaves in the light, hollows between them.
        let lump = 0.5 + 0.9 * pn(mid, 5, salt + 40u);
        for (var j = 0; j < leaves; j++) {
            let g = h1(k * 97 + j, salt + 3u);
            let t = (f32(j) + 0.6 * g.x) / f32(leaves);
            let side = select(-1.0, 1.0, (j & 1) == 0);
            let ang = side * mix(1.15, 0.25, t) + (g.y - 0.5) * 0.9;
            let c = cos(ang); let s = sin(ang);
            let dir = vec2f(d.x * c - d.y * s, d.x * s + d.y * c);
            let size = (0.70 + 0.6 * g.z);
            acc = leaf(acc, p, mix(root, tip, t), dir, long * size, wide * size, (0.20 + 0.44 * depth + 0.24 * lump) * (0.82 + 0.36 * g.w), (g.x - 0.5) * 0.9);
        }
    }
    return acc;
}

// Needles both sides of a twig: a comb, worked out rather than drawn one by one.
fn comb(acc: Leaf, p: vec2f, a: vec2f, b: vec2f, long: f32, many: f32, tone: f32, seed: f32) -> Leaf {
    let ab = b - a;
    let len = length(ab);
    let d = ab / len;
    let to = p - a;
    let s = dot(to, vec2f(-d.y, d.x));
    let along = dot(to, d) - abs(s) * 0.75;
    let t = along / len;
    if (t < -0.02 || t > 1.0) { return acc; }
    let l = long * (0.55 + 0.45 * sin(3.14159 * clamp(t * 0.9 + 0.12, 0.0, 1.0)));
    if (abs(s) > l) { return acc; }
    let k = along * many + select(0.0, 0.5, s > 0.0) + seed;
    let r = h1(i32(floor(k)) + 900, u32(seed * 97.0) + select(0u, 1u, s > 0.0));
    if (abs(s) > l * (0.65 + 0.35 * r.x)) { return acc; }
    let f = abs(fract(k) - 0.5) * 2.0;
    let stem = abs(s) < 0.0016;
    if (f > 0.80 * (1.0 - 0.6 * abs(s) / l) && !stem) { return acc; }
    return Leaf(select(tone * (0.75 + 0.45 * abs(s) / l + 0.25 * (r.y - 0.5)), 0.20, stem), vec2f(sign(s) * 0.4, 0.25), 1.0);
}

// A bough of spruce: v along it from the trunk. Twigs on the twigs, each its own way, thick with
// short needles; the lowest first, in the shade of the others.
fn bough(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var pass_ = 0; pass_ < 2; pass_++) {
        for (var k = 25; k >= 0; k--) {
            let h = h1(k, 900u + u32(pass_) * 40u);
            let t = (f32(k) + 0.2 + 0.6 * h.w) / 26.0;
            let side = select(-1.0, 1.0, ((k + pass_) & 1) == 0);
            let from_ = vec2f(0.5 + 0.012 * sin(t * 9.0), 0.02 + 0.88 * t);
            let len = (0.47 * pow(1.0 - t, 0.80) * (0.62 + 0.55 * h.x) + 0.035) * select(1.0, 0.72, pass_ == 1);
            let a = 0.78 + 0.55 * (h.y - 0.5);
            let to = from_ + vec2f(side * sin(a), cos(a)) * len;
            // Nothing near this twig: on to the next.
            let mid = (from_ + to) * 0.5;
            if (length(p - mid) > len * 0.95 + 0.05) { continue; }
            let deep = select(0.72, 1.0, pass_ == 1);
            for (var j = 0; j < 6; j++) {
                let g = h1(k * 7 + j, 910u + u32(pass_) * 40u);
                let q = mix(from_, to, 0.16 + 0.13 * f32(j) + 0.05 * g.z);
                let sd = select(-1.0, 1.0, (j & 1) == 0);
                let b = a + sd * (0.55 + 0.35 * g.w);
                let l = len * (0.40 - 0.045 * f32(j)) * (0.7 + 0.5 * g.x);
                acc = comb(acc, p, q, q + vec2f(side * sin(b), cos(b)) * l, 0.0135, 330.0, (0.50 + 0.18 * g.x) * deep, g.y);
            }
            acc = comb(acc, p, from_, to, 0.0155, 330.0, (0.58 + 0.18 * h.z) * deep, h.w);
        }
    }
    return comb(acc, p, vec2f(0.5, 0.0), vec2f(0.5, 0.985), 0.017, 330.0, 0.66, 0.3);
}

// Tufts of long needles at the ends of short twigs: pines.
fn tufts(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 110; k++) {
        let h = h1(k, 950u);
        let depth = f32(k) / 110.0;
        let a = f32(k) * 2.399963;
        let at = vec2f(0.5) + vec2f(cos(a), sin(a)) * 0.39 * sqrt(h.z);
        let to = p - at;
        let r = length(to);
        let long = 0.066 * (0.8 + 0.4 * h.x);
        if (r > long) { continue; }
        let ang = atan2(to.y, to.x) / TAU + h.y;
        let ray = fract(ang * 34.0);
        let id = h1(i32(floor(fract(ang) * 34.0)) + k * 50, 960u);
        if (r > long * (0.6 + 0.4 * id.x) || abs(ray - 0.5) * 2.0 * r > 0.0120 * (1.15 - r / long)) { if (r > 0.012) { continue; } }
        acc = Leaf((0.34 + 0.45 * depth) * (0.70 + 0.55 * r / long) * (0.85 + 0.3 * id.y), clamp(to / long * 0.8, vec2f(-0.9), vec2f(0.9)), 1.0);
    }
    return acc;
}

// Blades from the foot of the card. `heads`: 0 none, 1 seed heads, 2 flowers.
fn clump(p: vec2f, n: i32, tall: f32, wide: f32, heads: i32, salt: u32) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < n; k++) {
        let h = h1(k, salt);
        let g = h1(k, salt + 1u);
        let depth = f32(k) / f32(n);
        let top = tall * (0.45 + 0.55 * h.y) * (1.0 - 0.35 * depth);
        let x0 = 0.5 + (h.x - 0.5) * 0.36;
        let lean = ((h.x - 0.5) * 0.55 + (h.z - 0.5) * 0.35) * 0.72;
        if (p.y <= top) {
            let t = p.y / top;
            let x = x0 + (lean * t * t + (g.x - 0.5) * 0.06 * t) * 0.9;
            let w = wide * (0.7 + 0.6 * g.y) * (1.0 - t * t) + 0.0012;
            let s = (p.x - x) / w;
            if (abs(s) < 1.0) { acc = Leaf((0.22 + 0.55 * t + 0.10 * depth) * (0.82 + 0.36 * g.z) * (1.0 + 0.14 * sign(s)), vec2f(sign(s) * 0.4, 0.3), 1.0); }
        }
        let head = h1(k, salt + 2u);
        if (heads > 0 && head.x < select(0.42, 0.55, heads == 2)) {
            let at = vec2f(x0 + (lean + (g.x - 0.5) * 0.06) * 0.9, top);
            let to = p - at;
            if (heads == 1) {
                let q = vec2f(to.x / 0.011, (to.y + 0.03) / 0.055);
                if (dot(q, q) < 1.0) { acc = Leaf(0.80 + 0.2 * head.y, vec2f(q.x * 0.6, 0.2), 1.0); }
            } else {
                let r = length(to * vec2f(1.0, 1.35)) / (0.026 + 0.014 * head.z);
                let petals = 0.72 + 0.28 * cos(atan2(to.y, to.x) * 5.0 + head.w * 6.0);
                if (r < petals) { acc = Leaf(select(0.96, 0.62, r < 0.25) * (0.88 + 0.12 * head.y), clamp(to * 18.0, vec2f(-0.8), vec2f(0.8)), 1.0); }
            }
        }
    }
    return acc;
}

// A whole crown from far away: heads of leaves, each round, light on one another.
fn crown(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 46; k++) {
        let h = h1(k, 1000u);
        let depth = (f32(k) + 0.5) / 46.0;
        let a = f32(k) * 2.399963 + h.x;
        let far = 0.385 * sqrt(1.0 - 0.94 * depth) * (0.85 + 0.2 * h.y);
        let at = vec2f(0.5) + vec2f(cos(a), sin(a)) * far;
        let size = 0.062 + 0.050 * h.z;
        let to = (p - at) / size;
        if (dot(to, to) > 1.9) { continue; }
        for (var j = 0; j < 90; j++) {
            let g = h1(k * 61 + j, 1010u);
            let b = f32(j) * 2.399963 + g.x;
            let r = 0.92 * sqrt(1.0 - 0.94 * f32(j) / 90.0);
            let q = vec2f(cos(b), sin(b)) * r;
            let e = to - q;
            let d = vec2f(cos(b * 3.1 + g.y * 6.0), sin(b * 3.1 + g.y * 6.0));
            let s = vec2f(dot(e, d) / 0.20, dot(e, vec2f(-d.y, d.x)) / 0.095);
            if (dot(s, s) > 1.0) { continue; }
            acc = Leaf((0.36 + 0.34 * depth + 0.20 * f32(j) / 90.0) * (0.62 + 0.76 * g.z), clamp(q * 0.7 + (at - 0.5) * 1.2, vec2f(-0.9), vec2f(0.9)), 1.0);
        }
    }
    return acc;
}

// Soft grass: many fine blades bending over, none in ear.
fn sward(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 150; k++) {
        let h = h1(k, 870u);
        let g = h1(k, 871u);
        let depth = f32(k) / 150.0;
        let top = 0.94 * (0.38 + 0.62 * h.y) * (1.0 - 0.45 * depth);
        if (p.y > top) { continue; }
        let x0 = 0.5 + (h.x - 0.5) * 0.62;
        let lean = ((h.x - 0.5) * 0.34 + (h.z - 0.5) * 0.52) * 0.62;
        let t = p.y / top;
        let x = x0 + lean * pow(t, 1.8);
        let w = 0.0072 * (0.7 + 0.6 * g.y) * (1.0 - t * t * t) + 0.0010;
        let s = (p.x - x) / w;
        if (abs(s) < 1.0) { acc = Leaf((0.24 + 0.46 * t + 0.10 * depth) * (0.84 + 0.32 * g.z) * (1.0 + 0.10 * sign(s)), vec2f(sign(s) * 0.35, 0.3), 1.0); }
    }
    return acc;
}

// A frond: leaflets both sides of a rib, long at the foot, each toothed.
fn frond(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    let bend = 0.5 + 0.05 * sin(p.y * 2.6);
    if (abs(p.x - bend) < 0.0065 * (1.05 - p.y)) { acc = Leaf(0.42, vec2f(0.0), 1.0); }
    for (var k = 0; k < 52; k++) {
        let t = (f32(k >> 1u) + 0.5) / 26.0;
        let side = select(-1.0, 1.0, (k & 1) == 0);
        let y = 0.05 + 0.90 * t;
        let long = 0.43 * pow(1.0 - t, 0.62) * smoothstep(-0.10, 0.22, t) + 0.015;
        let g = h1(k, 880u);
        let a = 0.42 + 0.35 * t + 0.10 * (g.x - 0.5);
        let d = vec2f(side * cos(a), sin(a));
        let to = p - vec2f(0.5 + 0.05 * sin(y * 2.6), y);
        let u_ = dot(to, d) / long;
        if (u_ < 0.0 || u_ > 1.0) { continue; }
        let s = dot(to, vec2f(-d.y, d.x));
        let teeth = 0.72 + 0.28 * abs(fract(u_ * long * 46.0) - 0.5) * 2.0;
        let w = 0.0225 * (1.0 - 0.75 * t) * pow(1.0 - u_, 0.55) * teeth;
        if (abs(s) > w) { continue; }
        acc = Leaf((0.44 + 0.22 * u_ + 0.10 * (g.y - 0.5)) * (1.0 + 0.16 * sign(s)) - 0.12 * smoothstep(0.25, 0.0, abs(s) / w), vec2f(sign(s) * 0.4, 0.2), 1.0);
    }
    return acc;
}

// Low leafy plants: round leaves on short stems, as clover and violets have.
fn herbs(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 64; k++) {
        let h = h1(k, 890u);
        let g = h1(k, 891u);
        let depth = f32(k) / 64.0;
        let at = vec2f(0.5 + (h.x - 0.5) * 0.70, (0.80 - 0.62 * depth) * (0.45 + 0.55 * h.y) * (1.0 - 1.5 * (h.x - 0.5) * (h.x - 0.5)) + 0.08);
        let foot = vec2f(0.5 + (h.x - 0.5) * 0.30, 0.0);
        let stem = twig(acc, p, foot, at, 0.0045);
        if (stem.cover > acc.cover || stem.tone != acc.tone) { acc = Leaf(0.34, vec2f(0.0), 1.0); }
        let size = 0.052 + 0.042 * g.x;
        for (var j = 0; j < 3; j++) {
            let a = 1.57 + (f32(j) - 1.0) * 1.75 + (g.y - 0.5) * 1.1;
            let q = (p - at - vec2f(cos(a), sin(a) * 0.72) * size * 0.72) / vec2f(size, size * 0.70);
            let r = dot(q, q);
            if (r > 1.0) { continue; }
            let along = abs(dot(q, vec2f(-sin(a), cos(a))));
            acc = Leaf((0.40 + 0.30 * depth) * (0.84 + 0.32 * g.z) * (1.0 + 0.14 * (1.0 - r)) + 0.09 * smoothstep(0.14, 0.02, along), clamp(q * 0.55, vec2f(-0.8), vec2f(0.8)), 1.0);
        }
    }
    return acc;
}

fn foliage(layer: u32, p: vec2f) -> Leaf {
    switch layer {
        case 9u: { return spray(p, 90, 9, 0.052, 0.0145, 700u); }
        case 10u: { return spray(p, 170, 11, 0.030, 0.0072, 760u); }
        case 11u: { return bough(p); }
        case 12u: { return clump(p, 90, 0.96, 0.0085, 1, 800u); }
        case 13u: { return crown(p); }
        case 14u: { return tufts(p); }
        case 16u: { return sward(p); }
        case 17u: { return frond(p); }
        case 18u: { return herbs(p); }
        default: { return clump(p, 70, 0.90, 0.0075, 2, 850u); }
    }
}

@compute @workgroup_size(8, 8)
fn draw(@builtin(global_invocation_id) id: vec3u) {
    let layer = which.x;
    let uv = (vec2f(id.xy) + 0.5) / SIDE;
    if (layer == 8u) {
        // Wide patterns, one to a channel: patches, ridges, clumps, streaks.
        let w = uv + 0.03 * vec2f(fbm2(uv, 4, 3, 40u), fbm2(uv, 4, 3, 45u));
        let c = cells(w, 9, 20u, 0.95);
        let v = vec4f(0.5 + 0.62 * fbm2(uv, 4, 8, 1u), ridged(w, 4, 7, 10u) * 0.95, clamp(1.15 - c.f1 * 1.1 + 0.35 * fbm2(uv, 24, 5, 21u), 0.0, 1.0), 0.5 + 0.62 * fbm2(w + 0.37, 12, 7, 30u));
        textureStore(out, id.xy, i32(layer), clamp(v, vec4f(0.0), vec4f(1.0)));
        return;
    }
    if (layer > 8u) {
        // Four looks a texel; what is bare keeps the tone of what is near, or its edges would darken.
        var sum = vec4f(0.0);
        for (var k = 0; k < 4; k++) {
            let q = uv + (vec2f(f32(k & 1), f32(k >> 1)) - 0.5) * 0.5 / SIDE;
            // (Up is up.)
            let l = foliage(layer, vec2f(q.x, 1.0 - q.y));
            sum += vec4f(l.tone, l.lean, 1.0) * l.cover;
        }
        let k = 1.0 / max(sum.w, 1e-3);
        let bare = sum.w < 0.5;
        textureStore(out, id.xy, i32(layer), vec4f(select(clamp(sum.x * k, 0.0, 1.0), 0.5, bare), select(sum.yz * k, vec2f(0.0), bare) * 0.5 + 0.5, sum.w * 0.25));
        return;
    }
    let e = 1.0 / SIDE;
    let c = matter(layer, uv);
    let dx = matter(layer, uv + vec2f(e, 0.0)).x - matter(layer, uv - vec2f(e, 0.0)).x;
    let dy = matter(layer, uv + vec2f(0.0, e)).x - matter(layer, uv - vec2f(0.0, e)).x;
    // (Per 1/64 of the tile: the reader sets how steep that is.)
    let g = vec2f(dx, dy) * SIDE * 0.5 / 64.0;
    textureStore(out, id.xy, i32(layer), vec4f(clamp(c.y, 0.0, 1.0), clamp(c.x, 0.0, 1.0), clamp(g * 0.5 + 0.5, vec2f(0.0), vec2f(1.0))));
}
