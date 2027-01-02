// What stands in the city: the sites of the plan (town/plan.rs), sixty-four to a batch, the cars of
// the skylanes, and what is set out on the squares.
// Lists (town.rs): kind (CityForm) x 5 + 0 close by, 1 near, 2 middle, 3 far, 4 up to the horizon.

struct Batch { at: vec4f, what: vec4u, tone: vec4f, lane: vec4f }
struct Quarter { a: vec4f, b: vec4f, c: vec4f }
struct Plan { quarters: array<Quarter, 72>, foot: vec4f, count: vec4f, spots: array<vec4f, 64>, fades: array<vec4u, 764>, giants: array<vec4f, 41> }
fn giant_table(i: i32) -> vec4f { return P.giants[i]; }

@group(3) @binding(0) var<storage, read> sites: array<vec4u>;
@group(3) @binding(1) var<storage, read> batches: array<Batch>;
@group(3) @binding(2) var<storage, read> seen: array<u32>;
@group(3) @binding(3) var<uniform> P: Plan;
@group(3) @binding(4) var<storage, read_write> fades: array<Args, 764>;

const BATCHES: u32 = 7000u;
// First list of the other models of speeders, two to each (town.rs).
const SPEEDERS: u32 = 750u;

// (As flora_city::is_block, without the squares, and is_small.)
fn is_block(kind: i32) -> bool { return kind < 4 || (kind > 23 && kind < 36) || (kind > 49 && kind < 56) || (kind > 62 && kind < 76) || (kind > 94 && kind < 99) || (kind > 114 && kind < 119); }
// The homes in steps: so finely cut that a coarser mesh looks the same sooner.
fn is_slope(kind: i32) -> bool { return kind == 53 || kind == 54 || (kind > 94 && kind < 99); }
// (The floors of the slab, as flora_city::is_slab: nothing is added to them close by.)
fn is_slab(kind: i32) -> bool { return kind > 114 && kind < 119; }
fn is_small(kind: i32) -> bool { return (kind > 13 && kind < 20) || kind == 22 || kind == 23 || is_plate(kind) || is_ware(kind); }
// (What is set on the slab of the quarters of affairs: shops, monuments, podiums... `Ware` in town/plan.rs.)
fn is_ware(kind: i32) -> bool { return (kind > 118 && kind < 135) || kind > 146; }
// (The plates that hover beside the towers.)
fn is_plate(kind: i32) -> bool { return kind > 88 && kind < 95; }

// How far the smoke of a kind goes (plumes.rs: TRAIL): it is in view as long as that may be.
fn trail(kind: i32) -> f32 { return select(0.0, 1100.0, kind == 57 || kind == 58); }

// From the plane of a quarter to the tangent plane.
fn to_plane(k: u32, p: vec2f) -> vec2f {
    let v = vec3f(1.0, p);
    let q = P.quarters[k];
    return vec2f(dot(q.a.xyz, v), dot(q.b.xyz, v)) / dot(q.c.xyz, v);
}

fn dice(s: u32) -> vec4f {
    var v = vec4u(s, s ^ 0x9E3779B9u, s * 1664525u, s + 77u) * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}

// The floor a thing stands on.
fn floor_at(q: vec2f) -> f32 { return relief(q, max(drawn_gap(q), 6.0)).x; }

// Whether a thing, or the shadow it throws, may show.
fn may_show(rel: vec3f, size: f32) -> bool {
    let throw_ = select(0.0, min(size / max(G.sun.y, 0.07), 14.0 * size), G.sun.y > 0.03);
    let far = rel - G.sun.xyz * throw_;
    let slack = size * 1.25 + 12.0;
    let over = cross(G.right.xyz, G.fore.xyz);
    let a = vec2f(dot(rel, G.fore.xyz), dot(far, G.fore.xyz));
    if (max(a.x, a.y) < -slack) { return false; }
    let x = vec2f(dot(rel, G.right.xyz), dot(far, G.right.xyz));
    let y = vec2f(dot(rel, over), dot(far, over));
    let w = max(a, vec2f(0.0)) * G.right.w + slack * (1.0 + G.right.w);
    let t = max(a, vec2f(0.0)) * G.fore.w + slack * (1.0 + G.fore.w);
    return !(all(x > w) || all(x < -w) || all(y > t) || all(y < -t));
}

// How the place it stands in tints a building (plan::tint, province_at), packed with its tone: made_of in
// ground_city_tones.wgsl takes them apart.
fn tinted(tone: vec3f, tint: vec3f) -> vec3f {
    return clamp(tone, vec3f(0.0), vec3f(0.999)) + clamp(round((log2(max(tint, vec3f(0.1))) + 1.5) * 21.0), vec3f(0.0), vec3f(63.0));
}
fn plain(tone: vec3f) -> vec3f { return tinted(tone, vec3f(1.0)); }
fn tint_of(k: u32, q: vec2f) -> vec3f {
    let a = P.quarters[k];
    return vec3f(floor(a.b.w) / 1000.0, 2.0 * fract(a.b.w), a.c.w) * province_at(dir_at(q), G.t1.w, G.lot_b.w);
}

fn put_up(q: vec2f, h: f32, yaw_: f32, kind: i32, tall: f32, wide: f32, tone: vec3f, r: vec2f) {
    let p = place(q, h);
    let size = max(tall, wide);
    let rel = p - G.eye.xyz;
    if (!may_show(rel, size + trail(kind))) { return; }
    // By how large it looks. (A little apart from one to the next: no line where they change.)
    let away = length(rel + vec3f(0.0, min(tall, max(-rel.y, 0.0)), 0.0));
    var part = max(wide, 0.35 * tall);
    if (is_small(kind) && !is_ware(kind)) { part = max(size * select(2.2, 3.2, kind == 14), 4.0); }
    let k = away * P.count.z / (part * (0.88 + 0.24 * r.x)) * select(1.0, 1.25, is_slope(kind));
    var lod = select(select(select(4u, 3u, k < 62.0), 2u, k < 18.0), 1u, k < 3.6);
    if (is_small(kind)) { lod = min(lod, 3u); }
    // (What dress.rs and the like add is gone at 125 m, but for doors and machines, some pixels large at 200. The squares, made by hand, have none.)
    else if (kind != 20 && !is_slab(kind) && lod == 1u && length(rel.xz) < 0.71 * wide + 200.0 && -rel.y < tall + 200.0) { lod = 0u; }
    var list = u32(kind) * 5u + lod;
    if (kind == 14 && lod < 3u) {
        let model = speeder_model(r.x);
        if (model > 0) { list = SPEEDERS + u32(model - 1) * 2u + lod - 1u; }
    }
    let lit = cloud_shade(q);
    // (The mesh is turned by the whole of it, kind and all.)
    let yaw = fract((yaw_ - f32(kind) * 10.0) / 6.2831853) * 6.2831853;
    var one = Plant(vec4f(p, size), vec4f(clamp(yaw, 0.0, 6.283) + f32(kind) * 10.0, r.x, wide / tall, lit), vec4f(tone, r.y));
    // Close to the distance where it changes its mesh, both are drawn, pixel by pixel one or the other,
    // more and more the next: nothing leaps. (fs_fade, told by the place of its light; its shadow is that
    // of the coarser one, which goes with the others but is only seen by the sun.)
    if (lod > 0u && lod < 4u && P.fades[list].y > 0u) {
        let end_ = array<f32, 3>(3.6, 18.0, 62.0)[lod - 1u];
        let t = (k / end_ - 0.90) / 0.10;
        if (t > 0.0) {
            let a = atomicAdd(&fades[list].count, 1u);
            let b = atomicAdd(&fades[list + 1u].count, 1u);
            if (a < P.fades[list].y && b < P.fades[list + 1u].y) {
                let code = 2.0 + floor(clamp(t, 0.0, 1.0) * 63.0) + lit * 0.5;
                one.look.w = code;
                plants[P.fades[list].x + a] = one;
                one.look.w = code + 100.0;
                plants[P.fades[list + 1u].x + b] = one;
                one.look.w = lit + 1000.0;
                add_to(list + 1u, one);
                return;
            }
            atomicSub(&fades[list].count, 1u);
            atomicSub(&fades[list + 1u].count, 1u);
        }
    }
    add_to(list, one);
}

fn add_to(list: u32, one: Plant) {
    let n = atomicAdd(&args[list].count, 1u);
    if (n >= lists[list].y) { atomicSub(&args[list].count, 1u); return; }
    plants[lists[list].x + n] = one;
}

// The matter of a district, and a little of each building's own.
fn tone_of(zone: vec2f, r: vec4f) -> vec3f {
    // (Styles that paint their houses want the numbers of the district themselves.)
    if (city_style() > 1) { return vec3f(zone, r.y); }
    let c = mix(G.rock.rgb, G.beach.rgb, clamp(0.06 + 0.34 * zone.x * zone.x + 0.22 * r.x * r.x * r.x, 0.0, 1.0));
    return mix(c, G.trop.rgb, 0.16 * zone.y * zone.y) * (0.84 + 0.30 * r.y);
}

@compute @workgroup_size(64)
fn sow_city(@builtin(workgroup_id) g: vec3u, @builtin(local_invocation_index) k: u32) {
    let id = seen[g.x];
    let b = batches[id];
    let quarter = id / BATCHES;
    if (b.what.z == 1u) { fly(b, quarter, k); return; }
    if (b.what.z == 2u) { set_out(b, quarter, k); return; }
    if (k >= b.what.y) { return; }
    let s = sites[b.what.x + k];
    let at = b.at.xy + vec2f(f32(bitcast<i32>(s.x << 16u) >> 16u), f32(bitcast<i32>(s.x) >> 16u)) * 0.1;
    let q = to_plane(quarter, at);
    let away = distance(q, G.eye.xz);
    let kind = i32(s.w >> 24u);
    let r = dice(s.w & 0x3ffffu);
    let crust = is_block(kind) || kind == 20 || kind == 17;
    // The crust sinks into its map far off.
    var stay = 1.0;
    if (crust) { stay = smoothstep(1.0, 0.86, away / P.count.y + 0.10 * r.z); }
    if (stay <= 0.0 || (is_small(kind) && away > 9000.0)) { return; }
    if (is_plate(kind)) { stay = smoothstep(9000.0, 7800.0, away); }
    let wide = f32(s.y & 0xffffu) * 0.1 * select(1.0, stay, is_plate(kind));
    let tall = on_deck(kind) + (f32(s.y >> 16u) * 0.1 - on_deck(kind)) * stay;
    var lift = f32(bitcast<i32>(s.z) >> 16u) * 0.2;
    // (They ride the air: half a metre up and down, each in its own time; still for who comes close,
    // or stands there.)
    if (is_plate(kind)) { lift += 0.5 * smoothstep(60.0, 260.0, away) * sin(u.cam.w * (0.45 + 0.25 * r.z) + 40.0 * r.w); }
    let flyer = floored() && kind == FLYER;
    if (flyer) { lift += 0.12 * sin(u.cam.w * (0.7 + 0.3 * r.z) + 40.0 * r.w); }
    // (Galleries far down show from close by alone.)
    if (lift < 0.0 && away > 3500.0 && on_deck(kind) == 0.0) { return; }
    if (!may_show(place(q, P.foot.w + lift) - G.eye.xyz, max(tall, wide) + 400.0 + trail(kind))) { return; }
    let h = floor_at(q);
    if (h < 1.0 || built_at(q, r.x) < 0.5 || (lift == 0.0 && cleft_at(q, 60.0) > 0.45 + 0.1 * r.y) || (lift != 0.0 && cleft_at(q, 60.0) > 0.4)) { return; }
    // (One the camera would be in draws aside, unless it is kept out of it.)
    if (P.count.w < 0.5 && kind < 135 && !is_block(kind) && !is_small(kind) && kind != 20 && kind != 88 && away < wide * 0.55 && G.eye.y < h + tall * 1.02 && G.eye.y > h + lift - 5.0) { return; }
    // (The one with a long stem, in the town on a floor: only that stem.)
    let hull = select(vec2f(0.6, 0.42), vec2f(0.25, 0.64), floored() && kind == 91);
    if (is_plate(kind) && away < wide * hull.x && G.eye.y > h + lift - 2.0 && G.eye.y < h + lift + hull.y * tall) { return; }
    // Told to the shading (tone.w): how far down it hangs, or how wide the well it stands on, in tens
    // of metres.
    let own = select(f32((s.w >> 18u) & 63u) * 2.0, floor(max(-lift, 0.0) / 10.0), is_small(kind));
    let yaw = f32(s.z & 0xffffu) * 6.2831853 / 65536.0 + P.quarters[quarter].a.w + select(0.0, 0.03 * sin(u.cam.w * 0.43 + 40.0 * r.z), flyer);
    // (On the floor its number goes with its dice, and with a sign the name on it.)
    var die = r.z;
    if (floored() && b.tone.z > 0.0) {
        if (kind == LAME || flyer) { die = b.tone.z / 16777216.0; }
        else if (kind > 134 && kind < 147) { die = block_labelled(u32(b.tone.w), u32(b.tone.z) + k); }
        else if (!is_small(kind)) { die = labelled(u32(b.tone.w), u32(b.tone.z) + k, r.z); }
    }
    put_up(q, h + lift, yaw, kind, tall, wide, tinted(tone_of(vec2f(fract(b.tone.x), b.tone.y), r), tint_of(quarter, q) * trade_tint(i32(b.tone.x))), vec2f(die, r.w + own));
}

// The skylanes. Who comes by at a place follows from the time: they keep their distance, with gaps.
fn fly(b: Batch, quarter: u32, k: u32) {
    let gone = u.cam.w * b.lane.z;
    let whole = i32(b.what.y);
    let place_ = i32(b.what.x + k);
    var who = place_ - i32(floor(gone));
    if (whole > 0) { if (place_ >= whole) { return; } who = ((who % whole) + whole) % whole; }
    let own = u32(who + 4000000) * 7919u + u32(bitcast<i32>(b.tone.x) ^ bitcast<i32>(b.tone.y) * 31);
    let r = dice(own);
    let pack = dice(u32((who + 4000000) / 9) * 104729u + u32(bitcast<i32>(b.tone.x)));
    // (In knots, with room between them.)
    // (By day half as many as in the evening, or the avenues look like a car park.)
    if (r.x > mix(0.30, 0.96, smoothstep(0.12, 0.45, pack.x)) * mix(1.0, 0.50, smoothstep(0.02, 0.35, G.sun.y))) { return; }
    let s = (f32(place_) + fract(gone) + (r.y - 0.5) * 0.45) * b.lane.w;
    let way = vec2f(cos(b.lane.x), sin(b.lane.x));
    let across = vec2f(-way.y, way.x);
    var at = b.tone.xy + way * s;
    if (b.lane.y != 0.0) { at = b.tone.xy + way * (sin(b.lane.y * s) / b.lane.y) + across * ((1.0 - cos(b.lane.y * s)) / b.lane.y); }
    let turn = b.lane.x + b.lane.y * s;
    at += vec2f(-sin(turn), cos(turn)) * (r.z - 0.5) * 5.0;
    let q = to_plane(quarter, at);
    if (built_at(q, 0.5) < 0.5) { return; }
    let away = distance(q, G.eye.xz);
    let barge = r.w > 0.965;
    let long = select(5.5 + 3.5 * fract(r.w * 37.0), 34.0 + 22.0 * fract(r.w * 91.0), barge);
    // Out of nowhere and back into it at the ends; never smaller than a dot.
    var size = max(long, min(0.0011 * away, 14.0));
    if (b.tone.z > 0.0) { size *= smoothstep(0.0, 160.0, s) * smoothstep(0.0, 160.0, b.tone.z - s); }
    size *= smoothstep(9000.0, 7000.0, away);
    if (size < 0.5) { return; }
    // (Down the wells they go round and round.)
    let lift = b.tone.w + s * f32(bitcast<i32>(b.what.w) >> 16u) / 8192.0 + (r.y - 0.5) * 5.0;
    let h = relief(q, 400.0).x + lift;
    let kind = select(14, 15, barge);
    let tones = array<vec3f, 5>(vec3f(0.150, 0.145, 0.135), vec3f(0.190, 0.070, 0.042), vec3f(0.055, 0.080, 0.110), vec3f(0.185, 0.135, 0.062), vec3f(0.045, 0.045, 0.050));
    put_up(q, h, turn + P.quarters[quarter].a.w, kind, size * select(0.285, 0.222, barge), size, plain(tones[u32(r.z * 31.0) % 5u]), vec2f(r.z, r.w + floor(max(-lift, 0.0) / 10.0)));
}

// A square: masts along its sides, a figure off its middle.
fn set_out(b: Batch, quarter: u32, k: u32) {
    if (k >= 13u) { return; }
    let wide = b.tone.x;
    let r = dice(b.what.x + k * 31u);
    let one = dice(b.what.x);
    var p = vec2f(0.0);
    var kind = 16;
    var tall = 14.0;
    var size = 1.2;
    var turn = b.tone.y;
    // The walk goes across, where the mesh of the square leaves it free: masts two by two, a figure.
    if (k < 10u) {
        p = vec2f((f32(k / 2u) - 2.0) * 0.175, select(-0.015, 0.145, k % 2u == 1u)) * wide;
        if (k / 2u == u32(one.x * 5.0)) { return; }
    } else {
        if (k > 10u || one.z < 0.35) { return; }
        kind = 19;
        tall = 13.0 + 8.0 * one.y;
        size = tall * 5.0 / 16.0;
        p = vec2f(select(-0.09, 0.09, one.w > 0.5), 0.065) * wide;
    }
    let c = vec2f(cos(b.tone.y), sin(b.tone.y));
    let q = to_plane(quarter, b.at.xy + c * p.x + vec2f(-c.y, c.x) * p.y);
    let middle = to_plane(quarter, b.at.xy);
    if (distance(q, G.eye.xz) < size * 0.5 + 1.0 || built_at(middle, 0.5) < 0.5 || cleft_at(middle, 60.0) > 0.4) { return; }
    put_up(q, floor_at(middle) + b.tone.z, turn + P.quarters[quarter].a.w, kind, tall, size, plain(G.beach.rgb), r.xy);
}

fn sow_lot(id: vec2<i32>, ring: i32) { }

// The height of the camera over the deck, and the squares to land on.
fn city_sound(top: f32) {
    let built = built_at(G.eye.xz, 0.5) * (1.0 - cleft_at(G.eye.xz, 60.0));
    if (built > 0.0) {
        var city = max(floor_at(P.foot.xy), 0.0) + P.foot.z;
        // (From higher up, over the hills around too.)
        city = max(city, top + 90.0 * smoothstep(60.0, 400.0, G.eye.w));
        probe[0] = mix(top, city, built);
    }
    // The ground under a plate one may set down on, if it is there at all (as in sow_city).
    probe[1] = -1e9;
    let plate = P.spots[63];
    if (plate.w > 0.5) {
        let h = floor_at(plate.xy);
        if (h >= 1.0 && built_at(plate.xy, dice(u32(plate.z)).x) >= 0.5 && cleft_at(plate.xy, 60.0) <= 0.4) { probe[1] = h; }
    }
    // The same under the buildings one may bump into (ASKED in town.rs).
    for (var i = 0; i < 16; i++) {
        let s = P.spots[47 + i];
        probe[4 + i] = -1e9;
        if (s.w < 0.5) { continue; }
        let r = dice(u32(s.z));
        let h = floor_at(s.xy);
        if (h >= 1.0 && built_at(s.xy, r.x) >= 0.5 && cleft_at(s.xy, 60.0) <= select(0.45 + 0.1 * r.y, 0.4, s.w > 1.5)) { probe[4 + i] = h; }
    }
    if (G.near_c.w < 0.5) { return; }
    // (In the wild, the place found so far, unless there is a square close by.)
    let wild = G.lot_b.w < 0.5 && built_at(G.eye.xz + vec2f(probe[2], probe[3]), 0.5) < 0.5;
    var best = select(1e9, 6000.0, wild);
    for (var i = 0; i < i32(P.count.x); i++) {
        let s = P.spots[i];
        if (s.z >= best) { break; }
        if (built_at(s.xy, 0.5) > 0.9 && floor_at(s.xy) > 2.0 && cleft_at(s.xy, 200.0) < 0.2) {
            best = s.z;
            probe[2] = s.x - G.eye.x;
            probe[3] = s.y - G.eye.z;
        }
    }
}
