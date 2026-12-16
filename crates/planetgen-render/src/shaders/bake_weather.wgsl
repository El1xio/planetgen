// Bakes the weather field (weather_eval in common.wgsl) once per planet and cloud settings:
// into the faces of a cube, and over the detail patch for close views. The render layers
// then read it as a texture instead of evaluating it several times per pixel and frame.

struct BakeOut {
    @builtin(position) pos: vec4f,
    // 0..1 across the target, v down.
    @location(0) uv: vec2f,
    // Cube face + 6 x keyframe number (instance index).
    @location(1) @interpolate(flat) face: u32,
}

@vertex
fn vs_bake(@builtin(vertex_index) i: u32, @builtin(instance_index) face: u32) -> BakeOut {
    let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u));
    var out: BakeOut;
    out.pos = vec4f(p * 2.0 - 1.0, 0.0, 1.0);
    out.uv = vec2f(p.x, 1.0 - p.y);
    out.face = face;
    return out;
}

@fragment
fn fs_cube(in: BakeOut) -> @location(0) vec4f {
    let t = f32(in.face / 6u) * WEATHER_KEY_DAYS;
    return vec4f(weather_eval(face_dir(in.face % 6u, in.uv), t), 0.0, 1.0);
}

// The inverse of patch_uv (common.wgsl). The same blend of keyframes as weather(), evaluated
// directly, so the patch matches the cube around it.
@fragment
fn fs_patch(in: BakeOut) -> @location(0) vec4f {
    let ab = (in.uv * 2.0 - 1.0) * u.patch_c.w;
    let d = normalize(u.patch_c.xyz + u.patch_t1.xyz * ab.x + u.patch_t2.xyz * ab.y);
    let na = cloud_from(d, false);
    var w = weather_eval(na, u.wclock.y);
    if (u.wclock.w > 0.0) {
        let nb = cloud_from(d, true);
        let ma = textureSampleLevel(weather_tex, lin, na, WEATHER_MEAN_LOD).x;
        let mb = textureSampleLevel(weather_next, lin, nb, WEATHER_MEAN_LOD).x;
        w = weather_mix(w, weather_eval(nb, u.wclock.z), ma, mb, u.wclock.w);
    }
    return vec4f(w, 0.0, 1.0);
}
