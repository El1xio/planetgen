// One picture out of the last few (finish.rs): each frame looks through another point of its
// pixels; what they saw is carried along with the ground as the camera moves.

struct Settle {
    right: vec4f,   // the view's axes, planet-fixed, times the tangents of its half-angles; w: share of the new frame
    up: vec4f,      // w: 1: stands still, everything counts the same
    fore: vec4f,    // w: 1: nothing to go by yet; up to 0.5: how long the view has been at rest (settle_city)
    jitter: vec4f,  // pixels; then the size of the picture
    before: mat4x4f, // clip space of the frame before, of positions relative to the eye now
}
@group(0) @binding(0) var<uniform> S: Settle;
@group(0) @binding(1) var now: texture_2d<f32>;
@group(0) @binding(2) var past: texture_2d<f32>;
@group(0) @binding(3) var hdr: texture_2d<f32>;
@group(0) @binding(4) var smooth_: sampler;

@vertex
fn vs_settle(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
    return vec4f(vec2f(f32((i << 1u) & 2u), f32(i & 2u)) * 2.0 - 1.0, 0.0, 1.0);
}

// Brightest things weigh less, or a single spark would flicker for long.
fn into(c: vec3f) -> vec3f { return vec3f(dot(c, vec3f(0.25, 0.5, 0.25)), dot(c, vec3f(0.5, 0.0, -0.5)), dot(c, vec3f(-0.25, 0.5, -0.25))); }
fn back(c: vec3f) -> vec3f { return vec3f(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }

// Catmull-Rom in five reads: the picture stays sharp however often it is moved.
fn sharp(uv: vec2f, size: vec2f) -> vec3f {
    let p = uv * size;
    let c = floor(p - 0.5) + 0.5;
    let f = p - c;
    let w0 = f * (-0.5 + f * (1.0 - 0.5 * f));
    let w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
    let w2 = f * (0.5 + f * (2.0 - 1.5 * f));
    let w3 = f * f * (-0.5 + 0.5 * f);
    let w12 = w1 + w2;
    let a = (c - 1.0) / size;
    let b = (c + w2 / w12) / size;
    let d = (c + 2.0) / size;
    var s = textureSampleLevel(past, smooth_, b, 0.0).rgb * w12.x * w12.y;
    var w = w12.x * w12.y;
    s += textureSampleLevel(past, smooth_, vec2f(b.x, a.y), 0.0).rgb * w12.x * w0.y; w += w12.x * w0.y;
    s += textureSampleLevel(past, smooth_, vec2f(a.x, b.y), 0.0).rgb * w0.x * w12.y; w += w0.x * w12.y;
    s += textureSampleLevel(past, smooth_, vec2f(d.x, b.y), 0.0).rgb * w3.x * w12.y; w += w3.x * w12.y;
    s += textureSampleLevel(past, smooth_, vec2f(b.x, d.y), 0.0).rgb * w12.x * w3.y; w += w12.x * w3.y;
    return max(s / w, vec3f(0.0));
}

@fragment
fn fs_settle(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    let px = vec2i(pos.xy);
    let size = S.jitter.zw;
    let hi = vec2i(size) - 1;
    let c = textureLoad(now, px, 0).rgb;
    if (S.fore.w > 0.5) { return vec4f(c, 1.0); }
    if (S.up.w > 0.5) {
        return vec4f(mix(textureLoad(past, px, 0).rgb, c, S.right.w), 1.0);
    }
    // The nearest thing around: edges move with what is before.
    var d = 1e9;
    var lo = vec3f(9.0);
    var up_ = vec3f(-9.0);
    var m1 = vec3f(0.0);
    var m2 = vec3f(0.0);
    // What the middle of the pixel shows: this frame looks beside it, by its jitter. Taken as it
    // is, the few frames a moving picture is made of would shake it up and down.
    var mid = vec3f(0.0);
    var sum = 0.0;
    for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
        let q = clamp(px + vec2i(x, y), vec2i(0), hi);
        let a = textureLoad(hdr, q, 0).a;
        if (a > 0.0) { d = min(d, a * 1000.0); }
        let v = into(textureLoad(now, q, 0).rgb);
        let off = vec2f(vec2i(x, y)) - S.jitter.xy;
        let w = exp(-2.29 * dot(off, off));
        mid += v * w; sum += w;
        m1 += v; m2 += v * v;
        lo = min(lo, v); up_ = max(up_, v);
    } }
    let fresh = max(back(mid / sum), vec3f(0.0));
    // (The sky is soft: what trembles there is only the grain of the clouds.)
    let sky = d > 1e8;
    if (sky) { d = 15000.0; }
    let ndc = vec2f(pos.x / size.x * 2.0 - 1.0, 1.0 - pos.y / size.y * 2.0);
    let dir = normalize(S.right.xyz * ndc.x + S.up.xyz * ndc.y + S.fore.xyz);
    let q = S.before * vec4f(dir * d, 1.0);
    let uv = vec2f(q.x / q.w * 0.5 + 0.5, 0.5 - q.y / q.w * 0.5);
    // (Sky that has just come into view is all grain: nine pixels of it side by side even out.)
    if (q.w <= 0.0 || any(uv < vec2f(0.0)) || any(uv > vec2f(1.0))) { return vec4f(select(fresh, max(back(m1 / 9.0), vec3f(0.0)), sky), 1.0); }
    let mean = m1 / 9.0;
    let dev = sqrt(max(m2 / 9.0 - mean * mean, vec3f(0.0))) * 1.25;
    let a = select(max(lo, mean - dev), mean - dev * 2.6 - 0.015, sky);
    let b = select(min(up_, mean + dev), mean + dev * 2.6 + 0.015, sky);
    let was = back(clamp(into(sharp(uv, size)), a, b));
    // (Fresher where it moves by a good part of a pixel.)
    let moved = length((uv - pos.xy / size) * size);
    let k = max(S.right.w * select(1.0, 0.6, sky), select(0.06 + 0.06 * smoothstep(0.0, 8.0, moved), 0.05, sky));
    // (What stands close sways in the wind: nothing tells where it was.)
    let sways = select(0.12 * smoothstep(40.0, 6.0, d), 0.0, sky);
    return vec4f(max(mix(was, fresh, min(k + sways, 1.0)), vec3f(0.0)), 1.0);
}

// To the screen, a little crisper.
@group(0) @binding(5) var done: texture_2d<f32>;
@fragment
fn fs_show(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    let px = vec2i(pos.xy);
    let hi = vec2i(textureDimensions(done)) - 1;
    let c = textureLoad(done, px, 0).rgb;
    let n = textureLoad(done, clamp(px + vec2i(0, -1), vec2i(0), hi), 0).rgb;
    let s = textureLoad(done, clamp(px + vec2i(0, 1), vec2i(0), hi), 0).rgb;
    let e = textureLoad(done, clamp(px + vec2i(1, 0), vec2i(0), hi), 0).rgb;
    let w = textureLoad(done, clamp(px + vec2i(-1, 0), vec2i(0), hi), 0).rgb;
    let lo = min(c, min(min(n, s), min(e, w)));
    let up = max(c, max(max(n, s), max(e, w)));
    let k = sqrt(clamp(min(lo, 1.0 - up) / max(up, vec3f(1e-3)), vec3f(0.0), vec3f(1.0))) * -0.145;
    let v = clamp((c + (n + s + e + w) * k) / (1.0 + 4.0 * k), vec3f(0.0), vec3f(1.0));
    // (Half a step of noise: no bands in the sky.)
    let g = fract(52.9829189 * fract(dot(pos.xy, vec2f(0.06711056, 0.00583715)))) - 0.5;
    return vec4f(max(v + g / 255.0 * 2.2 * pow(max(v, vec3f(1e-4)), vec3f(0.55)), vec3f(0.0)), 1.0);
}
