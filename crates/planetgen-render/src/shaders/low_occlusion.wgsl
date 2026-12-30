// (Worked out on half the picture, and brought back to its size by the distances: `four_of` in
// low_city.wgsl.)
// Light that does not reach the hollows of a city, and the light its walls send one another, out of
// the depth of the picture (finish_city.rs). Each pixel looks along a few lines round it, from the
// next pixel to a hundred metres off, and marks which parts of its sky are taken (horizons with a
// bitmask of visibility, after Therrien et al. 2023): what is thin hides little, and nothing wears
// a halo.

struct City {
    lens: vec4f,    // tangents of the view's half-angles; distance of the near plane, metres; number of the frame
    size: vec4f,    // of the picture, pixels, and their inverse
    up: vec4f,      // the vertical, in the axes of the view (right, up, ahead); height of the eye above the deck, metres
    sun: vec4f,     // the sun there; cosine of its angle to the vertical
    look: vec4f,    // where the pixels are looked through; how much of a city it is; what to show (tests)
}
@group(0) @binding(0) var<uniform> C: City;
@group(0) @binding(1) var depth_tex: texture_depth_2d;
@group(0) @binding(2) var deep: texture_2d<f32>;     // distance ahead, metres, smaller and smaller
@group(0) @binding(3) var source: texture_2d<f32>;
@group(0) @binding(4) var facing: texture_2d<f32>;
@group(0) @binding(5) var out_deep: texture_storage_2d<r32float, write>;
@group(0) @binding(6) var out_a: texture_storage_2d<rgba16float, write>;
@group(0) @binding(7) var out_b: texture_storage_2d<rgba16float, write>;

const PI: f32 = 3.14159265;
const SKY: f32 = 1e9;
// How far light is kept out from, metres.
const WIDE: f32 = 140.0;
const LINES: i32 = 1;
const STEPS: i32 = 11;

// ---------------------------------------------------------------- the distances, once and shrunk

@compute @workgroup_size(8, 8)
fn deepen(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= vec2u(C.size.xy))) { return; }
    let d = textureLoad(depth_tex, id.xy, 0);
    textureStore(out_deep, id.xy, vec4f(select(SKY, C.lens.z / max(d, 1e-12), d > 0.0)));
}

// (One of the four, not their mean: that would be the distance of nothing.)
@compute @workgroup_size(8, 8)
fn shrink(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_deep))) { return; }
    let hi = textureDimensions(source) - 1u;
    let which = vec2u(id.x + id.y, id.y) & vec2u(1u);
    textureStore(out_deep, id.xy, textureLoad(source, min(id.xy * 2u + which, hi), 0));
}

// The colours of the picture, a quarter of its size: what the walls send back.
@compute @workgroup_size(8, 8)
fn colours(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_a))) { return; }
    let hi = textureDimensions(source) - 1u;
    var sum = vec3f(0.0);
    for (var y = 0u; y < 4u; y++) { for (var x = 0u; x < 4u; x++) {
        let c = textureLoad(source, min(id.xy * 4u + vec2u(x, y), hi), 0);
        // (A spark is not a lamp.)
        sum += select(vec3f(0.0), min(c.rgb, vec3f(60.0)), c.a != 0.0);
    } }
    textureStore(out_a, id.xy, vec4f(sum / 16.0, 1.0));
}

// Smaller and smaller: a thin tube of light is not hit by one pixel and missed by the next.
@compute @workgroup_size(8, 8)
fn melt(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_a))) { return; }
    let hi = textureDimensions(source) - 1u;
    var sum = vec3f(0.0);
    for (var k = 0u; k < 4u; k++) { sum += textureLoad(source, min(id.xy * 2u + vec2u(k & 1u, k >> 1u), hi), 0).rgb; }
    textureStore(out_a, id.xy, vec4f(sum * 0.25, 1.0));
}

// ---------------------------------------------------------------- places and facings

// Place of the point of the picture `px` (pixels) at distance ahead z: right, up, ahead, metres.
fn place(px: vec2f, z: f32) -> vec3f {
    let ndc = vec2f(px.x - C.look.x, px.y - C.look.y) * C.size.zw * 2.0 - 1.0;
    return vec3f(ndc.x * C.lens.x, -ndc.y * C.lens.y, 1.0) * z;
}

fn deep_at(p: vec2i, k: i32) -> f32 {
    let hi = vec2i(textureDimensions(deep, k)) - 1;
    return textureLoad(deep, clamp(p, vec2i(0), hi), k).r;
}

// Of the four pixels of the whole picture that one of its half stands for, the one its distance is from (`shrink`);
// and the middle of that one, in pixels of the half. (Taken for the middle of the four, a flat floor is all bumps.)
fn whole(p: vec2i) -> vec2i { return min(p * 2 + (vec2i(p.x + p.y, p.y) & vec2i(1)), vec2i(textureDimensions(depth_tex)) - 1); }
fn middle(p: vec2i) -> vec2f { return (vec2f(whole(p)) + 0.5) * 0.5; }

// 1/z, out of the whole picture.
fn near_at(q: vec2i) -> f32 {
    return textureLoad(depth_tex, clamp(q, vec2i(0), vec2i(textureDimensions(depth_tex)) - 1), 0) / C.lens.z;
}

// The slope of 1/z along one way, from the side that goes on the straightest (on a plane it is even).
fn slope(q: vec2i, way: vec2i, w0: f32) -> f32 {
    let a1 = near_at(q - way);
    let a2 = near_at(q - way * 2);
    let b1 = near_at(q + way);
    let b2 = near_at(q + way * 2);
    let ea = abs(2.0 * a1 - a2 - w0);
    let eb = abs(2.0 * b1 - b2 - w0);
    return select(b1 - w0, w0 - a1, ea < eb);
}

fn facing_at(p: vec2i) -> vec3f {
    let q = whole(p);
    let w0 = near_at(q);
    let g = vec2f(slope(q, vec2i(1, 0), w0), slope(q, vec2i(0, 1), w0));
    // The plane 1/z = a x + b y + c, in the tangents of the view. (Two pixels to one of the half.)
    let at = place(middle(p), 1.0);
    let a = g.x * C.size.x / C.lens.x;
    let b = -g.y * C.size.y / C.lens.y;
    let c = w0 - a * at.x - b * at.y;
    let n = -vec3f(a, b, c) / max(length(vec3f(a, b, c)), 1e-20);
    return n * sign(-dot(n, at) + 1e-9);
}

// ---------------------------------------------------------------- what is hidden

fn part(lo: f32, hi: f32) -> u32 {
    let a = u32(clamp(lo, 0.0, 1.0) * 32.0);
    let n = u32(round(clamp(hi - lo, 0.0, 1.0) * 32.0));
    if (n == 0u) { return 0u; }
    return select((1u << n) - 1u, 0xffffffffu, n >= 32u) << min(a, 31u);
}

// Angle of (x across, y towards the eye), quickly: the third decimal does not matter here.
fn angle(x: f32, y: f32) -> f32 {
    let c = clamp(y / max(length(vec2f(x, y)), 1e-9), -1.0, 1.0);
    let a = abs(c);
    let r = (1.5707288 + a * (-0.2121144 + a * 0.0742610)) * sqrt(1.0 - a);
    return select(PI - r, r, c >= 0.0) * select(-1.0, 1.0, x >= 0.0);
}

// The colours round `p`, over `wide` of their pixels.
fn colour_at(p: vec2i, wide: f32) -> vec3f {
    let m = clamp(i32(round(log2(max(wide, 1.0)))), 0, i32(textureNumLevels(source)) - 1);
    return textureLoad(source, clamp(p >> vec2u(u32(m)), vec2i(0), vec2i(textureDimensions(source, m)) - 1), m).rgb;
}

@compute @workgroup_size(8, 8)
fn hide(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= vec2u(C.size.xy))) { return; }
    let p = vec2i(id.xy);
    let z = deep_at(p, 0);
    if (z >= SKY) {
        textureStore(out_a, p, vec4f(0.0, 0.0, 0.0, 1.0));
        textureStore(out_b, p, vec4f(0.0, 0.0, 0.0, 1.0));
        return;
    }
    let n = facing_at(p);
    let at = place(middle(p), z);
    let v = -normalize(at);
    // (Off the surface by a hair, or it would hide itself.)
    let P = at + n * z * 0.0006 + v * z * 0.0004;
    let per_m = C.size.y * 0.5 / (C.lens.y * z);
    let far = min(WIDE * per_m, 0.34 * C.size.y);
    let turn = fract(52.9829189 * fract(dot(vec2f(p), vec2f(0.06711056, 0.00583715))) + C.lens.w * 0.61803399);
    let hop = fract(dot(vec2f(p), vec2f(0.7548777, 0.5698403)) + C.lens.w * 0.7548777);
    var open = 0.0;
    var open_near = 0.0;
    var lit = vec3f(0.0);
    var weight = 0.0;
    for (var s = 0; s < LINES; s++) {
        let phi = (f32(s) + turn) * PI / f32(LINES);
        let way = vec2f(cos(phi), sin(phi));
        // (The picture's y goes down.)
        let D = vec3f(way.x, -way.y, 0.0);
        let along = normalize(D - v * dot(D, v));
        let axis = cross(along, v);
        let flat_ = n - axis * dot(n, axis);
        let len = max(length(flat_), 1e-5);
        let tip = atan2(dot(flat_, along), dot(flat_, v));
        var taken = 0u;
        var taken_near = 0u;
        for (var side = -1.0; side < 2.0; side += 2.0) {
            for (var k = 0; k < STEPS; k++) {
                let f = (f32(k) + hop) / f32(STEPS);
                let r = 1.4 + (far - 1.4) * f * f * sqrt(f);
                let to = vec2f(p) + 0.5 + way * r * side;
                if (any(to < vec2f(0.0)) || any(to >= C.size.xy)) { break; }
                let mip = clamp(i32(log2(r) - 3.3), 0, 4);
                let sz = deep_at(vec2i(to) >> vec2u(u32(mip)), mip);
                if (sz >= SKY) { continue; }
                // (Where that distance was read, not where it was asked.)
                let q = place((floor(to / f32(1 << u32(mip))) + 0.5) * f32(1 << u32(mip)), sz) - P;
                let d = length(q);
                if (d > WIDE * (0.45 + 0.55 * fract(turn * 7.0 + f32(k) * 0.618))) { continue; }
                // How thick what is seen there may be: a rail close by, a building further off.
                let thick = 0.25 + 0.55 * d;
                let front = angle(dot(q, along), dot(q, v));
                let b = q - v * thick;
                let back = angle(dot(b, along), dot(b, v));
                // From the facing on: as much of the light as there is between, not of the angle.
                let x = clamp(vec2f(min(front, back), max(front, back)) - tip, vec2f(-PI * 0.5), vec2f(PI * 0.5));
                let e = 0.5 + 0.5 * sin(x);
                let bits = part(e.x, e.y);
                let new_ = countOneBits(bits & ~taken);
                taken |= bits;
                if (d < 5.0) { taken_near |= bits; }
                if (new_ > 0u) {
                    // (They are a quarter of the picture, and this works on half of it; as wide as the way to the next.)
                    let c = colour_at(vec2i(to) / 2, (far - 1.4) * 1.25 * f * sqrt(f) / f32(STEPS));
                    lit += len * c * f32(new_) / 32.0;
                }
            }
        }
        open += len * (1.0 - f32(countOneBits(taken)) / 32.0);
        open_near += len * (1.0 - f32(countOneBits(taken_near)) / 32.0);
        weight += len;
    }
    let k = 1.0 / max(weight, 1e-4);
    textureStore(out_a, p, vec4f(lit * k, open * k));
    textureStore(out_b, p, vec4f(n, open_near * k));
}

// ---------------------------------------------------------------- calmed: what is left of the grain

@compute @workgroup_size(8, 8)
fn calm(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= vec2u(C.size.xy))) { return; }
    let p = vec2i(id.xy);
    let z = deep_at(p, 0);
    var sum = textureLoad(source, p, 0);
    if (z >= SKY) { textureStore(out_a, p, sum); return; }
    let n = textureLoad(facing, p, 0).xyz;
    let at = place(middle(p), z);
    let hi = vec2i(C.size.xy) - 1;
    var w = 1.0;
    let foot = z * C.lens.y * 2.0 * C.size.w;
    for (var i = 1; i < 14; i++) {
        let a = f32(i) * 2.399963 + C.lens.w * 1.7;
        let o = vec2i(round(vec2f(cos(a), sin(a)) * (0.7 + 0.85 * sqrt(f32(i)))));
        let q = p + o;
        if (any(q < vec2i(0)) || any(q > hi)) { continue; }
        let zq = deep_at(q, 0);
        if (zq >= SKY) { continue; }
        // On the same plane, facing the same way.
        let off = abs(dot(place(middle(q), zq) - at, n)) / (foot * 2.0 + z * 0.0005);
        let k = exp(-off * off) * max(dot(textureLoad(facing, q, 0).xyz, n), 0.0);
        sum += textureLoad(source, q, 0) * k;
        w += k;
    }
    textureStore(out_a, p, sum / w);
}

// What the walls send one another once more, wider and wider: next to a neon a few pixels are not enough to
// even it out, and what is left crawls over the walls like scales. (Hollows stay as sharp as they were.)
fn spread(p: vec2i, wide: i32) {
    if (any(p >= vec2i(C.size.xy))) { return; }
    let z = deep_at(p, 0);
    let own = textureLoad(source, p, 0);
    if (z >= SKY) { textureStore(out_a, p, own); return; }
    let n = textureLoad(facing, p, 0).xyz;
    let at = place(middle(p), z);
    let hi = vec2i(C.size.xy) - 1;
    let foot = z * C.lens.y * 2.0 * C.size.w;
    var sum = vec3f(0.0);
    var w = 0.0;
    for (var y = -2; y <= 2; y++) { for (var x = -2; x <= 2; x++) {
        let q = p + vec2i(x, y) * wide;
        if (any(q < vec2i(0)) || any(q > hi)) { continue; }
        let zq = deep_at(q, 0);
        if (zq >= SKY) { continue; }
        let off = abs(dot(place(middle(q), zq) - at, n)) / (foot * 2.0 + z * 0.0005);
        let same = max(dot(textureLoad(facing, q, 0).xyz, n), 0.0);
        let k = exp(-off * off - 0.35 * f32(x * x + y * y)) * same * same;
        sum += textureLoad(source, q, 0).rgb * k;
        w += k;
    } }
    textureStore(out_a, p, vec4f(select(own.rgb, sum / max(w, 1e-6), w > 1e-6), own.a));
}
@compute @workgroup_size(8, 8)
fn spread_near(@builtin(global_invocation_id) id: vec3u) { spread(vec2i(id.xy), 3); }
@compute @workgroup_size(8, 8)
fn spread_wide(@builtin(global_invocation_id) id: vec3u) { spread(vec2i(id.xy), 7); }
