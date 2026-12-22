
// Reads of the coarse fields for the patches of the ground view. GPUs blend texels in 256 steps:
// on fields whose texels are ten kilometres wide, stairs forty metres long, that would show as
// terraces on the hills and teeth along the banks. Here the blend is worked out in full.
fn exact_cube(t: texture_cube<f32>, s: sampler, d: vec3f, lod: f32) -> vec4f {
    let a = abs(d);
    var face = 0u;
    var ab: vec2f;
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { face = 0u; ab = vec2f(-d.z, -d.y) / a.x; } else { face = 1u; ab = vec2f(d.z, -d.y) / a.x; }
    } else if (a.y >= a.z) {
        if (d.y > 0.0) { face = 2u; ab = vec2f(d.x, d.z) / a.y; } else { face = 3u; ab = vec2f(d.x, -d.z) / a.y; }
    } else {
        if (d.z > 0.0) { face = 4u; ab = vec2f(d.x, -d.y) / a.z; } else { face = 5u; ab = vec2f(-d.x, -d.y) / a.z; }
    }
    let n = f32(textureDimensions(t).x);
    let q = (ab * 0.5 + 0.5) * n - 0.5;
    let i = floor(q);
    // Across the edges of the cube, the GPU finds the neighbours.
    if (any(i < vec2f(0.0)) || any(i > vec2f(n - 2.0))) { return textureSampleLevel(t, s, d, lod); }
    let f = q - i;
    // From the very middle of the four texels, so that these are the ones read.
    let c = face_dir(face, (i + 1.0) / n);
    let w = vec4f((1.0 - f.x) * f.y, f.x * f.y, f.x * (1.0 - f.y), (1.0 - f.x) * (1.0 - f.y));
    return vec4f(dot(textureGather(0, t, s, c), w), dot(textureGather(1, t, s, c), w), dot(textureGather(2, t, s, c), w), dot(textureGather(3, t, s, c), w));
}

// Heights between the texels of the patch: the nearest one would hatch the slopes.
fn height_between(d: vec3f) -> f32 {
    let f = field_uv(d);
    let n = vec2<i32>(textureDimensions(height_in).xy);
    let q = clamp(f.xy, vec2f(0.0), vec2f(1.0)) * vec2f(n) - 0.5;
    let i = vec2<i32>(floor(q));
    let w = fract(q);
    let a = clamp(i, vec2<i32>(0), n - 1);
    let b = clamp(i + 1, vec2<i32>(0), n - 1);
    let l = i32(f.z);
    return mix(mix(textureLoad(height_in, a, l, 0).r, textureLoad(height_in, vec2<i32>(b.x, a.y), l, 0).r, w.x),
        mix(textureLoad(height_in, vec2<i32>(a.x, b.y), l, 0).r, textureLoad(height_in, b, l, 0).r, w.x), w.y);
}

// Eighty metres on the Earth.
const GROUND_STEP: f32 = 1.25e-5;

// The normal shading_point would give, from the heights alone: adding them to the direction
// first loses most of their digits.
fn ground_normal(d: vec3f, t1: vec3f, t2: vec3f, eps: f32) -> vec3f {
    let sea = g.v[3].x;
    let k = g.v[2].w * g.v[3].w / (2.0 * eps);
    let gx = max(height_between(normalize(d + t1 * eps)) - sea, 0.0) - max(height_between(normalize(d - t1 * eps)) - sea, 0.0);
    let gy = max(height_between(normalize(d + t2 * eps)) - sea, 0.0) - max(height_between(normalize(d - t2 * eps)) - sea, 0.0);
    return normalize(d - (t1 * gx + t2 * gy) * k);
}
