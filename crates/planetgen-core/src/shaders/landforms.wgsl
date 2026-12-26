// Shapes of the land shared by the grasslands (grassworlds.wgsl) and the cold lands
// (coldworlds.wgsl). Appended to drylands.wgsl.

// About the metres in a unit of height, and in a radian on the ground.
const TALL: f32 = 21000.0;
const WIDE: f32 = 7.3e6;

// ---------------------------------------------------------------- what stands on the ground

fn contour(d: vec3f, f: f32, s: vec3f) -> f32 {
    let q = d * f + s;
    return fbm_f(q + warp3(q * 0.7) * 0.35, octaves_for(f, max_freq(), 2.1, 16.0), 2.1, 0.5);
}

// A scarp where the field n passes `at`: scree first, then the wall. As steep as texels can hold.
fn scarp(n: f32, at: f32, f: f32) -> f32 {
    let w = max(5.5e-5 * f, 3.2 * f * 2.0 / g.v[0].w);
    return 0.42 * smoothstep(at - 6.0 * w, at, n) + 0.58 * smoothstep(at, at + w, n);
}

// Long swells of the land, one behind the other, and smaller ones on them. 0..1.
fn swells(d: vec3f, s: vec3f) -> f32 {
    let v = seen(1.0 / 900.0);
    if (v <= 0.0) { return 0.0; }
    let n = noise_at(d, 620.0, s.zxy, 4.0);
    let m = noise_at(d, 3100.0, s.yzx, 3.0);
    return (0.72 * smoothstep(-0.42, 0.50, n) + 0.28 * smoothstep(-0.45, 0.45, m)) * v;
}

// Small valleys cut into a plain, forking on their way: 1 along their floor.
fn vales(d: vec3f, s: vec3f, first: f32) -> f32 {
    var cut = 0.0;
    var near = 1.0;
    var deep = 1.0;
    var f = first;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.5 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 5.9;
        let n = abs(snoise(q + warp3(q * 0.6) * 0.35) + 0.25 * snoise(q * 2.7));
        // (The finer, the shallower: their sides hold their grass.)
        let one = smoothstep(0.46, 0.0, n) * near * v;
        cut += one * (1.0 - cut) * deep;
        deep *= 0.36;
        near = smoothstep(0.75, 0.12, n);
        f *= 2.9;
    }
    return cut;
}

// Basins with no way out, branching along their old shores. x: the water left in the middle,
// y: the white floor, z: the ground its salt reaches.
fn basins(d: vec3f, s: vec3f, first: f32, th0: f32, spread: f32) -> vec3f {
    let th = th0 + spread * smoothstep(0.24, -0.10, noise_at(d, 4.1, s.yxz, 5.0));
    var o = vec3f(0.0);
    var f = first;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.4 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zxy + f32(i) * 5.7;
        let n = fbm_f(q + warp3(q * 0.8) * 0.40 + warp3(q * 4.0) * 0.05, octaves_for(f, max_freq(), 2.1, 9.0), 2.1, 0.5);
        o = max(o, vec3f(smoothstep(th + 0.035, th + 0.115, n), smoothstep(th, th + 0.02, n), smoothstep(th - 0.12, th, n)) * v);
        f *= 3.6;
    }
    return o;
}

// Kopjes: heaps of rounded granite on the plain, in families. 0..1 of their height.
fn kopjes(d: vec3f, s: vec3f) -> f32 {
    var h = 0.0;
    var f = 900.0;
    var high = 1.0;
    let family = smoothstep(-0.16, 0.12, noise_at(d, 70.0, s.yxz, 5.0));
    for (var i = 0; i < 4; i++) {
        let v = seen(0.16 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 4.3;
        let c = discs(q + warp3(q * 2.1) * 0.07, 0.04 + 0.66 * family, 0.09, 0.30);
        if (c.x < 1.7) {
            // Domes that split into blocks.
            let x = c.x + 0.24 * noise_at(d, f * 9.0, s, 6.0);
            h = max(h, high * (0.5 + 0.5 * c.y) * smoothstep(1.15, 0.45, x) * v);
        }
        f *= 2.7;
        high *= 0.74;
    }
    return h;
}

// Round ponds the ice left by the thousand. x: the distance over the radius, y: a number.
fn potholes(d: vec3f, s: vec3f) -> vec2f {
    let where_ = smoothstep(-0.12, 0.18, noise_at(d, 9.0, s.zyx, 6.0));
    return round_pools(d, s, 260.0, 0.05 + 0.30 * where_);
}

// Walls of sandstone side by side, cut apart along the joints of the rock, all one way in a
// country. 0..1.
fn fins(d: vec3f, s: vec3f, f: f32) -> f32 {
    let v = seen(0.6 / f);
    if (v <= 0.0) { return 0.0; }
    let e = erg_at(d, s.yxz, 9.0);
    let q = d * f + s;
    let along = q - e.b * dot(q, e.b) * 0.88;
    let n = snoise(along + warp3(q * 0.13) * 0.45) + 0.30 * snoise(along * 2.6) + 0.10 * snoise(q * 1.9);
    return smoothstep(0.04, 0.26, n) * (0.70 + 0.30 * smoothstep(-0.4, 0.5, snoise(q * 0.31))) * smoothstep(0.01, 0.10, e.edge) * v;
}

// Lone blocks, from tables down to spires: `round` for the domes of granite. 0..1.
fn towers(d: vec3f, s: vec3f, first: f32, share: f32, round: f32) -> f32 {
    var h = 0.0;
    var f = first;
    var high = 1.0;
    let texel = 2.0 / g.v[0].w;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.14 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 4.3;
        let c = discs(q + warp3(q * 2.1) * 0.08, share, 0.08, 0.28);
        if (c.x < 2.0) {
            let x = c.x + 0.18 * noise_at(d, f * 6.0, s, 6.0);
            let w = max(1.0e-5, 2.0 * texel) * f / c.w;
            let block = 0.34 * smoothstep(1.8, 1.0, x) + 0.66 * smoothstep(1.0 + w * 0.5, 1.0 - w * 0.5, x);
            let dome = sqrt(max(1.0 - x * x, 0.0));
            h = max(h, high * (0.55 + 0.45 * c.y) * mix(block, dome, round) * v);
        }
        f *= 3.4;
        high *= 0.82;
    }
    return h;
}

// Beds `thick` metres thick at the height y: a number for each, their mean where a texel climbs
// through several (`run` metres to a texel).
fn bed(y: f32, thick: f32, run: f32, salt: f32) -> f32 {
    let t = y / thick;
    let k = floor(t);
    return mix(mix(draw(k, salt), draw(k + 1.0, salt), smoothstep(0.80, 1.0, t - k)), 0.5, smoothstep(0.35, 1.1, run / thick));
}

fn draw(k: f32, salt: f32) -> f32 { return fract(sin(k * 12.9898 + salt * 7.77) * 43758.547); }

fn ramp(x: f32, a: vec3f, b: vec3f, c: vec3f, e: vec3f) -> vec3f {
    let t = clamp(x, 0.0, 1.0) * 3.0;
    return mix(mix(mix(a, b, smoothstep(0.1, 0.9, t)), c, smoothstep(1.1, 1.9, t)), e, smoothstep(2.1, 2.9, t));
}

fn own_tint(now: vec3f, usual: vec3f) -> vec3f {
    // Lightly for what the seed draws, in full for colours chosen on purpose.
    let l = clamp(log((now + 0.01) / (usual + 0.01)), vec3f(-1.6), vec3f(1.6));
    let far = max(max(abs(l.x), abs(l.y)), abs(l.z));
    let r = exp(l * mix(0.30, 0.95, smoothstep(0.7, 1.6, far)));
    // More in the hue than in the light.
    return r / pow(max(luma(r), 0.05), 0.5);
}

