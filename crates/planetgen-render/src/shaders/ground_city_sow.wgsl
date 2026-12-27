// What stands in the city: a building to each lot, trees and lamps along the pavements, cars.
// Kinds (flora.rs, `slots` of the cities): 0 block, 1 setbacks, 2 round tower, 3 low houses round a
// court, 4 tree, 5 lamp, 6 car, 7 needle.

fn put_up(list: u32, q: vec2f, h: f32, way: vec2f, kind: i32, tall: f32, wide: f32, tone: vec3f, r: vec4f) {
    let p = place(q, h);
    let size = max(tall, wide);
    let rel = p - G.eye.xyz;
    let ahead = dot(rel, G.fore.xyz);
    let slack = size * 1.2 + select(60.0, 900.0, size > 60.0);
    if (ahead < -slack || abs(dot(rel, G.right.xyz)) > max(ahead, 0.0) * G.right.w + slack) { return; }
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    let lit = cloud_shade(q) * relief_shade(place(q, h + tall * 0.7 + 4.0), 6.0);
    var yaw = atan2(way.y, way.x);
    if (yaw < 0.0) { yaw += 6.2831853; }
    plants[lists[list].x + n] = Plant(vec4f(p, size), vec4f(min(yaw, 6.28) + f32(kind) * 10.0, r.x, wide / tall, lit), vec4f(tone, r.y));
}

fn point_of(c: vec2f) -> vec2f {
    let v = vec3f(1.0, c);
    return vec2f(dot(G.cell_a.xyz, v), dot(G.cell_b.xyz, v)) / dot(G.cell_c.xyz, v);
}

fn tone_of(r: vec4f) -> vec3f {
    var c = mix(G.rock.rgb, G.beach.rgb, step(0.55, r.x) * (0.4 + 0.6 * r.y));
    c = mix(c, G.trop.rgb, step(0.86, r.z) * 0.8);
    return c * (0.72 + 0.5 * r.w);
}

fn sow_lot(id: vec2<i32>, ring: i32) {
    let c = G.cell.xy + id;
    let m = ((c % BLOCK) + BLOCK) % BLOCK;
    let b = block_of(c);
    let side = cell_side();
    let e = point_of(vec2f(id) + vec2f(1.0, 0.0)) - point_of(vec2f(id));
    if (m.x % 8 == 0 && m.y % 8 == 0) {
        // A lot: the building stands in its middle.
        let kind_ = block_kind(b);
        let r = lot_hash(c, 601u);
        let whole = lot_hash(b, 511u).y < 0.24 || ring >= 4;
        if (kind_ != 0 || (whole && any(m != vec2<i32>(0)))) { return; }
        let mid = vec2f(id) + select(vec2f(5.0), vec2f(8.0), whole);
        let q = point_of(mid);
        let away = distance(q, G.eye.xz);
        if (away > ring_reach(ring) || away > G.beach.w) { return; }
        if (ring > 0) { if (away <= ring_reach(ring - 1)) { return; } }
        let h = relief(q, max(drawn_gap(q), 6.0)).x;
        // Not in the sea, nor on a mountainside.
        if (h < 1.0 || length(macro_relief(q).yz) > 0.55) { return; }
        let soil = soil_at(q, 60.0);
        if (soil.mat.x > 0.4) { return; }
        // (Where the fields from orbit have no city, there is none: continents with room left.)
        let lp = lattice(q);
        let up = heart(lp);
        if (G.lot_b.w < -0.5 && soil.mat.y < 0.02 && r.w > 0.10) { return; }
        let dense = G.lot_c.w;
        var tall = mix(9.0, 34.0, r.x * r.x) * (0.6 + 0.8 * dense) + up * up * dense * mix(50.0, 330.0, r.y * r.y);
        var kind = 0;
        if (tall > 60.0) { kind = select(select(1, 2, r.z > 0.62), 0, r.z < 0.30); }
        else if (r.z < 0.38) { kind = 3; }
        if (whole) {
            tall = tall * 1.35 + 30.0 * up;
            kind = select(1, 2, r.z > 0.70);
            if (up > 0.55 && r.w > 0.86) { kind = 7; tall = 320.0 + 420.0 * r.y * dense; }
        }
        // Far off each stands for its neighbours too.
        let more = f32(1 << u32(max(ring - 3, 0)));
        let room = select(5.4, 10.6, whole) * side * (0.80 + 0.20 * r.w);
        let wide = min(room, tall * select(4.0, 1.6, kind == 7)) * min(more, 4.0);
        let far = away > 900.0 + tall * 3.0;
        var list = u32(kind) * 2u + select(0u, 1u, far);
        if (away > 6000.0) { list = 26u + u32(kind); }
        if (ring > 2) { list = 34u + min(u32(kind), 3u); }
        put_up(list, q, h, e, kind, tall, wide, tone_of(r), vec4f(r.y, r.z, 0.0, 0.0));
        return;
    }
    if (ring > 0) { return; }
    let q0 = point_of(vec2f(id) + 0.5);
    let away = distance(q0, G.eye.xz);
    if (away > min(ring_reach(0), 2600.0)) { return; }
    let r = lot_hash(c, 701u);
    let edge = min(m, BLOCK - 1 - m);
    let inner = min(edge.x, edge.y);
    let level = relief(q0, max(drawn_gap(q0), 0.5)).x;
    if (level < 1.0) { return; }
    if (inner == 1 && max(edge.x, edge.y) > 1) {
        // The pavement: lamps, and trees between them.
        let k = select(m.x, m.y, edge.x == 1);
        let inwards = select(vec2f(0.0, select(-1.0, 1.0, m.y == 1)), vec2f(select(-1.0, 1.0, m.x == 1), 0.0), edge.x == 1);
        if (k % 4 == 2) {
            let q = point_of(vec2f(id) + 0.5 - inwards * 0.18);
            // Its arm reaches over the roadway.
            let out_ = point_of(vec2f(id) - inwards) - point_of(vec2f(id));
            put_up(10u + select(0u, 1u, away > 160.0), q, level, out_, 5, 8.5, 8.5, G.beach.rgb * 0.6, r);
        } else if (k % 2 == 1 && r.x < 0.12 + 0.75 * G.lot_a.w + 0.25 * step(0.6, lot_hash(b, 521u).x)) {
            put_up(8u + select(0u, 1u, away > 110.0), point_of(vec2f(id) + 0.5 - inwards * 0.05), level - 0.05, e, 4, 6.0 + 4.5 * r.y, 6.0 + 4.5 * r.y, city_green(q0), r);
        }
        return;
    }
    if (inner >= 2 && block_kind(b) == 1 && r.x < 0.30 && city_make(q0).y > 0.4) {
        put_up(8u + select(0u, 1u, away > 110.0), point_of(vec2f(id) + r.yz), level - 0.05, e, 4, 6.0 + 9.0 * r.w, 6.0 + 9.0 * r.w, city_green(q0), r.yzwx);
        return;
    }
    if (inner == 0 && max(edge.x, edge.y) > 1 && away < 1300.0) {
        // Traffic: each lane a queue that moves on; who is where follows from the time.
        let along_y = edge.x == 0;
        let k = select(c.x, c.y, along_y);
        if (((k % 2) + 2) % 2 != 0) { return; }
        let right_ = select(m.y > 7, m.x > 7, along_y);
        let dir = select(-1.0, 1.0, right_ != along_y);
        let pace = 9.0 / side * (0.8 + 0.4 * fract(f32(select(b.y, b.x, along_y)) * 0.618));
        let gone = u.cam.w * pace * dir * 0.5;
        let who = vec2<i32>(k / 2 - i32(floor(gone)), select(c.y, c.x, along_y) * 2 + i32(along_y));
        let h = lot_hash(who, 801u);
        if (h.x > 0.42) { return; }
        let step_ = fract(gone) * 2.0;
        let lane = select(0.45, 0.55, right_);
        let q = point_of(vec2f(id) + select(vec2f(step_, lane), vec2f(lane, step_), along_y));
        let way = point_of(vec2f(id) + select(vec2f(dir, 0.0), vec2f(0.0, dir), along_y)) - point_of(vec2f(id));
        let long = 4.1 + 1.0 * h.y + 4.5 * step(0.94, h.z);
        put_up(12u + select(0u, 1u, away > 130.0), q, relief(q, 0.6).x + 0.02, way, 6, long, long, vec3f(0.5), h);
    }
}

fn city_green(q: vec2f) -> vec3f { return mix(G.wood.rgb, G.dry.rgb, 0.3) * 0.8; }
