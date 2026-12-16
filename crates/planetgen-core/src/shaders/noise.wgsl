// 3D simplex noise (Ashima Arts / Stefan Gustavson, MIT), plus fBm and ridged fBm.

fn mod289_3(x: vec3f) -> vec3f { return x - floor(x * (1.0 / 289.0)) * 289.0; }
fn mod289_4(x: vec4f) -> vec4f { return x - floor(x * (1.0 / 289.0)) * 289.0; }
fn permute4(x: vec4f) -> vec4f { return mod289_4(((x * 34.0) + 10.0) * x); }
fn taylor_inv_sqrt4(r: vec4f) -> vec4f { return 1.79284291400159 - 0.85373472095314 * r; }

fn snoise(v: vec3f) -> f32 {
    let C = vec2f(1.0 / 6.0, 1.0 / 3.0);
    let D = vec4f(0.0, 0.5, 1.0, 2.0);

    var i = floor(v + dot(v, C.yyy));
    let x0 = v - i + dot(i, C.xxx);

    let g = step(x0.yzx, x0.xyz);
    let l = 1.0 - g;
    let i1 = min(g.xyz, l.zxy);
    let i2 = max(g.xyz, l.zxy);

    let x1 = x0 - i1 + C.xxx;
    let x2 = x0 - i2 + C.yyy;
    let x3 = x0 - D.yyy;

    i = mod289_3(i);
    let p = permute4(permute4(permute4(
                i.z + vec4f(0.0, i1.z, i2.z, 1.0))
              + i.y + vec4f(0.0, i1.y, i2.y, 1.0))
              + i.x + vec4f(0.0, i1.x, i2.x, 1.0));

    let n_ = 0.142857142857;
    let ns = n_ * D.wyz - D.xzx;

    let j = p - 49.0 * floor(p * ns.z * ns.z);
    let x_ = floor(j * ns.z);
    let y_ = floor(j - 7.0 * x_);

    let x = x_ * ns.x + ns.yyyy;
    let y = y_ * ns.x + ns.yyyy;
    let h = 1.0 - abs(x) - abs(y);

    let b0 = vec4f(x.xy, y.xy);
    let b1 = vec4f(x.zw, y.zw);
    let s0 = floor(b0) * 2.0 + 1.0;
    let s1 = floor(b1) * 2.0 + 1.0;
    let sh = -step(h, vec4f(0.0));

    let a0 = b0.xzyw + s0.xzyw * sh.xxyy;
    let a1 = b1.xzyw + s1.xzyw * sh.zzww;

    var p0 = vec3f(a0.xy, h.x);
    var p1 = vec3f(a0.zw, h.y);
    var p2 = vec3f(a1.xy, h.z);
    var p3 = vec3f(a1.zw, h.w);

    let norm = taylor_inv_sqrt4(vec4f(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
    p0 *= norm.x;
    p1 *= norm.y;
    p2 *= norm.z;
    p3 *= norm.w;

    var m = max(0.5 - vec4f(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), vec4f(0.0));
    m = m * m;
    return 105.0 * dot(m * m, vec4f(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
}

// Each octave is shifted so that octaves don't line up at the origin.
fn octave_shift(i: i32) -> vec3f {
    let f = f32(i);
    return vec3f(f * 1.731, f * 3.117, f * 2.293);
}

// Fractal Brownian motion, normalised to roughly -1..1 (typically -0.6..0.6).
fn fbm(p: vec3f, octaves: i32, lacunarity: f32, gain: f32) -> f32 {
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    for (var i = 0; i < octaves; i++) {
        sum += amp * snoise(p * freq + octave_shift(i));
        norm += amp;
        amp *= gain;
        freq *= lacunarity;
    }
    return sum / max(norm, 1e-6);
}

// Ridged multifractal: sharp crests, detail concentrated on the ridges. Roughly -1..1.
fn ridged(p: vec3f, octaves: i32, lacunarity: f32, gain: f32) -> f32 {
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    var weight = 1.0;
    for (var i = 0; i < octaves; i++) {
        var r = 1.0 - abs(snoise(p * freq + octave_shift(i)));
        r = r * r * weight;
        weight = clamp(r * 1.5, 0.0, 1.0);
        sum += amp * r;
        norm += amp;
        amp *= gain;
        freq *= lacunarity;
    }
    return (sum / max(norm, 1e-6)) * 2.0 - 1.0;
}

// Cube face + uv (0..1, v down) to direction, following the WebGPU cube map convention,
// so that the generated 6-layer textures can be sampled as texture_cube.
fn face_dir(face: u32, uv: vec2f) -> vec3f {
    let a = uv.x * 2.0 - 1.0;
    let b = uv.y * 2.0 - 1.0;
    var d: vec3f;
    switch face {
        case 0u: { d = vec3f(1.0, -b, -a); }
        case 1u: { d = vec3f(-1.0, -b, a); }
        case 2u: { d = vec3f(a, 1.0, b); }
        case 3u: { d = vec3f(a, -1.0, -b); }
        case 4u: { d = vec3f(a, -b, 1.0); }
        default: { d = vec3f(-a, -b, -1.0); }
    }
    return normalize(d);
}

// Band-limited variants: `octaves` may be fractional, the last octave fades in.
// Use with octaves_for() so no octave goes beyond what the texture or pixel can hold,
// which is what keeps the surface from sparkling.
fn octaves_for(base_freq: f32, max_freq: f32, lacunarity: f32, max_octaves: f32) -> f32 {
    if (base_freq >= max_freq) { return 0.0; }
    return min(max_octaves, log2(max_freq / base_freq) / log2(lacunarity) + 1.0);
}

fn fbm_f(p: vec3f, octaves: f32, lacunarity: f32, gain: f32) -> f32 {
    if (octaves <= 0.0) { return 0.0; }
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    let n = i32(ceil(octaves));
    for (var i = 0; i < n; i++) {
        let w = clamp(octaves - f32(i), 0.0, 1.0);
        sum += w * amp * snoise(p * freq + octave_shift(i));
        norm += amp;
        amp *= gain;
        freq *= lacunarity;
    }
    return sum / max(norm, 1e-6);
}

fn ridged_f(p: vec3f, octaves: f32, lacunarity: f32, gain: f32) -> f32 {
    if (octaves <= 0.0) { return 0.0; }
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    var weight = 1.0;
    let n = i32(ceil(octaves));
    for (var i = 0; i < n; i++) {
        let w = clamp(octaves - f32(i), 0.0, 1.0);
        var r = 1.0 - abs(snoise(p * freq + octave_shift(i)));
        r = r * r * weight;
        weight = clamp(r * 1.5, 0.0, 1.0);
        // A fading octave blends towards its mean (~0.5) instead of towards zero.
        sum += amp * mix(0.45 * weight, r, w);
        norm += amp;
        amp *= gain;
        freq *= lacunarity;
    }
    return (sum / max(norm, 1e-6)) * 2.0 - 1.0;
}
