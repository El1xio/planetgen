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

// Hollows broken out of a stone, each a shallow bowl, sharp arrises where two of them meet.
// x: height, y: how far from an arris, z: a number of the hollow's own.
fn chips(uv: vec2f, n: i32, salt: u32, steep: f32) -> vec3f {
    let p = uv * f32(n);
    let i = vec2<i32>(floor(p));
    var a = 9.0; var b = 9.0; var id = 0.0;
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let o = i + vec2<i32>(x, y);
        let h = h2(o, n, salt);
        let k = h2(o, n, salt + 17u);
        let to = p - (vec2f(o) + 0.5 + (h.xy - 0.5) * 0.75);
        let v = 0.30 * h.z + dot(to, k.xy - 0.5) * steep + 0.85 * dot(to, to);
        if (v < a) { b = a; a = v; id = k.z; } else if (v < b) { b = v; }
    } }
    return vec3f(a, b - a, id);
}

// Stones one by one, each a broken block turned its own way: flat faces, blunt arrises, lying over
// its neighbours. x: height, y: cover, z: a number of its own.
fn rubble(uv: vec2f, n: i32, salt: u32, share: f32) -> vec3f {
    let w = uv + vec2f(pn(uv, n * 3, salt + 5u), pn(uv, n * 3, salt + 6u)) * 0.055 / f32(n);
    let p = w * f32(n);
    let i = vec2<i32>(floor(p));
    var best = vec3f(0.0);
    var most = 0.0;
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let o = i + vec2<i32>(x, y);
        let h = h2(o, n, salt);
        if (h.w > share) { continue; }
        let k = h2(o, n, salt + 31u);
        let to = p - (vec2f(o) + 0.5 + (h.xy - 0.5) * 0.9);
        let size = 0.36 + 0.40 * k.x * k.x + 0.08 * k.y;
        if (dot(to, to) > 1.3 * size * size) { continue; }
        // Seven sides, no two alike; the nearest rules, a little rounded.
        let a = h.z * TAU;
        let q = vec2f(cos(a) * to.x + sin(a) * to.y, (cos(a) * to.y - sin(a) * to.x) * (1.05 + 0.65 * k.y)) / size;
        var d = 0.0; var d2 = 0.0;
        for (var j = 0; j < 7; j++) {
            let r = fract(k.zw * vec2f(7.31, 5.17) * f32(j + 1) + k.w);
            let b = (f32(j) + 0.75 * r.x) * TAU / 7.0;
            let e = dot(q, vec2f(cos(b), sin(b))) / (0.72 + 0.28 * r.y);
            if (e > d) { d2 = d; d = e; } else if (e > d2) { d2 = e; }
        }
        d += 0.22 * smoothstep(0.35, 0.0, d - d2) * d * d;
        if (d >= 1.0) { continue; }
        // The top leans its own way; a second face cut across it.
        let lie = dot(q, k.zw - 0.5);
        let cut = 0.95 + 0.55 * k.y - 0.9 * dot(q, vec2f(cos(k.w * TAU), sin(k.w * TAU)));
        let side = (1.0 - d) * (2.0 + 2.2 * k.z);
        let lid = min(0.92 + 0.55 * lie, cut);
        let top = min(side, lid) - 0.16 * max(0.35 - abs(side - lid), 0.0);
        let up = max(top, 0.02) * (0.55 + 0.45 * k.x);
        if (up + 0.5 > most) { most = up + 0.5; best = vec3f(up, smoothstep(1.0, 0.90, d), k.y); }
    } }
    return best;
}

// Cells drawn out along y: `n` of them each way.
fn long_cells(uv: vec2f, n: vec2<i32>, salt: u32, loose: f32) -> Cell {
    let p = uv * vec2f(n);
    let i = vec2<i32>(floor(p));
    var c = Cell(9.0, 9.0, vec4f(0.0), vec2f(0.0));
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let o = i + vec2<i32>(x, y);
        let q = ((o % n) + n) % n;
        let h = h2(q, 4096, salt);
        let to = p - (vec2f(o) + 0.5 + (h.xy - 0.5) * loose);
        let d = length(to);
        if (d < c.f1) { c.f2 = c.f1; c.f1 = d; c.id = h2(q, 4096, salt + 91u); c.to = to; } else if (d < c.f2) { c.f2 = d; }
    } }
    return c;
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
            // Soil: clods and crumbs of every size lying on one another, grit, stones half sunk in
            // it, a few straws. No net of cracks.
            let big = fbm2(uv, 4, 5, 60u);
            let grit = fbm2(uv, 100, 3, 75u);
            let w = uv + 0.010 * vec2f(pn(uv, 22, 71u), pn(uv, 22, 72u));
            var h = 0.225 + 0.21 * big + 0.035 * grit;
            var tone = 0.455 + 0.24 * big + 0.24 * grit;
            var n = 150;
            for (var k = 0; k < 4; k++) {
                // Crumbs: of the earth itself, more here, fewer there.
                let some = clamp(0.62 - 0.10 * f32(k) + 0.55 * pn(uv, 5 + k, 65u + u32(k)), 0.0, 0.9);
                let p = rubble(w + 0.29 * f32(k), n, 84u + u32(k) * 9u, some);
                if (p.y > 0.0) {
                    let up = h + p.x * (0.030 + 2.3 / f32(n));
                    h = mix(h, up + 0.02 * grit, p.y);
                    tone = mix(tone, tone * (0.90 + 0.24 * p.x) + 0.10 * (p.z - 0.5), p.y);
                }
                n = n * 5 / 9;
            }
            var many = array<i32, 3>(90, 37, 14);
            var share = array<f32, 3>(0.17, 0.16, 0.15);
            var tall = array<f32, 3>(0.09, 0.19, 0.36);
            for (var k = 0; k < 3; k++) {
                let p = rubble(uv + 0.37 * f32(k), many[k], 180u + u32(k) * 5u, share[k]);
                if (p.y <= 0.0) { continue; }
                // Sunk in: the earth comes up its sides.
                let up = h * 0.6 + 0.09 + tall[k] * (p.x - 0.22);
                let on = p.y * smoothstep(-0.02, 0.03, up - h);
                let grain = 0.10 * fbm2(uv, 60, 4, 77u);
                h = mix(h, up + 0.25 * grain, on);
                tone = mix(tone, 0.44 + 0.28 * p.z + 1.6 * grain, on * 0.88);
            }
            let tw = strokes(uv, 8, 88u, 0.9, 0.016, 0.0);
            if (tw.x > 0.0) { h += 0.05; tone = 0.40 + 0.35 * tw.y; }
            return vec2f(h, tone);
        }
        case 2u: {
            // Rock: broken faces of every size meeting along arrises, thin beds that break off on
            // one side, a coarse grain. No net of veins.
            let w = uv + 0.016 * vec2f(fbm2(uv, 5, 6, 100u), fbm2(uv, 5, 6, 110u));
            let grain = fbm2(uv, 70, 4, 150u) + 0.35 * fbm2(uv, 20, 3, 155u);
            let a = chips(w, 4, 120u, 1.2);
            let b = chips(w + 0.31, 9, 123u, 1.2);
            let c = chips(uv + 0.006 * vec2f(pn(uv, 40, 128u), pn(uv, 40, 129u)), 23, 126u, 1.2);
            let d = chips(uv + 0.004 * vec2f(pn(uv, 90, 128u), pn(uv, 90, 129u)) + 0.17, 57, 131u, 1.2);
            // Here it is freshly broken, there worn.
            let fresh = smoothstep(-0.35, 0.30, fbm2(uv, 3, 4, 140u));
            var h = 0.17 + 0.62 * a.x + 0.38 * b.x + (0.08 + 0.15 * fresh) * c.x + (0.02 + 0.06 * fresh) * d.x + 0.07 * grain;
            var tone = 0.60 + 0.12 * (a.z - 0.5) + 0.10 * (b.z - 0.5) + (0.04 + 0.09 * fresh) * (c.z - 0.5) + 0.08 * fresh * (d.z - 0.5) + 0.20 * grain;
            // Beds.
            var s = 0.15; var n = 3;
            for (var k = 0; k < 3; k++) {
                let u_ = u32(k) * 7u;
                let v = 2.6 * pn(vec2f(w.x, w.y * 2.0), n, 130u + u_) + 0.8 * pn(w, n * 3, 131u + u_) + 0.35 * pn(w, n * 9, 132u + u_);
                let f = fract(v);
                let hard = smoothstep(-0.10, 0.35, pn(uv, n, 133u + u_));
                let own = h2(vec2<i32>(i32(floor(v)), k), 64, 134u);
                h += s * hard * (0.55 * (smoothstep(0.70, 0.99, f) - f) + 0.15 * (own.x - 0.5));
                tone += 0.10 * hard * (own.y - 0.5);
                s *= 0.60; n = n * 2 + 1;
            }
            // The arrises, bruised paler.
            tone += 0.06 * smoothstep(0.07, 0.0, c.y) * fresh + 0.05 * smoothstep(0.05, 0.0, b.y);
            return vec2f(h * 0.86, tone);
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
            // Under the trees: dead leaves over one another, whole ones, lobed ones, scraps gone to
            // mould below; twigs.
            let mould = fbm2(uv, 34, 4, 310u);
            var h = 0.13 + 0.24 * fbm2(uv, 6, 5, 300u) + 0.05 * mould;
            var tone = 0.21 + 0.24 * mould;
            var many = array<i32, 5>(53, 41, 32, 25, 19);
            for (var k = 0; k < 5; k++) {
                let n = many[k];
                let p = (uv + 0.13 * f32(k)) * f32(n);
                let i = vec2<i32>(floor(p));
                for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
                    let o = i + vec2<i32>(x, y);
                    let q = h2(o, n, 320u + u32(k) * 5u);
                    let r = h2(o, n, 340u + u32(k) * 5u);
                    if (r.w > 0.66) { continue; }
                    let ang = q.z * TAU;
                    let d = vec2f(cos(ang), sin(ang));
                    let to = p - (vec2f(o) + q.xy);
                    // Seen aslant, more or less; bent along its rib.
                    let t = dot(to, d) / (0.48 + 0.22 * q.w);
                    let s = (dot(to, vec2f(-d.y, d.x)) + 0.22 * (r.z - 0.5) * t * t) / (0.18 + 0.16 * r.y);
                    if (abs(t) > 1.0 || abs(s) > 1.25) { continue; }
                    let lobed = step(0.62, fract(r.x * 5.7));
                    var rim = (1.0 - t * t) * (1.0 - 0.28 * t);
                    rim *= 1.0 + lobed * (0.26 * sin(t * 9.5 + abs(s) * 1.5) - 0.02) + 0.08 * pn(uv, n * 5, 330u);
                    if (abs(s) > rim) { continue; }
                    let e = rim - abs(s);
                    // Curled: the edges stand up, or the rib does. Its veins, stains, a pale rib.
                    let bow = r.y - 0.35;
                    h += 0.062 + 0.15 * bow * s * s + 0.07 * (r.z - 0.5) * t - 0.02 * smoothstep(0.10, 0.0, abs(s));
                    let vein = smoothstep(0.20, 0.0, abs(fract(t * 3.2 - abs(s) * 0.9) - 0.5));
                    let old = 0.25 + 0.40 * fract(r.x * 13.1) * fract(r.x * 13.1) + 0.035 * f32(k);
                    let half_ = 1.0 + 0.22 * sign(s) * (r.z - 0.5);
                    tone = old * half_ * (0.86 + 0.24 * smoothstep(0.0, 0.22, e) + 0.16 * smoothstep(0.09, 0.02, abs(s)) + 0.07 * vein + 0.55 * mould * (0.3 + q.w));
                } }
            }
            let tw = strokes(uv, 9, 360u, 1.1, 0.024, 0.0);
            if (tw.x > 0.0) { h += 0.13; tone = 0.28 + 0.25 * tw.y; }
            return vec2f(h * 0.75, tone);
        }
        case 5u: {
            // Scree: broken stones heaped on one another, small ones in the gaps, grit below.
            let grain = fbm2(uv, 60, 4, 440u);
            var h = 0.13 + 0.16 * fbm2(uv, 9, 5, 400u) + 0.03 * grain;
            var tone = 0.27 + 0.20 * fbm2(uv, 40, 3, 405u);
            var many = array<i32, 6>(130, 84, 55, 35, 21, 12);
            for (var k = 0; k < 6; k++) {
                let n = many[k];
                let p = rubble(uv + f32(k) * 0.23, n, 410u + u32(k) * 9u, 0.78 - 0.07 * f32(k));
                if (p.y <= 0.0) { continue; }
                let up = h * 0.55 + 0.055 + p.x * (0.065 + 3.0 / f32(n)) + 0.02 * grain;
                let over = smoothstep(-0.02, 0.03, up - h) * p.y;
                h = mix(h, up, over);
                tone = mix(tone, (0.37 + 0.27 * p.z) * (0.84 + 0.22 * p.x) * (1.0 + 0.55 * grain), over);
            }
            return vec2f(h, tone);
        }
        case 6u: {
            // Snow carved by the wind: tongues drawn out along it, steep where it comes from, cut one
            // over the other in places; soft drifts, fine ripples and frozen grains between them.
            let d = fbm2(uv, 3, 4, 530u);
            let w = uv + 0.012 * vec2f(fbm2(uv, 8, 4, 505u), fbm2(uv, 8, 4, 506u));
            var h = 0.42 * d + 0.555;
            var tone = 0.515 + 0.06 * d;
            var a = 0.30;
            for (var k = 0; k < 4; k++) {
                let n = 3 + 4 * k;
                // Carved here, laid smooth there.
                let some = smoothstep(-0.15, 0.30, pn(uv, 3 + k, 515u + u32(k)));
                let s = pn(vec2f(w.x + 0.05 * pn(uv, n, 510u + u32(k)), w.y * 3.0) + 0.21 * f32(k), n, 520u + u32(k)) + 0.22 * pn(vec2f(w.x, w.y * 3.0), n * 4, 525u) + 0.07 * pn(vec2f(w.x, w.y * 2.0), n * 11, 526u);
                // (An edge, then a long slope behind.)
                let lip = smoothstep(-0.03, 0.10, s) * (1.0 - 0.80 * smoothstep(0.08, 0.80, s)) * some;
                h += a * lip;
                tone += 0.045 * lip;
                a *= 0.64;
            }
            let ripple = pn(vec2f(w.x, w.y * 4.0), 24, 541u) * smoothstep(-0.05, 0.25, pn(uv, 5, 542u));
            let f = fbm2(vec2f(uv.x, uv.y * 2.0), 32, 4, 540u);
            let grains = pn(uv, 200, 545u);
            return vec2f((h + 0.030 * ripple + 0.045 * f + 0.003 * grains) * 0.80, tone + 0.05 * f + 0.04 * ripple + 0.05 * grains);
        }
        default: {
            // Bark: long plates up the trunk, parted by furrows that split and join at a sharp
            // angle; each plate cracked across, flaking in scales, fibres along it.
            let w = vec2f(uv.x + 0.016 * pn(uv, 5, 600u) + 0.0045 * pn(uv, 24, 601u), uv.y + 0.040 * pn(uv, 9, 602u) + 0.012 * pn(uv, 31, 603u));
            let c = long_cells(w, vec2<i32>(11, 4), 610u, 0.95);
            let d = long_cells(w + 0.37, vec2<i32>(23, 13), 612u, 0.95);
            let fibre = fbm2(vec2f(w.x * 6.0, w.y), 16, 5, 620u);
            let fine = fbm2(uv, 70, 3, 630u);
            // (Few of the furrows cross: the plates run on, one into the next.)
            let ends = smoothstep(0.02, 0.36, abs(c.to.y) - abs(c.to.x));
            let shallow = 0.62 + 0.38 * smoothstep(-0.20, 0.35, pn(uv, 7, 604u));
            let e = c.f2 - c.f1 + 0.42 * ends * (0.6 + 0.8 * c.id.z) + 0.16 * fibre + 0.05 * fine;
            let plate = mix(1.0, pow(smoothstep(-0.02, 0.50, e), 0.66), shallow);
            // Scales: they lift at one end.
            let v = 2.2 * pn(vec2f(w.x * 2.0, w.y), 8, 640u) + 0.5 * fibre + 0.4 * pn(uv, 40, 641u);
            let f = fract(v);
            let scale_ = smoothstep(0.80, 0.99, f) - f;
            let crack = smoothstep(0.12, 0.0, d.f2 - d.f1 + 0.10 * fibre) * smoothstep(0.35, 0.65, d.id.w + 0.3 * pn(uv, 6, 645u));
            let h = 0.06 + plate * (0.56 + 0.12 * scale_ + 0.10 * (c.id.x - 0.5)) - 0.12 * crack * plate + 0.22 * fibre + 0.05 * fine;
            let tone = 0.42 + 0.12 * (plate - 0.7) + 0.16 * (c.id.y - 0.5) * plate + 0.10 * (h2(vec2<i32>(i32(floor(v)), 3), 64, 646u).x - 0.5) + 0.42 * fibre + 0.26 * fine + 0.16 * fbm2(uv, 4, 4, 625u) - 0.06 * crack;
            return vec2f(h, tone);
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
    // (Its rib bends.)
    let s = (dot(to, vec2f(-d.y, d.x)) + roll * 0.55 * long * t * (1.0 - t)) / wide;
    if (abs(s) > 2.2) { return acc; }
    // Teeth along it, as fine as a texel shows them; then a stalk.
    let blade = clamp((t - 0.09) / 0.91, 0.0, 1.0);
    let half_ = max(pow(sin(3.14159 * pow(blade, 0.74)), 0.92) * (0.95 + 0.10 * fract(t * 15.0 + roll * 9.0)), 0.05 * step(t, 0.2));
    let out_ = abs(s) - half_;
    if (out_ > 0.0) {
        // Beside it: its shadow on the leaves below, soft.
        return Leaf(acc.tone * mix(0.87, 1.0, smoothstep(0.0, 1.1, out_)), acc.lean, acc.cover);
    }
    let arch = s / max(half_, 0.2);
    // Eaten through, or browned at the edge, here and there.
    let worn = pn(p, 64, 77u);
    if (worn > 0.66 && t > 0.2) { return acc; }
    // A pale rib, veins off it, the blade swelling between them.
    let rib = smoothstep(0.13, 0.03, abs(s)) * 0.20 * (1.0 - 0.6 * t);
    let q = fract(t * 7.5 - abs(s) * 1.5);
    let vein = smoothstep(0.22, 0.0, abs(q - 0.5)) * 0.10;
    let fold = sign(s) * (0.10 + 0.35 * roll) * smoothstep(0.0, 0.2, abs(s));
    let spots = 0.16 * worn - 0.22 * smoothstep(0.35, 0.60, worn) - 0.10 * smoothstep(0.75, 1.0, abs(arch));
    return Leaf(tone * (0.94 + fold + rib + vein + spots + 0.22 * (t - 0.5)), clamp(d * ((t - 0.4) * 0.9 + (q - 0.5) * 0.35) + vec2f(-d.y, d.x) * (arch * 0.45 + sign(s) * 0.18 + roll), vec2f(-0.95), vec2f(0.95)), 1.0);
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
        acc = twig(acc, p, vec2f(0.5, 0.38), vec2f(0.5) + vec2f(cos(a), sin(a)) * 0.34, 0.0045);
    }
    let span = long * 3.1;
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
        acc = twig(acc, p, root, tip, 0.0020);
        // Heads of leaves in the light, hollows between them.
        let lump = 0.5 + 0.9 * pn(mid, 5, salt + 40u);
        for (var j = 0; j < leaves; j++) {
            let g = h1(k * 97 + j, salt + 3u);
            let t = (f32(j) + 0.8 * g.x) / f32(leaves);
            let side = select(-1.0, 1.0, (j & 1) == 0);
            let ang = side * mix(1.25, 0.30, t) + (g.y - 0.5) * 1.3;
            let c = cos(ang); let s = sin(ang);
            let dir = vec2f(d.x * c - d.y * s, d.x * s + d.y * c);
            // Each held its own way: some seen flat, some nearly by the edge.
            let size = 0.70 + 0.62 * g.z;
            let held = 0.50 + 0.68 * fract(g.w * 7.3);
            acc = leaf(acc, p, mix(root, tip, t), dir, long * size * (0.92 + 0.30 * fract(g.z * 5.1)), wide * size * held * 1.20, (0.16 + 0.48 * depth + 0.28 * lump) * (0.70 + 0.60 * g.w), (g.x - 0.5) * 0.9);
        }
    }
    return acc;
}

// Needles all round a twig, two rows a side, each its own length, lean and tone: worked out from
// the few that can lie over `p` rather than drawn one by one.
fn comb(acc: Leaf, p: vec2f, a: vec2f, b: vec2f, long: f32, many: f32, tone: f32, seed: f32) -> Leaf {
    let ab = b - a;
    let len = length(ab);
    let d = ab / len;
    let to = p - a;
    let x = dot(to, d);
    if (x < -0.004 || x > len + long * 1.4) { return acc; }
    // (No twig is straight.)
    let bow = (fract(seed * 7.7) - 0.5) * 0.36;
    let s = dot(to, vec2f(-d.y, d.x)) + bow * x * (len - min(x, len)) / len;
    let r = abs(s);
    if (r > long) { return acc; }
    let side = select(0u, 1u, s > 0.0);
    // What lies under it is in its shade, most below the twig itself: no outline.
    var o = Leaf(acc.tone * mix(0.70, 1.0, smoothstep(0.0, 0.9, r / long)), acc.lean, acc.cover);
    if (r < 0.0014 && x < len) { o = Leaf(0.19, vec2f(0.0), 1.0); }
    let salt = u32(seed * 9973.0) * 2u + side;
    for (var row = 0; row < 2; row++) {
        // Those of the lower row stand out, those of the upper lie along the twig.
        let c0 = select(1.25, 0.62, row == 0);
        let i0 = i32(floor((x - r * c0) * many));
        for (var j = -1; j <= 1; j++) {
            let i = i0 + j;
            let h = h1(i + 900 + row * 7000, salt);
            let root = (f32(i) + h.x) / many;
            if (root < 0.0 || root > len) { continue; }
            let l = long * (0.55 + 0.45 * h.y) * smoothstep(-0.25, 0.30, root / len) * select(0.78, 1.0, row == 0);
            let u_ = r / l;
            if (u_ > 1.0) { continue; }
            let c = c0 * (0.72 + 0.56 * h.z);
            let off = abs(x - root - r * c - 0.30 * r * u_);
            if (off > 0.00080 * (1.0 - 0.65 * u_ * u_) * sqrt(1.0 + c * c)) { continue; }
            // Old needles by the trunk, young ones at the tip.
            let light_ = tone * (0.66 + 0.34 * u_ + 0.62 * (h.w - 0.5) + 0.24 * root / len + 0.12 * f32(row));
            o = Leaf(max(light_, 0.22), clamp(vec2f(-d.y, d.x) * sign(s) * (0.20 + 0.60 * u_) + d * (h.z - 0.3) * 0.7, vec2f(-0.95), vec2f(0.95)), 1.0);
        }
    }
    return o;
}

// A bough of spruce: v along it from the trunk. Twigs on the twigs, each its own way, thick with
// short needles; the lowest first, in the shade of the others.
fn bough(at: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    let p = at + vec2f(0.016 * sin(at.y * 5.3 + 0.4), 0.0) * smoothstep(0.0, 0.2, at.y);
    for (var pass_ = 0; pass_ < 2; pass_++) {
        for (var k = 25; k >= 0; k--) {
            let h = h1(k, 900u + u32(pass_) * 40u);
            let t = (f32(k) + 0.2 + 0.6 * h.w) / 26.0;
            let side = select(-1.0, 1.0, ((k + pass_) & 1) == 0);
            let from_ = vec2f(0.5, 0.02 + 0.88 * t);
            let len = (0.47 * pow(1.0 - t, 0.80) * (0.62 + 0.55 * h.x) + 0.035) * select(1.0, 0.72, pass_ == 1);
            let a = 0.78 + 0.55 * (h.y - 0.5);
            let to = from_ + vec2f(side * sin(a), cos(a)) * len;
            // Nothing near this twig: on to the next.
            let mid = (from_ + to) * 0.5;
            if (length(p - mid) > len * 0.95 + 0.05) { continue; }
            let deep = select(0.74, 1.0, pass_ == 1);
            for (var j = 0; j < 6; j++) {
                let g = h1(k * 7 + j, 910u + u32(pass_) * 40u);
                let q = mix(from_, to, 0.14 + 0.13 * f32(j) + 0.07 * g.z);
                let sd = select(-1.0, 1.0, (j & 1) == 0);
                let b = a + sd * (0.45 + 0.50 * g.w);
                let l = len * (0.40 - 0.045 * f32(j)) * (0.6 + 0.7 * g.x);
                acc = comb(acc, p, q, q + vec2f(side * sin(b), cos(b)) * l, 0.0128, 340.0, (0.30 + 0.17 * g.x + 0.05 * t) * deep, g.y);
            }
            acc = comb(acc, p, from_, to, 0.0150, 340.0, (0.35 + 0.15 * h.z) * deep, h.w);
        }
    }
    return comb(acc, p, vec2f(0.5, 0.0), vec2f(0.5, 0.970), 0.016, 340.0, 0.42, 0.5);
}

// Tufts of long needles at the ends of short twigs: pines.
fn tufts(p: vec2f) -> Leaf {
    var acc = Leaf(0.0, vec2f(0.0), 0.0);
    for (var k = 0; k < 100; k++) {
        let h = h1(k, 950u);
        let depth = f32(k) / 100.0;
        let a = f32(k) * 2.399963;
        let at = vec2f(0.5) + vec2f(cos(a), sin(a)) * 0.385 * sqrt(h.z);
        let b = a + (h.w - 0.5) * 2.2;
        let way = vec2f(cos(b), sin(b));
        let to = p - at;
        let r = length(to);
        let long = 0.074 * (0.78 + 0.44 * h.x);
        if (r > long * 1.6) { continue; }
        acc = twig(acc, p, at - way * long * (0.7 + 0.8 * h.w), at, 0.0019);
        if (r > long) { continue; }
        acc.tone *= mix(0.72, 1.0, r / long);
        // They fan out the way the twig goes, a few back.
        let fore = dot(to, way) / max(r, 1e-4);
        for (var row = 0; row < 2; row++) {
            let n = 34.0;
            let ang = fract(atan2(to.y, to.x) / TAU + h.y + 0.013 * f32(row)) * n;
            for (var j = -1; j <= 1; j++) {
                let i = (i32(floor(ang)) + j + 34) % 34;
                let id = h1(i + k * 50 + row * 9000, 960u);
                let l = long * (0.50 + 0.50 * id.x) * (0.68 + 0.32 * fore);
                if (r > l) { continue; }
                let u_ = r / l;
                // (Bent a little, no two alike.)
                let off = abs(ang - floor(ang) - f32(j) - id.y + (id.z - 0.5) * 1.2 * u_ * u_) * TAU / n * r;
                if (off > 0.00095 * (1.15 - u_ * u_ * 0.8)) { continue; }
                acc = Leaf(max((0.24 + 0.50 * depth) * (0.62 + 0.55 * u_) * (0.72 + 0.56 * id.w), 0.25), clamp(to / long * 0.8 + vec2f(-to.y, to.x) / long * (id.z - 0.5), vec2f(-0.9), vec2f(0.9)), 1.0);
            }
        }
    }
    return acc;
}

// A blade of grass from (x0, 0) up to `top`, bowing over by `lean`: folded along its rib.
// `arc`: 0 it leans, 1 its tip hangs level.
fn blade(acc: Leaf, p: vec2f, x0: f32, lean: f32, top: f32, wide: f32, arc: f32, tone: f32, own: f32) -> Leaf {
    if (p.y > top) { return acc; }
    let t = p.y / top;
    let c = sqrt(max(1.0 - t * t, 1e-4));
    let x = x0 + lean * mix(t * t, 1.0 - c, arc);
    let go = lean / top * mix(2.0 * t, t / c, arc);
    let w = wide * (1.0 - t * t * t) * smoothstep(-0.35, 0.25, t) + 0.0009;
    let s = (p.x - x) / (w * sqrt(1.0 + go * go));
    if (abs(s) > 1.0) {
        return Leaf(acc.tone * mix(0.80, 1.0, smoothstep(1.0, 3.2, abs(s))), acc.lean, acc.cover);
    }
    // Two halves, one in the light; veins along it; the oldest dry from the tip.
    let half_ = select(-1.0, 1.0, s > 0.25 * (own - 0.5)) * (0.07 + 0.16 * own);
    let dry = 0.34 * smoothstep(0.55, 1.0, t + 0.5 * (own - 0.6));
    return Leaf(tone * (0.16 + 1.08 * pow(t, 0.70)) * (1.0 + half_ + 0.05 * cos(s * 9.4) + dry), vec2f(clamp(s * 0.45 + sign(s) * 0.25 + (own - 0.5) * 0.5, -0.9, 0.9), 0.3), 1.0);
}

// An ear, its foot at `at`, along the unit vector `d`: grains in rows, long beards; or, `loose`, a
// plume of small grains on hairs.
fn ear(old: Leaf, p: vec2f, at: vec2f, d: vec2f, long: f32, tone: f32, own: f32, loose: bool) -> Leaf {
    let to = p - at;
    let y = dot(to, d) / long;
    let x = dot(to, vec2f(d.y, -d.x));
    if (y < -0.1 || y > 1.7 || abs(x) > 0.034) { return old; }
    var acc = old;
    if (!loose) { acc = beard(acc, x, y * long, long, tone, own); }
    let rows = select(12, 15, loose);
    let k0 = i32(floor(y * f32(rows)));
    for (var j = -3; j <= 1; j++) {
        let k = k0 + j;
        if (k < 0 || k >= rows) { continue; }
        let up = (f32(k) + 0.5) / f32(rows);
        for (var side = 0; side < 3; side++) {
            let sg = f32(side) - 1.0;
            let h = h1(k * 3 + side + i32(own * 5000.0), 831u);
            // (Plump at the middle, thinner to both ends.)
            let out_ = select(0.0030 * sin(3.14159 * (0.12 + 0.80 * up)), (0.004 + 0.016 * (1.0 - up)) * (0.5 + 0.8 * h.y), loose);
            if (loose && side == 1) { continue; }
            let c = vec2f(sg * out_, (up + 0.35 / f32(rows) * f32(side & 1) + select(0.0, 0.10 * h.z, loose)) * long);
            if (loose) {
                // The hair it hangs from.
                let f = vec2f(0.0, c.y - out_ * 0.9);
                let l = c - f;
                let q = clamp(dot(vec2f(x, y * long) - f, l) / dot(l, l), 0.0, 1.0);
                if (length(vec2f(x, y * long) - f - l * q) < 0.00055) { acc = Leaf(tone * 0.72, vec2f(0.0, 0.2), 1.0); }
            }
            var e = vec2f(x, y * long) - c;
            e = vec2f(e.x - sg * 0.30 * e.y, e.y) / select(vec2f(0.0029, 0.0068), vec2f(0.0021, 0.0052), loose);
            let r = dot(e, e);
            if (r < 1.0) { acc = Leaf(tone * (0.78 + 0.30 * h.x + 0.12 * e.y - 0.20 * r), vec2f(clamp(e.x * 0.5 + sg * 0.3, -0.9, 0.9), 0.2), 1.0); }
        }
    }
    if (abs(x) < 0.0008 && y > 0.0 && y < 0.9 && loose) { acc = Leaf(tone * 0.7, vec2f(0.0, 0.2), 1.0); }
    return acc;
}

fn beard(acc: Leaf, x: f32, y: f32, long: f32, tone: f32, own: f32) -> Leaf {
    let r = abs(x);
    if (y > long * 1.65 || r > 0.017) { return acc; }
    // Hairs from each grain, steep and nearly straight.
    let side = select(0, 1, x > 0.0);
    for (var j = 0; j < 12; j++) {
        let h = h1(j * 2 + side + i32(own * 5000.0), 833u);
        let root = (f32(j) + h.x) / 12.0 * long;
        let l = long * (0.45 + 0.30 * h.y);
        let t = (y - root) / l;
        if (t < 0.0 || t > 1.0) { continue; }
        if (abs(r - 0.002 - t * l * (0.10 + 0.14 * h.z)) < 0.00062 * (1.0 - 0.5 * t)) { return Leaf(tone * (0.80 + 0.25 * h.w), vec2f(0.0, 0.2), 1.0); }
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
        let head = h1(k, salt + 2u);
        let bears = heads > 0 && head.x < select(0.24, 0.32, heads == 2);
        let top = tall * (0.40 + 0.55 * h.y) * (1.0 - 0.35 * depth) * rim * select(1.0, 0.86, bears && heads == 1);
        let x0 = 0.5 + (h.x - 0.5) * 0.46;
        let lean = clamp(((h.x - 0.5) * 0.58 + (h.z - 0.5) * 0.42) * 0.72, select(0.03, 0.12, bears) - x0, select(0.97, 0.88, bears) - x0);
        // (What bears a head is a stalk: thin, and straighter.)
        acc = blade(acc, p, x0, lean, top, select(wide * (0.55 + 0.75 * g.y), 0.0016, bears), select(smoothstep(0.35, 0.95, g.w), 0.0, bears), (0.60 + 0.16 * depth) * (0.72 + 0.56 * g.z), g.x);
        if (bears) {
            let at = vec2f(x0 + lean, top);
            if (heads == 1) {
                acc = ear(acc, p, at, normalize(vec2f(1.7 * lean + (head.z - 0.5) * 0.5, top)), 0.085 + 0.040 * head.w, 0.80 + 0.18 * head.y, head.y, head.z > 0.55);
            } else {
                // Turned this way and that, seen aslant; five petals, veined, a cup in the middle.
                let to = p - at;
                let c = cos(head.w * TAU); let s = sin(head.w * TAU);
                let e = vec2f(c * to.x + s * to.y, (c * to.y - s * to.x) * (1.0 + 0.9 * head.y)) / (0.024 + 0.013 * head.z);
                let r = length(e);
                let q = fract(atan2(e.y, e.x) * 5.0 / TAU) - 0.5;
                let petal = (0.34 + 0.72 * pow(cos(q * 3.14159), 0.85)) * (1.0 - 0.10 * smoothstep(0.10, 0.0, abs(q)));
                if (r < petal) {
                    var tone = 0.78 + 0.22 * r - 0.34 * smoothstep(0.22, 0.46, abs(q)) * (1.0 - 0.5 * r) - 0.05 * smoothstep(0.3, 0.0, abs(fract(q * 7.0) - 0.5));
                    if (r < 0.22) { tone = 0.72 + 0.5 * pn(p, 256, 851u) - 0.3 * r; }
                    // (Its lean stays low: that is how the reader knows a petal from a leaf.)
                    acc = Leaf(tone * (0.90 + 0.12 * head.y), vec2f(clamp(to.x * 18.0, -0.7, 0.7), clamp(to.y * 18.0, -0.7, 0.04)), 1.0);
                }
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
        if (stem.cover > acc.cover || stem.tone != acc.tone) { acc = Leaf(0.10 + 0.50 * p.y + 0.10 * g.z, vec2f(0.0), 1.0); }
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
        case 12u: { return clump(p, 125, 0.96, 0.0064, 1, 800u); }
        case 13u: { return crown(p); }
        case 14u: { return tufts(p); }
        case 16u: { return sward(p); }
        case 17u: { return frond(p); }
        case 18u: { return herbs(p); }
        default: { return clump(p, 100, 0.90, 0.0060, 2, 850u); }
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
    // (One loop for all there is to look up: called from one place, it takes the driver three times
    // less to compile.)
    var stands = array<f32, 8>(30.0, 56.0, 95.0, 14.0, 36.0, 76.0, 40.0, 0.0);
    var c = vec2f(0.0);
    var g = vec2f(0.0);
    var shut = 0.0;
    // (Layer 7 is bark, which has shades of its own.)
    for (var k = 0; k < select(13, 5, layer == 7u); k++) {
        var to = vec2f(0.0);
        let r = 2.5 + 2.6 * f32(k - 5);
        if (k > 4) {
            let a = f32(k - 5) * 2.399963;
            to = vec2f(cos(a), sin(a)) * r;
        } else if (k > 0) { to = select(vec2f(0.0, 1.0), vec2f(1.0, 0.0), k < 3) * select(-1.0, 1.0, (k & 1) == 1); }
        let m = matter(layer, uv + to * e);
        if (k == 0) { c = m; } else if (k < 5) { g += to * m.x; } else {
            // Little light finds its way down the hollows: what stands around, and how steeply.
            let t = max(m.x - c.x, 0.0) * stands[layer] / r;
            shut += t / sqrt(1.0 + t * t);
        }
    }
    // (Per 1/64 of the tile: the reader sets how steep that is.)
    g *= SIDE * 0.5 / 64.0;
    let tone = c.y * (1.0 - 0.95 * shut / 8.0);
    textureStore(out, id.xy, i32(layer), vec4f(clamp(tone, 0.0, 1.0), clamp(c.x, 0.0, 1.0), clamp(g * 0.5 + 0.5, vec2f(0.0), vec2f(1.0))));
}
