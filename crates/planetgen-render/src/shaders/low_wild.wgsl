// The light that does not reach the foot of what grows and lies on the ground (finish_wild.rs), worked
// out on half the picture and brought back to its size by the distances. Appended to
// low_composite.wgsl on the worlds without cities.

@group(1) @binding(4) var wild_open: texture_2d<f32>;
@group(1) @binding(5) var wild_deep: texture_2d<f32>;

// Whether something close by stands between a pixel and the sun, out of the distances of the
// picture: grass, leaves and pebbles, too small for the maps of the shadows. ndc: of its middle;
// t: tangents of the half-angles; d: its distance, metres. 0: nothing does.
fn touched(px: vec2i, ndc: vec2f, d: f32) -> f32 {
    let l = normalize(u.sun.xyz);
    let mus = dot(normalize(u.cam.xyz), l);
    let show = smoothstep(90.0, 45.0, d) * smoothstep(-0.02, 0.06, mus);
    if (show <= 0.0) { return 0.0; }
    let far = u.inv_view_proj * vec4f(ndc.x, -ndc.y, 1.0, 1.0);
    let at = normalize(far.xyz / far.w - u.cam.xyz) * d;
    let long = clamp(d * 0.07, 0.10, 1.6);
    // (Places relative to the eye: the planet is too large for them otherwise.)
    let a = u.view_proj * vec4f(at, 0.0);
    let b = u.view_proj * vec4f(l * long, 0.0);
    let g = fract(52.9829189 * fract(dot(vec2f(px), vec2f(0.06711056, 0.00583715))) + low_u.jitter.z * 0.61803399);
    let slack = d * 0.0035 + 0.002;
    var hit = 0.0;
    for (var i = 0; i < 9; i++) {
        let f = (f32(i) + 0.25 + 0.75 * g) / 9.0;
        let s = f * f;
        let c = a + b * s;
        if (c.w <= 0.0) { break; }
        let q = c.xy / c.w;
        if (any(abs(q) >= vec2f(1.0))) { break; }
        let to = vec2i((vec2f(q.x, -q.y) * 0.5 + 0.5) * u.screen.xy + low_u.jitter.xy);
        if (all(to == px)) { continue; }
        let z = textureLoad(hdr_tex, to, 0).a * 1000.0;
        if (z <= 0.0) { continue; }
        let over = length(at + l * long * s) - z;
        // (Thin things: what passes well behind them is not hidden.)
        if (over > slack && over < 0.06 + long * 0.35) { hit = max(hit, 1.0 - 0.75 * f * f); }
    }
    return hit * show;
}

// How much of its light a pixel keeps. d: its distance, kilometres; c: its colour.
fn shut_at(px: vec2i, d: f32, c: vec3f) -> vec3f {
    if (d <= 0.0) { return vec3f(1.0); }
    let far = smoothstep(0.12, 0.40, d);
    var near_ = vec3f(1.0);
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
        let sunny = smoothstep(0.012, 0.050, luma3(c) / max(e, 1e-4));
        // (A meadow is all hollows: only what is more shut in than its blades are goes dark.)
        let v = min(open * 1.18, 1.0);
        // What a hollow does not get from the sky its sides send it, of their own colour: pale ones
        // stay bright, coloured ones glow (Jimenez et al. 2016).
        let tone = clamp(c / max(max(c.r, max(c.g, c.b)), 1e-6), vec3f(0.0), vec3f(1.0)) * mix(0.30, 0.62, smoothstep(0.02, 0.20, luma3(c) / max(e, 1e-4)));
        let kept = clamp(max(vec3f(v), ((v * (2.0404 * tone - 0.3324) + (0.6417 - 4.7951 * tone)) * v + (2.7552 * tone + 0.6903)) * v), vec3f(0.03), vec3f(1.0));
        near_ = mix(kept, mix(vec3f(1.0), kept, 0.34), sunny);
        let hit = touched(px, ndc, d * 1000.0);
        near_ *= 1.0 - hit * mix(0.10, 0.70, sunny) * mix(vec3f(1.0), vec3f(1.0, 0.97, 0.90), sunny);
    }
    // Far off, the wider hollows of the land.
    if (far <= 0.0) { return near_; }
    return mix(near_, vec3f(hollows(px, d)), far);
}
