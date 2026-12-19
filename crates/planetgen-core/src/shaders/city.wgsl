// ---------------------------------------------------------------- cities
//
// Ecumenopolis: a world built over. The planet is tiled into megadistricts (Voronoi cells on
// the sphere), each with its own plan, orientation, scale and character:
//   1 concentric rings around a hub megastructure, radial avenues doubling outwards so the
//     blocks stay square (the dartboard of a capital world);
//   2 a hexagonal hive: hexagonal superblocks, a round tower in each, spokes to the corners,
//     lots on a triangular lattice;
//   3 a grid of long blocks, avenues every few blocks, diagonal boulevards, a central park;
//   4 an organic old town: irregular blocks along warped streets.
// Inside, four levels: the avenues, the streets, the lanes between the lots and the buildings,
// each fading in as the texels can hold it. Every coverage is box-filtered over a texel, so the
// mean tone by day and the mean light by night stay the same at any zoom. The borders between
// districts are transit corridors (spines of light at night) or canals.
// Appended to generate.wgsl (reads its uniforms and hash33).

const TAU: f32 = 6.2831853;

fn city_on() -> bool { return g.city[0].x > 0.0; }

// Fraction of a texel `px` wide covered by a line of half-width `hw`, `x` away from it.
fn line_cov(x: f32, hw: f32, px: f32) -> f32 {
    let a = abs(x);
    return clamp((min(a + px * 0.5, hw) - max(a - px * 0.5, -hw)) / px, 0.0, 1.0);
}

// A family of lines `period` apart: sharp where the texels resolve them, their mean coverage
// where they do not.
fn lines_cov(dist: f32, hw: f32, period: f32, px: f32) -> f32 {
    let mean = min(2.0 * hw / period, 1.0);
    return mix(mean, line_cov(dist, hw, px), smoothstep(2.5, 5.0, period / px));
}

// Inside a disc of radius `r` (`x` from its centre), box-filtered.
fn disc_cov(x: f32, r: f32, px: f32) -> f32 {
    return clamp((r - x) / px + 0.5, 0.0, 1.0);
}

fn fold(t: f32) -> f32 { return abs(fract(t + 0.5) - 0.5); }

// ---------------------------------------------------------------- megadistricts

struct District {
    c: vec3f,       // centre on the sphere
    e1: vec3f,      // its own axes on the tangent plane (each district turned its own way)
    e2: vec3f,
    id: vec3f,      // hash of the district
    pair: f32,      // hash of the nearest border, shared by the two districts it parts
    border: f32,    // distance to that border (radians)
    size: f32,      // distance from the centre to the border, roughly (radians)
}

// Districts per unit of direction.
fn city_freq() -> f32 { return 4.0 / g.city[0].w; }

fn district_site(c: vec3f) -> vec3f { return c + 0.15 + 0.7 * hash33(c); }

fn district_at(d0: vec3f) -> District {
    let f = city_freq();
    let off = g.v[5].xyz * 0.37 + vec3f(11.3, 7.1, 3.7);
    // The borders bend gently: corridors follow the lie of the land, not ruled lines.
    let wq = d0 * f * 0.8 + off.zxy;
    let d = normalize(d0 + vec3f(snoise(wq), snoise(wq + 3.1), snoise(wq + 7.7)) * (0.05 / f));
    let p = d * f + off;
    let cell = floor(p);
    var best = 1e9;
    var bq = vec3f(0.0);
    var bc = vec3f(0.0);
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = cell + o;
        let q = district_site(c);
        let dd = dot(p - q, p - q);
        if (dd < best) { best = dd; bq = q; bc = c; }
    }
    // Exact distance to the borders (bisector planes), measured along the surface: a plane
    // that cuts the sphere at a slant leaves a wider strip on it.
    var border = 1e9;
    var pair = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = bc + o;
        let q = district_site(c);
        let dq = q - bq;
        let l2 = dot(dq, dq);
        if (l2 < 1e-6) { continue; }
        let n = dq * inverseSqrt(l2);
        let pd = dot(bq + dq * 0.5 - p, n);
        let nt = length(n - d * dot(n, d));
        let sd = pd / max(nt, 0.3);
        if (sd < border) {
            border = sd;
            pair = hash33(c + bc + vec3f(0.37, 0.11, 0.73)).x;
        }
    }
    var o: District;
    o.id = hash33(bc * 1.37 + vec3f(5.1, 9.3, 1.7));
    o.c = normalize(bq - off);
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(o.c.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let a1 = normalize(cross(up, o.c));
    let a2 = cross(o.c, a1);
    let ang = o.id.z * TAU;
    o.e1 = a1 * cos(ang) + a2 * sin(ang);
    o.e2 = cross(o.c, o.e1);
    o.border = max(border, 0.0) / f;
    o.pair = pair;
    o.size = 0.6 / f;
    return o;
}

// Position on the district's tangent plane (gnomonic), in radians near the centre.
fn district_uv(dist: District, d: vec3f) -> vec2f {
    let l = d / max(dot(d, dist.c), 0.2);
    return vec2f(dot(l, dist.e1), dot(l, dist.e2));
}

// The plan of a district: 1 rings, 2 hive, 3 grid, 4 old town.
fn district_kind(id: vec3f) -> i32 {
    let lay = i32(g.city[0].z + 0.5);
    if (lay > 0) { return lay; }
    if (id.x < 0.36) { return 1; }
    if (id.x < 0.56) { return 2; }
    if (id.x < 0.8) { return 3; }
    return 4;
}

// ---------------------------------------------------------------- district plans

struct Plan {
    d0: f32,       // distance to the nearest avenue (radians)
    w0: f32,       // width of that avenue (1 normal, more for the great rings)
    d1: f32,       // to the nearest street (avenues included)
    d2: f32,       // to the nearest lane between lots (streets included)
    t0: f32,       // spacing of the avenues, streets and lanes (for their fade-in)
    t1: f32,
    t2: f32,
    q: vec2f,      // position along the lot, for the buildings (radians)
    block: vec3f,  // hash of the block
    lot: vec3f,    // hash of the lot
    sblock: vec3f, // hash of the superblock (between avenues): quarters of their own tone
    hub: f32,      // 0..1 on a hub megastructure; its tiers in `tier`, radius 0..1 in `hubx`
    tier: f32,
    hubx: f32,
    tower: f32,    // 0..1 on a round tower (hive centres)
    park: f32,     // the plan itself leaves a park here
}

fn plan_empty() -> Plan {
    var o: Plan;
    o.d0 = 1e3;
    o.w0 = 1.0;
    o.d1 = 1e3;
    o.d2 = 1e3;
    o.t0 = 1.0;
    o.t1 = 1.0;
    o.t2 = 1.0;
    o.q = vec2f(0.0);
    o.block = vec3f(0.5);
    o.lot = vec3f(0.5);
    o.sblock = vec3f(0.5);
    o.hub = 0.0;
    o.tier = 0.0;
    o.hubx = 1.0;
    o.tower = 0.0;
    o.park = 0.0;
    return o;
}

// Concentric rings around a hub. Ring spacing breathes (wide boulevards, tighter streets),
// each ring band has its own number of streets, radial avenues double at every other great
// ring so the blocks keep their proportions, and some of them are grand avenues.
fn plan_rings(uv: vec2f, P: f32, h: vec3f, px: f32) -> Plan {
    var o = plan_empty();
    let r = length(uv);
    let a = atan2(uv.y, uv.x);
    // Monotonic warp of the radius: rings stay circles, their spacing varies.
    let rw = r + P * 0.18 * sin(r / P * 1.7 + h.x * TAU);
    let t0 = rw / P;
    let k0 = floor(t0);
    let hk = hash33(vec3f(k0, h.y * 37.0, 2.0));
    let n = 2.0 + floor(hk.x * 4.0);
    let T1 = P / n;
    let f0 = fract(t0) * n;
    let band = floor(log2(max(t0, 1.0)));
    let N = (6.0 + 2.0 * floor(h.z * 3.0)) * exp2(band);
    let s = (a / TAU + 0.5) * N + h.x;
    let arc = TAU * max(r, 1e-6) / N;
    // Streets between the radial avenues: as many as keep the blocks about square in the ring.
    let m = max(1.0, round(TAU * (k0 + 0.5) * P / N / T1));
    let s1 = s * m;
    let ks = floor(s + 0.5);
    // Great rings every third ring, grand radial avenues every other (or fourth) spoke.
    let great_ring = i32(floor(t0 + 0.5)) % 3 == 0;
    let grand = hash33(vec3f(ks, band, h.z * 11.0)).x < 0.35;
    let dr0 = fold(t0) * P;
    let ds0 = fold(s) * arc;
    o.w0 = select(select(1.0, 1.7, grand), select(1.0, 1.9, great_ring), dr0 < ds0);
    o.d0 = min(dr0, ds0);
    o.d1 = min(min(fold(f0) * T1, fold(s1) * arc / m), o.d0);
    // Lots: across the ring band and along it, counted per block so the lines do not jump.
    let T2 = T1 / 4.0;
    let kb = floor(f0);
    let arc_b = TAU * (k0 * P + (kb + 0.5) * T1) / (N * m);
    let nl = max(1.0, round(arc_b / T2));
    let s2 = s1 * nl;
    let t2 = fract(f0) * 4.0;
    o.d2 = min(min(fold(t2) * T2, fold(s2) * arc / (m * nl)), o.d1);
    o.t0 = P;
    o.t1 = T1;
    o.t2 = T2;
    o.q = vec2f(fract(t2) * T2, fract(s2) * arc / (m * nl));
    o.sblock = hash33(vec3f(k0, floor(s), h.x * 71.0 + 5.0));
    o.block = hash33(vec3f(k0 * 8.0 + kb, floor(s1), h.y * 91.0 + 0.5));
    o.lot = hash33(vec3f(floor(t2) + kb * 4.0 + k0 * 32.0, floor(s2), h.z * 57.0 + 3.0));
    // The hub: a round megastructure in tiers (an outer terrace of glass, a stone ring, a
    // central dome with its spire), ribbed, ringed by the first great ring.
    let rh = P * (0.5 + 0.35 * h.y);
    if (r < rh + P * 0.1) {
        let x = r / rh;
        o.d0 = abs(r - rh);
        o.w0 = 1.6;
        o.d1 = min(o.d0, min(abs(x - 0.66), abs(x - 0.36)) * rh);
        let ribs = 12.0 + 12.0 * floor(h.x * 2.0);
        o.d2 = min(o.d1, select(1e3, fold((a / TAU + 0.5) * ribs) * TAU * r / ribs, x > 0.36));
        o.t1 = rh * 0.3;
        o.t2 = TAU * rh * 0.5 / ribs;
        o.hub = disc_cov(r, rh, px);
        o.hubx = x;
        o.tier = select(select(1.0, 2.0, x < 0.66), 3.0, x < 0.36);
        o.block = hash33(vec3f(o.tier, 7.0, h.x * 13.0));
        o.lot = hash33(vec3f(floor((a / TAU + 0.5) * ribs), o.tier, h.y * 7.0));
        o.sblock = vec3f(0.5);
    }
    return o;
}

// Pointy hexagonal tiling: offset from the nearest centre (xy) and that centre (zw).
// Centres one unit apart; the hexagon's inradius is 0.5.
fn hex_cell(p: vec2f) -> vec4f {
    let s = vec2f(1.0, 1.7320508);
    let a = p - s * floor(p / s) - s * 0.5;
    let pb = p - s * 0.5;
    let b = pb - s * floor(pb / s) - s * 0.5;
    let gv = select(b, a, dot(a, a) < dot(b, b));
    return vec4f(gv, p - gv);
}

// A hive: hexagonal superblocks, each with a round tower in a ring road, spokes to the
// corners, a hexagonal inner street, lots on a triangular lattice parallel to the sides.
fn plan_hex(uv: vec2f, P: f32, h: vec3f, px: f32) -> Plan {
    var o = plan_empty();
    let S = P * 1.15;
    let hc = hex_cell(uv / S);
    let gv = hc.xy;
    let n1 = vec2f(1.0, 0.0);
    let n2 = vec2f(0.5, 0.8660254);
    let n3 = vec2f(-0.5, 0.8660254);
    let k = vec3f(dot(gv, n1), dot(gv, n2), dot(gv, n3));
    let hx = max(abs(k.x), max(abs(k.y), abs(k.z)));
    let rr = length(gv);
    let hh = hash33(vec3f(hc.zw * 3.7, h.x * 17.0));
    // The district's central hive is a hub: a great tower, no inner streets.
    let central = length(hc.zw) < 0.1;
    let rt = select(0.13 + 0.07 * hh.x, 0.3, central);
    o.d0 = (0.5 - hx) * S;
    o.w0 = 1.0;
    let spokes = min(abs(k.x), min(abs(k.y), abs(k.z)));
    var d1 = min(abs(hx - 0.34), abs(rr - rt * 1.3));
    d1 = min(d1, select(1e3, spokes, rr > rt * 1.3));
    o.d1 = min(d1 * S, o.d0);
    let lat = 14.0;
    let kl = k * lat;
    o.d2 = min(min(fold(kl.x), min(fold(kl.y), fold(kl.z))) * S / lat, o.d1);
    o.t0 = S;
    o.t1 = S * 0.3;
    o.t2 = S / lat;
    o.q = vec2f(fract(kl.x), fract(kl.y)) * S / lat;
    let sector = floor((atan2(gv.y, gv.x) / TAU + 0.5) * 6.0 + 0.5);
    o.block = hash33(vec3f(hc.zw * 5.3 + sector * 0.71, select(0.0, 1.0, hx > 0.34) + h.y * 23.0));
    o.lot = hash33(floor(kl) + vec3f(hc.zw * 31.0, 0.0).xyz + h.z * 7.0);
    o.tower = disc_cov(rr * S, rt * S, px);
    o.d2 = select(o.d2, o.d1, rr < rt);
    o.hubx = rr / rt;
    o.sblock = hh;
    if (central) {
        o.hub = disc_cov(rr * S, 0.46 * S, px);
        o.hubx = rr / 0.46;
        o.tier = select(select(1.0, 2.0, o.hubx < 0.66), 3.0, o.hubx < 0.36);
        o.d1 = min(o.d0, min(abs(rr - 0.3), abs(rr - 0.38)) * S);
        o.d2 = o.d1;
    }
    return o;
}

// A grid of long blocks (avenues every few of them, a diagonal boulevard across some
// districts, a park held in the middle of others).
fn plan_grid(uv: vec2f, P: f32, h: vec3f, px: f32) -> Plan {
    var o = plan_empty();
    let bx = P / (3.0 + floor(h.y * 2.0));
    let by = bx * (1.7 + 1.5 * h.z);
    let mx = 4.0 + floor(h.x * 3.0);
    let my = 2.0 + floor(h.z * 2.0);
    let gx = uv.x / bx;
    let gy = uv.y / by;
    var d0 = min(fold(gx / mx) * bx * mx, fold(gy / my) * by * my);
    if (h.x > 0.45) {
        let nd = normalize(vec2f(1.0, 0.6 + h.y));
        d0 = min(d0, abs(dot(uv, nd)));
    }
    o.d0 = d0;
    o.w0 = 1.0;
    o.d1 = min(min(fold(gx) * bx, fold(gy) * by), d0);
    // Lots: three across the block, more along it.
    let ly = max(2.0, round(by / bx * 3.0));
    let lx = gx * 3.0;
    let lyy = gy * ly;
    o.d2 = min(min(fold(lx) * bx / 3.0, fold(lyy) * by / ly), o.d1);
    o.t0 = bx * mx;
    o.t1 = bx;
    o.t2 = bx / 3.0;
    o.q = vec2f(fract(lx) * bx / 3.0, fract(lyy) * by / ly);
    o.block = hash33(vec3f(floor(gx), floor(gy), h.y * 41.0 + 1.0));
    o.sblock = hash33(vec3f(floor(gx / mx), floor(gy / my), h.x * 43.0 + 6.0));
    o.lot = hash33(vec3f(floor(lx), floor(lyy), h.z * 29.0 + 2.0));
    // A central park in some districts: a few blocks of green with their own paths.
    if (h.y < 0.4 && abs(floor(gx) + 0.5) < 1.6 && abs(floor(gy) + 0.5) < 0.6 + floor(h.z * 2.0)) {
        o.park = 1.0;
    }
    return o;
}

// 2D Voronoi: distance to the nearest border (x) and the hash of the nearest cell (yzw).
fn vor2(p: vec2f, salt: f32) -> vec4f {
    let cell = floor(p);
    var best = 1e9;
    var bq = vec2f(0.0);
    var bc = vec2f(0.0);
    for (var k = 0; k < 9; k++) {
        let c = cell + vec2f(f32(k % 3) - 1.0, f32(k / 3) - 1.0);
        let q = c + 0.1 + 0.8 * hash33(vec3f(c, salt)).xy;
        let dd = dot(p - q, p - q);
        if (dd < best) { best = dd; bq = q; bc = c; }
    }
    var border = 1e9;
    for (var k = 0; k < 25; k++) {
        let c = bc + vec2f(f32(k % 5) - 2.0, f32(k / 5) - 2.0);
        let q = c + 0.1 + 0.8 * hash33(vec3f(c, salt)).xy;
        let dq = q - bq;
        let l2 = dot(dq, dq);
        if (l2 < 1e-6) { continue; }
        border = min(border, dot(bq + dq * 0.5 - p, dq * inverseSqrt(l2)));
    }
    return vec4f(border, hash33(vec3f(bc, salt + 3.0)));
}

// An old town: irregular blocks along bent streets, quarters parted by older main roads.
fn plan_organic(uv: vec2f, P: f32, h: vec3f, px: f32) -> Plan {
    var o = plan_empty();
    let wq = uv / P;
    // A gentle bend only: a stronger warp folds the plane over and the streets turn to marble.
    let w = vec2f(snoise(vec3f(wq * 0.6, h.x * 10.0)), snoise(vec3f(wq * 0.6 + 5.2, h.y * 10.0))) * 0.12
        + vec2f(snoise(vec3f(wq * 1.8, h.z * 10.0)), snoise(vec3f(wq * 1.8 + 1.7, h.x * 10.0))) * 0.025;
    let q = uv + w * P;
    let T1 = P / 3.4;
    let v1 = vor2(q / T1, h.x * 50.0);
    let v0 = vor2(q / (P * 1.25), h.y * 50.0 + 9.0);
    o.d0 = v0.x * P * 1.25;
    o.w0 = 0.8;
    o.d1 = min(v1.x * T1, o.d0);
    // Lots: a small grid turned each block's own way.
    let ang = v1.y * TAU;
    let rq = vec2f(q.x * cos(ang) + q.y * sin(ang), -q.x * sin(ang) + q.y * cos(ang));
    let T2 = T1 / 3.5;
    let lq = rq / vec2f(T2, T2 * (1.0 + v1.z));
    o.d2 = min(min(fold(lq.x) * T2, fold(lq.y) * T2 * (1.0 + v1.z)), o.d1);
    o.t0 = P * 1.25;
    o.t1 = T1;
    o.t2 = T2;
    o.q = fract(lq) * T2;
    o.block = v1.yzw;
    o.sblock = v0.yzw;
    o.lot = hash33(vec3f(floor(lq), v1.y * 77.0));
    return o;
}

// Avenue and corridor sizes, as fractions of the district's avenue spacing P.
fn district_scale(dist: District) -> f32 {
    return 0.11 / city_freq() * (0.75 + 0.5 * dist.id.y);
}

fn plan_at(dist: District, uv: vec2f, px: f32) -> Plan {
    let P = district_scale(dist);
    let h = dist.id;
    switch district_kind(h) {
        case 1: { return plan_rings(uv, P, h, px); }
        case 2: { return plan_hex(uv, P, h, px); }
        case 3: { return plan_grid(uv, P, h, px); }
        default: { return plan_organic(uv, P, h, px); }
    }
}

// ---------------------------------------------------------------- built mass

// Coverage by the streets of each level: avenues (x), streets (y), lanes (z).
fn street_cov(pl: Plan, P: f32, px: f32) -> vec3f {
    let c0 = lines_cov(pl.d0, P * 0.022 * pl.w0, pl.t0, px);
    let c1 = lines_cov(pl.d1, pl.t1 * 0.04, pl.t1, px);
    let c2 = lines_cov(pl.d2, pl.t2 * 0.05, pl.t2, px);
    return vec3f(c0, c1, c2);
}

fn is_park(pl: Plan) -> f32 {
    if (total_city()) { return 0.0; }
    let green = g.city[1].y;
    return max(pl.park, select(0.0, 1.0, pl.block.x < green * 0.2)) * (1.0 - pl.hub);
}

// Points of light `size` apart (one per cell, jittered, each its own brightness): mean 1, so
// they stand in for their average where the texels cannot hold them.
fn light_points(p: vec2f, size: f32, px: f32, salt: f32) -> f32 {
    let v = smoothstep(1.5, 4.0, size / px);
    if (v <= 0.0) { return 1.0; }
    let c = floor(p / size);
    let h = hash33(vec3f(c, salt));
    let ctr = (c + 0.25 + 0.5 * h.xy) * size;
    let rad = size * 0.36;
    let cov = disc_cov(length(p - ctr), rad, px);
    // What disc_cov covers in all, its soft rim included: dividing by it keeps the mean at 1
    // while the points are only a pixel or two across.
    let a0 = max(rad - px * 0.5, 0.0);
    let b0 = rad + px * 0.5;
    let rim = (b0 * b0 * b0 / 6.0 - (b0 * a0 * a0 * 0.5 - a0 * a0 * a0 / 3.0)) * TAU / px;
    let area = (3.14159265 * a0 * a0 + rim) / (size * size);
    let b = select(0.55, 2.2, h.z > 0.75) / 0.9625;
    return mix(1.0, 0.3 + 0.7 * cov / area * b, v);
}

// Height of the built mass (0 the street, about 1 a common block, more for towers and hubs).
fn built_height(pl: Plan, P: f32, px: f32) -> f32 {
    let sc = street_cov(pl, P, px);
    let open = max(max(sc.x, sc.y), sc.z * 0.75);
    let dens = g.city[1].x;
    var lvl = mix(0.3, 1.0, pl.lot.y * pl.lot.y) * (0.55 + 0.45 * pl.block.z) * (0.75 + 0.5 * pl.sblock.x);
    // Now and then a skyscraper, more of them in the dense cities.
    lvl *= 1.0 + 1.6 * smoothstep(0.93 - 0.12 * dens, 1.0, pl.lot.x);
    lvl = mix(lvl, 0.06, is_park(pl));
    lvl = mix(lvl, 2.2, pl.tower);
    lvl = mix(lvl, 0.6 + 0.8 * pl.tier + 2.0 * (1.0 - smoothstep(0.0, 0.08, pl.hubx)), pl.hub);
    return lvl * (1.0 - open) * mix(0.45, 1.0, dens);
}

// ---------------------------------------------------------------- metropolitan masses

// A world built over entirely, seas included: no water, no parks, nothing but city.
fn total_city() -> bool { return g.city[0].x >= 0.999 && g.city[0].y >= 0.999; }

// Where the city burns brightest, at the scale of regions: dense metropolitan masses with
// fractal, splattered edges and scattered satellite towns, over a dimmer sprawl that is never
// dark. x: the dense masses (crisp-edged, 0..1), y: their cores, z: satellite blobs off them,
// w: crystalline patches (glass and metal domes, pale by day, white by night).
fn metro(d: vec3f, px: f32) -> vec4f {
    let s2 = g.v[5].xyz;
    let wq = d * 1.7 + s2.yzx;
    let w = vec3f(fbm(wq, 4, 2.0, 0.5), fbm(wq + 4.1, 4, 2.0, 0.5), fbm(wq + 8.3, 4, 2.0, 0.5));
    let q = d + w * 0.3;
    let mf = 0.3 / px;
    let n = fbm_f(q * 2.4 + s2.zyx, octaves_for(2.4, mf, 2.13, 13.0), 2.13, 0.6);
    let mass = smoothstep(-0.05, 0.01, n);
    let core = smoothstep(0.17, 0.3, n);
    let b = fbm_f(q * 26.0 + s2, octaves_for(26.0, mf, 2.1, 7.0), 2.1, 0.6);
    let sat = smoothstep(0.18, 0.26, b) * (1.0 - mass);
    // Crystalline splashes: small, scattered, ragged, thicker in the cores (glass domes,
    // as many as the setting asks: 35.z, none by default).
    var crys = 0.0;
    if (g.v[35].z > 0.0) {
        let cn = fbm_f(q * 15.0 + s2.xzy + vec3f(2.2), octaves_for(15.0, mf, 2.2, 9.0), 2.2, 0.62);
        crys = smoothstep(0.3, 0.36, cn + 0.08 * core - 0.04 * (1.0 - mass)) * g.v[35].z;
    }
    return vec4f(mass, core, sat, crys);
}

// White-hot points: spires, plazas, stacks. Sparse in the sprawl, crowded in the cores.
fn hot_points(d: vec3f, px: f32, share: f32) -> f32 {
    let size = 0.0045;
    let p = d / size + g.v[5].xyz * 3.1;
    let c = floor(p);
    let h = hash33(c + vec3f(4.4, 1.2, 8.8));
    if (h.x > share) { return share * 0.55 * smoothstep(1.5, 0.5, size / px); }
    let ctr = (c + 0.35 + 0.3 * hash33(c * 1.9)) * size;
    let r = length(d - (ctr - g.v[5].xyz * 3.1 * size));
    // Core and halo stay inside their cell (only that cell is looked at).
    let rad = size * mix(0.05, 0.1, h.y);
    let v = smoothstep(0.5, 1.5, size / px);
    // Up close a point is a lit crown of terraces, not a flat disc.
    var core = disc_cov(r, rad, px);
    let vc = smoothstep(4.0, 10.0, rad / px);
    if (vc > 0.0 && r < rad) {
        let tr = r / rad * 4.0;
        core *= mix(1.0, 0.3 + 0.7 * line_cov(abs(fract(tr + 0.5) - 0.5) * rad / 4.0, rad * 0.04, px) + (1.0 - smoothstep(0.08, 0.25, r / rad)), vc);
    }
    return mix(share * 0.55, core * mix(3.0, 7.0, h.z) + disc_cov(r, rad * 2.8, px) * 0.35, v);
}

// ---------------------------------------------------------------- megastructures
//
// Sigils of a capital world, laid over the city: nested rings (or triangles, squares,
// hexagons) around a beacon, giant arcs crossing whole regions, spokes, small targets on the
// rings, all joined in a network; and a tiling of the whole sphere into hexagons. Lines of
// gold by day, of golden light by night.

// A band `hw` wide: the whole band from afar; up close, two bright rails along its edges
// and a centre line over a dimmer deck.
fn band_cov(dist: f32, hw: f32, px: f32) -> f32 {
    let c = line_cov(dist, hw, px);
    let v = smoothstep(3.0, 7.0, hw / px);
    if (v <= 0.0) { return c; }
    let rails = line_cov(abs(dist) - hw * 0.8, hw * 0.1, px);
    let lane = line_cov(dist, hw * 0.06, px);
    return c * mix(1.0, max(0.25, max(rails, lane * 0.8)), v);
}

// A megastructure node in cell `c` of a layer: centre on the sphere (xyz) and size (w),
// w < 0 if the cell holds none. Only cells the sphere passes through hold one, so no two
// nodes stand stacked over the same spot.
fn mono_node(c: vec3f, f: f32, prob: f32, r0: f32, r1: f32, salt: f32, off: vec3f) -> vec4f {
    let h = hash33(c + vec3f(salt * 3.1, 1.7, 9.2));
    if (h.x > prob) { return vec4f(0.0, 0.0, 0.0, -1.0); }
    let qo = c + 0.2 + 0.6 * hash33(c * 1.37 + vec3f(salt)) - off;
    if (abs(length(qo) - f) > 0.5) { return vec4f(0.0, 0.0, 0.0, -1.0); }
    return vec4f(normalize(qo), mix(r0, r1, h.y * h.y));
}

// The shape of a node: x its sides (0 a circle, 3 a triangle, 4 a square, 6 a hexagon), y its
// turn, z its circumradius and w its apothem for a size of 1. Polygons reach a little past
// the circle so that they cover about as much ground.
fn node_shape(c: vec3f, salt: f32) -> vec4f {
    let h = hash33(c * 3.17 + vec3f(salt * 1.9, 7.7, 0.4));
    var k = g.city[2].w;
    if (k > 3.5) { k = floor(h.x * 3.999); }
    if (k > 2.5) { return vec4f(6.0, h.y * TAU, 1.04, 1.04 * 0.8660254); }
    if (k > 1.5) { return vec4f(4.0, h.y * TAU, 1.12, 1.12 * 0.7071068); }
    if (k > 0.5) { return vec4f(3.0, h.y * TAU, 1.3, 1.3 * 0.5); }
    return vec4f(0.0, 0.0, 1.0, 1.0);
}

// A tangent frame at `ctr` on the sphere.
fn node_e1(ctr: vec3f) -> vec3f {
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(ctr.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    return normalize(cross(up, ctr));
}

// The distance from the centre of a regular polygon measured along the normal of its
// nearest side (so its sides are the lines metric = apothem, and bands around them keep an
// even width), r itself for a circle. x: metric, y: angle to that side's normal, z: the side.
fn poly_metric(r: f32, a: f32, sh: vec4f) -> vec3f {
    if (sh.x < 0.5) { return vec3f(r, 0.0, 0.0); }
    let sec = TAU / sh.x;
    let t = (a - sh.y) / sec;
    let k = round(t);
    let phi = (t - k) * sec;
    return vec3f(r * cos(phi), phi, k - sh.x * floor(k / sh.x));
}

// Where a link leaves a node toward the direction `at` (an angle in the node's frame): on
// the ring of a circle, from the nearest corner of a polygon.
fn node_port(ctr: vec3f, R: f32, sh: vec4f, at: f32) -> vec3f {
    let e1 = node_e1(ctr);
    let e2 = cross(ctr, e1);
    var ac = at;
    if (sh.x > 0.5) {
        let sec = TAU / sh.x;
        ac = sh.y + sec * (round((at - sh.y) / sec - 0.5) + 0.5);
    }
    let rc = R * sh.z;
    return normalize(ctr * cos(rc) + (e1 * cos(ac) + e2 * sin(ac)) * sin(rc));
}

// The metric of `d` around a node (r for a circle; see poly_metric).
fn node_metric(d: vec3f, ctr: vec3f, sh: vec4f) -> f32 {
    let e1 = node_e1(ctr);
    let e2 = cross(ctr, e1);
    let v = d - ctr;
    return poly_metric(length(v), atan2(dot(v, e2), dot(v, e1)), sh).x;
}

// The links of a layer's network: each node joined to its neighbours (the cells around its
// own) by a straight conduit, from ring to ring between circles, from corner to corner
// between polygons, a port where it meets each one. x: lines, y: ports.
fn monument_links(d: vec3f, px: f32, f: f32, prob: f32, r0: f32, r1: f32, salt: f32) -> vec2f {
    let off = g.v[5].xyz * 0.29 + vec3f(salt * 5.3, salt * 3.7, salt * 2.9);
    let cell = floor(d * f + off);
    var line = 0.0;
    var port = 0.0;
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let a = mono_node(c, f, prob, r0, r1, salt, off);
        if (a.w < 0.0) { continue; }
        let sa = node_shape(c, salt);
        let ea1 = node_e1(a.xyz);
        let ea2 = cross(a.xyz, ea1);
        // The 18 cells sharing a face or an edge with this one.
        for (var j = 0; j < 27; j++) {
            let e = vec3f(f32(j % 3) - 1.0, f32((j / 3) % 3) - 1.0, f32(j / 9) - 1.0);
            let nz = abs(e.x) + abs(e.y) + abs(e.z);
            if (nz < 0.5 || nz > 2.5) { continue; }
            let cb = c + e;
            // Each link exists or not, the same seen from either end; diagonals rarer.
            let le = hash33(c + cb + vec3f(salt * 0.37, 4.1, 2.6));
            if (le.x > select(0.8, 0.4, nz > 1.5)) { continue; }
            let b = mono_node(cb, f, prob, r0, r1, salt, off);
            if (b.w < 0.0) { continue; }
            let ab = length(b.xyz - a.xyz);
            if (length(d - a.xyz) > ab + 0.01) { continue; }
            let w = min(a.w, b.w) * mix(0.012, 0.024, le.y);
            // The two ends: each node's port facing the other.
            let ta = b.xyz - a.xyz * dot(a.xyz, b.xyz);
            let pa = node_port(a.xyz, a.w, sa, atan2(dot(ta, ea2), dot(ta, ea1)));
            let sb = node_shape(cb, salt);
            let eb1 = node_e1(b.xyz);
            let eb2 = cross(b.xyz, eb1);
            let tb = a.xyz - b.xyz * dot(a.xyz, b.xyz);
            let pb = node_port(b.xyz, b.w, sb, atan2(dot(tb, eb2), dot(tb, eb1)));
            // The port on this node.
            port = max(port, disc_cov(length(d - pa), w * select(2.2, 2.8, sa.x > 0.5), px));
            let n = normalize(cross(pa, pb));
            let across = abs(dot(d, n));
            if (across > w * 3.0 + px) { continue; }
            let between = dot(cross(pa, d), n) > 0.0 && dot(cross(d, pb), n) > 0.0;
            if (!between) { continue; }
            // Outside both nodes: the conduit stops at their outer rings.
            if (node_metric(d, a.xyz, sa) > a.w * sa.w && node_metric(d, b.xyz, sb) > b.w * sb.w) {
                line = max(line, band_cov(across, w, px));
            }
        }
    }
    return vec2f(line, port);
}

// One scale of megastructures: cells `1/f` wide, a structure in a share `prob` of them,
// size r0..r1 (radians). Circles, triangles, squares or hexagons, nested. Giants are a few
// great arcs (or sides) only. x: lines, y: soft glow inside the rings, z: beacons.
fn monument_layer(d: vec3f, px: f32, f: f32, prob: f32, r0: f32, r1: f32, giant: bool, salt: f32) -> vec3f {
    let off = g.v[5].xyz * 0.29 + vec3f(salt * 5.3, salt * 3.7, salt * 2.9);
    let p = d * f + off;
    let cell = floor(p);
    var line = 0.0;
    var fill = 0.0;
    var hot = 0.0;
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let node = mono_node(c, f, prob, r0, r1, salt, off);
        if (node.w < 0.0) { continue; }
        let ctr = node.xyz;
        let sh = node_shape(c, salt);
        let poly = sh.x > 0.5;
        // R: the apothem of the outer ring (its radius for a circle).
        let R = node.w * sh.w;
        let v = d - ctr;
        let r = length(v);
        if (r > node.w * sh.z * 2.4) { continue; }
        let e1 = node_e1(ctr);
        let e2 = cross(ctr, e1);
        let a = atan2(dot(v, e2), dot(v, e1));
        let pm = poly_metric(r, a, sh);
        let m = pm.x;
        let hk = hash33(c * 2.11 + vec3f(salt * 5.0, 0.3, 0.9));
        let w = node.w * select(mix(0.005, 0.012, hk.x), mix(0.0025, 0.005, hk.x), giant);
        // Rings, unevenly spaced; some full, some arcs (some sides only), some ticked.
        let n = select(3.0 + floor(hk.y * 7.0), 1.0 + floor(hk.y * 2.5), giant);
        let t = m / R * n;
        for (var j = -1; j <= 1; j++) {
            let kk = round(t) + f32(j);
            if (kk < 1.0 || kk > n) { continue; }
            let hr = hash33(vec3f(kk, c.x + c.z * 1.3, c.y + salt));
            let rad = (kk + select(0.35, 0.0, kk >= n) * (hr.x - 0.5)) / n * R;
            var arc = 1.0;
            if (hr.y > select(0.5, 0.15, giant)) {
                if (poly) {
                    // A polygon drops whole sides; the outer one keeps most of them.
                    let hs = hash33(vec3f(pm.z, kk + salt, c.x - c.y));
                    arc = step(select(0.4, 0.25, kk >= n), hs.x);
                } else {
                    let a0 = hr.z * TAU;
                    let span = select(mix(0.7, 2.7, hr.x), mix(0.4, 1.2, hr.x), giant);
                    let da = abs(fract((a - a0) / TAU + 0.5) - 0.5) * TAU;
                    arc = 1.0 - smoothstep(span - 0.03, span, da);
                }
            }
            if (!giant && hr.y < 0.14) {
                // Ticked ring: a graduation all round it (along the sides of a polygon).
                if (poly) {
                    let side = 2.0 * rad * tan(3.1415927 / sh.x);
                    let sp = side / (6.0 + floor(hr.z * 3.0) * 4.0);
                    let dt = abs(fract(r * sin(pm.y) / sp + 0.5) - 0.5) * sp;
                    arc *= line_cov(dt, sp * 0.18, px) * 0.8 + 0.2;
                } else {
                    let ticks = 36.0 + floor(hr.z * 3.0) * 24.0;
                    let dt = abs(fract(a / TAU * ticks + 0.5) - 0.5) / ticks * TAU * rad;
                    arc *= line_cov(dt, TAU * rad / ticks * 0.18, px) * 0.8 + 0.2;
                }
            }
            line = max(line, band_cov(m - rad, w * mix(0.6, 1.7, hr.z), px) * arc);
        }
        if (giant) { continue; }
        // Spokes between the inner and outer rings: to the corners (and the middle of the
        // sides) of a polygon.
        var ns = select(0.0, 3.0 + floor(hk.z * 3.0) * 2.0, hk.z > 0.3);
        var phase = hk.x;
        if (poly) {
            ns = select(sh.x, sh.x * 2.0, hk.z > 0.65);
            phase = -sh.y / TAU * ns - 0.5 * ns / sh.x;
        }
        if (ns > 0.0 && m > R * 0.22 && m < R * 1.02) {
            let ds = abs(fract(a / TAU * ns + phase + 0.5) - 0.5) / ns * TAU * r;
            line = max(line, line_cov(ds, w * 0.55, px));
        }
        // Small targets: set on the rings of a circle, on the corners of a polygon (all of
        // them), each with its own rings and beacon, in the node's shape.
        let nsat = select(floor(hk.y * 4.5), select(0.0, sh.x, hk.y > 0.35), poly);
        let ring = R * mix(0.55, 0.85, hk.z);
        for (var q = 0; q < 6; q++) {
            if (f32(q) >= nsat) { break; }
            let hq = hash33(c + vec3f(f32(q) * 3.3, 11.0, salt));
            var ar = hq.x * TAU;
            var rr = R * mix(0.45, 1.0, hq.y);
            var rsat = R * mix(0.09, 0.2, hq.z);
            if (poly) {
                ar = sh.y + TAU / sh.x * (f32(q) + 0.5);
                rr = ring * sh.z / sh.w;
                rsat = R * mix(0.1, 0.16, hk.x);
            }
            let sc = ctr * cos(rr) + (e1 * cos(ar) + e2 * sin(ar)) * sin(rr);
            let vs = d - sc;
            let rs = length(vs);
            if (rs < rsat * 1.6) {
                let ms = poly_metric(rs, atan2(dot(vs, e2), dot(vs, e1)), sh).x;
                let nr = 2.0 + floor(hq.z * 3.0);
                let ts = ms / rsat * nr;
                let kd = abs(fract(ts + 0.5) - 0.5) * rsat / nr;
                line = max(line, line_cov(kd, w * 0.5, px) * step(0.5, ts) * step(ts, nr + 0.5));
                hot = max(hot, disc_cov(ms, rsat * 0.1, px));
            }
        }
        // The beacon at the centre (up close, a lit dome in rings, in the node's shape), and
        // a soft glow over the whole structure.
        let rb = R * 0.018;
        var beacon = disc_cov(m, rb, px);
        let vb = smoothstep(4.0, 10.0, rb / px);
        if (vb > 0.0 && m < rb) {
            let tr = m / rb * 5.0;
            beacon *= mix(1.0, 0.25 + 0.75 * line_cov(abs(fract(tr + 0.5) - 0.5) * rb / 5.0, rb * 0.03, px)
                + (1.0 - smoothstep(0.1, 0.35, m / rb)), vb);
        }
        hot = max(hot, beacon);
        fill = max(fill, (1.0 - smoothstep(0.0, R, m)) * (0.5 + 0.5 * hk.x));
    }
    return vec3f(line, fill, hot);
}

// ---------------------------------------------------------------- hexagonal tiling
//
// The whole sphere cut into hexagons, exactly: the cells of a subdivided icosahedron (a
// Goldberg polyhedron), 10 n² + 2 of them, twelve pentagons among them as a sphere needs, one
// on each pole. Walls of gold along every border, a tower at every junction, a beacon at
// every centre; some cells hold a second, smaller hexagon.

const PHI: f32 = 1.618034;

fn hex_grid(d: vec3f, px: f32) -> vec3f {
    let n = g.city[3].w;
    if (n < 0.5) { return vec3f(0.0); }
    var V = array<vec3f, 12>(
        vec3f(-1.0, PHI, 0.0), vec3f(1.0, PHI, 0.0), vec3f(-1.0, -PHI, 0.0), vec3f(1.0, -PHI, 0.0),
        vec3f(0.0, -1.0, PHI), vec3f(0.0, 1.0, PHI), vec3f(0.0, -1.0, -PHI), vec3f(0.0, 1.0, -PHI),
        vec3f(PHI, 0.0, -1.0), vec3f(PHI, 0.0, 1.0), vec3f(-PHI, 0.0, -1.0), vec3f(-PHI, 0.0, 1.0));
    var F = array<vec3u, 20>(
        vec3u(0u, 11u, 5u), vec3u(0u, 5u, 1u), vec3u(0u, 1u, 7u), vec3u(0u, 7u, 10u), vec3u(0u, 10u, 11u),
        vec3u(1u, 5u, 9u), vec3u(5u, 11u, 4u), vec3u(11u, 10u, 2u), vec3u(10u, 7u, 6u), vec3u(7u, 1u, 8u),
        vec3u(3u, 9u, 4u), vec3u(3u, 4u, 2u), vec3u(3u, 2u, 6u), vec3u(3u, 6u, 8u), vec3u(3u, 8u, 9u),
        vec3u(4u, 9u, 5u), vec3u(2u, 4u, 11u), vec3u(6u, 2u, 10u), vec3u(8u, 6u, 7u), vec3u(9u, 8u, 1u));
    // Into the icosahedron's frame: turned by the seed about the axis, then a vertex (a
    // pentagon) brought onto each pole.
    let yaw = fract(g.v[5].x * 0.137 + g.v[5].z * 0.071) * TAU;
    let cy = cos(yaw);
    let sy = sin(yaw);
    let q1 = vec3f(cy * d.x - sy * d.z, d.y, sy * d.x + cy * d.z);
    let tl = atan(PHI);
    let ct = cos(tl);
    let st = sin(tl);
    let q = vec3f(q1.x, ct * q1.y - st * q1.z, st * q1.y + ct * q1.z);
    // The face of the icosahedron `q` is over.
    var best = -2.0;
    var fi = 0;
    for (var i = 0; i < 20; i++) {
        let fc = V[F[i].x] + V[F[i].y] + V[F[i].z];
        let s = dot(q, fc);
        if (s > best) { best = s; fi = i; }
    }
    let A = normalize(V[F[fi].x]);
    let B = normalize(V[F[fi].y]);
    let C = normalize(V[F[fi].z]);
    let eb = B - A;
    let ec = C - A;
    // On the face's plane, in lattice coordinates.
    let pn = normalize(cross(eb, ec));
    let pp = q * (dot(A, pn) / dot(q, pn));
    let w0 = pp - A;
    let d00 = dot(eb, eb);
    let d01 = dot(eb, ec);
    let d11 = dot(ec, ec);
    let d20 = dot(w0, eb);
    let d21 = dot(w0, ec);
    let den = d00 * d11 - d01 * d01;
    let fu = (d11 * d20 - d01 * d21) / den * n;
    let fv = (d00 * d21 - d01 * d20) / den * n;
    let i0 = floor(fu);
    let j0 = floor(fv);
    // The nearest lattice point: the centre of the cell.
    var cand = array<vec3f, 16>();
    var ok = array<bool, 16>();
    var top = -2.0;
    var ci = vec2f(0.0);
    var c1 = vec3f(0.0);
    for (var k = 0; k < 16; k++) {
        let ij = vec2f(i0 + f32(k % 4) - 1.0, j0 + f32(k / 4) - 1.0);
        ok[k] = ij.x >= 0.0 && ij.y >= 0.0 && ij.x + ij.y <= n;
        if (!ok[k]) { continue; }
        let P = normalize(A + eb * (ij.x / n) + ec * (ij.y / n));
        cand[k] = P;
        let s = dot(q, P);
        if (s > top) { top = s; c1 = P; ci = ij; }
    }
    // The border: the nearest of the bisectors between that centre and its neighbours.
    var b = 1.0;
    for (var k = 0; k < 16; k++) {
        if (!ok[k]) { continue; }
        let dv = c1 - cand[k];
        let l = length(dv);
        if (l < 1e-6) { continue; }
        b = min(b, dot(q, dv) / l);
    }
    // The junctions: the circumcentres of the lattice triangles around the centre.
    var jd = 1.0;
    var nb = array<vec2f, 6>(vec2f(1.0, 0.0), vec2f(0.0, 1.0), vec2f(-1.0, 1.0), vec2f(-1.0, 0.0), vec2f(0.0, -1.0), vec2f(1.0, -1.0));
    for (var k = 0; k < 6; k++) {
        let p1 = ci + nb[k];
        let p2 = ci + nb[(k + 1) % 6];
        if (min(min(p1.x, p1.y), min(p2.x, p2.y)) < 0.0 || p1.x + p1.y > n || p2.x + p2.y > n) { continue; }
        let P1 = normalize(A + eb * (p1.x / n) + ec * (p1.y / n));
        let P2 = normalize(A + ec * (p2.y / n) + eb * (p2.x / n));
        var cc = normalize(cross(P1 - c1, P2 - c1));
        if (dot(cc, c1) < 0.0) { cc = -cc; }
        jd = min(jd, length(q - cc));
    }
    // Spacing of the centres, and the width of the walls.
    let s = 1.1071487 / n;
    let w = max(s * 0.012, 0.0003) * g.city[4].w;
    let h = hash33(round(c1 * 997.0) + vec3f(0.31, 7.3, 2.9));
    let rc = length(q - c1);
    // The outer wall, and a thin line set inside it.
    var line = band_cov(b, w, px);
    line = max(line, line_cov(b - s * 0.045, w * 0.35, px) * 0.8);
    // Some cells: a second hexagon halfway in, joined to the walls by spokes at its corners.
    var hot = 0.0;
    if (h.x < 0.4) {
        let inner = s * mix(0.16, 0.24, h.y);
        line = max(line, band_cov(b - inner, w * 0.6, px));
    }
    if (h.x > 0.75) {
        // Others: three concentric rings round a beacon.
        let rr = s * 0.32;
        let t = rc / rr * 3.0;
        let kd = abs(fract(t + 0.5) - 0.5) * rr / 3.0;
        line = max(line, line_cov(kd, w * 0.4, px) * step(0.5, t) * step(t, 3.5));
    }
    // A tower at every junction, a beacon at every centre.
    // (up close, a tower in a ring that the walls run into)
    hot = max(hot, disc_cov(jd, w * 1.3, px));
    line = max(line, line_cov(jd - w * 2.8, w * 0.35, px));
    hot = max(hot, disc_cov(rc, s * mix(0.012, 0.022, h.z), px) * 0.7);
    let fill = (1.0 - smoothstep(0.0, s * 0.5, rc)) * 0.15 * h.y;
    // The finer the tiling, the more of the ground its walls cover: they dim so that the city
    // still shows between them.
    let dim = mix(1.0, 0.5, smoothstep(6.0, 30.0, n));
    return vec3f(line * dim, fill, hot * dim);
}

fn monuments(d: vec3f, px: f32) -> vec3f {
    let hx = hex_grid(d, px);
    let m = g.city[1].w;
    if (m <= 0.0) { return hx; }
    // Only one node per spot now: the shares are higher than when they stacked up.
    let a = monument_layer(d, px, 1.1, 0.55 * m, 0.22, 0.5, true, 1.0);
    let b = monument_layer(d, px, 2.6, 0.75 * m, 0.04, 0.16, false, 2.0);
    let c = monument_layer(d, px, 7.5, 0.55 * m, 0.012, 0.04, false, 3.0);
    // The networks: great nodes joined by trunk lines, small ones meshed among themselves.
    let lb = monument_links(d, px, 2.6, 0.75 * m, 0.04, 0.16, 2.0);
    let lc = monument_links(d, px, 7.5, 0.55 * m, 0.012, 0.04, 3.0);
    // The small mesh stops at the great nodes' outer rings instead of crossing them.
    let outside_b = 1.0 - smoothstep(0.0, 0.02, b.y);
    let lines = max(a.x * 0.75, max(max(b.x, c.x), max(lb.x, lc.x * 0.85 * outside_b)));
    let mono = vec3f(lines, max(b.y, c.y * 0.6), max(max(b.z, c.z), max(lb.y, lc.y) * 0.6));
    return max(mono, hx);
}


// ---------------------------------------------------------------- levels
//
// The built mass seen from afar: blocks stacked storey on storey, in six sizes, each district
// its own grid turned its own way. Their walls catch or lose the light (the shading normal),
// the low courts lie in shade and the high roofs are pale (the tone), and the lights crowd
// along the streets between them and the lit facades (the lights). So the city has depth and
// teems, instead of lying flat.

struct Levels {
    grad: vec3f,  // slope of the walls, for the normal
    tone: f32,    // shade of the level (mean about 1)
    lights: f32,  // lights along the streets and facades (mean about 1)
}

fn city_levels(d: vec3f, px: f32, dist: District) -> Levels {
    var o: Levels;
    o.grad = vec3f(0.0);
    let uv = district_uv(dist, d);
    let hk = hash33(dist.id * 13.1 + vec3f(1.7, 1.3, 2.9));
    // Lots of a district's own grid, turned its own way, each cut in two again and again at
    // random places, across its longer side: blocks of every size, never in rows.
    let S0 = 0.024 * mix(0.75, 1.35, hk.y) * g.city[5].z;
    // The lots' lines wander a little, so that no street runs dead straight for long.
    let wq = uv / S0 * 0.35 + hk.zx * 9.0;
    let wp = vec2f(snoise(vec3f(wq, 1.3)), snoise(vec3f(wq, 7.9))) * 0.06;
    let q = uv / S0 + hk.xz * 17.0 + wp;
    let cell = floor(q);
    let f = q - cell;
    var lo = vec2f(0.0);
    var hi = vec2f(1.0);
    var id = hash33(vec3f(cell, dist.id.x * 31.0 + 5.0));
    let weight = array<f32, 9>(0.0, 0.34, 0.32, 0.28, 0.24, 0.2, 0.17, 0.14, 0.12);
    var h = 0.0;
    var hmean = 0.0;
    var lane = 0.0;
    for (var j = 0; j < 9; j++) {
        let w = (hi - lo) * S0;
        // The lots themselves are only where the cutting starts: neither streets nor
        // walls along them, or their grid would show.
        let lot = j == 0;
        let size = min(w.x, w.y);
        // A block counts once it spans a few texels.
        let v = smoothstep(1.5, 4.0, size / px);
        if (v <= 0.0) { break; }
        hmean += select(weight[j] * v * 0.7 * (2.0 / 3.0) * 0.85, 0.0, lot);
        // The nearest edge of the block, and the way in from it.
        let a0 = (f - lo) * S0;
        let a1 = (hi - f) * S0;
        var e = a0.x;
        var dir = dist.e1;
        if (a1.x < e) { e = a1.x; dir = -dist.e1; }
        if (a0.y < e) { e = a0.y; dir = dist.e2; }
        if (a1.y < e) { e = a1.y; dir = -dist.e2; }
        // A street round the block, then the wall up to its roof.
        let street = select(size * 0.04, 0.0, lot);
        let b = max(size * 0.06, px * 1.2);
        let t = clamp((e - street) / b, 0.0, 1.0);
        let ramp = t * t * (3.0 - 2.0 * t);
        if (j >= 1) {
            lane = max(lane, v * (1.0 - smoothstep(0.0, max(street, px), e)));
        }
        // Most blocks rise one to three storeys over the one they stand on.
        if (id.x < 0.7 && !lot) {
            let lvl = (1.0 + floor(id.y * 3.0)) / 3.0;
            h += weight[j] * v * lvl * ramp;
            // Walls about a twenty-fifth as high as the block is wide: levels felt, not cliffs.
            let slope = 6.0 * t * (1.0 - t) / b;
            o.grad += dir * (size * 0.04 * lvl * v * slope);
            if (j >= 1) { lane = max(lane, v * slope * b / 1.5 * 0.7); }
        }
        // Some blocks stay whole: big ones stand among small ones.
        if (j >= 2 && fract(id.y * 5.17 + id.z) < 0.22) { break; }
        // Cut it in two across its longer side (either way when it is about square).
        let sp = mix(0.2, 0.8, id.z);
        var across_x = w.x > w.y;
        if (max(w.x, w.y) < min(w.x, w.y) * 1.3) { across_x = fract(id.x * 7.31) < 0.5; }
        var side = 0.0;
        if (across_x) {
            let m = mix(lo.x, hi.x, sp);
            if (f.x < m) { hi.x = m; } else { lo.x = m; side = 1.0; }
        } else {
            let m = mix(lo.y, hi.y, sp);
            if (f.y < m) { hi.y = m; } else { lo.y = m; side = 1.0; }
        }
        id = hash33(id * 1.31 + vec3f(side * 3.7 + 1.0, f32(j) + 2.0, 0.37));
    }
    // Low courts in shade, high roofs pale; the streets and facades lit at night.
    o.tone = clamp(1.0 + 0.85 * (h - hmean), 0.55, 1.4);
    o.lights = 0.8 + 1.1 * lane;
    return o;
}

// The megastructures as shafts down to the inner levels: inside the outer ring the city
// steps down in terraces, one per ring, the centre deepest; each ring is the lip of a
// terrace, a wall drops from it to the next one down. The deeper, the darker by day; light
// rises from the bottom by night. A rim of higher levels frames the shaft.
// x: depth (0 at the surface, 1 at the bottom), y: rim, z: shade at the foot of the walls.
// The slope of the walls (facing the centre) and of the rim is added to `grad`.
fn mono_pit(d: vec3f, f: f32, prob: f32, r0: f32, r1: f32, salt: f32, grad: ptr<function, vec3f>) -> vec3f {
    let off = g.v[5].xyz * 0.29 + vec3f(salt * 5.3, salt * 3.7, salt * 2.9);
    let cell = floor(d * f + off);
    var pit = 0.0;
    var rim = 0.0;
    var foot = 0.0;
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let node = mono_node(c, f, prob, r0, r1, salt, off);
        if (node.w < 0.0) { continue; }
        let ctr = node.xyz;
        let sh = node_shape(c, salt);
        let R = node.w * sh.w;
        let v = d - ctr;
        let r = length(v);
        if (r > node.w * sh.z * 1.6) { continue; }
        let e1 = node_e1(ctr);
        let e2 = cross(ctr, e1);
        let m = poly_metric(r, atan2(dot(v, e2), dot(v, e1)), sh).x;
        let hk = hash33(c * 2.11 + vec3f(salt * 5.0, 0.3, 0.9));
        let n = 3.0 + floor(hk.y * 7.0);
        let out = normalize(v - ctr * dot(v, ctr) + vec3f(1e-7));
        if (m < R) {
            // The lips are the rings themselves, spaced as monument_layer draws them.
            let tq = m / R * n;
            var i = floor(tq);
            let r_next = pit_lip(i + 1.0, n, R, c, salt);
            if (m >= r_next) { i += 1.0; }
            if (i >= 1.0 && m < pit_lip(i, n, R, c, salt)) { i -= 1.0; }
            // Terrace i lies between lip i and lip i + 1.
            let outer = pit_lip(i + 1.0, n, R, c, salt);
            let width = R / n;
            let depth = 1.0 - i / n;
            pit = max(pit, depth);
            // The wall below lip i + 1, facing the centre, then the shade at its foot.
            let to_lip = outer - m;
            let ww = width * 0.2;
            let wall = 1.0 - smoothstep(0.0, ww, to_lip);
            *grad += out * 1.3 * wall;
            foot = max(foot, (1.0 - smoothstep(ww, ww * 3.5, to_lip)) * (1.0 - wall) * depth);
        } else {
            // The rim: the levels rise around the shaft, then fall back to the city.
            let x = (m - R) / (R * 0.4);
            let rr = 1.0 - smoothstep(0.0, 1.0, x);
            rim = max(rim, rr);
            *grad -= out * 0.12 * rr * step(0.15, x);
        }
    }
    return vec3f(pit, rim, foot);
}

// Radius of lip `kk` (1..n) of a node's shaft: its ring, as monument_layer draws it.
fn pit_lip(kk: f32, n: f32, R: f32, c: vec3f, salt: f32) -> f32 {
    if (kk <= 0.0) { return 0.0; }
    if (kk >= n) { return R; }
    let hr = hash33(vec3f(kk, c.x + c.z * 1.3, c.y + salt));
    return (kk + 0.35 * (hr.x - 0.5)) / n * R;
}

struct CityOut {
    col: vec3f,
    glow: f32,
    warm: f32,    // colour of that light, 0 cold white to 1 sodium
    canal: f32,   // water of the canals
    grad: vec3f,  // gradient of the built mass on the sphere (for the shading normal)
    block: vec3f, // hash of the block the texel is on (islands, reclaimed land)
    district: vec3f,
    border: f32,  // coverage by the district border (sea lanes where the sea is open)
}

// The city at `d`. `px` is a texel, in radians. `sea` is 1 over a built-over sea, where the
// city stands on platforms: darker metal decks, more canals.
// ---------------------------------------------------------------- gravel
//
// The city as seen from orbit, without streets: a gravel of built mass, pebbles of every
// size and tone (rust, peach, dark metal, gold, pale glass), crevices of shade between them,
// each pebble lit its own way at night. Four sizes, each fading in as the texels hold it.

struct Pebble {
    edge: f32,    // distance to the next pebble, cell units (F2 - F1)
    off: vec3f,   // from the pebble's centre to the point, cell units
    id: vec3f,    // hash of the pebble
}

fn pebble(p: vec3f, salt: f32) -> Pebble {
    let c0 = floor(p);
    var f1 = 9.0;
    var f2 = 9.0;
    var o: Pebble;
    for (var k = 0; k < 27; k++) {
        let c = c0 + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let q = c + hash33(c + vec3f(salt, salt * 0.37, salt * 1.71));
        let v = p - q;
        let dd = length(v);
        if (dd < f1) {
            f2 = f1;
            f1 = dd;
            o.off = v;
            o.id = hash33(c * 1.31 + vec3f(salt * 2.3, 7.1, 3.9));
        } else if (dd < f2) {
            f2 = dd;
        }
    }
    o.edge = f2 - f1;
    return o;
}

// Share of a cell of `pebble` the crevices cover (the mean of 1 - smoothstep(0, 0.16, edge)).
const CREVICE_MEAN: f32 = 0.276;

// The mean of pebble_tone over all pebbles.
fn pebble_mean(c_main: vec3f, c_dark: vec3f, c_acc: vec3f) -> vec3f {
    let t = 0.3 * mix(c_dark, c_main, 0.35) + 0.12 * c_main * vec3f(1.1, 0.82, 0.68)
        + 0.1 * mix(c_main, vec3f(0.85, 0.7, 0.58), 0.5) + 0.05 * mix(c_acc, c_main, 0.4)
        + 0.04 * vec3f(0.56, 0.6, 0.72) + 0.39 * c_main;
    return max(t * vec3f(1.0, 0.985, 0.99) * (0.62 + 0.7 / 3.0), vec3f(1e-3));
}

// Tone of a pebble: one of the city's colours (or rust, peach, pale glass), its own value.
fn pebble_tone(id: vec3f, c_main: vec3f, c_dark: vec3f, c_acc: vec3f) -> vec3f {
    var t = c_main;
    if (id.x < 0.3) {
        t = mix(c_dark, c_main, 0.35);
    } else if (id.x < 0.42) {
        t = c_main * vec3f(1.1, 0.82, 0.68);
    } else if (id.x < 0.52) {
        t = mix(c_main, vec3f(0.85, 0.7, 0.58), 0.5);
    } else if (id.x < 0.57) {
        t = mix(c_acc, c_main, 0.4);
    } else if (id.x < 0.61) {
        t = vec3f(0.56, 0.6, 0.72);
    }
    let hue = mix(vec3f(1.06, 0.98, 0.92), vec3f(0.94, 0.99, 1.06), id.z);
    return t * hue * (0.62 + 0.7 * id.y * id.y);
}

// ---------------------------------------------------------------- mega towers
//
// Long, narrow towers standing out of the gravel: slabs turned every way, their walls
// catching or losing the light, a ridge along the roof, setbacks, a crown of light at one end,
// a ring of shade at their foot. Rows of windows and a beacon at night.

struct Towers {
    cov: f32,     // covered by a tower (0..1)
    roof: f32,    // shading of the roof: ridge and setbacks (about 1)
    foot: f32,    // shade around the foot (0..1)
    grad: vec3f,  // slope of the walls, for the normal
    lights: f32,  // windows at night (mean about 1 where covered)
    tip: f32,     // the beacon on the crown
    tone: f32,    // the tower's own tone (0..1)
    shadow: f32,  // its shadow on the ground (0..1)
}

fn tower_layer(d: vec3f, px: f32, size: f32, share0: f32, t1: vec3f, t2: vec3f, salt: f32, o: ptr<function, Towers>) {
    let off = g.v[5].xyz * 0.71 + vec3f(salt * 1.3, salt * 2.1, salt * 0.7);
    // Towers gather in clusters (business districts), and a quarter's towers share a grid:
    // all along one direction or across it.
    let p = d / size + off;
    let cell = floor(p);
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash33(c + vec3f(salt * 4.7, 2.3, 8.1));
        // Read at the tower's cell, so a tower is straight and whole.
        let cl = smoothstep(0.0, 0.35, fbm(c / 9.0 + off.zxy, 3, 2.0, 0.5));
        if (h.x > share0 * mix(0.15, 1.6, cl)) { continue; }
        let grid = fbm(c / 14.0 + off.yzx, 2, 2.0, 0.5) * 3.0;
        let h2 = hash33(c * 1.73 + vec3f(salt, 5.5, 1.1));
        let v = (p - (c + 0.3 + 0.4 * h2)) * size;
        // A skyscraper seen a little from the side: its foot on the ground, the tower rising
        // the same way as all the others, thinning by setbacks into a needle.
        let ax = normalize(t2 * 0.85 + t1 * 0.53);
        let ay = cross(d, ax);
        let x = dot(v, ax);
        let y = dot(v, ay);
        let wb = size * mix(0.05, 0.1, h2.z);
        let hgt = size * mix(0.35, 0.9, h.z) * (0.6 + 0.5 * cl);
        let vis = smoothstep(0.5, 2.0, wb / px);
        if (vis <= 0.0) { continue; }
        let t = clamp(x / hgt, 0.0, 1.0);
        // Setbacks: a few tiers, each narrower, then the spire.
        let tiers = 2.0 + floor(h2.y * 3.0);
        let tier = floor(min(t / 0.82, 0.999) * tiers) / tiers;
        var hw = wb * mix(1.0, 0.35, tier) * (1.0 - 0.12 * t);
        hw = select(hw, wb * mix(0.14, 0.04, (t - 0.82) / 0.18), t > 0.82);
        // Its shadow on the ground, thrown sideways from the foot.
        let sdir = normalize(ay * 0.9 - ax * 0.45);
        let xs = dot(v, sdir);
        let ys = dot(v, cross(d, sdir));
        let ls = hgt * 1.1;
        let sw = wb * (1.0 - 0.75 * clamp(xs / ls, 0.0, 1.0));
        (*o).shadow = max((*o).shadow, vis * clamp((sw - abs(ys)) / px + 0.5, 0.0, 1.0)
            * clamp(xs / px + 0.5, 0.0, 1.0) * clamp((ls - xs) / px + 0.5, 0.0, 1.0));
        // A dark plinth where it stands.
        (*o).foot = max((*o).foot, vis * (1.0 - smoothstep(wb * 0.8, wb * 1.6, length(vec2f(x, y)))));
        let cov = vis * clamp((hw - abs(y)) / px + 0.5, 0.0, 1.0) * clamp(x / px + 0.5, 0.0, 1.0)
            * clamp((hgt - x) / px + 0.5, 0.0, 1.0);
        if (cov <= 0.0) { continue; }
        // Facades: one in the light, one in shade, a bright edge between; floors across.
        let fv = smoothstep(2.0, 4.0, wb * 0.25 / px);
        let floors = line_cov(abs(fract(x / (wb * 0.25) + 0.5) - 0.5) * wb * 0.25, wb * 0.03, px) * fv;
        let face = select(0.45, 1.35, y > 0.0) * (1.0 + 0.5 * line_cov(y, wb * 0.05, px));
        (*o).roof = mix((*o).roof, face * (1.0 - 0.25 * floors) * mix(1.0, 1.15, t), cov);
        (*o).cov = max((*o).cov, cov);
        (*o).tone = mix((*o).tone, h2.y, cov);
        // Night: floors of windows, brighter on the lit face, a beacon on the spire.
        let wp = light_points(vec2f(x, y), wb * 0.22, px, salt + h.z * 50.0);
        // Seen whole, a tower glows like its quarter; up close its floors and windows show.
        let lw = 0.3 + 1.8 * floors / max(fv, 1e-3);
        let st = mix(0.9, lw * wp * select(0.6, 1.3, y > 0.0) * mix(0.5, 1.3, h2.y), fv);
        (*o).lights = mix((*o).lights, st, cov);
        (*o).tip = max((*o).tip, disc_cov(length(vec2f(x - hgt, y)), wb * 0.3, px) * vis);
    }
}

fn towers_at(d: vec3f, px: f32, t1: vec3f, t2: vec3f, dense: f32) -> Towers {
    var o: Towers;
    o.cov = 0.0;
    o.roof = 1.0;
    o.foot = 0.0;
    o.grad = vec3f(0.0);
    o.lights = 1.0;
    o.tip = 0.0;
    o.tone = 0.5;
    o.shadow = 0.0;
    let n = g.city[1].x;
    // Giants seen from orbit, great towers, and the common ones, crowded in the dense masses.
    tower_layer(d, px, 0.006, (0.07 + 0.15 * dense) * (0.5 + n), t1, t2, 1.0, &o);
    tower_layer(d, px, 0.0018, (0.14 + 0.3 * dense) * (0.5 + n), t1, t2, 2.0, &o);
    tower_layer(d, px, 0.0006, (0.15 + 0.35 * dense) * (0.5 + n), t1, t2, 3.0, &o);
    return o;
}

fn gravel_city(d: vec3f, px: f32, sea: f32) -> CityOut {
    var o: CityOut;
    let dist = district_at(d);
    let dch = dist.id;
    let dens = g.city[1].x;
    let met = metro(d, px);
    let mono = monuments(d, px);
    let c_main = g.city[2].rgb;
    let c_dark = g.city[3].rgb;
    let c_acc = g.city[4].rgb;
    let off = g.v[5].xyz * 0.53;

    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);

    // Broad nuance first (quarters of their own tone), then four sizes of pebbles.
    let broad = fbm(d * 11.0 + off.zxy, 4, 2.0, 0.55);
    var col = mix(c_main, mix(c_dark, c_main, 0.45), smoothstep(-0.25, 0.35, broad)) * (0.85 + 0.3 * dch.x);
    var lit = 1.0;
    var warm = mix(0.6, 1.0, dch.z);
    var grad = vec3f(0.0);
    var first = vec3f(0.5);
    // Six sizes, down to what the finest detail patch can hold up close.
    let sizes = array<f32, 6>(0.006, 0.0021, 0.00075, 0.00027, 0.0001, 0.000037);
    let weight = array<f32, 6>(0.75, 0.6, 0.5, 0.4, 0.35, 0.3);
    let tone_mean = pebble_mean(c_main, c_dark, c_acc);
    for (var k = 0; k < 6; k++) {
        let size = sizes[k];
        let v = smoothstep(2.0, 4.5, size / px);
        let deep = mix(0.55, 0.3, f32(k) / 5.0);
        let contrast = array<f32, 6>(1.0, 0.85, 0.65, 0.5, 0.4, 0.35)[k];
        // A size too fine for these texels still counts, by its average: the mean tone it
        // brings, the mean shade of its crevices, the mean of its lights. So the city looks
        // the same from orbit as up close, where each pebble is drawn: the fine gravel's
        // look all the way out, only sharper as the texels shrink.
        if (g.v[35].y > 0.5) {
            // Big pebbles: the two sizes every texture holds make the look, each in its
            // own colour; the finer ones only vary around the tone they lie on, their mean
            // kept, so that zooming in adds detail without changing the look.
            if (v <= 0.0) { continue; }
            let pb = pebble(d / size + off * f32(k + 1), f32(k) * 17.0 + 3.0);
            if (k == 0) { first = pb.id; }
            var t = pebble_tone(pb.id, c_main, c_dark, c_acc);
            let garden = select(0.0, 1.0, !total_city() && fract(pb.id.x * 7.3 + pb.id.z) < g.city[1].y * 0.35);
            t = mix(t, mix(g.v[10].rgb, g.v[9].rgb, 0.3 * pb.id.z) * (0.7 + 0.4 * pb.id.y), garden);
            let cr = 1.0 - smoothstep(0.0, 0.16, pb.edge);
            if (k < 2) {
                col = mix(col, t, v * weight[k]);
                col *= 1.0 - v * cr * deep;
            } else {
                col *= mix(vec3f(1.0), t / tone_mean, v * weight[k] * 0.8);
                col *= mix(1.0, (1.0 - cr * deep) / (1.0 - CREVICE_MEAN * deep), v);
            }
            let tall = (0.35 + dens) * 0.08 * (0.4 + pb.id.z);
            grad += (t1 * dot(pb.off, t1) + t2 * dot(pb.off, t2)) * tall * v * (1.0 - cr);
            let on = select(0.25, 2.4, pb.id.y > 0.7) / 0.895 * (1.0 - garden * 0.9);
            let ln = select(1.0 - CREVICE_MEAN * 0.8, 0.92, k < 2);
            lit *= mix(1.0, on * (1.0 - cr * 0.8) / ln, v * contrast);
            warm = mix(warm, mix(0.5, 1.0, pb.id.z), v * 0.3);
            continue;
        }
        var tone = tone_mean;
        var crev = CREVICE_MEAN;
        // (Lights: 0.92 for the two sizes every texture holds, as the night was tuned with;
        // the true mean of the crevices for the finer ones, so they keep the night as bright.)
        let lit_norm = select(1.0 - CREVICE_MEAN * 0.8, 0.92, k < 2);
        var on_lit = (1.0 - CREVICE_MEAN * 0.8) / lit_norm;
        if (v > 0.0) {
            let pb = pebble(d / size + off * f32(k + 1), f32(k) * 17.0 + 3.0);
            if (k == 0) { first = pb.id; }
            // Tone: each pebble its own, over the coarser ones; gardens on some of them.
            var t = pebble_tone(pb.id, c_main, c_dark, c_acc);
            let garden = select(0.0, 1.0, !total_city() && fract(pb.id.x * 7.3 + pb.id.z) < g.city[1].y * 0.35);
            t = mix(t, mix(g.v[10].rgb, g.v[9].rgb, 0.3 * pb.id.z) * (0.7 + 0.4 * pb.id.y), garden);
            let cr = 1.0 - smoothstep(0.0, 0.16, pb.edge);
            tone = mix(tone, t, v);
            crev = mix(crev, cr, v);
            // Each pebble a little dome: its slopes catch or lose the light.
            let tall = (0.35 + dens) * 0.08 * (0.4 + pb.id.z);
            grad += (t1 * dot(pb.off, t1) + t2 * dot(pb.off, t2)) * tall * v * (1.0 - cr);
            // Night: some pebbles lit, most dim, the crevices dark.
            let on = select(0.25, 2.4, pb.id.y > 0.7) / 0.895 * (1.0 - garden * 0.9);
            on_lit = mix(on_lit, on * (1.0 - cr * 0.8) / lit_norm, v);
            warm = mix(warm, mix(0.5, 1.0, pb.id.z), v * 0.3);
        }
        col = mix(col, tone, weight[k]);
        // Crevices: shade between the pebbles, deeper between the big ones.
        col *= 1.0 - crev * deep;
        // Finer pebbles vary less: multiplied over six sizes, full contrast would leave
        // a few blinding points on black.
        lit *= mix(1.0, on_lit, contrast);
    }

    // Nuances over the gravel at every scale: drifts of pale peach, dark rust, grey-violet
    // dust, so no two patches of the city have the same tone.
    let mf = 0.3 / px;
    let n1 = fbm_f(d * 18.0 + off.yzx, octaves_for(18.0, mf, 2.1, 6.0), 2.1, 0.6);
    let n2 = fbm_f(d * 47.0 + off.zyx + vec3f(3.3), octaves_for(47.0, mf, 2.1, 6.0), 2.1, 0.6);
    let n3 = fbm_f(d * 9.0 + off + vec3f(7.7), octaves_for(9.0, mf, 2.1, 5.0), 2.1, 0.55);
    col *= mix(vec3f(0.74, 0.66, 0.64), vec3f(1.18, 1.08, 0.96), smoothstep(-0.32, 0.32, n1));
    col = mix(col, col * vec3f(1.22, 1.08, 0.95) + vec3f(0.03, 0.02, 0.01), smoothstep(0.1, 0.35, n2) * 0.6);
    col = mix(col, vec3f(luma(col)) * vec3f(0.92, 0.9, 1.12), smoothstep(0.05, 0.4, n3) * 0.45);
    col *= 1.0 - 0.3 * smoothstep(0.15, 0.45, -n2);
    // The metropolitan masses paler, the sprawl darker; crystalline splashes.
    col *= mix(vec3f(0.72, 0.62, 0.58), vec3f(1.12, 1.05, 0.98), max(met.x, met.z * 0.7));
    col = mix(col, vec3f(0.58, 0.63, 0.76) * (0.75 + 0.4 * first.y), met.w * 0.6);
    // Mega towers standing out of the gravel: shade at their foot, pale metal and dark glass
    // roofs with their ridge and setbacks, walls catching the light.
    // Levels: blocks stacked storey on storey, their walls and courts.
    let relief = g.city[5].x;
    var lv: Levels;
    lv.tone = 1.0;
    lv.lights = 1.0;
    lv.grad = vec3f(0.0);
    if (relief > 0.0) {
        lv = city_levels(d, px, dist);
        // (Past 1, the setting deepens the shade of the courts too, not only the walls.)
        col *= max(mix(1.0, lv.tone, relief), 0.3);
        grad += lv.grad * relief;
    }
    // The megastructures' shafts: terraces stepping down into the dark, framed by a rim.
    let pits = g.city[5].y * step(0.0, g.city[1].w - 1e-4);
    var pit = vec3f(0.0);
    if (pits > 0.0) {
        var pg = vec3f(0.0);
        let m = g.city[1].w;
        let pb = mono_pit(d, 2.6, 0.75 * m, 0.04, 0.16, 2.0, &pg);
        let pc = mono_pit(d, 7.5, 0.55 * m, 0.012, 0.04, 3.0, &pg);
        pit = max(pb, pc);
        // Deeper, darker: the bottom lies in the shade of the shaft.
        col *= (1.0 - 0.88 * pits * pow(pit.x, 0.7)) * (1.0 - 0.5 * pits * pit.z) * (1.0 + 0.2 * pits * pit.y);
        grad += pg * pits;
    }
    let tw = towers_at(d, px, t1, t2, max(met.x, met.y));
    col *= (1.0 - 0.4 * tw.foot * (1.0 - tw.cov)) * (1.0 - 0.6 * tw.shadow * (1.0 - tw.cov));
    let roof_c = mix(mix(c_dark, c_main, 0.35) * vec3f(0.92, 0.97, 1.06), mix(c_main, c_acc, 0.25) * 1.08, tw.tone);
    col = mix(col, roof_c * tw.roof * (0.85 + 0.3 * first.z), tw.cov);
    grad += tw.grad;
    // Megastructures: gold, bright and polished.
    // (Down a shaft the rings lie in its shade: only the lip at the surface shines.)
    let gold = mix(c_acc, vec3f(0.95, 0.72, 0.32), 0.5) * 1.45 * (1.0 - 0.75 * pits * pit.x);
    col = mix(col, mix(col, gold, 0.3), mono.y * 0.3);
    col = mix(col, gold, min(mono.x, 1.0) * 0.9);
    col = mix(col, vec3f(1.0, 0.95, 0.85), mono.z);
    o.col = col;

    // Night.
    let core = met.y;
    var act = mix(0.16, 1.0, max(met.x, met.z * 0.85)) * (1.0 + 0.55 * core) * 1.6;
    act *= mix(0.8, 1.2, dch.x);
    var glow = 0.3 * (0.55 + 0.7 * dens) * lit * act * (1.0 - tw.foot * (1.0 - tw.cov) * 0.6);
    var warm_acc = glow * clamp(warm - 0.35 * core - 0.5 * met.w, 0.0, 1.0);
    // Towers: cold white windows in rows, lit outlines, a beacon on the crown.
    glow *= tw.lights;
    // The lights follow the streets and facades of the levels; the shafts are darker.
    // Down the shafts the walls are dark and the light rises from the bottom: the deep
    // levels shine brighter, the upper terraces dimmer.
    let pd = pit.x;
    glow *= mix(1.0, lv.lights, min(relief, 1.0)) * max(1.0 + pits * (2.6 * pd * pd * pd - 0.7 * pd), 0.2)
        * (1.0 - 0.6 * pits * pit.z);
    warm_acc *= tw.lights;
    glow += tw.tip * 4.0;
    warm_acc += tw.tip * 4.0 * 0.6;
    let hp = hot_points(d, px, mix(0.03, 0.18, core) * mix(0.3, 1.0, met.x)) * 0.7;
    glow += hp;
    warm_acc += hp * 0.35;
    let gm = mono.x * 4.5 + mono.y * 0.06 + mono.z * 8.0;
    glow += gm;
    warm_acc += gm * 2.0;
    o.warm = clamp(warm_acc / max(glow, 1e-4), 0.0, 2.0);
    o.glow = glow;
    o.canal = 0.0;
    o.block = first;
    o.district = dch;
    o.border = line_cov(dist.border, 0.11 / city_freq() * 0.02, px);
    o.grad = grad;
    return o;
}

fn city_at(d: vec3f, px: f32, sea: f32) -> CityOut {
    if (i32(g.city[0].z + 0.5) == 5) { return gravel_city(d, px, sea); }
    var o: CityOut;
    let dist = district_at(d);
    let uv = district_uv(dist, d);
    let P = district_scale(dist);
    let pl = plan_at(dist, uv, px);
    let sc = street_cov(pl, P, px);
    let dens = g.city[1].x;
    let green = g.city[1].y;
    let seed2 = g.v[5].xyz;
    let dch = dist.id;
    let total = total_city();
    let met = metro(d, px);
    let mono = monuments(d, px);

    // District borders: transit corridors and their tracks, canals between lit quays, or
    // green belts.
    let hwb = P * 0.05;
    let border = line_cov(dist.border, hwb, px);
    let canal_share = select(mix(0.1, 0.35, sea), 0.0, total);
    let belt_share = canal_share + select(0.25 * green * (1.0 - sea), 0.0, total);
    let is_canal = select(0.0, 1.0, dist.pair < canal_share);
    let is_belt = select(0.0, 1.0, dist.pair >= canal_share && dist.pair < belt_share);
    let canal = line_cov(dist.border, hwb * 0.62, px) * is_canal;
    let belt = line_cov(dist.border, hwb * 1.8, px) * is_belt;
    let corridor = border * (1.0 - is_canal) * (1.0 - is_belt);
    let tv = smoothstep(2.0, 4.0, hwb * 0.3 / px);
    let tr = max(line_cov(dist.border - hwb * 0.3, hwb * 0.08, px), line_cov(dist.border - hwb * 0.72, hwb * 0.08, px));
    let tracks = mix(0.32, tr, tv);

    let park = select(max(is_park(pl), belt), 0.0, total);
    let industry = select(0.0, 1.0, pl.block.y < 0.08 + 0.08 * sea) * (1.0 - pl.hub) * (1.0 - park);

    // ---- day: roofs, streets, parks
    let c_main = g.city[2].rgb;
    let c_dark = g.city[3].rgb;
    let c_acc = g.city[4].rgb;
    // Quarters (between the avenues) have a character: their own mix of the three tones,
    // their own brightness; districts too.
    let dark_share = clamp(mix(0.04, 0.4, pl.sblock.y * 0.65 + dch.y * 0.35) + 0.15 * sea, 0.0, 0.7);
    let acc_share = mix(0.03, 0.2, pl.sblock.z * 0.5 + dch.z * 0.5);
    let pick = pl.lot.z;
    var roof = c_main;
    if (pick < dark_share) {
        roof = mix(c_dark, c_main, 0.3);
    } else if (pick > 1.0 - acc_share) {
        roof = mix(c_acc, c_main, 0.55);
    }
    roof *= 0.82 + 0.3 * pl.lot.x * pl.lot.y + 0.1 * (pl.block.x - 0.5);
    roof *= (0.74 + 0.52 * pl.sblock.x) * mix(0.85, 1.15, dch.x);
    roof *= mix(vec3f(1.05, 1.0, 0.93), vec3f(0.95, 0.99, 1.06), pl.sblock.z);
    // Districts lean to one of the tones (marble, sandstone, dark metal), a patchwork from orbit.
    let lean = select(select(c_main * 1.12, c_acc, dch.y > 0.66), c_dark * 1.6, dch.y < 0.25);
    roof = mix(roof, roof * lean / max(luma(c_main), 0.02) * 0.5 + roof * 0.5, 0.5);
    // Buildings: roof equipment and light wells, as the texels allow.
    let t3 = pl.t2 * 0.3;
    let v3 = smoothstep(2.5, 5.0, t3 / px);
    if (v3 > 0.0) {
        let bq = floor(pl.q / t3);
        let hb = hash33(vec3f(bq, pl.lot.x * 101.0));
        let gaps = max(line_cov(fold(pl.q.x / t3) * t3, t3 * 0.1, px), line_cov(fold(pl.q.y / t3) * t3, t3 * 0.1, px));
        roof *= mix(1.0, (0.8 + 0.4 * hb.x) * (1.0 - 0.4 * gaps), v3);
    }
    // Each lot's building stands back from the lanes, the foot of its walls in shade; some
    // are built round a courtyard.
    let v2 = smoothstep(2.5, 5.0, pl.t2 / px);
    let ao = mix(0.84, 0.55 + 0.45 * smoothstep(0.0, pl.t2 * 0.16, pl.d2), v2);
    let court = select(0.0, 1.0, pl.lot.y < 0.3) * smoothstep(pl.t2 * 0.3, pl.t2 * 0.34, pl.d2);
    roof *= ao * mix(1.0, mix(0.97, 0.45, court), v2);
    // Industry: rust, soot and tanks.
    let rust = mix(c_dark, c_main * vec3f(0.75, 0.55, 0.42), 0.45);
    roof = mix(roof, rust * (0.7 + 0.5 * pl.lot.y), industry * 0.85);
    // Parks: lawns and groves.
    let lawn = mix(g.v[10].rgb, g.v[9].rgb, 0.2 + 0.3 * pl.lot.x) * (0.7 + 0.35 * pl.lot.y);
    roof = mix(roof, lawn, park);
    // Hubs: a dark glass terrace, a pale stone ring, a bright dome shaded towards its rim.
    let x = pl.hubx;
    var hubc = mix(c_dark, c_main, 0.45) * vec3f(0.9, 0.96, 1.06);
    hubc = mix(hubc, mix(c_main, c_acc, 0.5) * 1.1, step(pl.tier, 2.5) * step(1.5, pl.tier));
    hubc = mix(hubc, mix(c_acc, vec3f(0.85), 0.6) * (1.15 - 0.35 * x / 0.36), step(2.5, pl.tier));
    roof = mix(roof, hubc, pl.hub);
    // Hive towers: dark glass.
    let crown = smoothstep(0.72, 0.85, pl.hubx);
    var glass = mix(c_dark, c_main, 0.35) * vec3f(0.9, 0.97, 1.08) * (0.75 + 0.4 * (1.0 - pl.hubx * pl.hubx));
    // A ring of terraces near the top and the spire's base.
    glass = mix(glass, mix(c_main, c_acc, 0.4), (1.0 - smoothstep(0.02, 0.06, abs(pl.hubx - 0.42))) * 0.6);
    glass = mix(glass, mix(glass, c_main * 1.05, 0.55), crown);
    roof = mix(roof, glass, pl.tower * (1.0 - pl.hub));
    // Platforms over the sea: blue-grey decks.
    roof = mix(roof, roof * vec3f(0.84, 0.92, 1.03), select(sea * 0.6, 0.0, total));
    // Streets: asphalt canyons; avenues wider and paler; corridors are pale decks with tracks.
    let street = c_dark * 0.75;
    let avenue = mix(c_dark, c_main, 0.3) * 0.8;
    let deck = mix(mix(c_main, vec3f(0.7), 0.3) * 0.85, c_dark * 0.55, tracks);
    var col = roof;
    col = mix(col, street, max(sc.y, sc.z * 0.8) * (1.0 - park * 0.7));
    col = mix(col, avenue, sc.x);
    col = mix(col, deck, corridor);
    // Broad tonal swells: age, dust and grime over whole quarters.
    let swell = fbm(d * 6.0 + seed2.zyx, 4, 2.0, 0.5);
    col *= 0.9 + 0.22 * smoothstep(-0.4, 0.5, swell);
    // The metropolitan masses are paler and newer, the sprawl between them dark and rusted;
    // crystalline patches of glass and metal glint pale blue-white.
    col *= mix(vec3f(0.7, 0.6, 0.56), vec3f(1.12, 1.05, 0.98), max(met.x, met.z * 0.7));
    col = mix(col, vec3f(0.58, 0.63, 0.76) * (0.7 + 0.45 * pl.lot.x), met.w * (0.4 + 0.3 * pl.lot.y));
    // Megastructures: rings of gold metal.
    let gold = mix(c_acc, vec3f(0.95, 0.72, 0.32), 0.5) * 1.45;
    // Seen close, a ring is an open structure: bright rails over a deck the city shows through.
    col = mix(col, mix(col, gold, 0.25), mono.y * 0.3);
    col = mix(col, gold, min(mono.x, 1.0) * 0.8);
    col = mix(col, vec3f(0.92, 0.88, 0.8), mono.z);
    o.col = col;

    // ---- night: avenues of sodium light, cold windows, blazing hubs
    // Activity: metropolitan regions and quieter belts; every district brightest at its
    // heart and fading out towards its edges; quarters busier or quieter.
    // The metropolitan masses burn bright, their cores brighter still, the sprawl between
    // them a dim red glow, never dark; quarters busier or quieter.
    let core = met.y;
    var act = mix(0.16, 1.0, max(met.x, met.z * 0.85)) * (1.0 + 0.55 * core) * 1.6;
    act *= mix(0.8, 1.2, dch.x) * mix(0.55, 1.2, smoothstep(0.08, 0.85, pl.sblock.x));
    // Old quarters burn sodium, new towers cold white; the downtowns whiter.
    let warm_win = clamp(mix(0.45, 1.0, dch.z) + 0.15 * pl.sblock.z - 0.35 * core - 0.5 * met.w, 0.0, 1.0);
    // Windows: each lot lit its own way, some dark; once the buildings are resolved, some
    // lit, some dark, their windows points of light.
    var win = (0.04 + 0.25 * pl.lot.y * pl.lot.y + 0.06 * pl.block.x) * (0.5 + 0.8 * dens);
    win *= select(1.0, 0.25, pl.lot.x < 0.05);
    if (v3 > 0.0) {
        let hw = hash33(vec3f(floor(pl.q / t3), pl.lot.y * 59.0 + 4.0));
        let lit = select(0.12, 0.5 + 1.4 * hw.z, hw.y > 0.4) / 0.78;
        win *= mix(1.0, lit, v3);
    }
    win *= light_points(uv, t3 * 0.5, px, 11.0);
    let blocks = 1.0 - max(max(sc.x, sc.y), max(sc.z, max(corridor, canal)));
    var glow = win * blocks * (1.0 - park) * (1.0 - industry * 0.8);
    var warm_acc = glow * warm_win;
    // Parks: a few lamps along the paths.
    let lamps = park * blocks * 0.05 * light_points(uv, pl.t2 * 0.35, px, 61.0);
    // Industry: few windows, but furnaces and flares here and there.
    let flare = industry * blocks * (0.06 + 0.5 * smoothstep(0.7, 0.95, pl.lot.z)) * light_points(uv, pl.t2 * 0.45, px, 53.0);
    glow += lamps + flare;
    warm_acc += lamps * 0.8 + flare;
    // Streets: lines of lamps, brightest along the avenues; each street lit its own way.
    let gl_l = sc.z * (1.0 - sc.y) * 0.12 * (1.0 - park * 0.7) * light_points(uv, pl.t2 * 0.2, px, 41.0);
    let gl_s = (sc.y - sc.x) * (0.25 + 0.3 * pl.block.y) * light_points(uv, pl.t1 * 0.12, px, 37.0);
    let gl_a = sc.x * (0.5 + 0.2 * pl.w0) * light_points(uv, P * 0.05, px, 31.0);
    // Corridors: cold white tracks, a dimmer deck; seen from orbit, faint threads only.
    let gl_c = corridor * (0.06 + 0.7 * tracks) * light_points(uv, hwb * 0.4, px, 47.0);
    glow += gl_l + gl_s + gl_a + gl_c;
    warm_acc += gl_l * 0.6 + gl_s * 0.8 + gl_a * 0.95 + gl_c * 0.1;
    // Canal quays: the light along both banks, and its reflection on the water.
    let quay = (border - canal) * is_canal;
    glow += quay * 0.9 + canal * 0.06;
    warm_acc += (quay * 0.9 + canal * 0.06) * 0.9;
    // Hubs blaze: lit tiers and ribs, a beacon at the spire; hive towers wear a crown.
    let rib = max(sc.y, sc.z);
    let hub_l = 0.6 * pl.hub * (mix(0.3, 0.6, step(1.5, pl.tier)) * light_points(uv, pl.t2 * 0.15, px, 67.0)
        + rib * 2.2 + 6.0 * (1.0 - smoothstep(0.02, 0.06, x)));
    let tower_on = select(0.3, 1.0, pl.block.z > 0.25);
    let tower_l = pl.tower * (1.0 - pl.hub) * tower_on * (0.2 * light_points(uv, pl.t2 * 0.12, px, 71.0)
        + 1.8 * smoothstep(0.8, 0.88, pl.hubx) * (1.0 - smoothstep(0.92, 0.98, pl.hubx))
        + 1.2 * (1.0 - smoothstep(0.38, 0.4, abs(pl.hubx - 0.42) + 0.38)) + 3.0 * (1.0 - smoothstep(0.03, 0.08, pl.hubx)));
    glow += hub_l + tower_l;
    warm_acc += hub_l * 0.4 + tower_l * 0.15;
    glow *= act * select(1.0, 0.5, sea > 0.5 && dch.y < 0.3 && !total);
    warm_acc *= act;
    // White-hot points everywhere, crowded in the cores.
    let hp = hot_points(d, px, mix(0.03, 0.18, core) * mix(0.3, 1.0, met.x)) * 0.7;
    glow += hp;
    warm_acc += hp * 0.35;
    // Megastructures in golden light (warmth 2: the monument colour).
    let gm = mono.x * 4.5 + mono.y * 0.06 + mono.z * 8.0;
    glow += gm;
    warm_acc += gm * 2.0;
    o.warm = clamp(warm_acc / max(glow, 1e-4), 0.0, 2.0);
    o.glow = glow;
    o.canal = canal;
    o.block = pl.block;
    o.district = dch;
    o.border = line_cov(dist.border, hwb * 0.35, px);

    // ---- relief of the built mass, for the shading: its gradient on the district's plane.
    let e = max(px, 1e-6);
    let h0 = built_height(pl, P, px);
    let hx = built_height(plan_at(dist, uv + vec2f(e, 0.0), px), P, px);
    let hy = built_height(plan_at(dist, uv + vec2f(0.0, e), px), P, px);
    // Buildings stand about a twentieth of a block tall: walls catch the light up close,
    // a soft texture from afar.
    let tall = P * 0.0045 * (0.4 + dens);
    let gr = vec2f(hx - h0, hy - h0) / e * tall * (1.0 - canal) * (1.0 - belt);
    o.grad = dist.e1 * gr.x + dist.e2 * gr.y;
    return o;
}

// How much of the land at `d` the city covers (coverage below 1: megalopolises along the
// coasts and in the lowlands, sprawling out into suburbs; 1: all of it).
fn urban_mask(d: vec3f, e: f32) -> f32 {
    let cov = g.city[0].x;
    if (cov >= 0.999) { return 1.0; }
    let s2 = g.v[5].xyz;
    let n = fbm(d * 2.6 + s2.zxy + vec3f(3.1, 0.7, 5.3), 5, 2.0, 0.5)
        + fbm(d * 11.0 + s2, 4, 2.0, 0.5) * 0.25
        + (1.0 - smoothstep(0.0, 0.04, e)) * 0.18
        - smoothstep(0.05, 0.3, e) * 0.35;
    let th = mix(0.7, -0.75, sqrt(cov));
    return smoothstep(th - 0.08, th + 0.3, n);
}
