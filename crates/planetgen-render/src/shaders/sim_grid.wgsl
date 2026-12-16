// Grid helpers shared by the stateful atmosphere's passes (sim.wgsl, sim_lag.wgsl): cells of
// the cube faces, and seamless reads of a state anywhere on the sphere.

// Cube face (x) and face coordinates (yz, -1..1) of a direction: the inverse of face_dir.
fn cube_coords(d: vec3f) -> vec3f {
    let a = abs(d);
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { return vec3f(0.0, -d.z / a.x, -d.y / a.x); }
        return vec3f(1.0, d.z / a.x, -d.y / a.x);
    }
    if (a.y >= a.z) {
        if (d.y > 0.0) { return vec3f(2.0, d.x / a.y, d.z / a.y); }
        return vec3f(3.0, d.x / a.y, -d.z / a.y);
    }
    if (d.z > 0.0) { return vec3f(4.0, d.x / a.z, -d.y / a.z); }
    return vec3f(5.0, -d.x / a.z, -d.y / a.z);
}

// One cell of a face, by index; indices past the face's edge are looked up on the
// neighbouring face (the direction of that cell centre, carried over the edge), so the grid
// has no seams.
fn tap(tex: texture_2d_array<f32>, face: i32, x: i32, y: i32, n: i32) -> vec4f {
    return tap_in(tex, 0, face, x, y, n);
}

// The same in the layers from `base` on (arrays holding several fields of six faces).
fn tap_in(tex: texture_2d_array<f32>, base: i32, face: i32, x: i32, y: i32, n: i32) -> vec4f {
    if (x >= 0 && y >= 0 && x < n && y < n) {
        return textureLoad(tex, vec2i(x, y), base + face, 0);
    }
    let a = (f32(x) + 0.5) / f32(n) * 2.0 - 1.0;
    let b = (f32(y) + 0.5) / f32(n) * 2.0 - 1.0;
    var d: vec3f;
    switch face {
        case 0: { d = vec3f(1.0, -b, -a); }
        case 1: { d = vec3f(-1.0, -b, a); }
        case 2: { d = vec3f(a, 1.0, b); }
        case 3: { d = vec3f(a, -1.0, -b); }
        case 4: { d = vec3f(a, -b, 1.0); }
        default: { d = vec3f(-a, -b, -1.0); }
    }
    // Interpolated on the neighbouring face too (a nearest read there leaves a kink at every
    // edge, which sends ripples along the grid).
    let fc = cube_coords(normalize(d));
    let f2 = i32(fc.x);
    let p = (fc.yz * 0.5 + 0.5) * f32(n) - 0.5;
    let p0 = floor(p);
    let f = clamp(p - p0, vec2f(0.0), vec2f(1.0));
    let x0 = clamp(i32(p0.x), 0, n - 1);
    let y0 = clamp(i32(p0.y), 0, n - 1);
    let x1 = clamp(i32(p0.x) + 1, 0, n - 1);
    let y1 = clamp(i32(p0.y) + 1, 0, n - 1);
    let t00 = textureLoad(tex, vec2i(x0, y0), base + f2, 0);
    let t10 = textureLoad(tex, vec2i(x1, y0), base + f2, 0);
    let t01 = textureLoad(tex, vec2i(x0, y1), base + f2, 0);
    let t11 = textureLoad(tex, vec2i(x1, y1), base + f2, 0);
    return mix(mix(t00, t10, f.x), mix(t01, t11, f.x), f.y);
}

// Bilinear read of a state at any direction, seamless across the faces.
fn load_at(tex: texture_2d_array<f32>, d: vec3f) -> vec4f {
    return load_in(tex, 0, d);
}

fn load_in(tex: texture_2d_array<f32>, base: i32, d: vec3f) -> vec4f {
    let n = i32(textureDimensions(tex).x);
    let fc = cube_coords(d);
    let face = i32(fc.x);
    let p = (fc.yz * 0.5 + 0.5) * f32(n) - 0.5;
    let p0 = floor(p);
    let f = p - p0;
    let x0 = i32(p0.x);
    let y0 = i32(p0.y);
    let a = tap_in(tex, base, face, x0, y0, n);
    let b = tap_in(tex, base, face, x0 + 1, y0, n);
    let c = tap_in(tex, base, face, x0, y0 + 1, n);
    let e = tap_in(tex, base, face, x0 + 1, y0 + 1, n);
    return mix(mix(a, b, f.x), mix(c, e, f.x), f.y);
}

fn cell_dir(id: vec3u, n: u32) -> vec3f {
    return face_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
}
