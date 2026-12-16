// Cloud calibration: the raw weather field at evenly spread points of the sphere (a
// Fibonacci lattice, so every sample stands for the same area). Sorted on the CPU, they give
// the threshold that leaves exactly the wanted share of the surface under cloud.

@group(1) @binding(0) var<storage, read_write> samples: array<f32>;

@compute @workgroup_size(64, 1, 1)
fn calibrate_main(@builtin(global_invocation_id) id: vec3u) {
    let n = arrayLength(&samples);
    let k = id.x;
    if (k >= n) { return; }
    let y = 1.0 - 2.0 * (f32(k) + 0.5) / f32(n);
    let r = sqrt(max(0.0, 1.0 - y * y));
    let a = 2.39996323 * f32(k);
    samples[k] = weather_raw(vec3f(r * cos(a), y, r * sin(a)), 0.0).x;
}
