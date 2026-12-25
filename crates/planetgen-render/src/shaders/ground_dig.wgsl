// Sets the caves and the arches along the cliffs (with ground_plants.wgsl): one candidate to a
// square of some hundred metres of the grid of the plants, slid to the nearest shore.

struct CavesW { count: atomic<u32>, pad0: u32, pad1: u32, pad2: u32, list: array<Cave, 48>, claims: array<atomic<u32>, 4096> }
@group(2) @binding(4) var<storage, read_write> caves: CavesW;

// Two in one place would cut each other's walls: each candidate first claims the ground it wants
// (`survey`), then only the strongest claim around is dug (`dig`).
fn claim_slot(c: vec3<i32>) -> u32 {
    let w = vec3<u32>(c) * vec3u(73856093u, 19349663u, 83492791u);
    return (w.x ^ w.y ^ w.z) & 4095u;
}
fn claim_cell(q: vec2f) -> vec3<i32> { return vec3<i32>(floor(lattice(q) / 64.0)); }

struct Plan { ok: bool, q: vec2f, way: vec2f, size: f32, long: f32, through: f32, tone: vec3f, rank: u32 }

fn set_cave(list: u32, p: vec3f, size: f32, way: vec2f, long: f32, through: f32, lit: f32, tone: vec3f) {
    // (Two in the same place would cut each other's walls.)
    let k = atomicAdd(&caves.count, 1u);
    if (k >= CAVES) { return; }
    caves.list[k] = Cave(vec4f(p, size), vec4f(way, long, through));
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    // (The kind goes with the angle: tens.)
    let a = atan2(-way.x, way.y) - 50.0;
    plants[lists[list].x + n] = Plant(vec4f(p, size), vec4f(50.0 + a - floor(a / 6.2831853) * 6.2831853, select(0.3, long, through > 0.5), 0.0, lit), vec4f(tone, 0.0));
}

fn plan(id: vec3u) -> Plan {
    var o: Plan;
    let many = G.cell.z / 16 + 2;
    if (i32(id.x) >= many || i32(id.y) >= many) { return o; }
    let c = (G.cell.xy >> vec2u(4u)) + vec2<i32>(id.xy);
    let r = cell_hash(c * vec2<i32>(7, 13) + vec2<i32>(5, 3));
    if (r.z > 0.90) { return o; }
    let v = vec3f(1.0, vec2f(c * 16 - G.cell.xy) + r.xy * 16.0);
    let q0 = vec2f(dot(G.cell_a.xyz, v), dot(G.cell_b.xyz, v)) / dot(G.cell_c.xyz, v);
    if (distance(q0, G.eye.xz) > 1500.0) { return o; }
    // Down the slope, or up it, to the water's edge.
    var q = q0;
    var b = macro_relief(q);
    for (var i = 0; i < 8; i++) {
        let g2 = dot(b.yz, b.yz);
        if (g2 < 0.004) { return o; }
        var by = b.yz * (b.x - 1.0) / g2;
        by *= min(1.0, 16.0 / max(length(by), 1e-3));
        q -= by;
        b = macro_relief(q);
    }
    if (abs(b.x - 1.0) > 1.5 || distance(q, q0) > 70.0) { return o; }
    let slope = length(b.yz);
    if (slope < 0.75) { return o; }
    let up_ = b.yz / slope;
    let tall = macro_height(q + up_ * 30.0);
    if (tall < 9.0 || macro_relief(q - up_ * 12.0).x > -0.6) { return o; }
    let tone = soil_at(q + up_ * 14.0, 4.0).albedo;
    // The shortest way through to the sea on the other side, if there is one near.
    var best = 1e9;
    var way = up_;
    var crest = 0.0;
    for (var i = 0; i < 9; i++) {
        let a = f32(i - 4) * 0.24;
        let d = vec2f(up_.x * cos(a) - up_.y * sin(a), up_.x * sin(a) + up_.y * cos(a));
        var top = 0.0;
        for (var j = 1; j < 21; j++) {
            let l = f32(j) * 5.0;
            if (l >= best) { break; }
            let h = macro_height(q + d * l);
            if (h <= 0.0) {
                if (top > 9.0 && l > 9.0 && macro_relief(q + d * (l + 12.0)).x < -0.6) { best = l; way = d; crest = top; }
                break;
            }
            top = max(top, h);
        }
    }
    if (best < 100.0) {
        let size = min(crest * 0.62, 30.0);
        // (Wide enough to be an arch rather than a pipe.)
        if (best > size * 4.5) { return o; }
        return Plan(true, q, way, size, best / size, 1.0, tone, 0x80000000u | (u32(r.z * 8388607.0) + 1u));
    }
    if (r.z < 0.36 && tall > 18.0) {
        let size = min(mix(5.0, 19.0, r.w * r.w), tall * 0.55);
        return Plan(true, q - up_ * size * 0.12, up_, size, CAVE_LONG, 0.0, tone, u32(r.z * 8388607.0) + 1u);
    }
    return o;
}

@compute @workgroup_size(8, 8, 1)
fn survey(@builtin(global_invocation_id) id: vec3u) {
    let o = plan(id);
    if (!o.ok) { return; }
    atomicMax(&caves.claims[claim_slot(claim_cell(o.q + o.way * o.size * o.long * 0.5))], o.rank);
}

@compute @workgroup_size(8, 8, 1)
fn dig(@builtin(global_invocation_id) id: vec3u) {
    let o = plan(id);
    if (!o.ok) { return; }
    let c = claim_cell(o.q + o.way * o.size * o.long * 0.5);
    for (var k = 0; k < 27; k++) {
        if (atomicLoad(&caves.claims[claim_slot(c + vec3<i32>(k % 3, (k / 3) % 3, k / 9) - 1)]) > o.rank) { return; }
    }
    set_cave(select(24u, 25u, o.through > 0.5), place(o.q, 0.0), o.size, o.way, o.long, o.through, cloud_shade(o.q), o.tone);
}

// Whether the ground there has been cut away: nothing stands on it.
fn dug(q: vec2f, h: f32) -> bool {
    if (h > 36.0) { return false; }
    let n = min(atomicLoad(&caves.count), CAVES);
    for (var i = 0u; i < n; i++) {
        if (in_cave(caves.list[i], place(q, h), h - 1.0).y < 1.25) { return true; }
    }
    return false;
}

// The floor under the camera when it is in a cave, or low over the water before one; -1 elsewhere.
fn under_vault() -> f32 {
    let at = locate(G.eye.xyz);
    let n = min(atomicLoad(&caves.count), CAVES);
    for (var i = 0u; i < n; i++) {
        let c = caves.list[i];
        let o = (G.eye.xz - c.at.xz) / c.at.w;
        let z = dot(o, c.way.xy);
        let x = abs(dot(o, vec2f(-c.way.y, c.way.x)));
        let s = cave_section(c, max(z, 0.0));
        if (z < -2.2 || z > select(CAVE_LONG * 0.96, c.way.z + 2.2, c.way.w > 0.5) || x > s.x * 0.88 || at.z > c.at.w * s.y * 0.92) { continue; }
        if (c.way.w > 0.5) { return 0.0; }
        // (Its beach: as in flora.rs.)
        return max(c.at.w * (0.56 * smoothstep(0.50, 0.90, z / CAVE_LONG) - 0.50), 0.0);
    }
    return -1.0;
}
