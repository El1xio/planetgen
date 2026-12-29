// The light that does not reach the foot of what grows and lies on the ground (finish_wild.rs), worked
// out on half the picture and brought back to its size by the distances. Appended to
// low_composite.wgsl on the worlds without cities.

@group(1) @binding(4) var wild_open: texture_2d<f32>;
@group(1) @binding(5) var wild_deep: texture_2d<f32>;

// How much of its light a pixel keeps. d: its distance, kilometres; c: its colour.
fn shut_at(px: vec2i, d: f32, c: vec3f) -> f32 {
    if (d <= 0.0) { return 1.0; }
    let far = smoothstep(0.12, 0.40, d);
    var near_ = 1.0;
    if (far < 1.0) {
        let hi = vec2i(textureDimensions(wild_open)) - 1;
        // Metres ahead, not along the ray, as the distances are kept.
        let ndc = (vec2f(px) + 0.5 - low_u.jitter.xy) / u.screen.xy * 2.0 - 1.0;
        let t = u.screen.z * u.screen.y * 0.5;
        let z = d * 1000.0 / length(vec3f(ndc.x * t * u.screen.x / u.screen.y, ndc.y * t, 1.0));
        let q = (vec2f(px) - 0.5) * 0.5;
        let f = fract(q);
        var sum = 0.0;
        var weight = 0.0;
        for (var k = 0; k < 4; k++) {
            let s = vec2i(k & 1, k >> 1u);
            let at = clamp(vec2i(floor(q)) + s, vec2i(0), hi);
            let zq = textureLoad(wild_deep, at, 0).r;
            let off = abs(zq - z) / min(zq, z);
            let b = mix(1.0 - f, f, vec2f(s));
            let w = (b.x * b.y + 0.02) * (exp(-off * off * 900.0) + 1e-5);
            sum += w * textureLoad(wild_open, at, 0).a;
            weight += w;
        }
        let open = clamp(sum / weight, 0.0, 1.0);
        // The sun comes from one side only: what it lights keeps most of its light.
        let e = u.sun.w * luma3(u.sun_color.rgb) * max(dot(normalize(u.cam.xyz), normalize(u.sun.xyz)), 0.0);
        let sunny = smoothstep(0.020, 0.075, luma3(c) / max(e, 1e-4));
        // (A meadow is all hollows: only what is more shut in than its blades are goes dark.)
        let kept = 1.0 - pow(1.0 - min(open * 1.22, 1.0), 1.25) * 0.88;
        near_ = mix(kept, mix(1.0, kept, 0.40), sunny);
    }
    // Far off, the wider hollows of the land.
    if (far <= 0.0) { return near_; }
    return mix(near_, hollows(px, d), far);
}
