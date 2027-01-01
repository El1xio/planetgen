// The skin of plates on the seas of lava, as in planet.wgsl: how thick it is there, and what it does
// to the colour of what has set. `d`: planet-fixed direction; `footprint`: a pixel, planet radii.
fn lava_skin(d: vec3f, footprint: f32, melt: f32) -> vec2f {
    if (melt <= 0.02) { return vec2f(0.0, 1.0); }
    let w0 = snoise(d * 31.0 + u.seed.zxy);
    let bent = d + 0.0032 * vec3f(snoise(d * 90.0), snoise(d * 90.0 + vec3f(7.3)), snoise(d * 90.0 + vec3f(3.1)));
    var skin = 0.0;
    var size = 48.0;
    for (var i = 0; i < 4; i++) {
        let k = smoothstep(0.30, 0.10, footprint * size);
        if (k <= 0.0) { break; }
        let f = vor(bent * size + u.seed.xyz + vec3f(sim_hours() * 0.004 * f32(i + 1)));
        skin += k * (0.42 - 0.09 * f32(i)) * (smoothstep(0.02, 0.30, f.y - f.x) - 0.5 + 0.5 * (0.45 - f.x));
        size *= 2.7;
    }
    return vec2f(skin * melt, mix(1.0, clamp(1.0 + 0.55 * skin + 0.22 * w0, 0.35, 1.6), melt));
}

// The shades of the relief from high up, as in planet.wgsl (stands_out, relief_shade): what stands out
// from the colours around it, and the hollows, which see less of the sky.
fn hollows(q: vec2f, albedo: vec3f, texel: f32, fp: f32) -> vec3f {
    let kept = watered;
    let c = soil_at(q, max(fp, texel) * 6.06);
    watered = kept;
    let more = clamp((albedo - c.albedo) / max(c.albedo, vec3f(0.02)), vec3f(-0.40), vec3f(0.40));
    let tone = 1.0 + 0.60 * mix(vec3f(dot(more, vec3f(0.30, 0.55, 0.15))), more, 0.35) * smoothstep(0.12, 0.0, c.mat.x);
    let h0 = macro_height(q);
    var shut = 0.0;
    var s = fp * 4.8;
    for (var i = 0; i < 4; i++) {
        var around_ = 0.0;
        for (var k = 0; k < 8; k++) {
            let a = f32(k) * 2.3999632;
            around_ += macro_height(q + vec2f(cos(a), sin(a)) * s * 0.95 * sqrt((f32(k) + 0.5) / 8.0));
        }
        shut += clamp((around_ / 8.0 - h0) / s * 7.0, -0.25, 1.0);
        s *= 3.0;
    }
    return tone * mix(1.0, 1.0 / (1.0 + 0.75 * max(shut, 0.0)) * (1.0 + 0.10 * clamp(-shut, 0.0, 1.0)), 0.55);
}
