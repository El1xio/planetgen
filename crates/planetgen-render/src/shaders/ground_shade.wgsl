// Shadows of the plants, from two maps drawn as the star sees them: near the camera, and wide.

@group(2) @binding(0) var shadow_tex: texture_depth_2d_array;
@group(2) @binding(1) var shadow_samp: sampler_comparison;

fn tree_shade(p: vec3f) -> f32 {
    for (var k = 0; k < 2; k++) {
        let h = G.shadow[k] * vec4f(p, 1.0);
        let a = max(abs(h.x), abs(h.y));
        if (a < 0.97 && h.z > 0.0 && h.z < 1.0) {
            let uv = vec2f(h.x, -h.y) * 0.5 + 0.5;
            let t = 1.0 / f32(textureDimensions(shadow_tex).x);
            var s = 0.0;
            for (var j = 0; j < 9; j++) {
                let o = vec2f(f32(j % 3) - 1.0, f32(j / 3) - 1.0) * t * 1.2;
                s += textureSampleCompareLevel(shadow_tex, shadow_samp, uv + o, k, h.z);
            }
            return mix(s / 9.0, 1.0, select(0.0, smoothstep(0.8, 0.97, a), k == 1));
        }
    }
    return 1.0;
}

