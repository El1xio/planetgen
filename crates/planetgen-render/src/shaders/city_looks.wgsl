// Three matters of the great cities, drawn once when they are first needed (city_looks.rs): bronze trim,
// machinery, the hulls of small craft, each a tile that repeats without a seam. (The others are cast in
// Blender, tools/ville/matieres.) `draw` builds the relief in
// metres and what it is made of; city_looks_finish.wgsl weathers it and derives the rest.
// u runs right, v runs up a wall; lengths are in metres.

@group(0) @binding(0) var relief: texture_storage_2d<r32float, write>;
@group(0) @binding(1) var stuff: texture_storage_2d<rgba16float, write>;   // tone, roughness, metal, glass
@group(0) @binding(2) var marks: texture_storage_2d<rgba16float, write>;   // id, dirt
@group(0) @binding(3) var<uniform> which: vec4u;                           // layer

const SIDE: f32 = 1024.0;
const TAU: f32 = 6.2831853;

// Side of the tile being drawn, and of a texel, in metres.
var<private> T: f32;
var<private> px: f32;

struct S { h: f32, tone: f32, rough: f32, metal: f32, glass: f32, id: f32, dirt: f32 }

// ---------------------------------------------------------------- chance

fn mixed(a: vec4u) -> vec4u {
    var v = a * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return v;
}
fn rnd(a: u32, b: u32) -> vec4f { return vec4f(mixed(vec4u(a, b, a ^ 77u, 13u)) >> vec4u(8u)) / 16777216.0; }
fn rnd3(a: u32, i: i32, j: i32) -> vec4f { return vec4f(mixed(vec4u(a, u32(i), u32(j), 29u)) >> vec4u(8u)) / 16777216.0; }
fn sub(id: u32, k: u32) -> u32 { return mixed(vec4u(id, k, 5u, 7u)).x; }

// Noise over n.x by n.y cells of the tile, about -1 to 1.
fn corner(i: vec2<i32>, n: vec2<i32>, salt: u32) -> vec2f {
    let q = ((i % n) + n) % n;
    return (rnd3(salt, q.x, q.y).xy - 0.5) * 2.0;
}
fn vn(p: vec2f, n: vec2<i32>, salt: u32) -> f32 {
    let q = p / T * vec2f(n);
    let i = vec2<i32>(floor(q));
    let f = fract(q);
    let w = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    let a = dot(corner(i, n, salt), f);
    let b = dot(corner(i + vec2<i32>(1, 0), n, salt), f - vec2f(1.0, 0.0));
    let c = dot(corner(i + vec2<i32>(0, 1), n, salt), f - vec2f(0.0, 1.0));
    let d = dot(corner(i + vec2<i32>(1, 1), n, salt), f - vec2f(1.0, 1.0));
    return 1.5 * mix(mix(a, b, w.x), mix(c, d, w.x), w.y);
}
fn fbm(p: vec2f, n0: vec2<i32>, octaves: i32, salt: u32) -> f32 {
    var s = 0.0; var a = 0.5; var n = n0;
    for (var i = 0; i < octaves; i++) { s += a * vn(p, n, salt + u32(i)); a *= 0.5; n *= 2; }
    return s;
}

// ---------------------------------------------------------------- shapes

// 1 inside, 0 outside, over a slope w wide.
fn ramp(d: f32, w: f32) -> f32 { return clamp(0.5 - d / max(w, 1.3 * px), 0.0, 1.0); }
fn seam(d: f32, w: f32) -> f32 { return ramp(abs(d) - 0.5 * w, 1.3 * px) * min(1.0, w / px); }
fn bx(q: vec2f, lo: vec2f, hi: vec2f) -> f32 { let d = max(lo - q, q - hi); return max(d.x, d.y); }
fn rbx(q: vec2f, lo: vec2f, hi: vec2f, r: f32) -> f32 {
    let half_ = 0.5 * (hi - lo);
    let k = min(r, min(half_.x, half_.y));
    let d = abs(q - lo - half_) - half_ + k;
    return length(max(d, vec2f(0.0))) + min(max(d.x, d.y), 0.0) - k;
}
fn wrap(d: f32) -> f32 { return d - T * round(d / T); }
fn wrap2(d: vec2f) -> vec2f { return d - T * round(d / T); }

// A length cut in unequal parts, on a grid g: the part x is in.
struct Span { lo: f32, hi: f32, x: f32, id: u32 }
fn cut(x: f32, long: f32, lo0: f32, hi0: f32, g: f32, least: f32, stop: f32, seed: u32) -> Span {
    var lo = lo0; var hi = hi0; var id = seed;
    for (var k = 0u; k < 7u; k++) {
        let w = hi - lo;
        if (w < 2.0 * least - 0.001) { break; }
        let r = rnd(id, 3u);
        if (w < long && r.y < stop) { break; }
        let c = clamp(lo + round(mix(0.28, 0.72, r.x) * w / g) * g, lo + least, hi - least);
        if (x < c) { hi = c; id = sub(id, 1u); } else { lo = c; id = sub(id, 2u); }
    }
    return Span(lo, hi, x, id);
}
// The same around the tile: starts anywhere, closes on itself.
fn around(x: f32, g: f32, least: f32, long: f32, stop: f32, seed: u32) -> Span {
    let shift = floor(rnd(seed, 9u).z * T / g) * g;
    let q = (x - shift) - T * floor((x - shift) / T);
    return cut(q, long, 0.0, T, g, least, stop, seed);
}

// A surface cut in unequal rectangles. q: the place in the frame of lo and hi.
struct Rect { lo: vec2f, hi: vec2f, q: vec2f, id: u32 }
fn split(q: vec2f, lo0: vec2f, hi0: vec2f, g: f32, least: f32, long: f32, stop: f32, seed: u32) -> Rect {
    var lo = lo0; var hi = hi0; var id = seed;
    for (var k = 0u; k < 9u; k++) {
        let w = hi - lo;
        let r = rnd(id, 5u);
        let across = w.x * mix(0.6, 1.5, r.z) > w.y;
        let l = select(w.y, w.x, across);
        if (l < 2.0 * least - 0.001) { break; }
        if (max(w.x, w.y) < long && r.y < stop) { break; }
        let from_ = select(lo.y, lo.x, across);
        let c = clamp(from_ + round(mix(0.28, 0.72, r.x) * l / g) * g, from_ + least, from_ + l - least);
        if (across) { if (q.x < c) { hi.x = c; id = sub(id, 1u); } else { lo.x = c; id = sub(id, 2u); } }
        else { if (q.y < c) { hi.y = c; id = sub(id, 3u); } else { lo.y = c; id = sub(id, 4u); } }
    }
    return Rect(lo, hi, q, id);
}
// The whole tile so: courses of unequal height, each begun at a place of its own.
fn plating(p: vec2f, courses: Span, g: f32, least: f32, long: f32, stop: f32, seed: u32) -> Rect {
    let id = sub(courses.id, seed);
    let shift = floor(rnd(id, 9u).z * T / g) * g;
    let x = (p.x - shift) - T * floor((p.x - shift) / T);
    return split(vec2f(x, courses.x), vec2f(0.0, courses.lo), vec2f(T, courses.hi), g, least, long, stop, id);
}

// Plates of a second layer, in courses that run the other way, so that no line crosses the whole tile.
fn across(p: vec2f, courses: Span, g: f32, least: f32, long: f32, stop: f32, seed: u32) -> Rect {
    let r = plating(p.yx, courses, g, least, long, stop, seed);
    return Rect(r.lo.yx, r.hi.yx, r.q.yx, r.id);
}

// ---------------------------------------------------------------- parts

fn over(s: S, c: f32, h: f32, tone: f32, rough: f32, metal: f32) -> S {
    var o = s;
    o.h = mix(s.h, h, c); o.tone = mix(s.tone, tone, c); o.rough = mix(s.rough, rough, c); o.metal = mix(s.metal, metal, c);
    o.glass = s.glass * (1.0 - c); o.dirt = s.dirt * (1.0 - c);
    return o;
}
fn pane(s: S, d: f32, h: f32, id: f32) -> S {
    let c = ramp(d, 0.0);
    var o = over(s, c, h, 0.42, 0.10, 0.0);
    o.glass = max(o.glass, c); o.id = id;
    return o;
}
// Heads of bolts just inside the edge of a plate, `every` apart.
fn bolts(s: S, q: vec2f, lo: vec2f, hi: vec2f, inset: f32, every: f32, r: f32) -> S {
    let a = lo + inset; let b = hi - inset;
    let w = b - a;
    if (min(w.x, w.y) < 0.1) { return s; }
    let n = max(round(w / every), vec2f(1.0));
    let g = a + round(clamp((q - a) / w, vec2f(0.0), vec2f(1.0)) * n) * w / n;
    let e = vec2f(select(b.x, a.x, q.x < 0.5 * (a.x + b.x)), select(b.y, a.y, q.y < 0.5 * (a.y + b.y)));
    let d = min(length(q - vec2f(g.x, e.y)), length(q - vec2f(e.x, g.y))) - r;
    var o = s;
    let c = ramp(d, 0.0);
    o.h += 0.5 * r * c; o.tone += 0.05 * c;
    return o;
}
// A pipe at the distance d from its axis, held by collars along it.
fn pipe(s: S, d: f32, r: f32, up: f32, along: f32, every: f32, tone: f32, metal: f32) -> S {
    let t = (along / every - floor(along / every)) * every;
    let collar = ramp(abs(t - 0.5 * every) - 0.22 * r - 0.03, 0.0);
    let big = r * (1.0 + 0.22 * collar);
    let c = ramp(abs(d) - big, 0.0);
    if (c <= 0.0) { return s; }
    let h = s.h + up + sqrt(max(big * big - d * d, 0.0));
    return over(s, c, max(h, s.h), tone + 0.10 * collar, 0.42 - 0.08 * collar, metal);
}
// The same laid over everything, at a height of its own: `up` is that of its back.
fn main_pipe(s: S, d: f32, r: f32, up: f32, along: f32, every: f32, tone: f32, metal: f32) -> S {
    let t = (along / every - floor(along / every)) * every;
    let collar = ramp(abs(t - 0.5 * every) - 0.20 * r - 0.03, 0.0);
    let big = r * (1.0 + 0.20 * collar);
    let h = up + sqrt(max(big * big - d * d, 0.0));
    let c = ramp(abs(d) - big, 0.0) * step(s.h, h);
    return over(s, c, h, tone + 0.08 * collar, 0.42 - 0.08 * collar, metal);
}
// Slats: x is the place across them, from 0; z the height they add, y the shade between.
fn slats(x: f32, pitch: f32) -> vec2f {
    let f = x / pitch - floor(x / pitch);
    return vec2f(smoothstep(0.0, 0.62, f) * smoothstep(1.0, 0.86, f), smoothstep(0.30, 0.02, f) + smoothstep(0.88, 1.0, f));
}
fn grille(s: S, q: vec2f, lo: vec2f, hi: vec2f, pitch: f32, deep: f32, upright: bool) -> S {
    let d = bx(q, lo, hi);
    let c = ramp(d, 0.0);
    if (c <= 0.0) { return s; }
    let n = max(round((select(hi.y - lo.y, hi.x - lo.x, upright)) / pitch), 1.0);
    let w = select(hi.y - lo.y, hi.x - lo.x, upright) / n;
    let v = slats(select(q.y - lo.y, q.x - lo.x, upright), w);
    var o = over(s, c, s.h - deep + 0.75 * deep * v.x, 0.34 + 0.10 * v.x, 0.5, 0.75);
    o.dirt = max(o.dirt, 0.6 * v.y * c);
    return o;
}
// A fan behind a ring.
fn fan(s: S, to: vec2f, r: f32, turn: f32) -> S {
    let l = length(to);
    let c = ramp(l - r, 0.0);
    if (c <= 0.0) { return s; }
    let a = atan2(to.y, to.x) + turn;
    let k = fract(a / TAU * 7.0 + 0.35 * l / r);
    let blade = smoothstep(0.0, 0.08, k) * smoothstep(0.80, 0.70, k);
    var o = over(s, c, s.h - 0.32 * r + 0.24 * r * blade * k, 0.30 + 0.16 * blade, 0.45, 0.8);
    o.dirt = (1.0 - blade) * 0.8 * c;
    let hub = ramp(l - 0.22 * r, 0.05 * r);
    o = over(o, hub, s.h - 0.02, 0.46, 0.4, 0.8);
    let ring = ramp(abs(l - r) - 0.07 * r - 0.01, 0.04 * r);
    o = over(o, ring, s.h + 0.10 * r, 0.52, 0.42, 0.7);
    let bars = min(abs(to.x), abs(to.y));
    return over(o, ramp(bars - 0.03 * r, 0.0) * c * (1.0 - hub), s.h + 0.01, 0.42, 0.45, 0.8);
}
fn chance(id: u32) -> f32 { return rnd(id, 21u).w; }

// 37: drawn bronze, nearly plain: long soft streaks up it, a thin joint every few metres where the
// patina gathers, here and there a fine groove along.
fn trim(p: vec2f) -> S {
    let long_ = fbm(p, vec2<i32>(34, 1), 4, 900u);
    let fine_ = fbm(p, vec2<i32>(150, 2), 2, 903u);
    let cloud = fbm(p, vec2<i32>(3, 2), 5, 905u);
    let y = around(p.y, 0.5, 2.0, 4.1, 0.6, 902u);
    let own = rnd(y.id, 2u);
    let g = min(y.x - y.lo, y.hi - y.x);
    // (Each length drawn apart from the next.)
    let streak = long_ * (0.7 + 0.6 * own.y) + 0.35 * fine_;
    var s = S(0.0, 0.50 + 0.055 * streak + 0.050 * cloud + 0.020 * (own.x - 0.5), 0.35 + 0.13 * streak + 0.07 * cloud, 0.92, 0.0, own.w, 0.0);
    s.h = 0.0010 * long_;
    let c = around(p.x, 0.5, 1.0, 2.6, 0.5, 901u);
    let j = seam(g, 0.012);
    s.h -= max(0.006 * seam(min(c.x - c.lo, c.hi - c.x), 0.012), 0.008 * j);
    // Patina: in the joint, and a hand's breadth about it, more below than above.
    let stain = smoothstep(0.30, 0.0, g) * (0.5 + 0.9 * cloud + 0.5 * long_);
    s.dirt = clamp(max(0.75 * j, 0.30 * stain), 0.0, 1.0);
    return s;
}

// Glyphs for the signs and the stencils: a few strokes in a square, -1 to 1. Distance to them.
fn glyph(q: vec2f, id: u32) -> f32 {
    let r = rnd(id, 50u); let t = rnd(id, 51u);
    var d = 9.0;
    if (r.x < 0.7) { d = min(d, bx(q, vec2f(-0.8, -0.9), vec2f(-0.5, 0.9))); }
    if (r.y < 0.6) { d = min(d, bx(q, vec2f(0.5, select(-0.9, 0.0, r.w < 0.4)), vec2f(0.8, select(0.9, 0.1, r.w > 0.8)))); }
    if (r.z < 0.75) { d = min(d, bx(q, vec2f(-0.8, 0.6), vec2f(0.8, 0.9))); }
    if (t.x < 0.5) { d = min(d, bx(q, vec2f(-0.8, -0.9), vec2f(0.8, -0.6))); }
    if (t.y < 0.45) { d = min(d, bx(q, vec2f(-0.8, -0.15), vec2f(0.6, 0.15))); }
    if (t.z < 0.4) { d = min(d, max(abs(q.x * 0.75 + q.y * 0.66) - 0.15, max(abs(q.x), abs(q.y)) - 0.9)); }
    if (d > 8.0) { d = abs(max(abs(q.x), abs(q.y)) - 0.7) - 0.15; }
    return d;
}

// 38: greeble: every plate a different piece of plant.
fn part(s0: S, q: vec2f, lo: vec2f, hi: vec2f, id: u32) -> S {
    var s = s0;
    let a = rnd(id, 1u); let b = rnd(id, 2u);
    let size = hi - lo;
    let mid = 0.5 * (lo + hi);
    let small = min(size.x, size.y);
    let long = max(size.x, size.y);
    let along = size.x > size.y;
    let u = select(q.y - lo.y, q.x - lo.x, along);
    let v = select(q.x - lo.x, q.y - lo.y, along);
    let d = bx(q, lo, hi);
    let kind = b.x;
    if (kind < 0.20) {
        s = over(s, ramp(d + 0.07, 0.04), s.h + 0.10, s.tone + 0.03, 0.5, 0.6);
        s = grille(s, q, lo + 0.15, hi - 0.15, 0.12 + 0.05 * b.y, 0.14, b.z < 0.5);
    } else if (kind < 0.32 && small > 0.7) {
        s = over(s, ramp(d + 0.06, 0.04), s.h + 0.08, s.tone, 0.5, 0.6);
        let n = max(floor(long / small + 0.2), 1.0);
        let w = long / n;
        let i = clamp(floor(u / w), 0.0, n - 1.0);
        s = fan(s, vec2f(u - (i + 0.5) * w, v - 0.5 * small), 0.40 * min(w, small), 6.0 * a.x + i);
        s = bolts(s, q, lo + 0.05, hi - 0.05, 0.08, 9.0, 0.025);
    } else if (kind < 0.52 && small > 0.45) {
        // A box, stepped, its lid bolted down.
        let out_ = 0.12 + 0.45 * b.y;
        s = over(s, ramp(d + 0.06, 0.025), s.h + out_, s.tone + 0.06 * (b.w - 0.3), 0.52, 0.5);
        s = bolts(s, q, lo + 0.08, hi - 0.08, 0.07, 0.35, 0.02);
        s = over(s, ramp(rbx(q, lo + 0.08 + 0.18 * size, hi - 0.08 - 0.18 * size, 0.05), 0.04), s.h + select(-0.05, 0.12, b.z < 0.5), s.tone - 0.04, 0.5, 0.6);
        if (b.w < 0.35) {
            // Tell-tales.
            let to = q - vec2f(lo.x + 0.08 + 0.25 * size.x, mid.y);
            let i = clamp(round(to.x / 0.13), 0.0, 3.0);
            s = pane(s, max(abs(to.x - i * 0.13) - 0.035, abs(to.y) - 0.035), s.h + 0.01, rnd3(id, i32(i), 7).x);
        }
    } else if (kind < 0.78) {
        // Pipes side by side.
        s.h -= 0.10 * ramp(d + 0.05, 0.03); s.tone -= 0.06; s.dirt = 0.35;
        let m = cut(v, small * 0.99, 0.0, small, 0.125, 0.125, 0.25, sub(id, 8u));
        let t = rnd(m.id, 3u);
        if (t.x < 0.92) { s = pipe(s, v - 0.5 * (m.lo + m.hi), 0.46 * min(m.hi - m.lo, 0.5), 0.04 * t.w, u + 2.0 * t.y, 0.9 + 0.8 * t.w, 0.40 + 0.22 * t.z, 0.65); }
    } else if (kind < 0.88 && small > 0.6) {
        // A tank lying down, hooped.
        let r = 0.40 * small;
        let e = v - 0.5 * small;
        let end = max(max(r + 0.05 - u, u - long + r + 0.05), 0.0);
        let l = length(vec2f(e, end));
        let c = ramp(l - r, 0.0);
        let hoop = ramp(abs(fract(u / 0.6) - 0.5) * 0.6 - 0.03, 0.0);
        s = over(s, c, s.h + sqrt(max(r * r - l * l, 0.0)) + 0.02 * hoop, s.tone + 0.05 + 0.04 * hoop, 0.42, 0.5);
    } else {
        let e = rbx(q, lo + 0.10, hi - 0.10, 0.06);
        s.h -= 0.03 * seam(e, 0.03); s.dirt = 0.6 * seam(e, 0.03);
        s = bolts(s, q, lo, hi, 0.06, 0.4, 0.018);
        if (small > 0.6 && b.y < 0.5) {
            // A stencil.
            let i = floor((q.x - lo.x - 0.18) / 0.17);
            let g = glyph((q - vec2f(lo.x + 0.18 + (i + 0.5) * 0.17, mid.y)) / 0.07, sub(id, u32(i32(i) + 9)));
            if (i >= 0.0 && i < 5.0 && (i + 1.0) * 0.17 + 0.18 < size.x - 0.1) { s.tone = mix(s.tone, 0.70, 0.5 * ramp(g * 0.07, 0.0)); }
        }
    }
    return s;
}
fn machine(p: vec2f) -> S {
    let grain = 0.06 * fbm(p, vec2<i32>(10, 10), 5, 1000u);
    let c = around(p.y, 0.25, 1.0, 3.5, 0.40, 1001u);
    var r = plating(p, c, 0.25, 0.5, 3.6, 0.38, 5u);
    let second = across(p, around(p.x, 0.25, 0.75, 3.0, 0.4, 1002u), 0.25, 0.75, 4.0, 0.35, 6u);
    let on = chance(second.id) < 0.34;
    if (on) { r = second; }
    let a = rnd(r.id, 1u);
    var s = S(0.22 * (a.x - 0.5) + select(0.0, 0.12, on), 0.47 + 0.14 * (a.y - 0.5) + grain, 0.55 + 0.1 * a.z, 0.55, 0.0, a.w, 0.0);
    let d = bx(r.q, r.lo, r.hi);
    s = part(s, r.q, r.lo, r.hi, sub(r.id, 3u));
    let j = seam(d, 0.05);
    s.h -= 0.08 * j; s.dirt = max(s.dirt, 0.8 * j);
    // Conduits that cross the whole of it.
    s = main_pipe(s, wrap(p.y - 4.1 - 0.5 * smoothstep(3.0, 3.6, p.x) * smoothstep(11.6, 11.0, p.x)), 0.12, 0.34, p.x, 1.6, 0.44, 0.7);
    s = main_pipe(s, wrap(p.y - 4.42 - 0.5 * smoothstep(3.3, 3.9, p.x) * smoothstep(11.3, 10.7, p.x)), 0.07, 0.34, p.x + 0.3, 1.6, 0.56, 0.5);
    s = main_pipe(s, wrap(p.x - 13.2), 0.16, 0.36, p.y, 2.0, 0.42, 0.7);
    return s;
}

// 40: painted plating of small craft: rounded panels, a stripe, chips down to the metal.
fn hull(p: vec2f) -> S {
    let c = around(p.y, 0.25, 1.0, 2.6, 0.5, 1203u);
    var r = plating(p, c, 0.25, 1.0, 4.5, 0.45, 6u);
    let second = across(p, around(p.x, 0.25, 0.75, 2.5, 0.4, 1204u), 0.25, 0.5, 2.5, 0.45, 7u);
    let on = chance(second.id) < 0.30;
    if (on) { r = second; }
    let a = rnd(r.id, 1u); let b = rnd(r.id, 2u);
    let q = r.q;
    let size = r.hi - r.lo;
    let small = min(size.x, size.y);
    // One corner of a plate is cut off now and then.
    let k = q - r.lo;
    var d = rbx(q, r.lo, r.hi, 0.025);
    if (b.w < 0.35 && small > 0.7) { d = max(d, (0.28 - k.x - k.y) * 0.707); }
    let cloud = fbm(p, vec2<i32>(4, 4), 6, 1200u);
    let brush = fbm(p, vec2<i32>(6, 80), 4, 1210u);
    var s = S(0.006 * (a.x - 0.5), 0.54 + 0.05 * (a.y - 0.5) + 0.10 * cloud + 0.03 * brush, 0.36 + 0.08 * a.z + 0.14 * cloud, 0.10, 0.0, a.w, 0.0);
    if (on && b.x < 0.5) { s.tone -= 0.13; s.rough += 0.12; }
    else if (b.x > 0.90) { s.tone += 0.12; }
    // Stripes run on over the joints.
    let y = wrap(p.y - 2.9);
    let line = max(ramp(abs(y) - 0.20, 0.0), ramp(abs(y - 0.30) - 0.03, 0.0));
    s.tone = mix(s.tone, 0.24 + 0.08 * cloud, 0.85 * line);
    let j = max(seam(d, 0.014), 1.0 - ramp(d, 0.0));
    s.h -= 0.010 * j; s.dirt = 0.9 * j;
    if (b.y < 0.35) { s = bolts(s, q, r.lo, r.hi, 0.04, 0.14, 0.007); }
    if (b.z < 0.12 && small > 0.7 && small < 1.3) {
        s = over(s, ramp(rbx(q, r.lo + 0.13, r.hi - 0.13, 0.05), 0.015), s.h - 0.02, s.tone, 0.4, 0.4);
        s = grille(s, q, r.lo + 0.16, r.hi - 0.16, 0.06, 0.05, size.x > size.y);
    } else if (b.z < 0.24 && small > 0.7) {
        // A lid, its latches.
        let e = rbx(q, r.lo + 0.14, r.hi - 0.14, 0.06);
        s.h -= 0.008 * seam(e, 0.012); s.dirt = max(s.dirt, 0.8 * seam(e, 0.012));
        let to = abs(q - 0.5 * (r.lo + r.hi)) - vec2f(0.25 * size.x, 0.5 * size.y - 0.19);
        s = over(s, ramp(max(abs(to.x) - 0.045, abs(to.y) - 0.018), 0.0), s.h + 0.008, 0.45, 0.35, 0.8);
    } else if (b.z < 0.36 && small > 0.4) {
        let to = q - vec2f(r.lo.x + 0.16, r.hi.y - 0.16);
        s = over(s, ramp(length(to) - 0.05, 0.01), s.h + 0.006, 0.44, 0.35, 0.8);
        s.h -= 0.008 * ramp(abs(length(to) - 0.055) - 0.005, 0.0);
    } else if (b.z < 0.46 && size.x > 1.3) {
        // Stencilled words.
        let i = floor((q.x - r.lo.x - 0.12) / 0.085);
        let g = glyph((q - vec2f(r.lo.x + 0.12 + (i + 0.5) * 0.085, r.lo.y + 0.16)) / 0.034, sub(r.id, u32(i32(i) + 9)));
        if (i >= 0.0 && i < 7.0) { s.tone = mix(s.tone, 0.24, 0.8 * ramp(g * 0.034, 0.0)); }
    }
    return s;
}

@compute @workgroup_size(8, 8, 1)
fn draw(@builtin(global_invocation_id) id: vec3u) {
    T = select(8.0, 16.0, which.x == 8u);
    px = T / SIDE;
    let p = (vec2f(id.xy) + 0.5) * px;
    var s: S;
    switch which.x {
        case 7u: { s = trim(p); }
        case 8u: { s = machine(p); }
        default: { s = hull(p); }
    }
    textureStore(relief, id.xy, vec4f(s.h, 0.0, 0.0, 0.0));
    textureStore(stuff, id.xy, vec4f(s.tone, s.rough, s.metal, s.glass));
    textureStore(marks, id.xy, vec4f(s.id, s.dirt, 0.0, 0.0));
}
