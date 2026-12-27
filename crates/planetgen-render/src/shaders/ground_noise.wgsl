// Gradient noise on a lattice that repeats: for the ground (ground.wgsl) and its mountains
// (ground_raise.wgsl).

fn hash_u(c: vec3<i32>, n: i32) -> vec3f {
    // (`n` is always a power of two: c modulo n, without the divisions.)
    let w = vec3<u32>(c & vec3<i32>(n - 1));
    var v = w * vec3u(1664525u, 1013904223u, 1597334677u) + vec3u(1013904223u, 1664525u, 3812015801u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> vec3u(16u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return vec3f(v >> vec3u(8u)) * (2.0 / 16777216.0) - 1.0;
}

// Gradient noise on a lattice of n cells, and its gradient (yzw). About -0.7..0.7.
fn noised(p: vec3f, n: i32) -> vec4f {
    let fl = floor(p);
    let i = vec3<i32>(fl);
    let f = p - fl;
    let w = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
    let dw = 30.0 * f * f * (f * (f - 2.0) + 1.0);
    let ga = hash_u(i, n);
    let gb = hash_u(i + vec3<i32>(1, 0, 0), n);
    let gc = hash_u(i + vec3<i32>(0, 1, 0), n);
    let gd = hash_u(i + vec3<i32>(1, 1, 0), n);
    let ge = hash_u(i + vec3<i32>(0, 0, 1), n);
    let gf = hash_u(i + vec3<i32>(1, 0, 1), n);
    let gg = hash_u(i + vec3<i32>(0, 1, 1), n);
    let gh = hash_u(i + vec3<i32>(1, 1, 1), n);
    let va = dot(ga, f);
    let vb = dot(gb, f - vec3f(1.0, 0.0, 0.0));
    let vc = dot(gc, f - vec3f(0.0, 1.0, 0.0));
    let vd = dot(gd, f - vec3f(1.0, 1.0, 0.0));
    let ve = dot(ge, f - vec3f(0.0, 0.0, 1.0));
    let vf = dot(gf, f - vec3f(1.0, 0.0, 1.0));
    let vg = dot(gg, f - vec3f(0.0, 1.0, 1.0));
    let vh = dot(gh, f - vec3f(1.0, 1.0, 1.0));
    let k1 = vb - va; let k2 = vc - va; let k3 = ve - va;
    let k4 = va - vb - vc + vd; let k5 = va - vc - ve + vg; let k6 = va - vb - ve + vf;
    let k7 = -va + vb + vc - vd + ve - vf - vg + vh;
    let v = va + w.x * k1 + w.y * k2 + w.z * k3 + w.x * w.y * k4 + w.y * w.z * k5 + w.z * w.x * k6 + w.x * w.y * w.z * k7;
    let d = ga + w.x * (gb - ga) + w.y * (gc - ga) + w.z * (ge - ga)
        + w.x * w.y * (ga - gb - gc + gd) + w.y * w.z * (ga - gc - ge + gg) + w.z * w.x * (ga - gb - ge + gf)
        + w.x * w.y * w.z * (-ga + gb + gc - gd + ge - gf - gg + gh)
        + dw * (vec3f(k1, k2, k3) + w.yzx * vec3f(k4, k5, k6) + w.zxy * vec3f(k6, k4, k5) + w.yzx * w.zxy * k7);
    return vec4f(v, d);
}
