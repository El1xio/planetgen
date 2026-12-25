// Caves and arches of the limestone coasts (up_close). A field of heights has no overhangs: where
// one opens the ground is left out, and a skin of rock is set in the hole (flora.rs, cave and
// tunnel; placed by `dig`, ground_dig.wgsl). An arch is a passage right through a point of land:
// what stays over it is the land itself.

struct Cave {
    at: vec4f,    // middle of the mouth, at sea level, in the frame; height of the vault, metres
    way: vec4f,   // into the rock (x, z); length, in heights; 1: open at the other end
}
const CAVES: u32 = 48u;
// Length of a cave with a bottom, in heights.
const CAVE_LONG: f32 = 3.0;

// Half-width and height of the vault `z` heights in (the same as in flora.rs).
fn cave_section(c: Cave, z: f32) -> vec2f {
    if (c.way.w > 0.5) {
        let t = z / c.way.z;
        return vec2f(0.56 + 0.07 * sin(t * 9.0 + 1.0), 0.96 + 0.06 * sin(t * 7.0));
    }
    let t = clamp(z / CAVE_LONG, 0.0, 1.0);
    let shut = sqrt(max(1.0 - pow(t, 5.0), 0.0));
    return vec2f((0.62 - 0.22 * t + 0.10 * sin(z * 2.6 + 1.0)) * shut, (1.0 - 0.42 * t + 0.08 * sin(z * 3.7)) * shut);
}

// How much of the day reaches `z` heights in.
fn cave_open(c: Cave, z: f32) -> f32 {
    if (c.way.w > 0.5) { return 1.0 - 0.45 * sin(clamp(z / c.way.z, 0.0, 1.0) * PI); }
    return exp(-max(z, 0.0) * 0.85);
}

// Where a point lies in a cave. x: how far in, in heights; y: 0 in the middle to 1 on the wall
// (more: outside).
fn in_cave(c: Cave, p: vec3f, h: f32) -> vec2f {
    let o = (p.xz - c.at.xz) / c.at.w;
    let z = dot(o, c.way.xy);
    let x = dot(o, vec2f(-c.way.y, c.way.x));
    let past = select(0.0, 0.6, c.way.w > 0.5);
    if (z < -0.6 || z > c.way.z + past || abs(x) > 0.8) { return vec2f(z, 9.0); }
    let s = max(cave_section(c, z), vec2f(1e-3));
    let k = pow(abs(x) / s.x, 2.4) + pow(max(h / c.at.w, 0.0) / s.y, 2.4);
    return vec2f(z, pow(k, 1.0 / 2.4));
}
