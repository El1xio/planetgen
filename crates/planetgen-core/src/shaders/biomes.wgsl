// Living worlds: the ground as its climate makes it. Appended to generate.wgsl, no_city.wgsl and
// geology.wgsl in a module of its own; every other world keeps the shaders it was made with.
//
// The rain comes from climate.rs (winds, seas, rain shadows), the temperature from the latitude
// and the altitude. Their balance, the rain against what the heat evaporates, says what grows:
// closed forest, open woodland, grass, scrub or nothing. The land then shares the water out:
// hollows, valley floors, river banks and slopes turned from the sun keep more of it. Plants are
// laid down as covers, a share of the ground each: where the texels cannot show the single
// stands, the mean tone of the same share stands in for them, at any zoom.

const LIVING: bool = true;

// Rain, missing part of it in the dry season, distance to the sea (climate.rs).
@group(0) @binding(13) var climate_tex: texture_cube<f32>;

struct Ground {
    col: vec3f,
    normal: vec3f,
    pond: f32,
    forest: f32,
}

var<private> air: vec4f;
// What the ground is made of, for the ground view (materials_ground): woods, grass, sand and
// bare rock (shares), then the water balance and the mean temperature (deg C).
var<private> gr_make: vec4f;
var<private> gr_life: vec2f = vec2f(1.0, 10.0);

// Temperature and rain at d. The climate's grid is coarse: its lookup is bent by noise, so the
// belts have the ragged edges of real ones.
fn living_air(d: vec3f, temp: f32, tnoise: f32) -> vec2f {
    let s2 = g.v[5].xyz;
    let w = vec3f(fbm(d * 19.0 + s2, 4, 2.1, 0.55), fbm(d * 19.0 + s2.yzx, 4, 2.1, 0.55), fbm(d * 19.0 + s2.zxy, 4, 2.1, 0.55));
    air = textureSampleLevel(climate_tex, river_samp, normalize(d + w * 0.022), 0.0);
    return vec2f(temp - tnoise * 0.72, clamp(air.x * 0.6, 0.0, 1.0));
}

// Share `c` of the ground covered, drawn as patches of the noise n (about -0.6..0.6).
fn cover(c: f32, n: f32, soft: f32) -> f32 {
    return smoothstep(-soft, soft, (c - 0.5) * 1.35 - n) * smoothstep(0.0, 0.04, c);
}

fn sat(c: vec3f, k: f32) -> vec3f { return max(mix(vec3f(luma(c)), c, k), vec3f(0.0)); }

// The sea of the ocean worlds that have one of their own (oceanworlds.wgsl).
fn living_sea(d: vec3f, depth: f32, temp: f32, col: vec3f) -> vec3f {
    let bio = biota();
    if (bio < CASCADE) { return col; }
    if (TROPIC) { return tropic_sea(bio, d, depth, 35.0 * (temp - g.v[4].w) - 8.0, col); }
    return ocean_sea(bio, d, depth, 35.0 * (temp - g.v[4].w) - 8.0, col);
}

fn living_ground(d: vec3f, nrm: vec3f, t1: vec3f, t2: vec3f, e: f32, alt: f32, temp: f32, slope: f32, curv: f32) -> Ground {
    let s2 = g.v[5].xyz;
    let mf = max_freq();
    let freezing = g.v[4].w;
    let beach = g.v[8].rgb;
    let dry_col = g.v[9].rgb;
    let wet_col = g.v[10].rgb;
    let highland = g.v[11].rgb;
    let rock = g.v[12].rgb;
    // Worlds from before the climate's own colours derive them from their two plains.
    let known = smoothstep(0.0, 0.3, g.v[27].z);
    let trop = mix(wet_col * 0.8, g.v[28].rgb, known);
    let tundra = mix(mix(dry_col, highland, 0.6), g.v[29].rgb, known);
    let desert = mix(mix(beach, dry_col, 0.4), g.v[30].rgb, known);

    // Noises of the stands and patches, from countries down to the texel.
    let n_big = fbm_f(d * 7.0 + s2.zyx, octaves_for(7.0, mf, 2.1, 6.0), 2.1, 0.5);
    let n_mid = fbm_f(d * 46.0 + s2.yxz, octaves_for(46.0, mf, 2.15, 11.0), 2.15, 0.62);
    let n_fine = fbm_f(d * 260.0 + s2.xzy, octaves_for(260.0, mf, 2.1, 9.0), 2.1, 0.6);

    let sm = sim_at(d);
    let rv = rivers(d);

    // ---- The water the plants find.
    let tc = 35.0 * (temp - freezing) - 8.0;
    let steep = smoothstep(0.015, 0.09, slope);
    let hollow = clamp(-curv, -1.0, 1.0);
    // Slopes turned to the sun dry out, those in the shade stay moist (on a world that turns).
    let sunward = -sign(d.y) * dot(nrm - d * dot(nrm, d), t2) * (1.0 - g.v[24].w) * smoothstep(0.1, 0.4, abs(d.y));
    // What the heat evaporates.
    let pet = 0.16 + 0.9 * exp((min(tc, 30.0) - 26.0) * 0.055);
    var m = air.x / pet * (1.0 + n_big * 0.22);
    // Streams draw the water down from the slopes: valley floors are greener, spurs drier.
    let stream = smoothstep(4.5, 9.0, sm.s.y) * g.hd.x;
    m *= 1.0 + 0.3 * hollow - 0.2 * steep - 0.45 * clamp(sunward, -0.4, 0.4) + 0.35 * stream;
    // River banks and lake shores live on water fallen elsewhere.
    let low = 1.0 - smoothstep(0.004, 0.03, e);
    let bank = pow(rv.y, 3.0) * low;
    let shore = smoothstep(0.35, 0.9, rv.w) * (1.0 - smoothstep(0.0, 0.012, e));
    m += 0.75 * bank + 0.35 * shore;
    let season = clamp(air.y * 1.5, 0.0, 1.0) * (1.0 - 0.8 * bank);

    // ---- What grows.
    let warm = smoothstep(15.0, 22.0, tc);
    let boreal = smoothstep(8.0, 2.0, tc);
    // Trees end where the mean falls under about -4, the ground cover some ten degrees later.
    let tree_t = smoothstep(-5.5, -1.0, tc + n_mid * 2.5);
    let plant_t = smoothstep(-15.0, -6.0, tc);
    var bare_rock = max(smoothstep(0.045, 0.13, slope + n_mid * 0.02), smoothstep(0.10, 0.24, alt + n_mid * 0.05) * (1.0 - plant_t * 0.7));
    var trees = smoothstep(0.42, 0.95, m - 0.3 * season) * tree_t * (1.0 - bare_rock);
    var grass = smoothstep(0.1, 0.42, m) * plant_t * (1.0 - 0.8 * bare_rock);

    var forest = cover(trees, n_mid * 0.9, 0.09);
    var sward = cover(grass, n_mid * 0.45 + n_fine * 0.45, 0.22);

    // ---- The bare ground: sand and stone in the heat, scree and gravel in the cold.
    let hot = smoothstep(4.0, 17.0, tc);
    let soils = smoothstep(-0.3, 0.35, n_big);
    var soil = mix(desert, mix(desert, rock * 1.3, 0.35), soils);
    soil = mix(mix(tundra, rock * 1.1, 0.4), soil, hot) * (0.94 + 0.16 * n_mid);
    var normal = nrm;
    var sand_share = 0.0;
    let arid = smoothstep(0.34, 0.12, m) * hot;
    let flat_g = 1.0 - smoothstep(0.004, 0.03, slope);
    if (arid > 0.0 && !DRY) {
        // Stone pavement darkened by its varnish, crossed by the pale beds of dry rivers.
        soil = mix(soil, soil * 0.74 + rock * 0.16, arid * smoothstep(-0.1, 0.3, n_mid) * 0.55);
        soil = mix(soil, beach * 0.95, arid * stream * 0.45);
        // Sand gathers in the low basins, far from the slopes that would stop it.
        let sand = arid * smoothstep(0.0, 0.16, n_big + 0.12 * hollow - alt * 1.2) * (1.0 - bare_rock) * (1.0 - smoothstep(0.02, 0.06, slope));
        sand_share = sand;
        if (sand > 0.01) {
            let df = dune_field(d, t1, t2, s2.yxz);
            soil = mix(soil, mix(desert, beach, 0.35) * (0.82 + 0.36 * df.x), sand * 0.92);
            normal = normalize(normal - (t1 * df.y + t2 * df.z) * sand * 1.5);
        }
        // Salt left in the hollows with no way out.
        let salt = smoothstep(0.3, 0.45, hollow + n_fine * 0.2 - n_mid * 0.1) * flat_g * arid * (1.0 - stream);
        soil = mix(soil, mix(beach, vec3f(0.93, 0.91, 0.86), 0.65), salt * 0.7);
    }

    // ---- The plants' own tones, all drawn from the world's flora.
    let lush = smoothstep(0.4, 1.0, m);
    let steppe = mix(dry_col, desert, 0.3);
    let meadow = mix(wet_col, dry_col, 0.3);
    let savanna = mix(mix(dry_col, trop, 0.25), dry_col * vec3f(1.06, 1.0, 0.86), season * 0.5);
    var herb = mix(steppe, meadow, lush);
    herb = mix(herb, mix(savanna, mix(trop, meadow, 0.4), lush), warm);
    // Moss, lichen and dwarf shrubs beyond the last trees.
    let moss = mix(tundra, mix(tundra, wet_col, 0.45), smoothstep(-0.2, 0.3, n_mid + hollow * 0.3)) * (0.92 + 0.2 * n_fine);
    herb = mix(moss, herb, smoothstep(-6.0, 1.0, tc));
    herb *= 1.0 + 0.16 * n_fine + 0.1 * n_mid;

    var wood = mix(wet_col * 0.62, sat(mix(wet_col, tundra, 0.25), 0.8) * vec3f(0.42, 0.45, 0.47), boreal);
    wood = mix(wood, trop * 0.6, warm);
    // Dry woods are paler; stands of every age make the canopy uneven.
    wood = mix(mix(wood, herb, 0.35), wood, smoothstep(0.55, 1.05, m)) * (1.0 + 0.2 * n_fine + 0.12 * n_mid);

    // Worlds of one flora: their own (monobiomes.wgsl).
    let bio = biota();
    var open = 1.0;
    var own_water = 0.0;
    var falls = 0.0;
    if (bio > 0) {
        let at = Place(d, e, m, tc, flat_g, slope, tree_t, plant_t, bare_rock, vec3f(n_big, n_mid, n_fine));
        let usual = Mono(trees, forest, grass, sward, soil, herb, wood, 1.0, 0.0, bare_rock, 0.0);
        var o = usual;
        if (TROPIC) { o = tropic_ground(bio, at, usual, stream); } else if (bio < CASCADE) { o = mono_ground(bio, at, usual); } else { o = ocean_ground(bio, at, usual, stream); }
        bare_rock = o.bare;
        falls = o.falls;
        trees = o.trees;
        forest = o.forest;
        grass = o.grass;
        sward = o.sward;
        soil = o.soil;
        herb = o.herb;
        wood = o.wood;
        open = o.open;
        own_water = o.pond;
        if (DRY) {
            normal = normalize(mix(normal, d, own_bury) - own_lean);
            m = own_damp;
        }
    }

    var col = mix(soil, herb, sward);
    // Scattered trees and scrub in the open country, denser along the streams.
    let sparse = smoothstep(0.16, 0.6, m + 0.25 * stream) * tree_t * (1.0 - bare_rock) * (1.0 - forest) * open;
    let groves = fbm_f(d * 900.0 + s2.zxy, octaves_for(900.0, mf, 2.1, 6.0), 2.1, 0.6);
    col = mix(col, mix(wood, herb, 0.2), cover(sparse * 0.42, groves, mix(0.45, 0.1, seen(1.0 / 900.0))) * 0.75);
    col = mix(col, wood, forest);

    // Bare rock, in the layers of its crust where the relief is a simulated one.
    var stone = rock * (0.95 + 0.25 * n_fine);
    if (g.hd.x > 0.0) {
        let z = (e + g.v[3].x + strata_offset(d) + n_fine * 0.002) / 0.02;
        let k = floor(z);
        let layer = mix(stratum(k), stratum(k + 1.0), smoothstep(0.82, 0.98, fract(z)));
        stone = mix(stone, layer, 0.4 * g.hd.x);
    }
    stone = mix(stone, mix(stone, soil, 0.5), hot * smoothstep(0.5, 0.2, m));
    // In wet climates plants cling even to the slopes.
    col = mix(col, stone, bare_rock * mix(0.92, 0.5, lush * tree_t));

    if (falls > 0.0) { col = mix(col, vec3f(0.60, 0.66, 0.68), falls * 0.8); }

    // ---- Wet lands: mangroves and reed beds by the shore, thaw ponds on the frozen plains.
    var pond = 0.0;
    let marsh = (1.0 - smoothstep(0.002, 0.012, e)) * flat_g * smoothstep(0.55, 0.95, m) * smoothstep(-6.0, 0.0, tc);
    if (marsh > 0.0) {
        col = mix(col, mix(wet_col * 0.6, trop * 0.48, warm), marsh * 0.65);
        let ck = fbm_f(d * 700.0 + s2.yzx, octaves_for(700.0, mf, 2.1, 6.0), 2.1, 0.55);
        // Creeks: the winding zero-lines of the noise.
        pond = (1.0 - smoothstep(0.02, 0.05, abs(ck))) * marsh * seen(1.0 / 700.0) * smoothstep(0.0, 0.2, n_mid + 0.1);
    }
    let bog = smoothstep(1.0, -3.0, tc) * smoothstep(-14.0, -9.0, tc) * flat_g * smoothstep(0.3, 0.6, m);
    if (bog > 0.0) {
        let pn = fbm_f(d * 450.0 + s2.zxy, octaves_for(450.0, mf, 2.1, 5.0), 2.1, 0.55);
        pond = max(pond, smoothstep(0.4, 0.47, pn + n_mid * 0.3) * bog * seen(1.0 / 450.0));
        col *= 1.0 - 0.1 * bog;
    }
    if (bio > 0) { pond = max(pond, own_water); }
    var pond_col = mix(g.v[7].rgb, g.v[6].rgb, 0.3) * 0.8;
    // Peat stains the water of the lakes and marshes.
    if (bio == LAKES || bio == MARSH || bio == SILT) { pond_col = pond_col * 0.35 + vec3f(0.008, 0.009, 0.006); }
    if (TROPIC) { pond_col = mix(pond_col, own_pool.yzw, own_pool.x); }
    col = mix(col, pond_col, pond);

    // The beach: a thin rim, none under the cliffs nor among the mangroves.
    let rim = (0.0004 + 0.0008 * (n_mid * 0.5 + 0.5)) * (1.0 - 0.7 * steep);
    col = mix(mix(beach, col, 0.5 * marsh), col, smoothstep(0.0, rim, e));

    gr_make = vec4f(trees, max(sward, 0.6 * grass), sand_share * (1.0 - sward), bare_rock);
    if (TROPIC) { gr_make.z = own_step; }
    if (DRY) { gr_make.w = max(gr_make.w, own_wall); }
    gr_life = vec2f(m, tc);

    // Hollows in their own shade, crests a little worn.
    col *= 1.0 + 0.14 * curv;
    return Ground(max(col, vec3f(0.0)), normal, pond, forest);
}

@compute @workgroup_size(8, 8, 1)
fn materials_living(@builtin(global_invocation_id) id0: vec3u) {
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let m = materials_at(id, n);
    textureStore(surface_out, vec2i(id.xy), i32(id.z), m.surface);
    textureStore(albedo_out, vec2i(id.xy), i32(id.z), m.albedo);
    textureStore(material_out, vec2i(id.xy), i32(id.z), m.material);
}

// The same ground for the ground view (planetgen-render's ground.wgsl), which draws the relief
// from the heights themselves and grows the plants one by one: in place of the normal, what the
// ground is made of; in the material, water, snow, water balance and temperature.
@compute @workgroup_size(8, 8, 1)
fn materials_ground(@builtin(global_invocation_id) id0: vec3u) {
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let m = materials_at(id, n);
    textureStore(surface_out, vec2i(id.xy), i32(id.z), gr_make);
    textureStore(albedo_out, vec2i(id.xy), i32(id.z), vec4f(m.albedo.rgb, 0.0));
    textureStore(material_out, vec2i(id.xy), i32(id.z), vec4f(m.material.x, gr_snow, gr_life));
}
