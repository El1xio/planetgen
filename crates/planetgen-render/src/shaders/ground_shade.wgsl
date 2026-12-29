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

// The same away from the cities, where what casts a shadow may stand thirty metres above it: looked
// for as wide as the star is there, and the widest blurs read in the next map, whose texels are
// larger. x: light; y: how high what stands in the way is over the point, metres.
fn wide_shade(k: i32, p: vec3f, h: vec3f, texel: f32, deep: f32) -> vec2f {
    let side = f32(textureDimensions(shadow_tex).x);
    let uv = vec2f(h.x, -h.y) * 0.5 + 0.5;
    let look = clamp(0.50 / texel, 1.5, 52.0);
    let seen_ = select(3, 6, k == 0);
    var sum = 0.0;
    var n = 0.0;
    for (var i = 0; i < seen_; i++) {
        let a = f32(i) * 2.399963 + turned;
        // (Closer together in the middle: that is where the thin things that touch the point are.)
        let f = (f32(i) + 0.5) / f32(seen_);
        let r = f * look;
        let at = clamp(vec2<i32>(floor(uv * side + vec2f(cos(a), sin(a)) * r)), vec2<i32>(0), vec2<i32>(i32(side) - 1));
        let z = textureLoad(shadow_tex, at, k, 0);
        if (z < h.z - r * texel * deep * 0.7) { sum += z; n += 1.0; }
    }
    if (n < 0.5) { return vec2f(textureSampleCompareLevel(shadow_tex, shadow_samp, uv, k, h.z), 0.0); }
    let gap = max(h.z - sum / n, 0.0) / deep;
    // (Shut in on all sides: no need to look closer.)
    if (n > f32(seen_) - 0.5) { return vec2f(0.0, gap * max(G.sun.y, 0.0)); }
    // Metres. (Wider than the sun of the Earth would: the crowns drawn have fewer leaves, and larger.)
    let wide = clamp(gap * 0.021, 1.2 * texel, 0.55);
    var m = k;
    var at = uv;
    var z = h.z;
    var t = texel;
    if (wide > 11.0 * texel && k < 2) {
        let M = G.shadow[k + 1];
        let q = M * vec4f(p, 1.0);
        if (max(abs(q.x), abs(q.y)) < 0.97) {
            m = k + 1;
            at = vec2f(q.x, -q.y) * 0.5 + 0.5;
            t = 2.0 / (length(vec3f(M[0].x, M[1].x, M[2].x)) * side);
            z = q.z - 1.5 * t * length(vec3f(M[0].z, M[1].z, M[2].z));
        }
    }
    let d = length(vec3f(G.shadow[m][0].z, G.shadow[m][1].z, G.shadow[m][2].z));
    let taps = select(4, 6, k == 0);
    var lit = 0.0;
    for (var i = 0; i < taps; i++) {
        let a = f32(i) * 2.399963 + turned + 1.7;
        let r = sqrt((f32(i) + 0.5) / f32(taps)) * wide;
        // (Never further than what casts the shadow: it keeps its foot.)
        lit += textureSampleCompareLevel(shadow_tex, shadow_samp, at + vec2f(cos(a), sin(a)) * r / (t * side), m, z - min(r * 0.7, gap * 0.5) * d);
    }
    return vec2f(lit / f32(taps), gap * max(G.sun.y, 0.0));
}

// Under a closed crown a few rays still come through between leaves the meshes do not have: round
// spots, images of the star, drawn out as it goes down.
fn flecks(p: vec3f, high: f32) -> f32 {
    if (high < 3.0) { return 0.0; }
    let across = length(p - G.eye.xyz) * u.screen.z;
    let show = smoothstep(3.0, 6.5, high) * smoothstep(60.0, 35.0, high) * smoothstep(0.16, 0.05, across) * smoothstep(0.12, 0.35, G.sun.y);
    if (show <= 0.0) { return 0.0; }
    // Where the ray goes through a level plane: trunks and ground have the same spots.
    let q = p - G.sun.xyz * (p.y / max(G.sun.y, 0.12));
    let l = G.base.xyz + to_fixed(q);
    let wide = wave_at(l + 21.0, 8.0).x;
    let cut = 0.20 - 0.42 * wide;
    var spot = 0.75 * wave_at(l, 1.0).x;
    if (spot < cut - 0.45) { return 0.0; }
    spot += 0.60 * wave_at(l + 9.0, 0.5).x;
    return smoothstep(cut, cut + 0.22, spot) * show * 0.45;
}

fn tree_shade(p: vec3f, n: vec3f) -> f32 {
    if (!urban()) {
        var sum = 0.0;
        var left = 1.0;
        var high = 0.0;
        for (var k = 0; k < 4; k++) {
            let m = G.shadow[k];
            let texel = 2.0 / (length(vec3f(m[0].x, m[1].x, m[2].x)) * f32(textureDimensions(shadow_tex).x));
            let off = p + n * min(texel * 1.5, 2.5);
            let h = m * vec4f(off, 1.0);
            let a = max(abs(h.x), abs(h.y));
            if (a >= 0.98 || h.z <= 0.0 || h.z >= 1.0) { continue; }
            let s = wide_shade(k, off, h.xyz, texel, length(vec3f(m[0].z, m[1].z, m[2].z)));
            let out = smoothstep(0.86, 0.98, a);
            sum += left * (1.0 - out) * s.x;
            high += left * (1.0 - out) * s.y;
            left *= out;
            if (left < 0.01) { break; }
        }
        sum += left;
        if (sum < 0.85) { sum += (1.0 - sum) * flecks(p, high); }
        return sum;
    }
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
