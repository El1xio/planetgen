// The tiles of waves at half their size. The square of the slopes is averaged apart: from afar it
// tells how rough the water is where its waves no longer show.
@group(0) @binding(0) var wider: texture_2d_array<f32>;
@group(0) @binding(1) var into: texture_storage_2d_array<rgba16float, write>;

@compute @workgroup_size(8, 8)
fn shrink(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(into))) { return; }
    let p = id.xy * 2u;
    let sum = textureLoad(wider, p, id.z, 0) + textureLoad(wider, p + vec2u(1u, 0u), id.z, 0)
        + textureLoad(wider, p + vec2u(0u, 1u), id.z, 0) + textureLoad(wider, p + 1u, id.z, 0);
    textureStore(into, id.xy, id.z, sum * 0.25);
}
