// The ground of a living world seen from low altitude. Appended to noise.wgsl and common.wgsl.
//
// Everything is worked out in metres around an anchor on the sea-level sphere, near the camera:
// x and z on the tangent plane, y up. Single precision only holds about half a metre on a
// direction of the planet, which would make the ground tremble; here the large numbers are
// taken out on the CPU, in double precision (ground.rs).
//
// The relief: the heights of nested patches (generate.wgsl), then finer and finer noise down to
// the size of a pixel. The noise is laid on a lattice that repeats every NOISE_PERIOD metres and
// does not depend on the anchor, so the ground stays the same wherever one comes from.

struct Slot {
    // Patch coordinates (-1..1) of the point x, z (metres): (a . (1, x, z)) / (c . (1, x, z)).
    a: vec4f,   // w: opacity (a new patch fades in)
    b: vec4f,   // w: layer of the arrays
    c: vec4f,   // w: metres per texel
}

struct Ground {
    view_proj: mat4x4f,      // of eye-relative positions, in the anchor's frame
    shadow: array<mat4x4f, 4>, // light's view of anchor-relative positions, wider and wider
    eye: vec4f,              // from the anchor, metres; altitude above the ground
    t1: vec4f,               // the frame's axes, planet-fixed; planet radius, metres
    up: vec4f,               // metres per unit of height
    t2: vec4f,               // metres per unit of height for the look from orbit (with its bump)
    base: vec4f,             // the anchor on the noise lattice, metres; spacing of the finest grid
    sun: vec4f,              // direction to the star in the frame; finest texel of the patches
    cell: vec4<i32>,         // plants: first cell (face coordinates), cells a side, face seed
    cell_a: vec4f,           // tangent plane x of a cell offset (i, j): (a . (1, i, j)) / (c . (1, i, j))
    cell_b: vec4f,
    cell_c: vec4f,
    rock: vec4f,             // linear rgb; sea level (raw height)
    beach: vec4f,            // linear rgb; how far the plants are drawn, metres
    wood: vec4f,             // linear rgb; how far they are drawn in full, metres
    trop: vec4f,             // linear rgb; slots in use
    dry: vec4f,              // linear rgb; closeness: 0 as from orbit, 1 near the ground
    right: vec4f,            // the view's axes in the frame; tan of the half-angles
    fore: vec4f,
    slots: array<Slot, 7>,
    // The world's own flora (Preset::biota), 0: the usual one; where the woods are drawn as a
    // canopy, metres; how high the clouds begin; the frame's number.
    flora: vec4f,
    // The small cells close to the eye, for what is knee-high (`up_close`); as cell, cell_a...
    near: vec4<i32>,
    near_a: vec4f,
    near_b: vec4f,
    near_c: vec4f,
    // The tiles of waves: first axis over their side, and where the anchor lies on them (waves.rs).
    waves: array<vec4f, 3>,
    // The rings of plants, one cell in four of the ring before: how far each goes (metres), then its
    // cells a side.
    rings: array<vec4f, 4>,
    // The other way round from cell_a..c: the cell (from the first one) over a point of the tangent
    // plane, (a . (x, z, 1)) / (c . (x, z, 1)). For the city worlds, w: how green the town is; 1: built
    // over the seas too, -1: only in places; how dense, and 4 x the style it is built in.
    lot_a: vec4f,
    lot_b: vec4f,
    lot_c: vec4f,
}

@group(1) @binding(0) var<uniform> G: Ground;
@group(1) @binding(1) var g_make: texture_2d_array<f32>;
@group(1) @binding(2) var g_albedo: texture_2d_array<f32>;
@group(1) @binding(3) var g_mat: texture_2d_array<f32>;
@group(1) @binding(4) var g_height: texture_2d_array<f32>;
@group(1) @binding(5) var g_waves: texture_2d_array<f32>;
@group(1) @binding(6) var tiled: sampler;
@group(1) @binding(7) var looks: texture_2d_array<f32>;
@group(1) @binding(8) var fluff: texture_3d<f32>;
@group(1) @binding(9) var soft: sampler;

const NOISE_PERIOD: f32 = 32768.0;
const GRID: f32 = 512.0;

// ---------------------------------------------------------------- noise

// How much of a pattern `x` pixels wide to draw: what is but a few pixels wide is grain, not ground,
// and comes in late.
fn shows(x: f32) -> f32 { return smoothstep(select(3.0, 1.5, up_close()), select(10.0, 4.0, up_close()), x); }

// Noise of a wavelength (metres, a power of two) at a lattice point.
fn wave_at(p: vec3f, lam: f32) -> vec4f { return noised(p / lam, i32(NOISE_PERIOD / lam)); }

// ---------------------------------------------------------------- tiles

fn hash_hex(c: vec2<i32>, n: i32, salt: u32) -> vec3f {
    var v = vec3u(vec2u(c & vec2<i32>(n - 1)), salt) * vec3u(1664525u, 1013904223u, 1597334677u) + vec3u(1013904223u, 1664525u, 3812015801u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    v ^= v >> vec3u(16u);
    v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
    return vec3f(v >> vec3u(8u)) / 16777216.0;
}

// The tile `m` at `uv`, in pieces: cut into triangles, each corner of which has a piece of the tile
// of its own, moved and turned at random. Nothing ever comes back. (`n`: corners before the lattice
// does, a power of two; `turn`: how far a piece may be turned, 0 to 1: ripples keep their way.)
fn pieces(m: i32, uv: vec2f, dx: vec2f, dy: vec2f, n: i32, turn: f32) -> vec4f {
    let q = uv * 2.0;
    let c = floor(q);
    let f = q - c;
    let low = f.x + f.y < 1.0;
    var w = select(vec3f(f.x + f.y - 1.0, 1.0 - f.y, 1.0 - f.x), vec3f(1.0 - f.x - f.y, f.x, f.y), low);
    // One piece rules nearly everywhere: mixed, they would turn to mush.
    w = w * w * w;
    w = w * w;
    w /= w.x + w.y + w.z;
    w *= step(vec3f(0.06), w);
    w /= w.x + w.y + w.z;
    let i = vec2<i32>(c);
    var out = vec4f(0.0);
    for (var k = 0; k < 3; k++) {
        if (w[k] <= 0.0) { continue; }
        var o = vec2<i32>(0, 0);
        if (k == 0) { o = select(vec2<i32>(1, 1), vec2<i32>(0, 0), low); } else if (k == 1) { o = vec2<i32>(1, 0); } else { o = vec2<i32>(0, 1); }
        let h = hash_hex(i + o, n, u32(m));
        let a = (h.z - 0.5) * 6.2831853 * turn;
        let r = vec2f(cos(a), sin(a));
        let at = uv - (vec2f(i + o)) * 0.5;
        let s = textureSampleGrad(looks, soft, vec2f(r.x * at.x - r.y * at.y, r.y * at.x + r.x * at.y) + h.xy, m, vec2f(r.x * dx.x - r.y * dx.y, r.y * dx.x + r.x * dx.y), vec2f(r.x * dy.x - r.y * dy.y, r.y * dy.x + r.x * dy.y));
        // Its slope, turned back.
        let g = s.ba - 0.5;
        out += w[k] * vec4f(s.rg, r.x * g.x + r.y * g.y, r.x * g.y - r.y * g.x);
    }
    return out;
}

// ---------------------------------------------------------------- frame

// Point of the sphere above the tangent point q (metres), at height e.
fn place(q: vec2f, e: f32) -> vec3f {
    let R = G.t1.w;
    let s = dot(q, q) / (R * R);
    let L = sqrt(1.0 + s);
    let k = (1.0 + e / R) / L;
    return vec3f(q.x * k, e / L - R * s / (L * (1.0 + L)), q.y * k);
}

// The other way: tangent point and height of a position.
fn locate(p: vec3f) -> vec3f {
    let R = G.t1.w;
    let q = p.xz / (1.0 + p.y / R);
    let s = dot(p.xz, p.xz);
    let r = sqrt((R + p.y) * (R + p.y) + s);
    return vec3f(q, p.y + s / (r + R + p.y));
}

fn to_fixed(v: vec3f) -> vec3f { return G.t1.xyz * v.x + G.up.xyz * v.y + G.t2.xyz * v.z; }

fn lattice(q: vec2f) -> vec3f { return G.base.xyz + to_fixed(place(q, 0.0)); }

fn dir_at(q: vec2f) -> vec3f {
    return normalize(G.up.xyz + (G.t1.xyz * q.x + G.t2.xyz * q.y) / G.t1.w);
}

// ---------------------------------------------------------------- fields

struct Where { uv: vec2f, w: f32, layer: i32, texel: f32, c: f32, k: i32 }

fn slot_at(k: i32, q: vec2f) -> Where {
    let s = G.slots[k];
    let v = vec3f(1.0, q);
    let c = dot(s.c.xyz, v);
    let uv = vec2f(dot(s.a.xyz, v), dot(s.b.xyz, v)) / max(c, 1e-4);
    let m = max(abs(uv.x), abs(uv.y));
    return Where(uv, select(0.0, s.a.w * smoothstep(0.98, 0.84, m), c > 0.0), i32(s.b.w), s.c.w, c, k);
}

// Raw height of a texel: the generated one, and near the ground what its mountains gain
// (ground_raise.wgsl).
fn ground_at(t: vec2<i32>, layer: i32) -> f32 {
    let h = textureLoad(g_height, t, layer, 0).rg;
    return h.x + h.y * closeness();
}

// How much of it there is where `macro_relief` last looked, units of height.
var<private> raised: f32;

// Height above the sea (raw units, negative under it) in a patch, and its slope along the uv
// axes per texel: a cubic B-spline, smooth at any zoom.
fn patch_height(uv: vec2f, layer: i32) -> vec3f {
    let n = f32(textureDimensions(g_height).x);
    let t = (uv * 0.5 + 0.5) * n - 0.5;
    let i = floor(t);
    let f = t - i;
    let f2 = f * f;
    let f3 = f2 * f;
    let w0 = (1.0 - 3.0 * f + 3.0 * f2 - f3) / 6.0;
    let w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 6.0;
    let w2 = (1.0 + 3.0 * f + 3.0 * f2 - 3.0 * f3) / 6.0;
    let w3 = f3 / 6.0;
    let d0 = (-1.0 + 2.0 * f - f2) * 0.5;
    let d1 = (-4.0 * f + 3.0 * f2) * 0.5;
    let d2 = (1.0 + 2.0 * f - 3.0 * f2) * 0.5;
    let d3 = f2 * 0.5;
    let wx = vec4f(w0.x, w1.x, w2.x, w3.x);
    let wy = vec4f(w0.y, w1.y, w2.y, w3.y);
    let dx = vec4f(d0.x, d1.x, d2.x, d3.x);
    let dy = vec4f(d0.y, d1.y, d2.y, d3.y);
    var out = vec3f(0.0);
    raised = 0.0;
    let hi = vec2<i32>(i32(n) - 1);
    let o = vec2<i32>(i) - 1;
    for (var j = 0; j < 4; j++) {
        var r: vec4f;
        var more: vec4f;
        for (var k = 0; k < 4; k++) {
            let h = textureLoad(g_height, clamp(o + vec2<i32>(k, j), vec2<i32>(0), hi), layer, 0).rg;
            r[k] = h.x + h.y * closeness() - G.rock.w;
            more[k] = h.y;
        }
        raised += dot(more, wx) * wy[j];
        let v = dot(r, wx);
        out += vec3f(v * wy[j], dot(r, dx) * wy[j], v * dy[j]);
    }
    return out;
}

// Relief of the generated fields at q: height above the sea and slope along x and z, metres.
fn macro_relief(q: vec2f) -> vec3f { return macro_relief_at(q, 0.0); }

// The same for a mesh whose points are `gap` metres apart: patches much finer than that are
// left to the coarser ones, or a cliff between two points would turn into a row of teeth.
fn macro_relief_at(q: vec2f, gap: f32) -> vec3f {
    var out = vec3f(0.0);
    var left = 1.0;
    var more = 0.0;
    let used = i32(G.trop.w);
    for (var k = 0; k < used; k++) {
        var s = slot_at(k, q);
        if (gap > 0.0 && s.texel < G.slots[used - 1].c.w * 0.9) { s.w *= smoothstep(select(0.35, 0.75, up_close()), select(0.8, 1.5, up_close()), s.texel / gap); }
        if (s.w <= 0.001) { continue; }
        let h = patch_height(s.uv, s.layer);
        // Texels -> uv -> metres.
        let g = h.yz * f32(textureDimensions(g_height).x) * 0.5;
        let S = G.slots[k];
        let jx = (vec2f(S.a.y, S.b.y) - s.uv * S.c.y) / s.c;
        let jz = (vec2f(S.a.z, S.b.z) - s.uv * S.c.z) / s.c;
        out += left * s.w * vec3f(h.x, dot(g, jx), dot(g, jz));
        more += left * s.w * raised;
        left *= 1.0 - s.w;
        if (left < 0.002) { break; }
    }
    if (left >= 0.002) {
        // Beyond the patches: the whole planet's fields (the sea is flat there).
        let e = G.t1.w * 1.5708 / f32(textureDimensions(surface_tex).x);
        let h = textureSampleLevel(surface_tex, lin, dir_at(q), 0.0).w + datum();
        let hx = textureSampleLevel(surface_tex, lin, dir_at(q + vec2f(e, 0.0)), 0.0).w + datum();
        let hz = textureSampleLevel(surface_tex, lin, dir_at(q + vec2f(0.0, e)), 0.0).w + datum();
        out += left * vec3f(h - 0.0002 * step(h, 0.0), (hx - h) / e, (hz - h) / e);
    }
    raised = more;
    if (urban()) { out.x = city_floor(out.x); }
    return out * G.up.w;
}

// An altitude (units of height) without what high ground gains here (ground_raise.wgsl): the snow
// line stays where the climate puts it.
fn unraised(e: f32) -> f32 {
    let unit = G.near_b.w;
    var a = e;
    for (var i = 0; i < 4; i++) { a = mix(a, e - closeness() * 2600.0 / unit * smoothstep(500.0, 4500.0, a * unit), 0.7); }
    return a;
}

// Height only, cheap (shadows).
fn macro_height(q: vec2f) -> f32 {
    let used = i32(G.trop.w);
    for (var k = 0; k < used; k++) {
        let s = slot_at(k, q);
        if (s.w > 0.5) {
            let n = i32(textureDimensions(g_height).x);
            let t = (s.uv * 0.5 + 0.5) * f32(n) - 0.5;
            let i = vec2<i32>(floor(t));
            let f = fract(t);
            let h00 = ground_at(clamp(i, vec2<i32>(0), vec2<i32>(n - 1)), s.layer);
            let h10 = ground_at(clamp(i + vec2<i32>(1, 0), vec2<i32>(0), vec2<i32>(n - 1)), s.layer);
            let h01 = ground_at(clamp(i + vec2<i32>(0, 1), vec2<i32>(0), vec2<i32>(n - 1)), s.layer);
            let h11 = ground_at(clamp(i + vec2<i32>(1, 1), vec2<i32>(0), vec2<i32>(n - 1)), s.layer);
            var m = max(mix(mix(h00, h10, f.x), mix(h01, h11, f.x), f.y) - G.rock.w, 0.0) * G.up.w;
            // Table mountains and great dunes cast their shadows too.
            if (towering(biota())) { return m + lift_at(q, 8.0); }
            return m;
        }
    }
    return max(textureSampleLevel(surface_tex, lin, dir_at(q), 0.0).w + datum(), 0.0) * G.up.w;
}

// What the look from orbit takes for altitude 0 on a world without a sea, above its sea level
// (generate.wgsl `alt`), units of height.
fn datum() -> f32 { return select(0.0, 0.5 * (1.0 - smoothstep(-0.45, -0.35, G.rock.w)), G.rock.w < -0.4); }

struct Soil {
    make: vec4f,    // woods, grass, sand, bare rock
    albedo: vec3f,
    mat: vec4f,     // water, snow, water balance, temperature (deg C)
    texel: f32,     // metres
}

// The third share of the make-up, which stands for a height on some worlds. (The sampler only knows
// 256 places between two texels: a wall eight hundred metres high would come down in steps.)
fn step_of(uv: vec2f, layer: i32, lod: f32) -> f32 {
    if (lod > 0.0) { return textureSampleLevel(g_make, lin, uv, layer, lod).z; }
    let n = i32(textureDimensions(g_make).x);
    let t = uv * f32(n) - 0.5;
    let i = vec2<i32>(floor(t));
    let f = t - floor(t);
    let hi = vec2<i32>(n - 1);
    let a = textureLoad(g_make, clamp(i, vec2<i32>(0), hi), layer, 0).z;
    let b = textureLoad(g_make, clamp(i + vec2<i32>(1, 0), vec2<i32>(0), hi), layer, 0).z;
    let c = textureLoad(g_make, clamp(i + vec2<i32>(0, 1), vec2<i32>(0), hi), layer, 0).z;
    let d = textureLoad(g_make, clamp(i + vec2<i32>(1, 1), vec2<i32>(0), hi), layer, 0).z;
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// How much of the ground where `soil_at` last looked is the work of its waters, 0 to 0.9 (the wide
// waves of the fine relief would stand across the valleys); 1 beside a stream.
var<private> watered: f32;

fn soil_at(q: vec2f, fp: f32) -> Soil {
    var o: Soil;
    watered = 0.0;
    var left = 1.0;
    let used = i32(G.trop.w);
    for (var k = 0; k < used; k++) {
        let s = slot_at(k, q);
        if (s.w <= 0.001) { continue; }
        let lod = max(log2(fp / s.texel), 0.0);
        let uv = s.uv * 0.5 + 0.5;
        let w = left * s.w;
        var make = textureSampleLevel(g_make, lin, uv, s.layer, lod);
        if (stepped(biota()) && lod <= 0.0) { make.z = step_of(uv, s.layer, 0.0); }
        o.make += w * make;
        let hue = textureSampleLevel(g_albedo, lin, uv, s.layer, lod);
        o.albedo += w * hue.rgb;
        watered += w * hue.a;
        o.mat += w * textureSampleLevel(g_mat, lin, uv, s.layer, lod);
        o.texel += w * s.texel;
        left *= 1.0 - s.w;
        if (left < 0.002) { break; }
    }
    if (left >= 0.002) {
        let d = dir_at(q);
        let texel = G.t1.w * 1.5708 / f32(textureDimensions(albedo_tex).x);
        let lod = max(log2(fp / texel), 0.0);
        o.make += left * vec4f(0.0, 0.5, 0.0, 0.2);
        o.albedo += left * textureSampleLevel(albedo_tex, lin, d, lod).rgb;
        o.mat += left * vec4f(textureSampleLevel(material_tex, lin, d, lod).r, 0.0, 0.5, 10.0);
        o.texel += left * texel;
    }
    if (urban()) {
        // (Its fields hold the look from orbit alone: water, and the lights in place of the snow.)
        o.make = city_make(q);
        o.mat = vec4f(o.mat.x, o.mat.y, 0.45, 16.0);
    }
    return o;
}

// ---------------------------------------------------------------- fine relief

// Dunes: crests across the wind, their steep side downwind. Height (metres) and gradient.
fn dunes(p: vec3f, fp: f32) -> vec4f {
    var out = vec4f(0.0);
    var lam = 512.0;
    var amp = 26.0;
    for (var i = 0; i < 4; i++) {
        let fade = smoothstep(2.0, 6.0, lam / fp);
        if (fade <= 0.0) { break; }
        // Drawn out north-south.
        let s = vec3f(1.0, 0.25, 1.0);
        let bend = wave_at(p, lam * 4.0);
        let n = noised(p * s / lam + vec3f(bend.x * 0.9, 0.0, 0.0), i32(NOISE_PERIOD / lam));
        let a = sqrt(n.x * n.x + 0.0016);
        let v = max(1.0 - a * 2.2, 0.0);
        out += fade * amp * vec4f(v * v, 2.0 * v * (-2.2) * (n.x / a) * n.yzw * s / lam);
        lam *= 0.125;
        amp *= 0.1;
    }
    return out;
}

struct Fine { h: f32, g: vec2f }

// What the fields cannot hold: hills, spurs, ledges and boulders on rough ground, almost
// nothing on the plains, dunes in the sand seas. `fp`: the smallest size to draw, metres.
fn fine_relief(q: vec2f, big: vec3f, make0: vec4f, fp: f32) -> Fine {
    if (urban()) { return Fine(0.0, vec2f(0.0)); }
    let p = lattice(q);
    // (On the wet tropical worlds the third share is something else than sand.)
    var make = make0;
    if (TROPIC) { make.z = 0.0; }
    let steep = length(big.yz);
    // (Not by the slope where the mountains were raised, nor the rock for the widest of these
    // waves: both change from point to point there, and would tear them into trenches and blocks.)
    let up = smoothstep(20.0, 250.0, abs(raised) * G.near_b.w) * closeness();
    var rough = 0.3 + 0.9 * make.w + 0.8 * mix(smoothstep(0.08, 0.6, steep), 0.2, up);
    var h = 0.0;
    var g = vec3f(0.0);
    var lam = 4096.0;
    var from_ = 0;
    if (up_close()) {
        // The patches hold all but the last metres there; and what is added must not grow with the
        // slope, or it raises a blade along the edge of each cliff.
        rough = 0.35 + 0.45 * make.w;
        lam = 32.0;
        from_ = 7;
    }
    for (var i = from_; i < relief_steps(); i++) {
        let fade = smoothstep(1.6, 4.0, lam / fp);
        if (fade <= 0.0) { break; }
        let n = wave_at(p + vec3f(f32(i) * 37.0), lam);
        // Slopes already steep stay clean: the detail gathers on the ridges and the flats.
        let k = fade * mix(rough, 0.5, up * smoothstep(24.0, 200.0, lam)) * (1.0 - 0.95 * min(watered / 0.9, 1.0) * smoothstep(40.0, 180.0, lam)) * 0.075 / (1.0 + 3.0 * dot(g, g));
        h += k * lam * n.x;
        g += k * n.yzw;
        lam *= 0.5;
    }
    if (TROPIC) {
        // Lands full of pools lie flat, or the water would stand above its banks.
        let k = mix(evenness(biota()), 1.0, mix(smoothstep(0.03, 0.2, steep), 0.5, up));
        h *= k;
        g *= k;
    }
    if (DRY) {
        let own = dry_fine(p, make0.z, fp);
        let keep = mix(own.keep, 0.5, up);
        h = h * keep + own.h;
        g = g * keep + own.g;
    }
    if (up_close()) {
        let b = rock_blocks(p, make0, steep, fp);
        h += b.x;
        g += b.yzw;
    }
    let sand = smoothstep(0.15, 0.6, make.z);
    if (sand > 0.0) {
        let d = dunes(p, fp);
        // (On raised ground the wide waves stay whole: smoothed here and not beside, they would
        // stand in steps.)
        let keep = mix(0.25, 1.0, up);
        h = mix(h, h * keep + d.x, sand);
        g = mix(g, g * keep + d.yzw, sand);
    }
    // The shores stay where the fields put them; so do the streams.
    let land = smoothstep(0.0, select(250.0, 14.0, up_close()), big.x) * (1.0 - smoothstep(0.91, 0.99, watered));
    return Fine(max(h * land, -0.6 * max(big.x, 0.0)), vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)) * land);
}

// The part of the fine relief the distance leaves out, for shading only from far above.
fn closeness() -> f32 { return G.dry.w; }

fn relief(q: vec2f, fp: f32) -> vec3f {
    var big = macro_relief_at(q, fp);
    if (up_close() && fp > 1.6) {
        // Between two points of a wide mesh a cliff would stand as a row of teeth: their mean.
        // (Wider and wider: no step where it begins.)
        let o = fp * 0.55 * smoothstep(1.6, 2.6, fp);
        big = (big + macro_relief_at(q + vec2f(o, 0.6 * o), fp) + macro_relief_at(q + vec2f(-o, 0.6 * o), fp) + macro_relief_at(q + vec2f(0.0, -1.1 * o), fp)) * 0.25;
    }
    if (big.x <= 0.0) { return big; }
    let soil = soil_at(q, fp);
    let f = fine_relief(q, big, soil.make, fp);
    if (stepped(biota())) { return vec3f(big.x + settle(f.h, soil.mat.x) * closeness() + lift_at(q, fp * 5.0), big.yz + f.g * closeness()); }
    if (G.flora.x > 0.5) { return vec3f(big.x + settle(f.h, soil.mat.x) * closeness(), big.yz + f.g * closeness()); }
    return vec3f(big.x + f.h * closeness(), big.yz + f.g * closeness());
}

fn slope_normal(q: vec2f, g: vec2f) -> vec3f {
    let u = normalize(vec3f(q.x / G.t1.w, 1.0, q.y / G.t1.w));
    return normalize(u - vec3f(g.x, 0.0, g.y));
}

// How well a plant holds on ground of that slope: soil and turf slide off well before the rock does.
fn holds(slope: f32) -> f32 { return smoothstep(select(0.82, 0.95, up_close()), select(0.50, 0.6, up_close()), slope); }

// ---------------------------------------------------------------- light

fn sky_tint() -> vec3f {
    if (u.atm2.y < 0.5) { return vec3f(0.0); }
    return u.atm.xyz / max(max(u.atm.x, u.atm.y), max(u.atm.z, 1e-3));
}

struct Light { sun: vec3f, sky: vec3f }

// What white paper looks like under the star, of a brightness of one.
fn star_white() -> vec3f { return u.sun_color.rgb / max(dot(u.sun_color.rgb, vec3f(0.30, 0.45, 0.25)), 1e-3); }

// Sunlight reaching the ground around p, and the light of the sky.
fn light_at(up_l: vec3f) -> Light {
    let e = u.sun.w * u.sun_color.rgb;
    let mu = dot(up_l, G.sun.xyz);
    let day = smoothstep(-0.08, 0.12, mu);
    let near = closeness();
    // A low sun reddens through the thickness of the air.
    let red = exp(-(sky_tint() * 0.06 + vec3f(0.010, 0.034, 0.0) * step(sky_tint().r, sky_tint().b)) / max(mu + 0.12, 0.05) * near);
    let sky = e * mix(vec3f(0.5), sky_tint(), 0.6) * smoothstep(-0.20, 0.35, mu) * 0.17 * near * u.atm2.y;
    // By night, what the stars and the high air give: blue, and enough to find one's way.
    let night = e * vec3f(0.0024, 0.0034, 0.0056) * near * u.atm2.y * smoothstep(0.05, -0.20, mu);
    // A second sun lights the ground too (without shadows of its own).
    let other = second_sun(to_world(dir_at(vec2f(0.0)))) * 0.6;
    if (!urban()) {
        // Under a clear sky the open is five or six times as bright as the shade beside it; the sun
        // low, when more and more of the light comes from the sky, only twice.
        let high = smoothstep(0.05, 0.45, mu) * near * u.atm2.y;
        let cool = mix(vec3f(1.0), vec3f(0.90, 1.0, 1.16), step(sky_tint().r, sky_tint().b));
        return Light(e * day * red * mix(1.0, 1.32, high), (sky * cool * mix(0.96, 0.60, high) + night + e * 0.0015) * tuned(mu) + other);
    }
    return Light(e * day * red, (sky + night + e * 0.0015) * tuned(mu) + other);
}

// The light that comes from all round on a surface: the sky above, less blue than its zenith, and
// what the sunlit ground sends back from below. In place of a flat tint, which turned every
// shadow the colour of the air.
fn all_round(n: vec3f, L: Light, sky: f32) -> vec3f {
    let grey = dot(L.sky, vec3f(0.30, 0.45, 0.25));
    // (In a city the pale part of the sky is of the colour of the star, and its grey walls send back what they get.)
    let above = mix(L.sky, grey * select(vec3f(1.0), star_white(), urban()), 0.5) * sky;
    let below = L.sun * select(vec3f(0.60, 0.54, 0.45), vec3f(0.54), urban()) * 0.105 * max(G.sun.y, 0.0) * closeness();
    return mix(below + above * 0.30, above + below * 0.35, smoothstep(-0.9, 0.9, n.y));
}

fn cloud_low() -> f32 { return G.flora.z; }
// (The weather over it, when it is known already: it takes many reads.)
var<private> cover_here: f32 = -1.0;
fn cover_at(q: vec2f) -> f32 {
    if (u.cloud.y <= 0.0 || closeness() < 0.55) { return 0.0; }
    return low_cover(dir_at(q));
}
fn cloud_shade(q: vec2f) -> f32 {
    if (u.cloud.y <= 0.0) { return 1.0; }
    let d = dir_at(q);
    // Those one sees from below (low_clouds.wgsl), or from high up those of the view from orbit.
    let under = smoothstep(0.55, 0.95, closeness());
    var lit = 1.0;
    if (under > 0.0) { 
        if (cover_here < 0.0) { cover_here = cover_at(q); }
        lit = cloud_shadow(d * G.t1.w, d, to_fixed(G.sun.xyz), cover_here);
    }
    if (under < 1.0) {
        let p = to_world(d) * (1.0 + u.cloud.w) + normalize(u.sun.xyz) * u.cloud.w * 1.5;
        lit = mix(1.0 - 0.7 * u.cloud.y * cloud_density(to_planet(normalize(p)), 0.0), lit, under);
    }
    return lit;
}

// Shadow of the relief: up the ray to the star, over the heights around.
fn relief_shade(p: vec3f, fp: f32) -> f32 {
    let l = G.sun.xyz;
    if (l.y < -0.05) { return 1.0; }
    var lit = 1.0;
    var t = max(fp * 4.0, select(10.0, 3.0, up_close()));
    for (var i = 0; i < select(26, 15, up_close()); i++) {
        let c = locate(p + l * t);
        let gap = c.z - macro_height(c.xy);
        lit = min(lit, gap / (t * select(0.022, 0.03, up_close()) + select(0.8, 0.0, up_close())) + 0.5);
        if (lit <= 0.0 || c.z > 14000.0 + datum() * G.up.w) { break; }
        t *= select(1.38, 1.58, up_close());
    }
    return clamp(lit, 0.0, 1.0);
}
