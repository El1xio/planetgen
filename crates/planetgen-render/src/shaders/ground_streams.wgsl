// The waters of the mountains, laid on a patch of the ground view (streams.rs of the core): what
// the rain has cut in the squares the patch lies over, then the beds of the streams themselves.
// Appended to ground_raise.wgsl.

struct Chart {
    // Where a point (a, b) of the grid (-1..1) falls on the square, in cells: xy of the terms
    // 1, a, a2, b, ab, a2b, b2, ab2, a2b2.
    at: array<vec4f, 9>,
    // Cells kept a side, cells of the rim, metres a cell; texels a side of the grid.
    more: vec4f,
}
@group(0) @binding(12) var<uniform> T: Chart;
@group(0) @binding(13) var tile_height: texture_2d<f32>;    // what the ground gains, the height it had, metres
@group(0) @binding(14) var tile_streams: texture_2d<f32>;   // streams of the core's Waters
@group(0) @binding(15) var<storage, read_write> acc: array<vec4f>;
@group(0) @binding(16) var<storage, read_write> beds: array<vec4f>;   // metres to the middle of a stream, its width, its level, its slope

fn on_square(s: vec2f) -> vec2f {
    var v = vec2f(0.0);
    var b = 1.0;
    for (var j = 0; j < 3; j++) {
        v += b * (T.at[j * 3].xy + s.x * (T.at[j * 3 + 1].xy + s.x * T.at[j * 3 + 2].xy));
        b *= s.y;
    }
    return v;
}

// Smooth through the cells, without rounding the valleys off.
fn through(f: f32) -> vec4f {
    let g = 1.0 - f;
    let c = 0.5 * vec4f(-f * g * g, 2.0 - f * f * (5.0 - 3.0 * f), 2.0 - g * g * (5.0 - 3.0 * g), -g * f * f);
    return mix(spline(f), c, 0.55);
}

@compute @workgroup_size(8, 8, 1)
fn collect(@builtin(global_invocation_id) id: vec3u) {
    let size = u32(T.more.w);
    if (any(id.xy >= vec2u(size))) { return; }
    let at = on_square((vec2f(id.xy) + 0.5) / f32(size) * 2.0 - 1.0);
    let rim = T.more.y;
    let in_ = min(at, T.more.x - at) - rim;
    let w = smoothstep(1.0 - rim, rim - 1.0, in_.x) * smoothstep(1.0 - rim, rim - 1.0, in_.y);
    if (w <= 0.0) { return; }
    let q = at - 0.5;
    let i = vec2<i32>(floor(q)) - 1;
    let wx = through(fract(q.x));
    let wy = through(fract(q.y));
    let hi = vec2<i32>(i32(T.more.x) - 1);
    var h = vec2f(0.0);
    var here = 0.0;
    for (var y = 0; y < 4; y++) {
        for (var x = 0; x < 4; x++) {
            let c = clamp(i + vec2<i32>(x, y), vec2<i32>(0), hi);
            h += wx[x] * wy[y] * textureLoad(tile_height, c, 0).xy;
            here += wx[x] * wy[y] * fract(textureLoad(tile_streams, c, 0).w);
        }
    }
    acc[id.y * size + id.x] += vec4f(h, here, 1.0) * w;
}

// All the squares together, as a grid the finer ravines are cut in.
@compute @workgroup_size(8, 8, 1)
fn pour(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(grid_out);
    if (any(id.xy >= size)) { return; }
    let v = acc[id.y * size.x + id.x];
    let k = v / max(v.w, 1e-4);
    let here = clamp(k.z / 0.9, 0.0, 1.0);
    textureStore(grid_out, id.xy, vec4f(k.xy, here, here));
}

fn way_of(k: i32) -> vec2<i32> {
    let j = select(k, k + 1, k > 3);
    return vec2<i32>(j % 3 - 1, j / 3 - 1);
}

struct Bed { at: vec2f, wide: f32, to: vec2<i32>, level: f32 }

fn bed_at(c: vec2<i32>) -> Bed {
    let s = textureLoad(tile_streams, c, 0);
    let h = textureLoad(tile_height, c, 0).xy;
    return Bed(vec2f(c) + 0.5 + s.xy, s.z, c + way_of(i32(floor(s.w))), h.x + h.y);
}

// The nearest stream of each texel: each bends from the middle of one stretch to that of the next.
@compute @workgroup_size(8, 8, 1)
fn course(@builtin(global_invocation_id) id: vec3u) {
    let size = u32(T.more.w);
    if (any(id.xy >= vec2u(size))) { return; }
    let at = on_square((vec2f(id.xy) + 0.5) / f32(size) * 2.0 - 1.0);
    let rim = T.more.y;
    if (any(at < vec2f(rim)) || any(at >= vec2f(T.more.x - rim))) { return; }
    let cell = T.more.z;
    let hi = vec2<i32>(i32(T.more.x) - 1);
    var best = vec4f(1e9, 0.0, 0.0, 0.0);
    var near = 1e9;
    let c = vec2<i32>(floor(at));
    for (var k = 0; k < 49; k++) {
        let i = clamp(c + vec2<i32>(k % 7 - 3, k / 7 - 3), vec2<i32>(0), hi);
        let a = bed_at(i);
        if (a.wide <= 0.0) { continue; }
        let b = bed_at(clamp(a.to, vec2<i32>(0), hi));
        var next = b;
        if (b.wide > 0.0) { next = bed_at(clamp(b.to, vec2<i32>(0), hi)); }
        let p0 = (a.at + b.at) * 0.5;
        let p2 = (b.at + next.at) * 0.5;
        let z0 = (a.level + b.level) * 0.5;
        let z2 = (b.level + next.level) * 0.5;
        let w0 = select(a.wide, 0.5 * (a.wide + b.wide), b.wide > 0.0);
        let w2 = select(w0, 0.5 * (b.wide + next.wide), b.wide > 0.0 && next.wide > 0.0);
        let steep = vec2f((a.level - b.level) / max(distance(a.at, b.at) * cell, 1.0), (b.level - next.level) / max(distance(b.at, next.at) * cell, 1.0));
        var from_ = p0;
        for (var s = 1; s <= 4; s++) {
            let t = f32(s) * 0.25;
            let to = mix(mix(p0, b.at, t), mix(b.at, p2, t), t);
            let along = to - from_;
            let u = clamp(dot(at - from_, along) / max(dot(along, along), 1e-6), 0.0, 1.0);
            let d = distance(at, from_ + along * u) * cell;
            let v = t - 0.25 + 0.25 * u;
            let wide = mix(w0, w2, v);
            if (d - 0.5 * wide < near) {
                near = d - 0.5 * wide;
                best = vec4f(d, wide, mix(mix(z0, b.level, v), mix(b.level, z2, v), v), mix(0.5 * (steep.x + steep.y), steep.y, v));
            }
            from_ = to;
        }
    }
    if (best.y > 0.0) { beds[id.y * size + id.x] = best; }
}

// ---------------------------------------------------------------- what it is made of

@group(0) @binding(17) var alb_in: texture_2d_array<f32>;
@group(0) @binding(18) var mat_in: texture_2d_array<f32>;
@group(0) @binding(19) var alb_out: texture_storage_2d<rgba16float, write>;
@group(0) @binding(20) var mat_out: texture_storage_2d<rgba16float, write>;

// The streams in the fields of the patch: water in the material, its colour, gravel on its banks.
// In the alpha of the colours, how much of the ground is the water's work (up to 0.9; 1 by a stream).
@compute @workgroup_size(8, 8, 1)
fn soak(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(alb_out);
    if (any(id.xy >= size)) { return; }
    var alb = textureLoad(alb_in, id.xy, 0, 0);
    var mat = textureLoad(mat_in, id.xy, 0, 0);
    let t = ((vec2f(id.xy) + 0.5) / vec2f(size) * 2.0 - 1.0) * K.t1.w;
    alb.a = 0.9 * clamp(grid_smooth(t, S.half).w, 0.0, 1.0);
    let bed = beds[id.y * size.x + id.x];
    if (bed.y > 0.0) {
        let texel = S.texel;
        // (Up close even a brook is drawn a texel wide.)
        let wide = 0.5 * select(bed.y, max(bed.y, 0.9 * texel), texel < 12.0);
        let wet = clamp(min(bed.x + 0.5 * texel, wide) - max(bed.x - 0.5 * texel, -wide), 0.0, texel) / texel;
        let off = bed.x - wide;
        let grey = dot(alb.rgb, vec3f(0.3, 0.5, 0.2));
        let gravel = mix(vec3f(grey), vec3f(0.20, 0.19, 0.17), 0.6);
        alb = vec4f(mix(alb.rgb, gravel, 0.75 * smoothstep(3.0 + 1.2 * wide, 0.5 * wide, off) * smoothstep(40.0, 10.0, texel)), alb.a);
        // Clear and green in the pools, white where it falls.
        let p = spot_at(t).p;
        let broken = waves(p, 32.0).x + 0.8 * waves(p + vec3f(77.0), 16.0).x + 0.5 * waves(p + vec3f(311.0), 128.0).x;
        let white = 0.85 * smoothstep(0.10, 0.45, bed.w + 0.25 * broken) * smoothstep(0.02, 0.06, bed.w);
        alb = vec4f(mix(alb.rgb, mix(vec3f(0.040, 0.056, 0.052), vec3f(0.34, 0.40, 0.42), white), wet), max(alb.a, smoothstep(26.0, 5.0, off)));
        mat.r = max(mat.r, wet);
        mat.g *= 1.0 - wet;
    }
    textureStore(alb_out, id.xy, alb);
    textureStore(mat_out, id.xy, mat);
}

// The next smaller size of both.
@compute @workgroup_size(8, 8, 1)
fn halve(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(alb_out))) { return; }
    let hi = vec2<i32>(textureDimensions(alb_in).xy) - 1;
    var a = vec4f(0.0);
    var m = vec4f(0.0);
    for (var k = 0; k < 4; k++) {
        let c = min(vec2<i32>(id.xy) * 2 + vec2<i32>(k & 1, k >> 1), hi);
        a += 0.25 * textureLoad(alb_in, c, 0, 0);
        m += 0.25 * textureLoad(mat_in, c, 0, 0);
    }
    textureStore(alb_out, id.xy, a);
    textureStore(mat_out, id.xy, m);
}
