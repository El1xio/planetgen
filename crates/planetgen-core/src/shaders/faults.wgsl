// Broken crusts (Terrain::faults): faults, grabens, rift canyons and the ridges of ice shells,
// cut into the relief rather than painted on it. The light, the erosion and the geology then
// treat them as any other ground; the colours only say what lies bare or dusted.
// Read by the relief and by the materials, only on worlds that ask for it (33.w: 1 rock, 2 an
// ice shell): the others keep the lines of generate.wgsl.

struct Breaks {
    // Change of height.
    h: f32,
    // Walls (bare rock) and floors (dust and debris) of the troughs, 0..1.
    wall: f32,
    floor: f32,
    // Ice shells: salts seeping out along the ridges, clean frost on their crests.
    stain: f32,
    frost: f32,
}

// Height per radian that is drawn as a slope of 1, whatever the exaggeration of the relief.
fn slope_unit() -> f32 { return clamp(1.0 / max(g.v[2].w * g.v[3].w, 1e-3), 2.0, 14.0); }

fn sphere_point(h: vec2f) -> vec3f {
    let z = h.x * 2.0 - 1.0;
    let a = h.y * 6.2831853;
    let r = sqrt(max(1.0 - z * z, 0.0));
    return vec3f(r * cos(a), z, r * sin(a));
}

// Direction the crust is pulled apart along, turning slowly from region to region: faults born
// of one stress run side by side.
fn stress(d: vec3f, salt: vec3f) -> vec3f {
    let a = vec3f(snoise(d * 0.6 + salt), snoise(d * 0.6 + salt.yzx + vec3f(3.7)), snoise(d * 0.6 + salt.zxy + vec3f(7.9)));
    return normalize(cross(d, a + vec3f(0.31, 0.12, -0.23)) + vec3f(1e-4));
}

// One size of faults: short segments, each widest in its middle and dying out at both ends,
// which overlap and relay one another along the stress. `f`: segments per radian. `spread`: how
// far their directions scatter. ice: ridges with a groove instead of grabens and scarps.
fn fault_layer(d: vec3f, t: vec3f, f: f32, width: f32, density: f32, spread: f32, ice: bool, texel: f32, salt: vec3f) -> Breaks {
    var o = Breaks(0.0, 0.0, 0.0, 0.0, 0.0);
    // Too fine for these texels.
    if (width / f < texel * 0.3) { return o; }
    let mf = max_freq();
    let n = cross(d, t);
    let p = d * f;
    let cell = floor(p);
    // Path of the faults: kinks at every scale, each a share of its own length.
    let path = fbm_f(d * f * 2.6 + salt.yzx, octaves_for(f * 2.6, mf, 2.1, 6.0), 2.1, 0.5) * 0.05;
    // The two walls crumble each in its own way.
    let wf = f * 0.35 / width;
    let wo = octaves_for(wf, mf, 2.1, 4.0);
    let crumble = vec2f(fbm_f(d * wf + salt.zxy, wo, 2.1, 0.55), fbm_f(d * wf + salt + vec3f(5.3), wo, 2.1, 0.55));
    let su = slope_unit();
    var shoulder = 0.0;
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let r = hash33(c + salt);
        if (r.x > density) { continue; }
        var m = c + 0.2 + 0.6 * hash33(c + salt + 17.0);
        // Only the cells the surface goes through.
        let ml = length(m);
        if (abs(ml - f) > 0.35) { continue; }
        m *= f / ml;
        let r2 = hash33(c + salt + 41.0);
        var a = (r.y - 0.5) * spread;
        // Now and then the conjugate direction.
        if (r2.z > 0.86) { a += 1.05; }
        let tt = t * cos(a) + n * sin(a);
        let nn = n * cos(a) - t * sin(a);
        let v = p - m;
        let s = dot(v, tt) / mix(0.4, 0.8, r.z);
        if (abs(s) >= 1.0) { continue; }
        let off = (dot(v, nn) + path) / f;
        let w0 = width * mix(0.3, 1.0, r2.x) * (1.0 - s * s) / f;
        let w = max(w0, texel * 1.3);
        // A fault thinner than a texel is as faint as it is thin.
        let k_thin = w0 / w;
        if (abs(off) > w * 5.0 || k_thin < 0.05) { continue; }
        let ragged = select(crumble.x, crumble.y, off > 0.0);
        let x = abs(off) / w - ragged * 0.6;
        if (ice) {
            let q = (x - 0.62) / 0.3;
            o.h = max(o.h, exp(-q * q) * w * su * 0.32 * k_thin);
            o.stain = max(o.stain, exp(-x * x * 0.5) * 0.35 * k_thin * r2.y);
            continue;
        }
        let depth = w * su * 0.5 * k_thin;
        if (r2.y < 0.22) {
            // Thrust scarp: one side pushed over the other, sloping back to the plain.
            let e = off / w;
            let lift = smoothstep(-0.35, 0.35, e + ragged * 0.4) * exp(-max(e, 0.0) * 0.8);
            shoulder = max(shoulder, lift * depth * 0.9);
            o.wall = max(o.wall, (1.0 - smoothstep(0.2, 0.6, abs(e))) * 0.5 * k_thin);
            continue;
        }
        // Graben: the ground dropped between two walls; one often fell further than the other.
        let tilt = 1.0 + 0.35 * (r2.z - 0.4) * clamp(off / w, -1.0, 1.0);
        let inside = 1.0 - smoothstep(0.45, 1.0, x);
        o.h = min(o.h, -inside * depth * tilt);
        shoulder = max(shoulder, 0.1 * depth * exp(-max(x - 1.0, 0.0) * 1.6) * (1.0 - inside));
        o.wall = max(o.wall, inside * (1.0 - inside) * 4.0 * k_thin);
        o.floor = max(o.floor, smoothstep(0.75, 1.0, inside) * k_thin);
    }
    o.h += shoulder;
    return o;
}

fn add_breaks(a: Breaks, b: Breaks, k: f32) -> Breaks {
    return Breaks(a.h + b.h * k, max(a.wall, b.wall * k), max(a.floor, b.floor * k), max(a.stain, b.stain * k), max(a.frost, b.frost * k));
}

// Faulted rock: provinces of grabens and scarps of every size, quiet plains between them.
fn rock_faults(d: vec3f, amount: f32, texel: f32) -> Breaks {
    let s2 = g.v[5].xyz;
    var o = Breaks(0.0, 0.0, 0.0, 0.0, 0.0);
    let where_n = fbm(d * 1.3 + s2.zyx + vec3f(2.9), 4, 2.1, 0.5);
    let k = smoothstep(0.1 - 0.6 * amount, 0.35 - 0.6 * amount, where_n);
    if (k <= 0.0) { return o; }
    let t = stress(d, s2.xzy);
    o = add_breaks(o, fault_layer(d, t, 2.3, 0.062, 0.6 + 0.4 * amount, 0.5, false, texel, s2 + vec3f(1.7)), k);
    o = add_breaks(o, fault_layer(d, t, 6.0, 0.05, 0.5 + 0.4 * amount, 0.7, false, texel, s2.yzx + vec3f(8.3)), k * 0.9);
    o = add_breaks(o, fault_layer(d, t, 19.0, 0.045, 0.4 + 0.3 * amount, 0.9, false, texel, s2.zxy + vec3f(4.1)), k * 0.8);
    o = add_breaks(o, fault_layer(d, t, 75.0, 0.045, 0.4, 1.1, false, texel, s2.xzy + vec3f(6.6)), k * 0.7);
    return o;
}

// Ice shells pulled by tides (Europa): long arcs over the globe, each cutting those before it.
// Most are narrow double ridges with a groove, some are cusped arcs, a few are smooth bands where
// the shell opened and filled; salts stain the ice beside some stretches of the older water ways.
fn ice_breaks(d: vec3f, amount: f32, texel: f32) -> Breaks {
    let s2 = g.v[5].xyz;
    let mf = max_freq();
    let su = slope_unit();
    var o = Breaks(0.0, 0.0, 0.0, 0.0, 0.0);
    // Webs of smaller ridges under the great arcs, and the odd chasm.
    let t = stress(d, s2.xzy);
    o = add_breaks(o, fault_layer(d, t, 40.0, 0.05, 0.75, 3.1, true, texel, s2.zxy + vec3f(4.1)), 1.0);
    o = add_breaks(o, fault_layer(d, t, 15.0, 0.04, 0.75, 3.1, true, texel, s2.yzx + vec3f(8.3)), 1.0);
    o = add_breaks(o, fault_layer(d, t, 5.0, 0.02, 0.8, 2.6, true, texel, s2 + vec3f(1.7)), 1.0);
    o = add_breaks(o, fault_layer(d, t, 3.6, 0.03, 0.2, 0.8, false, texel, s2.xzy + vec3f(2.2)), 1.0);

    let bend = vec2f(snoise(d * 1.4 + s2.zyx), snoise(d * 1.9 + s2 + vec3f(6.1)));
    let kink = fbm_f(d * 9.0 + s2.zxy, octaves_for(9.0, mf, 2.1, 9.0), 2.1, 0.48) * 0.012;
    let ragged = fbm_f(d * 140.0 + s2.yzx, octaves_for(140.0, mf, 2.1, 6.0), 2.1, 0.55);
    // Where the brines came up.
    let seep = smoothstep(-0.25, 0.45, fbm_f(d * 6.0 + s2.xzy, octaves_for(6.0, mf, 2.1, 8.0), 2.1, 0.55));
    let count = 10 + i32(amount * 44.0);
    for (var i = 0; i < count; i++) {
        let fi = f32(i);
        let h = hash33(s2 * 0.29 + vec3f(fi * 3.91, 6.1, fi * 0.77));
        let h2 = hash33(s2 * 0.83 + vec3f(2.3, fi * 4.4, 9.9));
        let h3 = hash33(s2 * 0.57 + vec3f(fi * 1.7, 3.3, 5.5));
        let nrm = sphere_point(h.xy);
        // Middle of the arc, on its own circle.
        let c0 = sphere_point(h2.xy);
        let mid = normalize(c0 - nrm * dot(c0, nrm) + vec3f(1e-4));
        let side = cross(nrm, mid);
        let u = atan2(dot(d, side), dot(d, mid));
        let s = u / mix(0.4, 1.9, h.z);
        if (abs(s) >= 1.0) { continue; }
        var off = dot(d, nrm) + dot(bend, vec2f(h3.x - 0.5, h3.y - 0.5)) * 0.16 + kink;
        let band = h2.z > 0.86;
        if (h3.z < 0.25) {
            // Cycloid: arcs meeting in cusps, one a day as the tide swings.
            off += mix(0.012, 0.03, h3.y) * (abs(sin(u * mix(6.0, 13.0, h3.x))) - 0.63);
        }
        let taper = sqrt(1.0 - s * s);
        let w0 = select(mix(0.0016, 0.006, h2.z * h2.z), mix(0.007, 0.018, h3.y), band) * taper;
        let w = max(w0, texel * 1.3);
        let thin = w0 / w;
        let x = abs(off) / w * (1.0 + 0.35 * ragged);
        if (x > 6.0 || thin < 0.05) { continue; }
        let fresh = fi / f32(count);
        if (band) {
            // New crust: level, finely grooved along its length, between two low lips.
            let body = 1.0 - smoothstep(0.88, 1.0, x);
            let q = (x - 0.98) / 0.09;
            let groove = sin(off / w * 24.0) * smoothstep(0.0, 1.0, w / (texel * 24.0));
            let nh = (exp(-q * q) * 0.05 + body * groove * 0.008) * w * su;
            o.h = mix(o.h, 0.0, body) + nh;
            o.stain = mix(o.stain, (0.35 + 0.4 * h3.x) * mix(0.3, 1.0, seep) * (1.0 + 0.4 * ragged), body * 0.9);
            o.frost = o.frost * (1.0 - body);
            continue;
        }
        let q = (x - 0.6) / 0.27;
        let cover = 1.0 - smoothstep(0.9, 1.3, x);
        let crest = exp(-q * q);
        o.h = mix(o.h, 0.0, cover) + (crest * 0.55 - exp(-x * x * 14.0) * 0.2) * w * su * thin;
        o.frost = max(o.frost * (1.0 - cover), crest * thin * fresh);
        // A soft, uneven halo, strong on some arcs, absent from others.
        let halo = exp(-x * x * 0.16) * thin * mix(0.25, 1.0, seep) * smoothstep(0.0, 0.5, h3.x) * mix(0.5, 1.0, fresh);
        o.stain = max(o.stain, halo);
    }
    return o;
}

// Rift canyons (Valles Marineris): a few systems of parallel troughs that opened side by side
// and merged; walls cut back into alcoves and side canyons between spurs; broad floors with
// landslides and what is left of the plateau.
fn rift_canyons(d: vec3f, amount: f32, texel: f32) -> Breaks {
    let s2 = g.v[5].xyz;
    var o = Breaks(0.0, 0.0, 0.0, 0.0, 0.0);
    let mf = max_freq();
    // Signed distance to the rim (radians, < 0 inside).
    var e = 1.0;
    let bend = snoise(d * 1.6 + s2.zxy) * 0.09 + snoise(d * 4.5 + s2) * 0.018;
    let pinch = snoise(d * 7.0 + s2.yzx);
    let count = 2 + i32(amount * 5.0);
    for (var i = 0; i < count; i++) {
        let fi = f32(i);
        let h = hash33(s2 * 0.41 + vec3f(fi * 2.93, 4.7, fi * 1.31));
        let h2 = hash33(s2 * 0.67 + vec3f(8.1, fi * 3.7, 1.9));
        let mid = sphere_point(h.xy);
        let nrm = normalize(cross(mid, sphere_point(h2.xy)) + vec3f(1e-4));
        let u = dot(d, cross(nrm, mid));
        if (dot(d, mid) < 0.5) { continue; }
        let v = dot(d, nrm) + bend;
        // The first system is the great one.
        let size = mix(0.45, 1.0, h2.z) * select(0.7, 1.0, i == 0) * mix(0.75, 1.1, amount);
        for (var j = 0; j < 4; j++) {
            let r = hash33(vec3f(fi * 5.3 + 1.7, f32(j) * 7.1, s2.x * 0.37));
            let len = size * mix(0.2, 0.5, r.x);
            let s = (u - (r.y - 0.5) * size * 0.8) / len;
            let w = size * mix(0.02, 0.042, r.z) * (1.0 + 0.3 * pinch);
            // Rounded ends.
            let along = max(abs(s) - 1.0, 0.0) * len;
            let open = sqrt(max(1.0 - s * s, 0.0));
            let x = abs(v - (f32(j) - 1.5) * size * 0.05) - w * open;
            e = min(e, select(x, length(vec2f(max(x, 0.0), along)), along > 0.0));
        }
    }
    if (e > 0.045) { return o; }
    // Side canyons: narrow, branching, longest from the greatest walls.
    let q = d * 24.0 + s2.yxz;
    let qw = q + vec3f(snoise(q * 0.7), snoise(q * 0.7 + vec3f(4.4)), snoise(q * 0.7 + vec3f(8.8))) * 0.35;
    let c1 = 1.0 - abs(snoise(qw));
    let c2 = 1.0 - abs(snoise(qw * 2.6 + vec3f(3.1)));
    let c3 = 1.0 - abs(snoise(qw * 6.5 + vec3f(5.9)));
    e -= pow(c1, 14.0) * 0.02 * smoothstep(-0.2, 0.5, pinch + 0.3) + pow(c2, 9.0) * 0.004 + pow(c3, 5.0) * 0.0015 - 0.002;
    // Spurs and gullies, down to the texels.
    e += fbm_f(d * 60.0 + s2, octaves_for(60.0, mf, 2.1, 8.0), 2.1, 0.55) * 0.0035;
    if (e >= 0.004) { return o; }
    let run = 0.011;
    let depth = run * slope_unit() * 1.0;
    let x = clamp(-e / run, 0.0, 1.0);
    // A cliff under the rim, then slopes of debris flattening out to the floor.
    let fall = 1.0 - (1.0 - x) * (1.0 - x);
    // Mesas left standing, hummocks of landslides.
    let deep = smoothstep(0.013, 0.026, -e);
    let mesa = smoothstep(0.4, 0.75, snoise(d * 13.0 + s2.zyx)) * 0.4;
    let slump = (fbm_f(d * 45.0 + s2.xzy, octaves_for(45.0, mf, 2.1, 7.0), 2.1, 0.55) * 0.5 + 0.2) * 0.16;
    o.h = -fall * depth * (1.0 - deep * mesa) + slump * depth * smoothstep(0.7, 1.0, x);
    // The rim, lifted a little.
    o.h += 0.04 * depth * (1.0 - smoothstep(0.0, 0.004, abs(e)));
    let edge = smoothstep(0.0, 0.12, x);
    o.floor = smoothstep(0.75, 1.0, x) * (1.0 - 0.5 * deep * mesa);
    o.wall = edge * (1.0 - o.floor);
    return o;
}

// What the breaks do to the colour of the ground: little, the relief says the rest. `bare`:
// how much of it no snow covers.
fn break_colours(col: vec3f, b: Breaks, rock: vec3f, frost: vec3f, bare: f32) -> vec3f {
    // Fresh faces: the ground's own tone, drawn towards the rock beneath.
    let l = luma(col);
    var c = mix(col, mix(col, rock * (l / max(luma(rock), 1e-3)), 0.5) * 0.7, b.wall * 0.75 * bare);
    c = mix(c, mix(col, rock * (l / max(luma(rock), 1e-3)), 0.3) * 0.72, b.floor * 0.7 * bare);
    let salt = g.v[20].rgb * min(1.0, l * 0.6 / max(luma(g.v[20].rgb), 1e-3));
    c = mix(c, salt, b.stain * 0.95);
    return mix(c, max(c, frost * 0.9), b.frost * 0.22);
}
