// The deserts of one landscape each (Preset::biota 34 to 36): sand seas, oases, outback. In place
// of tropicworlds.wgsl. As there, coasts, heights and rivers are left alone, and what a texel
// cannot hold is replaced by its mean.
//
// Their dunes are the same from orbit to the ground: the height worked out here is what the
// ground view raises (own_step, `lift_of` in ground_dry.wgsl).

const TROPIC: bool = true;
const DRY: bool = true;
const SANDSEA: i32 = 34;
const OASES: i32 = 35;
const OUTBACK: i32 = 36;

var<private> own_pool: vec4f = vec4f(0.0);
// What the ground view raises: 0..1.
var<private> own_step: f32 = 0.0;
// Tilt the dunes give the ground, along it.
var<private> own_lean: vec3f = vec3f(0.0);
// How much of the small relief the sand buries.
var<private> own_bury: f32 = 0.0;
// The water plants find here.
var<private> own_damp: f32 = 0.0;
var<private> ash_left: f32 = 0.45;

// ---------------------------------------------------------------- sand

// A sand sea: a country under one wind.
struct Erg {
    edge: f32,    // distance to its border, 0 on it
    kind: f32,    // 0..1: crescents, then long ridges, then stars
    tint: f32,
    a: vec3f,     // where the wind blows
    b: vec3f,     // along the crests
}

fn erg_at(d: vec3f, s: vec3f, f: f32) -> Erg {
    let p = d * f + s + warp3(d * f * 0.8 + s.zxy) * 0.24 + warp3(d * f * 3.7 + s.yzx) * 0.07;
    let cell = floor(p);
    var f1 = 9.0;
    var f2 = 9.0;
    var at = vec3f(0.0);
    for (var k = 0; k < 27; k++) {
        let c = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let q = c + 0.15 + 0.7 * hash33(c);
        let l = length(p - q);
        if (l < f1) { f2 = f1; f1 = l; at = q; } else if (l < f2) { f2 = l; }
    }
    let h = hash33(at * 13.7 + vec3f(3.1, 0.7, 5.9));
    let up = normalize(at - s);
    // Winds blow mostly along the parallels.
    let e = normalize(vec3f(up.z, 0.0, -up.x) + vec3f(1e-4, 0.0, 0.0));
    let n = cross(up, e);
    let t = (h.x - 0.5) * 1.7;
    let a = e * cos(t) + n * sin(t);
    return Erg(f2 - f1, h.y, h.z, a, cross(up, a));
}

// One set of dunes, f to the radian: gentle up the wind, steep down it, their crests wandering,
// broken where sand is short. 0..1. `lee`: where along the wave the crest is, `len`: how much
// longer than wide, `w`: how much the crests wander.
fn dune_row(d: vec3f, a: vec3f, b: vec3f, f: f32, lee: f32, len: f32, w: f32, s: vec3f) -> f32 {
    let q = (d - b * dot(d, b) * (1.0 - 1.0 / len)) * f;
    let bend = w * (snoise(q * 0.27 + s) + 0.35 * snoise(q * 0.85 + s.yzx));
    let t = fract(dot(d, a) * f + bend);
    let most = smoothstep(-0.55, 0.30, snoise(q * 0.36 + s.zxy));
    let up = t / lee;
    let down = (1.0 - t) / (1.0 - lee);
    return most * min(up * sqrt(up), down * (0.7 + 0.3 * down));
}

fn dune_height(d: vec3f, e: Erg, f: f32, s: vec3f) -> f32 {
    if (e.kind < 0.45) { return dune_row(d, e.a, e.b, f, 0.74, 2.6, 0.75, s); }
    if (e.kind < 0.80) { return dune_row(d, e.a, e.b, f, 0.56, 9.0, 0.55, s); }
    // Stars: three winds in turn, arms that meet in a peak.
    let r0 = dune_row(d, e.a, e.b, f * 0.8, 0.56, 1.8, 0.7, s);
    let r1 = dune_row(d, e.a * 0.5 + e.b * 0.866, e.b * 0.5 - e.a * 0.866, f * 0.8, 0.56, 1.8, 0.7, s.yzx);
    let r2 = dune_row(d, e.a * 0.5 - e.b * 0.866, e.b * 0.5 + e.a * 0.866, f * 0.8, 0.56, 1.8, 0.7, s.zxy);
    return 0.62 * max(r0, max(r1, r2)) + 0.17 * (r0 + r1 + r2);
}

struct Sand {
    tone: f32,    // 0..1, the height of all the sets together
    lift: f32,    // that of the two sets the ground view raises
    lean: vec3f,
}

// Every set of dunes, from the swells seen from orbit to those a walker climbs. `first`: the
// first of the two sets with a height of its own, to the radian; `share`: that of the larger one.
fn sand_at(d: vec3f, e: Erg, s: vec3f, first: f32, share: f32) -> Sand {
    var o = Sand(0.0, 0.0, vec3f(0.0));
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    for (var i = 0; i < 4; i++) {
        var f = first;
        var k = 0.30;
        if (i == 0) { f = first * 0.026; k = 0.27; }
        if (i == 1) { f = first * 0.125; k = 0.25; }
        if (i == 3) { f = first * 4.3; k = 0.18; }
        let v = seen(1.0 / f);
        o.tone += k * 0.40;
        if (v <= 0.0) { continue; }
        let salt = s + f32(i) * 7.3;
        let h = dune_height(d, e, f, salt);
        let step = 0.035 / f;
        let hx = dune_height(normalize(d + t1 * step), e, f, salt);
        let hy = dune_height(normalize(d + t2 * step), e, f, salt);
        o.tone += k * v * (h - 0.40);
        // (Not the jump from one crest to the next trough.)
        o.lean += (t1 * clamp(hx - h, -0.2, 0.2) + t2 * clamp(hy - h, -0.2, 0.2)) / 0.035 * v * k;
        if (i == 2) { o.lift += share * h * v; }
        if (i == 3) { o.lift += (1.0 - share) * h * v * (0.45 + 0.55 * o.lift / max(share, 1e-3)); }
    }
    return o;
}

// ---------------------------------------------------------------- water and stone

// Basins where salt was left, branching along their old shores. x: the floor, y: its margin.
fn salt_lakes(d: vec3f, s: vec3f, first: f32, th0: f32, spread: f32) -> vec2f {
    // They gather in the same few basins.
    let th = th0 + spread * smoothstep(0.22, -0.12, noise_at(d, 3.7, s.yxz, 5.0));
    var o = vec2f(0.0);
    var f = first;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.4 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 0.62, d.z) * f + s.zxy + f32(i) * 5.7;
        let n = fbm_f(q + warp3(q * 0.8) * 0.42 + warp3(q * 4.0) * 0.05, octaves_for(f, max_freq(), 2.1, 9.0), 2.1, 0.5);
        o = max(o, vec2f(smoothstep(th, th + 0.018, n), smoothstep(th - 0.10, th, n)) * v);
        f *= 3.6;
    }
    return o;
}

// Dry rivers: braided beds that gather. x: the bed, y: the ground its floods reach.
fn dry_rivers(d: vec3f, s: vec3f) -> vec2f {
    let c = channels(d, s) * smoothstep(-0.10, 0.22, noise_at(d, 21.0, s.xzy, 5.0));
    let v = seen(1.0 / 300.0);
    let q = d * 17.0 + s.yzx;
    let n = abs(fbm_f(q + warp3(q * 0.9) * 0.35 + warp3(q * 5.0) * 0.06, octaves_for(17.0, max_freq(), 2.1, 8.0), 2.1, 0.47));
    let w = 0.0085 * smoothstep(-0.30, 0.7, snoise(q * 0.4 + 7.0));
    // Several arms side by side.
    let arms = smoothstep(-0.12, 0.12, noise_at(d, 900.0, s.zyx, 6.0));
    return max(c, vec2f((1.0 - smoothstep(w * 0.6, w, n)) * mix(0.6, arms, seen(1.0 / 900.0)), 1.0 - smoothstep(w, w * 7.0, n)) * v);
}

// Lone rocks standing out of the plain. 0..1 of their height.
fn lone_rocks(d: vec3f, s: vec3f, share: f32) -> f32 {
    var h = 0.0;
    var f = 330.0;
    var high = 1.0;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.10 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.xzy + f32(i) * 4.3;
        let c = discs(q + warp3(q * 2.3) * 0.05, share, 0.10, 0.30);
        if (c.x < 1.4) {
            // Rounded shoulders, gullies down the sides.
            let x = c.x * (0.92 + 0.13 * c.y) + 0.16 * noise_at(d, f * 7.0, s, 5.0);
            h = max(h, high * (0.55 + 0.45 * c.y) * smoothstep(1.0, 0.62, x) * v);
        }
        f *= 3.0;
        high *= 0.55;
    }
    return h;
}

// Fires of several years: ragged tongues down the wind. x: burnt, y: how long ago.
fn burns(d: vec3f, s: vec3f) -> vec2f {
    var o = vec2f(0.0);
    var f = 13.0;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.3 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 2.1, d.z) * f + s.yxz + f32(i) * 6.7;
        let c = cells_id(q + warp3(q * 0.9) * 0.3 + 0.22 * noise_at(d, f * 9.0, s, 9.0));
        let one = step(c.y, 0.17) * smoothstep(0.03, 0.06, c.x) * v;
        if (one > o.x) { o = vec2f(one, c.z); }
        f *= 3.7;
    }
    return o;
}

// The dampness their provinces were first drawn with (generate.wgsl): what was green stays so.
fn old_damp(d: vec3f, tc: f32) -> f32 {
    let s = g.v[5].xyz;
    let mf = max_freq();
    let patches = fbm_f(d * 11.0 + s, octaves_for(11.0, mf, 2.1, 6.0), 2.1, 0.55);
    let mottle = fbm_f(d * 45.0 + s.zxy, octaves_for(45.0, mf, 2.2, 5.0), 2.2, 0.55);
    let boiling = g.v[25].x;
    let temp = (tc + 8.0) / 35.0 + g.v[4].w;
    return clamp(fbm(d * g.v[3].z + s.zxy, 5, 2.0, 0.5) * 1.6 + 0.5 + patches * 0.5 + mottle * 0.25, 0.0, 1.0) * (1.0 - smoothstep(boiling - 0.7, boiling, temp));
}

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let beach = g.v[8].rgb;
    let dry = g.v[9].rgb;
    let wet = g.v[10].rgb;
    let high = g.v[11].rgb;
    let rock = g.v[12].rgb;
    let desert = g.v[30].rgb;
    let n_big = p.n.x;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    // Altitude over the common ground: a world without a sea stands half a unit higher.
    let alt = p.e - (1.0 - smoothstep(-0.45, -0.35, g.v[3].x)) * 0.5;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.16 * n_fine + 0.10 * stand2;
    // Sand and gravel cover all but the steepest slopes: the relief shows through, not its rock.
    // (Slopes here are those of the look from orbit, some ten times the real ones.)
    let rocky = smoothstep(0.15, 0.42, p.slope + 0.06 * n_mid);
    let flat_g = 1.0 - smoothstep(0.10, 0.26, p.slope);
    let province = noise_at(d, 3.1, s.zxy, 7.0);
    let damp = old_damp(d, p.tc);
    let bed = dry_rivers(d, s);
    let dry_bed = max(bed.x, stream * 0.8);
    let near_bed = max(bed.y, stream);
    o.open = 0.0;
    o.falls = 0.0;
    o.trees = 0.0;
    o.forest = 0.0;
    switch (b) {
        case SANDSEA: {
            // Sand almost everywhere, a country of dunes to each wind; dark massifs come through
            // it, stony plains and pale clay between them.
            let e = erg_at(d, s, 3.6);
            let massif = smoothstep(0.17, 0.25, 0.55 * noise_at(d, 2.4, s.yzx, 12.0) + 0.25 * noise_at(d, 12.0, s, 9.0) + 0.9 * alt + 0.05 * stand);
            let hard = max(rocky, massif * 0.9);
            let ground = smoothstep(-0.36, -0.28, province + 0.35 * noise_at(d, 14.0, s, 9.0));
            let sea = (1.0 - hard) * ground * (1.0 - smoothstep(0.26, 0.55, p.slope));
            var r = sand_at(d, e, s, 3200.0, 0.80);
            // Between two winds the sand lies in a sheet.
            let calm = smoothstep(0.0, 0.13, e.edge + 0.04 * stand);
            r.lift *= calm;
            r.tone = mix(0.40, r.tone, calm);
            // Out on the plains, only the tallest: crescents on their own.
            let alone = (1.0 - hard) * smoothstep(0.50, 0.74, r.lift);
            let heap = max(sea, alone);
            own_step = r.lift * heap;
            own_lean = r.lean * heap * calm * 0.62;
            own_bury = sea * 0.85;
            // Cream near the old lakes, orange and red where the sand has travelled far.
            let far = clamp(0.42 + 0.25 * (e.tint - 0.5) * calm + 1.1 * noise_at(d, 3.4, s.xzy, 9.0), 0.0, 1.0);
            var grit = mix(mix(beach, vec3f(0.66, 0.50, 0.30), 0.35), desert, smoothstep(0.05, 0.55, far));
            grit = mix(grit, sat(mix(desert, high, 0.45), 1.2), smoothstep(0.62, 1.0, far) * 0.8);
            // Drawn out by the wind, country after country.
            let along = (d - e.a * dot(d, e.a) * 0.86) * 60.0 + s.yxz;
            let streak = fbm_f(along + warp3(along * 0.3) * 0.5, octaves_for(60.0, max_freq(), 2.1, 7.0), 2.1, 0.58);
            grit = mix(grit, mix(beach, vec3f(0.70, 0.55, 0.36), 0.4), smoothstep(0.08, 0.42, streak) * 0.55);
            grit = mix(grit, sat(mix(desert, rock, 0.35), 1.15), smoothstep(0.05, 0.42, -streak) * 0.45);
            grit *= 0.42 + 1.42 * r.tone;
            // The palest sands keep some body.
            grit *= 1.0 / (1.0 + max(luma(grit) - 0.36, 0.0) * 1.3);
            // Lanes the wind keeps clear of sand.
            let lane = smoothstep(0.045, 0.0, r.lift + 0.02 * n_fine) * seen(1.0 / 3200.0) * smoothstep(-0.05, 0.2, stand);
            let gravel = mix(mix(rock, beach, 0.42), vec3f(0.36, 0.31, 0.25), 0.35) * (1.0 + 0.25 * stand2);
            grit = mix(grit, gravel, lane * 0.75);
            // Stony plains, black with varnish, seamed by dry valleys.
            var stony = mix(mix(dry, rock, 0.45), rock * 0.62, smoothstep(-0.15, 0.3, stand + 0.4 * stand2));
            stony = mix(stony, high * 0.9, smoothstep(0.05, 0.35, n_mid) * 0.5);
            stony = mix(stony, rock * (0.55 + 0.35 * n_fine), hard * 0.75);
            stony = mix(stony, beach * 0.85, dry_bed * (1.0 - 0.6 * hard) * smoothstep(0.35, 0.05, sea));
            // Sand blown against and between the rocks.
            let drift = smoothstep(0.02, 0.3, n_mid + 0.5 * stand2 - 0.35 * hard);
            stony = mix(stony, grit, drift * 0.55);
            let pan = salt_lakes(d, s, 26.0, 0.30, 0.30);
            let clay = mix(vec3f(0.60, 0.53, 0.42), vec3f(0.74, 0.70, 0.62), smoothstep(-0.1, 0.3, stand2));
            stony = mix(stony, clay, pan.x * flat_g * (1.0 - hard));
            o.soil = mix(stony, grit, heap) * grain;
            // A little grass and a few trees, where a flood passes once in ten years.
            let green = near_bed * smoothstep(0.35, 0.05, sea) * (1.0 - 0.7 * rocky) * (1.0 - pan.x);
            o.herb = mix(vec3f(0.30, 0.255, 0.115), vec3f(0.19, 0.185, 0.075), near_bed) * grain;
            o.sward = green * 0.42 * smoothstep(-0.2, 0.25, stand2 + 0.2);
            o.grass = o.sward;
            o.trees = green * 0.30 * smoothstep(0.0, 0.3, stand2 + 0.3 * n_fine);
            o.forest = o.trees * 0.5;
            o.wood = vec3f(0.105, 0.110, 0.045) * grain;
            o.bare = rocky * 0.85;
            own_damp = green * 0.5 + 0.05 * (1.0 - hard);
        }
        case OASES: {
            // Springs in the sand: blue eyes ringed with reeds, palms and gardens, strung along
            // valleys that the water follows under the ground.
            let belt = smoothstep(-0.30, 0.18, noise_at(d, 6.5, s, 6.0) + 0.9 * (damp - 0.5));
            let c = round_pools(d, s, 30.0, 0.10 + 0.42 * belt);
            let can = 1.0 - smoothstep(0.26, 0.55, p.slope);
            let x = c.x + 0.20 * stand + 0.12 * stand2;
            o.pond = (1.0 - smoothstep(0.60, 0.63, c.x + 0.16 * stand + 0.08 * stand2)) * can;
            let palms = (1.0 - smoothstep(1.15, 1.45, x)) * smoothstep(0.62, 0.78, x + 0.10 * stand2) * can;
            let fields = (1.0 - smoothstep(1.5, 2.2, x)) * can;
            // Water that comes from the rivers and the lakes, and the valleys over an aquifer.
            let banks = smoothstep(0.30, 0.75, p.m);
            let vale = max(near_bed * smoothstep(0.30, 0.55, damp), banks);
            let steppe = smoothstep(0.62, 0.80, damp + 0.16 * stand + 0.10 * n_mid) * (1.0 - 0.8 * rocky);
            let e = erg_at(d, s, 4.6);
            let ground = smoothstep(-0.12, 0.02, province + 0.35 * noise_at(d, 14.0, s, 9.0) - 0.25 * (damp - 0.5)) * smoothstep(0.0, 0.05, e.edge + 0.02 * stand2);
            let sea = ground * (1.0 - rocky) * (1.0 - smoothstep(0.26, 0.55, p.slope)) * (1.0 - steppe * 0.9) * (1.0 - max(fields, vale)) * smoothstep(0.0006, 0.003, p.e);
            let r = sand_at(d, e, s, 5200.0, 0.72);
            own_step = r.lift * sea;
            own_lean = r.lean * sea * 0.55;
            own_bury = sea * 0.85;
            var grit = mix(mix(beach, vec3f(0.64, 0.48, 0.29), 0.4), desert, smoothstep(-0.25, 0.35, n_big + 0.3 * n_mid)) * (0.50 + 1.20 * r.tone);
            var stony = mix(mix(dry, beach, 0.35), mix(rock, dry, 0.35) * 0.85, smoothstep(-0.12, 0.3, stand + 0.35 * stand2));
            stony = mix(stony, high * 0.85, smoothstep(0.05, 0.35, n_mid) * 0.45);
            stony = mix(stony, beach * 0.92, dry_bed * 0.85);
            // White crusts around the springs and in the hollows.
            let crust = max((1.0 - smoothstep(0.0, 0.22, abs(x - 2.1))) * can * smoothstep(-0.1, 0.25, stand2), salt_lakes(d, s, 45.0, 0.34, 0.20).x * flat_g * (1.0 - steppe));
            stony = mix(stony, vec3f(0.74, 0.69, 0.60), crust * 0.65);
            o.soil = mix(stony, grit, sea) * grain;
            // Grass and gardens in small fields, scrub further out.
            let plot = cells_id(d * 9000.0 + s);
            var tilled = mix(mix(vec3f(0.080, 0.112, 0.036), vec3f(0.185, 0.170, 0.075), plot.y), vec3f(0.27, 0.195, 0.105), step(0.66, plot.z));
            tilled = mix(vec3f(0.150, 0.148, 0.064), tilled, seen(1.0 / 9000.0));
            let scrub = mix(mix(dry, vec3f(0.27, 0.245, 0.105), 0.65), mix(wet, vec3f(0.150, 0.152, 0.066), 0.82), smoothstep(-0.15, 0.3, stand + 0.4 * n_mid));
            let lush = max(fields, vale * 0.85);
            o.herb = mix(scrub, tilled, lush) * grain;
            o.sward = max(lush * 0.92, steppe * mix(0.62, 0.86, smoothstep(-0.2, 0.3, stand2)));
            o.sward *= 1.0 - 0.8 * rocky;
            o.grass = o.sward;
            let grove = smoothstep(-0.12, 0.18, stand2 + 0.4 * fray);
            o.trees = max(palms * mix(0.72, 1.0, grove), max(vale * grove * 0.75, steppe * smoothstep(0.16, 0.36, stand2 + 0.3 * n_fine) * 0.55));
            o.trees *= (1.0 - o.pond) * (1.0 - 0.8 * rocky);
            o.forest = o.trees * 0.94;
            // Palms where the water is close, acacias on the steppe.
            o.wood = mix(vec3f(0.112, 0.125, 0.042), mix(vec3f(0.034, 0.080, 0.022), vec3f(0.072, 0.120, 0.034), smoothstep(-0.2, 0.3, stand2)), max(palms, vale)) * grain;
            o.bare = rocky * 0.85;
            own_damp = max(max(palms, lush), max(steppe * 0.45, 0.04));
            // Shelves of green around a deep blue eye.
            let deep = smoothstep(0.56, 0.22, c.x);
            own_pool = vec4f(1.0, mix(mix(vec3f(0.060, 0.235, 0.200), vec3f(0.050, 0.150, 0.110), c.y), vec3f(0.006, 0.062, 0.110), deep));
        }
        case OUTBACK: {
            // Red plains. Long low dunes side by side, clumps of spinifex, dark mulga in bands,
            // scars of the fires, white salt lakes, creeks lined with gums, and lone rocks.
            var e = erg_at(d, s, 3.0);
            // Always the long kind here.
            e.kind = 0.6;
            let shrub = smoothstep(0.44, 0.56, damp + 0.10 * stand + 0.08 * n_mid);
            let gibber = smoothstep(0.08, 0.17, noise_at(d, 7.5, s.yzx, 9.0) + 0.05 * stand) * (1.0 - shrub);
            let pan = salt_lakes(d, s, 8.5, 0.30, 0.55) * (1.0 - smoothstep(0.25, 0.60, p.slope));
            let mono = lone_rocks(d, s, 0.13) * (1.0 - pan.x) * (1.0 - smoothstep(0.15, 0.35, p.slope));
            let ridgy = smoothstep(0.78, 0.66, e.tint + 0.35 * noise_at(d, 9.0, s, 9.0)) * smoothstep(0.0, 0.06, e.edge)
                * (1.0 - gibber) * (1.0 - pan.y) * (1.0 - 0.75 * shrub) * (1.0 - rocky) * (1.0 - smoothstep(0.20, 0.45, p.slope)) * (1.0 - near_bed);
            let r = sand_at(d, e, s, 8200.0, 0.85);
            own_step = select(0.25 * clamp(r.lift, 0.0, 1.0) * ridgy, 0.25 + 0.75 * mono, mono > 0.004);
            own_lean = r.lean * ridgy * 0.55;
            own_bury = max(ridgy * 0.8, pan.x);
            // The red of rust, darker or paler from one plain to the next.
            let red = mix(sat(dry, 0.85), vec3f(0.350, 0.128, 0.056), 0.6);
            let brick = mix(sat(wet, 0.9), vec3f(0.225, 0.082, 0.045), 0.6);
            let pale = mix(beach, vec3f(0.48, 0.225, 0.108), 0.8);
            var soil = mix(red, brick, smoothstep(-0.08, 0.16, n_big + 0.3 * stand));
            soil = mix(soil, pale, smoothstep(0.10, 0.42, n_mid - 0.3 * stand2) * 0.55);
            soil = mix(soil, mix(pale, red, 0.35) * (0.42 + 1.50 * r.tone), ridgy * 0.9);
            // Loose orange crests over the firm dark floor between them.
            let crest = mix(0.4, smoothstep(0.12, 0.55, r.lift), seen(1.0 / 8200.0));
            soil = mix(soil, mix(brick, red, 0.35) * 0.92, ridgy * (1.0 - crest) * 0.75);
            soil = mix(soil, mix(pale, vec3f(0.56, 0.265, 0.115), 0.5), ridgy * crest * 0.55);
            // Pebbles polished by the wind.
            soil = mix(soil, vec3f(0.150, 0.062, 0.040) * (1.0 + 0.5 * stand2), gibber * 0.75);
            soil = mix(soil, vec3f(0.57, 0.39, 0.245), dry_bed * 0.8);
            // Salt, pink where algae live in what brine is left, rust around it.
            let brine = smoothstep(0.06, 0.24, noise_at(d, 75.0, s.xzy, 8.0));
            let salt = mix(vec3f(0.69, 0.625, 0.550), vec3f(0.56, 0.31, 0.265), brine * 0.8) * (1.0 + 0.12 * stand2);
            soil = mix(soil, vec3f(0.44, 0.265, 0.160), pan.y * 0.6);
            soil = mix(soil, salt, pan.x);
            soil = mix(soil, mix(vec3f(0.330, 0.105, 0.045), vec3f(0.205, 0.070, 0.038), smoothstep(-0.15, 0.25, n_fine + 0.5 * fray)), step(0.004, mono) * smoothstep(0.0, 0.12, mono));
            o.soil = soil * grain;
            // Plants: grey-green shrubs in the wetter country, golden hummocks elsewhere.
            let clump = noise_at(d, 1900.0, s.zyx, 5.0);
            let tuft = mix(0.42, smoothstep(-0.10, 0.22, clump + 0.35 * stand2), seen(1.0 / 1900.0));
            let clear = (1.0 - pan.x) * (1.0 - 0.75 * rocky) * (1.0 - smoothstep(0.0, 0.1, mono)) * (1.0 - 0.8 * gibber) * (1.0 - 0.7 * dry_bed);
            let fire = burns(d, s);
            o.herb = mix(vec3f(0.300, 0.190, 0.080), vec3f(0.215, 0.172, 0.074), smoothstep(-0.2, 0.3, stand + 0.3 * n_big));
            o.sward = tuft * clear * mix(0.56, 0.52, shrub) * smoothstep(-0.45, 0.1, stand + 0.2);
            // On the dunes it keeps to the hollows.
            o.sward *= 1.0 - 0.9 * ridgy * smoothstep(0.30, 0.62, r.lift);
            // Black at first, then greener than what never burnt.
            let fresh = smoothstep(0.55, 0.25, fire.y);
            o.soil = mix(o.soil, o.soil * mix(0.86, 0.42, fresh), fire.x * clear * 0.9);
            o.sward *= 1.0 - fire.x * fresh * 0.85;
            o.herb = mix(o.herb, vec3f(0.185, 0.195, 0.066), fire.x * (1.0 - fresh) * 0.6) * grain;
            o.grass = o.sward;
            // Mulga grows in stripes across the slope, where each keeps the rain of the last.
            let bands = 0.5 + 0.5 * sin(noise_at(d, 260.0, s.yxz, 5.0) * 260.0 + 9.0 * stand2 + 5.0 * fray);
            let mulga = shrub * clear * mix(0.52, mix(smoothstep(-0.10, 0.22, stand2 + 0.7 * fray), smoothstep(0.10, 0.95, bands + 1.2 * stand2 + 1.6 * fray), 0.7 * smoothstep(-0.02, 0.20, noise_at(d, 40.0, s.zxy, 6.0))), seen(1.0 / 9000.0)) * smoothstep(-0.35, 0.05, stand + 0.3 * stand2);
            let gums = near_bed * smoothstep(-0.18, 0.12, stand2 + 0.3 * fray) * (1.0 - 0.8 * dry_bed) * (1.0 - pan.x) * (1.0 - 0.7 * rocky);
            o.trees = max(mulga * 0.80, gums * 0.85) * (1.0 - fire.x * fresh * 0.6);
            o.forest = o.trees;
            o.wood = mix(vec3f(0.098, 0.090, 0.046), vec3f(0.108, 0.128, 0.058), gums) * grain;
            o.bare = rocky * 0.8;
            own_damp = max(gums, max(shrub * 0.5, 0.25)) * (1.0 - pan.x) * (1.0 - smoothstep(0.0, 0.1, mono));
        }
        default: {}
    }
    return o;
}

// Their few seas and lakes. As ocean_sea.
fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let near = exp(-depth / 0.004);
    let shelf = exp(-depth / 0.03);
    let fine = noise_at(d, 1900.0, s.zyx, 9.0) * seen(1.0 / 1900.0);
    var col = mix(col0, sat(col0, 0.8) * 0.68, exp(-depth / 0.05));
    var make = vec4f(0.0);
    if (b == OASES) {
        // Green shallows over pale sand, streaked by the wind; reeds along the shores.
        let bar = smoothstep(-0.3, 0.3, noise_at(d, 260.0, s, 9.0));
        col = mix(col, mix(vec3f(0.045, 0.210, 0.190), vec3f(0.150, 0.330, 0.250), bar), shelf * 0.72);
        let reed = smoothstep(0.0011, 0.0006, depth + 0.0009 * noise_at(d, 170.0, s.yzx, 8.0));
        col = mix(col, vec3f(0.075, 0.110, 0.034), reed * 0.8);
        make.x = reed;
    } else {
        // What is left of them turns to brine.
        let algae = smoothstep(-0.2, 0.25, noise_at(d, 60.0, s.yzx, 9.0) + 0.2 * fine);
        col = mix(col, mix(vec3f(0.30, 0.22, 0.14), vec3f(0.40, 0.17, 0.13), algae), max(near, 0.45 + 0.35 * shelf));
    }
    gr_make = make;
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
