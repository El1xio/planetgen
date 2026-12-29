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
            // Soil: crumbs of every size grown into one another, dried and split in places, with
            // grit, stones half sunk in it and a few twigs.
            let big = fbm2(uv, 4, 5, 60u);
            let crumbs = ridged(uv + 0.012 * vec2f(pn(uv, 30, 71u), pn(uv, 30, 72u)), 26, 4, 70u) - 0.45;
            let grit = fbm2(uv, 90, 3, 75u);
            var h = 0.26 + 0.17 * big + 0.08 * crumbs + 0.035 * grit;
            var tone = 0.46 + 0.22 * big + 0.20 * crumbs + 0.20 * grit;
            // Plates of dry mud, their edges curling up.
            let c = cells(uv + 0.016 * vec2f(fbm2(uv, 12, 4, 61u), fbm2(uv, 12, 4, 64u)), 13, 66u, 0.95);
            let e = c.f2 - c.f1;
            let split_ = smoothstep(0.02, 0.30, pn(uv, 3, 68u) + 0.5 * pn(uv, 7, 69u));
            h += split_ * (0.05 * smoothstep(0.35, 0.10, e) - 0.17 * smoothstep(0.085, 0.015, e) + 0.05 * (c.id.x - 0.5));
            tone += split_ * (0.10 * (c.id.y - 0.5) - 0.12 * smoothstep(0.07, 0.015, e));
            var many = array<i32, 3>(110, 41, 15);
            var share = array<f32, 3>(0.16, 0.13, 0.12);
            var tall = array<f32, 3>(0.09, 0.17, 0.30);
            for (var k = 0; k < 3; k++) {
                let n = many[k];
                let p = rubble(uv + 0.37 * f32(k), n, 80u + u32(k) * 5u, share[k]);
                if (p.y <= 0.0) { continue; }
                let up = h + tall[k] * p.x * p.x + 0.015;
                let grain = 0.10 * fbm2(uv, 60, 4, 77u);
                h = mix(h, up + 0.25 * grain, p.y);
                tone = mix(tone, 0.42 + 0.34 * p.z + 1.6 * grain, p.y * 0.92);
            }
            let tw = strokes(uv, 9, 88u, 1.7, 0.022, 0.0);
            if (tw.x > 0.0) { h += 0.07; tone = 0.26 + 0.30 * tw.y; }
            return vec2f(h, tone);
        }
        case 2u: {
            // Rock: wide faces, flaked in steps that break off on one side only, each with its own
            // chipped edge; a few splits, nearly straight, that die out. No net of veins.
            let w = uv + 0.020 * vec2f(fbm2(uv, 5, 6, 100u), fbm2(uv, 5, 6, 110u));
            let grain = fbm2(uv, 32, 5, 150u);
            let c = cells(w, 4, 120u, 1.0);
            // (Tilted, and brought back to level at the edges: they meet without a seam.)
            var h = 0.42 + 0.34 * dot(c.to, c.id.xy - 0.5) * smoothstep(0.0, 0.35, c.f2 - c.f1) + 0.17 * grain;
            var tone = 0.60 + 0.10 * (c.id.w - 0.5) * smoothstep(0.0, 0.10, c.f2 - c.f1) + 0.24 * grain;
            var a = 0.17; var n = 3;
            for (var k = 0; k < 4; k++) {
                let s = u32(k) * 7u;
                // Longer one way, the next size across.
                let q = select(vec2f(w.x * 2.0, w.y), vec2f(w.x, w.y * 2.0), (k & 1) == 0);
                let v = 2.6 * pn(q, n, 130u + s) + 0.9 * pn(w, n * 3, 131u + s) + 0.35 * pn(w, n * 9, 132u + s);
                let f = fract(v);
                let edge = smoothstep(0.62, 0.99, f);
                // How hard the layer is: here a ledge, there worn smooth.
                let hard = smoothstep(-0.25, 0.30, pn(uv, n, 133u + s));
                h += a * hard * (0.55 * (edge - f) + 0.18 * (h2(vec2<i32>(i32(floor(v)), k), 64, 134u).x - 0.5));
                tone += 0.10 * hard * (h2(vec2<i32>(i32(floor(v)), k), 64, 135u).x - 0.5);
                a *= 0.60; n = n * 2 + 1;
            }
            var cr = 0.0;
            for (var k = 0; k < 2; k++) {
                let q = select(vec2f(w.x, w.y * 4.0), vec2f(w.x * 4.0, w.y), k == 1);
                let l = abs(pn(q, 2 + k, 180u + u32(k)));
                cr = max(cr, smoothstep(0.035, 0.0, l) * smoothstep(0.10, 0.45, pn(uv, 5, 185u + u32(k))));
            }
            return vec2f((h - 0.16 * cr) * 0.95, tone - 0.10 * cr);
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
            var h = 0.16 + 0.26 * fbm2(uv, 6, 5, 300u);
            var tone = 0.24 + 0.20 * fbm2(uv, 30, 3, 310u);
            for (var k = 0; k < 4; k++) {
                let n = 23 + k * 7;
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
                    // Curled: the edges stand up, or the rib does.
                    h += 0.055 + 0.16 * (r.y - 0.35) * s * s + 0.07 * (r.z - 0.5) * t;
                    tone = mix(0.30, 0.78, r.x * r.x) * (0.74 + 0.34 * smoothstep(0.0, 0.16, abs(s)) + 0.16 * sign(s) * (r.y - 0.5) + 0.10 * sin((t * 3.0 - abs(s)) * 14.0) * smoothstep(0.1, 0.3, abs(s)));
                } }
            }
            let tw = strokes(uv, 11, 360u, 1.9, 0.026, 0.0);
            if (tw.x > 0.0) { h += 0.16; tone = 0.26 + 0.25 * tw.y; }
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
            // Snow carved by the wind: tongues drawn out along it, steep where it comes from, in
            // layers cut one over the other; soft drifts between them.
            let d = fbm2(uv, 3, 4, 530u);
            var h = 0.40 * d + 0.42;
            var tone = 0.50 + 0.05 * d;
            var a = 0.30;
            for (var k = 0; k < 3; k++) {
                let n = 3 + 3 * k;
                let s0 = pn(vec2f(uv.x, uv.y * 3.0) + 0.37 * f32(k), n, 510u + u32(k));
                let w = vec2f(uv.x + 0.055 * s0 / f32(k + 1) + 0.02 * fbm2(uv, 6, 2, 505u + u32(k)), uv.y + 0.016 * fbm2(uv, 5, 4, 500u + u32(k)));
                let s = pn(vec2f(w.x, w.y * 3.0) + 0.21 * f32(k), n, 520u + u32(k)) + 0.26 * pn(vec2f(w.x, w.y * 3.0), n * 4, 525u);
                // (An edge, then a long slope behind.)
                let lip = smoothstep(-0.02, 0.07, s) * (1.0 - 0.75 * smoothstep(0.07, 0.75, s));
                h += a * lip;
                tone += 0.05 * lip;
                a *= 0.62;
            }
            let f = fbm2(vec2f(uv.x, uv.y * 2.0), 26, 4, 540u);
            return vec2f((h + 0.035 * f) * 0.80, tone + 0.05 * f + 0.05 * pn(uv, 256, 545u));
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
    let half_ = sin(3.14159 * pow(t, 0.72)) * (1.0 + 0.06 * sin(t * 34.0 + roll * 20.0));
    let out_ = abs(s) - half_;
    if (out_ > 0.0) {
        // Beside it: its shadow on the leaves below.
        return Leaf(acc.tone * mix(0.68, 1.0, smoothstep(0.0, 0.75, out_)), acc.lean, acc.cover);
    }
    // Fine veins off the rib, the blade arched between it and the edge.
    let rib = smoothstep(0.12, 0.0, abs(s)) * 0.12;
    let vein = 0.05 * sin((t * 9.0 - abs(s) * 2.2) * TAU * 0.5);
    let arch = s / max(half_, 0.2);
    let worn = 0.10 * pn(p, 90, 77u);
    return Leaf(tone * (1.0 + arch * 0.10 * (0.6 + roll) + rib + vein + worn + 0.16 * (t - 0.5)), clamp(d * (t - 0.4) * 0.9 + vec2f(-d.y, d.x) * (arch * 0.55 + roll), vec2f(-0.95), vec2f(0.95)), 1.0);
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
            acc = leaf(acc, p, mix(root, tip, t), dir, long * size, wide * size, (0.13 + 0.50 * depth + 0.28 * lump) * (0.72 + 0.56 * g.w), (g.x - 0.5) * 0.9);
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
    // (What lies under a twig is in its shade.)
    let under = Leaf(acc.tone * mix(0.58, 0.96, abs(s) / l), acc.lean, acc.cover);
    let k = along * many + select(0.0, 0.5, s > 0.0) + seed;
    let r = h1(i32(floor(k)) + 900, u32(seed * 97.0) + select(0u, 1u, s > 0.0));
    if (abs(s) > l * (0.55 + 0.45 * r.x)) { return under; }
    let f = abs(fract(k) - 0.5) * 2.0;
    let stem = abs(s) < 0.0016;
    if (f > 0.80 * (1.0 - 0.6 * abs(s) / l) && !stem) { return under; }
    // Old needles by the trunk, young ones at the tip; each round, and leaning its own way.
    return Leaf(select(tone * (0.52 + 0.50 * abs(s) / l + 0.45 * (r.y - 0.5) + 0.26 * t), 0.16, stem), clamp(vec2f(-d.y, d.x) * sign(s) * (0.35 + 0.5 * abs(s) / l) + d * (r.z - 0.3) * 0.8, vec2f(-0.95), vec2f(0.95)), 1.0);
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
        acc = Leaf((0.22 + 0.52 * depth) * (0.52 + 0.75 * r / long) * (0.75 + 0.5 * id.y), clamp(to / long * 0.8, vec2f(-0.9), vec2f(0.9)), 1.0);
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
        // (The blades at the rim are short, and lie down: no clump ends like a brush.)
        let rim = 1.0 - 0.60 * pow(abs(h.x - 0.5) * 2.0, 1.5);
        let top = tall * (0.45 + 0.55 * h.y) * (1.0 - 0.35 * depth) * rim;
        let x0 = 0.5 + (h.x - 0.5) * 0.44;
        let lean = ((h.x - 0.5) * 0.55 + (h.z - 0.5) * 0.35) * 0.72;
        if (p.y <= top) {
            let t = p.y / top;
            let x = x0 + (lean * t * t + (g.x - 0.5) * 0.06 * t) * 0.9;
            let w = wide * (0.7 + 0.6 * g.y) * (1.0 - t * t) + 0.0012;
            let s = (p.x - x) / w;
            if (abs(s) < 1.0) { acc = Leaf((0.10 + 0.70 * pow(t, 0.8) + 0.10 * depth) * (0.70 + 0.60 * g.z) * (1.0 - 0.22 * s * s), vec2f(s * 0.7 + (g.x - 0.5) * 0.5, 0.3), 1.0); }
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
    for (var k = 0; k < 190; k++) {
        let h = h1(k, 870u);
        let g = h1(k, 871u);
        let depth = f32(k) / 190.0;
        let rim = 1.0 - 0.72 * pow(abs(h.x - 0.5) * 2.0, 1.6);
        let top = 0.96 * (0.38 + 0.62 * h.y) * (1.0 - 0.45 * depth) * rim;
        if (p.y > top) { continue; }
        let x0 = 0.5 + (h.x - 0.5) * 0.66;
        let lean = ((h.x - 0.5) * 0.44 + (h.z - 0.5) * 0.48) * 0.62;
        let t = p.y / top;
        let x = x0 + lean * pow(t, 1.8);
        let w = 0.0072 * (0.7 + 0.6 * g.y) * (1.0 - t * t * t) + 0.0010;
        let s = (p.x - x) / w;
        if (abs(s) < 1.0) { acc = Leaf((0.10 + 0.62 * pow(t, 0.8) + 0.10 * depth) * (0.70 + 0.60 * g.z) * (1.0 - 0.22 * s * s), vec2f(s * 0.7 + (g.x - 0.5) * 0.5, 0.3), 1.0); }
    }
    return acc;
}

// A frond: long leaflets both sides of a rib, each tapering to its point, the upper ones over the
// lower, light along their own rib.
fn frond(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 76; k++) {
        let t = (f32(k >> 1u) + 0.5) / 38.0;
        let side = select(-1.0, 1.0, (k & 1) == 0);
        let g = h1(k, 880u);
        let y = 0.03 + 0.91 * t + 0.010 * (g.w - 0.5);
        let long = (0.44 * pow(1.0 - t, 0.70) * smoothstep(-0.12, 0.25, t) + 0.025) * (0.88 + 0.18 * g.z);
        let to = p - vec2f(0.5 + 0.05 * sin(y * 2.6), y);
        let u0 = to.x * side / long;
        if (u0 < -0.05 || u0 > 1.05) { continue; }
        // Rising from the rib, then bending over.
        let a = 0.50 + 0.45 * t + 0.16 * (g.x - 0.5);
        let d = vec2f(side * cos(a), sin(a));
        let u_ = dot(to, d) / long;
        if (u_ < 0.0 || u_ > 1.0) { continue; }
        let s = dot(to, vec2f(-d.y, d.x)) * side + 0.050 * long * u_ * u_ * (1.0 + g.y);
        let w = 0.0128 * (1.0 - 0.55 * t) * smoothstep(-0.06, 0.16, u_) * pow(1.0 - u_, 0.62);
        let e = abs(s) / max(w, 1e-5);
        if (e > 1.0) {
            acc.tone *= mix(0.62, 1.0, smoothstep(1.0, 2.1, e));
            continue;
        }
        let q = s / max(w, 1e-5);
        acc = Leaf((0.30 + 0.24 * u_ + 0.20 * (g.y - 0.5)) * (1.0 + 0.13 * q) + 0.07 * smoothstep(0.22, 0.0, e), clamp(vec2f(-d.y, d.x) * side * q * 0.6 + d * (u_ - 0.4) * 0.8, vec2f(-0.9), vec2f(0.9)), 1.0);
    }
    let bend = 0.5 + 0.05 * sin(p.y * 2.6);
    let r = abs(p.x - bend) / (0.0062 * (1.08 - p.y));
    if (r < 1.0 && p.y < 0.97) { acc = Leaf(0.34 + 0.14 * (1.0 - r * r), vec2f((p.x - bend) * 90.0, 0.0), 1.0); }
    return acc;
}

// Low leafy plants: round leaves on short stems, as clover and violets have.
fn herbs(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 96; k++) {
        let h = h1(k, 890u);
        let g = h1(k, 891u);
        let depth = f32(k) / 96.0;
        let at = vec2f(0.5 + (h.x - 0.5) * 0.70, (0.84 - 0.74 * depth) * (0.42 + 0.58 * h.y) * (1.0 - 1.5 * (h.x - 0.5) * (h.x - 0.5)) + 0.05);
        let foot = vec2f(0.5 + (h.x - 0.5) * 0.30, 0.0);
        let stem = twig(acc, p, foot, at, 0.0045);
        if (stem.cover > acc.cover || stem.tone != acc.tone) { acc = Leaf(0.34, vec2f(0.0), 1.0); }
        let size = 0.036 + 0.036 * g.x;
        for (var j = 0; j < 3; j++) {
            let a = 1.57 + (f32(j) - 1.0) * 1.75 + (g.y - 0.5) * 1.1;
            // Oval, a little pointed, each in the light by itself.
            acc = leaf(acc, p, at, normalize(vec2f(cos(a), sin(a) * 0.72)), size * (1.5 + 0.5 * g.w), size * 0.52, (0.20 + 0.36 * at.y + 0.14 * depth) * (0.66 + 0.68 * g.z), (g.y - 0.5) * 0.9);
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
    // Little light finds its way down the hollows: what stands around, and how steeply.
    // (Layer 7 is bark, which has shades of its own.)
    var tone = c.y;
    if (layer < 7u) {
        var stands = array<f32, 7>(30.0, 56.0, 95.0, 14.0, 36.0, 76.0, 40.0);
        let steep = stands[layer];
        var shut = 0.0;
        for (var k = 0; k < 8; k++) {
            let a = f32(k) * 2.399963;
            let r = 2.5 + 2.6 * f32(k);
            let t = max(matter(layer, uv + vec2f(cos(a), sin(a)) * r * e).x - c.x, 0.0) * steep / r;
            shut += t / sqrt(1.0 + t * t);
        }
        tone *= 1.0 - 0.95 * shut / 8.0;
    }
    textureStore(out, id.xy, i32(layer), vec4f(clamp(tone, 0.0, 1.0), clamp(c.x, 0.0, 1.0), clamp(g * 0.5 + 0.5, vec2f(0.0), vec2f(1.0))));
}
