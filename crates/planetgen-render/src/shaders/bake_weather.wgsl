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
        let ma = textureSampleLevel(weather_tex, lin, na, WEATHER_MEAN_LOD).xy;
        let mb = textureSampleLevel(weather_next, lin, nb, WEATHER_MEAN_LOD).xy;
        w = weather_mix(w, weather_eval(nb, u.wclock.z), ma, mb, u.wclock.w);
    }
    return vec4f(w, 0.0, 1.0);
}

// With the stateful atmosphere, keyframe k is not baked afresh: it is keyframe k - 1
// (weather_tex) carried along the simulated winds since (the trajectories of phase
// (k - 1) % 2, sim_lag.wgsl), renewed in places by the fresh field at k (weather_next). The
// clouds then keep travelling with the winds from keyframe to keyframe, where fresh keyframes
// would bring them back to the places of the stateless weather at each one.
//
// The renewal replaces the cover in patches, drawn anew at each keyframe, rather than
// blending a share of the fresh field everywhere: a blend piles up copies of the clouds at
// the places each keyframe had them and wears the cover into an even veil. Where the winds
// are strong (the jets, which also draw clouds out into filaments finer than the cube), more
// of it is renewed. The renewed patches then form over the keyframe interval, as the render
// blends the keyframes.
const CHAIN_FRESH: f32 = 0.18;
// Share renewed per radian travelled in a keyframe interval.
const CHAIN_RENEW: f32 = 6.0;

@fragment
fn fs_chain(in: BakeOut) -> @location(0) vec4f {
    let k = in.face / 6u;
    let n = face_dir(in.face % 6u, in.uv);
    let src = normalize(n + textureSampleLevel(lag_tex, lin, n, i32((k + 1u) % 2u), 0.0).xyz);
    let share = clamp(CHAIN_FRESH + length(src - n) * CHAIN_RENEW, CHAIN_FRESH, 0.85);
    // Patches the size of weather systems, a new draw at each keyframe; the noise spread out
    // to about even odds, so about `share` of the area is renewed.
    let kf = f32(k % 4096u);
    let v = clamp(snoise(n * 3.0 + u.seed.xyz + vec3f(kf * 7.31, kf * 3.17, kf * 5.53)) * 0.75 + 0.5, 0.0, 1.0);
    let renew = 1.0 - smoothstep(share - 0.1, share + 0.1, v);
    let a = textureSampleLevel(weather_tex, lin, src, 0.0).xy;
    let b = textureSampleLevel(weather_next, lin, n, 0.0).xy;
    // The atmosphere's cumulus texture (y) is not carried on: a cumulus lives for hours, and
    // carried from keyframe to keyframe its cells would be drawn out by the wind's shear into
    // long blades. Fresh at each keyframe, it still travels with the winds between them.
    if (sim_clouds_on()) {
        return vec4f(mix(a.x, b.x, renew), b.y, 0.0, 1.0);
    }
    return vec4f(mix(a, b, renew), 0.0, 1.0);
}

// The first keyframe of a chain: the fresh field as it is.
@fragment
fn fs_fresh(in: BakeOut) -> @location(0) vec4f {
    return vec4f(textureSampleLevel(weather_next, lin, face_dir(in.face % 6u, in.uv), 0.0).xy, 0.0, 1.0);
}
