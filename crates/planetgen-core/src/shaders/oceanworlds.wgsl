// The ocean worlds of one flora (Preset::biota 12 to 22): what covers their islands, and what
// grows in their seas. Appended to monobiomes.wgsl. As there, coasts, relief and rivers are left
// alone, and what a texel cannot hold is replaced by its mean.

const CASCADE: i32 = 12;
const CLIFFS: i32 = 13;
const SILT: i32 = 14;
const MISTS: i32 = 15;
const KELP: i32 = 16;
const PINKSEA: i32 = 17;
const COLUMNS: i32 = 18;
const TIDES: i32 = 19;
const SHELLS: i32 = 20;
const REEFS: i32 = 21;
const ISLES: i32 = 22;

// How high the tide climbs, in units of height (some 20 km): as in ground_ocean.wgsl.
fn tide_reach(b: i32) -> f32 {
    if (b == TIDES) { return 0.0021; }
    if (b == SHELLS) { return 0.0010; }
    return 0.0005;
}

// The ground the tide leaves bare, by height above the sea: 1 at the water, 0 out of its reach.
fn strand_at(d: vec3f, e: f32) -> f32 {
    let reach = tide_reach(biota());
    let n = noise_at(d, 1500.0, g.v[5].yzx, 9.0) * seen(1.0 / 1500.0);
    return 1.0 - smoothstep(0.4 * reach, reach, e + 0.45 * reach * n);
}

// Pools left by the tide, in chains along the runnels.
fn tide_pools(d: vec3f, s: vec3f) -> f32 {
    var w = 0.0;
    var f = 1700.0;
    for (var i = 0; i < 5; i++) {
        let v = seen(0.5 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 1.9, d.z) * f + s + f32(i) * 7.1;
        w = max(w, smoothstep(0.24, 0.29, fbm_f(q + warp3(q * 0.6) * 0.4, octaves_for(f, max_freq(), 2.1, 5.0), 2.1, 0.5)) * v);
        f *= 2.9;
    }
    return w;
}

// A meadow of the climate's own colours, without the bare ground of the dry countries: the sea
// is never far from these lands.
fn island_green(o: ptr<function, Mono>, p: Place) {
    let damp = smoothstep(-0.02, 0.22, p.m) * p.plant_t * (1.0 - p.rocky);
    (*o).sward = max((*o).sward, damp * 0.95);
    (*o).grass = max((*o).grass, damp);
}

fn ocean_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let beach = g.v[8].rgb;
    let dry = g.v[9].rgb;
    let wet = g.v[10].rgb;
    let highland = g.v[11].rgb;
    let rock = g.v[12].rgb;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    let land = 1.0 - p.rocky;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.2 * n_fine + 0.12 * stand2;
    let strand = strand_at(d, p.e);
    switch (b) {
        case CASCADE: {
            // Rain forest from the tide line to the crests, moss on what it leaves bare.
            island_green(&o, p);
            let t = smoothstep(-0.02, 0.16, p.m) * p.tree_t * (1.0 - 0.55 * p.rocky);
            let glade = smoothstep(0.4, 0.5, stand2 + 0.2 * n_mid) * 0.7;
            o.trees = t * (1.0 - glade);
            o.forest = o.trees * 0.97;
            var w = mix(vec3f(0.018, 0.045, 0.028), vec3f(0.045, 0.085, 0.030), smoothstep(-0.25, 0.3, stand + 0.4 * stand2));
            w = mix(w, vec3f(0.095, 0.115, 0.035), smoothstep(0.3, 0.48, stand2 - 0.3 * stand) * 0.6);
            o.wood = mix(w, wet * 0.8, 0.35) * grain;
            o.herb = mix(vec3f(0.085, 0.12, 0.035), vec3f(0.13, 0.13, 0.05), smoothstep(-0.2, 0.35, n_mid)) * grain;
            o.soil = mix(o.soil, vec3f(0.075, 0.085, 0.04), 0.6);
            o.bare = p.rocky * 0.6;
            // White water in the ravines.
            o.falls = stream * smoothstep(0.03, 0.10, p.slope) * smoothstep(-6.0, 0.0, p.tc);
        }
        case CLIFFS: {
            // Turf and heather cropped by the wind; trees only in the lee; rock at every step.
            island_green(&o, p);
            let lee = smoothstep(0.12, 0.34, stand2 + 0.3 * stand) * p.tree_t * land * smoothstep(0.1, 0.4, p.m);
            o.trees = lee * 0.8;
            o.forest = lee * 0.75;
            let turf = mix(vec3f(0.13, 0.155, 0.055), vec3f(0.20, 0.185, 0.085), smoothstep(-0.25, 0.35, n_mid + 0.4 * stand2));
            let heath = mix(vec3f(0.15, 0.085, 0.11), vec3f(0.11, 0.08, 0.055), smoothstep(-0.1, 0.3, stand2));
            o.herb = mix(turf, heath, smoothstep(0.02, 0.3, stand - 0.3 * n_fine) * 0.75) * grain;
            o.wood = mix(vec3f(0.05, 0.07, 0.032), wet * 0.7, 0.4) * grain;
            let slab = smoothstep(0.2, 0.42, n_fine + 0.5 * fray + 0.25 * n_mid);
            o.soil = mix(mix(rock, highland, 0.25) * 0.85, vec3f(0.105, 0.105, 0.065), smoothstep(-0.2, 0.3, n_mid + 0.5 * n_fine) * 0.8);
            o.sward *= 1.0 - 0.8 * slab;
            o.bare = max(p.rocky, smoothstep(0.012, 0.05, p.slope + n_fine * 0.012));
            o.open = 0.15;
        }
        case SILT: {
            // Mud, reeds and flooded alder woods, cut by creeks.
            island_green(&o, p);
            let low = p.flat_g * smoothstep(-5.0, 1.0, p.tc) * (1.0 - smoothstep(0.03, 0.10, p.e));
            let c = channels(d, s);
            o.pond = max(c.x, tide_pools(d, s) * 0.9 * smoothstep(-0.1, 0.25, stand)) * low;
            let reeds = max(c.y, smoothstep(-0.05, 0.2, stand2)) * low * (1.0 - o.pond);
            var h = mix(mix(dry, wet, 0.4), mix(sat(beach, 0.9), dry, 0.4) * 0.95, reeds * 0.8);
            h = mix(h, vec3f(0.06, 0.052, 0.034), max(strand, smoothstep(0.2, 0.45, -n_fine) * 0.6) * low * 0.8);
            o.herb = h * grain;
            let hump = smoothstep(0.02, 0.22, stand - 0.4 * stand2) * (1.0 - strand) * p.tree_t * land;
            o.trees = mix(max(o.trees, hump), hump, low);
            o.forest = mix(max(o.forest, hump * 0.85), hump * 0.85, low);
            o.wood = mix(vec3f(0.055, 0.075, 0.028), wet, 0.35) * grain;
            o.soil = mix(o.soil, vec3f(0.075, 0.065, 0.042), 0.7);
        }
        case MISTS: {
            // Cloud forest: every surface carries another plant.
            island_green(&o, p);
            let t = smoothstep(-0.02, 0.2, p.m) * p.tree_t * (1.0 - 0.6 * p.rocky);
            let heath = smoothstep(0.24, 0.4, stand2 + 0.35 * n_mid);
            o.trees = t * (1.0 - 0.85 * heath);
            o.forest = o.trees * 0.95;
            var w = mix(vec3f(0.035, 0.07, 0.04), vec3f(0.085, 0.125, 0.06), smoothstep(-0.25, 0.3, stand + 0.4 * stand2));
            // Beards of lichen turn whole stands grey.
            w = mix(w, vec3f(0.17, 0.19, 0.145), smoothstep(0.12, 0.4, -stand2 + 0.2 * stand) * 0.6);
            o.wood = w * grain;
            o.herb = mix(vec3f(0.10, 0.14, 0.05), vec3f(0.19, 0.16, 0.09), smoothstep(-0.2, 0.35, stand)) * grain;
            o.soil = mix(o.soil, vec3f(0.07, 0.075, 0.045), 0.7);
            o.bare = p.rocky * 0.6;
        }
        case KELP: {
            // Bare capes tarred by the wrack, dunes, low woods bent by the wind.
            island_green(&o, p);
            let grove = smoothstep(0.05, 0.24, stand2 + 0.4 * stand) * p.tree_t * land * smoothstep(0.1, 0.35, p.m);
            o.trees = max(o.trees * 0.6, grove * 0.85);
            o.forest = max(o.forest * smoothstep(0.3, 0.05, -stand2), grove * 0.8);
            o.herb = mix(vec3f(0.15, 0.155, 0.06), vec3f(0.26, 0.22, 0.115), smoothstep(-0.2, 0.35, n_mid)) * grain;
            o.wood = mix(vec3f(0.06, 0.075, 0.028), wet, 0.35) * grain;
            // Lines of wrack left by each tide.
            let lines = smoothstep(0.55, 0.95, sin(p.e * 9000.0 + 4.0 * n_fine + 5.0 * fray)) * seen(1.0 / 4000.0) * 0.7 + 0.2;
            let wrack = strand * lines;
            o.soil = mix(o.soil, vec3f(0.06, 0.05, 0.02), wrack);
            o.herb = mix(o.herb, mix(beach * 0.8, vec3f(0.06, 0.05, 0.02), lines), strand * 0.9);
            o.trees *= 1.0 - strand;
            o.forest *= 1.0 - strand;
        }
        case PINKSEA: {
            // The bloom has come ashore: rose lawns, plum thickets, crusts of dried weed.
            island_green(&o, p);
            let t = smoothstep(0.0, 0.2, stand2 + 0.4 * stand + (p.m - 0.5) * 0.3) * p.tree_t * land * smoothstep(0.08, 0.35, p.m);
            o.trees = max(o.trees * 0.8, t * 0.85);
            o.forest = max(o.forest * 0.8, t * 0.8);
            var w = mix(vec3f(0.17, 0.045, 0.085), vec3f(0.33, 0.12, 0.17), smoothstep(-0.25, 0.3, stand));
            w = mix(w, vec3f(0.085, 0.07, 0.045), smoothstep(0.22, 0.42, -stand2) * 0.8);
            o.wood = w * grain;
            var h = mix(vec3f(0.36, 0.20, 0.21), vec3f(0.20, 0.155, 0.085), smoothstep(-0.15, 0.3, n_mid - 0.4 * stand2));
            h = mix(h, vec3f(0.50, 0.33, 0.31), smoothstep(0.2, 0.45, stand2 + 0.3 * n_fine) * 0.5);
            o.herb = mix(h, vec3f(0.40, 0.13, 0.20), strand * 0.55) * grain;
            o.trees *= 1.0 - strand;
            o.forest *= 1.0 - strand;
        }
        case COLUMNS: {
            // Flows of basalt one over the other: black pavements, moss in the joints, turf on
            // the oldest ones.
            let old = smoothstep(-0.18, 0.2, stand + 0.4 * n_mid);
            island_green(&o, p);
            o.sward *= mix(0.22, 0.9, old);
            let q = d * 24000.0 + s;
            let v = seen(1.0 / 24000.0);
            var id = vec3f(0.5);
            if (v > 0.0) { id = cells_id(q); }
            let tone = mix(0.5, id.y, v);
            o.soil = mix(vec3f(0.030, 0.030, 0.034), vec3f(0.085, 0.082, 0.082), tone) * (1.0 - 0.5 * v * (1.0 - smoothstep(0.0, 0.07, id.x)));
            // Rust where the rain runs, grey-green lichen on the crowns.
            o.soil = mix(o.soil, vec3f(0.12, 0.06, 0.03), smoothstep(0.22, 0.45, stand2) * 0.45);
            o.soil = mix(o.soil, vec3f(0.17, 0.18, 0.145), smoothstep(0.2, 0.45, n_fine + 0.4 * fray) * 0.4);
            o.herb = mix(vec3f(0.095, 0.14, 0.03), vec3f(0.15, 0.15, 0.07), smoothstep(-0.2, 0.3, stand2)) * grain;
            let t = smoothstep(0.05, 0.25, stand2 + 0.3 * stand) * old * p.tree_t * land * smoothstep(0.12, 0.4, p.m);
            o.trees = t * 0.75;
            o.forest = t * 0.65;
            o.wood = vec3f(0.045, 0.065, 0.032) * grain;
            o.bare = max(p.rocky, smoothstep(0.015, 0.055, p.slope));
            o.open = 0.2;
            o.falls = stream * smoothstep(0.03, 0.10, p.slope) * smoothstep(-6.0, 0.0, p.tc);
        }
        case TIDES: {
            // Flats without end between the tides, salt meadows behind them, then dunes and woods.
            island_green(&o, p);
            let flats = strand * p.flat_g;
            let salt = (1.0 - smoothstep(0.0025, 0.0075, p.e + 0.002 * stand2)) * p.flat_g * (1.0 - flats);
            let c = channels(d, s);
            o.pond = max(max(c.x, tide_pools(d, s)) * flats, c.x * salt * 0.9) * smoothstep(-6.0, -1.0, p.tc);
            let sand = mix(beach * 0.62, vec3f(0.26, 0.22, 0.155), smoothstep(-0.25, 0.3, stand2));
            // Eelgrass and green slime on the lowest flats.
            let weed = smoothstep(0.08, 0.3, stand + 0.4 * n_fine);
            let samphire = mix(vec3f(0.16, 0.175, 0.075), vec3f(0.30, 0.10, 0.065), smoothstep(0.02, 0.32, stand2 + 0.3 * fray));
            let meadow = mix(vec3f(0.125, 0.155, 0.055), vec3f(0.235, 0.215, 0.105), smoothstep(-0.2, 0.35, n_mid));
            o.herb = mix(mix(sat(o.herb, 0.6) * 0.7, meadow, 0.7) * grain, samphire * grain, salt);
            o.wood = mix(vec3f(0.05, 0.08, 0.028), sat(o.wood, 0.7), 0.4);
            o.herb = mix(o.herb, mix(sand, vec3f(0.095, 0.125, 0.04), weed * 0.6), flats);
            o.soil = mix(o.soil, sand, flats);
            o.trees *= (1.0 - flats) * (1.0 - 0.95 * salt);
            o.forest *= (1.0 - flats) * (1.0 - 0.95 * salt);
            o.open = (1.0 - flats) * (1.0 - salt);
        }
        case SHELLS: {
            // Raised beaches of shell, bleached; thin steppe on their dust.
            island_green(&o, p);
            o.sward *= mix(0.35, 0.85, smoothstep(-0.2, 0.25, stand));
            let banks = smoothstep(0.0, 0.3, noise_at(d, 700.0, s.zxy, 8.0) + 0.3 * fray);
            let chalk = vec3f(0.62, 0.57, 0.48);
            o.soil = mix(mix(dry, rock, 0.35) * 0.8, chalk, max(banks * 0.7, strand)) * (1.0 + 0.22 * n_fine);
            o.herb = mix(vec3f(0.24, 0.22, 0.115), vec3f(0.15, 0.165, 0.07), smoothstep(-0.2, 0.35, n_mid)) * grain;
            o.herb = mix(o.herb, chalk * 0.9, strand * 0.85);
            let t = smoothstep(0.12, 0.32, stand2 + 0.3 * stand) * p.tree_t * land * smoothstep(0.1, 0.4, p.m) * (1.0 - strand);
            o.trees = t * 0.7;
            o.forest = t * 0.6;
            o.wood = vec3f(0.085, 0.095, 0.045) * grain;
            o.open = 0.35 * (1.0 - strand);
        }
        case REEFS, ISLES: {
            // Coral sand, a belt of palms behind the beach, broadleaved jungle inland.
            island_green(&o, p);
            let lush = smoothstep(0.0, 0.3, p.m) * p.tree_t * land;
            let belt = (1.0 - smoothstep(0.004, 0.012, p.e + 0.004 * stand2)) * (1.0 - strand) * p.tree_t;
            let glade = smoothstep(0.26, 0.42, stand2 + 0.3 * n_mid);
            let more = select(0.85, 1.0, b == ISLES);
            o.trees = max(lush * (1.0 - glade) * more, belt * 0.7) * (1.0 - strand);
            o.forest = o.trees * 0.95;
            var w = mix(vec3f(0.035, 0.085, 0.022), vec3f(0.095, 0.15, 0.035), smoothstep(-0.25, 0.3, stand + 0.4 * stand2));
            w = mix(w, vec3f(0.15, 0.175, 0.055), belt * 0.6);
            o.wood = mix(w, wet * 0.8, 0.25) * grain;
            o.herb = mix(vec3f(0.16, 0.19, 0.06), vec3f(0.27, 0.25, 0.12), smoothstep(-0.15, 0.35, n_mid)) * grain;
            o.herb = mix(o.herb, beach * 0.8, strand);
            o.soil = mix(o.soil, beach * 0.72, 0.4 + 0.6 * strand);
        }
        default: {}
    }
    return o;
}

// Swirls drawn out by the currents.
fn swirl(d: vec3f, f: f32, s: vec3f) -> f32 {
    let q = d * f + s;
    return fbm_f(q + warp3(q * 0.35) * 1.1 + warp3(q * 1.3) * 0.25, octaves_for(f, max_freq(), 2.1, 11.0), 2.1, 0.55);
}

// The sea of these worlds: `col` as any sea has it, `depth` in units of height, `tc` deg C.
fn ocean_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let beach = g.v[8].rgb;
    let rock = g.v[12].rgb;
    let shallow = g.v[6].rgb;
    let thaw = smoothstep(-6.0, -1.0, tc);
    var col = col0;
    // Cold or stained seas have none of the glare of a lagoon.
    let calm = exp(-depth / 0.05);
    if (b == CASCADE || b == CLIFFS || b == MISTS || b == COLUMNS) { col = mix(col, sat(col, 0.62) * 0.55, calm); }
    if (b == PINKSEA) { col = mix(col, sat(col, 0.7) * 0.62, calm); }
    if (b == KELP) { col = mix(col, sat(col, 0.65) * 0.5, calm); }
    if (b == REEFS || b == ISLES || b == TIDES || b == SHELLS) { col = mix(col, sat(col, 0.85) * 0.8, calm); }
    var c = 0.0;
    let near = exp(-depth / 0.004);
    let shelf = exp(-depth / 0.03);
    let fine = noise_at(d, 1900.0, s.zyx, 9.0) * seen(1.0 / 1900.0);
    switch (b) {
        case CASCADE: {
            // Brown forests along the rocks, foam torn off by the swell.
            c = smoothstep(0.05, 0.2, swirl(d, 420.0, s) + 0.2 * near - 0.1) * exp(-depth / 0.003) * 0.8;
            col = mix(col, vec3f(0.045, 0.045, 0.018), c * 0.75);
            col = mix(col, vec3f(0.55, 0.62, 0.62), exp(-depth / 0.00035) * smoothstep(-0.05, 0.25, fine) * 0.6);
        }
        case CLIFFS: {
            col = mix(col, rock * vec3f(0.6, 0.8, 0.85), exp(-depth / 0.0012) * smoothstep(-0.1, 0.25, fine) * 0.6);
            col = mix(col, vec3f(0.62, 0.68, 0.68), exp(-depth / 0.0007) * smoothstep(-0.02, 0.2, swirl(d, 1500.0, s) + 0.1) * 0.7);
        }
        case SILT: {
            // Plumes of mud, and islands of floating plants.
            let mud = smoothstep(-0.3, 0.35, swirl(d, 60.0, s)) * exp(-depth / 0.012);
            col = mix(col, vec3f(0.155, 0.135, 0.065), mud * 0.75);
            c = smoothstep(0.12, 0.22, swirl(d, 700.0, s.yzx) + 0.12 * near) * exp(-depth / 0.005) * thaw;
            col = mix(col, vec3f(0.075, 0.115, 0.03) * (1.0 + 0.5 * fine), c * 0.9);
        }
        case MISTS: {
            // Water stained by the peat of the forests.
            col = mix(col, vec3f(0.045, 0.05, 0.03), near * 0.55 * smoothstep(-0.35, 0.3, swirl(d, 150.0, s)));
        }
        case KELP: {
            // Forests as wide as countries, thinning towards the open sea into drifting rafts.
            let land = noise_at(d, 3.0, s.zxy, 5.0);
            let bed = swirl(d, 11.0, s) + 0.5 * noise_at(d, 240.0, s.yxz, 11.0) + 0.5 * land;
            c = smoothstep(0.0, 0.2, bed + 0.42 * shelf - 0.12) * mix(0.7, 1.0, shelf) * thaw;
            // Lanes of open water between the crowns.
            c *= 1.0 - 0.85 * (1.0 - smoothstep(0.02, 0.07, abs(noise_at(d, 1100.0, s, 7.0)))) * seen(1.0 / 1100.0);
            let weed = mix(vec3f(0.060, 0.055, 0.014), vec3f(0.155, 0.125, 0.030), smoothstep(-0.3, 0.3, fine + bed * 0.5));
            col = mix(col * mix(vec3f(1.0), vec3f(0.8, 0.85, 0.6), shelf), weed, c * 0.88);
        }
        case PINKSEA: {
            // Mats of rose weed and clear water between them, streaked by the wind.
            let bloom = swirl(d, 4.5, s) + 0.35 * swirl(d, 60.0, s.yzx) + 0.3 * swirl(d, 700.0, s.zxy);
            c = smoothstep(-0.05, 0.42, bloom + 0.4 * shelf - 0.08) * thaw;
            let mat = mix(vec3f(0.36, 0.075, 0.17), vec3f(0.62, 0.27, 0.33), smoothstep(-0.25, 0.35, bloom + 0.6 * fine));
            col = mix(mix(col, vec3f(0.10, 0.045, 0.10), 0.5 * shelf), mat, c * 0.8);
            c *= 0.9;
        }
        case COLUMNS: {
            // The pavements go on under the water; little lives there but dark weed.
            let q = d * 24000.0 + s;
            let v = seen(1.0 / 24000.0);
            var id = vec3f(0.5);
            if (v > 0.0) { id = cells_id(q); }
            let slab = vec3f(0.028, 0.04, 0.045) * mix(1.0, 0.5 + id.y, v);
            col = mix(col, slab, exp(-depth / 0.0022) * 0.8);
            col = mix(col, vec3f(0.55, 0.62, 0.62), exp(-depth / 0.0004) * smoothstep(0.0, 0.25, fine) * 0.55);
        }
        case TIDES: {
            // Banks just under the surface, combed by the ebb.
            let bars = noise_at(d * vec3f(1.0, 2.2, 1.0), 260.0, s, 10.0);
            let cut = channels(d, s);
            let up = exp(-depth / 0.0035);
            let bank = smoothstep(-0.12, 0.18, bars + 0.25 * up) * up * (1.0 - 0.9 * cut.x);
            col = mix(col, mix(beach * vec3f(0.5, 0.56, 0.46), vec3f(0.25, 0.27, 0.17), smoothstep(-0.2, 0.3, fine)), bank * 0.85);
            c = smoothstep(0.14, 0.3, swirl(d, 900.0, s.yzx)) * up * thaw * 0.8;
            col = mix(col, vec3f(0.055, 0.085, 0.03), c * 0.7);
        }
        case SHELLS: {
            // Milky water over beds of shells.
            let milk = exp(-depth / 0.006) * smoothstep(-0.35, 0.3, swirl(d, 90.0, s));
            col = mix(col, vec3f(0.30, 0.46, 0.45), milk * 0.6);
            c = smoothstep(0.0, 0.16, noise_at(d, 800.0, s, 9.0) + 0.15 * near) * exp(-depth / 0.0022);
            col = mix(col, vec3f(0.55, 0.52, 0.42) * (1.0 + 0.4 * fine), c * 0.7);
        }
        case REEFS, ISLES: {
            // A barrier along a line of depth, a lagoon behind it dotted with heads of coral,
            // passes through it where rivers and currents keep it open.
            let big = select(0.45, 1.0, b == REEFS);
            let warm = smoothstep(12.0, 19.0, tc);
            let far = 0.0065 * big * (1.0 + 0.9 * noise_at(d, 30.0, s, 6.0) + 0.35 * noise_at(d, 260.0, s.yzx, 8.0));
            let x = (depth - far) / (far * 0.32);
            let gate = smoothstep(0.03, 0.09, abs(noise_at(d, 170.0, s.zxy, 5.0)));
            let wall = exp(-x * x) * gate * smoothstep(-0.3, 0.15, noise_at(d, 24.0, s.yxz, 5.0) + 0.1);
            let lagoon = (1.0 - smoothstep(-1.2, 0.4, x));
            col = mix(col, mix(vec3f(0.06, 0.40, 0.40), beach * vec3f(0.24, 0.50, 0.46), smoothstep(-0.2, 0.35, noise_at(d, 500.0, s, 8.0) + 0.4 * near)), lagoon * 0.72 * mix(0.4, 1.0, warm));
            var heads = 0.0;
            var f = 1500.0;
            for (var i = 0; i < 4; i++) {
                let v = seen(0.6 / f);
                if (v <= 0.0) { break; }
                let q = d * f + s + f32(i) * 3.3;
                let id = cells_id(q + warp3(q * 0.9) * 0.3);
                heads = max(heads, smoothstep(0.22, 0.4, id.x) * step(0.62, id.y) * v);
                f *= 3.1;
            }
            // Spurs and grooves on the seaward side.
            let spur = 0.65 + 0.35 * smoothstep(-0.1, 0.1, noise_at(d, 3400.0, s.yzx, 6.0)) * seen(1.0 / 3400.0);
            c = max(wall * spur, heads * lagoon * 0.8) * warm;
            let kind = noise_at(d, 1300.0, s.zyx, 8.0);
            var coral = mix(vec3f(0.22, 0.165, 0.075), vec3f(0.34, 0.20, 0.15), smoothstep(-0.05, 0.25, kind));
            coral = mix(coral, vec3f(0.17, 0.21, 0.13), smoothstep(0.05, 0.3, -kind));
            col = mix(col, coral * 0.75, c * 0.88);
            // Swell breaking on the barrier.
            let brk = exp(-(x - 0.75) * (x - 0.75) * 9.0) * wall * smoothstep(-0.05, 0.2, fine + 0.05);
            col = mix(col, vec3f(0.72, 0.78, 0.77), brk * 0.45 * smoothstep(-0.05, 0.2, noise_at(d, 9000.0, s, 6.0) + 0.12) * warm);
        }
        default: {}
    }
    gr_make = vec4f(c, 0.0, 0.0, 0.0);
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
