// The matter of the clouds seen from below them (looks.rs): a cube that repeats every way.
// Red: billows; green, blue, alpha: rounder and rounder grains, each twice as fine.
@group(0) @binding(0) var out: texture_storage_3d<rgba8unorm, write>;

fn h3(p: vec3<i32>, n: i32, salt: u32) -> vec3f {
    let q = vec3u(((p % n) + n) % n);
    var v = (q + salt * 131u + u32(n) * 17u) * vec3u(1664525u, 1013904223u, 1597334677u) + vec3u(1013904223u, 1664525u, 3812015801u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> vec3u(16u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return vec3f(v >> vec3u(8u)) / 16777216.0;
}
fn grad(p: vec3f, n: i32, salt: u32) -> f32 {
    let q = p * f32(n);
    let i = vec3<i32>(floor(q));
    let f = fract(q);
    let w = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    var s = 0.0;
    for (var k = 0; k < 8; k++) {
        let o = vec3<i32>(k & 1, (k >> 1) & 1, k >> 2);
        let a = select(1.0 - w, w, vec3<bool>(o.x == 1, o.y == 1, o.z == 1));
        s += a.x * a.y * a.z * dot(h3(i + o, n, salt) * 2.0 - 1.0, f - vec3f(o));
    }
    return s;
}
// 1 at the middle of a grain, 0 between them.
fn grains(p: vec3f, n: i32, salt: u32) -> f32 {
    let q = p * f32(n);
    let i = vec3<i32>(floor(q));
    var d = 9.0;
    for (var k = 0; k < 27; k++) {
        let o = i + vec3<i32>(k % 3, (k / 3) % 3, k / 9) - 1;
        let e = q - vec3f(o) - h3(o, n, salt);
        d = min(d, dot(e, e));
    }
    return 1.0 - min(sqrt(d), 1.0);
}

@compute @workgroup_size(4, 4, 4)
fn puff(@builtin(global_invocation_id) id: vec3u) {
    let p = (vec3f(id) + 0.5) / 128.0;
    var b = 0.0; var a = 0.55; var n = 4;
    for (var k = 0; k < 5; k++) { b += a * grad(p, n, 3u + u32(k)); a *= 0.5; n *= 2; }
    let w = vec3f(
        0.625 * grains(p, 5, 11u) + 0.25 * grains(p, 10, 12u) + 0.125 * grains(p, 20, 13u),
        0.625 * grains(p, 10, 21u) + 0.25 * grains(p, 20, 22u) + 0.125 * grains(p, 40, 23u),
        0.625 * grains(p, 20, 31u) + 0.25 * grains(p, 40, 32u) + 0.125 * grains(p, 60, 33u));
    // Billows: noise swollen by the grains.
    let v = clamp(b * 0.95 + 0.5, 0.0, 1.0);
    let swollen = clamp((v - (w.x - 1.0)) / (2.0 - w.x), 0.0, 1.0);
    textureStore(out, id, vec4f(swollen, w));
}
