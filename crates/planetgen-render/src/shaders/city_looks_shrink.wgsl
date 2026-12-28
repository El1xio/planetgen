// The next size down of the matters of the cities (city_looks.rs). The slopes that vanish make the
// surface rougher; a window keeps the number of one of its texels, never a mean of several.
@group(0) @binding(0) var from_a: texture_2d_array<f32>;
@group(0) @binding(1) var from_b: texture_2d_array<f32>;
@group(0) @binding(2) var to_a: texture_storage_2d_array<rgba8unorm, write>;
@group(0) @binding(3) var to_b: texture_storage_2d_array<rgba8unorm, write>;

@compute @workgroup_size(8, 8, 1)
fn shrink(@builtin(global_invocation_id) id: vec3u) {
    let n = textureDimensions(to_a);
    if (id.x >= n.x || id.y >= n.y) { return; }
    var a = vec4f(0.0); var b = vec4f(0.0); var square = 0.0;
    var pick = -1.0; var own = 0.0;
    // Which of the four wins a tie changes from place to place.
    let first = (id.x * 7u + id.y * 13u + (id.x ^ id.y)) & 3u;
    for (var k = 0u; k < 4u; k++) {
        let j = (k + first) & 3u;
        let at = id.xy * 2u + vec2u(j & 1u, j >> 1u);
        let p = textureLoad(from_a, at, id.z, 0);
        let q = textureLoad(from_b, at, id.z, 0);
        a += 0.25 * p; b += 0.25 * q;
        let slope = (q.rg - 0.5) * 2.0;
        square += 0.25 * dot(slope, slope);
        if (p.a > pick + 0.02) { pick = p.a; own = q.a; }
    }
    let mean = (b.rg - 0.5) * 2.0;
    let lost = max(square - dot(mean, mean), 0.0);
    a.b = pow(clamp(a.b * a.b * a.b * a.b + 0.25 * lost, 0.0, 1.0), 0.25);
    textureStore(to_a, id.xy, id.z, a);
    textureStore(to_b, id.xy, id.z, vec4f(b.rgb, own));
}
