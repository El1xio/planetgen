// ---------------------------------------------------------------- the shops
// What is behind their panes: forty trades and sixteen shops made up at random, modelled and photographed in Blender (tools/ville/etals.py) in
// three planes, the wall, the middle and what stands right behind the glass, set again as deep as they were. No two shops are alike: each draws its
// walls and its window from its own trade and its kin, its depth, its light, its floor and its ceiling. And what the program puts before their doors
// (town/shops.rs): cloth, wood, crates, signs, lamps, matters 44 on.

// (city_shops.rs) TRADES walls, TRADES with the middle (the lowest 448 rows of 1024) and the front over it, then for eight trades each two sheets
// of names and one of small signs.
@group(1) @binding(14) var shops: texture_2d_array<f32>;
const TRADES: i32 = 56;
// (How a pixel's look goes into the shop, set by `house`, and the number of the house as its corners know it.)
var<private> shop_way: vec2f = vec2f(0.0);
var<private> shop_own: f32 = 0.0;
// Metres of the pane to a pixel.
var<private> shop_fine: f32 = 1.0;

// (Asked by the corners as well: what belongs to another trade is not there. shops.rs: `key`.)
// (`key`: the window, 64 more for each storey.)
fn shop_trade(key: i32, own: f32) -> i32 { return i32(grain3(vec3f(f32(key) * 1.7 + 0.5, floor(own * 61.0) + 0.5, 3.5)).x * (f32(TRADES) - 0.001)); }
fn shop_variant(key: i32, own: f32) -> i32 { return i32(grain3(vec3f(f32(key) * 1.7 + 0.5, floor(own * 61.0) + 0.5, 7.5)).x * 3.999); }
fn ware_gone(part: vec2f, own: f32) -> bool {
    let code = u32(part.y);
    let need = i32((code >> 6u) & 63u);
    return need > 0 && need != shop_trade(i32((code >> 12u) & 63u), own) + 1;
}

// Whether a sheet of light (matter 42, `code` its number) is the window of a shop.
fn shop_pane(code: f32) -> bool {
    let k = i32(code * 85.0 + 0.5);
    return k / 17 == 4 && (city_style() == 2 || ((city_style() == 7 || city_style() == 9 || floored()) && k % 17 < 8));
}

fn shop_lin(c: vec3f) -> vec3f { return pow(max(c, vec3f(0.0)), vec3f(2.2)); }
// Whose walls and windows go well with those of each trade, three for each (etals.py: METIERS). Those made up at random keep their own.
const SHOP_KIN: array<vec3i, 40> = array<vec3i, 40>(
    vec3i(26, 11, 25), vec3i(23, 8, 23), vec3i(28, 28, 15), vec3i(34, 36, 3), vec3i(29, 29, 4), vec3i(20, 22, 21), vec3i(30, 31, 6), vec3i(10, 25, 24),
    vec3i(1, 19, 8), vec3i(25, 23, 9), vec3i(7, 25, 22), vec3i(25, 26, 5), vec3i(37, 12, 13), vec3i(12, 13, 14), vec3i(32, 17, 30), vec3i(33, 39, 15),
    vec3i(18, 17, 5), vec3i(39, 16, 22), vec3i(16, 25, 18), vec3i(20, 22, 19), vec3i(21, 22, 5), vec3i(20, 25, 22), vec3i(17, 20, 39), vec3i(1, 9, 23),
    vec3i(7, 24, 14), vec3i(10, 21, 7), vec3i(0, 11, 26), vec3i(26, 11, 27), vec3i(2, 6, 28), vec3i(4, 35, 29), vec3i(31, 6, 17), vec3i(30, 39, 6),
    vec3i(14, 39, 32), vec3i(15, 33, 15), vec3i(3, 34, 36), vec3i(36, 39, 35), vec3i(3, 35, 36), vec3i(12, 37, 12), vec3i(38, 38, 38), vec3i(17, 35, 32));
// One in two its own, else one of its kin.
fn shop_kin(trade: i32, d: f32) -> i32 {
    if (d < 0.5 || trade > 39) { return trade; }
    return SHOP_KIN[trade][min(i32((d - 0.5) * 6.0), 2)];
}

// The wall, four metres to a picture: the second is another than the first.
var<private> shop_walls: vec2i = vec2i(0);
var<private> shop_fronts: vec2i = vec2i(0);
var<private> shop_middles: vec2i = vec2i(0);
fn shop_wall(p: vec2f, lod: f32) -> vec3f {
    let side = clamp(i32(floor(p.x / 4.0)), 0, 1);
    let rim = 0.5 * exp2(ceil(lod)) / 1024.0;
    return shop_lin(textureSampleLevel(shops, soft, vec2f(clamp(p.x / 4.0 - f32(side), rim, 1.0 - rim), clamp(p.y / 3.2, 0.004, 0.992)), shop_walls[side], lod).rgb);
}
// One of the planes on the way in, cut out. (Its picture lies on black.)
fn shop_plane(two: vec2i, x: f32, v: f32, from_: f32, to: f32, lod: f32) -> vec4f {
    if (v < 0.0 || v > 1.0 || x < 0.0 || x > 8.0) { return vec4f(0.0); }
    let rim = 0.5 * exp2(ceil(lod)) / 1024.0;
    let side = clamp(i32(floor(x / 4.0)), 0, 1);
    if (two[side] < 0) { return vec4f(0.0); }
    let s = textureSampleLevel(shops, soft, vec2f(clamp(x / 4.0 - f32(side), rim, 1.0 - rim), clamp(mix(from_, to, v), from_ + rim, to - rim)), TRADES + two[side], lod);
    let a = max(s.a, 0.004);
    return vec4f(shop_lin(s.rgb / a) * s.a, s.a);
}

// `c`: metres, across from its left end (256 more for each fifth of a metre its storeys have over 2.4) and up from the floor.
fn shop_inside(c: vec2f, which: i32, own: vec2f) -> vec3f {
    let k = floor((c.x + 8.0) / 256.0);
    let high = 2.4 + 0.2 * k;
    let x0 = c.x - 256.0 * k;
    // (`high` is told by fifths of a metre: a last storey a little taller than it is no storey more.)
    let row = max(floor(c.y / high - 0.07), 0.0);
    let seg = clamp(floor((x0 - 0.02) / 8.0), 0.0, 7.0);
    let key = (which & 7) + 8 * i32(seg);
    let trade = shop_trade(key + 64 * i32(row), shop_own);
    shop_named = shop_variant(key, shop_own);
    let h = grain3(vec3f(f32(key), row, floor(own.y * 61.0)));
    let h2 = grain3(vec3f(f32(key) + 90.0, row, floor(own.y * 61.0)));
    let h3 = grain3(vec3f(f32(key) + 180.0, row, floor(own.y * 61.0)));
    shop_walls = vec2i(shop_kin(trade, h2.x), shop_kin(trade, fract(h2.x + 0.5)));
    shop_fronts = vec2i(shop_kin(trade, h2.y), shop_kin(trade, fract(h2.y + 0.5)));
    // (One counter, one keeper; beyond them those of its kin.)
    shop_middles = vec2i(trade, shop_kin(trade, 0.5 + 0.499 * h2.z));
    if (h3.x > 0.5) { shop_middles = shop_middles.yx; }
    let f = shop_fine;
    let lod = clamp(log2(f * 256.0) + 0.35, 0.0, 7.0);
    let p0 = vec3f(x0 - 8.0 * seg, c.y - row * high, 0.0);
    let way = shop_way * smoothstep(0.5, 0.2, f);
    let d = vec3f(-way, 1.0);
    let deep_ = 2.5 + 1.6 * h3.y;
    let to = select(vec2f(0.0, 0.0) - p0.xy, vec2f(8.0, high) - p0.xy, d.xy > vec2f(0.0)) / select(d.xy, vec2f(1e-4), abs(d.xy) < vec2f(1e-4));
    let t = min(min(max(to.x, 0.0), max(to.y, 0.0)), deep_);
    let p = p0 + d * t;
    var o: vec3f;
    if (t == deep_) { o = shop_wall(p.xy, lod); }
    else if (t == max(to.y, 0.0)) {
        let mean = shop_wall(vec2f(p.x, 1.6), 7.0);
        if (d.y > 0.0) {
            // The ceiling: lamps in long rows, square panels, spots, or a tube of the shop's colour all round.
            let blur = max(f, 0.004);
            var lamp = 0.0;
            var hue = mean + 0.10;
            if (h3.z < 0.4) { lamp = step(abs(fract(p.x / 1.6) - 0.5), 0.40) * step(abs(fract(p.z / 1.1) - 0.5), 0.07); }
            else if (h3.z < 0.6) { let q = abs(fract(p.xz / vec2f(1.2, 1.2)) - 0.5) * 1.2; lamp = 0.7 * smoothstep(0.24 + blur, 0.24 - blur, max(q.x, q.y)); }
            else if (h3.z < 0.85) { lamp = 2.2 * smoothstep(0.055 + blur, 0.055 - blur, length((fract(p.xz / 0.7) - 0.5) * 0.7)); }
            else { let q = min(min(p.x, 8.0 - p.x), min(p.z + 0.2, deep_ - p.z)); lamp = 1.4 * smoothstep(0.03 + blur, 0.03, abs(q - 0.35)); hue = shop_name(trade, vec2f(0.5, 0.5), 4.0) + 0.05; }
            // (Boards, or bare plaster.)
            let board = 1.0 - 0.35 * smoothstep(0.46, 0.49, abs(fract(p.z / 0.18) - 0.5)) * smoothstep(0.03, 0.008, f) * step(h2.x, 0.4);
            o = mix((mean * 0.7 + 0.02) * board, normalize(hue) * 3.2, min(lamp, 1.0)) * max(1.0, lamp);
        } else {
            // The floor, and the wall in it: tiles, a chequer, planks, terrazzo.
            let sharp = smoothstep(0.02, 0.005, f);
            let kind = i32(h.x * 3.999);
            var pale = vec3f(0.5);
            if (kind < 2) {
                let q = p.xz / select(0.4, 0.6, kind == 0);
                let joint = max(abs(fract(q.x) - 0.5), abs(fract(q.y) - 0.5));
                pale *= select(1.0, select(0.40, 1.35, (i32(floor(q.x) + floor(q.y)) & 1) == 0), kind == 1) * (1.0 - 0.4 * smoothstep(0.485, 0.495, joint) * sharp);
            } else if (kind == 2) {
                let k = floor(p.z / 0.14);
                let j = floor(p.x / 1.3 + 0.37 * k);
                pale = vec3f(0.62, 0.36, 0.19) * (0.72 + 0.5 * fract(k * 0.618 + j * 0.37)) * (1.0 + 0.25 * noised(vec3f(p.x * 3.0, p.z * 60.0, k), 1024).x * sharp) * (1.0 - 0.5 * smoothstep(0.46, 0.49, abs(fract(p.z / 0.14) - 0.5)) * sharp);
            } else { pale *= 1.1 + 0.5 * step(0.35, noised(vec3f(p.xz * 42.0, 3.0), 1024).x) * sharp - 0.4 * step(0.35, noised(vec3f(p.xz * 37.0, 9.0), 1024).x) * sharp; }
            o = (mean * 0.8 + 0.02) * pale;
            o += 0.16 * shop_wall(vec2f(p.x + d.x * (deep_ - t), abs(d.y) * (deep_ - t)), lod + 2.0);
        }
    } else { o = shop_wall(vec2f(select(7.5 - p.z, p.z + 0.5, p.x < 4.0), p.y), lod + 0.3) * 0.62; }
    // (Between its two pictures a pillar.)
    if (t == deep_) { o = mix(o, shop_wall(vec2f(p.x, 1.6), 7.0) * 0.55, smoothstep(0.09 + f, 0.09 - f, abs(p.x - 4.0))); }
    // (Darker into the corners.)
    o *= 0.62 + 0.38 * smoothstep(0.0, 0.7, min(min(p.x, 8.0 - p.x), min(p.y, high - p.y)) + (1.0 - p.z / deep_));
    let half_ = 0.52 * deep_;
    if (t > half_) {
        let q = p0 + d * half_;
        // (What is on the floor of the shop throws its shade back there.)
        let s = shop_plane(shop_middles, q.x, q.y / 2.0, 0.0, 0.4375, lod);
        o = o * (1.0 - s.a) + s.rgb;
    }
    if (t > 0.32) {
        let q = p0 + d * 0.32;
        // (What hangs at the top hangs from the ceiling, wherever that is, and is always of its own trade: its sign is there.)
        let top = q.y > high - 0.9 && high > 3.2;
        if (top || q.y < 2.35 || high <= 3.2) {
            let s = shop_plane(select(shop_fronts, vec2i(trade, -1), q.y > min(high, 3.2) - 0.86), q.x, min(select(q.y, q.y - high + 3.2, top) / 3.2, 0.996), 0.4375, 1.0, lod);
            o = o * (1.0 - s.a) + s.rgb;
        }
    }
    // (Its lamps: white, warm, cold, some of them rosy.)
    o *= select(select(select(vec3f(1.06, 0.95, 1.02), vec3f(0.90, 0.99, 1.10), h2.z < 0.85), vec3f(1.10, 0.97, 0.80), h2.z < 0.60), vec3f(1.0), h2.z < 0.30) * (0.82 + 0.36 * h3.x);
    // In a few a blind let down a little, in others a tube along the pane.
    let from_top = high - p0.y;
    if (h3.y > 0.78 && from_top < 0.62) { o = mix(o, (shop_name(trade, vec2f(0.03, 0.5), 3.0) * 0.5 + 0.05) * (0.7 + 0.3 * sin(from_top * 157.0) * smoothstep(0.02, 0.006, f)), smoothstep(0.62, 0.62 - 2.0 * f, from_top) * 0.92); }
    if (h3.y < 0.10) { let q = min(min(p0.x, 8.0 - p0.x), min(p0.y - 0.05, from_top)) - 0.10; o += normalize(shop_name(trade, vec2f(0.5, 0.5), 3.0) + 0.03) * (3.5 * smoothstep(0.012 + f, 0.012 - f, abs(q)) + 0.25 * exp(-abs(q) * 14.0)); }
    // The floor between two storeys; a shop in a few is shut, one lamp left on at the back.
    o *= 1.0 - 0.92 * smoothstep(0.14 + f, 0.14 - f, abs(c.y - round(c.y / high) * high)) * step(0.5, round(c.y / high));
    if (h.z > 0.90) { o *= 0.10 + 0.10 * smoothstep(1.0, 3.0, t); }
    return o * 0.17;
}

// ---- what stands before them

const WARE_TINTS: array<vec3f, 24> = array<vec3f, 24>(vec3f(0.022, 0.023, 0.026), vec3f(0.62, 0.57, 0.46), vec3f(0.22, 0.22, 0.225), vec3f(0.42, 0.030, 0.024), vec3f(0.018, 0.085, 0.050), vec3f(0.020, 0.045, 0.130),
    vec3f(0.66, 0.42, 0.030), vec3f(0.58, 0.17, 0.020), vec3f(0.17, 0.018, 0.035), vec3f(0.030, 0.20, 0.22), vec3f(0.13, 0.060, 0.026), vec3f(0.46, 0.37, 0.25), vec3f(0.55, 0.27, 0.075), vec3f(0.13, 0.32, 0.040), vec3f(0.10, 0.038, 0.018),
    vec3f(0.80, 0.42, 0.040), vec3f(0.16, 0.40, 0.60), vec3f(0.62, 0.20, 0.30), vec3f(0.13, 0.14, 0.15), vec3f(0.46, 0.47, 0.48), vec3f(0.36, 0.12, 0.060), vec3f(0.13, 0.055, 0.26), vec3f(0.13, 0.14, 0.050), vec3f(0.22, 0.075, 0.026));
const WARE_LAMPS: array<vec3f, 6> = array<vec3f, 6>(vec3f(1.0, 0.58, 0.24), vec3f(0.92, 0.96, 1.0), vec3f(1.0, 0.07, 0.04), vec3f(0.10, 1.0, 0.32), vec3f(0.10, 0.42, 1.0), vec3f(1.0, 0.76, 0.10));

// A band of the sheets of names, a square of the sheets of small signs. (Their first row is at the top.)
// (Four names to a trade: which is the shop's own affair.)
var<private> shop_named: i32 = 0;
fn shop_name(trade: i32, c: vec2f, lod: f32) -> vec3f {
    let k = (trade & 7) + 8 * (shop_named & 1);
    let rim = min(0.5 * exp2(lod) / 64.0, 0.5);
    return shop_lin(textureSampleLevel(shops, soft, vec2f(clamp(c.x, 0.002, 0.998), (f32(15 - k) + clamp(c.y, rim, 1.0 - rim)) / 16.0), 2 * TRADES + 3 * (trade >> 3u) + (shop_named >> 1u), lod).rgb);
}
fn shop_small(n: i32, c: vec2f, lod: f32) -> vec3f {
    let k = n & 15;
    let rim = min(0.5 * exp2(lod) / 256.0, 0.5);
    return shop_lin(textureSampleLevel(shops, soft, (vec2f(f32(k & 3), f32(3 - (k >> 2u))) + clamp(c, vec2f(rim), vec2f(1.0 - rim))) / 4.0, 2 * TRADES + 2 + 3 * (n >> 4u), lod).rgb);
}

// The gold of the statues of Malitia: polished flats, each with its own piece of sky and town in it. It makes no light: by night it
// shows what the lamps around give it.
fn golden(i: PlantOut, n: vec3f, v: vec3f, L: Light, open: f32) -> vec3f {
    let gold = vec3f(0.95, 0.60, 0.17);
    let grain = noised(i.model * 3.1, 1024).x;
    let rough = 0.34 + 0.07 * grain;
    let f = gold + (1.0 - gold) * pow(1.0 - clamp(dot(n, v), 0.02, 1.0), 5.0);
    // (Dull in its folds, and a little everywhere: a mirror alone would be black where nothing shines in it.)
    let dull = gold * (0.26 + 0.04 * grain);
    var col = dull * around(n, L) * (0.25 + 0.75 * open) + city_seen(reflect(-v, n), L, rough) * f * (0.20 + 0.80 * open);
    let nl = dot(n, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5) {
        col += L.sun * i.look.w * tree_shade(i.at + n * 0.4 + G.sun.xyz * 0.3, n) * (dull / PI * nl + glint_of(n, v, G.sun.xyz, rough * rough, gold) * 0.5);
    }
    let lamps = lamps_on(i.at, n, v, 0.16);
    // (`isle_lamps`: on an altar alone, from above and before it.)
    return col + dull * lamps + gold / 0.045 * lamp_shine + gold * isle_lamps() * 0.22 * max(0.5 * n.y + 0.9 * dot(n, v) - 0.15, 0.08);
}

fn ware(i: PlantOut, N: vec3f, v: vec3f, uv_x: vec2f, uv_y: vec2f, L: Light, own: vec2f, night: f32) -> vec3f {
    let kind = i32(i.part.x + 0.5) - 44;
    let code = u32(i.part.y + 0.5);
    let open = f32(code & 63u) / 63.0;
    let key = i32((code >> 12u) & 63u);
    let tint = i32((code >> 18u) & 31u);
    let trade = shop_trade(key, shop_own);
    shop_named = shop_variant(key, shop_own);
    let c = i.uv;
    let fw = max(abs(uv_x), abs(uv_y));
    let f = max(max(fw.x, fw.y), 1e-5);
    let fine = smoothstep(0.012, 0.003, f);
    let lit = 0.10 * u.sun.w + 0.62 * night;
    if (kind == 17) {
        // The sign with the name of a great square: a poster lit from behind, less at its rim.
        let sheet = poster(u32(i.look.y * 16777216.0 + 0.5), fract(own.x * 91.7 + own.y * 47.3), c, fw, tint == 1);
        let rim = abs(c - 0.5) * 2.0;
        return dull_lit(i, N, N, sheet * 0.55, L, night, 1.0) + sheet * (1.0 - 0.16 * (rim.x * rim.x * rim.x + rim.y * rim.y * rim.y)) * (0.07 * u.sun.w + 0.032 * night);
    }
    // (Of the signs that hover: a globe, softer at its rim; a projector, a dark glass by day; the suspensors, faint.)
    if (kind == 10 && tint == 6) { let nv = clamp(dot(N, v), 0.0, 1.0); return mix(vec3f(1.0, 0.50, 0.17), vec3f(1.0, 0.70, 0.38), nv) * lit * (0.45 + 0.75 * nv); }
    if (kind == 10 && tint == 7) { return dull_lit(i, N, N, vec3f(0.04), L, night, 1.0) + WARE_LAMPS[1] * night * 1.2; }
    if (kind == 10 && tint == 10) { return WARE_LAMPS[4] * lit * 0.22; }
    if (kind == 10) { return WARE_LAMPS[tint % 6] * lit * 1.1; }
    if (kind == 11) {
        // (One tube in a dozen flickers.)
        let bad = select(1.0, step(0.25, fract(sin(floor(u.cam.w * 12.0) * 12.9898) * 43758.5)), fract(own.y * 31.0 + f32(key) * 0.37) > 0.92);
        return (WARE_LAMPS[tint % 6] + 0.08) * lit * 1.1 * bad;
    }
    if (kind == 18) { return golden(i, N, v, L, open); }
    var alb = vec3f(0.0);
    if (tint == 24) { alb = shop_name(trade, vec2f(0.03, 0.5), 3.0) * 0.55 + 0.01; }
    else if (tint == 25) { alb = WARE_TINTS[array<i32, 14>(1, 6, 16, 11, 1, 3, 17, 7, 19, 9, 4, 8, 20, 5)[(trade * 5 + shop_named) % 14]]; }
    else { alb = WARE_TINTS[min(tint, 23)]; }
    var rough = 0.55;
    var glow = vec3f(0.0);
    var n = N;
    let at = i.model * 1.0;
    let dirt = noised(at * 1.7 + own.x * 40.0, 1024).x;
    let grit = noised(at * 23.0, 4096).x * fine;
    switch (kind) {
        case 0: { rough = 0.28; alb *= 1.0 + 0.12 * dirt + 0.05 * grit; let chip = smoothstep(0.55, 0.70, dirt * 0.6 + grit * 0.7); alb = mix(alb, vec3f(0.12, 0.10, 0.085), chip * 0.6); }
        case 1: {
            // (Bands of a hand and a half, a hem, its cloth lit through.)
            let e = abs(fract(c.x / 0.36) - 0.5) - 0.25;
            alb = mix(alb, vec3f(0.60, 0.56, 0.47), clamp(0.5 - e * 0.36 / max(fw.x, 1e-4), 0.0, 1.0));
            alb *= 0.92 + 0.10 * dirt + 0.08 * sin(c.x * 2400.0) * smoothstep(0.0012, 0.0004, f);
            rough = 0.95;
            glow = alb * vec3f(1.0, 0.80, 0.56) * night * 0.030;
        }
        case 2: { alb *= 0.90 + 0.14 * dirt + 0.10 * sin((c.x + c.y) * 1900.0) * smoothstep(0.0014, 0.0005, f); rough = 0.95; glow = alb * night * 0.012; }
        case 3: {
            // Cardboard: a strip of tape, a print, corners gone soft.
            alb = vec3f(0.30, 0.185, 0.095) * (0.9 + 0.2 * fract(f32(tint) * 0.37)) * (1.0 + 0.10 * dirt + 0.05 * grit);
            alb = mix(alb, vec3f(0.42, 0.30, 0.17), smoothstep(0.028 + f, 0.028 - f, abs(c.x)));
            let q = abs(c - vec2f(0.10, 0.12));
            alb = mix(alb, alb * 0.25, step(max(q.x * 0.5, q.y), 0.03) * step(0.4, fract(c.x * 90.0 + floor(c.y * 60.0) * 0.3)) * fine);
            rough = 0.9;
        }
        case 4: {
            // Planks a hand wide.
            let k = floor(c.y / 0.11);
            let g = noised(vec3f(c.x * 2.2, c.y * 42.0, k * 7.3 + own.x * 9.0), 1024).x;
            alb = mix(vec3f(0.22, 0.115, 0.050), vec3f(0.34, 0.205, 0.105), fract(k * 0.618)) * (1.0 + 0.32 * g) * (1.0 - 0.75 * smoothstep(0.445, 0.485, abs(fract(c.y / 0.11) - 0.5)) * smoothstep(0.03, 0.008, f));
            rough = 0.65;
        }
        case 5: {
            // A crate's sides are all holes, but for its rim.
            let q = abs(fract(c / vec2f(0.075, 0.06)) - 0.5);
            alb *= 1.0 - 0.80 * step(max(q.x, q.y), 0.30) * smoothstep(0.030, 0.010, f);
            rough = 0.45;
        }
        case 6: {
            let lod = clamp(log2(max(fw.x * 1024.0, fw.y * 64.0)) - 0.4, 0.0, 6.0);
            alb = shop_name(trade, c, lod);
            glow = alb * lit * 0.30;
            rough = 0.3;
        }
        case 7: {
            let lod = clamp(log2(max(fw.x, fw.y) * 256.0) - 0.4, 0.0, 7.0);
            var n_ = select(tint + 7, tint + 15, tint > 8);
            // (25 on: any poster of the town, but for the fronts of the vending machines.)
            if (tint > 24) { n_ = i32(grain3(vec3f(f32(key), f32(tint), floor(shop_own * 61.0))).x * 55.99); if (n_ == 4 || n_ == 5) { n_ += 43; } n_ = (n_ & 7) + 8 + 16 * (n_ >> 3u); }
            if (tint == 0) { n_ = trade + 8 * (trade >> 3u); }
            alb = shop_small(n_, c, lod);
            // (What is only painted or chalked does not shine.)
            let own_light = select(select(0.0, 0.20, tint > 4 && tint < 9), 0.30, tint == 0);
            glow = alb * lit * own_light;
            rough = 0.4;
        }
        case 8: {
            let s = fract(c.y / 0.085) - 0.5;
            let up = s * 1.5 * smoothstep(0.05, 0.015, f);
            n = normalize(N + vec3f(0.0, up, 0.0));
            alb *= 0.75 + 0.35 * smoothstep(0.5, 0.36, abs(s)) + 0.18 * dirt;
            rough = 0.45;
        }
        case 9: {
            // Blades behind a grille of rings.
            let r = length(c);
            let a = atan2(c.y, c.x);
            let turn = a + u.cam.w * (2.0 + 5.0 * fract(own.x * 17.0));
            let blade = smoothstep(0.1, 0.3, abs(fract(turn * 3.0 / 6.2831853) - 0.5));
            alb = mix(vec3f(0.24, 0.245, 0.25), vec3f(0.012) + 0.055 * blade, step(r, 0.90));
            let ring = smoothstep(0.30 + f * 9.0, 0.12, abs(fract(r * 9.0) - 0.5) * 2.0) * step(r, 0.90);
            let bar = smoothstep(0.02 + f, 0.02 - f, min(abs(c.x), abs(c.y))) * step(r, 0.90);
            alb = mix(alb, vec3f(0.20), max(ring * smoothstep(0.06, 0.02, f), max(bar, step(r, 0.16))));
        }
        case 12: {
            let lod = clamp(log2(f * 256.0) - 0.4, 0.0, 7.0);
            alb = shop_lin(textureSampleLevel(shops, soft, vec2f(fract(c.x / 4.0), clamp(c.y / 3.2, 0.004, 0.99)), trade, lod).rgb);
            glow = alb * lit * 0.10;
        }
        case 13: { alb = vec3f(0.020, 0.020, 0.021); rough = 0.7; }
        case 14: { alb = vec3f(0.05); rough = 0.12; }
        case 16: {
            // Glazed tiles: squares or long ones in bond, a few of another shade, a few in the shop's second colour.
            let long = (shop_named & 1) == 1;
            let e = select(vec2f(0.10, 0.10), vec2f(0.20, 0.075), long);
            let q0 = c / e;
            let q = vec2f(q0.x + select(0.0, 0.5 * floor(q0.y), long), q0.y);
            let j = floor(q);
            let g = grain3(vec3f(j, 5.0));
            let edge = (vec2f(0.5) - abs(fract(q) - 0.5)) * e;
            let seen = smoothstep(0.02, 0.006, f);
            alb *= mix(1.0, 0.80 + 0.40 * g.x, seen);
            if (!long) { alb = mix(alb, vec3f(0.60, 0.56, 0.47), step(1.5, abs(((j.x + 2.0 * j.y) % 5.0 + 5.0) % 5.0 - 2.0)) * 0.8); }
            alb = mix(alb, vec3f(0.16, 0.155, 0.145), smoothstep(0.004 + f, 0.004, min(edge.x, edge.y)) * seen);
            // (Each lies a little askew: the street breaks in them.)
            n = normalize(N + (g - 0.5) * 0.05 * seen);
            rough = 0.10;
        }
        default: { alb *= 1.0 + 0.16 * dirt + 0.12 * grit; rough = 0.85; }
    }
    // Soiled at the foot of the wall, as all that stands in a street.
    if (kind != 6 && kind != 7 && kind != 12) { alb *= 1.0 - 0.20 * smoothstep(-0.1, 0.7, dirt); }
    if (of_glass()) {
        // (Towns of one hue: what stands in their streets leans to it.)
        alb = mix(alb, panes_hue(G.rock.rgb) * dot(alb, vec3f(0.30, 0.55, 0.15)), 0.55);
        glow = mix(glow, town_hue(key & 3, own) * dot(glow, vec3f(0.4)), 0.55);
    }
    let shine = select(0.04, 0.62, kind == 14);
    let nv = clamp(dot(n, v), 0.02, 1.0);
    let polish = (1.0 - rough) * (1.0 - rough);
    // (The light of the canopy falls from above, little of it gets to the sides and to the foot of things.)
    let foot = smoothstep(0.0, 1.3, i.model.y - select(DECK_AT, 0.0, i.model.y < DECK_AT * 0.5));
    let above = (0.22 + 0.78 * smoothstep(-0.6, 1.0, n.y)) * (0.45 + 0.55 * foot);
    var col = dull_lit(i, n, N, alb * above, L, night, 0.35 + 0.65 * open);
    col += city_seen(reflect(-v, n), L, rough) * (shine + (1.0 - shine) * pow(1.0 - nv, 5.0)) * polish * (0.35 + 0.65 * open);
    let nl = dot(n, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5 && polish > 0.05) { col += L.sun * i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N) * glint_of(n, v, G.sun.xyz, max(rough * rough, 0.03), vec3f(shine)) * 0.5; }
    return col + glow;
}
