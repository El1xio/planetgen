// Round things, for the worlds that have shaders of their own (tropicworlds.wgsl, dryworlds.wgsl).

// Round things of many sizes, scattered. x: distance to the centre of the nearest one over its
// radius (9: none near), yz: its two numbers, w: its radius, in cells.
fn discs(p: vec3f, share: f32, small: f32, large: f32) -> vec4f {
    let cell = floor(p);
    var o = vec4f(9.0, 0.5, 0.5, 1.0);
    for (var k = 0; k < 27; k++) {
        let id = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash33(id + vec3f(4.7, 11.3, 1.9));
        if (h.z > share) { continue; }
        let j = hash33(id);
        let r = mix(small, large, h.x * h.x);
        let x = length(p - id - 0.25 - 0.5 * j) / r;
        if (x < o.x) { o = vec4f(x, h.y, j.x, r); }
    }
    return o;
}

// Pools of every size, round: x: the distance over the radius (9 far from any), y: its number.
fn round_pools(d: vec3f, s: vec3f, first: f32, share: f32) -> vec2f {
    var o = vec2f(9.0, 0.5);
    var f = first;
    for (var i = 0; i < 6; i++) {
        if (seen(0.3 / f) < 0.5) { break; }
        let q = d * f + s.zxy + f32(i) * 6.1;
        let c = discs(q + warp3(q * 2.2) * 0.035, share, 0.09, 0.34);
        let x = c.x + 0.05 * noise_at(d, f * 11.0, s, 4.0);
        if (x < o.x) { o = vec2f(x, c.y); }
        f *= 3.5;
    }
    return o;
}
