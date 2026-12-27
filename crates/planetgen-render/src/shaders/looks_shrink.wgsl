// The next size down of a tile (looks.rs). Bare texels of the foliage lend no colour.
@group(0) @binding(0) var from_: texture_2d_array<f32>;
@group(0) @binding(1) var to: texture_storage_2d_array<rgba8unorm, write>;

@compute @workgroup_size(8, 8, 1)
fn shrink(@builtin(global_invocation_id) id: vec3u) {
    let n = textureDimensions(to);
    if (id.x >= n.x || id.y >= n.y) { return; }
    var sum = vec4f(0.0);
    var plain = vec4f(0.0);
    for (var k = 0u; k < 4u; k++) {
        let c = textureLoad(from_, id.xy * 2u + vec2u(k & 1u, k >> 1u), id.z, 0);
        sum += vec4f(c.rgb * c.a, c.a);
        plain += c;
    }
    if (id.z > 8u) { plain = vec4f(select(plain.rgb * 0.25, sum.rgb / max(sum.a, 1e-4), sum.a > 0.001), plain.a * 0.25); } else { plain *= 0.25; }
    textureStore(to, id.xy, id.z, plain);
}
