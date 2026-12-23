// Colours of the plants of the worlds of one flora (Preset::biota).

// Leaves, blossom, caps or fronds of a kind (rank in flora.rs `slots`), `tint` 0..1 for the
// plant, `tone` the colour of the place from above.
fn mono_leaf(b: i32, kind: i32, tint: f32, tone: vec3f) -> vec3f {
    if (b >= ATOLLS) { return tropic_leaf(b, kind, tint, tone); }
    if (b >= CASCADE) { return ocean_leaf(b, kind, tint, tone); }
    let own = fract(tint * 7.31);
    var c = G.wood.rgb;
    var k = 0.45;
    switch (b) {
        case RETINAL: {
            c = mix(G.wood.rgb * 0.55, mix(G.dry.rgb, G.wood.rgb, 0.45), own * own);
            c = mix(c, vec3f(0.28, 0.03, 0.05), step(0.8, fract(tint * 3.3)) * 0.7);
            if (kind == 7 || kind == 4) { c = mix(G.dry.rgb, G.wood.rgb, 0.4); }
        }
        case WOODED: {
            c = mix(G.wood.rgb, vec3f(0.06, 0.10, 0.03), 0.4);
            if (kind == 0) { c *= vec3f(0.55, 0.68, 0.72); }
            if (kind == 1) { c = mix(c, vec3f(0.13, 0.17, 0.035), own * 0.7); }
            if (kind == 6) { c = vec3f(0.085, 0.14, 0.03); }
        }
        case LAKES: {
            c = mix(G.wood.rgb, vec3f(0.07, 0.10, 0.04), 0.5);
            if (kind == 0) { c *= vec3f(0.6, 0.7, 0.75); }
            if (kind == 1) { c = mix(vec3f(0.16, 0.19, 0.05), vec3f(0.27, 0.21, 0.05), own); }
            if (kind == 2) { c = mix(vec3f(0.21, 0.20, 0.08), vec3f(0.30, 0.24, 0.12), own); k = 0.2; }
        }
        case MILD: {
            c = mix(G.wood.rgb, vec3f(0.09, 0.12, 0.04), 0.5);
            if (kind == 0) { c *= 0.75; }
            if (kind == 3) { c = vec3f(0.19, 0.21, 0.145); k = 0.25; }
            if (kind == 6) { c = mix(vec3f(0.33, 0.22, 0.42), vec3f(0.45, 0.36, 0.12), step(0.5, own)); k = 0.15; }
        }
        case FUNGAL: {
            // Three families of caps.
            c = mix(vec3f(0.55, 0.46, 0.40), G.wood.rgb * 1.25, smoothstep(0.3, 0.5, own));
            c = mix(c, vec3f(0.42, 0.13, 0.06), smoothstep(0.72, 0.82, own));
            if (kind == 3) { c = mix(vec3f(0.60, 0.34, 0.16), vec3f(0.42, 0.22, 0.40), own); }
            if (kind == 4) { c = vec3f(0.58, 0.52, 0.45); }
            k = 0.22;
        }
        case SAKURA: {
            // White, pink and rose, side by side.
            c = mix(vec3f(0.80, 0.62, 0.64), mix(G.dry.rgb, G.wood.rgb, 0.45), smoothstep(0.15, 0.95, own));
            k = 0.3;
            if (kind == 0) { c = vec3f(0.045, 0.075, 0.04); k = 0.08; }
            if (kind == 3) { c = vec3f(0.11, 0.15, 0.045); k = 0.12; }
            if (kind == 4) { c = mix(vec3f(0.10, 0.14, 0.05), G.wood.rgb, step(0.45, own) * 0.8); k = 0.15; }
            if (kind == 7) { c = vec3f(0.10, 0.15, 0.045); k = 0.15; }
        }
        case MOSSY: {
            c = mix(G.wood.rgb * 0.7, G.dry.rgb * 0.75, own);
            c = mix(c, vec3f(0.23, 0.10, 0.04), step(0.9, own) * 0.8);
            k = 0.5;
        }
        case MARSH: {
            c = mix(G.wood.rgb, vec3f(0.07, 0.085, 0.035), 0.6);
            if (kind == 1) { c = mix(vec3f(0.20, 0.19, 0.075), vec3f(0.31, 0.24, 0.12), own); k = 0.2; }
            if (kind == 2) { c = vec3f(0.12, 0.145, 0.06); }
        }
        case CAROTENE: {
            c = mix(vec3f(0.50, 0.28, 0.045), vec3f(0.44, 0.13, 0.025), smoothstep(0.2, 0.7, own));
            c = mix(c, vec3f(0.24, 0.045, 0.02), smoothstep(0.75, 0.9, own));
            if (kind == 0) { c = mix(vec3f(0.36, 0.19, 0.03), vec3f(0.11, 0.095, 0.03), step(0.7, own)); }
            if (kind == 7) { c = vec3f(0.30, 0.13, 0.035); }
            k = 0.28;
        }
        case GIANT: {
            c = mix(G.wood.rgb * 1.3, vec3f(0.045, 0.085, 0.025), 0.45);
            if (kind == 2) { c = mix(c, vec3f(0.10, 0.145, 0.03), own * 0.7); }
            if (kind == 0) { c *= vec3f(0.6, 0.72, 0.76); }
            if (kind == 6) { c = vec3f(0.075, 0.15, 0.03); }
        }
        default: { c = mix(G.wood.rgb, vec3f(0.17, 0.15, 0.07), 0.6); }
    }
    return mix(c, tone, k);
}

// Bark, or what has become of it. `q` in metres on the plant.
fn mono_wood(b: i32, kind: i32, tint: f32, q: vec3f, fp: f32) -> vec3f {
    let grain = noised(vec3f(q.x * 2.2, q.y * 0.5, q.z * 2.2) + tint * 41.0, 1024).x * smoothstep(1.2, 0.2, fp);
    if (b >= ATOLLS) { return tropic_wood(b, kind, q) * (1.0 + 0.9 * grain); }
    if (b >= CASCADE) { return ocean_wood(b, kind, grain, q) * (1.0 + 0.9 * grain); }
    var c = vec3f(0.13, 0.095, 0.065);
    switch (b) {
        case RETINAL: { c = mix(vec3f(0.24, 0.05, 0.055), vec3f(0.15, 0.03, 0.05), tint); }
        case LAKES: { if (kind == 1) { c = vec3f(0.46, 0.44, 0.40); } }
        case MOSSY: { c = mix(vec3f(0.09, 0.075, 0.05), G.wood.rgb * 0.7, smoothstep(-0.15, 0.2, grain)); }
        case SAKURA: { c = vec3f(0.075, 0.05, 0.045); }
        case MARSH: { c = vec3f(0.15, 0.13, 0.11); }
        case PETRIFIED: {
            // Agate: each trunk filled in turn by other minerals, in bands.
            let n = noised(q * 0.55 + tint * 31.0, 1024).x;
            let t = fract(tint * 5.7 + n * 0.9 + q.y * 0.05);
            c = mix(vec3f(0.36, 0.10, 0.045), vec3f(0.50, 0.28, 0.10), smoothstep(0.1, 0.35, t));
            c = mix(c, vec3f(0.60, 0.54, 0.45), smoothstep(0.42, 0.55, t));
            c = mix(c, vec3f(0.24, 0.15, 0.17), smoothstep(0.66, 0.74, t));
            c = mix(c, vec3f(0.20, 0.19, 0.14), smoothstep(0.86, 0.95, t));
            c *= 1.25;
        }
        default: {}
    }
    if (kind == 3 && (b == WOODED || b == LAKES || b == MARSH)) { c = vec3f(0.27, 0.25, 0.22); }
    return c * (1.0 + 0.9 * grain);
}
