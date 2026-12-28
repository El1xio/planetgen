// From the relief of a tile (city_looks.wgsl) to what the city is drawn with: slopes, the light
// that reaches each place, dirt in the corners, rain down the walls, edges worn bright.

@group(0) @binding(0) var relief: texture_2d<f32>;
@group(0) @binding(1) var stuff: texture_2d<f32>;
@group(0) @binding(2) var marks: texture_2d<f32>;
@group(0) @binding(3) var out_a: texture_storage_2d_array<rgba8unorm, write>;
@group(0) @binding(4) var out_b: texture_storage_2d_array<rgba8unorm, write>;
@group(0) @binding(5) var<uniform> which: vec4u;   // layer

const SIDE: i32 = 1024;
const TAU: f32 = 6.2831853;

// Of each matter: metres a side; is it a wall; soot; rain; wear; grain, plates not quite flat.
struct Age { side: f32, wall: f32, soot: f32, rain: f32, wear: f32, grit: f32 }
fn age_of(layer: u32) -> Age {
    if (layer == 7u) { return Age(8.0, 1.0, 0.55, 0.16, 0.40, 0.006); }
    if (layer == 8u) { return Age(16.0, 0.5, 1.60, 0.90, 0.90, 0.05); }
    return Age(8.0, 0.0, 1.15, 0.35, 1.00, 0.015);
}

fn at(i: vec2<i32>) -> f32 { return textureLoad(relief, i & vec2<i32>(SIDE - 1), 0).r; }

fn mixed(a: vec4u) -> vec4u {
    var v = a * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return v;
}
fn grid(i: vec2<i32>, n: vec2<i32>, salt: u32) -> f32 {
    let q = ((i % n) + n) % n;
    return f32(mixed(vec4u(vec2u(q), salt, 3u)).x >> 8u) / 16777216.0;
}
// Noise over n cells of the tile, 0 to 1.
fn vn(uv: vec2f, n: vec2<i32>, salt: u32) -> f32 {
    let p = uv * vec2f(n);
    let i = vec2<i32>(floor(p));
    let f = fract(p);
    let w = f * f * (3.0 - 2.0 * f);
    return mix(mix(grid(i, n, salt), grid(i + vec2<i32>(1, 0), n, salt), w.x), mix(grid(i + vec2<i32>(0, 1), n, salt), grid(i + vec2<i32>(1, 1), n, salt), w.x), w.y);
}
fn fbm(uv: vec2f, n0: vec2<i32>, octaves: i32, salt: u32) -> f32 {
    var s = 0.0; var a = 0.5; var n = n0; var all = 0.0;
    for (var i = 0; i < octaves; i++) { s += a * vn(uv, n, salt + u32(i)); all += a; a *= 0.5; n *= 2; }
    return s / all;
}

@compute @workgroup_size(8, 8, 1)
fn finish(@builtin(global_invocation_id) id: vec3u) {
    let i = vec2<i32>(id.xy);
    let layer = which.x;
    let age = age_of(layer);
    let px = age.side / f32(SIDE);
    let uv = (vec2f(id.xy) + 0.5) / f32(SIDE);
    let m = textureLoad(stuff, i, 0);
    let k = textureLoad(marks, i, 0);
    let h = at(i);

    // Slopes, over three texels each way.
    let e = at(i + vec2<i32>(1, 0)); let w = at(i - vec2<i32>(1, 0));
    let n = at(i + vec2<i32>(0, 1)); let s = at(i - vec2<i32>(0, 1));
    let ne = at(i + vec2<i32>(1, 1)); let nw = at(i + vec2<i32>(-1, 1));
    let se = at(i + vec2<i32>(1, -1)); let sw = at(i + vec2<i32>(-1, -1));
    var slope = vec2f((ne + 2.0 * e + se) - (nw + 2.0 * w + sw), (nw + 2.0 * n + ne) - (sw + 2.0 * s + se)) / (8.0 * px);

    // Grain too fine for the relief, plates not quite flat, panes not quite in line.
    let grit = (vec2f(vn(uv, vec2<i32>(512), 11u), vn(uv, vec2<i32>(512), 12u)) + vec2f(vn(uv, vec2<i32>(230), 13u), vn(uv, vec2<i32>(230), 14u)) - 1.0) * age.grit;
    let buckle = (vec2f(vn(uv, vec2<i32>(i32(age.side * 0.7)), 15u), vn(uv, vec2<i32>(i32(age.side * 0.7)), 16u)) - 0.5) * 0.05 * smoothstep(0.1, 0.4, m.b);
    slope += (grit + buckle) * (1.0 - m.a);

    // Light from the open sky: how high the relief stands in sixteen directions, from a texel to
    // some three metres away. A wall is lit from above more than from below.
    var open_ = 0.0; var all = 0.0; var near = 0.0;
    let reach = min(3.2, age.side * 0.16);
    let steps = 9;
    let grow = pow(reach / (1.5 * px), 1.0 / f32(steps - 1));
    for (var a = 0; a < 16; a++) {
        let t = (f32(a) + 0.5) * TAU / 16.0;
        let d = vec2f(cos(t), sin(t));
        var far = 0.0; var close = 0.0;
        var r = 1.5 * px;
        for (var j = 0; j < steps; j++) {
            let up = at(i + vec2<i32>(round(d * r / px))) - h;
            let f = r / reach;
            let sine = max(up, 0.0) / sqrt(up * up + r * r) * (1.0 - 0.75 * f * f);
            far = max(far, sine);
            if (r < 0.35) { close = max(close, sine); }
            r *= grow;
        }
        let weight = 1.0 + 0.80 * age.wall * d.y;
        open_ += weight * (1.0 - far * far); near += 1.0 - close * close;
        all += weight;
    }
    var light = open_ / all;
    near /= 16.0;

    // Edges and corners: the height against its surroundings, close and wider.
    var ring = 0.0; var wide = 0.0;
    let step_ = max(i32(round(0.35 / px)), 4);
    for (var a = 0; a < 8; a++) {
        let t = f32(a) * TAU / 8.0;
        let d = vec2f(cos(t), sin(t));
        ring += at(i + vec2<i32>(round(d * 2.6)));
        wide += at(i + vec2<i32>(round(d * f32(step_))));
    }
    let edge = (h - ring / 8.0) / (2.6 * px);
    let hollow = max(wide / 8.0 - h, 0.0);

    let fine = i32(age.side * 5.0);
    let blotch = fbm(uv, vec2<i32>(i32(age.side / 3.0) + 2), 6, 31u + layer);
    let patch_ = smoothstep(0.46, 0.62, fbm(uv, vec2<i32>(i32(age.side / 2.0) + 3), 5, 41u + layer));
    let chips = fbm(uv, vec2<i32>(fine / 2), 4, 57u + layer);
    let speck = vn(uv, vec2<i32>(512), 91u) * 0.6 + vn(uv, vec2<i32>(256), 92u) * 0.4 - 0.5;
    let wear = smoothstep(0.08, 0.40, edge) * smoothstep(0.36, 0.60, chips) * age.wear;
    // Soot gathers in the corners, unevenly.
    var dirt = age.soot * (0.75 * smoothstep(0.02, 0.75, 1.0 - near) + 0.55 * smoothstep(0.0, 0.35, hollow)) * (0.25 + 1.3 * blotch);
    dirt = max(dirt, k.g * (0.55 + 0.6 * blotch));
    dirt += 0.26 * age.soot * patch_ * smoothstep(0.35, 0.65, chips);

    // Rain: below whatever stands out, thin runs of every length; faint ones over the whole face.
    var run = 0.0; var pale = 0.0;
    {
        let threads = fbm(uv, vec2<i32>(fine * 2, 2), 3, 73u + layer);
        let broad = fbm(uv, vec2<i32>(fine / 3, 2), 2, 79u + layer);
        let fall = 0.15 + 2.2 * pow(clamp(threads * 0.5 + broad * 0.6, 0.0, 1.0), 4.0) * 2.2;
        for (var j = 1; j <= 72; j++) {
            let r = j * 3;
            let up = at(i + vec2<i32>(0, r)) - h;
            run = max(run, smoothstep(0.02, 0.14, up) * exp(-f32(r) * px / fall));
        }
        pale = smoothstep(0.55, 0.72, threads) * run * smoothstep(0.55, 0.40, broad);
        run *= smoothstep(0.30, 0.56, threads * 0.55 + broad * 0.45);
        run = max(run, 0.45 * smoothstep(0.48, 0.72, threads * 0.5 + broad * 0.5)) * age.rain;
    }

    let bare = 1.0 - m.a;
    var tone = m.r * (1.0 + (0.24 * (blotch - 0.5) + 0.14 * speck) * bare);
    tone *= 1.0 - 0.62 * clamp(dirt, 0.0, 1.0) * (1.0 - 0.5 * m.a);
    tone *= 1.0 - 0.46 * min(run, 1.0) * bare;
    tone += (0.20 * wear + 0.10 * pale * age.rain) * bare;
    // (Back to neutral on the whole, what the dirt took from it.)
    tone = 0.5 + (tone - 0.5) * 1.05 + age.soot * 0.075;
    let rough = m.g + bare * (0.22 * dirt + 0.12 * run - 0.16 * wear) + (chips - 0.5) * 0.12 * bare + m.a * 0.10 * blotch;
    let metal = clamp(m.b + 0.6 * wear * step(0.05, m.b) - 0.5 * dirt * m.b, 0.0, 1.0);
    textureStore(out_a, i, layer, vec4f(clamp(tone, 0.02, 1.0), light, clamp(rough, 0.05, 1.0), m.a));
    textureStore(out_b, i, layer, vec4f(clamp(0.5 - 0.5 * slope, vec2f(0.0), vec2f(1.0)), metal, k.r));
}
