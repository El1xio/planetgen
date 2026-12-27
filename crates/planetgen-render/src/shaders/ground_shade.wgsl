// Shadows of the plants, from maps drawn as the star sees them, each wider than the one before.

@group(2) @binding(0) var shadow_tex: texture_depth_2d_array;
@group(2) @binding(1) var shadow_samp: sampler_comparison;

// The points looked at are turned another way at each pixel and each frame: few of them do, once
// the frames are put together (finish.rs).
var<private> turned: f32 = 0.0;
fn turn_shade(px: vec2f) { turned = 6.2831853 * fract(52.9829189 * fract(dot(px, vec2f(0.06711056, 0.00583715))) + G.flora.w * 0.61803399); }

// Light reaching the point `h` of the map k. Sharp where the shadow meets what casts it, softer
// and softer away from it, as the star is a disc and leaves let light through.
fn soft_shade(k: i32, h: vec3f, texel: f32, deep: f32) -> f32 {
    let side = f32(textureDimensions(shadow_tex).x);
    let uv = vec2f(h.x, -h.y) * 0.5 + 0.5;
    // What stands in the way, and how far.
    let look = clamp(0.9 / texel, 1.5, 9.0);
    // (The wide maps show too little for fine edges.)
    let seen_ = select(3, 4, k == 0);
    let taps = select(4, 5, k == 0);
    var sum = 0.0;
    var n = 0.0;
    for (var i = 0; i < seen_; i++) {
        let a = f32(i) * 2.399963 + turned;
        let r = sqrt((f32(i) + 0.5) / f32(seen_)) * look;
        let at = clamp(vec2<i32>(floor(uv * side + vec2f(cos(a), sin(a)) * r)), vec2<i32>(0), vec2<i32>(i32(side) - 1));
        let z = textureLoad(shadow_tex, at, k, 0);
        if (z < h.z - r * texel * deep * 0.7) { sum += z; n += 1.0; }
    }
    if (n < 0.5) { return textureSampleCompareLevel(shadow_tex, shadow_samp, uv, k, h.z); }
    let gap = max(h.z - sum / n, 0.0) / deep;
    let wide = clamp(gap * 0.028 / texel, 1.3, 9.0);
    var lit = 0.0;
    for (var i = 0; i < taps; i++) {
        let a = f32(i) * 2.399963 + turned;
        let r = sqrt((f32(i) + 0.5) / f32(taps)) * wide;
        // (Further from the middle, further from the surface: a slope does not shade itself.)
        lit += textureSampleCompareLevel(shadow_tex, shadow_samp, uv + vec2f(cos(a), sin(a)) * r / side, k, h.z - r * texel * deep * 0.7);
    }
    return lit / f32(taps);
}

fn shade_in(k: i32, p: vec3f, n: vec3f) -> vec2f {
    let m = G.shadow[k];
    let texel = 2.0 / (length(vec3f(m[0].x, m[1].x, m[2].x)) * f32(textureDimensions(shadow_tex).x));
    let deep = length(vec3f(m[0].z, m[1].z, m[2].z));
    let h = m * vec4f(p + n * min(texel * 1.5, 2.5), 1.0);
    let a = max(abs(h.x), abs(h.y));
    if (a >= 0.98 || h.z <= 0.0 || h.z >= 1.0) { return vec2f(1.0, 1.0); }
    return vec2f(soft_shade(k, h.xyz, texel, deep), smoothstep(0.86, 0.98, a));
}

fn tree_shade(p: vec3f, n: vec3f) -> f32 {
    // The finest map that has the point; one melts into the next.
    var lit = 1.0;
    var left = 1.0;
    var sum = 0.0;
    for (var k = 0; k < 4; k++) {
        let s = shade_in(k, p, n);
        sum += left * (1.0 - s.y) * s.x;
        left *= s.y;
        if (left < 0.01) { break; }
    }
    return sum + left * lit;
}
