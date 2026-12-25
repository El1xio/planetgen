// Plants and boulders of the ground view, one candidate per cell of a grid laid on the face
// of the planet's cube: what grows there follows the ground's woods, grass, water and warmth,
// and is the same whenever one comes back.

struct Args { index_count: u32, count: atomic<u32>, first: u32, base: i32, start: u32 }
struct Plant { at: vec4f, look: vec4f, tone: vec4f }

@group(2) @binding(0) var<storage, read_write> plants: array<Plant>;
@group(2) @binding(1) var<storage, read_write> args: array<Args, 26>;
// First plant and room of each list: kind x 2 + far, then the kinds at arm's length.
@group(2) @binding(2) var<uniform> lists: array<vec4u, 26>;

fn cell_hash(c: vec2<i32>) -> vec4f {
    var v = vec4u(bitcast<u32>(c.x), bitcast<u32>(c.y), u32(G.cell.w), 77u);
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}

@compute @workgroup_size(8, 8, 1)
fn sow(@builtin(global_invocation_id) id: vec3u) {
    // The second layer of groups: the small cells round the eye.
    let small = id.z > 0u;
    let grid = select(G.cell, G.near, small);
    if (i32(id.x) >= grid.z || i32(id.y) >= grid.z) { return; }
    let r = cell_hash(grid.xy + vec2<i32>(id.xy));
    let v = vec3f(1.0, vec2f(id.xy) + 0.15 + 0.7 * r.xy);
    var q = vec2f(dot(G.cell_a.xyz, v), dot(G.cell_b.xyz, v)) / dot(G.cell_c.xyz, v);
    if (small) { q = vec2f(dot(G.near_a.xyz, v), dot(G.near_b.xyz, v)) / dot(G.near_c.xyz, v); }
    // In the frame, before anything costly (with room for the shadows of what stands beside).
    let far = select(G.beach.w, G.near_a.w, small);
    let flat_d = distance(q, G.eye.xz);
    if (flat_d > far) { return; }
    let big = macro_relief(q);
    let mono = biota();
    // The ocean worlds grow things in the sea too.
    let sea = mono >= CASCADE && big.x < 1.5;
    if (big.x < 1.5 && !sea) { return; }
    let rough_at = place(q, max(big.x, 0.0)) - G.eye.xyz;
    let ahead = dot(rough_at, G.fore.xyz);
    let side = dot(rough_at, G.right.xyz);
    let above = dot(rough_at, cross(G.right.xyz, G.fore.xyz));
    let slack = select(select(select(90.0, 400.0, mono == GIANT), 900.0, towering(mono)), 4.0, small);
    if (ahead < -slack || abs(side) > max(ahead, 0.0) * G.right.w + slack || abs(above) > max(ahead, 0.0) * G.fore.w + slack) { return; }

    let soil = soil_at(q, 2.0);
    let fine = fine_relief(q, big, soil.make, 1.5);
    var h = big.x + fine.h * closeness();
    if (mono > 0) { h = big.x + settle(fine.h, soil.mat.x) * closeness(); }
    if (stepped(mono)) { h += lift_seen(mono, soil.make.z, q) * closeness(); }
    if (up_close() && !small && !sea) {
        // On the ground as it is drawn there, coarser further away (vs_land).
        let away = max(abs(q.x - G.eye.x), abs(q.y - G.eye.z)) / (grid_side() * 0.5);
        let step_ = G.base.w * exp2(max(ceil(log2(max(away / G.base.w, 1e-3))), 0.0));
        let fp = step_ * (1.0 + smoothstep(0.72, 0.94, away / step_)) * 0.8;
        if (fp > 1.6) { h = relief(q, fp).x; }
    }
    if (sea) { h = 0.0; }
    if (h < select(1.0, 0.25, small) && !sea) { return; }
    let slope = length(big.yz + fine.g);
    let lp = lattice(q);
    let clump = wave_at(lp, 64.0).x * 0.6 + wave_at(lp + 7.0, 256.0).x * 0.7;
    let tc = soil.mat.w - 0.0;
    let m = soil.mat.z;
    let alive = smoothstep(-8.0, -3.0, tc) * smoothstep(0.95, 0.6, slope) * smoothstep(1.0, 4.0, h) * smoothstep(0.35, 0.15, soil.mat.x);
    let woods = smoothstep(0.12, 0.62, soil.make.x + clump * 0.45);
    let groves = smoothstep(0.12, 0.4, clump) * smoothstep(0.15, 0.6, m) * 0.35 + 0.012 * smoothstep(0.12, 0.4, m);
    let tree_p = alive * max(woods * 0.92, groves);
    let shrub_p = alive * (0.10 * smoothstep(0.06, 0.35, m) + 0.25 * woods) * (1.0 - soil.make.z);
    let rock_p = smoothstep(-0.25, 0.45, wave_at(lp + 21.0, 128.0).x) * (0.012 + 0.10 * soil.make.w + 0.10 * smoothstep(0.35, 0.9, slope)) * (1.0 - 0.9 * soil.make.z) * smoothstep(1.5, 1.1, slope);
    var kind = 0;
    var size = 0.0;
    let bulk = 0.5 + 0.85 * sqrt(r.w);
    let k = fract(r.w * 61.7 + r.x * 13.1);
    if (mono > 0) {
        let spot = Spot(r.z, k, lp, grid.xy + vec2<i32>(id.xy), tc, m, soil.make.x, soil.make, soil.mat.x, alive, rock_p, slope);
        var pick: Pick;
        if (small) { if (sea) { return; } pick = near_pick(mono, spot, h); } else if (sea && TROPIC) { pick = tropic_sea_pick(mono, spot, -big.x); } else if (TROPIC) { pick = tropic_pick(mono, spot, h); } else if (sea) { pick = sea_pick(mono, spot, -big.x); } else if (mono >= CASCADE) { pick = ocean_pick(mono, spot, h); } else { pick = mono_pick(mono, spot); }
        if (pick.kind < 0) { return; }
        kind = pick.kind;
        size = pick.size;
    } else if (r.z < tree_p) {
        let cold = 1.0 - smoothstep(1.0, 9.0, tc);
        let hot = smoothstep(16.0, 23.0, tc);
        if (k < cold) { kind = 0; size = 19.0 * mix(0.45, 1.0, smoothstep(-6.0, 1.0, tc)); }
        else if (k < 1.0 - hot) { kind = 1; size = 15.0; }
        else if (woods > 0.45) { kind = 2; size = 25.0; }
        else { kind = 3; size = 9.0; }
    } else if (r.z < tree_p + shrub_p) {
        kind = 4; size = 2.2;
    } else if (r.z < tree_p + shrub_p + rock_p) {
        kind = 5; size = mix(0.7, 4.5, k * k * k);
    } else { return; }
    // Here and there a giant stands out of the canopy, or a gap opens.
    size *= bulk * select(1.0, 1.35, r.w > 0.93) * (1.0 + 0.5 * wave_at(lp + 3.0, 32.0).x);
    // (Seen up close, no pine is as high as a tower.)
    if (up_close() && kind < 4) { size = min(size, 14.0 + 4.0 * r.w); }
    let giant = mono == GIANT && kind == 2;
    if (giant) { size = size / bulk * (0.85 + 0.3 * r.w); }
    // Boulders lie on the bottom, not on the water.
    if (up_close() && sea && kind == 5) { h = -0.16 * size; }
    if (up_close() && dug(q, max(h, 0.0))) { return; }
    let p = place(q, h);
    let dist = distance(p, G.eye.xyz);
    // Small things go first with the distance, the trees melt into the canopy's own colour.
    let reach = select(far, far * 0.35, kind >= 4 && !small);
    // Small as the usual shrubs, whatever their rank.
    let low = mono > 0 && size < 5.5 && !small;
    size *= smoothstep(select(reach, min(reach, far * 0.4), low), select(reach, min(reach, far * 0.4), low) * 0.82, dist);
    // A crown the camera would be in draws aside.
    if (giant) { size *= smoothstep(0.35, 0.95, flat_d / 250.0); }
    // Nor a bush round the eye.
    if (up_close() && !small && kind < 4 && flat_d < size * 0.05 + 0.6) { return; }
    if (up_close() && dist < size * select(0.10, 1.15, kind >= 4 && !small) + 0.35) { return; }
    if (size < select(0.15, 0.02, small) || sheer(q)) { return; }
    var list = u32(kind) * 2u + select(0u, 1u, dist > G.wood.w * select(select(select(1.0, 0.6, mono > 0), 0.5, kind >= 4 || low), 2.2, giant));
    if (up_close() && dist < close_reach(kind, size)) {
        // Leaf by leaf, as long as there is room.
        let hand = 16u + u32(kind);
        if (atomicLoad(&args[hand].count) < lists[hand].y) { list = hand; }
    }
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    let cover = seasonal_cover(dir_at(q), h / G.up.w - datum()).x;
    let lit = cloud_shade(q) * relief_shade(place(q, max(select(big.x, h, towering(mono)), 0.0) + size * 0.6 + 4.0), 4.0);
    plants[lists[list].x + n] = Plant(vec4f(p, size), vec4f(r.x * select(6.2832, 0.8, drawn_out(mono, kind)) + f32(kind) * 10.0, k, max(cover, soil.mat.y), lit), vec4f(soil.albedo, woods));
}

@group(2) @binding(3) var<storage, read_write> probe: array<f32, 4>;

// Height of the ground the camera must clear.
@compute @workgroup_size(1)
fn sound() {
    let r = clamp(G.eye.w * 0.7, 15.0, 3000.0);
    let fp = max(r * 0.05, 2.0);
    var top = max(relief(G.eye.xz, fp).x, 0.0);
    for (var i = 0; i < 24; i++) {
        let a = f32(i) * 2.399963;
        let k = sqrt((f32(i) + 0.5) / 24.0);
        let h = max(relief(G.eye.xz + vec2f(cos(a), sin(a)) * r * k, fp).x, 0.0);
        top = max(top, h - r * k * 0.5);
    }
    let floor_ = under_vault();
    if (floor_ >= 0.0) { top = floor_; }
    probe[0] = top;
    probe[1] = max(relief(G.eye.xz, fp).x, 0.0);
}
