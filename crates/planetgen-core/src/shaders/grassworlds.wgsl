// The grasslands of one landscape each (Preset::biota 47 to 58): steppe, prairie, veld, semi-arid
// lands, aspen woods, sandstone arches, copper hills, chalk downs, monsoon plains, silver grass,
// sinkholes, the great continent. Appended to landforms.wgsl.
//
// Unlike the deserts they have winters and a real rain: who lives where follows the water balance
// and the warmth of the climate (Place::m, tc), as it did before they had a landscape of their own.

const STEPPE: i32 = 47;
const PRAIRIE: i32 = 48;
const VELD: i32 = 49;
const SAHEL: i32 = 50;
const ASPENS: i32 = 51;
const SANDROCK: i32 = 52;
const COPPER: i32 = 53;
const CHALK: i32 = 54;
const MONSOON: i32 = 55;
const SILVERY: i32 = 56;
const SINKS: i32 = 57;
const HEARTLAND: i32 = 58;

// Where the roof of a cave fell in: round shafts of every size, in families. x: distance to the
// centre over the radius (9: none near), y: a number, z: depth, 1 for the largest.
fn sinks(d: vec3f, s: vec3f) -> vec3f {
    var o = vec3f(9.0, 0.5, 0.0);
    var f = 2600.0;
    var deep = 1.0;
    let family = smoothstep(-0.12, 0.16, noise_at(d, 20.0, s.yzx, 6.0));
    for (var i = 0; i < 4; i++) {
        if (seen(0.25 / f) < 0.5) { break; }
        let q = d * f + s.zxy + f32(i) * 6.1;
        let c = discs(q + warp3(q * 2.2) * 0.06, 0.16 + 0.64 * family, 0.10, 0.34);
        let x = c.x + 0.08 * noise_at(d, f * 9.0, s, 4.0);
        if (x < o.x) { o = vec3f(x, c.y, deep * (0.6 + 0.4 * c.z)); }
        f *= 2.9;
        deep *= 0.52;
    }
    return o;
}

// Where the rock of the sandstone country stands bare in walls.
fn fin_land(d: vec3f, s: vec3f) -> f32 { return smoothstep(-0.02, 0.10, noise_at(d, 15.0, s.zxy, 6.0)); }

// Height above the ground the fields give, 0..1 (the ground view knows the metres).
fn rise(b: i32, d: vec3f, e: f32, s: vec3f) -> f32 {
    let shore = smoothstep(0.0008, 0.006, e);
    switch (b) {
        case STEPPE: {
            // Table-flat between the valleys, granite heads worn round in some countries.
            let old = smoothstep(0.10, 0.24, noise_at(d, 14.0, s.zxy, 6.0));
            return max((0.34 + 0.40 * swells(d, s)) * (1.0 - 0.85 * vales(d, s, 1300.0)), old * lone_rocks(d, s, 0.16) * 0.95) * shore;
        }
        case PRAIRIE: {
            // Bluffs of loess here and there.
            let n = contour(d, 380.0, s.xzy);
            let bluff = smoothstep(0.05, 0.20, noise_at(d, 11.0, s.xyz, 6.0));
            return (0.55 * swells(d, s) + 0.45 * bluff * smoothstep(0.02, 0.10, n) * (1.0 - 0.6 * vales(d, s, 2600.0))) * shore;
        }
        case VELD: {
            let n = contour(d, 7.0, s.yzx);
            let m = contour(d, 520.0, s.zxy) + 0.30 * smoothstep(-0.3, 0.3, n);
            let steps = scarp(n, 0.06, 7.0) * 0.36 + scarp(m, 0.20, 520.0) * 0.40;
            return max(steps + 0.12 * swells(d, s), 0.10 * swells(d, s) + 0.62 * kopjes(d, s)) * shore;
        }
        case SAHEL: {
            // Tables of ironstone over worn plains; clay cut up at their foot.
            let m = contour(d, 300.0, s.zxy) + 0.25 * noise_at(d, 6.0, s.xzy, 5.0);
            let head = scarp(m, 0.12, 300.0);
            let foot = smoothstep(-0.10, 0.04, m) * (1.0 - smoothstep(0.10, 0.12, m));
            return max(head * 0.72, 0.16 * swells(d, s) + 0.14 * foot * (1.0 - vales(d, s, 5200.0))) * shore;
        }
        case ASPENS: {
            let n = noise_at(d, 1250.0, s.zxy, 5.0) + 0.16 * abs(noise_at(d, 3900.0, s.xzy, 3.0));
            let up = smoothstep(-0.30, 0.55, n) * seen(1.0 / 1500.0);
            return max(up, 0.55 * lone_rocks(d, s, 0.10)) * shore;
        }
        case SANDROCK: {
            let m = contour(d, 430.0, s.zxy);
            let land = fin_land(d, s);
            let steps = scarp(m, 0.12, 430.0) * 0.20;
            return max(steps + 0.07 * swells(d, s) + 0.32 * land * fins(d, s, 21000.0), towers(d, s, 2300.0, 0.10 + 0.34 * land, 0.0) * 0.95) * shore;
        }
        case COPPER: {
            // Rounded hills, the hard veins standing out of them.
            let n = noise_at(d, 1400.0, s.zxy, 5.0);
            let up = smoothstep(-0.32, 0.52, n) * seen(1.0 / 1500.0);
            let vein = 1.0 - smoothstep(0.004, 0.030, abs(noise_at(d, 150.0, s.zyx, 7.0)));
            return (0.72 * up + 0.28 * vein * seen(1.0 / 9000.0)) * shore;
        }
        case CHALK: {
            // Downs with dry valleys, white faces where they were undercut.
            let m = contour(d, 260.0, s.zxy);
            return (0.52 * swells(d, s) * (1.0 - 0.75 * vales(d, s, 1700.0)) + 0.48 * scarp(m, 0.13, 260.0)) * shore;
        }
        case MONSOON: {
            // Sugar loaves on plains that flood.
            return max(0.12 * swells(d, s), towers(d, s, 900.0, 0.16, 1.0)) * shore;
        }
        case SILVERY: {
            // Long backs of slate, all one way.
            let ridge = fins(d, s, 5200.0) * smoothstep(0.0, 0.16, noise_at(d, 12.0, s.xyz, 6.0));
            return (0.42 * swells(d, s) + 0.50 * ridge) * shore;
        }
        case SINKS: {
            let c = sinks(d, s);
            return max(0.62 + 0.22 * swells(d, s) - 0.58 * c.z * (1.0 - smoothstep(0.74, 1.0, c.x)), 0.0) * shore;
        }
        case HEARTLAND: {
            let n = contour(d, 6.0, s.yzx);
            let m = contour(d, 340.0, s.zxy);
            let steps = scarp(n, 0.10, 6.0) * 0.20 + scarp(m, 0.13, 340.0) * 0.22 + scarp(m, 0.25, 340.0) * 0.20;
            return max(steps + 0.12 * swells(d, s), towers(d, s, 1900.0, 0.06, 0.0) * 0.55) * shore;
        }
        default: { return 0.0; }
    }
}

// ---------------------------------------------------------------- the ground

// The wash that drains a dry country: a wide sandy bed that gathers threads.
fn torrent(d: vec3f, s: vec3f) -> f32 { return dry_rivers(d, s.yzx).x; }

// The two plains of each kind in the catalogue: what a planet's own palette departs from, by its
// seed or by hand, tints its ground and its plants.
fn usual_plains(b: i32) -> mat2x3f {
    switch (b) {
        case STEPPE: { return mat2x3f(vec3f(0.3916, 0.3515, 0.1620), vec3f(0.1946, 0.1946, 0.0685)); }
        case PRAIRIE: { return mat2x3f(vec3f(0.5776, 0.4342, 0.0976), vec3f(0.2542, 0.3231, 0.0423)); }
        case VELD: { return mat2x3f(vec3f(0.4793, 0.3515, 0.0802), vec3f(0.1441, 0.2542, 0.0343)); }
        case SAHEL: { return mat2x3f(vec3f(0.5776, 0.3916, 0.1878), vec3f(0.2542, 0.2542, 0.0802)); }
        case ASPENS: { return mat2x3f(vec3f(0.7454, 0.5271, 0.0802), vec3f(0.5776, 0.4342, 0.0513)); }
        case SANDROCK: { return mat2x3f(vec3f(0.5776, 0.1946, 0.0802), vec3f(0.3231, 0.2542, 0.0685)); }
        case COPPER: { return mat2x3f(vec3f(0.1022, 0.4342, 0.3515), vec3f(0.0232, 0.2542, 0.1946)); }
        case CHALK: { return mat2x3f(vec3f(0.7454, 0.6867, 0.5271), vec3f(0.4793, 0.4793, 0.2789)); }
        case MONSOON: { return mat2x3f(vec3f(0.2542, 0.3515, 0.0685), vec3f(0.0423, 0.1946, 0.0232)); }
        case SINKS: { return mat2x3f(vec3f(0.4342, 0.3515, 0.1170), vec3f(0.1441, 0.2542, 0.0423)); }
        case HEARTLAND: { return mat2x3f(vec3f(0.4793, 0.3231, 0.1170), vec3f(0.1441, 0.2542, 0.0423)); }
        case SILVERY: { return mat2x3f(vec3f(0.5271, 0.5520, 0.5029), vec3f(0.2542, 0.3231, 0.2542)); }
        default: { return mat2x3f(g.v[9].rgb, g.v[10].rgb); }
    }
}

// The colours one clone of aspens turns to in autumn, `k` its number.
fn clone_tone(k: f32) -> vec3f {
    var c = mix(vec3f(0.430, 0.265, 0.030), vec3f(0.460, 0.345, 0.075), smoothstep(0.05, 0.40, k));
    c = mix(c, vec3f(0.170, 0.205, 0.045), smoothstep(0.44, 0.48, k));
    c = mix(c, vec3f(0.420, 0.170, 0.026), smoothstep(0.66, 0.70, k));
    return mix(c, vec3f(0.330, 0.070, 0.026), smoothstep(0.90, 0.93, k));
}

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let n_big = p.n.x;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    let texel = 2.0 / g.v[0].w;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.16 * n_fine + 0.10 * stand2;
    // (Slopes here are those of the look from orbit, some ten times the real ones.)
    let rocky = smoothstep(0.14, 0.42, p.slope + 0.06 * n_mid);
    let flat_g = 1.0 - smoothstep(0.10, 0.26, p.slope);

    // What stands on the ground, and the light on its flanks.
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    let gap = texel * 1.2;
    // (In a loop whose length the driver cannot know: one copy of the code to compile, not three.)
    var z3 = vec3f(0.0);
    let last = 3 + i32(min(g.v[0].w, 0.0));
    for (var i = 0; i < last; i++) {
        z3[i] = rise(b, normalize(d + (t1 * f32(i & 1) + t2 * f32(i >> 1u)) * gap), p.e, s);
    }
    let z = z3.x;
    own_step = z;
    let lean = vec2f(z3.y - z, z3.z - z) * (150.0 * 9.0 / (gap * WIDE));
    let steep = length(lean);
    own_lean = (t1 * lean.x + t2 * lean.y) * min(1.0, 0.55 / max(steep, 1e-3));
    let wall = smoothstep(2.6, 6.5, steep) * seen(1.0 / 5000.0);

    let level = smoothstep(1.7, 0.9, steep);

    // The water plants find, from bare ground (0) to closed woods (1), and the cold.
    let water = clamp(p.m, 0.0, 1.5) + 0.13 * stand + 0.10 * n_mid + 0.08 * stand2 + 0.05 * n_fine;
    let cool = smoothstep(13.0, 4.0, p.tc + 3.0 * n_mid);
    let cold = smoothstep(2.0, -5.0, p.tc + 4.0 * n_mid);
    let warm = smoothstep(17.0, 25.0, p.tc + 2.0 * n_mid);
    let clear = (1.0 - wall) * (1.0 - 0.85 * rocky);
    let rag = 0.16 * stand2 + 0.10 * n_fine + 0.12 * fray;
    // Wind lying on the grass, in long streaks.
    let q_wind = vec3f(d.x, d.y * 3.2, d.z) * 1500.0 + s.yzx;
    let streak = snoise(q_wind + warp3(q_wind * 0.22) * 0.8) * seen(1.0 / 1500.0);

    // Patches a stone's throw wide: thicker here, eaten short there.
    let patch_ = noise_at(d, 9000.0, s.zyx + 2.0, 7.0) * seen(1.0 / 9000.0) + 0.55 * noise_at(d, 52000.0, s.xzy + 5.0, 5.0) * seen(1.0 / 52000.0);
    let worn = smoothstep(0.02, 0.34, patch_ + 0.3 * fray);

    o.open = 0.0;
    o.falls = 0.0;
    o.trees = 0.0;
    o.forest = 0.0;
    o.pond = 0.0;
    o.bare = rocky * 0.15;
    own_wall = max(rocky * 0.5, wall * 0.9);
    switch (b) {
        case STEPPE: {
            // Silver feather grass over chestnut earth, sagebrush where it is drier, green meadows
            // with their round groves where it is wetter, salt lakes ringed with red.
            let vale = vales(d, s, 1300.0) * flat_g;
            let wet = water + 0.22 * vale;
            let grove_land = smoothstep(0.62, 0.86, wet);
            let meadow = smoothstep(0.42, 0.62, wet + 0.5 * rag);
            let feather = smoothstep(0.15, 0.32, wet + 0.6 * rag) * (1.0 - meadow);
            let hue = 0.5 + 0.8 * noise_at(d, 6.0, s.xzy, 8.0) + 0.25 * stand;
            var soil = ramp(hue, vec3f(0.330, 0.255, 0.165), vec3f(0.400, 0.300, 0.175), vec3f(0.295, 0.205, 0.120), vec3f(0.360, 0.300, 0.215));
            soil = mix(soil, vec3f(0.105, 0.078, 0.054), meadow * 0.85);
            soil = mix(soil, vec3f(0.225, 0.205, 0.180), max(wall, rocky * 0.8));
            // Old shores.
            let lake = basins(d, s, 85.0, 0.27, 0.26) * flat_g * level * smoothstep(0.75, 0.45, wet) * smoothstep(0.0012, 0.004, p.e);
            soil = mix(soil, vec3f(0.330, 0.085, 0.050), lake.z * smoothstep(-0.20, 0.12, stand2) * 0.75);
            soil = mix(soil, vec3f(0.680, 0.650, 0.600), lake.y * 0.92);
            o.soil = soil * grain;
            o.pond = lake.x;
            let rosy = smoothstep(-0.05, 0.12, noise_at(d, 31.0, s.zyx, 4.0));
            own_pool = vec4f(1.0, mix(vec3f(0.050, 0.110, 0.120), vec3f(0.200, 0.092, 0.092), rosy));
            let silver = mix(vec3f(0.360, 0.310, 0.200), vec3f(0.460, 0.420, 0.310), smoothstep(-0.35, 0.40, streak + stand2));
            let gold = mix(vec3f(0.310, 0.232, 0.112), vec3f(0.385, 0.295, 0.150), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine));
            let sage = mix(vec3f(0.215, 0.205, 0.135), vec3f(0.270, 0.245, 0.170), smoothstep(-0.2, 0.3, stand2));
            let lawn = mix(vec3f(0.135, 0.160, 0.050), vec3f(0.215, 0.205, 0.075), smoothstep(-0.25, 0.30, stand2 - 0.4 * vale));
            var herb = mix(sage, mix(gold, silver, smoothstep(-0.12, 0.10, stand + 0.4 * n_mid + 0.5 * patch_)), feather);
            herb = mix(herb, lawn, meadow);
            // Tulips and poppies by whole hillsides, in the best years.
            let bloom = smoothstep(0.16, 0.25, noise_at(d, 105.0, s.xyz + 9.0, 8.0) + 0.45 * fray + 0.35 * patch_) * smoothstep(0.30, 0.42, wet) * (1.0 - grove_land) * (1.0 - cold);
            herb = mix(herb, mix(vec3f(0.380, 0.095, 0.036), vec3f(0.420, 0.370, 0.250), smoothstep(-0.05, 0.10, noise_at(d, 150.0, s.yxz, 4.0))), bloom * 0.30);
            o.herb = herb * grain;
            o.sward = max(smoothstep(0.02, 0.30, wet + 0.5 * rag) * 0.92, 0.36) * clear * (1.0 - lake.y) * (1.0 - 0.75 * lake.z);
            // Round groves on the plain, woods where it rains more, poplars down the valleys.
            let islands = smoothstep(0.10, 0.20, noise_at(d, 1900.0, s.xyz, 4.0) + 0.5 * stand2) * seen(1.0 / 1900.0);
            // (Never closed: the plain runs between them, however much it rains.)
            let full = smoothstep(0.80, 1.05, wet);
            let clumps_ = smoothstep(0.24 - 0.10 * full, 0.32 - 0.10 * full, noise_at(d, 3300.0, s.zyx, 5.0) + 0.35 * stand2 + 0.25 * fray);
            let woods = grove_land * mix(0.14 + 0.24 * full, max(islands * 0.8, clumps_), seen(1.0 / 1900.0));
            let gallery = max(smoothstep(0.45, 0.80, vale) * smoothstep(0.34, 0.60, wet), stream * 0.8) * smoothstep(-0.15, 0.10, stand2 + 0.1);
            o.trees = max(woods * 0.94, gallery * 0.62) * p.tree_t * clear * (1.0 - lake.z);
            o.wood = mix(mix(vec3f(0.080, 0.110, 0.036), vec3f(0.115, 0.140, 0.044), smoothstep(-0.2, 0.2, stand2)), vec3f(0.040, 0.060, 0.034), cool) * grain;
            own_damp = mix(mix(0.12 + 0.34 * feather, 0.72, meadow), 1.25, bloom * 0.95) * (1.0 - lake.z);
        }
        case PRAIRIE: {
            // Grass as high as a horse, green, gold and rust; ponds by the thousand, flowers by
            // the county, black scars of fires that turn the greenest of all.
            let ponds = potholes(d, s);
            let x = ponds.x + 0.10 * stand2 + 0.06 * n_fine;
            let ok = flat_g * level * smoothstep(0.20, 0.40, water) * smoothstep(0.0015, 0.005, p.e);
            let edge = smoothstep(1.75, 1.05, x) * ok;
            let wet = water + 0.28 * edge;
            let tall = smoothstep(0.30, 0.52, wet + 0.5 * rag);
            let fire = burns(d, s) * vec2f(smoothstep(0.25, 0.45, wet), 1.0);
            let black = fire.x * smoothstep(0.22, 0.12, fire.y);
            let green_up = fire.x * smoothstep(0.50, 0.35, fire.y) * (1.0 - black);
            let hue = 0.5 + 0.9 * noise_at(d, 5.5, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.245, 0.180, 0.110), vec3f(0.330, 0.245, 0.140), vec3f(0.200, 0.140, 0.085), vec3f(0.370, 0.285, 0.170));
            soil = mix(soil, vec3f(0.085, 0.064, 0.044), max(tall * 0.7, edge));
            soil = mix(soil, vec3f(0.420, 0.335, 0.215), wall);
            soil = mix(soil, vec3f(0.215, 0.195, 0.170), rocky * 0.8);
            soil = mix(soil, vec3f(0.030, 0.027, 0.025), black * 0.85);
            o.soil = soil * grain;
            o.pond = (1.0 - smoothstep(0.66, 1.04, x)) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.016, 0.032, 0.042), vec3f(0.034, 0.045, 0.028), smoothstep(0.45, 0.85, x)));
            // Bluestem turns red, Indian grass gold, switchgrass stays green.
            let turn = 0.45 + 1.0 * noise_at(d, 44.0, s.zxy, 9.0) + 0.45 * stand2 + 0.10 * streak;
            let grass = ramp(turn + 0.5 * patch_, vec3f(0.140, 0.165, 0.050), vec3f(0.265, 0.245, 0.090), vec3f(0.370, 0.265, 0.110), vec3f(0.300, 0.155, 0.080));
            let short = mix(vec3f(0.330, 0.270, 0.130), vec3f(0.250, 0.235, 0.110), smoothstep(-0.2, 0.3, stand2));
            var herb = mix(short, grass, tall);
            herb = mix(herb, vec3f(0.120, 0.180, 0.040), max(green_up * 0.75, edge * 0.55));
            let bloom = smoothstep(0.05, 0.15, noise_at(d, 88.0, s.xyz + 9.0, 8.0) + 0.45 * fray + 0.35 * patch_) * tall * (1.0 - edge) * (1.0 - cold) * (1.0 - fire.x);
            let which = noise_at(d, 60.0, s.yxz + 4.0, 6.0) + 0.3 * stand2;
            let petals = mix(mix(vec3f(0.310, 0.145, 0.310), vec3f(0.450, 0.330, 0.070), smoothstep(-0.06, -0.01, which)), vec3f(0.420, 0.390, 0.300), smoothstep(0.14, 0.19, which));
            herb = mix(herb, petals, bloom * 0.30);
            o.herb = herb * grain * (1.0 + 0.10 * streak);
            o.sward = max(smoothstep(0.02, 0.26, wet + 0.4 * rag) * 0.96, 0.48) * clear * (1.0 - black * 0.9);
            // Old oaks apart from one another at the wet end, cottonwoods along the water.
            let park = smoothstep(0.60, 0.84, wet) * smoothstep(-0.12, 0.16, stand2 + 0.6 * n_mid + 0.10);
            let dots = mix(0.35, smoothstep(0.02, 0.24, noise_at(d, 4600.0, s.zyx, 4.0) + 0.3 * stand2), seen(1.0 / 4600.0));
            let closed = smoothstep(0.92, 1.12, wet + rag);
            let gallery = max(stream, edge * smoothstep(0.05, 0.22, stand2 + 0.4 * n_fine) * 0.7);
            o.trees = max(max(park * dots * 0.62, closed * 0.93), gallery * 0.60) * p.tree_t * clear * (1.0 - fire.x * 0.8) * (1.0 - o.pond);
            o.wood = mix(vec3f(0.070, 0.104, 0.030), vec3f(0.120, 0.150, 0.042), smoothstep(-0.2, 0.2, stand2)) * grain;
            own_damp = mix(mix(0.22, 0.74, tall), 1.25, bloom) * (1.0 - black);
        }
        case VELD: {
            // Tawny plateaus stepped by dolerite, thorn bush in the warm lowlands, kopjes, round
            // pans, and red earth wherever the grass wears thin.
            let k = kopjes(d, s);
            let heap = smoothstep(0.12, 0.30, k) * step(z * 0.98, 0.10 + 0.62 * k + 0.03);
            let hot = smoothstep(0.05, 0.015, p.e + 0.02 * n_big) * warm;
            let bush = smoothstep(0.34, 0.58, water + 0.14 * hot + 0.5 * rag);
            let turf = smoothstep(0.10, 0.34, water + 0.6 * rag);
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.310, 0.165, 0.095), vec3f(0.370, 0.225, 0.130), vec3f(0.265, 0.125, 0.072), vec3f(0.400, 0.285, 0.180));
            let stone = mix(vec3f(0.265, 0.205, 0.155), vec3f(0.165, 0.125, 0.100), smoothstep(-0.15, 0.25, stand2 + 0.5 * n_fine));
            soil = mix(soil, stone, max(max(wall, rocky * 0.8), heap * 0.75));
            let pan = basins(d, s, 240.0, 0.31, 0.22) * flat_g * level * (1.0 - heap) * smoothstep(0.0015, 0.005, p.e);
            soil = mix(soil, vec3f(0.500, 0.425, 0.325), pan.y * 0.85);
            o.pond = pan.x * smoothstep(0.18, 0.40, water);
            own_pool = vec4f(1.0, vec3f(0.150, 0.125, 0.080));
            o.soil = soil * grain;
            let tawny = mix(vec3f(0.385, 0.285, 0.145), vec3f(0.315, 0.200, 0.112), smoothstep(-0.15, 0.25, stand2 + 0.3 * n_mid + 0.5 * patch_));
            let fresh = mix(vec3f(0.185, 0.190, 0.058), vec3f(0.270, 0.235, 0.085), smoothstep(-0.2, 0.3, stand2));
            var herb = mix(tawny, fresh, smoothstep(0.36, 0.66, water + 0.5 * rag + 0.15 * stream));
            let fire = burns(d, s) * vec2f(turf, 1.0);
            let black = fire.x * smoothstep(0.24, 0.14, fire.y);
            herb = mix(herb, vec3f(0.160, 0.200, 0.050), fire.x * smoothstep(0.48, 0.34, fire.y) * (1.0 - black) * 0.7);
            // Rings where nothing grows, one beside the other over whole plains.
            let ringed = smoothstep(0.02, 0.14, noise_at(d, 26.0, s.zyx, 6.0)) * smoothstep(0.46, 0.32, water) * flat_g;
            let rv = seen(0.17 / 90000.0);
            var bald = 0.0;
            if (rv > 0.0 && ringed > 0.0) {
                let c = discs(d * 90000.0 + s, 0.85, 0.12, 0.24);
                bald = (1.0 - smoothstep(0.85, 1.0, c.x)) * ringed * rv;
            }
            o.herb = herb * grain * (1.0 + 0.08 * streak);
            o.soil = mix(o.soil, vec3f(0.045, 0.036, 0.032), black * 0.75);
            o.sward = max(turf * 0.90, 0.36) * clear * (1.0 - 0.85 * heap) * (1.0 - pan.y) * (1.0 - bald) * (1.0 - 0.9 * black);
            let dots = mix(0.34, smoothstep(-0.02, 0.22, noise_at(d, 5200.0, s.zyx, 4.0) + 0.4 * stand2), seen(1.0 / 5200.0));
            let closed = smoothstep(0.86, 1.08, water + rag);
            // Aloes and figs among the boulders.
            o.trees = max(max(bush * dots * 0.62, closed * 0.90), max(stream * 0.62, heap * 0.30)) * p.tree_t * (1.0 - wall) * (1.0 - 0.6 * rocky) * (1.0 - pan.z * 0.8) * (1.0 - fire.x * 0.6);
            o.wood = mix(vec3f(0.105, 0.120, 0.045), vec3f(0.070, 0.095, 0.034), closed) * grain;
            own_wall = max(own_wall, heap * 0.55);
            own_damp = mix(mix(0.18 + 0.30 * turf, 0.75, bush), 1.30, heap) * (1.0 - black) * (1.0 - bald);
        }
        case SAHEL: {
            // Thin pastures. Where the rain is short, the bush gathers in stripes that catch what
            // runs off the bare crust between; round the shrunken seas lie their old floors.
            let bed_ = dry_rivers(d, s);
            let dry_bed = max(bed_.x, stream * 0.7);
            let near_bed = max(bed_.y, stream);
            let wet = water + 0.30 * near_bed;
            let head = smoothstep(0.30, 0.62, z) * (1.0 - wall);
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.440, 0.310, 0.185), vec3f(0.490, 0.300, 0.150), vec3f(0.400, 0.205, 0.100), vec3f(0.530, 0.400, 0.255));
            // Ironstone: dark, varnished, broken into gravel round the tables.
            let iron = mix(vec3f(0.215, 0.090, 0.055), vec3f(0.300, 0.140, 0.080), smoothstep(-0.2, 0.3, stand2));
            soil = mix(soil, iron, max(max(head * 0.8, wall), rocky * 0.7));
            soil = mix(soil, vec3f(0.560, 0.440, 0.290), dry_bed * 0.85);
            // Floors of the old sea: pale marl, the shores it left one above the other, salt last.
            let floor_ = smoothstep(0.050, 0.018, p.e + 0.018 * n_big + 0.008 * stand) * flat_g * smoothstep(0.62, 0.40, water);
            let lines = p.e * TALL / 34.0 + 0.6 * stand2;
            let line = smoothstep(0.30, 0.02, abs(fract(lines) - 0.5)) * smoothstep(0.9, 0.3, texel * WIDE * 0.1 * sqrt(max(2.0 * p.slope, 0.0)) / 34.0 * 2.0);
            soil = mix(soil, mix(vec3f(0.480, 0.420, 0.320), vec3f(0.585, 0.530, 0.425), line), floor_ * 0.80);
            let salt = basins(d, s, 55.0, 0.24, 0.28) * flat_g * level * smoothstep(0.30, 0.18, z) * smoothstep(0.55, 0.30, water) * smoothstep(0.0, 0.0008, p.e);
            let crust = max(salt.y, floor_ * smoothstep(0.006, 0.0015, p.e + 0.003 * stand2));
            soil = mix(soil, vec3f(0.700, 0.670, 0.610), crust * 0.88);
            o.pond = salt.x * smoothstep(0.10, 0.25, water);
            own_pool = vec4f(1.0, vec3f(0.120, 0.260, 0.235));
            // The stripes.
            let band_land = smoothstep(0.02, 0.16, noise_at(d, 17.0, s.zyx, 7.0) + 0.06 * stand) * smoothstep(0.00, 0.08, water) * smoothstep(0.56, 0.40, water) * flat_g * (1.0 - head) * (1.0 - floor_);
            let q = vec3f(d.x, d.y * 2.6, d.z) * 13000.0 + s.zxy;
            let sv = seen(1.0 / 13000.0);
            let wave = snoise(q + warp3(q * 0.17) * 1.6);
            let stripe = mix(0.42, smoothstep(-0.02, 0.16, wave), sv);
            soil = mix(soil, vec3f(0.520, 0.385, 0.240), band_land * (1.0 - stripe) * 0.55);
            o.soil = soil * grain;
            let pasture = smoothstep(0.16, 0.44, wet + 0.6 * rag);
            let straw = mix(vec3f(0.440, 0.335, 0.165), vec3f(0.360, 0.285, 0.125), smoothstep(-0.2, 0.3, stand2));
            let fresh = mix(vec3f(0.205, 0.205, 0.075), vec3f(0.270, 0.240, 0.100), smoothstep(-0.2, 0.3, stand2));
            o.herb = mix(straw, fresh * 0.85, max(smoothstep(0.42, 0.72, wet + 0.4 * rag), band_land * 0.9)) * grain;
            let open_ = clear * (1.0 - dry_bed) * (1.0 - crust) * (1.0 - 0.75 * floor_) * (1.0 - 0.65 * head);
            o.sward = mix(max(pasture * 0.80, 0.12 + 0.16 * smoothstep(-0.1, 0.3, stand2)), stripe * 0.85, band_land) * open_;
            let dots = mix(0.32, smoothstep(0.02, 0.24, noise_at(d, 5600.0, s.zyx, 4.0) + 0.4 * stand2), seen(1.0 / 5600.0));
            let bush = smoothstep(0.42, 0.70, wet + rag) * dots;
            let closed = smoothstep(0.90, 1.12, water + rag);
            o.trees = max(max(bush * 0.52, closed * 0.86), max(near_bed * smoothstep(-0.1, 0.15, stand2 + 0.1) * 0.55, stripe * band_land * 0.58)) * p.tree_t * open_;
            o.wood = mix(vec3f(0.120, 0.125, 0.052), vec3f(0.075, 0.098, 0.036), closed) * grain;
            own_damp = mix(0.10 + 0.55 * pasture, 0.62 * stripe, band_land);
            own_damp = max(own_damp, near_bed * 0.85) * open_;
            // Cracked mud and salt.
            own_damp = mix(own_damp, 1.30, max(crust, floor_ * smoothstep(0.05, 0.25, stand2) * 0.95));
        }
        case ASPENS: {
            // Woods of a single tree many times over: every clone turns at its own hour, gold
            // beside green beside orange. Meadows between, dark firs on the cold heights.
            let ponds = potholes(d, s + 3.3);
            let x = ponds.x + 0.12 * stand2 + 0.06 * n_fine;
            let ok = flat_g * level * smoothstep(0.34, 0.55, water) * smoothstep(0.0015, 0.005, p.e) * smoothstep(0.3, 0.45, ponds.y);
            let edge = smoothstep(1.7, 1.05, x) * ok;
            let lush = smoothstep(0.16, 0.40, water + 0.5 * rag);
            let wood = smoothstep(0.30, 0.42, water + 0.9 * rag + 0.16 * noise_at(d, 700.0, s.yxz, 7.0));
            // Clones, from the largest known down to those of a hillside.
            var tone = clone_tone(clamp(0.44 + 0.95 * noise_at(d, 36.0, s.zxy, 10.0), 0.0, 1.0));
            var f = 700.0;
            for (var i = 0; i < 3; i++) {
                let v = seen(0.5 / f);
                if (v <= 0.0) { break; }
                let q = d * f + s.yzx + f32(i) * 3.9;
                let c = cells_id(q + warp3(q * 1.1) * 0.28 + warp3(q * 4.3) * 0.07);
                tone = mix(tone, clone_tone(clamp(c.y * 0.94 + 0.10 * n_mid, 0.0, 1.0)), v * step(c.z, 0.62) * 0.85);
                f *= 3.4;
            }
            tone = mix(tone, vec3f(0.115, 0.150, 0.045), warm * 0.42);
            let firs = max(cool * smoothstep(-0.12, 0.16, stand2 + 0.4 * n_mid + 0.35 * (cool - 0.5)), smoothstep(0.24, 0.34, stand + 0.5 * stand2) * 0.8);
            let hue = 0.5 + 0.9 * noise_at(d, 6.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.330, 0.255, 0.155), vec3f(0.265, 0.190, 0.115), vec3f(0.390, 0.310, 0.195), vec3f(0.225, 0.165, 0.105));
            soil = mix(soil, mix(vec3f(0.290, 0.265, 0.235), vec3f(0.180, 0.165, 0.150), smoothstep(-0.2, 0.3, stand2)), max(wall, rocky * 0.8));
            soil = mix(soil, vec3f(0.080, 0.062, 0.044), edge);
            o.soil = soil * grain;
            o.pond = (1.0 - smoothstep(0.64, 1.02, x)) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.014, 0.030, 0.036), vec3f(0.030, 0.038, 0.022), smoothstep(0.4, 0.8, x)));
            var herb = mix(vec3f(0.380, 0.300, 0.125), mix(vec3f(0.200, 0.205, 0.068), vec3f(0.320, 0.270, 0.100), smoothstep(-0.2, 0.3, stand2)), lush);
            let bloom = smoothstep(0.10, 0.20, noise_at(d, 120.0, s.xyz + 9.0, 8.0) + 0.10 * fray) * lush * (1.0 - cold);
            herb = mix(herb, vec3f(0.225, 0.180, 0.330), bloom * 0.36);
            herb = mix(herb, vec3f(0.135, 0.160, 0.050), edge * 0.6);
            // Fallen leaves round the trees.
            herb = mix(herb, tone * 0.85, smoothstep(0.05, 0.6, wood) * 0.55);
            o.herb = herb * grain;
            o.sward = max(smoothstep(0.02, 0.26, water + 0.4 * rag) * 0.92, 0.48) * clear;
            o.trees = max(wood * 0.95, max(stream * 0.7, edge * 0.35 * smoothstep(0.0, 0.2, stand2))) * p.tree_t * clear * (1.0 - o.pond);
            // (Crowns of gold keep their light, more so than leaves that are green.)
            o.wood = mix(tone, vec3f(0.034, 0.056, 0.034), firs * 0.92) * grain;
            // Who stands there: firs, or the clone; flowers in the meadows.
            own_damp = mix(mix(0.30 + 0.30 * lush, 0.84, firs * smoothstep(0.1, 0.5, wood)), 1.25, bloom * (1.0 - wood));
        }
        case SANDROCK: {
            // Red and ochre rock in walls, towers and arches; sand at their feet, juniper and sage,
            // yellow grass where it rains, cottonwoods along the washes.
            let run = texel * WIDE * (0.1 * sqrt(max(2.0 * p.slope, 0.0)) + steep / 9.0);
            let y = p.e * TALL + z * 300.0 + 40.0 * n_mid + 300.0 * n_big;
            let land = fin_land(d, s);
            let bare = max(wall, max(rocky * 0.75, smoothstep(0.10, 0.24, z) * mix(0.55, 0.85, land)));
            let wash = max(torrent(d, s), stream * 0.8) * flat_g;
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.330, 0.125, 0.066), vec3f(0.430, 0.185, 0.088), vec3f(0.480, 0.265, 0.130), vec3f(0.370, 0.150, 0.080));
            let stone = ramp(0.55 * bed(y, 90.0, run, 1.0) + 0.45 * bed(y, 17.0, run, 2.0), vec3f(0.320, 0.105, 0.055), vec3f(0.450, 0.175, 0.080), vec3f(0.550, 0.300, 0.150), vec3f(0.600, 0.440, 0.290));
            // Between the walls whatever holds water is green.
            let slot = land * smoothstep(0.10, 0.03, z) * flat_g;
            let wet = water + 0.16 * slot + 0.24 * wash;
            soil = mix(soil, vec3f(0.540, 0.360, 0.215), wash * 0.75);
            o.soil = mix(soil, stone, bare) * grain;
            let sage = mix(vec3f(0.215, 0.200, 0.120), vec3f(0.290, 0.250, 0.150), smoothstep(-0.2, 0.3, stand2));
            let gold = mix(vec3f(0.385, 0.265, 0.110), vec3f(0.290, 0.235, 0.095), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            let turf = smoothstep(0.24, 0.48, wet + 0.6 * rag);
            o.herb = mix(mix(sage, gold, turf), vec3f(0.170, 0.185, 0.064), smoothstep(0.55, 0.80, wet + 0.4 * rag)) * grain;
            o.sward = max(smoothstep(0.06, 0.40, wet + 0.5 * rag) * 0.80, 0.24) * clear * (1.0 - 0.88 * bare) * (1.0 - 0.8 * wash);
            let dots = mix(0.34, smoothstep(-0.02, 0.22, noise_at(d, 5200.0, s.zyx, 4.0) + 0.4 * stand2), seen(1.0 / 5200.0));
            let closed = smoothstep(0.84, 1.06, wet + rag);
            o.trees = max(max(smoothstep(0.26, 0.52, wet + 0.5 * rag) * dots * 0.55, closed * 0.88), stream * 0.6) * p.tree_t * (1.0 - wall) * (1.0 - 0.75 * bare) * (1.0 - 0.8 * wash);
            o.wood = mix(vec3f(0.082, 0.098, 0.044), vec3f(0.056, 0.080, 0.034), closed) * grain;
            own_wall = max(own_wall, bare * 0.55);
            own_damp = mix(0.12 + 0.70 * clamp(wet, 0.0, 1.0), 1.30, smoothstep(0.35, 0.65, bare)) * (1.0 - 0.6 * wash);
        }
        case COPPER: {
            // Hills full of copper: green where it met the air, blue where it met lime, rust over
            // the lodes. Grass and leaves drink of it and turn blue.
            let ore = noise_at(d, 19.0, s.xzy, 10.0) + 0.10 * stand2 + 0.08 * patch_;
            let vein = (1.0 - smoothstep(0.003, 0.012, abs(noise_at(d, 150.0, s.zyx, 7.0)))) * seen(1.0 / 9000.0);
            let green_ = smoothstep(-0.06, 0.08, ore);
            let blue = smoothstep(0.16, 0.22, ore) * smoothstep(0.42, 0.32, ore);
            let rust = smoothstep(0.035, 0.0, abs(ore + 0.09)) + smoothstep(0.38, 0.46, ore);
            let hue = 0.5 + 0.9 * noise_at(d, 6.0, s.zxy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.330, 0.315, 0.260), vec3f(0.420, 0.390, 0.320), vec3f(0.290, 0.300, 0.260), vec3f(0.380, 0.330, 0.255));
            soil = mix(soil, mix(vec3f(0.135, 0.330, 0.265), vec3f(0.215, 0.430, 0.350), smoothstep(-0.2, 0.3, stand2)), green_ * 0.82);
            soil = mix(soil, mix(vec3f(0.050, 0.165, 0.300), vec3f(0.090, 0.260, 0.370), smoothstep(-0.2, 0.3, stand2)), blue * 0.85);
            soil = mix(soil, vec3f(0.330, 0.160, 0.070), clamp(rust + smoothstep(0.10, 0.34, patch_ + 0.5 * stand2) * 0.6, 0.0, 1.0) * 0.70);
            soil = mix(soil, mix(vec3f(0.125, 0.150, 0.140), soil, 0.45), max(rocky * 0.7, wall));
            soil = mix(soil, vec3f(0.120, 0.420, 0.350), vein * 0.85);
            let ponds = potholes(d, s + 6.1);
            let x = ponds.x + 0.10 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * smoothstep(0.10, 0.28, water) * smoothstep(0.0015, 0.005, p.e);
            let rim = smoothstep(1.55, 1.05, x) * ok;
            soil = mix(soil, vec3f(0.480, 0.560, 0.480), rim * 0.8);
            o.soil = soil * grain;
            o.pond = (1.0 - smoothstep(0.66, 1.04, x)) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.020, 0.200, 0.230), vec3f(0.080, 0.360, 0.330), smoothstep(0.3, 0.85, x)));
            let turf = smoothstep(0.20, 0.46, water + 0.6 * rag);
            let pale = mix(vec3f(0.290, 0.350, 0.270), vec3f(0.225, 0.310, 0.245), smoothstep(-0.2, 0.3, stand2));
            let teal = mix(vec3f(0.095, 0.215, 0.165), vec3f(0.155, 0.275, 0.200), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            o.herb = mix(pale, teal, turf) * grain * (1.0 + 0.08 * streak);
            o.sward = max(smoothstep(0.02, 0.34, water + 0.5 * rag) * 0.86, 0.26) * clear * (1.0 - 0.75 * vein) * (1.0 - 0.8 * rim) * (1.0 - 0.45 * blue);
            let dots = mix(0.35, smoothstep(0.0, 0.24, noise_at(d, 4600.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 4600.0));
            let closed = smoothstep(0.76, 0.98, water + rag);
            o.trees = max(max(smoothstep(0.42, 0.68, water + 0.5 * rag) * dots * 0.55, closed * 0.92), stream * 0.6) * p.tree_t * clear * (1.0 - rim) * (1.0 - 0.6 * vein);
            o.wood = mix(vec3f(0.050, 0.118, 0.088), vec3f(0.034, 0.098, 0.060), closed) * grain;
            own_damp = mix(0.14 + 0.66 * clamp(water, 0.0, 1.0), 1.30, max(vein, blue * 0.9)) * (1.0 - rim);
        }
        case CHALK: {
            // White land: thin turf over chalk, bare pavements, fields of needles, and springs so
            // clear they look deep.
            let vale = vales(d, s, 1700.0) * flat_g;
            let wet = water + 0.20 * vale;
            let slab = smoothstep(0.02, 0.14, noise_at(d, 30.0, s.zyx, 8.0) + 0.25 * stand2) * smoothstep(0.85, 0.55, wet) * flat_g;
            let teeth = smoothstep(0.20, 0.28, noise_at(d, 24.0, s.xyz + 5.0, 8.0) + 0.12 * stand2) * flat_g * (1.0 - vale);
            var soil = mix(vec3f(0.660, 0.630, 0.545), vec3f(0.550, 0.510, 0.420), smoothstep(-0.15, 0.30, stand + 0.4 * n_mid));
            // Red earth caught in the hollows.
            soil = mix(soil, vec3f(0.430, 0.265, 0.165), smoothstep(0.10, 0.30, noise_at(d, 210.0, s.zxy, 8.0) + 0.2 * vale) * 0.45 * (1.0 - slab));
            soil = mix(soil, vec3f(0.620, 0.600, 0.550), max(slab * 0.7, max(teeth, wall)));
            soil = mix(soil, vec3f(0.420, 0.405, 0.365), rocky * 0.6 * (1.0 - wall));
            let eye = potholes(d, s + 9.7);
            let x = eye.x + 0.10 * stand2 + 0.05 * n_fine;
            let ok = flat_g * level * smoothstep(0.16, 0.34, water) * smoothstep(0.0015, 0.005, p.e) * smoothstep(0.35, 0.5, eye.y);
            let rim = smoothstep(1.5, 1.05, x) * ok;
            o.soil = mix(soil, vec3f(0.690, 0.680, 0.620), rim) * grain;
            o.pond = (1.0 - smoothstep(0.66, 1.04, x)) * ok;
            own_pool = vec4f(1.0, mix(vec3f(0.010, 0.090, 0.150), vec3f(0.100, 0.330, 0.330), smoothstep(0.30, 0.85, x)));
            let turf = smoothstep(0.22, 0.50, wet + 0.6 * rag);
            let straw = mix(vec3f(0.480, 0.440, 0.290), vec3f(0.410, 0.390, 0.250), smoothstep(-0.2, 0.3, stand2));
            let lawn = mix(vec3f(0.225, 0.250, 0.115), vec3f(0.310, 0.310, 0.160), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            var herb = mix(straw, lawn, turf);
            let bloom = smoothstep(0.08, 0.18, noise_at(d, 96.0, s.xyz + 9.0, 8.0) + 0.45 * fray + 0.35 * patch_) * turf * (1.0 - cold) * (1.0 - slab);
            herb = mix(herb, mix(vec3f(0.370, 0.190, 0.300), vec3f(0.460, 0.400, 0.120), smoothstep(-0.02, 0.05, noise_at(d, 70.0, s.yxz, 5.0))), bloom * 0.28);
            o.herb = herb * grain;
            o.sward = max(smoothstep(0.04, 0.42, wet + 0.5 * rag) * 0.74, 0.16) * clear * (1.0 - 0.72 * slab) * (1.0 - 0.85 * teeth) * (1.0 - rim);
            let dots = mix(0.34, smoothstep(0.02, 0.24, noise_at(d, 4600.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 4600.0));
            let closed = smoothstep(0.80, 1.02, wet + rag);
            o.trees = max(max(smoothstep(0.46, 0.72, wet + 0.5 * rag) * dots * 0.52, closed * 0.86), max(vale * smoothstep(0.40, 0.65, wet) * 0.5, stream * 0.6)) * p.tree_t * clear * (1.0 - 0.8 * teeth) * (1.0 - 0.6 * slab) * (1.0 - rim);
            o.wood = mix(vec3f(0.115, 0.135, 0.066), vec3f(0.078, 0.108, 0.044), closed) * grain;
            own_damp = mix(mix(0.14 + 0.62 * clamp(wet, 0.0, 1.0), 1.12, bloom), 1.45, max(teeth, 0.0)) * (1.0 - rim);
            own_wall = max(own_wall, slab * 0.25);
        }
        case MONSOON: {
            // After the rains: fields of the greenest grass, plains under brown water, rivers in
            // many arms, deep forest; the far country still waits for them, gold.
            let loaf = smoothstep(0.14, 0.26, z);
            let bed_ = dry_rivers(d, s) * flat_g * level;
            let river = bed_.x * smoothstep(0.20, 0.42, water);
            let wet = water + 0.26 * bed_.y;
            let flood = basins(d, s, 60.0, 0.20, 0.24) * flat_g * level * smoothstep(0.30, 0.52, water) * smoothstep(0.0012, 0.004, p.e) * (1.0 - loaf);
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.290, 0.150, 0.080), vec3f(0.360, 0.215, 0.115), vec3f(0.120, 0.098, 0.072), vec3f(0.310, 0.225, 0.135));
            soil = mix(soil, vec3f(0.420, 0.340, 0.225), bed_.x * (1.0 - river) * 0.8);
            soil = mix(soil, vec3f(0.155, 0.120, 0.080), max(flood.z * 0.75, bed_.y * 0.5));
            soil = mix(soil, mix(vec3f(0.240, 0.205, 0.175), vec3f(0.135, 0.115, 0.105), smoothstep(-0.15, 0.25, stand2 + 0.5 * n_fine)), max(max(wall, loaf * 0.85), rocky * 0.7));
            o.soil = soil * grain;
            o.pond = max(flood.x, river * 0.9);
            own_pool = vec4f(1.0, mix(vec3f(0.190, 0.145, 0.085), vec3f(0.110, 0.115, 0.075), smoothstep(-0.1, 0.2, stand)));
            let fresh = mix(vec3f(0.112, 0.178, 0.038), vec3f(0.180, 0.225, 0.054), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            let gold = mix(vec3f(0.375, 0.285, 0.115), vec3f(0.300, 0.245, 0.100), smoothstep(-0.2, 0.3, stand2));
            o.herb = mix(gold, fresh, smoothstep(0.22, 0.44, wet + 0.6 * rag)) * grain;
            o.sward = max(smoothstep(0.02, 0.28, wet + 0.5 * rag) * 0.96, 0.34) * clear * (1.0 - 0.8 * loaf) * (1.0 - flood.y * 0.7) * (1.0 - 0.8 * bed_.x);
            let dots = mix(0.35, smoothstep(0.0, 0.24, noise_at(d, 4300.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 4300.0));
            let closed = smoothstep(0.68, 0.88, wet + rag);
            o.trees = max(max(smoothstep(0.32, 0.58, wet + 0.5 * rag) * dots * 0.55, closed * 0.95), stream * 0.7) * p.tree_t * clear * (1.0 - 0.75 * loaf) * (1.0 - o.pond) * (1.0 - 0.7 * flood.y) * (1.0 - 0.8 * bed_.x);
            o.wood = mix(vec3f(0.062, 0.112, 0.028), vec3f(0.036, 0.080, 0.022), closed) * grain;
            own_wall = max(own_wall, loaf * 0.6);
            own_damp = mix(0.14 + 0.72 * clamp(wet, 0.0, 1.0), 1.30, loaf);
        }
        case SILVERY: {
            // Grass like brushed metal, that shows every gust; slate under it, dark, in long backs;
            // silver willows, and tarns that lie like mirrors.
            let ridge = smoothstep(0.30, 0.52, z);
            let gust = streak + 0.7 * snoise(q_wind * 0.31 + warp3(q_wind * 0.09) * 1.1) * seen(1.0 / 460.0);
            let turf = smoothstep(0.10, 0.34, water + 0.6 * rag);
            let hue = 0.5 + 0.9 * noise_at(d, 6.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.265, 0.258, 0.240), vec3f(0.355, 0.340, 0.310), vec3f(0.215, 0.215, 0.208), vec3f(0.310, 0.285, 0.250));
            soil = mix(soil, mix(vec3f(0.092, 0.098, 0.104), vec3f(0.165, 0.170, 0.172), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine)), max(max(wall, ridge * 0.8), rocky * 0.8));
            let tarn = potholes(d, s + 4.4);
            let x = tarn.x + 0.12 * stand2 + 0.06 * n_fine;
            let ok = flat_g * level * smoothstep(0.26, 0.46, water) * smoothstep(0.0015, 0.005, p.e);
            let edge = smoothstep(1.6, 1.05, x) * ok;
            o.soil = mix(soil, vec3f(0.085, 0.080, 0.072), edge) * grain;
            o.pond = (1.0 - smoothstep(0.66, 1.04, x)) * ok;
            own_pool = vec4f(1.0, vec3f(0.024, 0.032, 0.038));
            let steel = mix(vec3f(0.250, 0.272, 0.265), vec3f(0.600, 0.620, 0.590), smoothstep(-0.45, 0.60, gust + 0.6 * stand2));
            let sage = mix(vec3f(0.170, 0.212, 0.190), vec3f(0.345, 0.385, 0.355), smoothstep(-0.45, 0.55, gust + 0.5 * stand2));
            var herb = mix(steel, sage, smoothstep(0.46, 0.72, water + 0.5 * rag));
            // Lilac heath on the poorest ground.
            herb = mix(herb, vec3f(0.265, 0.205, 0.285), smoothstep(0.10, 0.22, noise_at(d, 80.0, s.xyz + 9.0, 8.0) + 0.40 * fray) * (1.0 - cold) * 0.40);
            o.herb = herb * grain;
            o.sward = max(turf * 0.95, 0.40) * clear * (1.0 - 0.75 * ridge) * (1.0 - 0.6 * edge);
            let dots = mix(0.34, smoothstep(0.04, 0.26, noise_at(d, 3600.0, s.zyx, 4.0) + 0.4 * stand2), seen(1.0 / 3600.0));
            let closed = smoothstep(0.80, 1.02, water + rag);
            o.trees = max(max(smoothstep(0.50, 0.76, water + 0.5 * rag) * dots * 0.58, closed * 0.88), max(edge * smoothstep(-0.05, 0.15, stand2) * 0.5, stream * 0.65)) * p.tree_t * clear * (1.0 - 0.8 * ridge) * (1.0 - o.pond);
            o.wood = mix(vec3f(0.170, 0.205, 0.190), vec3f(0.112, 0.146, 0.132), closed) * grain;
            own_wall = max(own_wall, ridge * 0.5);
            own_damp = mix(0.14 + 0.66 * clamp(water, 0.0, 1.0), 1.30, ridge);
        }
        case SINKS: {
            // Green pastures on limestone riddled with holes: some hold a round blue lake, some a
            // sunken forest; red earth in the closed valleys.
            let c = sinks(d, s);
            let floor_ = 1.0 - smoothstep(0.66, 0.80, c.x);
            let face_ = smoothstep(0.66, 0.78, c.x) * smoothstep(1.06, 0.96, c.x) * step(0.05, c.z);
            let lip = smoothstep(1.45, 1.02, c.x) * (1.0 - floor_);
            let wet = water + 0.34 * floor_;
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.420, 0.345, 0.225), vec3f(0.480, 0.420, 0.300), vec3f(0.370, 0.215, 0.125), vec3f(0.440, 0.360, 0.245));
            let slab = smoothstep(0.06, 0.20, noise_at(d, 30.0, s.zyx, 8.0) + 0.25 * stand2 + 0.12 * lip + 0.10 * patch_) * flat_g * smoothstep(0.80, 0.50, wet);
            let lime = mix(vec3f(0.545, 0.520, 0.455), vec3f(0.400, 0.380, 0.330), smoothstep(-0.15, 0.25, stand2 + 0.5 * n_fine));
            soil = mix(soil, lime, max(max(slab * 0.75, face_), max(wall, rocky * 0.75)));
            o.soil = soil * grain;
            let lake = step(0.42, c.y) * smoothstep(0.10, 0.22, water) * smoothstep(0.0015, 0.005, p.e);
            o.pond = (1.0 - smoothstep(0.46, 0.60, c.x)) * lake;
            own_pool = vec4f(1.0, mix(vec3f(0.008, 0.060, 0.090), vec3f(0.050, 0.200, 0.170), smoothstep(0.20, 0.56, c.x)));
            let turf = smoothstep(0.16, 0.42, wet + 0.6 * rag);
            let gold = mix(vec3f(0.385, 0.300, 0.135), vec3f(0.310, 0.260, 0.115), smoothstep(-0.2, 0.3, stand2));
            let lawn = mix(vec3f(0.150, 0.190, 0.058), vec3f(0.220, 0.235, 0.085), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            o.herb = mix(gold, lawn, turf) * grain;
            o.sward = max(smoothstep(0.02, 0.32, wet + 0.5 * rag) * 0.92, 0.34) * clear * (1.0 - 0.65 * slab) * (1.0 - 0.9 * face_);
            let dots = mix(0.34, smoothstep(0.0, 0.24, noise_at(d, 4600.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 4600.0));
            let closed = smoothstep(0.80, 1.02, water + rag);
            let sunken = floor_ * smoothstep(0.30, 0.50, wet) * (1.0 - o.pond) * smoothstep(0.02, 0.10, c.z);
            o.trees = max(max(smoothstep(0.42, 0.68, water + 0.5 * rag) * dots * 0.55, closed * 0.90), max(sunken * 0.92, stream * 0.6)) * p.tree_t * (1.0 - wall) * (1.0 - 0.8 * face_) * (1.0 - 0.6 * rocky) * (1.0 - o.pond);
            o.wood = mix(vec3f(0.082, 0.115, 0.036), vec3f(0.044, 0.082, 0.026), max(closed, sunken)) * grain;
            own_wall = max(own_wall, face_ * 0.6);
            own_damp = mix(mix(0.14 + 0.62 * clamp(water, 0.0, 1.0), 0.95, sunken), 1.30, face_);
        }
        case HEARTLAND: {
            // One land from sea to sea: forests of an older time where the rain comes in, tree
            // ferns and horsetails; then gold; then, too far for any cloud, red beds and sand.
            let far_in = smoothstep(0.25, 0.80, air.z + 0.10 * stand + 0.05 * n_mid);
            let rain = water - 0.12 * far_in;
            let heart = smoothstep(0.32, 0.12, rain + 0.4 * rag);
            let run = texel * WIDE * (0.1 * sqrt(max(2.0 * p.slope, 0.0)) + steep / 9.0);
            let y = p.e * TALL + z * 260.0 + 60.0 * n_mid + 420.0 * n_big;
            let hue = 0.45 + 0.9 * noise_at(d, 5.0, s.xzy, 8.0) + 0.3 * stand;
            var soil = ramp(hue, vec3f(0.370, 0.165, 0.090), vec3f(0.440, 0.245, 0.135), vec3f(0.310, 0.120, 0.070), vec3f(0.460, 0.320, 0.190));
            let beds = ramp(0.55 * bed(y, 120.0, run, 5.0) + 0.45 * bed(y, 26.0, run, 6.0), vec3f(0.270, 0.095, 0.062), vec3f(0.400, 0.165, 0.095), vec3f(0.330, 0.250, 0.205), vec3f(0.510, 0.350, 0.220));
            soil = mix(soil, beds, max(max(wall, rocky * 0.7), heart * smoothstep(0.10, 0.30, abs(noise_at(d, 40.0, s.yxz, 7.0))) * 0.5));
            let wash = torrent(d, s) * flat_g;
            soil = mix(soil, vec3f(0.540, 0.400, 0.250), wash * 0.75);
            // The sand of the heart, and its salt.
            let e = erg_at(d, s, 5.0);
            let sand = heart * smoothstep(0.02, 0.09, noise_at(d, 3.8, s.zxy, 8.0) + 0.16 * noise_at(d, 24.0, s, 8.0)) * (1.0 - rocky) * (1.0 - wall) * smoothstep(0.0, 0.09, e.edge + 0.03 * stand2) * smoothstep(0.0006, 0.004, p.e) * (1.0 - cold);
            if (sand > 0.0) {
                let r = sand_at(d, e, s, 3600.0, 0.80);
                own_step = mix(z, 0.55 * r.lift, sand);
                own_lean = mix(own_lean, r.lean * 0.60, sand);
                own_bury = sand * 0.85;
                soil = mix(soil, mix(vec3f(0.520, 0.265, 0.125), vec3f(0.580, 0.390, 0.215), smoothstep(-0.2, 0.3, n_big + 0.4 * stand)) * (0.45 + 1.35 * r.tone), sand);
            }
            let salt = salt_lakes(d, s, 50.0, 0.27, 0.28) * flat_g * heart * (1.0 - sand);
            soil = mix(soil, vec3f(0.660, 0.610, 0.545), salt.x * 0.9);
            o.soil = soil * grain;
            let gold = mix(vec3f(0.400, 0.290, 0.125), vec3f(0.330, 0.225, 0.100), smoothstep(-0.2, 0.3, stand2));
            let fresh = mix(vec3f(0.135, 0.180, 0.050), vec3f(0.205, 0.220, 0.072), smoothstep(-0.2, 0.3, stand2 + 0.4 * patch_));
            o.herb = mix(gold, fresh, smoothstep(0.38, 0.62, rain + 0.5 * rag)) * grain;
            o.sward = max(smoothstep(0.08, 0.38, rain + 0.5 * rag) * 0.92, 0.22 * (1.0 - 0.6 * heart)) * clear * (1.0 - sand) * (1.0 - salt.x) * (1.0 - 0.8 * wash);
            let dots = mix(0.34, smoothstep(0.0, 0.24, noise_at(d, 4600.0, s.zyx, 4.0) + 0.35 * stand2), seen(1.0 / 4600.0));
            let closed = smoothstep(0.66, 0.88, rain + rag);
            o.trees = max(max(smoothstep(0.36, 0.62, rain + 0.5 * rag) * dots * 0.52, closed * 0.94), stream * 0.62) * p.tree_t * clear * (1.0 - sand) * (1.0 - salt.x) * (1.0 - 0.7 * wash);
            o.wood = mix(vec3f(0.076, 0.108, 0.036), vec3f(0.036, 0.074, 0.028), closed) * grain;
            own_damp = mix(0.10 + 0.72 * clamp(rain, 0.0, 1.0), 1.45, smoothstep(0.3, 0.7, sand)) * (1.0 - salt.x);
        }
        default: {}
    }
    let plains = usual_plains(b);
    o.herb *= clamp(1.0 - 0.75 * patch_ - 0.15 * fray, 0.45, 1.45);
    o.herb = mix(o.herb, o.herb * select(vec3f(0.80, 0.94, 0.74), vec3f(0.84, 0.88, 0.90), b == SILVERY), smoothstep(-0.02, 0.26, -patch_) * smoothstep(0.08, 0.30, water));
    o.sward *= 1.0 - 0.35 * worn;
    o.soil *= 1.0 - 0.55 * patch_;
    o.soil *= own_tint(g.v[9].rgb, plains[0]);
    let leaf = own_tint(g.v[10].rgb, plains[1]);
    o.herb *= leaf;
    o.wood *= leaf;
    // Beyond the last trees: moss, dwarf shrubs, grass burnt by the frost, grey gravel.
    let moss = mix(mix(vec3f(0.155, 0.140, 0.082), vec3f(0.235, 0.180, 0.105), smoothstep(-0.2, 0.3, stand2)), vec3f(0.215, 0.090, 0.050), smoothstep(0.08, 0.26, stand + 0.3 * n_mid) * 0.6);
    o.herb = mix(o.herb, moss * grain, cold * 0.85);
    o.soil = mix(o.soil, vec3f(0.245, 0.225, 0.200) * grain, cold * 0.6 * (1.0 - o.pond));
    o.sward *= mix(1.0, p.plant_t, 0.9);
    // The palest ground keeps some body in full sun.
    o.soil = sat(o.soil, select(1.02, 0.74, b == COPPER)) * (select(0.74, 0.86, b == CHALK) / (1.0 + max(luma(o.soil) - 0.16, 0.0) * 1.6));
    o.herb = sat(o.herb, select(select(0.86, 0.76, b == MONSOON || b == COPPER || b == SINKS || b == HEARTLAND), 1.0, b == SILVERY)) * (select(select(0.80, 0.78, b == SILVERY), 0.94, b == CHALK) / (1.0 + max(luma(o.herb) - 0.15, 0.0) * 1.6));
    o.grass = o.sward;
    o.forest = o.trees;
    return o;
}

// ---------------------------------------------------------------- their seas

fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let bar = noise_at(d, 260.0, s, 9.0);
    // The sea keeps its colour: silt of the rivers along the shores, sand under the shallows.
    let plume = smoothstep(-0.20, 0.40, swirl(d, 24.0, s) + 0.25 * bar) * exp(-depth / 0.010);
    var mud = vec3f(0.215, 0.175, 0.095);
    var col = col0;
    if (b == ASPENS) { mud = vec3f(0.085, 0.120, 0.080); }
    if (b == VELD) { mud = vec3f(0.250, 0.150, 0.080); }
    if (b == SAHEL) {
        // What is left of it, warm and salt: milky over white banks.
        mud = vec3f(0.330, 0.390, 0.300);
        col = mix(col, vec3f(0.050, 0.230, 0.240), exp(-depth / 0.014) * 0.55);
        col = mix(col, vec3f(0.330, 0.480, 0.410), exp(-depth / 0.0022) * smoothstep(-0.25, 0.25, bar) * 0.7);
    }
    if (b == SANDROCK) { mud = vec3f(0.310, 0.135, 0.075); }
    if (b == COPPER) {
        mud = vec3f(0.060, 0.330, 0.280);
        col = mix(col, vec3f(0.030, 0.300, 0.300), exp(-depth / 0.008) * 0.55);
    }
    if (b == CHALK) {
        mud = vec3f(0.430, 0.560, 0.500);
        col = mix(col, vec3f(0.070, 0.340, 0.370), exp(-depth / 0.010) * 0.50);
        col = mix(col, vec3f(0.420, 0.600, 0.540), exp(-depth / 0.0022) * 0.70);
    }
    if (b == MONSOON) { mud = vec3f(0.270, 0.200, 0.110); }
    if (b == SINKS) { mud = vec3f(0.150, 0.260, 0.210); }
    if (b == HEARTLAND) { mud = vec3f(0.290, 0.150, 0.080); }
    if (b == SILVERY) { mud = vec3f(0.170, 0.200, 0.195); }
    col = mix(col, mud, plume * select(0.42, 0.55, b == SAHEL || b == MONSOON || b == COPPER));
    gr_make = vec4f(plume, 0.0, 0.0, 0.0);
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
