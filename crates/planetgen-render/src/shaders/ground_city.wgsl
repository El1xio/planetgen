// The city worlds seen from their streets: the plan. Blocks of 16 cells a side (the cells of the
// plants, 7 metres each at the middle of a face of the planet's cube), streets between them, four
// lots to a block. The fields from orbit say where it is built and what colours it has; what
// stands on each lot is drawn from its number, so that it is the same whenever one comes back.

fn urban() -> bool { return true; }

const BLOCK: i32 = 16;

// Cell under the point q of the tangent plane, counted from the face's own origin: whole, then the rest.
struct At { cell: vec2<i32>, f: vec2f }
fn cell_at(q: vec2f) -> At {
    let v = vec3f(q, 1.0);
    let c = vec2f(dot(G.lot_a.xyz, v), dot(G.lot_b.xyz, v)) / dot(G.lot_c.xyz, v);
    let i = floor(c);
    return At(G.cell.xy + vec2<i32>(i), c - i);
}
// Side of a cell here, metres.
fn cell_side() -> f32 { return 7.0 * sqrt(G.cell_c.w); }

fn lot_hash(c: vec2<i32>, salt: u32) -> vec4f {
    var v = vec4u(bitcast<u32>(c.x), bitcast<u32>(c.y), u32(G.cell.w), salt);
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}

// What a block is: 0 built, 1 park, 2 square.
fn block_kind(b: vec2<i32>) -> i32 {
    let h = lot_hash(b, 501u);
    let green = 0.05 + 0.50 * G.lot_a.w;
    if (h.x < green) { return 1; }
    if (h.x < green + 0.05) { return 2; }
    return 0;
}

// Where in its block a point is: distance to the middle of the nearest street along each axis, cells.
fn to_street(a: At) -> vec2f {
    let m = vec2f(((a.cell % BLOCK) + BLOCK) % BLOCK) + a.f;
    return min(m, f32(BLOCK) - m);
}

fn block_of(c: vec2<i32>) -> vec2<i32> { return vec2<i32>(floor(vec2f(c) / f32(BLOCK))); }

// Share of the ground with grass on it (the third place of the make-up is the woods').
fn city_make(q: vec2f) -> vec4f {
    let a = cell_at(q);
    let s = to_street(a);
    if (min(s.x, s.y) < 2.1 || block_kind(block_of(a.cell)) != 1) { return vec4f(0.0); }
    // (Paths across.)
    let d = abs(s.x - s.y);
    return vec4f(0.0, 0.85 * smoothstep(0.30, 0.45, d) * smoothstep(0.35, 0.5, abs(min(s.x, s.y) - 5.0)), 0.0, 0.0);
}

// A world built over from pole to pole has no sea: its lowest streets lie just above it.
fn city_floor(h: f32) -> f32 { return select(h, max(h, 2.0 / G.up.w), G.lot_b.w > 0.5); }

// How high the town goes there, 0 to 1: a few hearts of towers in a sea of houses.
fn heart(p: vec3f) -> f32 {
    let w = 0.75 * wave_at(p + 401.0, 4096.0).x + 0.45 * wave_at(p + 77.0, 1024.0).x + 0.6 * wave_at(p + 19.0, 16384.0).x;
    return smoothstep(-0.18, 0.62, w + 0.25 * (G.lot_c.w - 0.5));
}

fn city_night() -> f32 { return u.city.w * max(1.0 - smoothstep(-0.10, 0.16, G.sun.y), u.city2.w) * u.sun.w; }

// Lawns and leaves: kept green, whatever stands around.
fn city_lawn(lp: vec3f) -> vec3f {
    let c = mix(mix(G.wood.rgb, G.dry.rgb, 0.25), vec3f(0.105, 0.150, 0.045), 0.45);
    return c * (1.0 + 0.35 * wave_at(lp, 64.0).x + 0.25 * wave_at(lp + 5.0, 16.0).x);
}

// 0 where one can stand in a street or a park, 1 on the roadway or where a building may be.
fn city_shut(q: vec2f) -> f32 {
    let a = cell_at(q);
    let s = to_street(a);
    let d = min(s.x, s.y);
    if (d > 2.1 && block_kind(block_of(a.cell)) != 0) { return 0.0; }
    return select(1.0, 0.0, d > 1.45 && d < 1.95);
}
