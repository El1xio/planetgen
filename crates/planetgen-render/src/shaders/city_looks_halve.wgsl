// The next size down of the grain of the cities (city_looks.rs): plain means.
@group(0) @binding(0) var from_: texture_2d_array<f32>;
@group(0) @binding(1) var to: texture_storage_2d_array<rgba8unorm, write>;

@compute @workgroup_size(8, 8, 1)
fn halve(@builtin(global_invocation_id) id: vec3u) {
    let n = textureDimensions(to);
    if (id.x >= n.x || id.y >= n.y) { return; }
    var sum = vec4f(0.0);
    for (var k = 0u; k < 4u; k++) { sum += 0.25 * textureLoad(from_, id.xy * 2u + vec2u(k & 1u, k >> 1u), id.z, 0); }
    textureStore(to, id.xy, id.z, sum);
}
