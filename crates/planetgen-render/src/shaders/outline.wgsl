// The outline of the object chosen with K (edition.rs in planetgen-app), over the finished picture.
// own: the first number of its kind, how many a kind has, where the object stands (touches.wgsl, `told`).
@group(0) @binding(0) var seen: texture_2d<f32>;
@group(0) @binding(1) var<uniform> own: vec4f;

@vertex
fn vs_outline(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
    return vec4f(f32(i & 1u) * 4.0 - 1.0, f32(i >> 1u) * 4.0 - 1.0, 0.0, 1.0);
}

fn is_own(p: vec2i) -> bool {
    let s = textureLoad(seen, clamp(p, vec2i(0), vec2i(textureDimensions(seen)) - 1), 0);
    // (Half a metre: some hang and sway a little.)
    return s.x >= own.x && s.x < own.x + own.y && distance(s.zw, own.zw) < 0.5;
}

@fragment
fn fs_outline(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    let p = vec2i(pos.xy);
    if (is_own(p)) { discard; }
    var near_ = 9.0;
    for (var y = -3; y <= 3; y++) {
        for (var x = -3; x <= 3; x++) {
            if (is_own(p + vec2i(x, y))) { near_ = min(near_, length(vec2f(f32(x), f32(y)))); }
        }
    }
    if (near_ > 3.2) { discard; }
    // A bright line, and a dark one round it: seen on a white wall as well as by night.
    return select(vec4f(0.0, 0.0, 0.0, 0.55), vec4f(1.0, 0.45, 0.02, 1.0), near_ < 2.3);
}
