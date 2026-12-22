// The living worlds that belong to one flora (Preset::biota): what covers their ground in place
// of the climate's usual woods and meadows. Appended to biomes.wgsl, which calls mono_ground once
// it knows the water, the warmth and the usual covers. Coasts, relief and rivers are left alone.
//
// As in biomes.wgsl, what a texel cannot hold is replaced by its mean, so that a world keeps its
// tone from orbit to the ground.

const RETINAL: i32 = 1;
const WOODED: i32 = 2;
const LAKES: i32 = 3;
const MILD: i32 = 4;
const FUNGAL: i32 = 5;
const SAKURA: i32 = 6;
const MOSSY: i32 = 7;
const MARSH: i32 = 8;
const CAROTENE: i32 = 9;
const GIANT: i32 = 10;
const PETRIFIED: i32 = 11;

fn biota() -> i32 { return i32(g.city[5].w + 0.5); }

struct Mono {
    trees: f32,   // climate's share of woods, then the drawn one
    forest: f32,
    grass: f32,
    sward: f32,
    soil: vec3f,
    herb: vec3f,
    wood: vec3f,
    open: f32,    // scattered trees in the open country
    pond: f32,
    bare: f32,    // bare rock
    falls: f32,   // white water
}

// What mono_ground is told of the place.
struct Place {
    d: vec3f,
    e: f32,
    m: f32,       // water balance
    tc: f32,      // deg C
    flat_g: f32,
    slope: f32,
    tree_t: f32,
    plant_t: f32,
    rocky: f32,
    n: vec3f,     // noises: countries, regions, stands
}

fn warp3(q: vec3f) -> vec3f { return vec3f(snoise(q), snoise(q + vec3f(5.2, 1.3, 7.1)), snoise(q + vec3f(9.4, 3.8, 0.6))); }

fn noise_at(d: vec3f, f: f32, s: vec3f, oct: f32) -> f32 {
    return fbm_f(d * f + s, octaves_for(f, max_freq(), 2.1, oct), 2.1, 0.55);
}

// Vessels: trunks that branch into finer and finer ones, each generation richer beside the one
// before, down to capillaries; the heart of the meshes stays bare. x: cover, y: great trunks.
fn vessels(d: vec3f, s: vec3f) -> vec2f {
    var bare = 1.0;
    var trunk = 0.0;
    var near = 1.0;
    var f = 7.0;
    for (var i = 0; i < 6; i++) {
        let fi = f32(i);
        let v = seen(0.22 / f);
        if (v <= 0.0) {
            bare *= 1.0 - 0.14 * near;
        } else {
            let q = d * f + s.yzx + vec3f(fi * 3.7);
            let b = cell_border(q + warp3(q * 0.6) * 0.45 + warp3(q * 2.3) * 0.13 + warp3(q * 7.0) * 0.035);
            // Each vessel swells and thins along its course.
            let w = mix(0.025, 0.17, pow(smoothstep(-0.7, 0.75, snoise(q * 0.4 + vec3f(8.1, fi, 2.2))), 1.5)) * mix(0.3, 1.15, near);
            let one = 1.0 - smoothstep(w * 0.72, w, b);
            bare *= 1.0 - mix(min(w * 1.4, 0.3), one, v);
            if (i < 2) { trunk = max(trunk, (1.0 - smoothstep(0.0, w * 0.8, b)) * v); }
            near = mix(near, exp(-b * 3.2), 0.65 * v);
        }
        f *= 3.1;
    }
    return vec2f(1.0 - bare, trunk);
}

// Lakes left by the ice: basins of every size, drawn out along its flow. x: water, y: shores.
fn glacial_lakes(d: vec3f, s: vec3f, many: f32) -> vec2f {
    var water = 0.0;
    var shore = 0.0;
    var f = 75.0;
    for (var i = 0; i < 5; i++) {
        let v = seen(0.5 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x + d.y * 0.35, d.y * 0.55, d.z - d.y * 0.25) * f + s + vec3f(f32(i) * 5.3);
        let n = fbm_f(q + warp3(q * 0.7) * 0.35, octaves_for(f, max_freq(), 2.1, 6.0), 2.1, 0.5);
        let th = mix(0.5, 0.1, many) + 0.02 * f32(i);
        water = max(water, smoothstep(th, th + 0.025, n) * v);
        shore = max(shore, smoothstep(th - 0.16, th, n) * v);
        f *= 3.3;
    }
    return vec2f(water, shore);
}

// Channels that wander and meet, from the arms of a delta to the ditches between the reeds.
fn channels(d: vec3f, s: vec3f) -> vec2f {
    var water = 0.0;
    var bank = 0.0;
    var f = 110.0;
    for (var i = 0; i < 5; i++) {
        let v = seen(0.2 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.zxy + vec3f(f32(i) * 4.1);
        let n = abs(fbm_f(q + warp3(q * 0.8) * 0.3, octaves_for(f, max_freq(), 2.1, 4.0), 2.1, 0.45));
        let w = mix(0.003, 0.05, pow(smoothstep(-0.5, 0.75, snoise(q * 0.3 + vec3f(3.3))), 1.6));
        water = max(water, (1.0 - smoothstep(w * 0.75, w, n)) * v);
        bank = max(bank, (1.0 - smoothstep(w, w * 3.2, n)) * v);
        f *= 3.0;
    }
    return vec2f(water, bank);
}

fn mono_ground(b: i32, p: Place, usual: Mono) -> Mono {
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
    // Stands: which kinds of the flora grow together here.
    // Their edges fray, down to the last clump.
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.2 * n_fine + 0.12 * stand2;
    switch (b) {
        case RETINAL: {
            let v = vessels(d, s);
            let c = v.x * p.tree_t * land * smoothstep(0.03, 0.2, p.m);
            o.trees = c;
            o.forest = c;
            o.open = 0.12;
            // Pale clearings between the vessels, flushed beside them.
            let pale = mix(mix(beach, dry, 0.35), sat(dry, 0.75), smoothstep(-0.3, 0.4, n_mid));
            o.herb = mix(o.herb, pale, 0.75 * smoothstep(-6.0, 2.0, p.tc)) * grain;
            o.wood = mix(wet * 0.8, dry * 0.62, smoothstep(-0.25, 0.4, stand)) * grain;
            o.wood = mix(o.wood, wet * 0.5, v.y * 0.8);
        }
        case WOODED: {
            // Woods wherever there is soil and some rain; glades, and bogs in the hollows.
            let t = smoothstep(0.0, 0.2, p.m) * p.tree_t * land;
            let glade = smoothstep(0.42, 0.5, stand2 + 0.25 * n_mid) * 0.85;
            o.trees = t * (1.0 - glade);
            o.forest = max(o.forest, cover(t * 0.98, n_mid * 0.75, 0.09)) * (1.0 - glade);
            let dark = wet * vec3f(0.5, 0.56, 0.6);
            let light = mix(wet, dry, 0.45) * 0.78;
            var w = mix(dark, light, smoothstep(-0.22, 0.3, stand + 0.4 * stand2));
            // Old growth, and stands about to turn.
            w = mix(w, wet * 0.42, smoothstep(0.2, 0.45, -stand2));
            w = mix(w, mix(dry, beach, 0.25) * 0.7, smoothstep(0.34, 0.5, stand - 0.3 * stand2) * 0.5);
            o.wood = sat(mix(w, o.wood, 0.25), 0.8) * grain;
            o.herb = sat(o.herb, 0.72) * 0.9;
        }
        case LAKES: {
            // (Not by the hollows: they are measured on the texels, water would stop at a patch's edge.)
            let many = smoothstep(-0.6, 0.2, p.n.x) * smoothstep(0.02, 0.3, p.m);
            // Basins scooped out of the rock itself: any ground but the steep one holds them.
            let level = 1.0 - smoothstep(0.07, 0.16, p.slope);
            let l = glacial_lakes(d, s, many);
            o.pond = l.x * level * smoothstep(0.02, 0.15, p.m) * smoothstep(-9.0, -5.0, p.tc);
            // Fens around the water: sedges, then peat mosses, rusty and red.
            let fen = l.y * level * (1.0 - o.pond);
            let peat = mix(sat(mix(dry, beach, 0.2), 0.8), vec3f(0.30, 0.12, 0.06), smoothstep(0.0, 0.4, stand2) * 0.6);
            o.herb = mix(sat(o.herb, 0.72), peat * 0.85, fen * 0.6) * grain;
            o.sward = max(o.sward, fen * p.plant_t);
            o.forest *= 1.0 - fen * 0.75;
            o.trees *= 1.0 - fen * 0.6;
            o.wood = sat(mix(o.wood, mix(wet, dry, 0.5) * 0.7, smoothstep(0.0, 0.35, stand)), 0.8);
        }
        case MILD: {
            // A mild parkland: rounded groves in meadows that flower in drifts.
            let groves = smoothstep(0.02, 0.16, stand2 + 0.45 * stand) * smoothstep(0.12, 0.4, p.m) * p.tree_t * land;
            o.trees = max(o.trees * 0.75, groves * 0.8);
            o.forest = max(o.forest * smoothstep(0.35, 0.1, -stand), groves);
            o.sward = max(o.sward, smoothstep(0.04, 0.2, p.m) * p.plant_t * land * 0.9);
            let gold = mix(dry, beach, 0.35);
            var h = mix(sat(o.herb, 0.72), gold, smoothstep(-0.1, 0.45, n_mid - stand * 0.5) * 0.55);
            let drift = noise_at(d, 700.0, s.yxz, 6.0);
            h = mix(h, vec3f(0.62, 0.55, 0.30), smoothstep(0.16, 0.34, drift) * 0.45);
            h = mix(h, vec3f(0.42, 0.33, 0.50), smoothstep(0.16, 0.34, -drift + 0.2 * stand2) * 0.4);
            o.herb = h * grain;
            o.wood = sat(mix(wet * 0.62, mix(wet, dry, 0.6) * 0.75, smoothstep(-0.2, 0.3, stand)), 0.78) * grain;
        }
        case FUNGAL: {
            // Milky mats, the threads that feed them, and colonies that grow as rings.
            var ring = 0.0;
            var f = 34.0;
            for (var i = 0; i < 4; i++) {
                let v = seen(0.12 / f);
                if (v <= 0.0) { break; }
                ring = max(ring, fairy_rings(d * f + s + warp3(d * f * 0.5) * 0.12, 0.05) * v);
                f *= 3.7;
            }
            let damp = smoothstep(0.12, 0.5, p.m) * p.plant_t * land;
            let hy = filaments(d, 0.03, s.xzy);
            let milk = mix(sat(beach, 0.6), vec3f(0.66, 0.60, 0.55), 0.5);
            var h = mix(sat(dry, 0.85), milk, smoothstep(-0.25, 0.4, n_mid + 0.4 * stand2) * 0.7);
            h = mix(h, milk * 1.1, hy * 0.55);
            o.herb = mix(o.herb, h, damp) * grain;
            o.sward = max(o.sward, damp * 0.9);
            let grove = smoothstep(0.02, 0.2, stand + 0.5 * stand2 + (p.m - 0.6) * 0.45) * damp * p.tree_t;
            o.trees = clamp(max(grove, ring * damp), 0.0, 1.0);
            o.forest = clamp(max(grove * 0.92, ring * damp * 0.85), 0.0, 1.0);
            // Caps: mauve, rusty or cream, a colony at a time.
            var cap = mix(wet * 0.95, vec3f(0.34, 0.15, 0.08), smoothstep(0.05, 0.4, stand2));
            cap = mix(cap, milk * 0.9, smoothstep(0.05, 0.35, -stand2));
            o.wood = cap * grain;
            o.open = 0.25;
        }
        case SAKURA: {
            let t = smoothstep(0.16, 0.6, p.m) * p.tree_t * land;
            o.trees = max(o.trees, t * smoothstep(-0.35, 0.15, stand2 + 0.4 * stand + (p.m - 0.7) * 0.4));
            o.forest = max(o.forest, cover(o.trees * 0.92, stand2 * 0.8, 0.1));
            // From nearly white to deep rose; a few dark evergreens among them.
            var w = mix(wet * 0.92, dry, smoothstep(-0.25, 0.25, stand));
            w = mix(w, mix(dry, vec3f(0.86, 0.76, 0.76), 0.6), smoothstep(0.15, 0.45, stand + 0.4 * stand2));
            w = mix(w, vec3f(0.075, 0.095, 0.06), smoothstep(0.36, 0.5, -stand2 + 0.15 * n_mid) * 0.75);
            o.wood = mix(o.wood, w * 0.9, 0.9) * grain;
            // Grass under the petals.
            let sage = vec3f(0.12, 0.155, 0.06);
            let petals = smoothstep(-0.3, 0.35, stand2 + 0.5 * n_mid);
            o.herb = mix(mix(sage, dry, 0.18), mix(dry, beach, 0.3), petals * 0.62) * grain;
        }
        case MOSSY: {
            // No trees: cushions of many mosses, each spreading until it meets the next.
            let damp = smoothstep(0.05, 0.3, p.m) * p.plant_t;
            o.trees = 0.0;
            o.forest = 0.0;
            o.open = 0.0;
            o.sward = max(o.sward, damp * (1.0 - 0.45 * p.rocky));
            o.grass = max(o.grass, damp);
            let q = d * 420.0 + s;
            let v = seen(1.0 / 420.0);
            var id = vec3f(0.5);
            if (v > 0.0) { id = cells_id(q + warp3(q * 0.9) * 0.4 + warp3(q * 3.5) * 0.12); }
            let kind = mix(0.5, id.y, v) + stand * 0.6 + n_mid * 0.35 + 0.35 * fray;
            var h = mix(sat(wet, 0.8) * 0.72, sat(dry, 0.75) * 0.9, smoothstep(0.2, 0.5, kind));
            h = mix(h, mix(dry, vec3f(0.42, 0.44, 0.33), 0.65), smoothstep(0.68, 0.8, kind) * 0.8);
            h = mix(h, vec3f(0.27, 0.115, 0.05), smoothstep(0.86, 1.0, kind) * 0.65);
            h = mix(h, wet * 0.42, smoothstep(0.15, 0.02, kind) * 0.6);
            // Darker seams where two mosses meet.
            h *= 1.0 - 0.18 * (1.0 - smoothstep(0.0, 0.08, id.x)) * v;
            // Within each, younger and older cushions.
            let v2 = seen(1.0 / 5200.0);
            if (v2 > 0.0) {
                let q2 = d * 5200.0;
                let c = cells_id(q2 + warp3(q2 * 0.8) * 0.4);
                let k = mix(vec3f(1.0), mix(vec3f(0.62, 0.72, 0.6), vec3f(1.2, 1.12, 1.0), c.y), v2 * 0.8);
                h *= k * (1.0 - 0.2 * v2 * (1.0 - smoothstep(0.0, 0.14, c.x)));
                h = mix(h, vec3f(0.24, 0.12, 0.05), step(0.88, c.z) * v2 * 0.55);
            }
            o.herb = mix(o.herb, h, damp) * grain;
            o.soil = mix(o.soil, wet * 0.5, 0.4 * damp);
        }
        case MARSH: {
            let low = p.flat_g * smoothstep(0.1, 0.4, p.m) * smoothstep(-5.0, 1.0, p.tc) * (1.0 - smoothstep(0.03, 0.12, p.e));
            let c = channels(d, s);
            let pool = smoothstep(0.36, 0.385, stand2 - 0.15 * n_mid) * seen(1.0 / 700.0);
            o.pond = max(c.x, pool) * low;
            // Reeds along the water, sedge behind them, willows and cypresses on the humps.
            let reeds = max(c.y, smoothstep(0.1, 0.3, stand2)) * low * (1.0 - o.pond);
            let straw = mix(sat(beach, 0.85), dry, 0.45) * 0.8;
            var h = mix(sat(o.herb, 0.7) * 0.75, mix(straw, wet, 0.35 + 0.3 * n_mid), reeds * 0.75);
            h = mix(h, vec3f(0.045, 0.04, 0.028), smoothstep(0.25, 0.5, -n_fine) * low * 0.5);
            o.herb = h * grain;
            o.sward = max(o.sward, low * 0.95);
            let hump = smoothstep(0.05, 0.25, stand - 0.4 * stand2) * low * p.tree_t;
            o.trees = mix(o.trees, hump, low);
            o.forest = mix(o.forest, hump * 0.85, low);
            o.wood = sat(o.wood, 0.72) * mix(0.8, 1.05, smoothstep(-0.3, 0.3, stand2));
            o.open = 1.0 - 0.6 * low;
        }
        case CAROTENE: {
            let t = smoothstep(0.2, 0.7, p.m) * p.tree_t * land;
            o.trees = max(o.trees, t * smoothstep(-0.3, 0.15, stand2 + (p.m - 0.7) * 0.5));
            o.forest = max(o.forest, cover(o.trees * 0.9, n_mid * 0.8, 0.09));
            let gold = mix(sat(dry, 0.85), vec3f(0.50, 0.30, 0.07), 0.4);
            let rust = mix(wet, vec3f(0.24, 0.06, 0.02), 0.45);
            var w = mix(rust, gold * 0.85, smoothstep(-0.2, 0.3, stand + 0.3 * stand2));
            w = mix(w, wet * 0.95, smoothstep(0.1, 0.35, stand2) * 0.6);
            w = mix(w, vec3f(0.13, 0.095, 0.03), smoothstep(0.3, 0.45, -stand2) * 0.6);
            o.wood = w * grain * 0.85;
            // Straw and fallen leaves, a little olive where the water stays.
            let straw = mix(mix(beach, dry, 0.45), vec3f(0.34, 0.24, 0.10), 0.5);
            o.herb = mix(straw, mix(rust, vec3f(0.19, 0.155, 0.055), 0.55), smoothstep(-0.2, 0.4, n_mid + (p.m - 0.7) * 0.6) * 0.65) * grain;
        }
        case GIANT: {
            let t = smoothstep(0.03, 0.26, p.m) * p.tree_t * land;
            let gap = smoothstep(0.36, 0.46, stand2 + 0.3 * n_mid) * 0.8;
            o.trees = t * (1.0 - gap);
            o.forest = max(o.forest, cover(t * 0.95, n_mid * 0.7, 0.09)) * (1.0 - gap);
            var w = mix(wet * 0.62, sat(dry, 0.75) * 0.6, smoothstep(-0.15, 0.35, stand + 0.3 * stand2));
            // The crowns are so wide that they already show from high above.
            let q = d * 21000.0;
            let v = seen(1.0 / 21000.0);
            if (v > 0.0) {
                let c = cells_id(q);
                w *= mix(1.0, (0.55 + 0.6 * smoothstep(0.0, 0.3, c.x)) * (0.75 + 0.5 * c.y), v);
            }
            o.wood = mix(w, highland * 0.8, smoothstep(0.25, 0.5, -stand) * 0.35) * grain;
            // Ferns and seedlings in the light of the gaps.
            o.herb = sat(mix(dry, beach, 0.12), 0.7) * 0.72 * grain;
            o.sward = max(o.sward, t);
        }
        case PETRIFIED: {
            // Old forests of stone on bare ground, in the colours of the minerals that filled them.
            let z = p.e * 500.0 + noise_at(d, 40.0, s.yzx, 9.0) * 9.0;
            let band = fract(z * 0.25);
            let ochre = vec3f(0.46, 0.24, 0.08);
            let iron = vec3f(0.30, 0.075, 0.035);
            let ash = vec3f(0.56, 0.51, 0.45);
            let violet = vec3f(0.23, 0.17, 0.22);
            var bed = mix(ash, ochre, smoothstep(0.05, 0.2, band) - smoothstep(0.3, 0.42, band));
            bed = mix(bed, iron, smoothstep(0.42, 0.52, band) - smoothstep(0.62, 0.72, band));
            bed = mix(bed, violet, smoothstep(0.75, 0.85, band) - smoothstep(0.92, 0.99, band));
            let shown = seen(1.0 / 2500.0) * 0.3 + 0.5;
            o.soil = mix(mix(o.soil, dry, 0.4), mix(bed, highland, 0.2), shown * smoothstep(-0.35, 0.3, n_mid));
            let old = smoothstep(-0.12, 0.12, stand + 0.4 * stand2) * smoothstep(0.1, 0.4, p.m + 0.2) * land * smoothstep(-14.0, -6.0, p.tc);
            o.trees = old;
            o.forest = old * 0.7;
            o.open = 0.0;
            o.sward *= 0.3;
            o.grass *= 0.4;
            o.herb = mix(sat(o.herb, 0.8), vec3f(0.24, 0.22, 0.12), 0.5) * grain;
            var w = mix(wet, iron * 1.2, smoothstep(0.0, 0.35, stand2) * 0.6);
            w = mix(w, mix(ochre, ash, 0.4), smoothstep(0.05, 0.35, -stand2) * 0.6);
            w = mix(w, violet, smoothstep(0.3, 0.5, stand - stand2 * 0.5) * 0.5);
            o.wood = w * grain;
        }
        default: {}
    }
    return o;
}
