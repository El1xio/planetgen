// The wet tropical worlds of one flora (Preset::biota 23 to 33): what covers their land, and
// what grows in their seas. Appended to oceanworlds.wgsl. As there, coasts, heights and rivers
// are left alone, and what a texel cannot hold is replaced by its mean.

const TROPIC: bool = true;
const ATOLLS: i32 = 23;
const MANGROVE: i32 = 24;
const TEPUIS: i32 = 25;
const SINKHOLES: i32 = 26;
const SPORES: i32 = 27;
const ALOFT: i32 = 28;
const LILIES: i32 = 29;
const GLASS: i32 = 30;
const STORMS: i32 = 31;
const VENTS: i32 = 32;
const GLOWING: i32 = 33;

// Colour of the pools these worlds have of their own (x: how much it replaces the usual one).
var<private> own_pool: vec4f = vec4f(0.0);
// Ground the ground view raises (table mountains) or sinks (cenotes): 0..1 of the way.
var<private> own_step: f32 = 0.0;
// How much of the volcanoes' ash still lies bare: plants have taken it over (generate.rs puts it
// into generate.wgsl).
var<private> ash_left: f32 = 0.10;

// Round things of many sizes, scattered. x: distance to the centre of the nearest one over its
// radius (9: none near), yz: its two numbers, w: its radius, in cells.
fn discs(p: vec3f, share: f32, small: f32, large: f32) -> vec4f {
    let cell = floor(p);
    var o = vec4f(9.0, 0.5, 0.5, 1.0);
    for (var k = 0; k < 27; k++) {
        let id = cell + vec3f(f32(k % 3) - 1.0, f32((k / 3) % 3) - 1.0, f32(k / 9) - 1.0);
        let h = hash33(id + vec3f(4.7, 11.3, 1.9));
        if (h.z > share) { continue; }
        let j = hash33(id);
        let r = mix(small, large, h.x * h.x);
        let x = length(p - id - 0.25 - 0.5 * j) / r;
        if (x < o.x) { o = vec4f(x, h.y, j.x, r); }
    }
    return o;
}

// Rings of coral: x: reef, y: lagoon, z: islets of sand on the reef, w: pale slope around it.
fn atolls(d: vec3f, s: vec3f) -> vec4f {
    var o = vec4f(0.0);
    let chain = smoothstep(-0.12, 0.3, noise_at(d, 3.2, s.zxy, 5.0) + 0.35 * noise_at(d, 14.0, s, 4.0));
    var f = 20.0;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.3 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s + f32(i) * 5.3;
        let c = discs(q + warp3(q * 1.7) * 0.10, 0.10 + 0.34 * chain, 0.13, 0.44);
        if (c.x < 1.8) {
            let rag = noise_at(d, f * 9.0, s.yzx, 7.0);
            let x = c.x + 0.10 * rag;
            let gap = smoothstep(0.05, 0.12, abs(noise_at(d, f * 3.1, s.yxz, 3.0)));
            let rim = (1.0 - smoothstep(0.07, 0.12, abs(x - 0.88))) * gap;
            o.x = max(o.x, rim * v);
            o.y = max(o.y, (1.0 - smoothstep(0.78, 0.86, x)) * v);
            o.z = max(o.z, (1.0 - smoothstep(0.03, 0.055, abs(x - 0.89))) * gap * smoothstep(0.0, 0.10, noise_at(d, f * 14.0, s.zyx, 5.0) + 0.05) * v);
            o.w = max(o.w, exp(-max(x - 0.95, 0.0) * 9.0) * v);
        }
        f *= 3.3;
    }
    return o;
}

// Table mountains: x: how far inside the edge (0 out, 1 on the table), y: the wall as seen from
// above, z: the forest on the scree at its foot.
fn tables(d: vec3f, e: f32, s: vec3f) -> vec3f {
    var o = vec3f(0.0);
    let land = smoothstep(0.004, 0.012, e) * smoothstep(-0.18, 0.12, noise_at(d, 6.0, s.xzy, 5.0) + 1.2 * e);
    if (land <= 0.0) { return o; }
    let texel = 2.0 / g.v[0].w;
    var f = 52.0;
    for (var i = 0; i < 4; i++) {
        let v = seen(0.25 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s.yzx + f32(i) * 3.9;
        let c = discs(q + warp3(q * 1.3) * 0.17 + warp3(q * 4.1) * 0.06, 0.50 * land, 0.17, 0.5);
        if (c.x < 1.7) {
            // Bays and prows all along the edge.
            let x = c.x + 0.16 * noise_at(d, f * 7.0, s, 8.0);
            // As steep as the texels can hold, never under some fifty metres.
            let w = max(8.0e-6, 2.5 * texel) * f / c.w;
            o.x = max(o.x, smoothstep(1.0 + w * 0.5, 1.0 - w * 0.5, x) * v);
            let wall = max(w, min(0.045, 5.0 * texel * f / c.w)) * 1.1;
            o.y = max(o.y, (1.0 - smoothstep(wall * 0.6, wall, abs(x - 1.0))) * v);
            o.z = max(o.z, smoothstep(1.32, 1.05, x) * v);
        }
        f *= 3.4;
    }
    return o;
}

// Pools of every size, round: x: the distance over the radius (9 far from any), y: its number.
fn round_pools(d: vec3f, s: vec3f, first: f32, share: f32) -> vec2f {
    var o = vec2f(9.0, 0.5);
    var f = first;
    for (var i = 0; i < 6; i++) {
        if (seen(0.3 / f) < 0.5) { break; }
        let q = d * f + s.zxy + f32(i) * 6.1;
        let c = discs(q + warp3(q * 2.2) * 0.035, share, 0.09, 0.34);
        let x = c.x + 0.05 * noise_at(d, f * 11.0, s, 4.0);
        if (x < o.x) { o = vec2f(x, c.y); }
        f *= 3.5;
    }
    return o;
}

// Tracks of the great winds: long, curving, drawn over the woods.
fn swaths(d: vec3f, s: vec3f) -> f32 {
    var w = 0.0;
    var f = 5.0;
    for (var i = 0; i < 5; i++) {
        let v = seen(0.12 / f);
        if (v <= 0.0) { break; }
        let q = vec3f(d.x, d.y * 1.8, d.z) * f + s.yxz + f32(i) * 8.3;
        let n = abs(snoise(q + warp3(q * 0.4) * 0.5) + 0.05 * noise_at(d, f * 20.0, s, 6.0));
        let wide = 0.055 * smoothstep(0.0, 0.6, snoise(q * 0.55 + 4.0));
        w = max(w, (1.0 - smoothstep(wide * 0.5, wide + 0.004, n)) * step(0.002, wide) * v);
        f *= 3.4;
    }
    return w;
}

// The arms of the great deltas, wide enough to be seen from orbit. x: water, y: banks.
fn deltas(d: vec3f, s: vec3f) -> vec2f {
    let c = channels(d, s);
    let v = seen(1.0 / 400.0);
    let q = d * 24.0 + s.yzx;
    let n = abs(fbm_f(q + warp3(q * 0.9) * 0.35 + warp3(q * 5.0) * 0.05, octaves_for(24.0, max_freq(), 2.1, 6.0), 2.1, 0.45));
    let w = 0.034 * smoothstep(-0.35, 0.6, snoise(q * 0.4 + 7.0));
    return max(c, vec2f(1.0 - smoothstep(w * 0.7, w, n), 1.0 - smoothstep(w, w * 3.0, n)) * v);
}

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let beach = g.v[8].rgb;
    let dry = g.v[9].rgb;
    let wet = g.v[10].rgb;
    let rock = g.v[12].rgb;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    let land = 1.0 - p.rocky;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.2 * n_fine + 0.12 * stand2;
    let strand = strand_at(d, p.e);
    let warm = smoothstep(-5.0, 1.0, p.tc);
    // Rain forest wherever some rain falls, thinning towards the cold.
    let lush = smoothstep(0.0, 0.24, p.m) * p.tree_t * (1.0 - 0.75 * p.rocky);
    let lowland = p.flat_g * (1.0 - smoothstep(0.012, 0.05, p.e));
    // The canopy of a rain forest: every crown another green, a few in flower.
    var jungle = mix(vec3f(0.022, 0.060, 0.018), vec3f(0.060, 0.110, 0.026), smoothstep(-0.25, 0.3, stand + 0.4 * stand2 + 0.35 * p.n.x));
    jungle = mix(jungle, vec3f(0.105, 0.145, 0.036), smoothstep(0.25, 0.45, stand2 - 0.3 * stand) * 0.6);
    island_green(&o, p);
    switch (b) {
        case ATOLLS: {
            // Coral sand, coconut groves by the water, scrub and grass flattened by the cyclones.
            let belt = (1.0 - smoothstep(0.005, 0.016, p.e + 0.005 * stand2)) * (1.0 - strand) * p.tree_t;
            let blown = swaths(d, s);
            o.trees = max(lush * smoothstep(0.36, 0.2, stand2 + 0.3 * n_mid), belt * 0.8) * (1.0 - strand) * (1.0 - 0.8 * blown);
            o.forest = o.trees * 0.93;
            o.wood = mix(mix(jungle, vec3f(0.075, 0.13, 0.032), 0.5), vec3f(0.145, 0.185, 0.055), belt * 0.7) * grain;
            var h = mix(vec3f(0.17, 0.205, 0.062), vec3f(0.29, 0.27, 0.125), smoothstep(-0.15, 0.35, n_mid + 0.3 * stand2));
            h = mix(h, vec3f(0.27, 0.215, 0.12), blown * 0.6);
            o.herb = mix(h, beach * 0.92, strand) * grain;
            o.soil = mix(o.soil, beach * 0.78, 0.45 + 0.55 * strand);
            // Lagoons left behind the beaches.
            o.pond = max(tide_pools(d, s) * lowland * smoothstep(-0.1, 0.2, stand) * smoothstep(0.02, 0.01, p.e), 0.0);
            own_pool = vec4f(1.0, 0.045, 0.30, 0.30);
        }
        case MANGROVE: {
            // Mangroves to the horizon, cut by winding creeks; salt pans where the tide seldom comes.
            let c = deltas(d, s);
            let low = p.flat_g * warm * (1.0 - smoothstep(0.03, 0.10, p.e + 0.03 * stand + 0.03 * p.n.x));
            let creek = max(c.x, tide_pools(d, s.yzx) * 0.8 * smoothstep(0.0, 0.3, stand));
            o.pond = creek * low;
            let pan = smoothstep(0.24, 0.36, stand2 + 0.4 * n_mid - 0.8 * c.y) * low * (1.0 - o.pond);
            let wood = low * (1.0 - pan) * smoothstep(-8.0, -1.0, p.tc);
            o.trees = max(lush, wood);
            o.trees *= 1.0 - 0.95 * pan;
            o.forest = o.trees * 0.97;
            // Tall and bright along the water, grey-green and stunted behind.
            var w = mix(vec3f(0.060, 0.098, 0.036), vec3f(0.026, 0.066, 0.020), smoothstep(-0.2, 0.25, stand + 0.5 * p.n.x));
            w = mix(w, vec3f(0.095, 0.155, 0.030), c.y * 0.85);
            o.wood = mix(jungle, w, low) * grain;
            let mud = vec3f(0.105, 0.082, 0.055);
            o.herb = mix(o.herb, mix(mud, vec3f(0.36, 0.315, 0.235), pan * smoothstep(-0.2, 0.3, n_fine)), low) * grain;
            o.soil = mix(o.soil, mud, 0.75 * low);
            o.open = 1.0 - pan;
            own_pool = vec4f(1.0, mix(vec3f(0.062, 0.088, 0.066), vec3f(0.115, 0.092, 0.058), smoothstep(-0.1, 0.3, stand)));
        }
        case TEPUIS: {
            let t = tables(d, p.e, s);
            own_step = t.x;
            // Around the tables: deep forest, and savannas of the high plains between them.
            let sav = smoothstep(0.10, 0.26, stand + 0.5 * n_mid + 0.2 * stand2) * (1.0 - t.z) * (1.0 - stream);
            o.trees = max(lush * (1.0 - 0.92 * sav), t.z * p.tree_t);
            var w = jungle;
            w = mix(w, vec3f(0.018, 0.045, 0.020), t.z * 0.7);
            o.wood = w * grain;
            o.herb = mix(vec3f(0.17, 0.185, 0.062), vec3f(0.29, 0.235, 0.105), smoothstep(-0.2, 0.3, n_mid)) * grain;
            // On top: bare pink sandstone, blackened, with bogs of pale plants and dark pools.
            let bog = smoothstep(0.02, 0.22, stand2 + 0.4 * n_fine);
            var top = mix(vec3f(0.30, 0.225, 0.185), vec3f(0.155, 0.135, 0.125), smoothstep(-0.1, 0.35, n_fine + 0.6 * fray));
            top = mix(top, vec3f(0.19, 0.185, 0.075), bog * 0.75);
            let wall = mix(vec3f(0.34, 0.165, 0.095), vec3f(0.11, 0.075, 0.062), smoothstep(-0.15, 0.25, noise_at(d, 5200.0, s, 6.0) * 1.4));
            o.trees = mix(o.trees, bog * 0.12 * p.tree_t, t.x);
            o.trees *= 1.0 - t.y;
            o.forest = o.trees * 0.97;
            o.herb = mix(mix(o.herb, top, t.x), wall, t.y * 0.92);
            o.soil = mix(mix(o.soil, top, t.x), wall, t.y * 0.92);
            o.open = (1.0 - t.x) * (1.0 - t.y);
            o.bare = mix(p.rocky * 0.7, 0.35, max(t.x, t.y));
            o.pond = smoothstep(0.40, 0.44, noise_at(d, 2100.0, s.zxy, 7.0)) * t.x * (1.0 - t.y) * seen(1.0 / 2100.0);
            own_pool = vec4f(1.0, 0.030, 0.022, 0.012);
            // Threads of water falling from the tables.
            let thread = 1.0 - smoothstep(0.002, 0.005, abs(noise_at(d, 700.0, s.yxz, 4.0)));
            o.falls = max(t.y * thread * seen(1.0 / 9000.0) * warm, stream * smoothstep(0.03, 0.10, p.slope) * warm);
        }
        case SINKHOLES: {
            // Low forest on limestone, pierced everywhere; no water runs above the ground.
            let belt = smoothstep(-0.25, 0.2, noise_at(d, 8.0, s, 5.0) + 0.3 * stand);
            let c = round_pools(d, s, 120.0, 0.10 + 0.34 * belt);
            let can = warm * (1.0 - smoothstep(0.05, 0.11, p.slope));
            o.pond = (1.0 - smoothstep(0.95, 1.0, c.x)) * can;
            own_step = (1.0 - smoothstep(1.02, 1.12, c.x)) * can;
            let rim = (1.0 - smoothstep(1.08, 1.42, c.x + 0.25 * n_fine)) * can;
            let lime = mix(vec3f(0.50, 0.475, 0.40), vec3f(0.30, 0.285, 0.235), smoothstep(-0.2, 0.3, n_fine));
            // Shelves of turquoise around a blue well.
            let deep = smoothstep(0.86, 0.45, c.x + 0.05 * n_fine);
            own_pool = vec4f(1.0, mix(mix(vec3f(0.07, 0.36, 0.33), vec3f(0.035, 0.20, 0.24), c.y), vec3f(0.004, 0.030, 0.075), deep));
            let pave = smoothstep(0.20, 0.36, stand2 + 0.35 * n_mid + 0.2 * fray) * 0.85;
            o.trees = lush * (1.0 - pave) * (1.0 - 0.9 * rim);
            o.forest = o.trees * 0.95;
            o.wood = mix(jungle, vec3f(0.085, 0.115, 0.036), 0.45) * grain;
            o.herb = mix(mix(vec3f(0.17, 0.185, 0.07), vec3f(0.27, 0.25, 0.13), smoothstep(-0.2, 0.3, n_mid)), lime, max(pave * 0.55, rim * 0.8)) * grain;
            o.soil = mix(o.soil, lime, 0.65);
            o.bare = p.rocky * 0.7;
        }
        case SPORES: {
            // Woods of caps in hot colours, slime moulds creeping between them as living nets.
            let damp = smoothstep(0.02, 0.28, p.m) * p.plant_t * (1.0 - 0.6 * p.rocky);
            let v = vessels(d, s.zxy);
            let hy = filaments(d, 0.02, s.xzy);
            var h = mix(vec3f(0.27, 0.125, 0.075), vec3f(0.44, 0.27, 0.16), smoothstep(-0.25, 0.35, n_mid + 0.4 * stand2));
            h = mix(h, vec3f(0.17, 0.075, 0.115), smoothstep(0.05, 0.35, -stand));
            h = mix(h, vec3f(0.60, 0.40, 0.055), max(v.x * 0.55, hy * 0.6) * smoothstep(-0.15, 0.2, stand2));
            o.herb = mix(o.herb, h, damp) * grain;
            o.sward = max(o.sward, damp * 0.95);
            o.soil = mix(o.soil, vec3f(0.12, 0.07, 0.06), 0.6 * damp);
            let grove = smoothstep(-0.10, 0.12, stand + 0.5 * stand2 + (p.m - 0.5) * 0.4) * damp * p.tree_t;
            o.trees = grove;
            o.forest = grove * 0.92;
            // One family of caps to a country, others among them.
            let kin = p.n.x * 1.3;
            var cap = mix(vec3f(0.27, 0.075, 0.032), vec3f(0.20, 0.036, 0.075), smoothstep(-0.1, 0.25, stand2 + kin));
            cap = mix(cap, vec3f(0.42, 0.20, 0.050), smoothstep(0.12, 0.34, stand - 0.4 * stand2 - 0.8 * kin));
            cap = mix(cap, vec3f(0.095, 0.045, 0.125), smoothstep(0.12, 0.36, -stand - 0.3 * stand2 + 0.8 * kin));
            // Green palms and ferns hold out in a few places.
            cap = mix(cap, vec3f(0.050, 0.085, 0.030), smoothstep(0.20, 0.34, -stand2 + 0.3 * n_mid) * 0.9);
            o.wood = cap * grain;
            o.open = 0.35;
            o.bare = p.rocky * 0.7;
        }
        case ALOFT: {
            // Ground plants, pale for want of light, under the drifting meadows of the air.
            let veil = aerial_veil(d, s);
            o.trees = lush * smoothstep(0.42, 0.25, stand2 + 0.3 * n_mid);
            o.forest = o.trees * 0.94;
            let mint = mix(vec3f(0.060, 0.125, 0.085), vec3f(0.135, 0.195, 0.125), smoothstep(-0.25, 0.3, stand + 0.4 * stand2));
            let raft = mix(vec3f(0.47, 0.36, 0.30), vec3f(0.40, 0.46, 0.33), smoothstep(-0.2, 0.25, stand - 0.3 * stand2));
            o.wood = mix(mint, raft, veil * 0.72) * grain;
            o.herb = mix(mix(vec3f(0.155, 0.20, 0.125), vec3f(0.26, 0.255, 0.17), smoothstep(-0.2, 0.3, n_mid)), raft, veil * 0.72) * grain;
            o.trees = max(o.trees, veil * 0.55 * warm);
            o.forest = max(o.forest, veil * 0.75 * warm);
            own_step = veil;
            o.bare = p.rocky * 0.7;
        }
        case LILIES: {
            // Drowned meadows: open water under pads, papyrus on the banks, woods on the humps.
            let c = channels(d, s);
            let low = p.flat_g * warm * (1.0 - smoothstep(0.02, 0.07, p.e + 0.02 * stand));
            let lake = smoothstep(0.10, 0.125, noise_at(d, 160.0, s.yzx, 9.0) + 0.3 * stand2);
            o.pond = max(max(c.x, lake), tide_pools(d, s)) * low;
            let hump = smoothstep(0.10, 0.26, stand - 0.5 * stand2) * p.tree_t;
            o.trees = mix(lush, hump * 0.9, low);
            o.forest = o.trees * 0.94;
            o.wood = mix(jungle, vec3f(0.060, 0.120, 0.030), 0.4) * grain;
            let papyrus = mix(vec3f(0.115, 0.175, 0.042), vec3f(0.215, 0.235, 0.080), smoothstep(-0.2, 0.3, stand2));
            o.herb = mix(o.herb, papyrus, max(low, 0.4)) * grain;
            o.sward = max(o.sward, low * 0.95);
            o.soil = mix(o.soil, vec3f(0.07, 0.065, 0.035), 0.6);
            // Most of these waters are covered too.
            let pads = lily_pads(d, s, 0.75);
            own_pool = vec4f(1.0, mix(vec3f(0.018, 0.045, 0.030), pads.rgb, pads.a));
        }
        case GLASS: {
            // Flows of black glass, lobe over lobe; the forest has taken the old ones.
            let q = d * 26.0 + s;
            let tongue = fbm_f(q + warp3(q * 0.6) * 0.8 + warp3(q * 3.0) * 0.12, octaves_for(26.0, max_freq(), 2.1, 11.0), 2.1, 0.52);
            let fresh = smoothstep(0.015, 0.05, tongue + 0.05 * stand2);
            // Ropes and pressure ridges across the flow.
            let rope = 0.5 + 0.5 * sin(tongue * 260.0 + 4.0 * stand2);
            var gl = mix(vec3f(0.010, 0.010, 0.013), vec3f(0.034, 0.033, 0.040), rope * 0.7);
            gl = mix(gl, vec3f(0.085, 0.032, 0.018), smoothstep(0.16, 0.36, stand) * 0.7);
            gl = mix(gl, vec3f(0.10, 0.105, 0.12), smoothstep(0.24, 0.42, n_fine + 0.5 * fray) * 0.55);
            own_step = fresh;
            let hold = smoothstep(0.32, 0.42, stand2 + 0.3 * fray);
            o.trees = lush * mix(1.0, hold * 0.8, fresh);
            o.forest = o.trees * 0.96;
            o.wood = mix(jungle * 0.9, vec3f(0.028, 0.095, 0.030), 0.4) * grain;
            o.herb = mix(vec3f(0.075, 0.135, 0.032) * grain, gl, fresh * (1.0 - hold * 0.6));
            o.soil = mix(vec3f(0.045, 0.040, 0.040), gl, fresh);
            o.sward *= 1.0 - 0.9 * fresh * (1.0 - hold);
            o.bare = p.rocky * mix(0.7, 0.25, fresh);
            o.open = 1.0 - 0.85 * fresh;
        }
        case STORMS: {
            // Forests combed by the winds, whole swaths laid flat, plains under muddy water.
            let blow = swaths(d, s);
            let scar = smoothstep(0.30, 0.42, noise_at(d, 700.0, s.yxz, 7.0));
            o.trees = lush * (1.0 - 0.93 * blow) * (1.0 - 0.7 * scar);
            o.forest = o.trees * 0.95;
            o.wood = mix(jungle, vec3f(0.034, 0.066, 0.034), 0.45) * grain;
            let fallen = mix(vec3f(0.215, 0.165, 0.100), vec3f(0.135, 0.150, 0.055), smoothstep(-0.2, 0.3, stand2 + 0.4 * n_fine));
            o.herb = mix(mix(vec3f(0.105, 0.145, 0.045), vec3f(0.175, 0.165, 0.075), smoothstep(-0.2, 0.3, n_mid)), fallen, blow * 0.85) * grain;
            o.soil = mix(o.soil, vec3f(0.135, 0.085, 0.050), 0.7);
            let flood = smoothstep(0.08, 0.12, noise_at(d, 130.0, s.zyx, 10.0) + 0.25 * stand2);
            o.pond = max(flood, channels(d, s).x) * lowland * warm;
            own_pool = vec4f(1.0, mix(vec3f(0.135, 0.095, 0.055), vec3f(0.075, 0.068, 0.048), smoothstep(-0.2, 0.3, stand)));
            o.falls = stream * smoothstep(0.03, 0.10, p.slope) * warm;
            o.bare = p.rocky * 0.7;
        }
        case VENTS: {
            // Hot springs ringed with the colours of what lives at each heat, white sinter, ochre
            // ground around the vents; jungle everywhere else.
            let field = smoothstep(-0.14, 0.22, noise_at(d, 11.0, s, 5.0) + 0.35 * stand);
            let c = round_pools(d, s, 95.0, 0.06 + 0.36 * field);
            let can = 1.0 - smoothstep(0.05, 0.11, p.slope);
            let x = c.x + 0.05 * n_fine;
            o.pond = (1.0 - smoothstep(0.66, 0.70, x)) * can;
            own_pool = vec4f(1.0, mix(vec3f(0.006, 0.075, 0.22), vec3f(0.045, 0.37, 0.36), smoothstep(0.2, 0.6, x)));
            // Outwards: green, yellow, orange, rust, then the white crust and its brown runnels.
            var ring = mix(vec3f(0.14, 0.33, 0.10), vec3f(0.60, 0.43, 0.050), smoothstep(0.68, 0.78, x));
            ring = mix(ring, vec3f(0.52, 0.175, 0.025), smoothstep(0.80, 0.90, x));
            ring = mix(ring, vec3f(0.21, 0.070, 0.028), smoothstep(0.93, 1.02, x));
            let run = smoothstep(0.02, 0.22, stand2 + 0.6 * n_fine);
            ring = mix(ring, mix(vec3f(0.56, 0.52, 0.45), vec3f(0.30, 0.15, 0.065), run * 0.75), smoothstep(1.02, 1.14, x));
            let crust = (1.0 - smoothstep(1.25, 1.75, x + 0.5 * stand2)) * can;
            let ochre = smoothstep(0.12, 0.30, stand + 0.5 * n_mid - 0.35 * (1.0 - field)) * (1.0 - crust);
            var sour = mix(vec3f(0.36, 0.265, 0.095), vec3f(0.27, 0.115, 0.050), smoothstep(-0.15, 0.25, stand2));
            sour = mix(sour, vec3f(0.50, 0.46, 0.36), smoothstep(0.2, 0.4, n_fine + 0.4 * fray));
            o.trees = lush * (1.0 - crust) * (1.0 - 0.95 * ochre);
            o.forest = o.trees * 0.95;
            o.wood = mix(jungle, vec3f(0.075, 0.115, 0.030), 0.3) * grain;
            o.herb = mix(mix(vec3f(0.155, 0.175, 0.055), sour, ochre), ring, crust) * grain;
            o.soil = mix(mix(o.soil, sour, 0.7), ring, crust);
            o.sward = max(o.sward, crust);
            own_step = crust;
            o.bare = p.rocky * 0.7 * (1.0 - crust);
        }
        case GLOWING: {
            // Dark woods that drink every colour of the light, veined with the pale tissues that
            // give it back at night.
            let v0 = vessels(d, s);
            let v = vec2f(max(v0.x * v0.x * v0.x * 0.8, v0.y), v0.y);
            o.trees = lush * smoothstep(0.42, 0.28, stand2 + 0.3 * n_mid);
            o.forest = o.trees * 0.95;
            var w = mix(vec3f(0.012, 0.050, 0.056), vec3f(0.030, 0.105, 0.088), smoothstep(-0.25, 0.3, stand + 0.4 * stand2));
            w = mix(w, vec3f(0.060, 0.034, 0.115), smoothstep(0.10, 0.34, stand - 0.4 * stand2) * 0.85);
            w = mix(w, vec3f(0.115, 0.30, 0.25), v.x * 0.42);
            o.wood = w * grain;
            var h = mix(vec3f(0.050, 0.130, 0.105), vec3f(0.125, 0.185, 0.155), smoothstep(-0.2, 0.3, n_mid));
            h = mix(h, vec3f(0.135, 0.080, 0.20), smoothstep(0.1, 0.35, -stand2) * 0.7);
            o.herb = mix(h, vec3f(0.24, 0.42, 0.34), v.x * 0.35) * grain;
            o.soil = mix(o.soil, vec3f(0.055, 0.070, 0.075), 0.7);
            o.pond = channels(d, s).x * lowland * warm * 0.9;
            own_pool = vec4f(1.0, 0.010, 0.085, 0.095);
            own_step = v.x;
            o.bare = p.rocky * 0.7;
        }
        default: {}
    }
    // Where a forest stands, it hides the rock it clings to.
    o.bare *= 1.0 - 0.92 * clamp(o.forest, 0.0, 1.0);
    return o;
}

// Meadows adrift in the air: long streamers, broken into rafts.
fn aerial_veil(d: vec3f, s: vec3f) -> f32 {
    let n = swirl(d * vec3f(1.0, 1.7, 1.0), 4.0, s.zxy) + 0.35 * swirl(d, 34.0, s) + 0.25 * swirl(d, 420.0, s.yzx);
    return smoothstep(0.06, 0.34, n);
}

// Pads lying side by side on the water, in colonies as round as they are. rgb: colour, a: cover.
fn lily_pads(d: vec3f, s: vec3f, many: f32) -> vec4f {
    var col = vec3f(0.070, 0.135, 0.030);
    var a = 0.0;
    var f = 15.0;
    for (var i = 0; i < 6; i++) {
        let v = seen(0.3 / f);
        if (v <= 0.0) { break; }
        let q = d * f + s + f32(i) * 4.7;
        let c = discs(q + warp3(q * 1.9) * 0.035, many, 0.22, 0.56);
        let inside = (1.0 - smoothstep(0.96, 1.0, c.x)) * v;
        var one = mix(vec3f(0.045, 0.110, 0.022), vec3f(0.135, 0.215, 0.050), c.y);
        one = mix(one, vec3f(0.23, 0.085, 0.060), step(0.84, c.z) * 0.75);
        // Older towards the middle, a pale turned-up edge.
        one *= 0.82 + 0.35 * smoothstep(0.2, 0.9, c.x);
        one = mix(one, one * 1.5 + 0.03, smoothstep(0.86, 0.93, c.x));
        // The small ones fill the gaps the large ones leave.
        let k = inside * (1.0 - a);
        col = mix(col, one, k / max(a + k, 1e-3));
        a = max(a, inside * mix(1.0, 0.9, f32(i) / 5.0));
        f *= 2.9;
    }
    // Flowers, in patches.
    let bloom = smoothstep(0.24, 0.42, noise_at(d, 120.0, s.yxz, 9.0)) * 0.30;
    return vec4f(mix(col, vec3f(0.58, 0.27, 0.36), bloom), a);
}

// The sea of these worlds. As ocean_sea.
fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let beach = g.v[8].rgb;
    let thaw = smoothstep(-6.0, -1.0, tc);
    let warm = smoothstep(4.0, 14.0, tc);
    var col = col0;
    let calm = exp(-depth / 0.05);
    let near = exp(-depth / 0.004);
    let shelf = exp(-depth / 0.03);
    let fine = noise_at(d, 1900.0, s.zyx, 9.0) * seen(1.0 / 1900.0);
    var make = vec4f(0.0);
    // None of the glare of a uniform rim of shallows.
    col = mix(col, sat(col, 0.8) * 0.68, calm);
    switch (b) {
        case ATOLLS: {
            let a = atolls(d, s) * smoothstep(0.0015, 0.004, depth) * mix(0.35, 1.0, warm);
            let sandy = smoothstep(-0.25, 0.3, noise_at(d, 420.0, s, 8.0));
            let lagoon = mix(vec3f(0.035, 0.29, 0.34), vec3f(0.12, 0.52, 0.48), sandy);
            col = mix(col, lagoon * 0.8, max(a.y * 0.9, a.w * 0.55));
            // Fringing reefs keep a lagoon along the coasts as well.
            let fringe = exp(-pow((depth - 0.0026) / 0.0011, 2.0)) * smoothstep(-0.15, 0.1, noise_at(d, 150.0, s.zxy, 6.0)) * warm;
            col = mix(col, lagoon * 0.8, exp(-depth / 0.0016) * 0.7 * warm);
            let kind = smoothstep(-0.2, 0.25, fine);
            let coral = mix(vec3f(0.25, 0.175, 0.085), vec3f(0.36, 0.27, 0.20), kind);
            let reef = max(a.x, fringe * 0.8);
            col = mix(col, mix(coral, vec3f(0.30, 0.50, 0.44), 0.35), reef * 0.85);
            // Breakers all around, sand and palms on the highest parts.
            col = mix(col, vec3f(0.70, 0.77, 0.76), smoothstep(0.25, 0.6, a.w) * smoothstep(1.0, 0.8, a.w) * (1.0 - a.x) * smoothstep(0.0, 0.25, fine + 0.06) * 0.6);
            let green = smoothstep(0.55, 0.95, a.z);
            col = mix(col, mix(beach * 0.95, vec3f(0.075, 0.13, 0.035), green * 0.85), a.z);
            make = vec4f(reef, a.z, 0.0, 0.0);
        }
        case MANGROVE: {
            // The trees go on into the sea; tannin and silt far beyond them.
            let c = deltas(d, s);
            col = mix(col, vec3f(0.022, 0.066, 0.058), 0.62);
            let stain = exp(-depth / 0.018) * smoothstep(-0.45, 0.3, swirl(d, 45.0, s));
            col = mix(col, vec3f(0.135, 0.125, 0.068), stain * 0.75);
            let reach = 0.0048 * (1.0 + 1.6 * noise_at(d, 60.0, s.yzx, 7.0) + 0.9 * noise_at(d, 420.0, s, 7.0));
            let stands = smoothstep(reach * 1.15, reach * 0.8, depth) * (1.0 - 0.95 * c.x) * thaw;
            col = mix(col, mix(vec3f(0.034, 0.066, 0.022), vec3f(0.070, 0.115, 0.026), smoothstep(-0.2, 0.3, fine + 0.6 * c.y)), stands * 0.95);
            make.x = stands;
        }
        case TEPUIS: {
            // Black rivers colour the sea like tea.
            col = mix(col, vec3f(0.050, 0.034, 0.018), exp(-depth / 0.007) * 0.6 * smoothstep(-0.4, 0.3, swirl(d, 80.0, s)));
        }
        case SINKHOLES: {
            // The shelf is limestone too: blue holes in pale water.
            let c = round_pools(d, s, 120.0, 0.22);
            let bank = exp(-depth / 0.016) * smoothstep(-0.4, 0.2, noise_at(d, 40.0, s, 8.0) + 0.2);
            col = mix(col, mix(vec3f(0.06, 0.36, 0.37), vec3f(0.20, 0.50, 0.44), smoothstep(-0.2, 0.3, noise_at(d, 330.0, s.yzx, 8.0))) * 0.8, bank * 0.75);
            let hole = (1.0 - smoothstep(0.92, 1.0, c.x)) * smoothstep(0.02, 0.2, bank);
            col = mix(col, vec3f(0.20, 0.33, 0.26), (1.0 - smoothstep(1.0, 1.25, c.x)) * bank * 0.6);
            col = mix(col, vec3f(0.004, 0.030, 0.085), hole * 0.92);
            make.x = hole;
        }
        case SPORES: {
            // Spores fallen on the water, drawn out in rusty slicks.
            let slick = smoothstep(0.02, 0.36, swirl(d, 9.0, s) + 0.4 * swirl(d, 160.0, s.yzx) + 0.35 * shelf - 0.12) * thaw;
            col = mix(col, mix(vec3f(0.33, 0.145, 0.050), vec3f(0.42, 0.29, 0.10), smoothstep(-0.2, 0.3, fine)), slick * 0.55);
            make.x = slick;
        }
        case ALOFT: {
            let veil = aerial_veil(d, s) * thaw;
            col = mix(col, mix(vec3f(0.43, 0.33, 0.28), vec3f(0.36, 0.42, 0.32), smoothstep(-0.3, 0.3, noise_at(d, 95.0, s.zyx, 8.0))), veil * 0.58);
            make.x = veil;
        }
        case LILIES: {
            col = mix(col, vec3f(0.010, 0.044, 0.036), 0.8);
            let bed = swirl(d, 5.0, s.yxz) + 0.45 * noise_at(d, 40.0, s, 8.0);
            let c = smoothstep(-0.36, 0.0, bed + 0.35 * shelf) * warm;
            let pads = lily_pads(d, s, 0.80);
            // Lanes the currents keep open.
            let lane = 1.0 - smoothstep(0.02, 0.05, abs(noise_at(d, 26.0, s.zxy, 7.0)));
            let k = c * pads.a * (1.0 - 0.9 * lane);
            col = mix(col, vec3f(0.016, 0.060, 0.050), c * 0.55);
            col = mix(col, pads.rgb, k * 0.94);
            make.x = k;
        }
        case GLASS: {
            // Black flows went on under the water; black sand clouds the shallows.
            col = mix(col, vec3f(0.016, 0.026, 0.032), exp(-depth / 0.0045) * smoothstep(-0.5, 0.1, noise_at(d, 160.0, s, 8.0)) * 0.85);
            col = mix(col, vec3f(0.60, 0.66, 0.66), exp(-depth / 0.0004) * smoothstep(-0.05, 0.25, fine) * 0.6);
        }
        case STORMS: {
            // Mud of the floods carried far out, foam in long streaks down the wind.
            let mud = smoothstep(-0.35, 0.3, swirl(d, 34.0, s)) * exp(-depth / 0.016);
            col = mix(sat(col, 0.7) * 0.82, vec3f(0.165, 0.115, 0.062), mud * 0.8);
            let streak = noise_at(vec3f(d.x, d.y * 7.0, d.z) + warp3(d * 6.0) * 0.05, 90.0, s.yzx, 9.0);
            col = mix(col, vec3f(0.42, 0.48, 0.49), smoothstep(0.12, 0.42, streak + 0.3 * fine) * 0.26 * smoothstep(-0.05, 0.4, swirl(d, 3.0, s.zxy) + 0.1));
            make.x = mud;
        }
        case VENTS: {
            // Vents under the sea: milky blooms, orange crusts.
            let c = round_pools(d, s, 95.0, 0.20);
            let milk = exp(-max(c.x - 0.3, 0.0) * 1.5) * exp(-depth / 0.03);
            col = mix(col, vec3f(0.13, 0.42, 0.38), milk * 0.65);
            col = mix(col, vec3f(0.48, 0.21, 0.05), (1.0 - smoothstep(0.08, 0.16, abs(c.x - 0.85))) * exp(-depth / 0.008) * 0.7);
            make.x = milk;
        }
        case GLOWING: {
            // Blooms of the plankton that lights the nights, milky by day.
            let bloom = swirl(d, 5.0, s) + 0.4 * swirl(d, 70.0, s.yzx) + 0.3 * swirl(d, 800.0, s.zxy);
            let c = smoothstep(0.0, 0.45, bloom + 0.3 * shelf - 0.05) * thaw;
            col = mix(col, mix(vec3f(0.035, 0.26, 0.25), vec3f(0.12, 0.13, 0.36), smoothstep(-0.2, 0.3, noise_at(d, 24.0, s.yxz, 8.0))), c * 0.62);
            make.x = c;
        }
        default: {}
    }
    gr_make = make;
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
