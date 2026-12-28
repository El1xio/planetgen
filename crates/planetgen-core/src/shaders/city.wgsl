// ---------------------------------------------------------------- cities
//
// Ecumenopolis: a world built over. One continuous crust
// of fused megablocks, cut by canyon streets: lots cut again and again, from the size of a
// province down to a megablock of a hundred metres, each cut its own way (in two, in a row of
// halls, round a plaza, askew), so that every zoom finds streets, terraces and plazas and none
// of them in rows. Ring cities are districts of that fabric, their blocks laid along concentric
// avenues, not hoops laid on top. Every coverage is box-filtered over a texel and every pattern
// keeps its mean, so the tone by day and the light by night stay the same at any zoom.
// Appended to generate.wgsl (reads its uniforms and hash33).

// Not the module of the simulated worlds (see no_city.wgsl).
const HD: bool = false;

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

// ---------------------------------------------------------------- megastructures
//
// Nodes on the sphere: ring cities (or triangles, squares, hexagons), joined in a network by long
// straight avenues; and a tiling of the whole sphere into hexagons.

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
            let w = min(a.w, b.w) * mix(0.007, 0.014, le.y);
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

// ---------------------------------------------------------------- the fabric

// A lot: a rectangle of the fabric in a chart of its own (radians).
struct Lot {
    p: vec2f,     // the point
    lo: vec2f,    // the lot's corners
    hi: vec2f,
    ex: vec3f,    // the chart's axes on the sphere, there
    ey: vec3f,
    id: vec3f,    // hash of the lot
    edged: f32,   // 1: a street runs along its edges
}

struct Weave {
    tone: f32,    // shade of the roofs and streets (mean about 1)
    dark: f32,    // lean to the dark metal (mean 0)
    h: f32,       // height of the roofs over the crust (radians)
    dig: f32,     // depth of the canyons (radians)
    lit: f32,     // where the lights gather (mean 1)
    grad: vec3f,  // slope of the walls, for the normal
    block: vec3f, // hash of the block some 20 km wide the point is on
    small: vec3f, // hash of the smallest block resolved
    glass: f32,   // domes of glass
    park: f32,    // gardens
}

// Half-width of the streets round a lot: hairlines between provinces, canyons a third as wide as
// the megablocks they part.
fn street_hw(size: f32) -> f32 { return 1.15e-4 * sqrt(size / 0.02); }

// The smallest lots: megablocks of a hundred metres or so.
const MEGABLOCK: f32 = 1.9e-5;

// `crowd`: the share of the blocks a tower stands on.
fn weave(lot: Lot, px: f32, green: f32, crowd: f32) -> Weave {
    var o: Weave;
    o.tone = 1.0;
    o.dark = 0.0;
    o.h = 0.0;
    o.dig = 0.0;
    o.lit = 1.0;
    o.grad = vec3f(0.0);
    o.block = lot.id;
    o.small = lot.id;
    o.glass = 0.0;
    o.park = 0.0;
    var p = lot.p;
    var lo = lot.lo;
    var hi = lot.hi;
    var ex = lot.ex;
    var ey = lot.ey;
    var id = lot.id;
    var edged = lot.edged;
    var rounds = 0;
    var blocked = false;
    var calm = 1.0;
    var towered = px > 4.0e-5;
    for (var j = 0; j < 18; j++) {
        let w = hi - lo;
        let size = min(w.x, w.y);
        let long = max(w.x, w.y);
        // A lot counts once it spans a few texels.
        let v = smoothstep(1.5, 4.0, size / px);
        if (v <= 0.0) { break; }
        if (!blocked && size < 0.005) { o.block = id; blocked = true; }
        o.small = id;
        // The nearest edge, and the way in from it.
        let a0 = p - lo;
        let a1 = hi - p;
        var e = a0.x;
        var dir = ex;
        if (a1.x < e) { e = a1.x; dir = -ex; }
        if (a0.y < e) { e = a0.y; dir = ey; }
        if (a1.y < e) { e = a1.y; dir = -ey; }
        // Every street its own width; terraces of one great complex are parted by mere seams.
        let hw = min(street_hw(size) * edged * calm * mix(0.3, 1.6, id.z * id.z), 0.2 * size);
        // The canyon round it: dark by day, lit by night, both with their mean kept.
        if (hw > 0.0) {
            let cv = clamp((hw - e) / px + 0.5, 0.0, 1.0);
            let mean = 1.0 - (1.0 - 2.0 * hw / w.x) * (1.0 - 2.0 * hw / w.y);
            o.tone *= mix(1.0, (1.0 - 0.55 * cv) / (1.0 - 0.55 * mean), v);
            o.lit *= mix(1.0, 1.0 + select(0.10, 0.25, j < 5) * (cv / mean - 1.0), v);
            o.dig = max(o.dig, v * cv * min(hw * 1.8, 1.2e-4));
            if (e < hw - 0.5 * px) { break; }
        }
        // Its roofs: their own height, tone and share of lights.
        let tall = min(size * 0.24, 1.3e-4) * (id.x * id.x - 0.25);
        let b = max(px, hw * 0.25);
        let t = clamp((e - hw) / b, 0.0, 1.0);
        o.h += v * tall * t;
        if (t > 0.0 && t < 1.0) { o.grad += dir * (v * tall / b); }
        // (From afar only the great lots tell; closer, roof differs from roof.)
        let near = smoothstep(2.0e-3, 3.0e-4, size);
        o.tone *= 1.0 + v * (mix(0.12, 0.34, near) * (id.x - 0.5) + 0.06 * (id.z - 0.5));
        o.dark += v * mix(0.10, 0.26, near) * (id.y - 0.5);
        o.lit *= mix(1.0, 0.4 + 2.4 * id.y * id.y * id.y, v * select(0.28, 0.6, j < 4));
        // Clusters of towers, far taller than the crust; their shadows are cast on screen.
        if (!towered && size < 1.5e-4) {
            towered = true;
            if (fract(id.y * 7.7 + id.x * 3.1) < crowd) {
                let foot = size * mix(0.30, 0.38, id.z);
                let in_t = clamp((e - foot) / px + 0.5, 0.0, 1.0);
                let up = mix(0.8e-4, 3.6e-4, id.x * id.x);
                o.h += v * up * in_t;
                o.tone *= 1.0 + v * 0.22 * in_t;
                o.lit *= 1.0 + v * (1.6 * in_t - 0.2);
                if (in_t > 0.99) { break; }
            }
        }
        // Gardens, where the city keeps some: whole blocks, and roofs.
        if (green > 0.0 && size < 0.003 && fract(id.x * 5.31 + id.y * 3.7) < green * select(0.08, 0.17, size > 0.0008)) {
            o.park = max(o.park, v);
        }
        if (size < MEGABLOCK * 1.6) { break; }
        lo += hw;
        hi -= hw;
        p = clamp(p, lo, hi);
        let u = hi - lo;
        let h2 = hash33(id * 1.73 + vec3f(3.1, f32(j) * 1.9 + 0.7, 5.3));
        let near_square = long < size * 1.4;
        // A great complex under one roof, in terraces.
        if (size < 1.6e-3 && calm > 0.9 && h2.y < 0.16) { calm = 0.22; }
        edged = 1.0;
        if (near_square && rounds < 1 && h2.x < 0.13 && size > 1.0e-4) {
            // A plaza: blocks in rings round a hub, in the largest circle the lot holds.
            let ctr = 0.5 * (lo + hi);
            let q = p - ctr;
            let r = length(q);
            let R = 0.5 * min(u.x, u.y);
            let n = 2.0 + floor(h2.y * 3.0);
            if (r < R) {
                let k = floor(r / R * n);
                let bw = R / n;
                rounds = 1;
                if (k < 0.5) {
                    // The hub: a dome.
                    let x = r / bw;
                    let vd = smoothstep(2.0, 6.0, bw / px);
                    let up = min(bw * 0.2, 1.0e-4);
                    o.h += vd * up * (1.0 - x * x);
                    o.grad -= (ex * q.x + ey * q.y) * (vd * 2.0 * up / (bw * bw));
                    o.tone *= 1.0 + 0.16 * vd * (1.0 - smoothstep(0.7, 1.0, x));
                    o.lit *= mix(1.0, 1.6, vd);
                    o.glass = vd * step(0.8, h2.z);
                    lo = vec2f(-bw);
                    hi = vec2f(bw);
                    p = q;
                } else {
                    let rd = (ex * q.x + ey * q.y) / r;
                    let td = (ey * q.x - ex * q.y) / r;
                    let mid = (k + 0.5) * bw;
                    let ns = max(4.0, round(TAU * mid / (bw * mix(0.8, 2.0, h2.z))));
                    let s = (atan2(q.y, q.x) / TAU + 0.5) * ns;
                    let arc = TAU * mid / ns;
                    p = vec2f(r - k * bw, fract(s) * arc);
                    lo = vec2f(0.0);
                    hi = vec2f(bw, arc);
                    ex = rd;
                    ey = td;
                    id = hash33(id * 1.31 + vec3f(k * 2.3 + 1.0, min(floor(s), ns - 1.0) * 0.61, 4.4));
                    continue;
                }
            }
            id = hash33(id * 1.31 + vec3f(7.7, 1.1, 0.4));
        } else if (h2.x > 0.91 && rounds < 2 && size > 1.5e-4) {
            // Streets askew inside the lot.
            rounds += 1;
            let ang = select(0.7853982, h2.y * 3.1415927, h2.z > 0.5);
            let ca = cos(ang);
            let sa = sin(ang);
            let c = 0.5 * (lo + hi);
            let q = vec2f((p.x - c.x) * ca + (p.y - c.y) * sa, (p.y - c.y) * ca - (p.x - c.x) * sa);
            let nx = ex * ca + ey * sa;
            let ny = ey * ca - ex * sa;
            let g2 = size * mix(0.22, 0.45, h2.z) * vec2f(1.0, mix(1.0, 1.8, h2.y));
            let cq = q / g2 + 0.37;
            let cc = floor(cq);
            p = (cq - cc) * g2;
            lo = vec2f(0.0);
            hi = g2;
            ex = nx;
            ey = ny;
            id = hash33(id * 1.31 + vec3f(cc * 1.7, 9.1));
            continue;
        }
        // Cut across its longer side: in two, on either side of a spine, or in a row of halls.
        var across_x = u.x > u.y;
        if (near_square) { across_x = fract(id.x * 7.31) < 0.5; }
        let L = select(u.y, u.x, across_x);
        let s0 = select(lo.y, lo.x, across_x);
        let x = clamp((select(p.y, p.x, across_x) - s0) / L, 0.0, 0.99999);
        var f0 = 0.0;
        var f1 = 1.0;
        var part = 0.0;
        if (h2.y < 0.58) {
            let m = mix(0.24, 0.76, h2.z);
            if (x < m) { f1 = m; } else { f0 = m; part = 1.0; }
        } else if (h2.y < 0.8) {
            let m = mix(0.3, 0.44, h2.z);
            if (x < m) { f1 = m; } else if (x > 1.0 - m) { f0 = 1.0 - m; part = 1.0; } else { f0 = m; f1 = 1.0 - m; part = 2.0; }
        } else {
            let n = clamp(round(L / min(u.x, u.y) * mix(1.6, 4.2, h2.z)), 2.0, 7.0);
            part = floor(x * n);
            f0 = part / n;
            f1 = (part + 1.0) / n;
        }
        if (across_x) { lo.x = s0 + f0 * L; hi.x = s0 + f1 * L; } else { lo.y = s0 + f0 * L; hi.y = s0 + f1 * L; }
        id = hash33(id * 1.31 + vec3f(part * 3.7 + 1.0, f32(j) + 2.0, 0.37));
    }
    return o;
}

// ---------------------------------------------------------------- rings of blocks

struct Rings {
    lot: Lot,     // the lot the point is on, between two rings and two radial streets
    dl: f32,      // distance to the nearest ring avenue
    kr: f32,      // which ring that is
    rr: f32,      // its radius
    k: f32,       // which band the point is in (0 the hub)
    ds: f32,      // distance to the nearest grand radial avenue
    hb: vec3f,    // hash of the band
}

// Radius of ring `k` of `n`: unevenly spaced, the last one the edge.
fn ring_radius(k: f32, n: f32, R: f32, id: vec3f) -> f32 {
    if (k < 0.5) { return 0.0; }
    if (k > n - 0.5) { return R; }
    return (k + 0.6 * (hash33(vec3f(k, id.xy * 37.0)).x - 0.5)) / n * R;
}

// `xy` from the centre (axes e1, e2): `n` rings of blocks out to R, `ns` grand avenues, in the
// shape `sh` (node_shape).
fn rings_at(xy: vec2f, e1: vec3f, e2: vec3f, R: f32, n: f32, ns: f32, sh: vec4f, id: vec3f) -> Rings {
    var o: Rings;
    let r = max(length(xy), 1e-7);
    let a = atan2(xy.y, xy.x);
    let pm = poly_metric(r, a, sh);
    let m = pm.x;
    let k0 = floor(m / R * n);
    var lo = 0.0;
    var hi = R * 1.0001;
    var kl = 0.0;
    var kh = n;
    for (var j = -1; j <= 2; j++) {
        let k = clamp(k0 + f32(j), 0.0, n);
        let q = ring_radius(k, n, R, id);
        if (q <= m && q >= lo) { lo = q; kl = k; }
        if (q > m && q < hi) { hi = q; kh = k; }
    }
    let bw = hi - lo;
    o.k = kl;
    o.hb = hash33(vec3f(kl + 0.5, id.yz * 41.0));
    let near_in = kl > 0.5 && m - lo < hi - m;
    o.dl = select(hi - m, m - lo, near_in);
    o.kr = select(kh, kl, near_in);
    o.rr = select(hi, lo, near_in);
    o.lot.edged = 1.0;
    if (kl < 0.5) {
        o.ds = 1e3;
        o.lot.p = xy;
        o.lot.lo = vec2f(-hi);
        o.lot.hi = vec2f(hi);
        o.lot.ex = e1;
        o.lot.ey = e2;
        o.lot.id = hash33(id * 1.9 + vec3f(0.3, 2.2, 7.1));
        return o;
    }
    let mid = 0.5 * (lo + hi);
    let want = bw * mix(0.7, 2.0, o.hb.x);
    var idx = 0.0;
    if (sh.x < 0.5) {
        let turn = fract(a / TAU + id.x);
        let nsec = ns * max(1.0, round(TAU * mid / want / ns));
        let s = turn * nsec;
        let arc = TAU * mid / nsec;
        idx = floor(s);
        o.ds = fold(turn * ns) / ns * TAU * r;
        o.lot.p = vec2f(m - lo, fract(s) * arc);
        o.lot.hi = vec2f(bw, arc);
        o.lot.ex = (e1 * xy.x + e2 * xy.y) / r;
        o.lot.ey = (e2 * xy.x - e1 * xy.y) / r;
    } else {
        let sec = TAU / sh.x;
        let side = 2.0 * mid * tan(0.5 * sec);
        let per = max(1.0, round(side / want));
        let s = clamp(r * sin(pm.y) / (2.0 * m * tan(0.5 * sec)) + 0.5, 0.0, 0.99999) * per;
        idx = pm.z * 37.0 + floor(s);
        o.ds = fold((a - sh.y) / sec + 0.5) * sec * r;
        o.lot.p = vec2f(m - lo, fract(s) * side / per);
        o.lot.hi = vec2f(bw, side / per);
        let an = a - pm.y;
        o.lot.ex = e1 * cos(an) + e2 * sin(an);
        o.lot.ey = e2 * cos(an) - e1 * sin(an);
    }
    o.lot.lo = vec2f(0.0);
    o.lot.id = hash33(vec3f(kl * 3.1 + 0.7, idx * 1.7 + 0.3, id.x * 53.0));
    return o;
}

// What runs across the fabric: the great avenues, the rings, the links, the walls of the tiling.
struct Avenues {
    cov: f32,     // covered by one
    dig: f32,     // how deep (radians)
    line: f32,    // their light
    hot: f32,     // beacons and hubs
}

struct Town {
    on: f32,      // 1 in a ring city
    lot: Lot,
    lum: f32,     // how lit the band is
    tone: f32,    // its shade by day
    halo: f32,    // the lights thicken around the ring cities
}

// ---------------------------------------------------------------- clefts
//
// The mark of these worlds: long straight clefts that split whole provinces and meet in stars,
// widest there and thinning out between. The city on their two banks has slid, one plate along
// the other: what crosses a cleft, streets, avenues and rings, goes on a little further.

struct Cleft {
    d: vec3f,     // the point, put back where its plate slid from
    cov: f32,     // down in a cleft
    core: f32,    // the line of light at the bottom
    rim: f32,     // the lined edge
    wide: f32,    // half-width there (radians)
}

// Reach of the slide on either side of a cleft (radians).
const SLIDE: f32 = 0.07;

// The star of cell `c`, if it holds one (w 0 or more).
fn star_at(c: vec3f, f: f32, prob: f32, off: vec3f) -> vec4f {
    let h = hash33(c + vec3f(18.6, 1.7, 9.2));
    let q = c + 0.15 + 0.7 * hash33(c * 1.37 + vec3f(6.0)) - off;
    let r = length(q);
    if (h.x > prob || abs(r - f) > 0.32) { return vec4f(0.0, 0.0, 0.0, -1.0); }
    return vec4f(q / r, h.y);
}

fn cleft_at(d: vec3f, px: f32) -> Cleft {
    var o: Cleft;
    o.d = d;
    let mon = g.city[1].w;
    if (mon <= 0.0) { return o; }
    let f = 2.1;
    let prob = mix(0.55, 0.95, mon);
    let off = g.v[5].xyz * 0.41 + vec3f(8.3, 1.9, 6.1);
    let cell = floor(d * f + off);
    var move_by = vec3f(0.0);
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let a = star_at(c, f, prob, off);
        if (a.w < 0.0) { continue; }
        // The star itself: a round well.
        let ra = length(d - a.xyz);
        let rw = mix(3.0e-3, 5.0e-3, a.w);
        if (ra < rw * 1.5) {
            let well = disc_cov(ra, rw, px);
            if (well > o.cov) { o.wide = rw * 0.5; }
            o.cov = max(o.cov, well);
            o.core = max(o.core, max(line_cov(ra - rw * 0.62, rw * 0.05, px), disc_cov(ra, rw * 0.16, px)));
            o.rim = max(o.rim, line_cov(ra - rw * 1.08, rw * 0.06, px));
        }
        // Each pair of neighbours once.
        for (var j = 14; j < 27; j++) {
            let e = vec3f(f32(j % 3) - 1.0, f32((j / 3) % 3) - 1.0, f32(j / 9) - 1.0);
            let cb = c + e;
            let le = hash33(c + cb + vec3f(0.7, 5.1, 3.6));
            if (le.x > 0.86) { continue; }
            let b = star_at(cb, f, prob, off);
            if (b.w < 0.0) { continue; }
            let n = normalize(cross(a.xyz, b.xyz));
            let across = dot(d, n);
            if (abs(across) > SLIDE) { continue; }
            // How far along, 0 at one star and 1 at the other.
            let ab = b.xyz - a.xyz;
            let t = dot(d - a.xyz, ab) / dot(ab, ab);
            if (t < 0.0 || t > 1.0) { continue; }
            // Some die out on the way.
            let last = select(1.0, mix(0.45, 0.8, le.z), le.y > 0.6);
            let alive = 1.0 - smoothstep(last * 0.7, last, t) * step(last, 0.99);
            let q = 2.0 * t / last - 1.0;
            let w = mix(1.0e-3, 2.8e-3, le.z * le.z) * mix(0.45, 1.0, q * q) * alive;
            let cv = line_cov(across, w, px) * step(1e-6, w);
            if (cv > o.cov) { o.wide = w; }
            o.cov = max(o.cov, cv);
            o.core = max(o.core, line_cov(across, w * 0.16 + 4.0e-5, px) * alive);
            o.rim = max(o.rim, line_cov(abs(across) - w * 1.12, w * 0.12, px) * alive);
            let s = sin(3.1415927 * clamp(t / last, 0.0, 1.0));
            let slip = mix(0.006, 0.017, le.y) * s * s * (1.0 - smoothstep(0.0, SLIDE, abs(across)));
            move_by += cross(n, d) * (slip * select(-1.0, 1.0, across > 0.0));
        }
    }
    o.d = normalize(d + move_by);
    return o;
}

// The ring cities, small ones cut into the great. Their rings and radial avenues go to `av`.
fn town_at(d: vec3f, px: f32, av: ptr<function, Avenues>) -> Town {
    var o: Town;
    o.on = 0.0;
    o.lum = 0.0;
    o.tone = 1.0;
    o.halo = 0.0;
    let mon = g.city[1].w;
    if (mon <= 0.0) { return o; }
    let fr = array<f32, 3>(21.0, 7.5, 2.6);
    let pr = array<f32, 3>(0.26, 0.38, 0.45);
    let r0 = array<f32, 3>(0.004, 0.012, 0.04);
    let r1 = array<f32, 3>(0.013, 0.045, 0.17);
    let sl = array<f32, 3>(4.0, 3.0, 2.0);
    var best = vec4f(0.0, 0.0, 0.0, -1.0);
    var shape = vec4f(0.0);
    var hk = vec3f(0.0);
    var level = 3;
    for (var q = 0; q < 3; q++) {
        if (r1[q] < px * 5.0) { continue; }
        let off = g.v[5].xyz * 0.29 + vec3f(sl[q] * 5.3, sl[q] * 3.7, sl[q] * 2.9);
        let cell = floor(d * fr[q] + off);
        var top = -1.0;
        for (var k = 0; k < 27; k++) {
            let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
            let node = mono_node(c, fr[q], pr[q] * mon, r0[q], r1[q], sl[q], off);
            if (node.w < 0.0) { continue; }
            let r = length(d - node.xyz);
            if (r > node.w * 2.6) { continue; }
            let sh = node_shape(c, sl[q]);
            let x = node_metric(d, node.xyz, sh) / (node.w * sh.w);
            o.halo = max(o.halo, (1.0 - smoothstep(0.95, 2.2, x)) * array<f32, 3>(0.5, 0.8, 1.0)[q]);
            if (x < 1.0 && level >= q) {
                let h = hash33(c * 2.11 + vec3f(sl[q] * 5.0, 0.3, 0.9));
                if (h.y > top) { top = h.y; best = node; shape = sh; hk = h; level = q; }
            }
        }
    }
    if (best.w < 0.0) { return o; }
    o.on = 1.0;
    let e1 = node_e1(best.xyz);
    let e2 = cross(best.xyz, e1);
    let v = d - best.xyz;
    let R = best.w * shape.w;
    let n = select(4.0 + floor(hk.y * 5.0), 3.0, level == 0);
    let ns = select(shape.x, 4.0 + 2.0 * floor(hk.z * 5.0), shape.x < 0.5);
    let xy = vec2f(dot(v, e1), dot(v, e2));
    let rg = rings_at(xy, e1, e2, R, n, ns, shape, hk);
    o.lot = rg.lot;
    // Two sorts: bright at heart, or a dark disc in bright outer rings.
    let hollow = hk.x > 0.62 && level > 0;
    let x = rg.k / n;
    o.lum = mix(0.15, 1.0, rg.hb.y) * mix(1.25, 0.8, x);
    if (rg.k < 0.5) { o.lum = 1.7; }
    if (hollow) { o.lum = select(0.05, 0.6 + 0.8 * rg.hb.y, x > 0.5); }
    o.tone = mix(0.86, 1.13, rg.hb.z) * select(1.0, 0.86, hollow && x <= 0.5);
    // The ring avenues: their own width, broken here and there, some twinned, some ticked.
    let w0 = best.w * mix(0.0028, 0.0052, hk.x);
    let hr = hash33(vec3f(rg.kr + 0.5, hk.yz * 29.0));
    let w = w0 * mix(0.6, 1.7, hr.z);
    let edge = rg.kr > n - 0.5;
    let there = select(0.0, 1.0, hr.y > 0.16 || edge);
    let cut = 0.12 + 0.88 * smoothstep(-0.25, 0.3, snoise(d * (3.5 / best.w) + hr * 9.0));
    let ring = line_cov(rg.dl, w, px);
    (*av).cov = max((*av).cov, ring);
    (*av).dig = max((*av).dig, ring * min(w * 0.9, 3.5e-4));
    var line = ring * there * cut;
    if (hr.x > 0.55) { line = max(line, line_cov(rg.dl - 3.2 * w, w * 0.45, px) * 0.6 * there * cut); }
    if (hr.x < 0.4 && shape.x < 0.5) {
        let nt = round(TAU * rg.rr / (w0 * 7.0));
        let tk = line_cov(fold((atan2(xy.y, xy.x) / TAU) * nt) * TAU * rg.rr / nt, w0 * 0.8, px);
        line = max(line, tk * line_cov(rg.dl - 2.5 * w0 - w, 2.5 * w0, px) * 0.6 * there);
    }
    let sp = line_cov(rg.ds, w0 * 0.55, px);
    (*av).cov = max((*av).cov, sp);
    (*av).dig = max((*av).dig, sp * w0 * 0.6);
    line = max(line, sp * (0.2 + 0.6 * cut) * select(1.0, 0.3, hollow));
    (*av).line = max((*av).line, line);
    let m = length(xy);
    (*av).hot = max((*av).hot, (1.0 - smoothstep(0.0, 0.10 * R, m)) * select(1.0, 0.25, hollow));
    return o;
}

// A few giant arcs that cross whole regions.
fn giants_at(d: vec3f, px: f32, av: ptr<function, Avenues>) {
    let mon = g.city[1].w;
    if (mon <= 0.0) { return; }
    let off = g.v[5].xyz * 0.29 + vec3f(5.3, 3.7, 2.9);
    let cell = floor(d * 1.1 + off);
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let node = mono_node(c, 1.1, 0.35 * mon, 0.22, 0.5, 1.0, off);
        if (node.w < 0.0) { continue; }
        let sh = node_shape(c, 1.0);
        let hk = hash33(c * 2.11 + vec3f(5.0, 0.3, 0.9));
        let R = node.w * sh.w;
        let m = node_metric(d, node.xyz, sh);
        let w = node.w * mix(0.0016, 0.003, hk.x);
        for (var j = 0; j < 3; j++) {
            let hr = hash33(vec3f(f32(j) + 0.5, hk.xy * 31.0));
            let rad = R * mix(0.55, 1.0, hr.x);
            let c1 = line_cov(m - rad, w * mix(0.6, 1.4, hr.z), px);
            if (c1 <= 0.0) { continue; }
            let cut = smoothstep(-0.05, 0.35, snoise(d * 2.2 + hr * 17.0)) * (0.25 + 0.75 * smoothstep(-0.3, 0.3, snoise(d * 17.0 + hr * 5.0)));
            (*av).cov = max((*av).cov, c1 * 0.7);
            (*av).dig = max((*av).dig, c1 * w * 0.5);
            (*av).line = max((*av).line, c1 * cut * 0.8);
        }
    }
}

// The lot of the open city at `d`, by the plan of its district. Avenues of the plan to `av`.
fn district_lot(dist: District, d: vec3f, px: f32, av: ptr<function, Avenues>) -> Lot {
    let uv = district_uv(dist, d);
    let h = dist.id;
    let hk = hash33(h * 13.1 + vec3f(1.7, 1.3, 2.9));
    let lay = i32(g.city[0].z + 0.5);
    var kind = lay;
    if (lay == 0) {
        kind = district_kind(h);
    } else if (lay == 5) {
        // The open fabric, now and then a district of another plan.
        kind = select(select(select(0, 4, h.x < 0.32), 2, h.x < 0.2), 1, h.x < 0.12);
    }
    let block = g.city[5].z;
    var o: Lot;
    o.ex = dist.e1;
    o.ey = dist.e2;
    o.edged = 1.0;
    let round_shape = vec4f(0.0, 0.0, 1.0, 1.0);
    if (kind == 1) {
        // Rings out to the district's edge and past it.
        let R = 1.9 / city_freq();
        let n = clamp(floor(R / (0.016 * block)), 4.0, 40.0);
        let rg = rings_at(uv, dist.e1, dist.e2, R, n, 6.0 + 2.0 * floor(hk.x * 4.0), round_shape, h);
        let c1 = max(line_cov(rg.dl, 2.4e-4, px), line_cov(rg.ds, 2.2e-4, px));
        (*av).cov = max((*av).cov, c1 * 0.8);
        (*av).line = max((*av).line, c1 * 0.22);
        return rg.lot;
    }
    if (kind == 2) {
        // A hive: hexagons of blocks round a hub.
        let S = 0.06 * mix(0.7, 1.2, hk.y) * block;
        let hc = hex_cell(uv / S);
        let rg = rings_at(hc.xy * S, dist.e1, dist.e2, 0.5 * S, 3.0, 6.0, vec4f(6.0, 0.0, 1.0, 1.0),
            hash33(vec3f(hc.zw * 3.7, h.x * 17.0)));
        let c1 = max(line_cov(rg.dl, 4.0e-4, px), line_cov(rg.ds, 2.2e-4, px));
        (*av).cov = max((*av).cov, c1 * 0.8);
        (*av).line = max((*av).line, c1 * 0.22);
        return rg.lot;
    }
    if (kind == 3) {
        // A grid of long blocks, an avenue every few of them.
        let b = 0.0085 * mix(0.7, 1.3, hk.y) * block * vec2f(1.0, mix(1.6, 2.6, hk.z));
        let q = uv / b;
        let c = floor(q);
        let every = vec2f(4.0, 3.0);
        let da = min(fold(q.x / every.x) * every.x * b.x, fold(q.y / every.y) * every.y * b.y);
        let c1 = line_cov(da, 2.2e-4, px);
        (*av).cov = max((*av).cov, c1 * 0.8);
        (*av).line = max((*av).line, c1 * 0.22);
        o.p = (q - c) * b;
        o.lo = vec2f(0.0);
        o.hi = b;
        o.id = hash33(vec3f(c, h.x * 31.0 + 5.0));
        return o;
    }
    if (kind == 4) {
        // An old town: irregular blocks along bent streets, each with a grid of its own.
        let T = 0.021 * mix(0.8, 1.3, hk.y) * block;
        let w = vec2f(snoise(vec3f(uv / T * 0.35, h.x * 10.0)), snoise(vec3f(uv / T * 0.35 + 5.2, h.y * 10.0))) * 0.2;
        let q = uv / T + w;
        let v1 = vor2(q, h.x * 50.0);
        let c1 = line_cov(v1.x * T, 1.8e-4, px);
        (*av).cov = max((*av).cov, c1 * 0.8);
        (*av).line = max((*av).line, c1 * 0.14);
        let ang = v1.y * TAU;
        let rq = vec2f(q.x * cos(ang) + q.y * sin(ang), q.y * cos(ang) - q.x * sin(ang)) * T;
        let b = T * vec2f(0.45, 0.6);
        let c = floor(rq / b);
        o.ex = dist.e1 * cos(ang) + dist.e2 * sin(ang);
        o.ey = dist.e2 * cos(ang) - dist.e1 * sin(ang);
        o.p = rq - c * b;
        o.lo = vec2f(0.0);
        o.hi = b;
        o.id = hash33(vec3f(c, v1.y * 77.0));
        return o;
    }
    // The open fabric: great lots whose own edges are never drawn, or their grid would show; the
    // lines wander a little.
    // Each district its own grain, square or drawn out into long halls, its rows slid one along the
    // other.
    let S0 = 0.034 * mix(0.45, 1.6, hk.y * hk.y) * block * vec2f(1.0, mix(1.0, 3.2, hk.x * hk.x));
    let wq = uv / S0.x * 0.3 + hk.zx * 9.0;
    var q = uv / S0 + hk.xz * 17.0 + vec2f(snoise(vec3f(wq, 1.3)), snoise(vec3f(wq, 7.9))) * 0.05;
    q.y += hash33(vec3f(floor(q.x), h.y * 19.0, 3.3)).x;
    let c = floor(q);
    o.p = (q - c) * S0;
    o.lo = vec2f(0.0);
    o.hi = S0;
    o.id = hash33(vec3f(c, h.x * 31.0 + 5.0));
    o.edged = 0.0;
    return o;
}

// ---------------------------------------------------------------- pebbles (an option)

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

// ---------------------------------------------------------------- the city

struct CityOut {
    col: vec3f,
    glow: f32,
    warm: f32,    // colour of that light, 0 cold white to 1 sodium
    canal: f32,   // water of the canals
    grad: vec3f,  // gradient of the built mass on the sphere (for the shading normal)
    block: vec3f, // hash of the block the texel is on (islands, reclaimed land)
    district: vec3f,
    border: f32,  // coverage by the district border (sea lanes where the sea is open)
    trench: f32,  // how far under the crust the point lies (thousandths of a radian; below 0, how
                  // far it stands over it): the shades and the shadows of the relief are worked
                  // out from it on screen
}

// The city at `d`. `px` is a texel, in radians. `sea` is 1 over a built-over sea, where the
// city stands on platforms: darker metal decks.
fn city_at(d0: vec3f, px: f32, sea: f32) -> CityOut {
    var o: CityOut;
    let cl = cleft_at(d0, px);
    let d = cl.d;
    let dist = district_at(d);
    let dch = dist.id;
    let dens = g.city[1].x;
    let green = g.city[1].y;
    let relief = g.city[5].x;
    let pits = g.city[5].y;
    let total = total_city();
    let s2 = g.v[5].xyz;
    let met = metro(d, px);
    let mf = 0.3 / px;

    var av: Avenues;
    let town = town_at(d, px, &av);
    giants_at(d, px, &av);
    // The networks: long straight avenues between the ring cities, not across them.
    let mon = g.city[1].w;
    if (mon > 0.0) {
        let lb = monument_links(d, px, 2.6, 0.45 * mon, 0.04, 0.17, 2.0);
        let lc = monument_links(d, px, 7.5, 0.38 * mon, 0.012, 0.045, 3.0);
        let lk = max(lb.x, lc.x * 0.8) * (1.0 - town.on);
        let cut = 0.35 + 0.65 * smoothstep(-0.3, 0.3, snoise(d * 31.0 + s2));
        av.cov = max(av.cov, lk);
        av.dig = max(av.dig, lk * 1.2e-4);
        av.line = max(av.line, lk * cut * 0.8);
        av.hot = max(av.hot, max(lb.y, lc.y) * 0.5);
    }
    let hx = hex_grid(d, px);
    av.cov = max(av.cov, hx.x * 0.8);
    av.dig = max(av.dig, hx.x * 3.0e-4);
    av.line = max(av.line, hx.x);
    av.hot = max(av.hot, hx.z * 0.6);

    var lot: Lot;
    if (town.on > 0.5) { lot = town.lot; } else { lot = district_lot(dist, d, px, &av); }
    // The borders between districts: a transit corridor, a hairline from afar.
    let bw = 2.0e-4;
    let edge = line_cov(dist.border, bw, px) * (1.0 - town.on);
    av.cov = max(av.cov, edge * 0.8);
    av.dig = max(av.dig, edge * 1.0e-4);
    av.line = max(av.line, edge * 0.25);
    var crowd = 0.0;
    if (px < 4.0e-5) {
        crowd = mix(0.3, 1.3, dens) * (0.012 + 0.45 * smoothstep(0.08, 0.42, fbm(d * 260.0 + s2.zxy, 3, 2.0, 0.5) + 0.12 * met.y));
    }
    let wv = weave(lot, px, select(green, 0.0, total), crowd);

    // ---- day
    let c_main = g.city[2].rgb;
    let c_dark = g.city[3].rgb;
    let c_acc = g.city[4].rgb;
    // Provinces: broad drifts of stone and metal, ragged and faint; grime at every scale.
    let n0 = fbm(d * 2.3 + s2.zxy, 4, 2.0, 0.5);
    let n1 = fbm_f(d * 13.0 + s2.yzx, octaves_for(13.0, mf, 2.1, 8.0), 2.1, 0.62);
    let n2 = fbm_f(d * 71.0 + s2.zyx + vec3f(3.3), octaves_for(71.0, mf, 2.2, 8.0), 2.2, 0.66);
    // (Quarters of their own tone, once they show.)
    let n3 = fbm_f(d * 420.0 + s2.xzy, octaves_for(420.0, mf, 2.2, 7.0), 2.2, 0.62);
    let steel = clamp(0.58 + 0.45 * n0 + 0.50 * n1 + 0.30 * n2 + 0.40 * n3 + 0.30 * (dch.y - 0.5) * (1.0 - town.on) + 0.12 * sea + wv.dark * min(relief, 1.0), 0.0, 1.0);
    var col = mix(c_main, c_dark, steel * 0.86);
    // Weathered copper and gold roofs, here and there.
    let acc = step(0.93, fract(wv.small.x * 9.7 + wv.small.z)) * 0.35 + 0.06 * smoothstep(0.1, 0.4, n1);
    col = mix(col, c_acc * luma(col) / max(luma(c_acc), 0.02), acc);
    col *= mix(1.0, max(wv.tone, 0.25), min(relief, 1.0));
    col *= (1.0 + 0.40 * n1 + 0.40 * n2 + 0.35 * n3) * mix(0.86, 1.14, dch.x) * mix(1.0, town.tone, town.on);
    col *= mix(vec3f(1.03, 1.0, 0.95), vec3f(0.96, 1.0, 1.05), smoothstep(-0.3, 0.3, n0 + 0.4 * n1));
    if (g.v[35].y > 0.5) {
        // Big pebbles: patches of contrasted colours the size of provinces.
        let tone_mean = 0.85 * luma(c_main);
        for (var k = 0; k < 2; k++) {
            let size = select(0.0021, 0.006, k == 0);
            let pb = pebble(d / size + s2 * 0.53 * f32(k + 1), f32(k) * 17.0 + 3.0);
            let v = smoothstep(2.0, 4.5, size / px) * select(0.5, 0.7, k == 0);
            let cr = 1.0 - smoothstep(0.0, 0.16, pb.edge);
            col = mix(col, pebble_tone(pb.id, c_main, c_dark, c_acc) * luma(col) / tone_mean, v) * (1.0 - v * cr * 0.5);
        }
    }
    // (Crowded roofs and their own shade: darker than bare stone.)
    col *= 0.86;
    // Domes and splashes of glass.
    col = mix(col, vec3f(0.42, 0.50, 0.60) * (0.7 + 0.5 * wv.small.y), max(met.w * 0.55, wv.glass * 0.4 * min(1.0, 0.3 + g.v[35].z)));
    if (!total && green > 0.0) {
        let lawn = mix(g.v[10].rgb, g.v[9].rgb, 0.3 * wv.small.z) * (0.45 + 0.35 * wv.small.y);
        // Green belts between the districts, whole blocks of gardens.
        let belt = line_cov(dist.border, 0.0035 * green, px) * step(dch.z + dist.pair, 1.4 * green) * (1.0 - town.on);
        col = mix(col, lawn * (1.0 + 0.4 * n2), max(wv.park, belt) * 0.85);
    }
    // The avenues: sunken, their floor darker and even.
    let floor_c = mix(c_dark, c_main, 0.30) * (0.62 + 0.25 * n2);
    col = mix(col, floor_c, av.cov * 0.72);
    // The clefts: near black, their edges lined with bronze.
    col = mix(col, mix(c_acc, c_main, 0.35) * 0.9, cl.rim * 0.55);
    col = mix(col, c_dark * 0.35, cl.cov * 0.9);
    // The walls of the hexagonal tiling, clad in the accent's metal.
    col = mix(col, mix(c_acc, c_main, 0.25) * 1.05, min(hx.x, 1.0) * 0.6);
    // Canals between lit quays, where the sea or the plan leaves some.
    let lay = i32(g.city[0].z + 0.5);
    let is_canal = select(0.0, 1.0, !total && lay != 5 && dist.pair < mix(0.1, 0.35, sea)) * (1.0 - town.on);
    o.canal = line_cov(dist.border, bw * 1.6, px) * is_canal;
    o.col = col;

    // ---- night
    // A metropolis map: burning cores, ragged suburbs, dark industrial voids.
    let voids = smoothstep(-0.30, 0.12, fbm(d * 1.9 + s2.xzy + vec3f(4.7), 4, 2.0, 0.5));
    let veins = smoothstep(-0.25, 0.35, n1) * (0.55 + 0.9 * smoothstep(-0.2, 0.3, n2));
    var lum = (0.10 + 0.34 * met.x + 0.55 * met.y + 0.30 * met.z) * mix(0.05, 1.0, voids) * mix(0.18, 1.3, veins) * mix(0.55, 1.35, dch.x);
    lum += town.halo * 0.45 * smoothstep(-0.05, 0.3, n1 + 0.5 * n2) * mix(0.4, 1.0, voids);
    lum = mix(lum, town.lum * mix(0.5, 1.0, voids) * mix(0.6, 1.2, veins), town.on * 0.9);
    lum *= (0.5 + 0.7 * dens) * mix(1.0, 0.7, sea);
    let lit = mix(1.0, wv.lit, min(relief, 1.0));
    var glow = 0.45 * lum * lit / (1.0 + 0.12 * lit) * (1.0 - 0.85 * wv.park);
    let lines = av.line * (1.0 + 0.6 * min(lum, 1.0));
    // White hearts, ember suburbs.
    let white = clamp(0.10 + 0.25 * met.y + 0.7 * met.w + 0.25 * step(0.86, wv.block.z), 0.0, 1.0);
    var warm_acc = glow * (1.0 - white);
    let quay = max(line_cov(dist.border, bw * 2.2, px) * is_canal - o.canal, 0.0);
    glow = glow * (1.0 - o.canal) + lines * 2.6 + av.hot * 2.2 + quay * 0.8;
    warm_acc += lines * 2.6 * 1.4 + av.hot * 2.2 * 1.2 + quay * 0.7;
    // The clefts: a line of embers at the bottom, faint light up the walls, broken here and there.
    let burn = 0.35 + 0.65 * smoothstep(-0.35, 0.25, snoise(d0 * 19.0 + s2.yxz) + 0.5 * snoise(d0 * 90.0 + s2));
    glow = mix(glow, 0.10, cl.cov * 0.9);
    warm_acc = mix(warm_acc, 0.12, cl.cov * 0.9);
    let ember = (cl.core * 6.0 + cl.cov * 1.1 + cl.rim * 0.5) * burn;
    glow += ember;
    warm_acc += ember * 1.35;
    o.warm = clamp(warm_acc / max(glow, 1e-4), 0.0, 2.0);
    // (Where only some of the land is built, somebody lives wherever it is: the ground view knows a town
    // from the country by its lights.)
    o.glow = select(glow, max(glow, 0.070), g.city[0].x < 0.999);
    o.block = wv.block;
    o.district = dch;
    o.border = line_cov(dist.border, 1.5e-4, px);

    // ---- relief
    o.grad = wv.grad * (1.0 - max(cl.cov, av.cov)) * relief * (0.5 + 0.7 * dens);
    let dig = max(max(wv.dig * relief, av.dig * pits * 1.4), cl.cov * max(cl.wide * 1.7 * pits, 3.5e-3));
    // (Deeper than anything else: the ground view knows them by it, and leaves them empty.)
    o.trench = (dig - wv.h * relief * (0.5 + 0.7 * dens)) * 1000.0;
    return o;
}

// How a town ends where the land is not all built, `um` being its share there (urban_mask): frayed the
// same whatever a texel holds, so that its edge stays where it is from orbit down to the street.
fn built_share(d: vec3f, um: f32, px: f32) -> f32 {
    if (um >= 0.999) { return 1.0; }
    let fray = 0.5 + 0.95 * fbm_f(d * 420.0 + g.v[5].yzx, octaves_for(420.0, 0.3 / px, 2.1, 6.0), 2.1, 0.55);
    return smoothstep(-0.10, 0.10, um * 1.25 - clamp(fray, 0.02, 1.0));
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
