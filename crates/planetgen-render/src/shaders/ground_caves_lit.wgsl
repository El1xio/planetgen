// The caves as the ground, the sea and the stones see them (after ground_caves.wgsl).

struct CavesR { count: u32, pad0: u32, pad1: u32, pad2: u32, list: array<Cave, 48> }
@group(2) @binding(2) var<storage, read> caves: CavesR;

// The cave a point is in: x the day there, 1 at the mouth to 0; y its height (metres; 0: none), z
// how far along its beach, 0 to 1; w: how far it reaches before the mouth, fading, 1 inside. `room`: 1 up to the wall, less short of it.
fn cave_at(p: vec3f, h: f32, room: f32) -> vec4f {
    if (h > 34.0) { return vec4f(0.0); }
    let n = min(caves.count, CAVES);
    for (var i = 0u; i < n; i++) {
        let c = caves.list[i];
        let o = p.xz - c.at.xz;
        if (dot(o, o) > c.at.w * c.at.w * (c.way.z + 1.0) * (c.way.z + 1.0)) { continue; }
        let k = in_cave(c, p, h);
        if (k.y < room) { let before = min(k.x, select(1.0, c.way.z - k.x, c.way.w > 0.5));
            return vec4f(cave_open(c, k.x), c.at.w, smoothstep(0.50, 0.86, k.x / CAVE_LONG) * (1.0 - c.way.w), smoothstep(-0.6, 0.0, before) * smoothstep(1.3, 0.8, k.y)); }
    }
    return vec4f(0.0);
}

// Light in there: the day from the mouth, blue from the water, a net of it dancing on the vault.
// `open`: 1 at the mouth to 0 at the bottom; `h`: metres above the water.
fn cave_light(p: vec3f, n: vec3f, h: f32, open: f32, L: Light) -> vec3f {
    let t = u.cam.w;
    let day = around(n, L) * (pow(open, 1.3) + 0.08);
    let sun = L.sun * max(G.sun.y, 0.1);
    let low = exp(-max(h, 0.0) / 7.0);
    let glow = sun * vec3f(0.070, 0.420, 0.540) * (0.24 + 0.76 * open) * low * (0.65 - 0.35 * n.y);
    let q = G.base.xyz - floor(G.base.xyz / 64.0) * 64.0 + to_fixed(p) + G.t1.xyz * t * 0.25;
    let a = pow(1.0 - min(abs(noised(q / 2.0 + t * 0.06, 32).x) * 2.4, 1.0), 4.0);
    let b = pow(1.0 - min(abs(noised(q + 9.0 - t * 0.09, 64).x) * 2.4, 1.0), 4.0);
    return day + glow + sun * vec3f(0.10, 0.30, 0.34) * (a + 0.5 * b) * 0.32 * open * low;
}
