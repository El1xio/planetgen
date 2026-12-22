// Smooths the relief of a patch of the ground view along one axis (generate.rs). On the finest
// patches single precision lays it in steps, some thirty metres long; the ground view adds its
// own detail below that size.
@group(0) @binding(0) var src: texture_2d_array<f32>;
@group(0) @binding(1) var dst: texture_storage_2d_array<r32float, write>;
// Standard deviation, texels; along y rather than x.
@group(0) @binding(2) var<uniform> k: vec4f;

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) id: vec3u) {
    let n = vec2<i32>(textureDimensions(src).xy);
    let p = vec2<i32>(id.xy);
    if (any(p >= n)) { return; }
    let step = select(vec2<i32>(1, 0), vec2<i32>(0, 1), k.y > 0.5);
    let r = i32(ceil(k.x * 2.6));
    let mid = textureLoad(src, p, 0, 0).r;
    var sum = 0.0;
    var w = 0.0;
    for (var i = -r; i <= r; i++) {
        let g = exp(-0.5 * f32(i * i) / (k.x * k.x));
        // Small numbers: the differences from the middle.
        sum += g * (textureLoad(src, clamp(p + step * i, vec2<i32>(0), n - 1), 0, 0).r - mid);
        w += g;
    }
    textureStore(dst, p, 0, vec4f(mid + sum / w, 0.0, 0.0, 1.0));
}
