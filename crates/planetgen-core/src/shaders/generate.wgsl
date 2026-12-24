// Planet generation: two compute modules over a 6-layer cube-sphere texture.
//   relief_main    : raw height field
//   materials_main : normals, climate, biomes, liquid mask
// Prepended at build time with noise.wgsl.

struct Gen {
    // 0: seed offset xyz, resolution
    // 1: frequency, octaves, lacunarity, gain
    // 2: warp, ridged, continents, displacement
    // 3: liquid level, depth fade, moisture frequency, bump
    // 4: equator temperature, pole temperature, lapse rate, freezing
    // 5: secondary seed offset xyz, craters
    // 6..13: shallow, deep, beach, lowland dry, lowland wet, highland, rock, snow (linear rgb)
    // 14: gas bands, gas turbulence, gas enabled, volcanoes
    // 15..18: gas band colours
    // 19: liquid emission, gas glow, canyons, shape
    // 20: fracture colour (linear rgb), fractures
    // 21: gas contrast, storms, hexagon, streaks
    // 22, 23: gas accent colours (linear rgb); 23.w: band width variance
    // 24: direction to the star (xyz), tidal locking
    // 25: boiling temperature, star body, granulation scale, starspots
    // 26: gas storm intensity, storm count, band count
    // 27: tectonics, plate count, biomes, regional variety
    // 28, 29, 30: tropical, tundra, desert colours (linear rgb)
    // 31: local detail patch (1 = on), patch size in texels, open lava, ice chaos
    // 32: patch centre direction xyz, half-size (tangent units); 33, 34: patch axes
    // 29.w: biome structure; 34.w: erosion; 35.x: first row of a band of rows (fields
    // generated a band at a time); 35.y: cities' coarse pebbles; 35.z: their glass domes;
    // 35.w: bioluminescence
    // 33.w: realistic faults and canyons (faults.wgsl): 0 off, 1 in rock, 2 in an ice shell
    // With a patch, 0.w holds the equivalent cube resolution (size / half-size), so every
    // detail limit follows the patch's much finer texels.
    v: array<vec4f, 36>,
    // Gas giants: band boundaries (0..1 from pole to pole), packed by 4.
    bands: array<vec4f, 17>,
    // Gas giants: two vec4 per storm, centre + half-height, stretch, kind, spin, wake.
    storms: array<vec4f, 96>,
    // Rocky worlds: three vec4 per tectonic plate: centre + weight, spin + crust bias, tilt.
    plates: array<vec4f, 72>,
    // Cities: 0 coverage, seas built over, layout, district size; 1 density, greenery, lights,
    // megastructures; 2, 3, 4: roof colours (main, dark metal, accent; linear rgb), and in
    // w the megastructures' shape, the hexagonal tiling's cells and its walls' thickness;
    // 5: relief of the levels, depth of the megastructures' shafts, size of the blocks.
    city: array<vec4f, 6>,
    // Simulated relief (geology.wgsl, 0 on every planet made before it): strength, texels per
    // face of the simulation, 1 if the world has a sea for the rivers to reach.
    hd: vec4f,
}

@group(0) @binding(0) var<uniform> g: Gen;

// ---------------------------------------------------------------- relief

@group(0) @binding(1) var height_out: texture_storage_2d_array<r32float, write>;
// River network (see rivers.rs): offset to the nearest point of a river (xyz) and its
// half-width (w), in radians x 100. Lakes: surface of the lake filling the depression there
// (above the sea level) and how near that lake is (1 at the lake, fading out over three
// coarse cells). Read only when g.v[26].w is set.
@group(0) @binding(7) var river_tex: texture_cube<f32>;
@group(0) @binding(8) var river_samp: sampler;
@group(0) @binding(9) var lake_tex: texture_cube<f32>;

// Highest noise frequency (per unit of direction) the field resolution can hold:
// about 6 texels per wavelength around a face, fine enough for valleys, coarse enough
// for the 2-texel normals not to alias.
fn max_freq() -> f32 { return g.v[0].w * 0.16; }

// ---------------------------------------------------------------- tectonics

struct Tecto {
    // Elevation relative to the sea level from the crust and the plate boundaries.
    elev: f32,
    // Mountain building (0..~1.2): collision ranges and cordilleras.
    oro: f32,
    // Distance to the nearest plate boundary (radians), and the relative motion there
    // (> 0 converging, < 0 parting).
    edge: f32,
    conv: f32,
    plate: f32,
}

fn gauss(x: f32) -> f32 { return exp(-x * x); }

fn plate_crust(i: i32, p: vec3f) -> f32 {
    let a = g.plates[i * 3];
    return g.plates[i * 3 + 1].w + dot(p - a.xyz, g.plates[i * 3 + 2].xyz);
}

// `w` is the domain warp of the relief, `cn` the large-scale continent noise.
fn tectonics(dir: vec3f, w: vec3f, cn: f32) -> Tecto {
    var t: Tecto;
    let np = i32(g.v[27].y);
    let s2 = g.v[5].xyz;
    // Warped lookup: boundaries wander and kink instead of running along great circles.
    let jag = vec3f(snoise(dir * 7.0 + s2), snoise(dir * 7.0 + s2.yzx + 4.1), snoise(dir * 7.0 + s2.zxy + 8.3));
    let fine = vec3f(snoise(dir * 23.0 + s2.zxy), snoise(dir * 23.0 + s2 + 2.7), snoise(dir * 23.0 + s2.yzx + 5.9));
    let p = normalize(dir + w * 0.11 + jag * 0.04 + fine * 0.008);
    var bi = 0;
    var best = -1e9;
    for (var i = 0; i < np; i++) {
        let a = g.plates[i * 3];
        let s = dot(p, a.xyz) + a.w;
        if (s > best) { best = s; bi = i; }
    }
    let ai = g.plates[bi * 3];
    // Distance to the boundary with each neighbour (planes of the power diagram); keep the nearest.
    var bd = 10.0;
    var bj = bi;
    for (var j = 0; j < np; j++) {
        if (j == bi) { continue; }
        let aj = g.plates[j * 3];
        let dc = ai.xyz - aj.xyz;
        let dist = (dot(p, dc) - (aj.w - ai.w)) / max(length(dc), 1e-4);
        if (dist < bd) { bd = dist; bj = j; }
    }
    bd = max(bd, 0.0);
    let ci = plate_crust(bi, p) + cn;
    let cj = plate_crust(bj, p) + cn;
    // The crust blends across the boundary, so both sides agree on it.
    let crust = mix(0.5 * (ci + cj), ci, smoothstep(0.0, 0.06, bd));

    // Crust to elevation: abyssal plains, continental slope and shelf, coastal lowlands,
    // continental interiors.
    var e = -0.26 + 0.2 * smoothstep(-0.22, -0.06, crust) + 0.06 * smoothstep(-0.05, 0.03, crust)
        + 0.1 * smoothstep(0.02, 0.3, crust);

    // Relative motion across the boundary.
    let aj = g.plates[bj * 3];
    let rel = cross(g.plates[bi * 3 + 1].xyz, p) - cross(g.plates[bj * 3 + 1].xyz, p);
    let tj = aj.xyz - ai.xyz;
    let n = normalize(tj - p * dot(p, tj) + vec3f(1e-6));
    let conv = dot(rel, n);
    let shear = length(rel - n * conv);
    let conv_s = smoothstep(0.05, 0.6, conv);
    let div_s = smoothstep(0.05, 0.6, -conv);
    let cont_i = smoothstep(-0.04, 0.06, ci);
    let cont_j = smoothstep(-0.04, 0.06, cj);
    // The lighter (more continental) crust rides over the other.
    let over = step(cj, ci);
    let x = bd;
    // Ranges along the boundary are irregular: high massifs, saddles and gaps.
    let along = 0.55 + 0.45 * smoothstep(-0.5, 0.6, snoise(dir * 5.0 + s2.zxy + 2.0));

    // Two continents colliding: a broad range and a high plateau on both sides (Himalaya, Tibet).
    let coll = conv_s * cont_i * cont_j;
    var oro = coll * (gauss(x / 0.045) * 0.9 + gauss(x / 0.13) * 0.35) * along;
    // Subduction (at least one ocean): cordillera inland of the overriding continent (Andes),
    // island arc on an overriding ocean (Japan, Aleutians), trench on the plate going down.
    let sub = conv_s * (1.0 - cont_i * cont_j);
    oro += sub * over * cont_i * gauss((x - 0.035) / 0.03) * along;
    let arc = sub * over * (1.0 - cont_i) * gauss((x - 0.03) / 0.012);
    let trench = sub * (1.0 - over) * gauss((x - 0.006) / 0.01);
    e -= trench * 0.14;
    let cones = smoothstep(0.3, 0.75, snoise(dir * 55.0 + s2.yxz));
    e += arc * (0.06 + 0.32 * cones) * along;
    // Parting plates: a mid-ocean ridge with its axial valley, or a rift valley on land
    // (East Africa) with raised shoulders.
    let ridge = div_s * (1.0 - cont_i);
    // Transform offsets cut the ridge into segments.
    let seg = 0.7 + 0.3 * sign(snoise(dir * 18.0 + s2));
    e += ridge * (0.1 * exp(-x / 0.07) * seg - 0.03 * gauss(x / 0.006));
    let rift = div_s * cont_i;
    e += rift * (-0.1 * gauss(x / 0.016) + 0.03 * gauss((x - 0.04) / 0.02));
    // Sliding past each other: a narrow fault valley.
    let tr = smoothstep(0.3, 1.0, shear) * (1.0 - conv_s) * (1.0 - div_s);
    e -= tr * 0.015 * gauss(x / 0.004);

    t.elev = e;
    t.oro = clamp(oro, 0.0, 1.2);
    t.edge = bd;
    t.conv = conv;
    t.plate = f32(bi);
    return t;
}

// The tectonic state of a point, with the same warp and continent noise as the relief.
fn tecto_at(dir: vec3f) -> Tecto {
    let p = dir * g.v[1].x + g.v[0].xyz;
    let w = vec3f(
        fbm(p + vec3f(1.7, 9.2, 3.1), 4, 2.0, 0.5),
        fbm(p + vec3f(8.3, 2.8, 5.5), 4, 2.0, 0.5),
        fbm(p + vec3f(4.1, 6.6, 1.3), 4, 2.0, 0.5));
    let q = p + g.v[2].x * w;
    let cont = fbm(q * 0.4 + vec3f(3.3, 1.1, 7.7), 5, 2.0, 0.5);
    return tectonics(dir, w, cont * 0.55);
}

// Where the coast is of bare rock, cut into cliffs and calanques: most of it, beaches between.
fn bold_coast(d: vec3f) -> f32 {
    return smoothstep(-0.34, -0.10, fbm(d * 44.0 + g.v[5].zxy, 5, 2.1, 0.55));
}

// A noise of this world's rock.
fn rock_noise(d: vec3f, f: f32, s: vec3f, oct: f32) -> f32 {
    return fbm_f(d * f + s, octaves_for(f, max_freq(), 2.1, oct), 2.1, 0.52);
}

// What the rock adds to the ground `e` above the sea: cliffs out of the water, shelves and combs
// of bare stone behind them, hills. Units of height (some 21 km).
fn cliff_rise(d: vec3f, e: f32, bold: f32, s: vec3f) -> f32 {
    let texel = 2.0 / g.v[0].w;
    // Shelves: walls where a noise passes a few levels.
    var shelf = 0.0;
    let n = rock_noise(d, 620.0, s.zxy, 4.0);
    let w = max(0.040, 3.2 * 620.0 * texel);
    for (var i = 0; i < 3; i++) {
        let at = -0.02 + 0.105 * f32(i);
        shelf += 0.17 * (0.40 * smoothstep(at - 3.0 * w, at, n) + 0.60 * smoothstep(at, at + w, n));
    }
    let hill = smoothstep(-0.10, 0.45, rock_noise(d, 900.0, s.yzx, 5.0));
    let back = (shelf + 0.75 * hill) * smoothstep(0.0010, 0.009, e);
    // The rim of the coast: high and low in turn, notched, ribbed.
    let rough = 0.60 + 0.75 * rock_noise(d, 520.0, s.yzx, 4.0) + 0.50 * rock_noise(d, 3100.0, s, 3.0);
    let ribs = 1.0 - 0.7 * abs(rock_noise(d, 17000.0, s.xzy, 3.0)) * seen(1.0 / 17000.0);
    // Gullies that cut the rim into towers and prows.
    let rim = 1.0 - smoothstep(0.0010, 0.0034, e);
    let cut1 = (1.0 - smoothstep(0.0, 0.34, abs(rock_noise(d, 21000.0, s.zyx, 2.0)))) * seen(1.0 / 26000.0);
    let cut2 = (1.0 - smoothstep(0.0, 0.30, abs(rock_noise(d, 61000.0, s.yxz, 1.0)))) * seen(1.0 / 78000.0);
    // Sheer here, a slope of scrub and scree there.
    let soft = smoothstep(-0.12, 0.25, rock_noise(d, 5200.0, s.xzy, 3.0));
    let edge = bold * smoothstep(0.00012, mix(0.0009, 0.0030, soft), e) * (1.0 - 0.70 * smoothstep(0.004, 0.022, e)) * max(rough, 0.12) * ribs * (1.0 - 0.30 * cut1 * rim) * (1.0 - 0.09 * cut2 * rim);
    // Off the bold coasts the ground comes up gently from the beach.
    // (From high up, slopes are drawn some ten times too steep: there the rock only shows.)
    let up = 0.0118 * mix(0.22, 1.0, smoothstep(9.0e-5, 1.5e-5, texel)) * clamp(max(back, edge), 0.0, 1.1);
    // Broken along the walls; the plateaus behind lie quieter.
    let walls = smoothstep(0.00008, 0.00035, e) * (1.0 - smoothstep(0.0012, 0.0036, e));
    return broken_rock(d, up, bold * mix(0.16, 1.0, walls) * mix(1.0, 0.55, soft), s);
}

// Limestone does not come rounded: it breaks along its beds and its joints. `up`: height of the
// rock, units of height; the same, in steps and blocks.
fn broken_rock(d: vec3f, up: f32, bold: f32, s: vec3f) -> f32 {
    let show = seen(1.0 / 60000.0);
    if (show <= 0.0 || up <= 0.0) { return up; }
    var m = up * 21000.0;
    // (Not down on the beach.)
    let rock = smoothstep(3.0, 14.0, m) * bold;
    // Blocks parted by joints, some forty metres wide, then fifteen, then five: each has moved a
    // little on its own, one in ten stands up as a needle.
    var f = 170000.0;
    var size = 43.0;
    for (var i = 0; i < 3; i++) {
        let v = seen(0.55 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zxy;
        let c = cells_id(q + vec3f(snoise(q * 1.3), snoise(q * 1.3 + 5.0), snoise(q * 1.3 + 11.0)) * 0.16);
        let needle = smoothstep(0.90, 0.96, c.z) * 0.20;
        // A crack all round.
        let crack = (1.0 - smoothstep(0.02, 0.10, c.x)) * 0.06;
        m += rock * v * size * ((c.y - 0.5) * 0.24 + needle - crack);
        f *= 2.9;
        size /= 2.9;
    }
    // Beds: treads and risers, of two thicknesses, dipping gently.
    let dip = 16.0 * rock_noise(d, 3000.0, s.xzy, 3.0) + 2.6 * rock_noise(d, 60000.0, s, 3.0);
    let fine = seen(1.0 / 200000.0);
    for (var i = 0; i < 2; i++) {
        let thick = select(4.6, 15.0, i == 0);
        let y = (m + dip) / thick;
        let k = floor(y);
        let t = y - k;
        let step_ = k + 0.22 * t + 0.78 * smoothstep(0.52, 0.86, t);
        // Some beds are soft and leave no step.
        let hard = smoothstep(0.15, 0.45, fract(sin(k * 12.9898 + 4.1) * 43758.547));
        m = mix(m, step_ * thick - dip, rock * hard * select(0.62 * fine, 0.80 * show, i == 0));
    }
    return max(m, 0.4) / 21000.0;
}

// The valleys. `e0`: height above the sea. x: the same once they are cut, which says where the
// water is; y: what to put back in those that stay dry, or the land behind would be a maze of pits.
fn drowned_valleys(d: vec3f, e0: f32, bold: f32, s: vec3f) -> vec2f {
    var e = e0;
    var back = 0.0;
    var f = 105.0;
    var depth = 0.0210;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.12 / f) * mix(0.25, 1.0, bold);
        if (v <= 0.0) { break; }
        let q = d * f + s.yxz + f32(i) * 5.1;
        // Winding, and pinched here and there.
        let w = q + vec3f(snoise(q * 1.7), snoise(q * 1.7 + 4.4), snoise(q * 1.7 + 9.1)) * 0.22;
        let a = abs(snoise(w) + 0.30 * snoise(w * 2.3 + 3.0));
        let wide = 0.10 + 0.07 * snoise(q * 0.6 + 7.7);
        // Broken off here and there: valleys, not rings.
        let runs = smoothstep(-0.30, 0.05, snoise(q * 0.55 + 21.0));
        let cut = (1.0 - smoothstep(wide * 0.45, wide, a)) * v * runs;
        let drop = depth * cut;
        // Only near the sea: inland the same valleys stay shallow and dry.
        let near = 1.0 - smoothstep(depth, depth * 3.0, e);
        let floor_ = -min(0.22 * drop, 0.0016);
        e = select(min(e, floor_), max(e - drop * near, floor_), e > 0.0);
        back += 0.88 * drop * near * smoothstep(0.0, 0.30 * depth, e);
        f *= 4.4;
        depth *= 0.47;
    }
    return vec2f(e, back * smoothstep(0.0, 0.0010, e));
}

// Calanques: valleys cut in the rock down to the sea, then drowned. They run in from the coast,
// narrower and narrower, to a beach at the head; bays hold inlets, inlets hold creeks. Islets off
// the capes, deep water at the foot of the rock. `h`: the height as any world has it.
fn calanques(d: vec3f, h: f32) -> f32 {
    let level = g.v[3].x;
    if (level < -0.4 || abs(h - level) > 0.075) { return h; }
    let s = g.v[5].xyz;
    let bold = bold_coast(d);
    let cut = drowned_valleys(d, h - level, bold, s);
    var e = cut.x;
    if (e < 0.0) {
        // Islets and stacks, in strings off the capes.
        var k = 900.0;
        for (var i = 0; i < 3; i++) {
            let v = seen(0.25 / k) * bold;
            if (v <= 0.0) { break; }
            let n = fbm_f(d * k + s.xzy + f32(i) * 3.7, octaves_for(k, max_freq(), 2.1, 6.0), 2.1, 0.5);
            let rock = smoothstep(0.40, 0.455, n) * smoothstep(-0.0040, -0.0012, e) * v;
            e = mix(e, 0.0024 / (1.0 + f32(i)), rock);
            k *= 3.7;
        }
    }
    if (e > 0.0) { e += select(0.0, cut.y, cut.x > 0.0); }
    if (e > 0.0) { e += cliff_rise(d, e, bold, s) * (1.0 - smoothstep(0.045, 0.070, e)); }
    // The bottom falls away under the cliffs, gently off the beaches.
    if (e < 0.0) { e *= 1.0 + 1.6 * bold * smoothstep(0.0002, 0.0016, -e) * (1.0 - smoothstep(0.02, 0.06, -e)); }
    return level + e;
}

// Height of the ground. One kind of world has coasts of its own (Preset::biota).
fn terrain_height(dir: vec3f) -> f32 {
    let h = raw_height(dir);
    if (g.city[5].w < 45.5 || g.city[5].w > 46.5) { return h; }
    return calanques(dir, h);
}

fn raw_height(dir: vec3f) -> f32 {
    let p = dir * g.v[1].x + g.v[0].xyz;
    let octaves = i32(g.v[1].y);
    let lac = g.v[1].z;
    let gain = g.v[1].w;
    let warp = g.v[2].x;
    let ridged_mix = g.v[2].y;
    let continents = g.v[2].z;

    // Domain warping: bends coastlines and ranges into organic shapes.
    let w = vec3f(
        fbm(p + vec3f(1.7, 9.2, 3.1), 4, 2.0, 0.5),
        fbm(p + vec3f(8.3, 2.8, 5.5), 4, 2.0, 0.5),
        fbm(p + vec3f(4.1, 6.6, 1.3), 4, 2.0, 0.5));
    let q = p + warp * w;

    let cont = fbm(q * 0.4 + vec3f(3.3, 1.1, 7.7), 5, 2.0, 0.5);
    let freq = g.v[1].x;
    let oct = octaves_for(freq, max_freq(), lac, f32(octaves));
    // Full-band fBm: it alone decides where the coast runs, so coastlines stay fractal
    // (bays, capes, islands) while the relief above the sea is reshaped below.
    let soft = fbm_f(q, oct, lac, gain);
    var base = cont * continents * 1.2 + soft * (1.0 - continents * 0.5) * mix(0.6, 1.4, smoothstep(-0.1, 0.3, cont));

    let level = g.v[3].x;
    // Plate tectonics: the crust decides where continents and oceans are, the plate boundaries
    // where ranges, trenches and ridges run; the fractal noise only shapes the coasts and relief.
    let tect = g.v[27].x;
    var oro = 0.0;
    var edge = 1.0;
    if (tect > 0.0) {
        let tc = tectonics(dir, w, cont * 0.55);
        // Dry worlds keep their lowlands above the (unused) sea level: basins, not seas.
        let dry_lift = (1.0 - smoothstep(-0.45, -0.35, level)) * 0.3;
        // Coast detail: strongest near the shore, calmer far inland and on the abyssal plains.
        let coast = 1.0 - 0.5 * smoothstep(0.03, 0.12, abs(tc.elev));
        let tb = level + dry_lift + tc.elev + soft * 0.26 * coast + tc.oro * 0.17;
        base = mix(base, tb, tect);
        oro = tc.oro * tect;
        edge = tc.edge;
    }
    // Volcanoes are built on top of whatever lies below, sea floor included: a volcano that
    // rises above the sea makes an island. They are added after the plains are levelled off
    // (below), so their cones keep their real height.
    let volcanoes = g.v[14].w;
    var volc = 0.0;
    if (volcanoes > 0.0) {
        volc = volcano_field(dir, volcanoes);
    }
    let e_v = base + volc - level;
    // Height of the ground itself, without the volcanoes.
    let e = max(base - level, 0.0);
    let craters = g.v[5].w;
    if (e_v <= 0.0) {
        // Sea floor: keep its shape, the depth drives the water colour.
        return base + volc + crater_field(dir) * craters * 0.5;
    }

    // Mountain belts: relief is concentrated in a few long ranges, the rest is plains.
    // This is what real worlds look like from orbit, rather than bumps everywhere.
    let s2 = g.v[5].xyz;
    let belt_n = fbm(q * 0.7 + s2 + vec3f(5.1, 0.3, 2.9), 4, 2.0, 0.5);
    // With tectonics the ranges follow the plate boundaries; without, a noise field.
    let belt = max(smoothstep(0.05, 0.4, belt_n + ridged_mix * 0.25 - 0.1) * (1.0 - tect * 0.85), min(oro, 1.0));
    let inland = smoothstep(0.0, 0.08, e);

    // Continents rise gently and level off into plateaus. Letting the large-scale noise
    // grow unbounded made continent-sized bulges, the main source of the lumpy look:
    // real relief is in the mid and small scales, the broad slopes are tiny.
    let rise = 0.07 * (1.0 - exp(-e * 5.0));
    let plains = rise * mix(1.0, 1.5, belt);
    // Ridged ranges, gain lowered so the crests stay sharp but their flanks smooth.
    let r_oct = octaves_for(freq * 1.3, max_freq(), lac, f32(octaves));
    var sharp = ridged_f(q * 1.3 + s2.zxy, r_oct, lac, gain * 0.9) * 0.5 + 0.5;
    if (oro > 0.0) {
        // Folded ranges: crests run parallel to the plate boundary, broken and bent by noise.
        // Kept faint and well broken up: strong regular folds read as contour lines.
        let fold = 1.0 - abs(sin(edge * 140.0 + snoise(q * 3.0 + s2) * 5.0 + snoise(q * 9.0 + s2.zxy) * 1.5));
        sharp = mix(sharp, sharp * (0.7 + 0.45 * fold * fold), smoothstep(0.0, 0.5, oro) * 0.4);
    }
    var ranges = sharp * sharp * belt * inland * (0.1 + 0.25 * ridged_mix) * (1.0 + 1.2 * min(oro, 1.0));
    // Erosion: running water carves the ranges into branching gullies and spurs, and the
    // debris fills their feet. The slope of the ranges comes from a cheap, low-octave copy
    // of them (finite differences), which is all the gullies need to know where is downhill.
    let ero_amt = g.v[34].w * (1.0 - min(craters * 1.5, 1.0)) * mix(0.4, 1.0, smoothstep(-0.45, -0.35, level));
    if (ero_amt > 0.0 && ranges > 1e-4) {
        var up = vec3f(0.0, 1.0, 0.0);
        if (abs(dir.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
        let et1 = normalize(cross(up, dir));
        let et2 = cross(dir, et1);
        let rq = q * 1.3 + s2.zxy;
        let eps = 0.02;
        let r0 = ridged_f(rq, 3.0, lac, gain * 0.9);
        let rx = ridged_f(rq + et1 * eps, 3.0, lac, gain * 0.9);
        let ry = ridged_f(rq + et2 * eps, 3.0, lac, gain * 0.9);
        // Downhill, per unit of rq: minus the gradient of the ranges' height (~ sharp^2).
        let s0 = r0 * 0.5 + 0.5;
        let gq = -((et1 * (rx - r0) + et2 * (ry - r0)) / eps) * s0;
        // First gullies about a twentieth of a range apart, then finer.
        let ef = 22.0;
        let e_oct = octaves_for(freq * 1.3 * ef, max_freq(), 2.2, 5.0);
        let er = erosion(rq * ef, dir, gq / ef, e_oct);
        // Gullies cut down into the flanks (more than they raise the spurs), most on the
        // high, steep parts; the low slopes are smoothed into debris aprons.
        let relief = ranges;
        ranges = relief + relief * ero_amt * (0.8 * min(er, 0.0) + 0.3 * max(er, 0.0));
        ranges = mix(ranges, relief * (0.85 + 0.15 * s0), ero_amt * 0.4 * (1.0 - smoothstep(0.0, 0.35, sharp * sharp)));
    }
    // Eroded hills everywhere inland: folded noise has V-shaped creases that read as
    // drainage valleys. Lightly warped only, strong warping smears it into brush strokes.
    let hp = dir * freq * 4.0 + s2.yzx + w * 0.25;
    let hills = eroded(hp, octaves_for(freq * 4.0, max_freq(), 2.1, 7.0));
    // Cratered worlds: impacts, not erosion, shape the surface.
    var land = plains + ranges + hills * mix(0.025, 0.06, belt) * inland * (1.0 - 0.6 * min(craters, 1.0))
        + crater_field(dir) * craters * inland;

    // River valleys: meandering zero-lines of a warped noise, carved down to the sea level
    // so the water they hold is the sea's own liquid. Fade out up in the mountains.
    // Only worlds with a sea have rivers and lakes (a dry moon or desert gets none).
    let has_sea = smoothstep(-0.45, -0.35, level);
    // Under ice caps and permafrost the rivers are buried, so they fade out with the cold.
    let thaw = smoothstep(g.v[4].w - 0.2, g.v[4].w + 0.1, rough_temp(dir));
    let rv4 = rivers(dir);
    let rv = rv4.xy * has_sea * thaw;
    let land0 = land;
    // Valleys: the ground slopes gently down to the river (a V that flattens towards the
    // floor), less deeply up in the mountains, where rivers run in narrower gorges.
    let highland = smoothstep(0.06, 0.25, land);
    let v = rv.y * rv.y * (3.0 - 2.0 * rv.y);
    // The floor stays a little above the water (meadows, not sand), except at the banks:
    // a soft floor, so the slopes have no crease where they meet it.
    let floor_h = min(land, 0.006);
    let lowered = land * (1.0 - v * mix(0.45, 0.25, highland));
    let k = 0.004;
    let hh = clamp(0.5 + 0.5 * (lowered - floor_h) / k, 0.0, 1.0);
    land = mix(floor_h, lowered, hh) + k * hh * (1.0 - hh);
    // The channel itself, just below the sea level so it holds water, with shallow banks.
    let carve = rv.x * (1.0 - smoothstep(0.1, 0.25, land));
    land = mix(land, -0.002, carve);

    // Lakes: the depressions of the relief, filled up to where they spill over (from the
    // drainage). Wherever the ground lies below that surface it is under water, so the
    // shores follow the fine relief.
    let lake_s = rv4.z;
    let lake_w = rv4.w * has_sea;
    if (lake_s > 0.0 && lake_w > 0.0) {
        // Under water the river channels are drowned: the lake floor is the ground itself.
        let above = land0 - lake_s;
        if (above < 0.0 && lake_w > 0.5) {
            land = above - 0.001;
        } else {
            // The ground around eases down to the shore instead of stepping off a cliff.
            land = land - lake_s * (1.0 - smoothstep(0.0, 0.02, max(above, 0.0))) * smoothstep(0.0, 0.5, lake_w);
        }
    }
    // Shield volcanoes and rift canyons.
    land += volc;
    let canyons = g.v[19].z;
    let broken = g.v[33].w;
    if (canyons > 0.0 && broken > 0.0) {
        let cut = rift_canyons(dir, canyons, 1.6 / g.v[0].w).h * inland;
        // A dry floor stays above the sea.
        land = max(land + cut, mix(-1e3, min(land, 0.004), has_sea));
    } else if (canyons > 0.0) {
        land -= canyon_depth(dir, q, canyons) * inland * min(land * 8.0 + 0.3, 1.0);
    }

    // Dry worlds: dune seas in the low basins, crests across a prevailing wind.
    // Icy shells: double ridges stand up from the plains, chaos blocks are tilted rafts.
    let ice_fr = g.v[20].w;
    if (ice_fr > 0.0 && g.v[19].x <= 0.0 && broken > 0.0) {
        let texel = 1.6 / g.v[0].w;
        if (broken > 1.5) {
            land += ice_breaks(dir, ice_fr, texel).h;
        } else {
            land = max(land + rock_faults(dir, ice_fr, texel).h, mix(-1e3, min(land, 0.004), has_sea));
        }
    } else if (ice_fr > 0.0 && g.v[19].x <= 0.0) {
        let li = ice_lineae(dir, ice_fr, 1.6 / g.v[0].w);
        land += li.ridge * 0.016 + li.margin * 0.002 - li.centre * li.ridge * 0.006;
    }
    let dry = (1.0 - has_sea) * (1.0 - min(craters * 1.5, 1.0)) * (1.0 - min(g.v[20].w * 2.0, 1.0)) * (1.0 - min(g.v[14].w * 1.5, 1.0));
    if (dry > 0.0) {
        let erg = smoothstep(0.2, -0.1, belt_n) * smoothstep(0.3, 0.5, fbm(dir * 3.0 + s2.zyx, 4, 2.0, 0.5) * 0.5 + 0.5);
        // Crests run across one wind direction, bent gently (strong bending reads as contour lines).
        let bend = fbm(dir * 9.0 + s2, 4, 2.0, 0.5) * 1.3;
        let t = dot(dir * 80.0, normalize(vec3f(0.8, 0.25, 0.55))) + bend;
        let f = fract(t);
        // Long gentle windward slope, short steep lee face.
        let dune = smoothstep(0.0, 0.8, f) * (1.0 - smoothstep(0.8, 1.0, f));
        let fine = fract(t * 3.7 + bend * 0.5);
        let ripples = smoothstep(0.0, 0.8, fine) * (1.0 - smoothstep(0.8, 1.0, fine));
        // Crest height varies along the crest, so dunes break into chains instead of endless lines.
        let chain = smoothstep(-0.3, 0.4, snoise(dir * 40.0 + s2.yzx));
        land += (dune * 0.045 * chain + ripples * 0.005) * erg * dry * inland;
    }
    // Irregular bodies: big lobes and dents bend the whole body out of round.
    let shape = g.v[19].w * (1.0 - has_sea);
    if (shape > 0.0) {
        let lobes = fbm(dir * 0.9 + s2 * 0.3, 3, 2.0, 0.5) * 1.4 + snoise(dir * 2.3 + s2.zxy) * 0.25;
        land += shape * 0.42 * clamp(lobes, -1.0, 1.0);
    }
    // A dry world has no sea level to fall under: deep craters must not fill with liquid.
    land += (1.0 - has_sea) * 0.5;

    return level + land;
}

// Erosion (gradient-aware Gabor noise). Within blobs around jittered points, stripes run
// down the slope `g`; blended, they make gullies parallel to the flow with ridges (spurs)
// between them. Returns the height (x, about -1..1) and its gradient (yzw), so the next,
// finer octave can follow the slopes this one carved: gullies branch into tributaries.
fn gullies(p: vec3f, n: vec3f, g: vec3f) -> vec4f {
    let sl = length(g);
    var down = normalize(cross(n, vec3f(0.31, 0.83, 0.47)));
    if (sl > 1e-6) { down = g / sl; }
    let across = normalize(cross(n, down));
    let cell = floor(p - 0.5);
    var h = 0.0;
    var grad = vec3f(0.0);
    var wsum = 0.0;
    for (var k = 0; k < 8; k++) {
        let o = vec3f(f32(k & 1), f32((k >> 1) & 1), f32((k >> 2) & 1));
        let c = cell + o;
        let cp = c + 0.25 + 0.5 * hash33(c);
        let d = p - cp;
        let w = exp(-dot(d, d) * 2.0);
        let ph = dot(d, across) * 6.2831853;
        h += w * cos(ph);
        grad += w * -sin(ph) * across * 6.2831853;
        wsum += w;
    }
    return vec4f(h, grad) / max(wsum, 1e-6);
}

// Erosion of a relief whose slope (gradient, per unit of p) is `g0`: octaves of gullies, each
// following the slopes left by the ones before. `amount` scales it; the result is a height
// offset in the units of the relief, strongest on steep ground.
fn erosion(p: vec3f, n: vec3f, g0: vec3f, octaves: f32) -> f32 {
    var g = g0 - n * dot(g0, n);
    let steep = smoothstep(0.005, 0.06, length(g));
    var h = 0.0;
    var amp = 1.0;
    var freq = 1.0;
    let count = i32(ceil(octaves));
    for (var i = 0; i < count; i++) {
        let fade = clamp(octaves - f32(i), 0.0, 1.0);
        let e = gullies(p * freq + octave_shift(i) * 5.1, n, g);
        h += e.x * amp * fade;
        // The carved slopes steer the next octave (its gradient in units of p).
        g += (e.yzw - n * dot(e.yzw, n)) * amp * freq * 0.5 * fade;
        amp *= 0.45;
        freq *= 2.2;
    }
    return h * steep;
}

// Eroded relief, 0..~1: |noise| per octave gives sharp creases (valleys) between rounded
// spurs, and each octave is damped in the creases of the ones above, as erosion would.
fn eroded(p: vec3f, octaves: f32) -> f32 {
    if (octaves <= 0.0) { return 0.0; }
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    var weight = 1.0;
    let n = i32(ceil(octaves));
    for (var i = 0; i < n; i++) {
        let w = clamp(octaves - f32(i), 0.0, 1.0);
        let v = abs(snoise(p * freq + octave_shift(i) * 3.7));
        sum += w * amp * v * weight;
        norm += amp;
        weight = clamp(0.35 + v * 1.3, 0.0, 1.0);
        amp *= 0.5;
        freq *= 2.1;
    }
    return sum / max(norm, 1e-6) * 2.0;
}

// ---------------------------------------------------------------- craters

fn hash33(p: vec3f) -> vec3f {
    var q = fract(p * vec3f(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

// One crater: bowl, raised rim, ejecta apron fading outwards. x = distance / radius.
fn crater_profile(x: f32) -> f32 {
    let bowl = select(0.0, (x * x - 1.0) * 0.9, x < 1.0);
    // Flat floor in the middle of the bigger bowls.
    let floor = select(0.0, 0.25 * (1.0 - smoothstep(0.0, 0.45, x)), x < 1.0);
    // (pow() of a negative base is NaN in WGSL: square by hand.)
    let t = (x - 1.0) / 0.22;
    let rim = exp(-t * t) * 0.35;
    let apron = select(0.0, 0.12 * exp(-(x - 1.0) * 2.5), x > 1.0);
    return bowl + floor + rim + apron;
}

// Craters of one size class: jittered centres on a 3D lattice, a few cells empty.
fn crater_layer(p: vec3f, density: f32, salt: f32) -> f32 {
    let cell = floor(p);
    var h = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = cell + o;
        let r = hash33(c + salt);
        if (r.x > density) { continue; }
        let centre = c + 0.2 + 0.6 * hash33(c + salt + 17.0);
        // Many small, few large: radius skewed towards the low end.
        let radius = mix(0.12, 0.48, r.y * r.y);
        let x = length(p - centre) / radius;
        if (x > 2.5) { continue; }
        // Older craters are shallower and softened.
        let depth = radius * mix(0.35, 1.0, r.z);
        h += crater_profile(x) * depth;
    }
    return h;
}

// Several size classes, each limited to what the field resolution can show.
fn crater_field(dir: vec3f) -> f32 {
    let s2 = g.v[5].xyz;
    let mf = max_freq();
    var h = 0.0;
    var scale = 5.0;
    var amp = 0.75;
    for (var i = 0; i < 5; i++) {
        // A crater spans about 1/(2 * scale * radius): skip classes smaller than a few texels.
        let fade = 1.0 - smoothstep(mf * 0.25, mf * 0.5, scale);
        if (fade <= 0.0) { break; }
        // Small craters are much more numerous.
        let density = mix(0.25, 0.7, f32(i) / 4.0);
        h += crater_layer(dir * scale + s2 * (1.0 + f32(i)), density, f32(i) * 13.1) * amp / scale * 5.0 * fade;
        scale *= 2.2;
        amp *= 0.62;
    }
    return h;
}

// ---------------------------------------------------------------- volcanoes, canyons

// Shield volcanoes: wide, low cones (flanks a few degrees steep) with a summit caldera,
// radial lava ridges down the flanks. A handful of large ones, more small ones.
fn volcano_field(dir: vec3f, amount: f32) -> f32 {
    let s2 = g.v[5].xyz;
    var h = 0.0;
    let count = volcano_count(amount);
    for (var i = 0; i < count; i++) {
        let site = volcano_site(i);
        let c = site.xyz;
        let size = site.w;
        let r2 = hash33(s2 * 0.43 + vec3f(1.9, f32(i) * 7.7, 4.1));
        let ang = acos(clamp(dot(dir, c), -1.0, 1.0));
        // Irregular outline: flows pile up more on some sides.
        let east = normalize(cross(vec3f(0.0, 1.0, 0.0), c) + vec3f(1e-4, 0.0, 0.0));
        let north = cross(c, east);
        let az = atan2(dot(dir, north), dot(dir, east));
        let lobes = 1.0 + 0.13 * snoise(vec3f(cos(az) * 0.7, sin(az) * 0.7, 0.0) + r2 * 7.0);
        let x = ang / (size * lobes);
        if (x > 1.8) { continue; }
        // Height: large shields rise highest (Olympus Mons), small cones a few km.
        // In raw height units, about 20 km each on an Earth-sized world.
        let big = smoothstep(0.04, 0.22, size);
        let peak = mix(0.07, 0.5, big) * mix(0.6, 1.0, r2.y);
        // Two kinds: broad convex shields (basaltic) and steep concave stratovolcanoes.
        let shield = step(0.45, r2.z) * 1.0 + big * 0.5;
        let xs = clamp(x, 0.0, 1.0);
        let dome = pow(max(1.0 - xs * xs, 0.0), 1.3);
        let strato = pow(max(1.0 - xs, 0.0), 2.3);
        var cone = mix(strato, dome, clamp(shield, 0.0, 1.0));
        // A low apron of old flows spreading beyond the foot.
        cone += 0.06 * (1.0 - smoothstep(0.7, 1.8, x));
        // Flanks: lava tubes and gullies running down, a few per side, not a starburst.
        // Branching ravines: folded noise stretched down the slope, so they run downhill,
        // merge and fork instead of radiating like spokes.
        // Gullies run down the slope and bend as they go; smooth, so they read as relief
        // rather than drawn lines.
        let bend = 0.3 * snoise(vec3f(x * 0.9, r2.z * 7.0, r2.x * 7.0));
        let gq = vec3f(cos(az + bend) * 7.0, sin(az + bend) * 7.0, x * 0.7) + r2 * 10.0;
        let gull = snoise(gq) * 0.7 + snoise(gq * 2.1) * 0.3;
        cone *= 1.0 + 0.04 * gull * smoothstep(0.15, 0.5, x) * (1.0 - smoothstep(0.8, 1.2, x));
        // Summit caldera: a flat-floored pit with a sharp rim, nested collapses on shields.
        let cal = mix(0.08, 0.2, r2.x) * mix(0.7, 1.0, clamp(shield, 0.0, 1.0));
        let pit = (1.0 - smoothstep(cal * 0.8, cal, x)) * 0.22;
        let pit2 = (1.0 - smoothstep(cal * 0.35, cal * 0.45, length(vec2f(x * cos(az) - cal * 0.3, x * sin(az))))) * 0.08;
        let rim = exp(-pow((x - cal) / 0.05, 2.0)) * 0.03;
        h = max(h, (cone - pit - pit2 + rim) * peak);
    }
    return h;
}

fn volcano_count(amount: f32) -> i32 {
    return 3 + i32(amount * 22.0);
}

// Centre (xyz) and angular radius (w) of volcano i: mostly small, sometimes a giant.
fn volcano_site(i: i32) -> vec4f {
    let s2 = g.v[5].xyz;
    let r = hash33(s2 * 0.71 + vec3f(f32(i) * 5.31, 2.7, f32(i) * 1.13));
    let z = r.x * 2.0 - 1.0;
    let a = r.y * 6.2831853;
    let c = vec3f(sqrt(1.0 - z * z) * cos(a), z, sqrt(1.0 - z * z) * sin(a));
    return vec4f(c, mix(0.035, 0.22, pow(r.z, 1.8)));
}

// Volcanic deposits for colouring: x = caldera (0..1), y = halo of fallen ash and sulphur
// around each vent (0..1), z = which tint the halo takes (0..1).
fn volcanic_deposits(d: vec3f, amount: f32) -> vec3f {
    let s2 = g.v[5].xyz;
    var out = vec3f(0.0);
    let count = volcano_count(amount);
    for (var i = 0; i < count; i++) {
        let site = volcano_site(i);
        // Deposits spread far beyond the cone: plumes reach hundreds of km.
        let x = acos(clamp(dot(d, site.xyz), -1.0, 1.0)) / (max(site.w, 0.05) * 1.6);
        if (x > 3.2) { continue; }
        let r2 = hash33(s2 * 0.43 + vec3f(1.9, f32(i) * 7.7, 4.1));
        let cal = 0.12 + 0.08 * r2.x;
        // Halos are ragged rings, not discs: plumes fall back unevenly.
        let rag = snoise(d * 60.0 + r2 * 9.0) * 0.35;
        let halo = exp(-pow2((x - 1.1 - rag) / 0.8)) * mix(0.5, 1.0, r2.z);
        if (halo > out.y) { out.y = halo; out.z = r2.y; }
        // Dark patera: an irregular pit of fresh lava, larger than the caldera rim.
        // Sized like the summit caldera of the relief (x here is in units of 1.6 radii).
        let pat = cal * 0.7 * (1.0 + snoise(d * 25.0 + r2 * 7.0) * 0.3);
        out.x = max(out.x, 1.0 - smoothstep(pat * 0.8, pat, x));
    }
    return out;
}

// ---------------------------------------------------------------- molten worlds
//
// Volcanic and molten surfaces are described by a heat field (0..1) stored in the material
// texture; the renderer turns it into black-body light (dull red for warm crust, orange to
// yellow for fresh lava), so the colours of the glow always follow its temperature.

// Branching crack network of a cooling crust: borders of warped cells, then finer
// generations of cracks between them, as many as the resolution can show: zooming in keeps
// revealing smaller cracks, ragged edges and the texture of the plates. 0..1. `texel` is the
// size of a texel in the same units as p.
fn crack_net(p: vec3f, texel: f32) -> f32 {
    // Crust plates: borders of a strongly warped cellular pattern, so the plates are
    // irregular polygons with bent sides; cracks open and close along their length. The finer
    // warps make even the big cracks ragged at close range.
    let w = vec3f(snoise(p * 0.5), snoise(p * 0.5 + vec3f(5.2, 1.3, 7.1)), snoise(p * 0.5 + vec3f(9.4, 3.8, 0.6))) * 0.45
          + vec3f(snoise(p * 1.7 + vec3f(2.2)), snoise(p * 1.7 + vec3f(6.6)), snoise(p * 1.7 + vec3f(4.4))) * 0.12
          + vec3f(snoise(p * 5.5 + vec3f(1.1)), snoise(p * 5.5 + vec3f(3.9)), snoise(p * 5.5 + vec3f(8.2))) * 0.035
          + vec3f(snoise(p * 17.0 + vec3f(2.6)), snoise(p * 17.0 + vec3f(7.3)), snoise(p * 17.0 + vec3f(0.4))) * 0.011;
    let q = p + w;
    var c = 0.0;
    var f = 1.0;
    var amp = 1.0;
    for (var i = 0; i < 6; i++) {
        let fi = f32(i);
        let px = texel * f;
        // Real cracks are narrow beside their plates: thin lines up close; from afar the
        // one-texel minimum below keeps them visible.
        let base_w = mix(0.008, 0.03, pow(snoise(q * f * 0.7 + vec3f(1.0, fi, 3.0)) * 0.5 + 0.5, 1.5)) / (1.0 + fi * 0.4);
        // Finer generations fade in only while a texel can still hold them.
        var vis = 1.0;
        if (i >= 2) {
            vis = smoothstep(0.7, 2.0, base_w / max(px, 1e-9));
            if (vis <= 0.0) { break; }
        }
        // Ragged edges: the crack's width and its border wander at its own scale.
        let jag = snoise(q * f * 6.0 + vec3f(fi * 3.1, 0.7, 2.2));
        let b = cell_border(q * f + vec3f(fi * 13.1, 2.7, 5.3)) + jag * base_w * 0.3;
        var wd = base_w * (0.65 + 0.7 * (snoise(q * f * 2.3 + vec3f(fi, 5.0, 1.0)) * 0.5 + 0.5));
        if (i < 2) { wd = max(wd, px * 1.5); }
        let gap = smoothstep(-0.45 + min(fi, 2.0) * 0.25, 0.1 + min(fi, 2.0) * 0.2, snoise(q * f * 0.45 + vec3f(8.0, fi, 2.0)));
        // Crisp walls, hottest along the middle; a faint warm margin around.
        let seam = (1.0 - smoothstep(wd * 0.6, wd, b)) * (0.8 + 0.2 * (1.0 - smoothstep(0.0, wd, b)));
        let halo = (1.0 - smoothstep(wd, wd * 3.0, b)) * 0.22;
        c = max(c, max(seam, halo) * amp * gap * vis);
        f *= 2.9;
        amp *= select(0.55, 0.62, i >= 1);
    }
    return c;
}

// Long eruptive fissures across the crust: a few rifts that open and close along their
// length. x = glowing seam, y = dark fresh lava spread on both sides.
fn rift_fissures(d: vec3f, amount: f32, texel: f32) -> vec2f {
    let s2 = g.v[5].xyz;
    // A broken network of long fractures: borders of large, warped cells, only a few
    // stretches of which erupt.
    let p0 = d * 2.6 + s2.yzx;
    let p = p0 + vec3f(snoise(p0 * 0.6), snoise(p0 * 0.6 + vec3f(4.0)), snoise(p0 * 0.6 + vec3f(9.0))) * 0.5
              + vec3f(snoise(p0 * 2.5), snoise(p0 * 2.5 + vec3f(3.0)), snoise(p0 * 2.5 + vec3f(7.0))) * 0.06;
    // Ragged at every scale the resolution shows.
    let b = cell_border(p) + snoise(p * 25.0) * 0.006 + snoise(p * 80.0) * 0.0025 + snoise(p * 250.0) * 0.001;
    let wd = max(0.025, texel * 2.6 * 1.5) * (0.7 + 0.6 * (snoise(p * 7.0 + vec3f(2.0)) * 0.5 + 0.5));
    let open = smoothstep(0.62 - amount * 0.35, 0.78 - amount * 0.3, snoise(p * 0.9 + vec3f(4.4, 0.0, 1.0)) * 0.5 + 0.5);
    let spread = (1.0 - smoothstep(wd, wd * 6.0, b)) * open;
    // The incandescent fissure itself is narrow, with crisp walls, as narrow as the texels
    // allow: from afar it fills the rift band, up close it is a thin line inside it.
    let core_w = max(wd * 0.22, texel * 2.6 * 1.2);
    let core = 1.0 - smoothstep(core_w * 0.55, core_w, b);
    // The band is still hot under a thin crust, dull red; and the ground split open beside
    // it carries a fringe of smaller glowing cracks.
    let band = (1.0 - smoothstep(wd * 0.5, wd, b)) * 0.35;
    let fringe = crack_net(d * 60.0 + s2.zxy, texel * 60.0) * (1.0 - smoothstep(wd * 0.3, wd * 4.0, b));
    let seam = max(max(core, band), fringe * 0.75) * open;
    return vec2f(seam, spread);
}

// Lava flows running down from each volcano: tongues spreading radially from the vent,
// fresh and hot near it, cooling (and darkening) as they run out. x = heat, y = fresh flow.
fn volcano_flows(d: vec3f, amount: f32) -> vec2f {
    let s2 = g.v[5].xyz;
    var heat = 0.0;
    var fresh = 0.0;
    let count = volcano_count(amount);
    for (var i = 0; i < count; i++) {
        let site = volcano_site(i);
        let c = site.xyz;
        let x = acos(clamp(dot(d, c), -1.0, 1.0)) / max(site.w, 0.03);
        if (x > 3.0) { continue; }
        let r2 = hash33(s2 * 0.43 + vec3f(1.9, f32(i) * 7.7, 4.1));
        // Not every volcano is erupting.
        let erupting = smoothstep(0.25, 0.45, r2.z);
        let east = normalize(cross(vec3f(0.0, 1.0, 0.0), c) + vec3f(1e-4, 0.0, 0.0));
        let north = cross(c, east);
        let az = atan2(dot(d, north), dot(d, east));
        // A few tongues winding down the cone, in the directions the last eruptions took
        // (not all round the vent), each with its own length.
        let wander = snoise(vec3f(x * 2.5, r2.x * 9.0, r2.y * 9.0)) * 0.5;
        let tq = vec3f(cos(az + wander) * 1.6, sin(az + wander) * 1.6, x * 0.6) + r2 * 11.0;
        var tongue = 1.0 - abs(snoise(tq + vec3f(snoise(tq * 2.5) * 0.3)));
        // Ragged margins and a braided channel at close range.
        tongue += (snoise(d * 700.0 + r2 * 30.0) * 0.012 + snoise(d * 2100.0 + r2 * 40.0) * 0.005 + snoise(d * 6000.0 + r2 * 50.0) * 0.002);
        let sector = smoothstep(-0.1, 0.45, snoise(vec3f(cos(az), sin(az), 0.0) * 0.9 + r2 * 5.0 + vec3f(3.0)));
        let reach = mix(0.7, 1.5, r2.x) * mix(0.75, 1.15, snoise(vec3f(cos(az) * 2.0, sin(az) * 2.0, 1.0) + r2 * 3.0) * 0.5 + 0.5);
        let along = smoothstep(0.1, 0.2, x) * (1.0 - smoothstep(reach * 0.85, reach, x));
        let t = smoothstep(0.15, reach, x);
        // The flow field: fresh black lava, widening down the slope.
        let width = mix(0.84, 0.7, t);
        let field = smoothstep(width - 0.06, width + 0.03, tongue) * along * sector;
        fresh = max(fresh, field);
        // Its feeding channel: a narrow incandescent river down the middle, white-hot at the
        // vent, orange further down, crusting over before the end.
        let braid = 1.0 - 0.6 * smoothstep(0.3, 0.7, snoise(d * 1500.0 + r2 * 13.0)) * smoothstep(0.95, 0.975, tongue);
        let core = smoothstep(0.915, 0.965, tongue) * along * sector * (1.0 - smoothstep(0.55, 0.9, t)) * braid;
        // Cooling crust over the flow, its cracks still glowing.
        let cracks = crack_net(d * 90.0 + r2 * 20.0, 2.0 / g.v[0].w * 90.0) * field;
        // The flow front, still hot where the lava keeps advancing.
        let front = smoothstep(reach * 0.7, reach * 0.85, x) * (1.0 - smoothstep(reach * 0.85, reach, x)) * field;
        heat = max(heat, erupting * max(max(core * mix(1.0, 0.7, t), cracks * mix(0.7, 0.4, t)), front * 0.6));
    }
    return vec2f(heat, fresh);
}

// Cellular noise: distance to the nearest cell border (F2 - F1), for crust plates.
fn cell_border(p: vec3f) -> f32 {
    let cell = floor(p);
    var f1 = 9.0;
    var f2 = 9.0;
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = cell + o;
        let q = c + hash33(c);
        let dd = length(p - q);
        if (dd < f1) { f2 = f1; f1 = dd; } else if (dd < f2) { f2 = dd; }
    }
    return f2 - f1;
}

// Voronoi cells with identity: x = distance to the border (F2 - F1), yz = hash of the
// nearest cell (to give each cell its own presence, age, tint).
fn cells_id(p: vec3f) -> vec3f {
    let cell = floor(p);
    var f1 = 9.0;
    var f2 = 9.0;
    var id = vec3f(0.0);
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = cell + o;
        let h = hash33(c);
        let dd = length(p - (c + h));
        if (dd < f1) { f2 = f1; f1 = dd; id = h; } else if (dd < f2) { f2 = dd; }
    }
    return vec3f(f2 - f1, hash33(id * 17.3 + vec3f(3.1)).xy);
}

// Rough climate temperature from latitude (or the star, on locked worlds), without the
// altitude and noise terms: used by the relief, which has no full climate.
fn rough_temp(d: vec3f) -> f32 {
    let t_lat = mix(g.v[4].x, g.v[4].y, pow(abs(d.y), 1.4));
    let t_tidal = mix(g.v[4].y, g.v[4].x, pow(clamp(dot(d, g.v[24].xyz) * 0.5 + 0.5, 0.0, 1.0), 1.6));
    return mix(t_lat, t_tidal, g.v[24].w);
}

// Leads in pack ice: long, nearly straight cracks in random directions that cross one
// another, each tapering to its ends. p in cell units, w the half-width in cell units.
fn lead_lines(p: vec3f, w: f32, share: f32) -> f32 {
    let cell = floor(p);
    var m = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let c = cell + o;
        let h = hash33(c);
        let h2 = hash33(c + vec3f(17.0, 5.0, 11.0));
        // Only some cells hold a lead.
        if (h2.z > share) { continue; }
        let ctr = c + h;
        let nrm = normalize(h2 - 0.5 + vec3f(1e-3));
        let rel = p - ctr;
        let dist = abs(dot(rel, nrm));
        let along = length(rel - nrm * dot(rel, nrm));
        let len = 0.5 + 0.9 * h.x;
        let taper = 1.0 - smoothstep(0.0, len, along);
        let wd = w * (0.4 + 0.8 * h.y) * (0.3 + 0.7 * taper);
        m = max(m, (1.0 - smoothstep(wd * 0.4, wd, dist)) * step(along, len));
    }
    return m;
}

// Sea ice over open water `water`: returns the colour (rgb) and the ice fraction (a).
// `conc` is the climatic ice concentration (0 open sea .. 1 closed pack), `depth` the sea
// depth (fast ice clings to the shores). The pack is broken into floes whose size grows
// towards its heart, crossed by a network of leads (open or refreezing cracks); its margin
// frays into floes and brash streaks swirled by ocean eddies.
fn sea_ice(d: vec3f, conc_in: f32, depth: f32, water: vec3f, snow: vec3f, texel: f32) -> vec4f {
    let s2 = g.v[5].xyz;
    // Fast ice: shallow coastal water freezes solid first.
    let fast = (1.0 - smoothstep(0.004, 0.03, depth)) * smoothstep(0.15, 0.6, conc_in);
    var conc = max(conc_in, fast);
    // Marginal ice zone: eddies wind the margin into filaments and swirls.
    let ew = vec3f(snoise(d * 14.0 + s2), snoise(d * 14.0 + s2.yzx + vec3f(3.3)), snoise(d * 14.0 + s2.zxy + vec3f(7.7)));
    let eddy = fbm(d * 32.0 + ew * 0.6 + s2.zyx, 4, 2.1, 0.55);
    let margin = conc * (1.0 - conc) * 4.0;
    conc = clamp(conc + eddy * 0.55 * margin, 0.0, 1.0);
    if (conc <= 0.01) { return vec4f(water, 0.0); }

    // Floes: big plates in the pack, small ones at the margin. Warped so their sides bend.
    let fw = vec3f(snoise(d * 40.0 + s2.yxz), snoise(d * 40.0 + s2.zyx + vec3f(1.7)), snoise(d * 40.0 + s2.xzy + vec3f(5.9))) * 0.012;
    let fq = d + fw;
    let big = cells_id(fq * mix(260.0, 70.0, smoothstep(0.5, 1.0, conc)) + s2);
    let small = cells_id(fq * 420.0 + s2.zxy);
    // A floe is there if its draw falls under the local concentration; gaps between floes
    // widen as the ice thins out.
    // In the closed pack the floes are pressed together: their seams nearly vanish.
    let gap_b = mix(0.16, 0.0, smoothstep(0.3, 0.95, conc));
    let floe_b = step(big.y, conc * 1.08) * mix(1.0, smoothstep(gap_b, gap_b + max(0.05, texel * 260.0), big.x), smoothstep(0.0, 0.01, gap_b));
    let gap_s = mix(0.25, 0.06, conc);
    let floe_s = step(small.y, conc * conc * 0.9) * smoothstep(gap_s, gap_s + max(0.08, texel * 420.0), small.x);
    var ice = max(floe_b, floe_s * 0.9);
    // Below the floe scale (texels larger than the floes), the concentration itself.
    let resolved = 1.0 - smoothstep(1.0 / 400.0, 1.0 / 150.0, texel);
    ice = mix(conc, ice, resolved);
    ice = max(ice, fast);

    // Leads: long sinuous cracks through the pack (zero-lines of a warped noise, cut into
    // stretches), at two scales; open water or thin new ice.
    let lw = vec3f(snoise(d * 6.0 + s2.zxy), snoise(d * 6.0 + s2 + vec3f(2.2)), snoise(d * 6.0 + s2.yzx + vec3f(6.4))) * 0.06;
    let wl1 = max(0.035, texel * 6.0 * 1.5);
    let wl2 = max(0.04, texel * 18.0 * 1.5);
    let lead = max(lead_lines((d + lw * 0.3) * 6.0 + s2.yzx + vec3f(11.0), wl1, 0.22),
                   lead_lines((d + lw * 0.15) * 18.0 + s2.xzy + vec3f(23.0), wl2, 0.1) * 0.6)
        * smoothstep(0.55, 0.9, conc) * (1.0 - fast);
    let l1 = vec3f(0.0, 0.0, snoise(d * 8.0 + s2.zxy) * 0.5 + 0.5);
    // Some leads stay open, most have refrozen into dark grey nilas.
    let open_lead = smoothstep(0.5, 0.6, l1.z) * lead;

    // Ice types: snow-covered old floes (white), younger grey-white ice, dark new ice.
    let age = mix(big.z, small.z, step(floe_b, 0.5));
    let old = snow * (0.9 + 0.08 * snoise(d * 600.0 + s2));
    // New ice is grey, not the blue of the water under it.
    let wg = vec3f(dot(water, vec3f(0.3, 0.5, 0.2)));
    let young = mix(snow, wg, 0.25);
    let nilas = mix(mix(wg, water, 0.3), snow, 0.3);
    // Floe by floe, a subtle difference in age and snow cover.
    var ice_col = mix(young, old, smoothstep(0.1, 0.6, age * 0.6 + conc * 0.5));
    // Brash and the thin ice in the margin are greyer.
    ice_col = mix(nilas, ice_col, smoothstep(0.2, 0.75, conc));
    // The floe mosaic of the pack shows in tone, its seams as faint pressure ridges, and
    // broad zones of looser or tighter ice.
    let pack = smoothstep(0.6, 0.95, conc) * resolved;
    ice_col *= 1.0 + pack * ((big.z - 0.5) * 0.22 - 0.12 * (1.0 - smoothstep(0.0, 0.05, big.x)));
    ice_col *= 1.0 - 0.12 * smoothstep(-0.2, 0.5, fbm(d * 12.0 + s2.zxy, 3, 2.0, 0.5)) * smoothstep(0.5, 1.0, conc);
    ice_col = mix(ice_col, snow * 0.97, fast * 0.8);
    ice_col = mix(ice_col, nilas, lead * 0.75 * (1.0 - open_lead));
    var frac = ice * (1.0 - open_lead);
    // Grease ice and slush tint the open water of the margin.
    let slush = mix(water, nilas, 0.35 * margin);
    return vec4f(mix(slush, ice_col, frac), frac);
}

// Molten crust: plates separated by glowing fissures at two scales, warped so the
// borders wander. 0..1.
fn crust_fissures(d: vec3f, amount: f32) -> f32 {
    let s2 = g.v[5].xyz;
    let w = vec3f(snoise(d * 4.0 + s2), snoise(d * 4.0 + s2.yzx), snoise(d * 4.0 + s2.zxy)) * 0.25;
    let texel = g.v[0].w;
    let big = cell_border((d + w * 0.25) * 5.0 + s2);
    let small = cell_border((d + w * 0.08) * 14.0 + s2.zxy);
    // Widths in cell units: never thinner than about a texel.
    let wb = max(0.05, 5.0 * 3.0 / texel);
    let ws = max(0.025, 14.0 * 1.5 / texel);
    let f_big = 1.0 - smoothstep(wb * 0.3, wb, big);
    let f_small = (1.0 - smoothstep(ws * 0.3, ws, small)) * smoothstep(0.2, 0.6, amount);
    return max(f_big, f_small * 0.35) * smoothstep(0.0, 0.3, amount);
}

// ---------------------------------------------------------------- icy crusts
//
// Fractured ice shells (Europa, Enceladus, icy dwarfs): lineae of very different widths,
// from hairline cracks to wide bands; double ridges with a central groove; chains of
// cycloidal arcs; reddish material seeping out along the margins; young lineae crisp and
// cutting across older, faded ones; the plains between finely striated; chaos regions where
// the shell broke into drifting blocks.

struct Lineae {
    // Raised double ridges (0..1), for the relief and the shading.
    ridge: f32,
    // Central groove of the ridges / bright stripe of the bands (0..1).
    centre: f32,
    // Dark (reddish) margins seeping out on both sides (0..1).
    margin: f32,
    // Freshness of the strongest linea here: 1 young and crisp, 0 old and faded.
    age: f32,
}

fn ice_lineae(d: vec3f, amount: f32, texel: f32) -> Lineae {
    let s2 = g.v[5].xyz;
    var out: Lineae;
    let n = 20 + i32(amount * 90.0);
    let wob = snoise(d * 5.0 + s2) * 0.02 + snoise(d * 16.0 + s2.zxy) * 0.006 + snoise(d * 45.0 + s2.yzx) * 0.0015;
    var best = 0.0;
    for (var i = 0; i < n; i++) {
        let h = hash33(s2 * 0.29 + vec3f(f32(i) * 3.91, 6.1, f32(i) * 0.77));
        let h2 = hash33(s2 * 0.83 + vec3f(2.3, f32(i) * 4.4, 9.9));
        let h3 = hash33(s2 * 0.57 + vec3f(f32(i) * 1.7, 3.3, 5.5));
        let z = h.x * 2.0 - 1.0;
        let a = h.y * 6.2831853;
        let nrm = vec3f(sqrt(1.0 - z * z) * cos(a), z, sqrt(1.0 - z * z) * sin(a));
        let zc = h2.x * 2.0 - 1.0;
        let ac = h2.y * 6.2831853;
        let cdir = vec3f(sqrt(1.0 - zc * zc) * cos(ac), zc, sqrt(1.0 - zc * zc) * sin(ac));
        let reach = mix(0.6, 2.2, h.z);
        let along = smoothstep(cos(reach), cos(reach * 0.75), dot(d, cdir));
        if (along <= 0.0) { continue; }
        var off = dot(d, nrm) + wob * (0.4 + h2.z);
        // Position along the great circle, for cycloids and gaps.
        let ua = normalize(cross(nrm, cdir) + vec3f(1e-5));
        let va = cross(nrm, ua);
        let t = atan2(dot(d, va), dot(d, ua));
        // A third of the lineae are chains of cusped arcs (cycloids, as on Europa).
        if (h3.x < 0.33) {
            let k = mix(10.0, 26.0, h3.y);
            off += mix(0.008, 0.025, h3.z) * (abs(sin(t * k)) - 0.63);
        }
        // Widths: many hairlines, a few wide bands (log-like spread).
        let wide = pow(h2.z, 1.8);
        // Ridges break up along their length.
        let seg = smoothstep(-0.55, 0.1, snoise(vec3f(t * 6.0, h3.y * 10.0, h3.z * 10.0)));
        // Bands taper to a point at their ends instead of stopping square.
        let taper = sqrt(clamp(along * seg, 0.0, 1.0));
        let w = max(mix(0.002, 0.035, wide) * mix(0.15, 1.0, taper), texel * 1.2);
        let x = abs(off) / w;
        if (x > 3.5 * 2.2) { continue; }
        let fresh = h3.z;
        let presence = along * seg;
        // Older lineae are faded; crossings blend instead of cutting one line off.
        let fade = presence * (0.35 + 0.65 * fresh);
        out.ridge = max(out.ridge, exp(-pow((x - 0.45) / 0.22, 2.0)) * (1.0 - wide * 0.7) * fade);
        out.centre = max(out.centre, exp(-pow(x / mix(0.14, 0.3, wide), 2.0)) * fade);
        // Band body with fairly crisp edges, and a faint diffuse stain beyond them.
        let edge = mix(1.0, 2.4, wide);
        let m = max(1.0 - smoothstep(edge * 0.8, edge, x), (1.0 - smoothstep(edge, edge * 2.2, x)) * 0.3) * fade;
        if (m > best) { best = m; out.age = fresh; }
        out.margin = max(out.margin, m);
    }
    return out;
}

// Fine striations of the ridged plains: dense families of tiny parallel ridges whose
// direction changes from region to region. 0..1, around 0.5.
fn ridged_plains(d: vec3f) -> f32 {
    let s2 = g.v[5].xyz;
    let region = snoise(d * 2.5 + s2.zyx);
    let ang = region * 2.2;
    let a1 = normalize(vec3f(cos(ang), 0.35, sin(ang)));
    let a2 = normalize(cross(a1, vec3f(0.3, 1.0, 0.2)));
    let bend = snoise(d * 7.0 + s2) * 2.0;
    let f1 = 1.0 - abs(sin(dot(d, a1) * 260.0 + bend));
    let f2 = 1.0 - abs(sin(dot(d, a2) * 210.0 + bend * 1.3));
    let mixr = smoothstep(-0.3, 0.3, snoise(d * 4.0 + s2.yzx));
    return mix(f1, f2, mixr) * smoothstep(-0.5, 0.2, snoise(d * 12.0 + s2.zxy)) * 0.5 + 0.25;
}

// Fractures: long arcs of great circles, wobbling slightly, crossing each other.
// Returns x = dark line (double ridge, 0..1), y = bright centre stripe (0..1).
fn fracture_lines(d: vec3f, amount: f32) -> vec2f {
    let s2 = g.v[5].xyz;
    let n = 10 + i32(amount * 50.0);
    let texel = 1.6 / g.v[0].w;
    var line = 0.0;
    var centre = 0.0;
    let wob = snoise(d * 6.0 + s2) * 0.03 + snoise(d * 18.0 + s2.zxy) * 0.008 + snoise(d * 50.0 + s2.yzx) * 0.002;
    for (var i = 0; i < n; i++) {
        let h = hash33(s2 * 0.29 + vec3f(f32(i) * 3.91, 6.1, f32(i) * 0.77));
        let h2 = hash33(s2 * 0.83 + vec3f(2.3, f32(i) * 4.4, 9.9));
        let z = h.x * 2.0 - 1.0;
        let a = h.y * 6.2831853;
        let nrm = vec3f(sqrt(1.0 - z * z) * cos(a), z, sqrt(1.0 - z * z) * sin(a));
        // Each fracture is an arc of the great circle, not a full ring.
        let zc = h2.x * 2.0 - 1.0;
        let ac = h2.y * 6.2831853;
        let centre_dir = vec3f(sqrt(1.0 - zc * zc) * cos(ac), zc, sqrt(1.0 - zc * zc) * sin(ac));
        let reach = mix(0.6, 1.6, h.z);
        let along = smoothstep(cos(reach), cos(reach * 0.8), dot(d, centre_dir));
        if (along <= 0.0) { continue; }
        let dist = abs(dot(d, nrm) + wob * (0.5 + h2.z));
        let w = max(mix(0.006, 0.022, h2.z * h2.z), texel * 1.5);
        // Double ridge: two dark bands with a lighter centre, as on Europa.
        line = max(line, (1.0 - smoothstep(w * 0.6, w, dist)) * along);
        centre = max(centre, (1.0 - smoothstep(0.0, w * 0.3, dist)) * along);
    }
    return vec2f(line, centre);
}

// Rift canyons: long branching troughs with steep walls and flat floors, following the
// zero-lines of a warped low-frequency noise (like Valles Marineris on a smaller scale).
fn canyon_depth(dir: vec3f, q: vec3f, amount: f32) -> f32 {
    let s2 = g.v[5].xyz;
    let w = vec3f(snoise(dir * 3.0 + s2), snoise(dir * 3.0 + s2.yzx + 4.0), snoise(dir * 3.0 + s2.zxy + 8.0));
    let n1 = snoise(dir * 2.2 + w * 0.35 + s2.zyx);
    let n2 = snoise(dir * 5.5 + w * 0.5 + s2.xzy + vec3f(3.3));
    // Only some stretches open into canyons.
    let open1 = smoothstep(0.0, 0.35, snoise(dir * 1.6 + s2 + vec3f(7.7)));
    let open2 = smoothstep(0.1, 0.45, snoise(dir * 3.1 + s2 + vec3f(1.1))) * 0.7;
    // Flat floor, steep walls, eroded wall tops.
    let wall = fbm(dir * 60.0 + s2, 3, 2.0, 0.5) * 0.02;
    // Wide flat floor, walls in two steps (a terrace), so the trough reads as a valley
    // and not a pen stroke.
    let a1 = abs(n1);
    let a2 = abs(n2);
    let c1 = 0.6 * (1.0 - smoothstep(0.14 + wall, 0.2 + wall, a1)) + 0.4 * (1.0 - smoothstep(0.2 + wall, 0.3 + wall, a1));
    let c2 = 0.6 * (1.0 - smoothstep(0.07 + wall, 0.11 + wall, a2)) + 0.4 * (1.0 - smoothstep(0.11 + wall, 0.16 + wall, a2));
    return max(c1 * open1, c2 * open2) * 0.05 * amount;
}

// Rivers: x = carve profile (1 on the channel, easing out over its banks; only its very
// centre ends up below the sea level and holds water), y = valley around it (0..1).
// The network itself is computed on the CPU by draining the relief to the sea (rivers.rs):
// here it is read back, bent into meanders at the scales its grid cannot hold, and shown at
// the widths the texels can carry (small tributaries appear as one zooms in).
fn rivers(dir: vec3f) -> vec4f {
    if (g.v[26].w < 0.5) { return vec4f(0.0); }
    let s2 = g.v[5].xyz;
    // Meanders: a smooth displacement of the lookup at three scales, so the river stays one
    // continuous line while it winds.
    let m1 = vec3f(snoise(dir * 70.0 + s2), snoise(dir * 70.0 + s2.yzx + vec3f(3.1)), snoise(dir * 70.0 + s2.zxy + vec3f(7.3)));
    let m2 = vec3f(snoise(dir * 210.0 + s2.zxy), snoise(dir * 210.0 + s2 + vec3f(1.9)), snoise(dir * 210.0 + s2.yzx + vec3f(5.5)));
    let m3 = vec3f(snoise(dir * 650.0 + s2.yzx), snoise(dir * 650.0 + s2.zxy + vec3f(4.2)), snoise(dir * 650.0 + s2 + vec3f(8.8)));
    let dd = normalize(dir + m1 * 0.0022 + m2 * 0.0008 + m3 * 0.00028);
    let raw = textureSampleLevel(river_tex, river_samp, dd, 0.0) / 100.0;
    // The lakes are read without the meanders.
    let lk = textureSampleLevel(lake_tex, river_samp, dir, 0.0).rg;
    let dist = length(raw.xyz);
    let hw = raw.w;
    if (hw <= 0.0) { return vec4f(0.0, 0.0, lk); }
    // Angular size of a texel.
    let texel = 1.5708 / g.v[0].w;
    // Rivers far narrower than a texel are left out; the others never get thinner than
    // about a texel, so they do not break into dashes.
    let vis = smoothstep(texel * 0.06, texel * 0.3, hw);
    let w = max(hw, texel * 0.6);
    // Shallow banks: the ground eases down to the water over about the river's own width.
    let channel = (1.0 - smoothstep(w * 0.6, w * 2.2 + texel * 0.8, dist)) * vis;
    let valley = (1.0 - smoothstep(w * 0.8, w * 12.0 + texel * 6.0 + 0.002, dist)) * smoothstep(texel * 0.02, texel * 0.2, hw);
    return vec4f(channel, valley, lk);
}

// ---------------------------------------------------------------- field layout
//
// Two layouts: the whole planet as six cube faces, or a local detail patch: one square
// texture on the tangent plane at the patch centre (gnomonic projection, as a cube face is).

fn is_patch() -> bool { return g.v[31].x > 0.5; }

fn field_size() -> u32 { return u32(select(g.v[0].w, g.v[31].y, is_patch())); }

fn field_dir(layer: u32, uv: vec2f) -> vec3f {
    if (is_patch()) {
        let ab = (uv * 2.0 - 1.0) * g.v[32].w;
        return normalize(g.v[32].xyz + g.v[33].xyz * ab.x + g.v[34].xyz * ab.y);
    }
    return face_dir(layer, uv);
}

// Inverse of field_dir: layer and texture coordinates of a direction.
fn field_uv(d: vec3f) -> vec3f {
    if (is_patch()) {
        let l = d / max(dot(d, g.v[32].xyz), 1e-4);
        let ab = vec2f(dot(l, g.v[33].xyz), dot(l, g.v[34].xyz)) / g.v[32].w;
        return vec3f(ab * 0.5 + 0.5, 0.0);
    }
    let a = abs(d);
    var face = 0u;
    var ab: vec2f;
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { face = 0u; ab = vec2f(-d.z, -d.y) / a.x; } else { face = 1u; ab = vec2f(d.z, -d.y) / a.x; }
    } else if (a.y >= a.z) {
        if (d.y > 0.0) { face = 2u; ab = vec2f(d.x, d.z) / a.y; } else { face = 3u; ab = vec2f(d.x, -d.z) / a.y; }
    } else {
        if (d.z > 0.0) { face = 4u; ab = vec2f(d.x, -d.y) / a.z; } else { face = 5u; ab = vec2f(-d.x, -d.y) / a.z; }
    }
    return vec3f(ab * 0.5 + 0.5, f32(face));
}

@compute @workgroup_size(8, 8, 1)
fn relief_main(@builtin(global_invocation_id) id0: vec3u) {
    // Fields can be generated in bands of rows, 35.x the first row of this one.
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let uv = (vec2f(id.xy) + 0.5) / f32(n);
    let d = field_dir(id.z, uv);
    textureStore(height_out, vec2i(id.xy), i32(id.z), vec4f(terrain_height(d), 0.0, 0.0, 1.0));
}

// ---------------------------------------------------------------- materials

@group(0) @binding(2) var height_in: texture_2d_array<f32>;
@group(0) @binding(3) var nearest: sampler;
@group(0) @binding(4) var surface_out: texture_storage_2d_array<rgba16float, write>;
@group(0) @binding(5) var albedo_out: texture_storage_2d_array<rgba16float, write>;
@group(0) @binding(6) var material_out: texture_storage_2d_array<rgba16float, write>;

fn height_at(d: vec3f) -> f32 {
    let f = field_uv(d);
    return textureSampleLevel(height_in, nearest, clamp(f.xy, vec2f(0.0), vec2f(1.0)), i32(f.z), 0.0).r;
}

// Surface point used for shading normals: land is lifted, liquid stays flat.
fn shading_point(d: vec3f) -> vec3f {
    let e = max(height_at(d) - g.v[3].x, 0.0);
    return d * (1.0 + e * g.v[2].w * g.v[3].w);
}

// ---------------------------------------------------------------- gas giants
//
// Built like the real ones: alternating light zones and dark belts of uneven widths,
// jet streams at their boundaries that shear everything along the flow, turbulence that
// tears the boundaries (Kelvin-Helmholtz), long-lived oval storms that swirl the flow
// around them, and polar regions where the bands dissolve into small cyclones.

const GAS_PI: f32 = 3.14159265;

// Weather map of a giant, written next to its colour for the volumetric clouds:
// cloud-top altitude in the shell (0..1) and cloud coverage (0..1).
var<private> gas_top: f32;
var<private> gas_cov: f32;

fn rot_y(p: vec3f, a: f32) -> vec3f {
    let c = cos(a);
    let s = sin(a);
    return vec3f(c * p.x - s * p.z, p.y, s * p.x + c * p.z);
}

// Storms, laid out on the CPU from the bands (weather.rs): white ovals (anticyclones) in the
// zones, dark barges (cyclones) in the belts, great storms in a southern tropical zone,
// convective plumes on the jets.
const OVAL: f32 = 0.0;
const BARGE: f32 = 1.0;
const GREAT: f32 = 2.0;
const PLUME: f32 = 4.0;

struct Storms {
    p: vec3f,       // sampling point after the flow around and inside the vortices
    core: f32,      // 0..1 inside a storm's oval
    kind: f32,      // kind of the storm whose core this is
    rad: f32,       // normalised radius in that storm (0 centre, 1 edge)
    collar: f32,    // ring of entrained band material around a core
    wake: f32,      // 0..1 turbulent wake downstream of a vortex
    streamer: f32,  // 0..1 bright streamer blown off a plume
    spiral: f32,    // -1..1 spiral cloud texture inside the core, wound by the vortex
}

fn pow2(x: f32) -> f32 { return x * x; }

// The flow of the bands around their storms. Each vortex is an obstacle in the zonal flow:
// outside it the band streamlines part and bend around it (potential flow past an
// ellipse, stream function y(1 - 1/r^2)), so the stripes visibly wrap around the oval;
// inside, the vortex turns faster towards its centre and winds what it trapped into a
// spiral. Downstream, on the side where the jet sweeps past, the flow breaks into a wake.
fn gas_storms(d: vec3f) -> Storms {
    var out: Storms;
    out.p = d;
    out.core = 0.0;
    out.kind = -1.0;
    out.rad = 2.0;
    out.collar = 0.0;
    out.wake = 0.0;
    out.streamer = 0.0;
    out.spiral = 0.0;
    let si = g.v[26].x;
    let n = i32(g.v[26].y);
    for (var i = 0; i < n; i++) {
        let s0 = g.storms[2 * i];
        let s1 = g.storms[2 * i + 1];
        let c = s0.xyz;
        let size = s0.w;
        let stretch = s1.x;
        let kind = s1.y;
        let spin = s1.z;
        let wake = s1.w;
        let ax = size * stretch;
        // How far its flow and wake reach, capped well short of a quarter turn: beyond that
        // the flat local frame below stops making sense.
        let reach = min(ax * (2.5 + abs(wake) * select(3.5, 14.0, kind == PLUME) * clamp(si, 0.3, 1.6)), 1.0);
        if (dot(d, c) < cos(reach)) { continue; }
        let east = normalize(cross(vec3f(0.0, 1.0, 0.0), c));
        let north = cross(c, east);
        let lx = dot(out.p, east) / ax;
        let ly = dot(out.p, north) / size;
        let r = length(vec2f(lx, ly));
        // Everything this storm does fades out before the cut-off: no seams.
        let reach_x = reach / ax;
        let fade = 1.0 - smoothstep(0.6 * reach_x, 0.95 * reach_x, r);

        // Wake: downstream along the jet, widening and fading with distance.
        let xw = lx * sign(wake);
        if (kind == PLUME) {
            // A streamer: a narrow tongue of fresh cloud, long, sheared thinner downstream.
            let tongue = smoothstep(-0.2, 0.6, xw) * exp(-max(xw, 0.0) / (2.0 + 10.0 * abs(wake) * si)) * exp(-pow2(ly / (0.7 + 0.04 * max(xw, 0.0))));
            out.streamer = max(out.streamer, tongue * fade * clamp(si, 0.0, 1.5));
        } else {
            let wk = smoothstep(0.7, 1.5, xw) * exp(-max(xw - 1.0, 0.0) / (0.6 + abs(wake) * 1.6 * si)) * exp(-pow2(ly / (0.9 + 0.22 * max(xw, 0.0))));
            out.wake = max(out.wake, wk * fade * clamp(abs(wake) * si * 1.4, 0.0, 1.0));
        }

        // Rotation: solid-ish in the core, faster towards the centre (a spiral), decaying fast
        // outside, where the vortex only drags a thin collar of band material around.
        var ang: f32;
        if (r < 1.0) {
            ang = spin * si * 3.2 * (1.2 - r * r * 0.7);
        } else {
            ang = spin * si * 1.6 * exp(-(r - 1.0) * 3.0) * fade;
        }
        if (kind == PLUME) { ang *= 0.3; }
        let ca = cos(ang);
        let sa = sin(ang);
        let nx = ca * lx - sa * ly;
        var ny = sa * lx + ca * ly;
        // Bands part around the obstacle. Cyclones are weaker obstacles than anticyclones.
        let strength = clamp(si, 0.0, 1.0) * select(1.0, 0.55, kind == BARGE) * select(1.0, 0.0, kind == PLUME);
        if (r >= 1.0) {
            ny = mix(ny, ny * (1.0 - fade / (r * r)), strength);
        } else {
            // Inside: it keeps the band it formed in, wound up, not the ones it parts.
            ny = mix(ny, ny * 0.25, strength);
        }
        out.p = normalize(out.p + east * (nx - lx) * ax + north * (ny - ly) * size);

        var core = 1.0 - smoothstep(0.7, 1.05, r);
        if (kind == BARGE) { core = 1.0 - smoothstep(0.45, 1.05, r); }
        if (core > out.core) {
            out.core = core;
            out.kind = kind;
            out.rad = r;
            // Cloud texture carried round by the vortex: noise in the rotated frame, wound
            // tighter towards the centre, so it reads as spiral arms.
            let wind = spin * si * 5.0 * (1.0 - r);
            let cw = cos(wind);
            let sw = sin(wind);
            let q = vec2f(cw * nx - sw * ny, sw * nx + cw * ny);
            out.spiral = snoise(vec3f(q * 2.2, f32(i) * 7.7)) * 0.6 + snoise(vec3f(q * 5.5, f32(i) * 3.1)) * 0.4;
        }
        if (kind != PLUME) {
            out.collar = max(out.collar, exp(-pow2((r - 1.1) / 0.14)) * select(0.6, 1.0, kind == GREAT));
        }
    }
    return out;
}

// Band coordinate (0 at the south pole, number of bands at the north) from the latitude,
// through the uneven band boundaries laid out on the CPU.
fn band_bound(i: i32) -> f32 { return g.bands[i / 4][i % 4]; }

fn band_coord(lat: f32, nb: i32) -> f32 {
    let t = clamp(lat / GAS_PI + 0.5, 0.0, 1.0);
    var lo = 0.0;
    for (var i = 0; i < nb; i++) {
        let hi = band_bound(i + 1);
        if (t < hi || i == nb - 1) {
            return f32(i) + clamp((t - lo) / max(hi - lo, 1e-5), 0.0, 1.0);
        }
        lo = hi;
    }
    return f32(nb);
}

// Colour of band k: zones (even) are light, belts (odd) dark, each with its own tint.
fn band_col(k: f32) -> vec3f {
    let h = hash33(vec3f(k * 1.37, 4.2, g.v[0].x));
    let zone = (i32(floor(k)) & 1) == 0;
    var c: vec3f;
    // Zones and belts borrow a little of each other's tint, so no two bands are the same.
    if (zone) {
        c = mix(mix(g.v[15].rgb, g.v[17].rgb, h.x), mix(g.v[16].rgb, g.v[18].rgb, h.y), h.z * 0.3);
    } else {
        c = mix(mix(g.v[16].rgb, g.v[18].rgb, h.x), mix(g.v[15].rgb, g.v[17].rgb, h.y), h.z * 0.25);
    }
    // Accent bands: now and then a band takes one of the accent tints, more or less strongly.
    let h2 = hash33(vec3f(k * 2.91, 7.7, g.v[0].y));
    let acc = mix(g.v[22].rgb, g.v[23].rgb, h2.x);
    let acc_amt = step(0.55, h2.y) * mix(0.25, 0.75, h2.z);
    c = mix(c, acc * select(0.75, 1.0, zone), acc_amt);
    return c * (0.88 + 0.24 * h.y);
}

fn luma(c: vec3f) -> f32 { return dot(c, vec3f(0.2126, 0.7152, 0.0722)); }

fn gas_color(d: vec3f) -> vec3f {
    let gp = g.v[14];
    let bands = clamp(g.v[26].z, 1.0, 64.0);
    let turb0 = gp.y;
    let s = g.v[0].xyz;
    let s2 = g.v[5].xyz;

    let st = gas_storms(d);
    var p = st.p;
    // The wake behind a vortex is where the flow breaks up: the bands are torn harder there.
    // Only the local displacement grows: the turbulence also sets how far the flow is
    // sheared round the planet, and varying that from place to place would slide whole
    // patterns against each other in a sharp seam.
    let turb = turb0;
    let turb_w = turb0 * (1.0 + 1.5 * st.wake);

    // Uneven band layout: the latitude goes through the band boundaries laid out with the
    // storms, so every storm sits in the band it was made for.
    let lat0 = asin(clamp(p.y, -1.0, 1.0));
    let nb = i32(bands);
    let bcoord = band_coord(lat0, nb);
    // Back to an equivalent latitude, which the flow below advects.
    let lat_b = (bcoord / f32(nb) - 0.5) * GAS_PI;
    var lat = lat_b + 0.04 * snoise(vec3f(lat0 * 2.5, s.x, s.y)) + 0.02 * snoise(vec3f(lat0 * 7.0, s.z, s.x));

    // Advection: a few passes of sheared noise push the flow north-south and east-west,
    // each pass reading where the previous one moved it. Boundaries curl into filaments and
    // waves (Kelvin-Helmholtz) instead of tearing like paper.
    let band_w = GAS_PI / bands;
    var f = 5.0;
    for (var i = 0; i < 4; i++) {
        let b_i = (lat / GAS_PI + 0.5) * bands;
        let jet_i = cos(GAS_PI * b_i);
        let q = rot_y(p, jet_i * turb * 0.9 / (1.0 + f32(i) * 0.7));
        let o = vec3f(f32(i) * 3.1, f32(i) * 1.7, f32(i) * 2.3);
        let n1 = snoise(vec3f(q.x * f, q.y * f * 4.0, q.z * f) + s2 + o);
        let n2 = snoise(vec3f(q.x * f, q.y * f * 4.0, q.z * f) + s2.zxy - o);
        let shear = 0.35 + 0.65 * jet_i * jet_i;
        lat += n1 * band_w * turb_w * 0.55 * shear / (1.0 + f32(i) * 0.9);
        p = rot_y(p, n2 * turb * 0.25 / (1.0 + f32(i)));
        f *= 2.3;
    }

    let b = (lat / GAS_PI + 0.5) * bands;
    let jet = cos(GAS_PI * b);
    let edge = jet * jet;

    // Fine turbulence for brightness, sheared along the flow.
    var tn = 0.0;
    var amp = 1.0;
    var norm = 0.0;
    f = 12.0;
    for (var i = 0; i < 4; i++) {
        let q = rot_y(p, jet * turb * 0.8 / (1.0 + f32(i) * 0.6));
        tn += amp * snoise(vec3f(q.x * f, q.y * f * 3.0, q.z * f) + s2.yzx + vec3f(f32(i) * 5.1));
        norm += amp;
        amp *= 0.55;
        f *= 2.1;
    }
    tn /= norm;

    let k = floor(b);
    let fr = fract(b);
    var col = band_col(k);
    // Wide, soft transitions between bands: real belts fade into the zones.
    col = mix(col, band_col(k - 1.0), 0.5 * (1.0 - smoothstep(0.0, 0.28, fr)));
    col = mix(col, band_col(k + 1.0), 0.5 * smoothstep(0.72, 1.0, fr));
    // Sub-bands: thinner stripes of tone inside each band, and belts darker at their edges.
    let sub_b = sin(b * GAS_PI * 3.0 + band_col(k).r * 9.0);
    col *= 0.94 + 0.07 * sub_b;
    if ((i32(k) & 1) == 1) { col *= 0.88 + 0.12 * sin(fr * GAS_PI); }

    // Marbling: broad light and dark patches carried by the same flow, so zones are not flat.
    let mq = rot_y(p, jet * turb * 0.6);
    let marble = fbm(vec3f(mq.x * 7.0, mq.y * 16.0, mq.z * 7.0) + s.yzx, 5, 2.1, 0.55);
    col *= 0.72 + 0.6 * (marble * 0.5 + 0.5);
    // Chroma marbling: the hue drifts towards the accents in patches carried by the flow,
    // keeping the brightness, so a band is never one flat colour.
    let cm = fbm(vec3f(mq.x * 5.0, mq.y * 12.0, mq.z * 5.0) + s2.yxz + vec3f(4.4), 4, 2.1, 0.55);
    let cm2 = fbm(vec3f(mq.x * 11.0, mq.y * 30.0, mq.z * 11.0) + s.zyx, 3, 2.1, 0.5);
    let tint = mix(g.v[22].rgb, g.v[23].rgb, smoothstep(-0.3, 0.3, cm2));
    let tinted = tint * (luma(col) / max(luma(tint), 1e-3));
    col = mix(col, tinted, smoothstep(0.05, 0.45, cm) * 0.45);

    // Bright convective puffs in the zones, dark streaks in the belts.
    let puff = smoothstep(0.25, 0.6, fbm(p * 30.0 + s2.zxy, 4, 2.2, 0.5) + tn * 0.3);
    if ((i32(k) & 1) == 0) { col = mix(col, max(g.v[15].rgb, g.v[17].rgb) * 1.1, puff * 0.35); }

    // Fine streaks along the flow inside each band.
    let sq = rot_y(p, jet * turb * 1.2);
    let lat_s = lat;
    let streak = snoise(vec3f(sq.x * 24.0, sq.y * 110.0, sq.z * 24.0) + s);
    let streak2 = snoise(vec3f(sq.x * 60.0, sq.y * 260.0, sq.z * 60.0) + s.zxy);
    col *= 0.92 + 0.08 * streak + 0.05 * streak2 + 0.12 * tn;

    // Dark festoons hanging off the equatorial zone's edges.
    let eq = 1.0 - smoothstep(0.1, 0.3, abs(lat_s));
    let fest = smoothstep(0.55, 0.8, snoise(vec3f(sq.x * 14.0, sq.y * 6.0, sq.z * 14.0) + s2.yzx) + tn * 0.4) * eq * edge;
    col = mix(col, g.v[18].rgb * vec3f(0.75, 0.8, 0.95), fest * 0.6);

    // Polar hoods: the bands break into a mottle of small cyclones, greyer and darker.
    let polar = smoothstep(0.95, 1.25, abs(lat) + tn * 0.15);
    let pn = fbm(p * 18.0 + s2 + vec3f(tn * 2.0), 5, 2.1, 0.55);
    let cells = abs(snoise(p * 40.0 + s.yzx + vec3f(pn * 1.5)));
    let avg = (g.v[15].rgb + g.v[16].rgb + g.v[17].rgb + g.v[18].rgb) * 0.25;
    let polar_col = avg * vec3f(0.72, 0.76, 0.85) * (0.8 + 0.35 * pn + 0.25 * (1.0 - cells));
    col = mix(col, polar_col, polar);

    // Storms, coloured by the layer their cloud tops reach. Anticyclones are domes of fresh
    // ammonia ice from below: bright, high. Cyclones are holes through the deck down to the
    // warmer, darker layer. Great storms are high too, but their tops are reddened. Inside a
    // core the wound-up band material still shows through as spiral streaks.
    let si = g.v[26].x;
    let core_i = clamp(st.core * si, 0.0, 1.0);
    let light = max(max(g.v[15].rgb, g.v[17].rgb), vec3f(0.0)) * 1.08;
    let belt_dark = min(g.v[16].rgb, g.v[18].rgb);
    let deep = mix(belt_dark * vec3f(0.85, 0.7, 0.6), g.v[23].rgb * 0.5, 0.35) * 0.65;
    let swirl = clamp(luma(col) / max(luma(avg), 1e-3), 0.6, 1.4);
    // Ring of darker entrained belt material hugging the ovals.
    col = mix(col, belt_dark * 0.9, saturate(st.collar * 0.35 * si) * (1.0 - core_i));
    if (st.kind == GREAT) {
        let red = mix(g.v[16].rgb * vec3f(1.35, 0.7, 0.55), g.v[22].rgb, 0.25);
        // A paler centre: the reddening is strongest on the outer, older part of the dome.
        let rc = mix(red * 1.15 + vec3f(0.04), red, smoothstep(0.0, 0.7, st.rad));
        col = mix(col, rc * mix(1.0, swirl, 0.3) * (0.88 + 0.22 * st.spiral), core_i * 0.92);
    } else if (st.kind == BARGE) {
        let barge = mix(deep, g.v[18].rgb * vec3f(0.95, 0.72, 0.6), 0.45);
        col = mix(col, barge * mix(1.0, swirl, 0.4) * (0.85 + 0.25 * st.spiral), core_i * 0.85);
    } else if (st.kind == PLUME) {
        col = mix(col, light * 1.05, core_i);
    } else if (st.kind == OVAL) {
        // Fresh ice: brightest in the middle, faintly streaked, the old band tint at the edge.
        let oval = light * mix(0.86, 1.0, smoothstep(0.95, 0.2, st.rad)) * (0.92 + 0.1 * st.spiral);
        col = mix(col, mix(oval, oval * swirl, 0.25), core_i * 0.9);
    }
    // Wake: the flow folds bright upwelling and dark downwelling together.
    let wn = fbm(p * 22.0 + s2.zxy, 4, 2.1, 0.5) + tn * 0.4;
    let w_up = smoothstep(0.15, 0.75, wn);
    let w_down = smoothstep(-0.15, -0.75, wn);
    col = mix(col, light, st.wake * w_up * 0.3);
    col = mix(col, deep, st.wake * w_down * 0.4);
    // Streamers of fresh cloud blown off the plumes along the jets.
    col = mix(col, light, saturate(st.streamer) * 0.75 * (0.75 + 0.25 * tn));

    // High-altitude cirrus: thin bright streaks drawn out along the jets, brightest near
    // band edges and downstream of storms (Neptune-like).
    let streaks = g.v[21].w;
    if (streaks > 0.0) {
        let cq = rot_y(p, jet * turb * 1.5 + 0.3);
        let c1 = fbm(vec3f(cq.x * 9.0, cq.y * 70.0, cq.z * 9.0) + s.zxy, 4, 2.2, 0.5);
        let c2 = snoise(vec3f(cq.x * 3.0, cq.y * 12.0, cq.z * 3.0) + s2);
        let cirrus = smoothstep(0.25, 0.55, c1 + c2 * 0.35 + edge * 0.15) * smoothstep(-0.2, 0.3, c2);
        col = mix(col, vec3f(0.95, 0.97, 1.0) * max(max(light.r, light.g), light.b), cirrus * streaks * 0.85);
    }

    // Saturn's hexagon: a six-sided jet around the north pole, darker inside, with a
    // bright rim and a small polar vortex at its centre.
    let hexa = g.v[21].z;
    if (hexa > 0.0 && d.y > 0.7) {
        let az = atan2(d.z, d.x) + s.x;
        let colat = acos(clamp(d.y, -1.0, 1.0));
        let sector = GAS_PI / 3.0;
        let k6 = az - sector * floor(az / sector) - sector * 0.5;
        let r_hex = 0.36 * cos(sector * 0.5) / cos(k6);
        let wav = snoise(vec3f(cos(az) * 6.0, sin(az) * 6.0, s.y)) * 0.008;
        let inside = 1.0 - smoothstep(r_hex - 0.01, r_hex + 0.01, colat + wav);
        let rim = exp(-pow2((colat + wav - r_hex) / 0.012));
        let avg_h = (g.v[15].rgb + g.v[16].rgb + g.v[17].rgb + g.v[18].rgb) * 0.25;
        let hex_col = mix(avg_h * vec3f(0.7, 0.8, 0.95), avg_h * 0.5, smoothstep(0.25, 0.0, colat));
        let vortex = 1.0 - smoothstep(0.02, 0.06, colat);
        col = mix(col, hex_col * (0.85 + 0.3 * tn), inside * hexa * 0.85);
        col = mix(col, light, rim * hexa * 0.5);
        col = mix(col, avg_h * 0.35, vortex * hexa);
    }

    // Contrast: muted giants (Saturn, Uranus) under a haze that washes out their bands.
    let contrast = g.v[21].x;
    let avg_c = (g.v[15].rgb + g.v[16].rgb + g.v[17].rgb + g.v[18].rgb) * 0.25;
    col = mix(avg_c * 1.05, col, clamp(contrast, 0.0, 1.5));

    // Weather map. Zones are rising air: high, thick decks. Belts are sinking air: lower,
    // broken cover with holes down to the deeper layer. Storms are domes; festoons are gaps.
    // Zone-ness, continuous across band edges: 1 in the middle of a zone, 0 in a belt's.
    let zone_f = 0.5 + 0.5 * select(-1.0, 1.0, (i32(k) & 1) == 0) * sin(GAS_PI * fr);
    let hb = hash33(vec3f(k * 3.7, 1.9, g.v[0].z));
    var top = mix(0.42, 0.8, zone_f) + (hb.x - 0.5) * 0.2 + tn * 0.18 + marble * 0.12;
    var cov = mix(0.5, 0.92, zone_f) + tn * 0.35 + (hb.y - 0.5) * 0.15;
    // Storms in the weather map: domes for anticyclones and plumes, holes for cyclones,
    // a broken, uneven deck in the wakes, fresh high cloud along the streamers.
    if (st.kind == BARGE) {
        top = mix(top, 0.25, core_i * 0.8);
        cov = mix(cov, 0.4, core_i * 0.8);
    } else if (st.kind >= 0.0) {
        top = mix(top, select(0.92, 1.0, st.kind == GREAT || st.kind == PLUME), core_i);
        cov = max(cov, core_i * 0.95);
    }
    top += st.wake * (w_up - w_down) * 0.35;
    cov = mix(cov, cov * (0.6 + 0.6 * w_up), st.wake);
    top = mix(top, 0.95, saturate(st.streamer) * 0.8);
    cov = max(cov, saturate(st.streamer) * 0.9);
    cov *= 1.0 - fest * 0.75;
    top = mix(top, 0.55 + 0.2 * pn, polar);
    cov = mix(cov, 0.55 + 0.35 * pn, polar);
    gas_top = clamp(top, 0.08, 1.0);
    gas_cov = clamp(cov, 0.0, 1.0);

    return max(col, vec3f(0.0));
}

// ---------------------------------------------------------------- stars

// Photosphere brightness, around 1: convection granules (bright cells, dark lanes),
// supergranulation, starspots in two activity belts with umbra and penumbra, and bright
// faculae around them.
fn photosphere(d: vec3f) -> f32 {
    let s2 = g.v[5].xyz;
    let gs = max(g.v[25].z, 2.0);
    let w = vec3f(snoise(d * gs * 0.2 + s2), snoise(d * gs * 0.2 + s2.yzx), snoise(d * gs * 0.2 + s2.zxy)) * 0.25;
    // Irregular granules: bright domes fading into darker lanes. The cell lookup is warped at
    // the granule scale, and a finer cell layer breaks the big ones up (no tiled look).
    let wg = vec3f(snoise(d * gs * 1.3 + s2.yzx), snoise(d * gs * 1.3 + s2.zxy), snoise(d * gs * 1.3 + s2)) * 0.35;
    let lanes = cell_border(d * gs + w + wg + s2);
    let lanes2 = cell_border(d * gs * 2.3 + wg * 2.0 + s2.zyx);
    let gran = smoothstep(0.0, 0.6, lanes) * mix(0.75, 1.0, smoothstep(0.0, 0.4, lanes2)) * (0.85 + 0.15 * snoise(d * gs * 2.5 + s2));
    let sup = fbm(d * gs * 0.12 + s2.zxy, 4, 2.0, 0.5);
    // Granulation 0: a smooth surface (white dwarfs, neutron stars).
    let gw = smoothstep(0.0, 6.0, g.v[25].z);
    var b = 0.8 + (0.2 * gran + 0.1 * sup) * gw + 0.1 * (1.0 - gw);

    let spots = g.v[25].w;
    let count = i32(spots * 18.0);
    for (var i = 0; i < count; i++) {
        let h = hash33(s2 * 0.37 + vec3f(f32(i) * 2.71, 9.2, f32(i) * 0.53));
        // Spots live in two belts on either side of the equator.
        let lat = mix(0.12, 0.6, h.x) * select(-1.0, 1.0, h.z > 0.5);
        let lon = h.y * 6.2831853;
        let c = vec3f(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
        let size = mix(0.015, 0.07, pow(fract(h.x * 7.7 + h.y * 3.3), 2.0));
        let x = acos(clamp(dot(d, c), -1.0, 1.0)) / size + snoise(d * 80.0 + h * 9.0) * 0.12;
        if (x > 3.0) { continue; }
        let umbra = 1.0 - smoothstep(0.3, 0.45, x);
        let penumbra = 1.0 - smoothstep(0.55, 1.0, x);
        b *= 1.0 - umbra * 0.75 - (penumbra - umbra) * 0.35;
        b += 0.1 * exp(-pow2((x - 1.7) / 0.5)) * (1.0 - penumbra);
    }
    return b;
}

// ---------------------------------------------------------------- biome structure

// How much of a pattern of this wavelength (radians on the unit sphere) the field can show:
// nothing below about three texels a wavelength, all of it from six. Patterns fade in as
// the detail patch zooms in, and fall back to their mean tone before that.
fn seen(wavelength: f32) -> f32 {
    return smoothstep(3.0, 6.0, wavelength * g.v[0].w * 0.5);
}

// One generation of dunes: sharp crests drawn out across the wind (an east-west flow
// stretches the noise north-south), bent by a warp. 0..1, crest 1.
fn dune_layer(d: vec3f, f: f32, salt: vec3f) -> f32 {
    let w = vec3f(snoise(d * f * 0.11 + salt), snoise(d * f * 0.11 + salt.yzx), snoise(d * f * 0.11 + salt.zxy)) * 0.9;
    let q = vec3f(d.x * f, d.y * f * 0.18, d.z * f) + w;
    // Long dunes split and join (Y junctions) where a second, slanted set crosses them.
    let a = 1.0 - abs(snoise(q));
    let b = 1.0 - abs(snoise(vec3f(d.x * f * 0.5, d.y * f * 0.6, d.z * f * 0.5) + w * 1.3 + salt.zyx));
    return pow(max(a, b * 0.75), 2.2);
}

// Dune fields. x = height 0..1, yz = slope along t1 and t2 (height per unit of angle, the
// dunes standing about a tenth of their spacing). Four generations, from mega-dunes that
// streak a sand sea seen from orbit to ripples that only show up close.
fn dune_field(d: vec3f, t1: vec3f, t2: vec3f, salt: vec3f) -> vec3f {
    var h = 0.0;
    var gr = vec2f(0.0);
    var wl = 0.008;
    var amp = 1.0;
    var norm = 0.0;
    for (var i = 0; i < 4; i++) {
        let v = seen(wl);
        norm += amp * 0.4;
        if (v > 0.0) {
            let f = 1.0 / wl;
            let s = salt + vec3f(f32(i) * 7.3, 1.9, f32(i) * 3.1);
            let h0 = dune_layer(d, f, s);
            let e = wl * 0.08;
            let hx = dune_layer(normalize(d + t1 * e), f, s);
            let hy = dune_layer(normalize(d + t2 * e), f, s);
            // Fades towards the layer's mean (~0.4) while it cannot be resolved.
            h += amp * mix(0.4, h0, v);
            gr += v * amp * vec2f(hx - h0, hy - h0) / e * wl * 0.1;
        } else {
            h += amp * 0.4;
        }
        wl *= 0.27;
        amp *= 0.5;
    }
    return vec3f(h / (norm * 2.5), gr);
}

// Thin branching filaments (mycelium, veins of light): sharpened ridges of warped noise,
// finer generations fading in as the resolution allows. 0..1.
fn filaments(d: vec3f, wl0: f32, salt: vec3f) -> f32 {
    var c = 0.0;
    var wl = wl0;
    var amp = 1.0;
    for (var i = 0; i < 5; i++) {
        let v = seen(wl * 0.5);
        if (v <= 0.0) { break; }
        let f = 1.0 / wl;
        let s = salt + vec3f(f32(i) * 4.7, 2.3, f32(i) * 1.7);
        let w = vec3f(snoise(d * f * 0.4 + s), snoise(d * f * 0.4 + s.yzx), snoise(d * f * 0.4 + s.zxy)) * 0.7;
        let r = 1.0 - abs(snoise(d * f + w + s.zyx));
        // Each strand thins and breaks along its length.
        let along = smoothstep(-0.3, 0.4, snoise(d * f * 0.3 + s.yxz));
        c = max(c, pow(r, mix(10.0, 26.0, f32(i) / 4.0)) * amp * v * along);
        wl *= 0.38;
        amp *= 0.8;
    }
    return c;
}

// Fairy rings: fungal colonies growing outwards from a point, alive only along their
// expanding edge, broken into arcs. p in cell units, `width` the ring width in cells.
fn fairy_rings(p: vec3f, width: f32) -> f32 {
    let cell = floor(p);
    var c = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let id = cell + o;
        let h = hash33(id + vec3f(13.7, 2.1, 5.9));
        if (h.z < 0.8) { continue; }
        let centre = id + hash33(id);
        let r = mix(0.12, 0.5, h.x * h.x);
        let dist = length(p - centre);
        let wob = width * (0.6 + 0.8 * h.y);
        let ring = 1.0 - smoothstep(wob * 0.2, wob, abs(dist - r + snoise((p - centre) * 6.0 + h * 3.0) * 0.03));
        let arcs = smoothstep(-0.1, 0.5, snoise((p - centre) * 3.0 + h * 11.0)) * (0.6 + 0.4 * snoise((p - centre) * 14.0 + h * 5.0));
        // A faint filled disc behind the edge: the colony that has spent the ground.
        let inside = (1.0 - smoothstep(r * 0.5, r, dist)) * 0.1;
        c = max(c, max(ring * arcs, inside) * mix(0.6, 1.0, h.y));
    }
    return c;
}

// The three fields of a texel (see the end of materials_at for what each channel holds).
struct Mat {
    surface: vec4f,
    albedo: vec4f,
    material: vec4f,
}

// With HD (the module of the worlds with a simulated relief, geology.wgsl), what the ground
// needs of the climate is left in these.
var<private> hd_land: f32 = 0.0;
var<private> hd_snow: f32 = 0.0;
var<private> hd_temp: f32 = 0.0;
var<private> hd_rain: f32 = 0.0;
// Fractures of an ice shell (margin, ridge, centre), drawn again over the simulated ground.
var<private> hd_line: vec3f;
var<private> hd_alt: f32 = 0.0;
// Broken crust (faults.wgsl), drawn again over the simulated ground.
var<private> hd_cut: Breaks;
// Snow and ice on the ground, for the ground view of the living worlds (biomes.wgsl).
var<private> gr_snow: f32 = 0.0;

@compute @workgroup_size(8, 8, 1)
fn materials_main(@builtin(global_invocation_id) id0: vec3u) {
    // Fields can be generated in bands of rows, 35.x the first row of this one.
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let m = materials_at(id, n);
    textureStore(surface_out, vec2i(id.xy), i32(id.z), m.surface);
    textureStore(albedo_out, vec2i(id.xy), i32(id.z), m.albedo);
    textureStore(material_out, vec2i(id.xy), i32(id.z), m.material);
}

fn materials_at(id: vec3u, n: u32) -> Mat {
    let uv = (vec2f(id.xy) + 0.5) / f32(n);
    let d = field_dir(id.z, uv);
    // Texel size in tangent units (the equivalent cube resolution with a patch).
    let res = g.v[0].w;

    // A star: brightness pattern of the photosphere (its colour comes from the temperature,
    // applied when rendering).
    if (!HD && g.v[25].y > 0.5) {
        return Mat(vec4f(d, 0.0), vec4f(vec3f(photosphere(d)), 1.0), vec4f(1.0, 1.0, 0.0, 0.0));
    }

    if (!HD && g.v[14].z > 0.5) {
        let gc = gas_color(d);
        // A gas giant is smooth and glows evenly when hot; b, a: its weather map.
        return Mat(vec4f(d, 0.0), vec4f(gc, 1.0), vec4f(1.0, g.v[19].y, gas_top, gas_cov));
    }

    // Normal from central differences, one texel apart. Sampling through the cube view
    // handles the seams between faces.
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    let eps = 2.0 / res;
    let dx = shading_point(normalize(d + t1 * eps)) - shading_point(normalize(d - t1 * eps));
    let dy = shading_point(normalize(d + t2 * eps)) - shading_point(normalize(d - t2 * eps));
    var nrm = normalize(cross(dx, dy));
    if (dot(nrm, d) < 0.0) { nrm = -nrm; }

    let level = g.v[3].x;
    let e = height_at(d) - level;
    // Altitude for climate and biomes: without the lift a dry world gets so craters stay dry.
    let alt = e - (1.0 - smoothstep(-0.45, -0.35, level)) * 0.5;
    let seed2 = g.v[5].xyz;

    // Detail fields at several scales: what makes the surface read as terrain rather than paint.
    let mf = max_freq();
    let patches = fbm_f(d * 11.0 + seed2, octaves_for(11.0, mf, 2.1, 6.0), 2.1, 0.55);
    let mottle = fbm_f(d * 45.0 + seed2.zxy, octaves_for(45.0, mf, 2.2, 5.0), 2.2, 0.55);
    let grain = fbm_f(d * 150.0 + seed2.yzx, octaves_for(150.0, mf, 2.0, 3.0), 2.0, 0.5);
    let crests = ridged_f(d * 26.0 + seed2.zyx, octaves_for(26.0, mf, 2.1, 6.0), 2.1, 0.5) * 0.5 + 0.5;

    // Climate: latitude, altitude and noise.
    let lat = abs(d.y);
    let tnoise = fbm(d * 3.0 + seed2, 4, 2.0, 0.5) * 0.25 + mottle * 0.06;
    // Spinning worlds are warm at the equator; tidally locked ones under their star,
    // freezing on the far side, with the mild ring of the terminator in between.
    let t_lat = mix(g.v[4].x, g.v[4].y, pow(lat, 1.4));
    let sub_star = dot(d, g.v[24].xyz);
    let t_tidal = mix(g.v[4].y, g.v[4].x, pow(clamp(sub_star * 0.5 + 0.5, 0.0, 1.0), 1.6));
    let temp_n = mix(t_lat, t_tidal, g.v[24].w) - g.v[4].z * max(alt, 0.0) + tnoise;
    // Living worlds: their own climate (biomes.wgsl).
    let own_air = living_air(d, temp_n, tnoise);
    let temp = select(temp_n, own_air.x, LIVING);
    let boiling = g.v[25].x;
    let freezing = g.v[4].w;
    // Heat dries the land out towards the boiling point.
    let moist_n = clamp(fbm(d * g.v[3].z + seed2.zxy, 5, 2.0, 0.5) * 1.6 + 0.5 + patches * 0.5 + mottle * 0.25, 0.0, 1.0)
        * (1.0 - smoothstep(boiling - 0.7, boiling, temp));
    let moist = select(moist_n, own_air.y, LIVING);

    let shallow = g.v[6].rgb;
    let deep = g.v[7].rgb;
    let beach = g.v[8].rgb;
    let low_dry = g.v[9].rgb;
    let low_wet = g.v[10].rgb;
    let highland = g.v[11].rgb;
    let rock = g.v[12].rgb;
    let snow = g.v[13].rgb;
    let liquid_emission = g.v[19].x;

    var col: vec3f;
    var liquid = 0.0;
    var glow = 0.0;
    // Dry worlds use their own altitude (signed), so irregular bodies keep their dents.
    var elev = select(max(e, 0.0), alt, level < -0.4);
    var normal = nrm;

    // Activity of a molten world: lava stays molten where it is hot enough (all over a lava
    // world, only on the day side of a calcined one), and freezes into black glass elsewhere.
    let molten = select(0.0, smoothstep(0.9, 2.1, temp), liquid_emission > 0.0);
    let texel = 2.0 / g.v[0].w;

    if (e < 0.0 && liquid_emission > 0.0) {
        // Lava seas and lakes: a skin of crust broken into drifting plates by glowing cracks,
        // thicker near the shores, open and churning where the lava wells up.
        normal = d;
        let depth = -e;
        // Where the lava lies open: a fractal outline that keeps its detail at any zoom, a
        // crisp edge, and a margin where the crust breaks into rafts drifting apart.
        let region = fbm_f(d * 2.3 + seed2.zyx, octaves_for(2.3, mf, 2.0, 14.0), 2.0, 0.52);
        let o_raw = region + depth * 1.8 + (g.v[31].z - 0.5) * 0.9;
        let rafts = crack_net(d * 45.0 + seed2.yzx, texel * 45.0);
        let margin = smoothstep(0.05, 0.2, o_raw) * (1.0 - smoothstep(0.2, 0.42, o_raw));
        let open = max(smoothstep(0.2, 0.42, o_raw), rafts * margin) * molten;
        let cr = crack_net(d * 12.0 + seed2, texel * 12.0);
        let conv = fbm_f(d * 70.0 + seed2.yzx, octaves_for(70.0, mf, 2.1, 9.0), 2.1, 0.5) * 0.5 + 0.5;
        // The crust is dark: only some thinner, younger plates still glow faintly, through a
        // fine ropy texture that keeps appearing as one zooms in.
        let young = smoothstep(-0.2, 0.7, snoise(d * 30.0 + seed2.zxy));
        let ropes = fbm_f(d * 400.0 + seed2.xzy, octaves_for(400.0, mf, 2.2, 6.0), 2.2, 0.55) * 0.5 + 0.5;
        let skin = (0.04 + 0.12 * young) * mix(0.5, 1.5, ropes);
        var heat = max(skin, cr * 0.95);
        heat = mix(heat, 0.7 + 0.3 * conv, open);
        heat *= mix(0.55, 1.0, smoothstep(0.0, 0.04, depth)) * molten;
        let crust_col = rock * (0.55 + 0.25 * (grain * 0.5 + 0.5));
        col = mix(crust_col, shallow * 0.3, open);
        // Frozen lakes: smooth black glass.
        col = mix(rock * 0.35, col, molten);
        liquid = mix(0.1, 0.85, open) * molten + (1.0 - molten) * 0.4;
        glow = heat;
        elev = 0.0;
    } else if (e < 0.0) {
        normal = d;
        // The sea holds its heat: it freezes over a little colder than the land gets snow.
        // Ice concentration ramps up over a band of temperature, with a ragged edge.
        let ice_edge = fbm(d * 7.0 + seed2.yxz, 4, 2.0, 0.5) * 0.1 + mottle * 0.03;
        let conc = smoothstep(freezing - 0.05, freezing - 0.32, temp + ice_edge);
        if (temp > boiling) {
            // Boiled-off sea: a dry basin, white salt crusts near the old shores.
            normal = nrm;
            let depth = -e;
            let salt = 1.0 - smoothstep(0.0, 0.06, depth + mottle * 0.02);
            col = mix(mix(beach, rock, smoothstep(0.0, 0.2, depth)), mix(beach, vec3f(0.92), 0.6), salt * 0.8)
                * (0.85 + 0.2 * (mottle * 0.5 + 0.5));
            elev = 0.0;
        } else {
            // Light falls off exponentially with depth: only a thin rim of shallows shows,
            // softly broken by shoals, instead of a uniform turquoise band.
            let depth = max(-e + mottle * 0.004, 0.0);
            let t = 1.0 - exp(-5.0 * depth / g.v[3].y);
            col = mix(mix(deep, shallow, 0.8), deep, t) * (0.97 + 0.06 * (patches * 0.5 + 0.5));
            if (LIVING) { col = living_sea(d, -e, temp, col); }
            liquid = 1.0;
            glow = liquid_emission * (1.0 - 0.6 * t) * (0.8 + 0.4 * (mottle * 0.5 + 0.5));
            if (g.v[35].w > 0.0 && liquid_emission <= 0.0) {
                // Glowing plankton: blooms swirled into eddies and filaments by the currents,
                // richest along the coasts, and the surf lighting up where waves break.
                let depth = -e;
                let coast = exp(-depth / 0.012);
                let sw = vec3f(fbm(d * 5.0 + seed2, 4, 2.0, 0.5), fbm(d * 5.0 + seed2.yzx, 4, 2.0, 0.5), fbm(d * 5.0 + seed2.zxy, 4, 2.0, 0.5));
                let bloom = smoothstep(0.05, 0.55, fbm_f(d * 16.0 + sw * 2.2 + seed2.zyx, octaves_for(16.0, mf, 2.1, 6.0), 2.1, 0.55));
                let fil = filaments(d + sw * 0.02, 0.025, seed2.xzy);
                let surf = 1.0 - smoothstep(0.0, 0.002, depth + mottle * 0.0008);
                let warm = smoothstep(freezing - 0.05, freezing + 0.2, temp);
                glow = warm * (bloom * (0.2 + 0.6 * coast) + fil * bloom * 0.7 + surf * 0.9);
            }
            if (conc > 0.0) {
                let si = sea_ice(d, conc, -e, col, snow, texel);
                // Pressure ridges catch the light on the pack.
                col = si.rgb * (1.0 - 0.12 * si.a * smoothstep(0.82, 0.97, crests));
                liquid = 1.0 - si.a;
                glow *= liquid * liquid;
            }
        }
    } else {
        let slope = 1.0 - dot(nrm, d);
        var cut = Breaks(0.0, 0.0, 0.0, 0.0, 0.0);
        var pond = 0.0;
        var base = mix(low_dry, low_wet, smoothstep(0.42, 0.58, moist));
        // Biomes by temperature and rainfall (Whittaker): rain forests where it is hot and wet,
        // hot deserts under the subtropical highs, tundra near the cold limit, temperate
        // plains in between. Rainfall follows the global circulation: wet tropics, dry belts
        // around 25-30 degrees, wetter mid-latitudes.
        let biomes = g.v[27].z;
        let lat_deg = degrees(asin(clamp(abs(d.y), 0.0, 1.0)));
        let circ = (0.2 * gauss(lat_deg / 13.0) - 0.24 * gauss((lat_deg - 26.0) / 9.0) + 0.08 * gauss((lat_deg - 52.0) / 12.0))
            * (1.0 - g.v[24].w);
        let rain = clamp(moist + circ, 0.0, 1.0);
        let wet = smoothstep(0.42, 0.6, rain);
        let hot = smoothstep(0.55, 1.15, temp);
        let cold = smoothstep(0.5, 0.12, temp);
        let arid = smoothstep(0.4, 0.2, rain);
        // Rainfall that the biome structure follows (the belts only with biomes on).
        let rb = mix(moist, rain, biomes);
        if (biomes > 0.0) {
            var b2 = mix(low_dry, low_wet, wet);
            b2 = mix(b2, g.v[30].rgb, arid * smoothstep(0.35, 0.8, temp) * (0.85 + 0.15 * patches));
            b2 = mix(b2, g.v[28].rgb, hot * wet);
            b2 = mix(b2, g.v[29].rgb, cold * (0.75 + 0.25 * smoothstep(-0.3, 0.3, mottle)));
            base = mix(base, b2, biomes);
        }
        // Regional variety: provinces of different soils and rocks, at the scale of a country.
        let regional = g.v[27].w;
        if (regional > 0.0) {
            let r1 = fbm(d * 2.3 + seed2.yzx + vec3f(4.0, 1.0, 9.0), 5, 2.0, 0.5);
            let r2 = fbm(d * 3.1 + seed2.zxy + vec3f(7.0, 3.0, 2.0), 5, 2.0, 0.5);
            let soil = mix(g.v[30].rgb, rock * 1.25, smoothstep(-0.2, 0.3, r2));
            base = mix(base, soil, smoothstep(0.1, 0.45, r1) * 0.4 * regional);
            base *= mix(vec3f(1.0), vec3f(1.08, 1.0, 0.9), smoothstep(0.15, 0.5, r2) * regional * 0.6);
            base *= 1.0 - 0.12 * regional * smoothstep(0.1, 0.5, -r1);
        }
        // Second colour variation inside each biome.
        base = mix(base, mix(base, highland, 0.6), smoothstep(0.0, 0.5, patches + mottle * 0.4) * 0.7);
        // Sparse light patches (dry pans, sand, frost) break up the biomes like on real worlds.
        base = mix(base, mix(beach, snow, 0.3), smoothstep(0.6, 0.9, mottle + patches * 0.3 + grain * 0.4) * 0.25);
        // Plains are flattened, so the beach is a thin rim.
        let rim = select(0.0015 + 0.0025 * (mottle * 0.5 + 0.5), 0.0004 + 0.0008 * (mottle * 0.5 + 0.5), HD);
        base = mix(beach, base, smoothstep(0.0, rim, e));
        base = mix(base, highland, smoothstep(0.04, 0.18, alt + mottle * 0.03));
        // Canyons: dark bare-rock floors and layered walls, so they read as valleys from orbit.
        let canyons = g.v[19].z;
        let broken = g.v[33].w;
        if (canyons > 0.0 && broken > 0.0) {
            cut = rift_canyons(d, canyons, 1.6 / res);
        } else if (canyons > 0.0) {
            let cm = clamp(canyon_depth(d, d, canyons) / (0.05 * canyons), 0.0, 1.0);
            let strata = 0.82 + 0.18 * sin(alt * 900.0 + mottle * 2.0);
            base = mix(base, rock * 0.8, smoothstep(0.55, 0.95, cm) * 0.7);
            base *= mix(1.0, strata, smoothstep(0.05, 0.4, cm) * (1.0 - smoothstep(0.6, 1.0, cm)));
        }
        // Bare rock on steep slopes and along crests.
        let rock_mask = max(
            smoothstep(0.02, 0.08, slope + mottle * 0.015),
            smoothstep(0.85, 0.97, crests) * smoothstep(0.0, 0.12, e) * 0.4);
        base = mix(base, rock, rock_mask * 0.85);
        // Cavity: valleys hold shade and denser vegetation, crests are bare and lighter.
        // Measured from the height field at two radii, so it follows the actual relief.
        let r1 = 3.0 / res;
        let r2 = 9.0 / res;
        let h0 = height_at(d);
        let near = (height_at(normalize(d + t1 * r1)) + height_at(normalize(d - t1 * r1))
                  + height_at(normalize(d + t2 * r1)) + height_at(normalize(d - t2 * r1))) * 0.25;
        let far = (height_at(normalize(d + t1 * r2)) + height_at(normalize(d - t1 * r2))
                 + height_at(normalize(d + t2 * r2)) + height_at(normalize(d - t2 * r2))) * 0.25;
        let curv = clamp(((h0 - near) * 2.0 + (h0 - far)) * 40.0, -1.0, 1.0);
        // Snow and ice. The snow line is patchy (drifts, sunny and shaded slopes), reaches
        // further down in the valleys, where glaciers flow out of the ice fields; steep faces
        // and crests shed their snow and stay dark rock. Deep cold builds an ice sheet that
        // buries the relief under a smooth dome, bluish bare ice at its margins.
        let snow_n = patches * 0.07 + mottle * 0.06 + grain * 0.025;
        let valley = smoothstep(-0.05, -0.5, curv);
        // Structure inside the biomes, so they are landscapes rather than paint: forests
        // with ragged edges, clearings and gallery forests along the valleys, a textured
        // canopy up close; savannas dotted with groves and burn scars; sand seas streaked
        // with dunes, stony desert pavements and white salt pans in the hollows; tundra
        // riddled with thaw ponds; coastal marshes. Fine patterns appear as the detail
        // allows, their mean tone stands in for them before that.
        let bd = select(g.v[29].w * smoothstep(0.0, 0.004, e), 0.0, LIVING);
        let flat_g = 1.0 - smoothstep(0.004, 0.03, slope);
        let thaw = smoothstep(freezing - 0.02, freezing + 0.1, temp);
        let tree = smoothstep(freezing + 0.1, freezing + 0.3, temp);
        let edge = fbm_f(d * 40.0 + seed2.yxz, octaves_for(40.0, mf, 2.2, 7.0), 2.2, 0.6);
        var forest = smoothstep(0.55, 0.6, rb + edge * 0.35 + valley * 0.25) * tree * (1.0 - rock_mask) * bd;
        if (bd > 0.0) {
            // Forest: a darker, richer canopy; open country around it paler and drier.
            let open_land = (1.0 - forest / max(bd, 1e-3)) * smoothstep(0.28, 0.5, rb) * tree * bd;
            base = mix(base, mix(base, low_dry, 0.35) * 1.06, open_land * 0.55);
            let lb = luma(base);
            // Stands of different age and kind make the canopy uneven at every scale.
            let stands = fbm_f(d * 220.0 + seed2.zyx, octaves_for(220.0, mf, 2.1, 4.0), 2.1, 0.55);
            base = mix(base, mix(vec3f(lb), base, 1.25) * (0.66 + 0.16 * stands), forest);
            let cv = seen(1.0 / 1500.0);
            if (cv > 0.0) {
                let cq = d * 1500.0 + seed2.zxy;
                let crowns = fbm_f(cq, octaves_for(1500.0, mf, 2.0, 3.0), 2.0, 0.5);
                base *= 1.0 + 0.3 * crowns * forest * cv;
                normal = normalize(normal + (t1 * snoise(cq * 1.3) + t2 * snoise(cq * 1.3 + vec3f(5.1))) * 0.1 * forest * cv);
            }
            // Savanna: scattered groves, dark scars of grass fires in the hot dry season.
            let sav = (1.0 - forest / max(bd, 1e-3)) * smoothstep(0.18, 0.32, rb) * (1.0 - smoothstep(0.48, 0.58, rb)) * tree * bd;
            if (sav > 0.0) {
                let gv = seen(1.0 / 500.0);
                let groves = mix(0.15, smoothstep(0.3, 0.65, fbm_f(d * 500.0 + seed2.xzy, octaves_for(500.0, mf, 2.1, 4.0), 2.1, 0.55)), gv);
                base = mix(base, mix(low_wet, base, 0.3) * 0.7, groves * sav * 0.7);
                let scar = smoothstep(0.5, 0.56, fbm(d * 13.0 + seed2.zyx, 4, 2.0, 0.5) + fbm_f(d * 90.0 + seed2, octaves_for(90.0, mf, 2.2, 5.0), 2.2, 0.6) * 0.3) * hot;
                base *= 1.0 - 0.35 * scar * sav;
            }
            // Deserts: sand seas in some of the arid lowlands, stony pavement elsewhere.
            let dry = smoothstep(0.34, 0.14, rb) * smoothstep(freezing, freezing + 0.25, temp) * bd;
            if (dry > 0.0) {
                let erg = dry * smoothstep(0.05, 0.35, fbm(d * 3.5 + seed2.zxy, 4, 2.0, 0.5) + 0.2)
                    * (1.0 - smoothstep(0.05, 0.14, alt)) * (1.0 - rock_mask);
                let reg = dry * (1.0 - erg);
                base = mix(base, base * 0.78 + rock * 0.18, reg * 0.45 * smoothstep(-0.3, 0.3, patches + edge * 0.5));
                if (erg > 0.01) {
                    let df = dune_field(d, t1, t2, seed2.yxz);
                    let sand = mix(g.v[30].rgb, beach, 0.35);
                    base = mix(base, sand * (0.8 + 0.4 * df.x), erg * 0.9);
                    normal = normalize(normal - (t1 * df.y + t2 * df.z) * erg * 1.5);
                }
                // Salt pans in the closed hollows, crisp-edged and bright.
                let salt = smoothstep(-0.2, -0.32, curv + fbm_f(d * 120.0 + seed2.xzy, octaves_for(120.0, mf, 2.1, 5.0), 2.1, 0.55) * 0.15)
                    * flat_g * dry;
                base = mix(base, mix(beach, vec3f(0.93, 0.91, 0.86), 0.7), salt * 0.85);
            }
            // Tundra: countless thaw ponds on the flat ground.
            let tun = smoothstep(freezing + 0.28, freezing + 0.08, temp) * thaw * flat_g * smoothstep(0.25, 0.45, rb) * bd;
            if (tun > 0.0) {
                let pv = seen(1.0 / 450.0);
                let pp = smoothstep(0.42, 0.5, fbm_f(d * 450.0 + seed2.zxy, octaves_for(450.0, mf, 2.1, 4.0), 2.1, 0.55)
                    + fbm(d * 25.0 + seed2, 3, 2.0, 0.5) * 0.25);
                pond = pp * pv * tun;
                base *= 1.0 - 0.15 * tun * (1.0 - pv);
            }
            // Marshes on the flat wet lowlands by the sea: dark reeds, threads of open water.
            let marsh = (1.0 - smoothstep(0.003, 0.015, e)) * flat_g * smoothstep(0.5, 0.7, rb) * thaw * bd;
            if (marsh > 0.0) {
                base = mix(base, low_wet * 0.65, marsh * 0.5);
                let mv = seen(1.0 / 700.0);
                pond = max(pond, smoothstep(0.45, 0.55, fbm_f(d * 700.0 + seed2.yzx, octaves_for(700.0, mf, 2.1, 4.0), 2.1, 0.55)) * marsh * mv);
                base *= 1.0 - 0.12 * marsh * (1.0 - mv);
            }
            base = mix(base, mix(deep, shallow, 0.3) * 0.8, pond);
        }
        if (LIVING) {
            let lg = living_ground(d, nrm, t1, t2, e, alt, temp, slope, curv);
            base = lg.col;
            normal = lg.normal;
            pond = lg.pond;
            forest = lg.forest;
        }
        let st = temp + snow_n - 0.12 * valley + 0.05 * smoothstep(0.05, 0.6, curv);
        var snowc = smoothstep(freezing + 0.08, freezing - 0.08, st);
        let sheet = smoothstep(freezing - 0.12, freezing - 0.4, st);
        let shed = max(smoothstep(0.025, 0.08, slope + mottle * 0.01), smoothstep(0.82, 0.96, crests) * smoothstep(0.0, 0.1, e) * 0.7);
        snowc *= 1.0 - shed * mix(0.85, 0.35, sheet);
        // Glacier tongues: bare ice, blue-grey, down the valley floors below the snow line,
        // with a dark medial moraine along their axis.
        let tongue = valley * smoothstep(freezing + 0.2, freezing, st) * (1.0 - snowc);
        let ice_blue = snow * vec3f(0.8, 0.88, 0.95);
        let moraine = smoothstep(-0.55, -0.85, curv) * tongue;
        var snow_col = snow * (0.95 + 0.05 * (grain * 0.5 + 0.5));
        // Sastrugi: faint wind streaks across the ice sheet.
        let sas = fbm(vec3f(d.x * 90.0, d.y * 320.0, d.z * 90.0) + seed2.zyx, 3, 2.0, 0.5);
        snow_col *= 1.0 - 0.05 * sheet * sas;
        // Ablation zone and blue-ice fields near the sheet's edge; crevasses on its slopes
        // run along the contours, across the flow.
        let ablation = sheet * (1.0 - smoothstep(0.35, 0.8, sheet)) + sheet * smoothstep(0.55, 0.8, patches) * 0.5;
        snow_col = mix(snow_col, ice_blue, clamp(ablation, 0.0, 1.0) * 0.4);
    // Broad tonal swells over the sheet (accumulation, wind glaze), so it is not one flat white.
    snow_col *= 1.0 - 0.06 * sheet * smoothstep(-0.3, 0.5, patches);
        let crev = smoothstep(0.75, 0.95, sin(h0 * 2500.0 + mottle * 3.0)) * smoothstep(0.004, 0.02, slope) * sheet
            * smoothstep(0.0, 0.4, snoise(d * 60.0 + seed2));
        snow_col *= 1.0 - 0.25 * crev;
        base = mix(base, ice_blue * 0.92, tongue * 0.85);
        base = mix(base, rock * 0.45, moraine * 0.6);
        base = mix(base, snow_col, snowc);
        // The ice sheet smooths the relief it buries.
        normal = normalize(mix(normal, d, sheet * 0.8 * (1.0 - shed)));
        // Crests dry out to bare ground, creases keep the wet biome.
        if (!LIVING) {
            base = mix(base, mix(highland, low_dry, 0.3), smoothstep(0.05, 0.6, curv) * 0.55 * smoothstep(0.0, 0.02, e));
            base = mix(base, low_wet, smoothstep(-0.05, -0.5, curv) * 0.4 * smoothstep(0.42, 0.6, moist));
            base *= 1.0 + 0.18 * curv;
        }
        if (LIVING) { gr_snow = max(snowc, tongue * 0.85); }
        if (HD) {
            hd_land = 1.0;
            hd_snow = max(snowc, tongue * 0.85);
            hd_temp = temp;
            hd_rain = rb;
            hd_alt = alt;
            // The simulated relief brings its own colours (strata, dust, scree): the climate
            // gives the tint, without the drawn patches.
        }
        // Broad, soft tonal variation; almost no per-texel grain (it reads as noise).
        col = base * (0.82 + 0.28 * (mottle * 0.5 + 0.5) + 0.06 * grain);


        // Volcanic deposits: dark calderas, ragged bright halos (sulphur, ash or frost).
        let volcanoes = g.v[14].w;
        if (volcanoes > 0.0) {
            let vd = volcanic_deposits(d, volcanoes);
            // Molten worlds: dark tephra or pale ash fall, not coloured stains.
            let ash = mix(rock * 0.55, mix(beach, snow, 0.4) * 0.9, step(0.5, vd.z));
            let tint = select(mix(mix(beach, snow, 0.5), g.v[20].rgb, step(0.5, vd.z)), ash, liquid_emission > 0.0);
            col = mix(col, tint * (0.9 + 0.2 * mottle), vd.y * select(0.8, 0.35, liquid_emission > 0.0));
            col = mix(col, rock * 0.35, vd.x * 0.85);
        }

        // Fractures: dark double ridges on ice, glowing fissures on molten worlds.
        let fr_amt = g.v[20].w;
        if (liquid_emission > 0.0) {
            // Molten world, solid ground: dark basalt, rusted and ashen on the heights, black
            // glassy fresh flows, glowing seeps in the cracked lowlands next to the lava,
            // erupting volcanoes, and rift fissures spilling curtains of fire.
            col = mix(col, col * vec3f(1.3, 0.95, 0.75), smoothstep(0.04, 0.22, alt + mottle * 0.03) * 0.45);
            // Seeps only where there is a lava sea to seep towards.
            let low = (1.0 - smoothstep(0.0, 0.035 + 0.02 * (patches * 0.5 + 0.5), e)) * step(-0.4, level);
            let cr = crack_net(d * 12.0 + seed2, texel * 12.0);
            var heat = cr * low * 0.85;
            col = mix(col, rock * 0.5, low * 0.4);
            let volcanoes = g.v[14].w;
            if (volcanoes > 0.0) {
                let vf = volcano_flows(d, volcanoes);
                col = mix(col, rock * 0.4, vf.y * 0.75);
                heat = max(heat, vf.x);
                // Caldera lava lakes, crusted and cracked like the seas.
                let vd = volcanic_deposits(d, volcanoes);
                // Caldera lava lake: dark crust plates, glowing cracks, an incandescent rim
                // where the lava meets the walls, a fountain near the middle.
                let lake_cr = crack_net(d * 160.0 + seed2.zxy, texel * 160.0);
                let rim = smoothstep(0.0, 0.25, vd.x) * (1.0 - smoothstep(0.3, 0.7, vd.x));
                // A few hot spots where the lake wells up, not the whole lake.
                let fountain = smoothstep(0.55, 0.85, snoise(d * 300.0 + seed2.yzx)) * 0.9;
                heat = max(heat, vd.x * max(max(0.1, lake_cr * 0.9), max(rim, fountain)));
                col = mix(col, rock * 0.3, smoothstep(0.0, 0.2, vd.x));
            }
            if (fr_amt > 0.0) {
                let rf = rift_fissures(d, fr_amt, texel * 2.2);
                col = mix(col, rock * 0.35, rf.y * 0.75);
                heat = max(heat, rf.x * 0.95 + rf.y * 0.15);
            }
            glow = heat * molten;
        } else if (broken > 0.0) {
            if (broken > 1.5 && fr_amt > 0.0) {
                cut = add_breaks(cut, ice_breaks(d, fr_amt, 1.6 / res), 1.0);
                // Chaos: rafts of the shell adrift in refrozen slush.
                let amt = g.v[31].w;
                let chaos = smoothstep(0.35, 0.6, fbm(d * 2.8 + seed2.yxz, 4, 2.0, 0.5) + amt * 0.5 - 0.3) * min(fr_amt * 2.0, 1.0) * min(amt * 2.0, 1.0);
                if (chaos > 0.0) {
                    let slush = smoothstep(0.1, 0.5, crack_net(d * 45.0 + seed2, texel * 45.0) + (mottle * 0.5 + 0.5) * 0.3);
                    col = mix(col, min(g.v[20].rgb, col), chaos * (0.25 + 0.35 * slush));
                }
            } else if (fr_amt > 0.0) {
                cut = add_breaks(cut, rock_faults(d, fr_amt, 1.6 / res), 1.0);
            }
            col = break_colours(col, cut, rock, snow, 1.0 - snowc * 0.7);
            if (HD) { hd_cut = cut; }
        } else if (fr_amt > 0.0 && !(HD && g.v[4].x > freezing + 0.15 && fr_amt <= 0.5)) {
            // Fractured ice: striated plains, chaos regions, then the lineae over them.
            col *= 0.94 + 0.12 * ridged_plains(d);
            let s2c = g.v[5].xyz;
            let chaos_amt = g.v[31].w;
            let chaos = smoothstep(0.35, 0.6, fbm(d * 2.8 + s2c.yxz, 4, 2.0, 0.5) + chaos_amt * 0.5 - 0.3) * min(fr_amt * 2.0, 1.0) * min(chaos_amt * 2.0, 1.0);
            if (chaos > 0.0) {
                let blocks = crack_net(d * 45.0 + s2c, texel * 45.0);
                // Matrix of refrozen slush between the rafts: darker, stained.
                let matrix = smoothstep(0.1, 0.5, blocks + (mottle * 0.5 + 0.5) * 0.3);
                col = mix(col, g.v[20].rgb * 0.95, chaos * 0.45);
                col = mix(col, mix(g.v[20].rgb, rock, 0.4) * 0.8, matrix * chaos * 0.8);
            }
            let li = ice_lineae(d, fr_amt, texel);
            // Few fractures on a warm world: a desert, drawn without them. Many: an ice shell.
            if (HD) { hd_line = vec3f(li.margin, li.ridge, li.centre) * select(1.0, smoothstep(0.5, 0.75, fr_amt), g.v[4].x > freezing + 0.15); }
            let fade = 1.0;
            // Reddish salts seep out along the margins; ridge crests catch frost; the groove
            // and young bands are bright.
            // The stain is always darker and richer than the ground it crosses.
            let stain = min(g.v[20].rgb * 0.8, col * vec3f(0.78, 0.62, 0.5));
            col = mix(col, stain, li.margin * 0.85 * fade);
            col = mix(col, stain * 0.8, li.ridge * 0.4 * fade);
            col = mix(col, snow * 0.96, li.centre * 0.6 * fade);
        }
        liquid = max(liquid, pond * (1.0 - snowc));
        // Bioluminescence on land: broad glowing mats in the damp lowlands and valleys,
        // threads of mycelium that branch finer as one zooms in, fairy rings of colonies
        // spreading out from where they started. Nothing lives under the snow or on bare rock.
        let bio = g.v[35].w;
        if (bio > 0.0) {
            let alive = thaw * (1.0 - snowc) * (1.0 - rock_mask * 0.7) * smoothstep(0.05, 0.35, rb + valley * 0.3);
            let mats = smoothstep(0.0, 0.55, fbm_f(d * 9.0 + seed2.xzy, octaves_for(9.0, mf, 2.1, 6.0), 2.1, 0.55)
                + valley * 0.35 + forest * 0.15 + pond * 0.3);
            let veins = filaments(d, 0.03, seed2.yzx);
            let rv = seen(1.0 / 70.0 * 0.4);
            let rings = fairy_rings(d * 70.0 + seed2, 0.05) * rv;
            glow = alive * (mats * mats * 0.3 + veins * (0.3 + 0.7 * mats) + rings * 0.45);
        }
    }

    // Cities: the built land, the seas built over (shallows first), canals, reservoirs,
    // offshore arcologies, and the lit sea lanes between the coasts.
    var warm = 0.0;
    var trench = 0.0;
    if (city_on() && liquid_emission <= 0.0) {
        let sea = select(0.0, 1.0, e < 0.0);
        let depth = max(-e, 0.0);
        let ct = city_at(d, texel, sea);
        var built = 0.0;
        if (e >= 0.0) {
            // Megalopolises fray out into suburbs: towards their edges fewer and fewer blocks
            // are built, fields and woods in between.
            let um = urban_mask(d, e);
            built = select(clamp((um * 1.25 - ct.block.z) * 10.0, 0.0, 1.0), 1.0, um >= 0.999);
        } else if (total_city()) {
            // A total ecumenopolis has built over every sea, lake and river.
            built = 1.0;
        } else if (temp < boiling) {
            let cov = g.city[0].x;
            let oc = g.city[0].y;
            let jit = fbm(d * 7.0 + seed2.yzx, 3, 2.0, 0.5) * 0.03;
            var pv = 0.0;
            if (oc >= 0.999) {
                pv = 1.0;
            } else if (oc > 0.0) {
                let lim = oc * oc * 0.6;
                pv = 1.0 - smoothstep(lim - 0.012, lim + 0.004, depth + jit);
            }
            // Some districts keep their sea as a reservoir, walled in by the city.
            if (ct.district.y < 0.05 + 0.04 * oc && depth > 0.02) { pv = 0.0; }
            // Reclaimed land along the coasts, block by block, and arcologies offshore.
            if (cov >= 0.999 && depth > 0.0025 && depth < 0.009 && ct.block.y < 0.55) { pv = 1.0; }
            if (cov >= 0.999 && ct.block.x < 0.012 && ct.block.z < 0.5 && depth < 0.15) { pv = 1.0; }
            built = pv;
        }
        if (built > 0.0) {
            // Snow and frost settle on the roofs of the cold cities; the streets are cleared.
            let frost = smoothstep(freezing + 0.08, freezing - 0.2, temp) * select(0.5, 0.25, total_city());
            var ccol = mix(ct.col, snow * 0.9, frost * (1.0 - ct.canal));
            let water = mix(deep, shallow, 0.35) * 0.8;
            ccol = mix(ccol, water, ct.canal);
            col = mix(col, ccol, built);
            // The city levels the ground it stands on: only the broad relief still shows.
            let flat_k = select(0.7, 0.88, total_city());
            let cn = normalize(select(normalize(mix(nrm, d, flat_k)), d, e < 0.0) - ct.grad);
            normal = normalize(mix(normal, cn, built));
            liquid = mix(liquid, ct.canal, built);
            glow = ct.glow * built;
            trench = ct.trench * built;
            warm = ct.warm;
            if (e >= 0.0) {
                // The seafront: promenades and docks lit along the water's edge.
                let front = (1.0 - smoothstep(0.0, 0.0012, e)) * smoothstep(0.6, 1.0, g.city[0].x);
                let lamps = smoothstep(0.1, 0.7, snoise(d * 2600.0 + seed2.zxy));
                glow += front * (0.1 + 0.6 * lamps) * built;
                warm = mix(warm, 0.85, front * 0.6);
            }
            if (e < 0.0) { elev = 0.0; }
        }
        if (e < 0.0 && built < 1.0) {
            // Ships and buoys along the sea lanes, faint dotted lines over the open water.
            let dots = smoothstep(0.2, 0.7, snoise(d * 900.0 + seed2));
            var sg = ct.border * dots * 0.25 * g.city[0].x;
            // Quays and seafronts: the lit edge of the city along every shore, lakes and
            // rivers included (the city comes down to the water wherever it covers the land).
            let shore = 1.0 - smoothstep(0.0, 0.0025, depth);
            let lamps = smoothstep(0.1, 0.7, snoise(d * 2600.0 + seed2.zxy));
            sg = max(sg, shore * (0.1 + 0.8 * lamps) * 0.6 * smoothstep(0.6, 1.0, g.city[0].x));
            glow = mix(sg, glow, built);
            warm = mix(0.8, warm, built);
        }
    }

    var out: Mat;
    out.surface = vec4f(normal, elev);
    // Albedo alpha: the depth of the cities' trenches (0..1; the liquid mask is in the
    // material).
    out.albedo = vec4f(col, trench);
    // Material: liquid mask, emission, unused, unused.
    // Material: liquid mask, emission, tectonic plate index and relative motion at it
    // (read by the map's plate view).
    var plate = vec2f(-1.0, 0.0);
    if (g.v[27].x > 0.0) {
        let tc = tecto_at(d);
        plate = vec2f(tc.plate, tc.conv);
    }
    // City worlds keep the colour of their lights where the plate motion would be.
    if (city_on()) { plate.y = warm; }
    out.material = vec4f(liquid, glow, plate.x, plate.y);
    return out;
}
