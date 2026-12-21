// Erosion simulated on the whole cube-sphere, coarse to fine.
//
// Rain gathers downhill (drainage area, shared between every lower neighbour) and cuts the
// ground in proportion to the water and the slope (stream power law); the rock rises back
// towards the relief it started from, hollows fill with sediment and steep faces crumble.
// Each iteration moves the water one cell on, so the drainage settles while the relief
// changes; coarse grids settle the great valleys first and hand them to the next, finer one.
// Concatenated after noise.wgsl (face_dir).

struct Erode {
    // x: cells per face, y: sea level, z: 1 if there is a sea to drain to, w: cutting power
    a: vec4f,
    // x: rise back per step, y: smoothing per step, z: steepest slope that holds, w: filling
    b: vec4f,
}

@group(0) @binding(0) var<uniform> e: Erode;
// The relief before erosion, on this grid, and the tilt of the layers under it.
@group(0) @binding(1) var base_tex: texture_2d_array<f32>;
// State: height, drainage area (steradians), sum of the outflow weights and height of the step
// before (the two go together: every cell shares out exactly what it holds).
@group(0) @binding(2) var state_in: texture_2d_array<f32>;
@group(0) @binding(3) var state_out: texture_storage_2d_array<rgba32float, write>;
// prolong: the coarser grid's relief before erosion.
@group(0) @binding(4) var coarse_base: texture_2d_array<f32>;
// finish: what the planet's passes read.
@group(0) @binding(5) var sim_out: texture_storage_2d_array<rgba16float, write>;
@group(0) @binding(6) var slope_out: texture_storage_2d_array<rgba16float, write>;

const FLOW_POWER: f32 = 2.0;
// Thickness of the crust's layers (geology.wgsl colours the same ones).
const LAYER: f32 = 0.02;

// How fast water cuts layer z: hard ones hold as benches and cliffs over the soft ones.
fn softness(z: f32) -> f32 {
    let k = floor(z);
    let a = fract(sin(k * 12.9898) * 43758.547);
    let b = fract(sin((k + 1.0) * 12.9898) * 43758.547);
    let r = mix(a, b, smoothstep(0.8, 1.0, z - k));
    return mix(0.12, 2.0, r * r);
}

fn cube_uv(d: vec3f) -> vec3f {
    let a = abs(d);
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { return vec3f(-d.z / a.x, -d.y / a.x, 0.0); }
        return vec3f(d.z / a.x, -d.y / a.x, 1.0);
    }
    if (a.y >= a.z) {
        if (d.y > 0.0) { return vec3f(d.x / a.y, d.z / a.y, 2.0); }
        return vec3f(d.x / a.y, -d.z / a.y, 3.0);
    }
    if (d.z > 0.0) { return vec3f(d.x / a.z, -d.y / a.z, 4.0); }
    return vec3f(-d.x / a.z, -d.y / a.z, 5.0);
}

// The cell at index p of a face; past its edges, the cell of the face next to it.
fn wrap(p: vec2i, face: i32, n: i32) -> vec3i {
    if (p.x >= 0 && p.y >= 0 && p.x < n && p.y < n) { return vec3i(p, face); }
    let c = cube_uv(face_dir(u32(face), (vec2f(p) + 0.5) / f32(n)));
    let q = vec2i(floor((c.xy * 0.5 + 0.5) * f32(n)));
    return vec3i(clamp(q, vec2i(0), vec2i(n - 1)), i32(c.z));
}

// Position on the face's plane (-1..1); the face lies at distance 1.
fn plane(p: vec2i, n: i32) -> vec2f { return (vec2f(p) + 0.5) / f32(n) * 2.0 - 1.0; }

// Angle spanned by a step `s` on the plane at `q`: cells shrink towards the corners.
fn span(q: vec2f, s: vec2f) -> f32 {
    let r = 1.0 + dot(q, q);
    let t = dot(q, s);
    return sqrt(max(dot(s, s) * r - t * t, 1e-20)) / r;
}

fn cell_area(q: vec2f, n: f32) -> f32 {
    let r = 1.0 + dot(q, q);
    return 4.0 / (n * n) / (r * sqrt(r));
}

fn is_sea(h: f32) -> bool { return e.a.z > 0.5 && h <= e.a.y; }

@compute @workgroup_size(8, 8, 1)
fn start(@builtin(global_invocation_id) id: vec3u) {
    let n = i32(e.a.x);
    let p = vec2i(id.xy);
    if (p.x >= n || p.y >= n) { return; }
    let h = textureLoad(base_tex, p, i32(id.z), 0).r;
    textureStore(state_out, p, i32(id.z), vec4f(h, cell_area(plane(p, n), f32(n)), 0.0, h));
}

// From a grid half as fine: the finer relief, with what erosion did to the coarser one.
@compute @workgroup_size(8, 8, 1)
fn prolong(@builtin(global_invocation_id) id: vec3u) {
    let n = i32(e.a.x);
    let p = vec2i(id.xy);
    if (p.x >= n || p.y >= n) { return; }
    let face = i32(id.z);
    let m = n / 2;
    let q = (vec2f(p) + 0.5) * 0.5 - 0.5;
    let q0 = vec2i(floor(q));
    let f = q - floor(q);
    var dh = 0.0;
    var ar = 0.0;
    for (var k = 0; k < 4; k++) {
        let o = vec2i(k & 1, k >> 1);
        let c = wrap(q0 + o, face, m);
        let w = mix(1.0 - f.x, f.x, f32(o.x)) * mix(1.0 - f.y, f.y, f32(o.y));
        let s = textureLoad(state_in, c.xy, c.z, 0);
        dh += w * (s.x - textureLoad(coarse_base, c.xy, c.z, 0).r);
        ar += w * s.y;
    }
    let h0 = textureLoad(base_tex, p, face, 0).r;
    var h = h0 + dh;
    if (is_sea(h0)) { h = h0; } else if (e.a.z > 0.5) { h = max(h, e.a.y + 1e-5); }
    textureStore(state_out, p, face, vec4f(h, max(ar * 0.5, cell_area(plane(p, n), f32(n))), 0.0, h));
}

@compute @workgroup_size(8, 8, 1)
fn step_main(@builtin(global_invocation_id) id: vec3u) {
    let n = i32(e.a.x);
    let p = vec2i(id.xy);
    if (p.x >= n || p.y >= n) { return; }
    let face = i32(id.z);
    let s = textureLoad(state_in, p, face, 0);
    let rock = textureLoad(base_tex, p, face, 0);
    let h0 = rock.r;
    let q = plane(p, n);
    let cell = 2.0 / f32(n);
    var area = cell_area(q, f32(n));
    var sum = 0.0;
    var best = 0.0;
    var hr = s.x;
    var dr = 1.0;
    var low = 1e9;
    var mean = 0.0;
    var hold = 1e9;
    for (var j = -1; j <= 1; j++) {
        for (var i = -1; i <= 1; i++) {
            if (i == 0 && j == 0) { continue; }
            let o = vec2i(i, j);
            let c = wrap(p + o, face, n);
            let t = textureLoad(state_in, c.xy, c.z, 0);
            let l = span(q + vec2f(o) * cell * 0.5, vec2f(o) * cell);
            // Where the water goes from here.
            let down = (s.x - t.x) / l;
            if (down > 0.0) {
                sum += pow(down, FLOW_POWER);
                if (down > best) { best = down; hr = t.x; dr = l; }
            }
            // What comes in from this neighbour: its share, from the heights it was split on.
            let into = (t.w - s.w) / l;
            if (into > 0.0 && t.z > 0.0) {
                area += t.y * min(pow(into, FLOW_POWER) / t.z, 1.0);
            }
            low = min(low, t.x);
            mean += t.x * select(1.0, 0.70710678, i != 0 && j != 0);
            hold = min(hold, t.x + e.b.z * l);
        }
    }
    mean /= 4.0 + 4.0 * 0.70710678;
    if (is_sea(h0)) {
        textureStore(state_out, p, face, vec4f(h0, area, sum, s.x));
        return;
    }
    var h = s.x;
    if (best > 0.0) {
        // Implicit step towards the cell the water leaves by: stable whatever the power.
        let f = e.a.w * softness((s.x + rock.g) / LAYER) * sqrt(area) / dr;
        h = (h + f * hr) / (1.0 + f);
    } else {
        // A closed hollow silts up.
        h = mix(h, low + 1e-6, e.b.w);
    }
    h += e.b.x * (h0 - h);
    h += e.b.y * (mean - h);
    if (h > hold) { h = mix(h, hold, 0.5); }
    if (e.a.z > 0.5) { h = max(h, e.a.y + 1e-5); }
    textureStore(state_out, p, face, vec4f(h, area, sum, s.x));
}

// What the planet's passes read, as cube textures:
//   sim_out  : change of height, drainage area (log2, in cells of a 1024 grid), hollowness
//              over a few cells (> 0 in valleys), height filled in
//   slope_out: gradient of the eroded relief (tangent vector, per radian), its height
@compute @workgroup_size(8, 8, 1)
fn finish(@builtin(global_invocation_id) id: vec3u) {
    let n = i32(e.a.x);
    let p = vec2i(id.xy);
    if (p.x >= n || p.y >= n) { return; }
    let face = i32(id.z);
    let s = textureLoad(state_in, p, face, 0);
    let h0 = textureLoad(base_tex, p, face, 0).r;
    let d = face_dir(u32(face), (vec2f(p) + 0.5) / f32(n));
    var gr = vec3f(0.0);
    var wide = 0.0;
    for (var k = 0; k < 4; k++) {
        let o = array<vec2i, 4>(vec2i(1, 0), vec2i(-1, 0), vec2i(0, 1), vec2i(0, -1))[k];
        let c = wrap(p + o, face, n);
        let v = face_dir(u32(face), (vec2f(p + o) + 0.5) / f32(n)) - d;
        gr += v / max(dot(v, v), 1e-12) * textureLoad(state_in, c.xy, c.z, 0).x * 0.5;
        let c4 = wrap(p + o * 4, face, n);
        wide += textureLoad(state_in, c4.xy, c4.z, 0).x * 0.25;
    }
    gr -= d * dot(gr, d);
    let cells = s.y / (4.0 / (1024.0 * 1024.0));
    textureStore(sim_out, p, face, vec4f(s.x - h0, log2(max(cells, 1e-3)), wide - s.x, max(s.x - h0, 0.0)));
    textureStore(slope_out, p, face, vec4f(gr, s.x));
}
