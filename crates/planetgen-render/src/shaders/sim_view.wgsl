// The atmosphere's state as the render layers read it (rgba16float, filterable cubes):
// temperature, relative humidity, cloud water, pressure anomaly; lower wind xyz, rain (cloud
// water raining out per hour) replaced by the cirrus ice; upper wind xyz, convective cloud
// water; the sea's surface current xyz and temperature (layers 6..11 of the first). See
// sim.wgsl.

@group(1) @binding(0) var in_a: texture_2d_array<f32>;
@group(1) @binding(1) var in_b: texture_2d_array<f32>;
@group(1) @binding(2) var view_a: texture_storage_2d_array<rgba16float, write>;
@group(1) @binding(3) var view_b: texture_storage_2d_array<rgba16float, write>;
@group(1) @binding(4) var in_c: texture_2d_array<f32>;
@group(1) @binding(5) var view_c: texture_storage_2d_array<rgba16float, write>;

@compute @workgroup_size(8, 8, 1)
fn view_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(in_a).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let a = textureLoad(in_a, vec2i(id.xy), i32(id.z), 0);
    let b = textureLoad(in_b, vec2i(id.xy), i32(id.z), 0);
    // Shown near the ground: the column's temperature with the day and night on top.
    let n = face_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n_cells));
    let ground = a.x + diurnal_swing(n, sun_planet(u.wclock.x));
    textureStore(view_a, vec2i(id.xy), i32(id.z), vec4f(ground, clamp(a.y / qsat(a.x), 0.0, 1.5), a.z, a.w));
    // Convective water, cirrus ice (state D, sim.wgsl).
    let dd = textureLoad(in_a, vec2i(id.xy), 6 + i32(id.z), 0);
    textureStore(view_b, vec2i(id.xy), i32(id.z), vec4f(b.xyz, dd.y));
    textureStore(view_c, vec2i(id.xy), i32(id.z), vec4f(textureLoad(in_c, vec2i(id.xy), i32(id.z), 0).xyz, dd.x));
    // The sea: surface current, surface temperature (layers 12.. of state A).
    textureStore(view_a, vec2i(id.xy), 6 + i32(id.z), textureLoad(in_a, vec2i(id.xy), 12 + i32(id.z), 0));
}
