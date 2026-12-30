// Plants and boulders of the ground view, one candidate per cell of a grid laid on the face
// of the planet's cube: what grows there follows the ground's woods, grass, water and warmth,
// and is the same whenever one comes back.

struct Args { index_count: u32, count: atomic<u32>, first: u32, base: i32, start: u32 }
struct Plant { at: vec4f, look: vec4f, tone: vec4f }

@group(2) @binding(0) var<storage, read_write> plants: array<Plant>;
@group(2) @binding(1) var<storage, read_write> args: array<Args, 47>;
// First plant and room of each list: kind x 2 + far, the kinds at arm's length, caves and arches,
// the kinds from kilometres away, then up to the horizon.
@group(2) @binding(2) var<uniform> lists: array<vec4u, 47>;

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
    sow_cell(vec2<i32>(id.xy), small, 0);
}

const RINGS: i32 = 8;
fn ring_reach(k: i32) -> f32 { return G.rings[k / 4][k % 4]; }

// Far off, the plants of one cell in four (ring 1), then of one in sixteen (ring 2), and so on.
@compute @workgroup_size(8, 8, 1)
fn sow_far(@builtin(global_invocation_id) id: vec3u) {
    let ring = i32(id.z) + 1;
    let n = i32(G.rings[2 + ring / 4][ring % 4]);
    if (i32(id.x) >= n || i32(id.y) >= n) { return; }
    let r = u32(ring);
    let middle = ((G.cell.xy + G.cell.z / 2) >> vec2u(r)) << vec2u(r);
    sow_cell(middle + ((vec2<i32>(id.xy) - n / 2) << vec2u(r)) - G.cell.xy, false, ring);
}

// How far a plant is drawn with all its leaves, metres.
fn in_full(kind: i32, size: f32, giant: bool) -> f32 {
    if (up_close()) { return close_reach(kind, size); }
    return select(select(170.0, 120.0, kind >= 4), 350.0, giant);
}

// How much larger the plants that stay grow where a ring thins out.
fn thinned(k: i32) -> f32 { return select(select(0.0, 0.22, k == 1), 0.28, k == 0); }

// The plant of a cell, counted from the first one of its grid.
// The ground is drawn coarser further away (vs_land): the size of what it still shows at q, metres.
fn drawn_gap(q: vec2f) -> f32 {
    let away = max(abs(q.x - G.eye.x), abs(q.y - G.eye.z)) / (grid_side() * 0.5);
    let step_ = G.base.w * exp2(max(ceil(log2(max(away / G.base.w, 1e-3))), 0.0));
    return step_ * (1.0 + smoothstep(0.72, 0.94, away / step_)) * 0.8;
}

fn sow_cell(id: vec2<i32>, small: bool, ring: i32) {
    if (urban() && !small) { sow_lot(id, ring); return; }
    let grid = select(G.cell, G.near, small);
    let r = cell_hash(grid.xy + id);
    let v = vec3f(1.0, vec2f(id) + 0.15 + 0.7 * r.xy);
    var q = vec2f(dot(G.cell_a.xyz, v), dot(G.cell_b.xyz, v)) / dot(G.cell_c.xyz, v);
    if (small) { q = vec2f(dot(G.near_a.xyz, v), dot(G.near_b.xyz, v)) / dot(G.near_c.xyz, v); }
    // In the frame, before anything costly (with room for the shadows of what stands beside).
    let far = select(G.beach.w, G.near_a.w, small);
    let flat_d = distance(q, G.eye.xz);
    if (flat_d > far) { return; }
    if (!small) {
        // Each ring starts where the one before ends.
        if (flat_d > ring_reach(ring)) { return; }
        if (ring > 0) { if (flat_d <= ring_reach(ring - 1)) { return; } }
        // Where the cells thin out, those that stay spread over the room of the others, little by
        // little: left where they were, they would stand in rows.
        var spread = 0.0;
        for (var k = 0; k <= min(ring, RINGS - 2); k++) {
            if (ring_reach(k) >= far) { break; }
            spread += f32(1 << u32(k)) * smoothstep(0.72, 0.98, flat_d / ring_reach(k));
        }
        if (spread > 0.0) {
            let w = v + vec3f(0.0, (r.xy - 0.5) * 0.8 * spread);
            q = vec2f(dot(G.cell_a.xyz, w), dot(G.cell_b.xyz, w)) / dot(G.cell_c.xyz, w);
        }
        // Well out of the frame, whatever the height of the ground (within 4000 m of that here).
        let guess = vec3f(q.x - G.eye.x, -G.eye.w - flat_d * flat_d / (2.0 * G.t1.w), q.y - G.eye.z);
        let ahead_ = max(dot(guess, G.fore.xyz) + 4000.0 * abs(G.fore.y), 0.0);
        if (abs(dot(guess, G.right.xyz)) > ahead_ * G.right.w + 950.0) { return; }
    }
    if (small && !up_close()) { sow_underfoot(grid.xy + id, q, r, flat_d / far); return; }
    let big = macro_relief(q);
    let mono = biota();
    // The ocean worlds grow things in the sea too.
    let sea = mono >= CASCADE && big.x < 1.5;
    if (big.x < 1.5 && !sea) { return; }
    if (ring > 2) {
        // Below the horizon.
        let eye_h = max(locate(G.eye.xyz).z, 0.0);
        if (flat_d > sqrt(2.0 * G.t1.w * eye_h) + sqrt(2.0 * G.t1.w * (max(big.x, 0.0) + 600.0))) { return; }
    }
    let rough_at = place(q, max(big.x, 0.0)) - G.eye.xyz;
    let ahead = dot(rough_at, G.fore.xyz);
    let side = dot(rough_at, G.right.xyz);
    let above = dot(rough_at, cross(G.right.xyz, G.fore.xyz));
    let slack = select(select(select(90.0, 400.0, mono == GIANT), 900.0, towering(mono)), 4.0, small);
    if (ahead < -slack || abs(side) > max(ahead, 0.0) * G.right.w + slack || abs(above) > max(ahead, 0.0) * G.fore.w + slack) { return; }

    let soil = soil_at(q, select(2.0, 3.5 * f32(1u << u32(ring)), ring > 2));
    let fine = fine_relief(q, big, soil.make, select(1.5, 6.0, ring > 0));
    var h = big.x + fine.h * closeness();
    if (mono > 0) { h = big.x + settle(fine.h, soil.mat.x) * closeness(); }
    if (stepped(mono)) { h += lift_seen(mono, soil.make.z, q) * closeness(); }
    if ((up_close() || ring > 2) && !small && !sea) {
        let fp = drawn_gap(q);
        if (fp > 1.6) { h = relief(q, fp).x; }
    }
    if (sea) { h = 0.0; }
    if (h < select(1.0, 0.25, small) && !sea) { return; }
    let slope = length(big.yz + fine.g);
    let lp = lattice(q);
    let clump = wave_at(lp, 64.0).x * 0.6 + wave_at(lp + 7.0, 256.0).x * 0.7;
    let tc = soil.mat.w - 0.0;
    let m = soil.mat.z;
    let alive = smoothstep(-8.0, -3.0, tc) * holds(slope) * smoothstep(1.0, 4.0, h) * smoothstep(0.35, 0.15, soil.mat.x);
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
        let spot = Spot(r.z, k, lp, grid.xy + id, tc, m, soil.make.x, soil.make, soil.mat.x, alive, rock_p, slope);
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
    var p = place(q, h);
    let dist = distance(p, G.eye.xyz);
    // Small things go first with the distance, the trees melt into the canopy's own colour.
    let reach = select(far, min(far, 3200.0), kind >= 4 && !small);
    // Small as the usual shrubs, whatever their rank.
    let low = mono > 0 && size < 5.5 && !small;
    let gone = select(reach, min(reach, 3600.0), low);
    size *= smoothstep(gone, gone * 0.82, dist);
    if (!small) {
        // Where the cells thin out, most plants melt away and those that stay stand for them.
        let c = grid.xy + id;
        for (var k = ring; k < min(ring + 1, RINGS - 1); k++) {
            if (ring_reach(k) >= far) { break; }
            let out_ = smoothstep(0.72, 0.98, flat_d / ring_reach(k));
            size *= select(1.0 - out_, 1.0 + thinned(k) * out_, ((c.x | c.y) & ((2 << u32(k)) - 1)) == 0);
        }
        for (var k = 0; k < min(ring, 2); k++) { size *= 1.0 + thinned(k); }
        // Further on each stands for a clump, never smaller than a pixel or two. (Lone trees do so
        // less: they would look like towers; giants show well enough as they are.)
        size = max(size, min(size * pow(max(dist / 14000.0, 1.0), mix(0.35, 1.0, woods)), 0.0015 * dist));
    }
    // A crown the camera would be in draws aside.
    if (giant) { size *= smoothstep(0.35, 0.95, flat_d / 250.0); }
    // Nor a bush round the eye.
    if (up_close() && !small && kind < 4 && flat_d < size * 0.05 + 0.6) { return; }
    if (up_close() && dist < size * select(0.10, 1.15, kind >= 4 && !small) + 0.35) { return; }
    if (!up_close() && G.eye.w < 60.0) {
        // Nothing round one who stands there but what one may walk through.
        let girth = bitcast<f32>(lists[u32(kind) * 2u].z);
        if (girth > 1.6) { size *= mix(0.55, 1.0, smoothstep(8.0, 60.0, G.eye.w)); }
        else if (G.eye.w < 40.0 && flat_d < size * girth * 1.25 + select(0.7, 2.4, kind >= 4)) { return; }
    }
    if (size < select(0.15, 0.02, small) || sheer(q)) { return; }
    // Closer too it stands on the ground as drawn, or it would float where the mountains were raised.
    // (Worked out for those that do stand only; table mountains and sinkholes see to their edges.)
    if (!up_close() && ring <= 2 && !small && !sea && !stepped(mono)) {
        let fp = drawn_gap(q);
        if (fp > 1.6 || (G.base.w < 0.9 && flat_d < 220.0)) {
            h = relief(q, fp).x;
            if (h < 1.0) { return; }
            p = place(q, h);
        }
    }
    var list = u32(kind) * 2u + select(0u, 1u, dist > G.wood.w * select(select(select(1.0, 0.6, mono > 0), 0.5, kind >= 4 || low), 2.2, giant));
    if (dist > select(1800.0, 4000.0, giant)) { list = 26u + u32(kind); }
    if (ring > 2) { list = 34u + u32(kind); }
    if (dist < in_full(kind, size, giant)) {
        // Leaf by leaf, as long as there is room.
        let hand = 16u + u32(kind);
        if (atomicLoad(&args[hand].count) < lists[hand].y) { list = hand; }
    }
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    let cover = seasonal_cover(dir_at(q), select(unraised(h / G.up.w - datum()), h / G.up.w - datum(), up_close())).x;
    let lit = cloud_shade(q) * relief_shade(place(q, max(select(big.x, h, towering(mono)), 0.0) + size * 0.6 + 4.0), 4.0);
    plants[lists[list].x + n] = Plant(vec4f(p, size), vec4f(r.x * select(6.2832, 0.8, drawn_out(mono, kind)) + f32(kind) * 10.0, k, max(cover, soil.mat.y), lit), vec4f(soil.albedo, woods));
}

// What grows and lies underfoot, on every world one can stand on: grass, flowers, ferns, low leafy
// plants and stones (flora::SMALL), in the colours of the place. `away`: 0 at one's feet, 1 where
// the last of them melt into the ground.
fn sow_underfoot(cell: vec2<i32>, q: vec2f, r: vec4f, away: f32) {
    // Fewer and wider further off.
    let keep = mix(1.0, 0.22, smoothstep(0.15, 0.85, away));
    let r2 = cell_hash(cell + 7919);
    if (r2.x > keep) { return; }
    let guess = vec3f(q.x - G.eye.x, -G.eye.w, q.y - G.eye.z);
    if (dot(guess, G.fore.xyz) + 12.0 * abs(G.fore.y) < -2.0) { return; }
    if (abs(dot(guess, G.right.xyz)) > max(dot(guess, G.fore.xyz) + 12.0 * abs(G.fore.y), 0.0) * G.right.w + 3.0) { return; }
    let fp = drawn_gap(q);
    let at = relief(q, fp);
    if (at.x < 0.35) { return; }
    let soil = soil_at(q, 1.0);
    if (soil.mat.x > 0.30) { return; }
    let slope = length(at.yz);
    let lp = lattice(q);
    let cover = seasonal_cover(dir_at(q), unraised(at.x / G.up.w - datum())).x;
    let white = smoothstep(0.15, 0.55, max(cover, soil.mat.y));
    let patchy = wave_at(lp + 57.0, 4.0).x + 0.7 * wave_at(lp + 7.0, 16.0).x;
    let drift = wave_at(lp + 91.0, 8.0).x + 0.8 * wave_at(lp + 33.0, 32.0).x;
    let stony = clamp(max(smoothstep(0.25, 0.75, soil.make.w), smoothstep(select(0.42, 0.55, up_close()), select(0.75, 0.95, up_close()), slope)), 0.0, 1.0);
    let wood = smoothstep(0.25, 0.65, soil.make.x);
    let warm = smoothstep(-6.0, 2.0, soil.mat.w) * (1.0 - white) * (1.0 - stony) * smoothstep(0.4, 1.6, at.x);
    var sand = 0.0;
    if (DRY) { sand = sandy(soil.make.z); } else if (!TROPIC) { sand = smoothstep(0.15, 0.6, soil.make.z); }
    let green = warm * (1.0 - sand) * green_floor(biota());
    if (urban() && soil.make.y < 0.4) { return; }
    let lush = smoothstep(0.08, 0.45, soil.make.y + 0.35 * patchy) * mix(0.45, 1.0, smoothstep(0.05, 0.35, soil.mat.z));
    var left = r.z;
    var kind = -1;
    var size = 0.0;
    let k = r.w;
    // Stones first: they lie wherever there is ground.
    let loose = select(1.0, 0.0, urban()) * (0.012 + 0.030 * smoothstep(0.0, 0.5, -patchy) + 0.085 * stony * smoothstep(1.3, 0.8, slope)) * (1.0 - 0.9 * sand) * (1.0 - 0.8 * white);
    let grass = green * lush * mix(0.86, 0.20, wood);
    let bloom = green * smoothstep(0.12, 0.42, drift) * lush * 0.10 * (1.0 - 0.7 * wood);
    let fern = green * wood * smoothstep(0.0, 0.45, drift) * 0.055;
    let herb = green * (0.05 + 0.16 * wood) * smoothstep(-0.25, 0.25, patchy);
    if (left < loose) { kind = 4; size = mix(0.03, 0.40, k * k * k * k * k); }
    else if (left < loose + bloom) { kind = 1; size = mix(0.26, 0.52, k); }
    else if (left < loose + bloom + fern) { kind = 2; size = mix(0.24, 0.55, k); }
    else if (left < loose + bloom + fern + herb) { kind = 3; size = mix(0.10, 0.26, k); }
    else if (left < loose + bloom + fern + herb + grass) { kind = 0; size = mix(0.14, 0.40, k) * (0.75 + 0.65 * smoothstep(-0.2, 0.5, drift)); }
    if (kind < 0) { return; }
    size *= select(pow(1.0 / keep, 0.42), 1.0, kind == 4) * smoothstep(1.0, 0.82, away);
    let p = place(q, at.x);
    let dist = distance(p, G.eye.xyz);
    // (Nothing in one's eye.)
    if (dist < size * 1.1 + 0.25 || size < 0.02) { return; }
    let list = 42u + u32(kind);
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    let lit = cloud_shade(q) * relief_shade(place(q, max(at.x, 0.0) + 3.0), 2.0);
    plants[lists[list].x + n] = Plant(vec4f(p, size), vec4f(r.x * 6.2832 + f32(8 + kind) * 10.0, r2.y, max(cover, soil.mat.y) * 0.8, lit), vec4f(select(soil.albedo, city_lawn(lp), urban()), r2.z));
}

// How much of the usual green (whatever its colour) there is between the plants of a world.
fn green_floor(b: i32) -> f32 {
    if (b == FUNGAL || b == PETRIFIED) { return 0.25; }
    if (b == MOSSY) { return 0.5; }
    return 1.0;
}

@group(2) @binding(3) var<storage, read_write> probe: array<f32, 20>;

// Height of the ground the camera must clear.
@compute @workgroup_size(1)
fn sound() {
    // (On foot, what is within a step.)
    let r = clamp(G.eye.w * 0.7, select(1.2, 15.0, up_close()), 3000.0);
    let fp = max(r * 0.05, select(0.12, 2.0, up_close()));
    var top = max(relief(G.eye.xz, fp).x, 0.0);
    for (var i = 0; i < 24; i++) {
        let a = f32(i) * 2.399963;
        let k = sqrt((f32(i) + 0.5) / 24.0);
        let h = max(relief(G.eye.xz + vec2f(cos(a), sin(a)) * r * k, fp).x, 0.0);
        top = max(top, h - r * k * 0.5);
    }
    if (up_close() && G.eye.w < 12.0) {
        // (Blocks of rock too small for that: as the mesh has them, under the feet and a step around.)
        var near_ = relief(G.eye.xz, 0.12).x;
        for (var i = 0; i < 6; i++) {
            let a = f32(i) * 1.0472;
            near_ = max(near_, relief(G.eye.xz + vec2f(cos(a), sin(a)) * 0.6, 0.12).x - 0.3);
        }
        top = max(top, near_);
    }
    let floor_ = under_vault();
    if (floor_ >= 0.0) { top = floor_; }
    probe[0] = top;
    probe[1] = max(relief(G.eye.xz, fp).x, 0.0);
    // The nearest place to stand on, where one looks for one: dry, nearly level, not in a thicket.
    // From the point under the eye, metres.
    var best = 1e9;
    var to = vec2f(0.0);
    if (G.near_c.w > 0.5) {
        for (var i = 0; i < 700; i++) {
            let a = f32(i) * 2.399963;
            let o = vec2f(cos(a), sin(a)) * 9.0 * f32(i);
            let q = G.eye.xz + o;
            // (The ground as it is drawn, terraces and table mountains too.)
            let big = relief(q, 4.0).x;
            if (big < 2.0) { continue; }
            let lean = length(vec2f(relief(q + vec2f(8.0, 0.0), 4.0).x, relief(q + vec2f(0.0, 8.0), 4.0).x) - big) / 8.0;
            let soil = soil_at(q, 6.0);
            var bad = length(o) + 9000.0 * smoothstep(0.12, 0.35, soil.mat.x) + 2500.0 * smoothstep(0.12, 0.45, lean) + 1600.0 * smoothstep(0.12, 0.55, soil.make.x) + 1100.0 * smoothstep(0.25, 0.7, soil.make.w) * (1.0 - smoothstep(0.1, 0.4, soil.make.x));
            if (bad < best) {
                // Nor at the foot of a wall that shuts out the view.
                var wall = 0.0;
                for (var j = 0; j < 5; j++) {
                    let w = f32(j) * 1.2566;
                    wall = max(wall, relief(q + vec2f(cos(w), sin(w)) * 70.0, 6.0).x - big);
                }
                bad += 2500.0 * smoothstep(15.0, 45.0, wall);
            }
            // (On a pavement, not in a building nor under the wheels.)
            if (urban()) { bad += 700.0 * city_shut(q); }
            if (bad < best) { best = bad; to = o; }
        }
    }
    probe[2] = to.x;
    probe[3] = to.y;
}
