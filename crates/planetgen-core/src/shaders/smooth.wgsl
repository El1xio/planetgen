// Smooths the relief of a patch of the ground view along one axis (generate.rs). On the finest
// patches single precision lays it in steps, some thirty metres long; the ground view adds its
// own detail below that size.
@group(0) @binding(0) var src: texture_2d_array<f32>;
@group(0) @binding(1) var dst: texture_storage_2d_array<r32float, write>;
// Standard deviation, texels; along y rather than x; 1 and 2: the lowest, then the highest value
// around instead of the mean; the level of the sea, for those.
@group(0) @binding(2) var<uniform> k: vec4f;

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) id: vec3u) {
    let n = vec2<i32>(textureDimensions(src).xy);
    let p = vec2<i32>(id.xy);
    if (any(p >= n)) { return; }
    let step = select(vec2<i32>(1, 0), vec2<i32>(0, 1), k.y > 0.5);
    let mid = textureLoad(src, p, 0, 0).r;
    if (k.z > 0.5) {
        // Lowest then highest: blades and needles of rock thinner than the window are planed
        // down, cliffs and all that is wider stay as they are. The sea keeps out of it, and land
        // stays land: the coast does not move.
        var best = mid;
        if (mid > k.w) {
            let reach = i32(k.x);
            for (var i = -reach; i <= reach; i++) {
                let h = textureLoad(src, clamp(p + step * i, vec2<i32>(0), n - 1), 0, 0).r;
                if (h <= k.w) { continue; }
                best = select(max(best, h), min(best, h), k.z < 1.5);
            }
        }
        textureStore(dst, p, 0, vec4f(best, 0.0, 0.0, 1.0));
        return;
    }
    let r = i32(ceil(k.x * 2.6));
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
