// Drawing the plants sown by ground_plants.wgsl.

struct PlantIn {
    @location(0) pos: vec3f,      // the tree is 1 high
    @location(1) normal: vec3f,
    @location(2) part: vec2f,     // 0 wood, 1 leaves, 2 stone; light reaching this depth of the crown
    @location(3) at: vec4f,
    @location(4) look: vec4f,
    @location(5) tone: vec4f,     // colour of the ground there, how wooded it is
    @location(6) uv: vec2f,       // on a card: its tile x 2 + across it, and down it
}

struct PlantOut {
    // (The same to the bit in every pipeline: what stands is drawn twice, ground.rs.)
    @builtin(position) @invariant pos: vec4f,
    @location(0) normal: vec3f,
    @location(1) at: vec3f,
    @location(2) part: vec2f,
    @location(3) @interpolate(flat) look: vec4f,
    @location(4) model: vec3f,
    @location(5) @interpolate(flat) tone: vec4f,
    @location(6) uv: vec2f,
    // How large it is: at.w.
    @location(7) @interpolate(flat) size: f32,
}

// The metres of a building: at.w the larger of its height and its width, look.z one over the other.
// Under its foot it goes on down into the dark, `deep` metres (the skirts of the meshes end at -0.35).
const SETTLED: f32 = 9.0;
fn built(i: PlantIn, deep: f32) -> vec3f {
    if (is_hung(i)) { return hung_front(i).at; }
    var v = i.pos * i.at.w * vec3f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0), min(i.look.z, 1.0));
    let kind = i32(floor(i.look.x / 10.0));
    // (On the floor, the first metres of a house keep their height however tall it is drawn: `settled` in town.rs.)
    let tall_ = i.at.w * min(1.0 / max(i.look.z, 1e-3), 1.0) - on_deck(kind);
    if (on_deck(kind) > 0.0 && i.pos.y < -0.9) { v.y = on_deck(kind) + min(-100.0 * (i.pos.y + 1.0), max(tall_, 0.0)); }
    // (No lower than the floor it stands on: along a void its skirts would hang out of the wall under it.)
    else if (on_deck(kind) > 0.0 && i.pos.y < 0.0) { v.y = on_deck(kind) + max(i.pos.y, -0.35); }
    else if (i.pos.y < 0.0 && (kind < 14 || kind > 19)) { v.y = i.pos.y / 0.35 * deep; }
    else if (on_deck(kind) > 0.0) { let low = clamp(tall_, 0.0, SETTLED); v.y = on_deck(kind) + low + i.pos.y * (tall_ - low); }
    if (is_thin(i)) { v += thickness(i, v); }
    else if (is_set(i)) { v += way_in(i, v); }
    else if (is_lump(i)) { v = drawn_in(i, v); }
    // (What belongs to a shop of another trade shrinks to a point: town/shops.rs.)
    else if (i.part.x > 43.5 && ware_gone(i.part, i.look.y)) { v = vec3f(0.0); }
    return v;
}

// Lumps of leaves that have a real plant in their place near by (town/greens.rs): they draw in to a point, which their uv tell.
fn is_lump(i: PlantIn) -> bool { return i.part.x > 42.2 && i.part.x < 42.3; }
fn drawn_in(i: PlantIn, v: vec3f) -> vec3f {
    let z = floor(i.uv.x / 4096.0);
    let to = vec3f(vec2f(i.uv.x - z * 4096.0, z) / 4095.0 * 1.5 - 0.75, i.uv.y).xzy * i.at.w * vec3f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0), min(i.look.z, 1.0));
    let c = cos(i.look.x);
    let s = sin(i.look.x);
    return mix(to, v, smoothstep(92.0, 110.0, distance(i.at.xyz + vec3f(c * to.x - s * to.z, to.y, s * to.x + c * to.z), G.eye.xyz)));
}

// Handrails, rungs, cables (town/dress.rs) are told by their centre lines, a hundred more in part.x; part.y holds
// four numbers of six bits: the light, and how far this corner is from the line, steps of 4 mm.
fn is_thin(i: PlantIn) -> bool { return i.part.x > 99.5 && i.part.x < 199.5; }
// What is larger goes whole into a point, two hundred more in part.x: the same four numbers, the way there in steps of 15 cm.
fn is_set(i: PlantIn) -> bool { return i.part.x > 199.5 && i.part.x < 299.5; }
fn way_in(i: PlantIn, v: vec3f) -> vec3f {
    let n = u32(i.part.y);
    let o = (vec3f(f32((n >> 6u) & 63u), f32((n >> 12u) & 63u), f32(n >> 18u)) - 32.0) * 0.15;
    let to = v + o;
    let c = cos(i.look.x);
    let s = sin(i.look.x);
    return o * smoothstep(95.0, 122.0, distance(i.at.xyz + vec3f(c * to.x - s * to.z, to.y, s * to.x + c * to.z), G.eye.xyz));
}
// The fronts (town/fronts.rs), three hundred more in part.x: told by the bay and the storey they belong to, for a house is
// as wide as its lot says, and its storeys are 4 m high all the same: only here is it known how many it has. A bay that
// does not fit in its stretch of wall shrinks to a point.
fn is_hung(i: PlantIn) -> bool { return i.part.x > 299.5; }
struct Front { at: vec3f, normal: vec3f, uv: vec2f }
fn hung_front(i: PlantIn) -> Front {
    let size = i.at.w * vec2f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0));
    let told = u32(i.part.y);
    let across = u32(i.uv.x);
    let up = u32(i.uv.y);
    let turn = u32(i.normal.x);
    // (The wall: which way it looks, how far it leans out for each metre up.)
    let angle = f32(turn & 16383u) * 6.2831853 / 16384.0;
    let n = vec2f(cos(angle), sin(angle));
    let t = vec2f(n.y, -n.x);
    let lean = (f32(turn >> 14u) - 512.0) / 2048.0 * size.x / size.y;
    let foot = i.pos * size.xyx;
    let half = i.normal.y * size.x;
    let top = foot.y + i.normal.z * size.y;
    let middle = dot(foot.xz, t);
    var gone = false;

    // Along the wall: in a bay of 4 m, or at the ends of the row of them.
    let pitch = (up >> 17u) & 3u;
    let bay = select(4.0, 8.0, pitch == 2u);
    let whole = select(4.0, 8.0, pitch > 0u);
    var lo = ceil((middle - half) / whole - 0.02) * whole;
    var hi = floor((middle + half) / whole + 0.02) * whole;
    if (pitch == 3u) { lo = middle - half; hi = middle + half; }
    if (hi <= lo + 0.5) { gone = true; }
    let k = floor((lo + hi) * 0.5 / bay + 0.01) + f32((told >> 6u) & 255u) - 128.0;
    var x = k * bay;
    let on_line = (up & 1048576u) != 0u;
    switch ((up >> 12u) & 3u) {
        case 0u: { if (x < lo - 0.1 || x + select(bay, 0.0, on_line) > hi + 0.1) { gone = true; } }
        case 1u: { x = lo; }
        default: { x = hi; }
    }

    // Up it: the first storeys share what there is between the floor and a line of the storeys drawn on the wall
    // (or, on a wall that rises out of a street, they lie on these lines, round the level of the deck).
    let deck = (up & 2097152u) != 0u;
    let most = f32((told >> 23u) & 1u) + 2.0;
    var many = min(most, floor((top - foot.y) / 4.0 + 0.3));
    var base = foot.y;
    var line = round(foot.y / 4.0) + many;
    // (None lower than 3.3 m.)
    if (many > 0.0 && line * 4.0 - foot.y < 3.3 * many) { line += 1.0; }
    if (line * 4.0 > top + 0.2) { line -= 1.0; many = max(many - 1.0, 0.0); if (line * 4.0 - foot.y < 3.3 * many) { many -= 1.0; } }
    if (deck) { base = 88.0; many = 3.0; line = 25.0; if (foot.y > 88.1 || top < 99.9) { many = 0.0; } }
    let storey = select((line * 4.0 - base) / max(many, 1.0), 4.0, deck);
    let j = f32((told >> 14u) & 63u) - 32.0;
    var y = foot.y;
    var drawn = -1.0;
    switch ((up >> 14u) & 7u) {
        case 0u: { y = (line + j) * 4.0; if (y < foot.y + 0.5 || y > top - 0.9) { gone = true; } }
        case 1u: { }
        case 2u: { y = top; }
        case 3u: { y = base + j * storey; drawn = (line - many + j) * 4.0; }
        default: { y = select(foot.y, line * 4.0, many > 0.0); }
    }
    // (What belongs to a storey names it: gone with it.)
    let own_storey = (up >> 22u) & 3u;
    if (own_storey > 0u && f32(own_storey) > many) { gone = true; }

    let away = distance(i.at.xyz + vec3f(0.0, foot.y, 0.0) + vec3f(cos(i.look.x) * foot.x - sin(i.look.x) * foot.z, 0.0, sin(i.look.x) * foot.x + cos(i.look.x) * foot.z), G.eye.xyz);
    let kept = select(smoothstep(125.0, 95.0, away), smoothstep(62.0, 46.0, away), (up & 524288u) != 0u);
    let o = vec3f(f32(across & 4095u) - 1024.0, f32(up & 4095u) - 1024.0, f32(across >> 12u) - 200.0) * 0.005 * kept;
    var f: Front;
    let out = o.z + lean * (y + o.y - foot.y);
    let flat_ = foot.xz + t * (x + o.x - middle) + n * out;
    f.at = vec3f(flat_.x, y + o.y, flat_.y);
    if (gone) { f.at = foot; }
    let way = (told >> 20u) & 7u;
    f.normal = vec3f(n.x, 0.0, n.y);
    // (The rooms behind the panes are told by lines 4 m apart.)
    f.uv = vec2f(x + o.x, select(y, drawn, drawn >= 0.0) + o.y);
    if (way == 1u) { f.normal = vec3f(t.x, 0.0, t.y); f.uv.x = o.z; }
    if (way == 2u) { f.normal = vec3f(-t.x, 0.0, -t.y); f.uv.x = -o.z; }
    if (way == 3u) { f.normal = vec3f(0.0, 1.0, 0.0); f.uv.y = o.z; }
    if (way == 4u) { f.normal = vec3f(0.0, -1.0, 0.0); f.uv.y = o.z; }
    return f;
}

// They shrink to nothing where they get thinner than a pixel, all the corners of a piece about as much.
fn thickness(i: PlantIn, v: vec3f) -> vec3f {
    let n = u32(i.part.y);
    let o = (vec3f(f32((n >> 6u) & 63u), f32((n >> 12u) & 63u), f32(n >> 18u)) - 32.0) * 0.004;
    let c = cos(i.look.x);
    let s = sin(i.look.x);
    let far = distance(i.at.xyz + vec3f(c * v.x - s * v.z, v.y, s * v.x + c * v.z), G.eye.xyz);
    // (Copings, told by their height alone, sooner, all of them alike: they lie along the edges, and would crawl there.)
    let coping = o.x == 0.0 && o.z == 0.0;
    let least = select(0.35, 1.0, coping);
    return o * smoothstep(least, least * 2.0, select(length(o), 0.08, coping) / (far * u.screen.z)) * smoothstep(125.0, 95.0, far);
}

// The wind: gusts that cross the country, grass that lies down before them and gets up again, leaves
// that never keep quite still. (Only where one is close enough to see it.)
fn swayed(p: vec3f, i: PlantIn) -> vec3f {
    if (i.part.x < 9.5 || i.part.x > 19.5) { return p; }
    let near_ = smoothstep(160.0, 60.0, distance(i.at.xyz, G.eye.xyz));
    if (near_ <= 0.0) { return p; }
    let t = u.cam.w;
    let blow = vec2f(0.83, 0.56);
    let x = dot(i.at.xz, blow);
    let gust = 0.5 + 0.5 * sin(x * 0.11 - t * 0.9 + 1.7 * sin(dot(i.at.xz, vec2f(-0.56, 0.83)) * 0.045 + t * 0.13));
    let quick = sin(t * (2.6 + 0.9 * i.look.y) + i.look.y * 40.0 + x * 0.6);
    var push = 0.0;
    if (i.look.x >= 80.0) { push = i.pos.y * i.pos.y * i.at.w * (0.05 + 0.20 * gust + 0.045 * quick * (0.4 + gust)); }
    else { push = min(i.pos.y * i.pos.y * i.at.w * 0.004, 0.10) * (0.3 + gust + 0.35 * quick) + 0.018 * (0.3 + gust) * sin(t * 5.1 + dot(p, vec3f(3.1, 2.3, 2.7))); }
    push *= near_;
    return p + vec3f(blow.x * push, -0.35 * abs(push) * f32(i.look.x >= 80.0), blow.y * push);
}

fn stand(i: PlantIn, deep: f32) -> array<vec3f, 2> {
    let c = cos(i.look.x);
    let s = sin(i.look.x);
    // No two of a kind alike: slimmer, broader, leaning a little.
    let w = 0.85 + 0.35 * fract(i.look.y * 7.3);
    // (Up close no two stones are cut alike either.)
    if (i.part.x > 19.5) {
        // A building: as wide and as high as its lot says.
        let v = built(i, deep);
        let p = i.at.xyz + vec3f(c * v.x - s * v.z, v.y, s * v.x + c * v.z);
        var n = i.normal;
        if (is_hung(i)) { n = hung_front(i).normal; }
        return array<vec3f, 2>(p, vec3f(c * n.x - s * n.z, n.y, s * n.x + c * n.z));
    }
    let squat = select(1.0, mix(0.55, 1.30, fract(i.look.y * 5.3)), up_close() && i.part.x > 1.5 && i.part.x < 2.5);
    if (up_close() && i.part.x > 2.05 && i.part.x < 2.45) {
        // Caves and arches stand as they were cut.
        let z = i.pos.z * select(1.0, i.look.y, i.part.x > 2.25);
        let q = i.at.xyz + vec3f(c * i.pos.x - s * z, i.pos.y, s * i.pos.x + c * z) * i.at.w;
        return array<vec3f, 2>(q, vec3f(c * i.normal.x - s * i.normal.z, i.normal.y, s * i.normal.x + c * i.normal.z));
    }
    let v = vec3f(1.0, squat, 1.0) * vec3f(i.pos.x * w + i.pos.y * i.pos.y * (i.look.y - 0.5) * 0.08, i.pos.y, i.pos.z * w);
    let p = i.at.xyz + vec3f(c * v.x - s * v.z, v.y, s * v.x + c * v.z) * i.at.w;
    return array<vec3f, 2>(select(swayed(p, i), p, up_close()), vec3f(c * i.normal.x - s * i.normal.z, i.normal.y, s * i.normal.x + c * i.normal.z));
}

@vertex
fn vs_plant(i: PlantIn) -> PlantOut { return plant_out(i); }

fn plant_out(i: PlantIn) -> PlantOut {
    let pn = stand(i, ABYSS);
    var o: PlantOut;
    o.at = pn[0];
    o.pos = G.view_proj * vec4f(pn[0] - G.eye.xyz, 1.0);
    o.normal = pn[1];
    o.part = i.part;
    if (i.part.x > 99.5) { o.part = vec2f(i.part.x - select(100.0, 200.0, is_set(i)), f32(u32(i.part.y) & 63u) / 63.0); }
    o.look = i.look;
    o.size = i.at.w;
    o.model = i.pos * i.at.w;
    o.tone = i.tone;
    o.uv = i.uv;
    // Bark wound round the wood (flora.rs, wound): metres, told by the hundred.
    if (i.part.x < 0.5 && i.uv.y > 4.0) { o.uv = vec2f(100.0 + i.uv.x * i.at.w, (i.uv.y - 8.0) * i.at.w); }
    if (i.part.x > 19.5) {
        // On a building, metres along the wall and up it (flora_city.rs).
        o.model = built(i, ABYSS);
        let wide = i.at.w * min(i.look.z, 1.0);
        let wall = i.part.x < 33.5 || abs(i.part.x - 39.0) < 0.5;
        o.uv = i.uv * vec2f(wide, select(wide, i.at.w * min(1.0 / max(i.look.z, 1e-3), 1.0), wall));
        // (As much further down the wall as the foot was drawn down.)
        let under_ = on_deck(i32(floor(i.look.x / 10.0)));
        if (under_ > 0.0 && wall) { o.uv.y -= i.uv.y * under_; }
        o.uv.y += o.model.y - built(i, i.at.w * min(1.0 / max(i.look.z, 1e-3), 1.0) * 0.35).y;
        if (is_hung(i)) { o.part.x = i.part.x - 300.0; o.uv = hung_front(i).uv; }
    }
    return o;
}

// (In the maps of the shadows, only the plants ground_casts.wgsl kept, by number.)
struct Sown { at: vec4f, look: vec4f, tone: vec4f }
@group(2) @binding(3) var<storage, read> sown: array<Sown>;
struct CastIn {
    @location(0) pos: vec3f,
    @location(1) normal: vec3f,
    @location(2) part: vec2f,
    @location(3) which: u32,
    @location(6) uv: vec2f,
}
struct CastOut { @builtin(position) pos: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) card: f32 }

// A card is only where its leaves are. (Bolder the smaller they get, or they would melt away.)
fn leaf_cut(lod: f32) -> f32 { return mix(0.50, 0.20, clamp(lod / 5.0, 0.0, 1.0)); }
fn lod_of(dx: vec2f, dy: vec2f) -> f32 { return max(log2(max(max(length(dx), length(dy)) * 1024.0, 1e-3)), 0.0); }

@fragment
fn fs_shadow(i: CastOut) {
    let dx = dpdx(i.uv);
    let dy = dpdy(i.uv);
    if (i.card < 0.5) { return; }
    let tile = floor(i.uv.x * 0.5);
    let lod = lod_of(dx, dy);
    if (textureSampleLevel(looks, soft, vec2f(i.uv.x - 2.0 * tile, i.uv.y), i32(tile), lod).a < leaf_cut(lod)) { discard; }
}

fn cast_by(i: CastIn, k: i32) -> CastOut {
    let s = sown[i.which];
    let p = PlantIn(i.pos, i.normal, i.part, s.at, s.look, s.tone, i.uv);
    // (What is a hand high casts from a little higher: shadows are looked for a texel and a half off
    // the ground, and its own would start beside it, as if it floated.)
    let lift = vec3f(0.0, select(0.0, 0.09, k == 0 && s.look.x >= 80.0 && i.part.x < 19.5), 0.0);
    return CastOut(casts(p) * (G.shadow[k] * vec4f(stand(p, min(ABYSS, 600.0))[0] + lift, 1.0)), i.uv, step(9.5, i.part.x) * step(i.part.x, 19.5));
}

@vertex
fn vs_shadow_0(i: CastIn) -> CastOut { return cast_by(i, 0); }
@vertex
fn vs_shadow_1(i: CastIn) -> CastOut { return cast_by(i, 1); }
@vertex
fn vs_shadow_2(i: CastIn) -> CastOut { return cast_by(i, 2); }
@vertex
fn vs_shadow_3(i: CastIn) -> CastOut { return cast_by(i, 3); }

// Steam casts no shadow: its triangles shrink to a point.
// (Nor do the walls of a cave: they are inside.)
fn casts(i: PlantIn) -> vec4f { return select(vec4f(1.0), vec4f(0.0, 0.0, 0.0, 1.0), (TROPIC && i.part.x > 7.5 && i.part.x < 8.5) || (up_close() && i.part.x > 2.15 && i.part.x < 2.45)); }

// What grows between the plants (sow_underfoot): of the colour the place has from above.
fn underfoot(kind: i32, tint: f32, tone: vec4f) -> vec3f {
    let own = fract(tint * 5.7);
    var c = tone.rgb;
    // (From orbit that world is of the colour of its blossom: its grass is green under the petals.)
    if (biota() == SAKURA) { c = mix(c, vec3f(0.105, 0.145, 0.050), 0.75); }
    // A field of blades swallows light and shows less colour than a slab painted with it.
    c = mix(vec3f(dot(c, vec3f(0.30, 0.55, 0.15))), c, 0.84);
    if (kind == 10) { return mix(c, G.wood.rgb, select(0.40, 0.0, biota() == SAKURA)) * mix(0.70, 1.0, own); }
    if (kind == 11) { return mix(c, G.wood.rgb, select(0.30, 0.0, biota() == SAKURA)) * mix(vec3f(0.85, 0.95, 0.80), vec3f(1.05, 1.0, 0.85), own); }
    return c * mix(vec3f(0.95, 1.04, 0.86), vec3f(1.22, 1.12, 0.92), own);
}
// Flowers keep company with their own kind (`patch_`), a few strangers among them.
fn petals(patch_: f32, tint: f32) -> vec3f {
    let k = fract(patch_ * 3.0 + 0.12 * tint);
    if (k < 0.30) { return vec3f(0.72, 0.70, 0.62); }
    if (k < 0.55) { return vec3f(0.74, 0.50, 0.05); }
    if (k < 0.75) { return vec3f(0.34, 0.20, 0.58); }
    if (k < 0.90) { return vec3f(0.68, 0.24, 0.36); }
    return vec3f(0.62, 0.06, 0.03);
}

// What a surface of that roughness mirrors of the sun (`sun`: how much of it gets there), and of
// what lies around (`open`).
fn sheen(n: vec3f, v: vec3f, rough: f32, L: Light, sun: f32, open: f32) -> vec3f {
    // (Leaves and bark have no clean edge to shine along: never quite grazing.)
    let nv = clamp(abs(dot(n, v)), 0.30, 1.0);
    let nl = max(dot(n, G.sun.xyz), 0.0);
    let hv = normalize(v + G.sun.xyz + vec3f(1e-6));
    let nh = max(dot(n, hv), 0.0);
    let a2 = rough * rough * rough * rough;
    let d = nh * nh * (a2 - 1.0) + 1.0;
    let k = rough * rough * 0.5;
    let vis = 0.25 / ((nv * (1.0 - k) + k) * (nl * (1.0 - k) + k));
    let f = 0.04 + 0.40 * pow(1.0 - max(dot(v, hv), 0.0), 5.0);
    let back = (0.012 + 0.12 * pow(1.0 - nv, 5.0)) * (1.0 - rough);
    // (Of the sky, its light more than its blue: in the woods it is green all round.)
    let sky = around(reflect(-v, n), L);
    return L.sun * nl * sun * f * vis * a2 / (PI * d * d) + mix(sky, vec3f(dot(sky, vec3f(0.30, 0.55, 0.15))), 0.7) * back * open;
}

// Bark at `at` metres round the trunk and up it. x: height, 0 at the bottom of the crevices, 1 on
// the plates; yz: its slope that way; w: tone. Its tile (looks.wgsl, 7) at two sizes: long plates,
// then the scales and fibres on them.
fn bark(at: vec2f, dx: vec2f, dy: vec2f, fp: f32, tint: f32) -> vec4f {
    let wide = vec2f(1.0 / 1.10, 1.0 / 2.10);
    let fine = vec2f(1.0 / 0.41, 1.0 / 0.67);
    // (Pushed this way and that, or the tile would show from one trunk to the next.)
    let bent = textureSampleLevel(looks, soft, at * vec2f(0.21, 0.13) + tint * 3.7, 8, 3.0);
    let p = at + vec2f(0.16, 0.60) * (bent.ra - 0.5) + tint * vec2f(7.3, 11.9);
    let a = textureSampleGrad(looks, soft, p * wide, 7, dx * wide, dy * wide);
    var high = smoothstep(0.02, 0.62, a.g);
    var tone = bent.r + 2.8 * (a.r - 0.41);
    // (The tile tells its slope per 1/64 of a side.)
    var lean = (a.ba - 0.5) * wide;
    let show = smoothstep(0.030, 0.006, fp);
    if (show > 0.0) {
        let b = textureSampleGrad(looks, soft, p * fine + 0.31, 7, dx * fine, dy * fine);
        // (Down in the crevices the small ones are lost.)
        let on = show * (0.25 + 0.75 * high);
        high *= 1.0 + 0.55 * on * (b.g - 0.39);
        tone += 2.4 * on * (b.r - 0.41);
        lean += 0.22 * on * (b.ba - 0.5) * fine;
    }
    return vec4f(clamp(0.10 + 0.90 * high, 0.0, 1.0), clamp(lean * 128.0 * 0.034 * smoothstep(0.09, 0.03, fp), vec2f(-1.6), vec2f(1.6)), tone);
}

@fragment
fn fs_plant(i: PlantOut) -> @location(0) vec4f {
    let uv_x = dpdx(i.uv);
    let uv_y = dpdy(i.uv);
    let at_x = dpdx(i.at);
    let at_y = dpdy(i.at);
    let model_x = dpdx(i.model);
    let model_y = dpdy(i.model);
    var part = i.part.x;
    if (part > 19.5) { turn_shade(i.pos.xy); return house(i, uv_x, uv_y, at_x, at_y); }
    // A card: a picture of leaves, cut out along them.
    let on_card = part > 9.5;
    var picture = vec4f(0.5, 0.5, 0.5, 1.0);
    var tile = 0;
    if (on_card) {
        tile = i32(floor(i.uv.x * 0.5));
        let uv = vec2f(i.uv.x - 2.0 * f32(tile), i.uv.y);
        picture = textureSampleGrad(looks, soft, uv, tile, uv_x, uv_y);
        // (Its edges melt over the frames: no leaf is cut out with scissors.)
        let grain = fract(52.9829189 * fract(dot(floor(i.pos.xy), vec2f(0.06711056, 0.00583715))) + G.flora.w * 0.61803399);
        let lod = lod_of(uv_x, uv_y);
        if (picture.a < leaf_cut(lod) + (grain - 0.5) * 0.30 * smoothstep(3.0, 0.5, lod)) { discard; }
        // (A card seen by its edge is but a line.)
        if ((tile == 9 || tile == 10 || tile == 14) && lod < 2.0) {
            if (abs(dot(normalize(cross(at_x, at_y)), normalize(i.at - G.eye.xyz))) < 0.20 * grain) { discard; }
        }
        part = 1.0;
    }
    turn_shade(i.pos.xy);
    let rel = i.at - G.eye.xyz;
    let dist = length(rel);
    let v = -rel / dist;
    let fp = dist * u.screen.z;
    let kind = i32(floor(i.look.x / 10.0));
    let tint = i.look.y;
    var n = normalize(i.normal);
    var alb: vec3f;
    var through = 0.0;
    // How much light gets down to it between its own leaves, or into its cracks; how rough it is
    // (over 1: it mirrors nothing), and how much of the sun goes through.
    var open = 1.0;
    var rough_ = 2.0;
    var thin = 1.0;
    let cave = up_close() && part > 2.15 && part < 2.45;
    if (cave) {
        // Only what lies in the rock: before it there is air.
        let at = locate(i.at);
        let over = macro_height(at.xy);
        if (at.z > over - 0.45 * smoothstep(0.0, 4.0, over) - 0.05) { discard; }
        // Nor what the rock before it is too thin to hide.
        if (at.z > over - 5.0 && cave_at(i.at, at.z, 1.16).y <= 0.0) { discard; }
        if (dot(n, v) < 0.0) { n = -n; }
    }
    let mono = select(biota(), 0, urban());
    if (!up_close() && on_card) {
        // No leaf in one's eye: those within reach thin out.
        let grain = fract(52.9829189 * fract(dot(floor(i.pos.xy), vec2f(0.06711056, 0.00583715))) + G.flora.w * 0.61803399);
        let room = select(2.6, 0.8, kind >= 8);
        if (dist < room * (0.55 + 0.45 * grain)) { discard; }
    }
    if (part > 8.5) {
        // Bladders full of gas, and lanterns: thin skins veined like leaves.
        alb = mono_leaf(mono, kind, tint, i.tone.rgb);
        let a = noised(i.model * 0.35 + tint * 31.0, 1024) * smoothstep(2.6, 0.6, fp);
        let vein = 1.0 - smoothstep(0.02, 0.09, abs(a.x));
        alb = mix(alb * (1.0 + 0.5 * a.x), alb * vec3f(0.55, 0.45, 0.45), vein * 0.6);
        // Green gardens on top.
        alb = mix(alb, vec3f(0.085, 0.16, 0.065), smoothstep(0.45, 0.85, n.y + 0.9 * a.x) * select(0.0, 0.85, mono == ALOFT && kind == 3));
        n = normalize(n - a.yzw * 0.25);
        alb *= 0.55 + 0.45 * i.part.y;
        through = 0.8;
    } else if (part > 7.5) {
        // Steam, torn as it rises.
        let q = i.model - vec3f(0.0, u.cam.w * 7.0, 0.0);
        let o = noised(q * 0.16 + tint * 47.0, 1024);
        let a = noised(q * 0.5 + tint * 13.0, 1024);
        if (1.0 - abs(dot(n, v)) + 0.9 * o.x + 0.7 * a.x + 0.25 * (1.0 - i.part.y) > 0.78) { discard; }
        // Half see-through: a share of the pixels, thinner at the edges and higher up.
        let grain = fract(52.9829189 * fract(dot(floor(i.pos.xy), vec2f(0.06711056, 0.00583715))));
        if (grain > 0.25 + 0.75 * abs(dot(normalize(i.normal), v)) - 0.3 * o.x) { discard; }
        n = normalize(n - o.yzw * 0.4 - a.yzw * 0.3);
        alb = vec3f(0.80, 0.82, 0.83);
        through = 0.9;
    } else if (part > 2.5) {
        // Fungi, mosses, blades and crystals.
        alb = mono_leaf(mono, kind, tint, i.tone.rgb);
        let a = noised(i.model * 0.7 + tint * 31.0, 1024) * smoothstep(1.4, 0.3, fp);
        let b = noised(i.model * 3.1 + tint * 17.0, 1024) * smoothstep(0.35, 0.08, fp);
        if (part < 3.5) {
            // Stem pale, cap in rings and spots.
            let up = smoothstep(0.72, 0.95, i.part.y);
            alb = mix(vec3f(0.55, 0.49, 0.42), alb, max(up, select(0.0, 1.0, kind == 3 || (TROPIC && kind != 0 && kind != 1 && kind != 2) || mono == ATOLLS)));
            // (Fibres run up the stem.)
            let fibre = noised(vec3f(i.model.x * 4.5, i.model.y * 0.45, i.model.z * 4.5) + tint * 23.0, 1024).x * smoothstep(0.30, 0.08, fp);
            alb *= mix(vec3f(1.0 + 0.28 * a.x + 0.42 * fibre) * mix(vec3f(0.80, 0.70, 0.58), vec3f(1.0), smoothstep(0.0, 0.25, i.part.y)), vec3f(1.0 + 0.8 * a.x + 0.5 * b.x), up);
            alb = mix(alb, vec3f(0.68, 0.62, 0.54), smoothstep(0.2, 0.32, b.x + a.x * 0.5) * up * step(0.55, fract(tint * 3.7)) * 0.7);
            n = normalize(n - a.yzw * 0.2 - b.yzw * 0.12);
            through = 0.25;
        } else if (part < 4.5) {
            alb = mix(vec3f(0.46, 0.36, 0.30), alb, 0.3);
            through = 0.5;
        } else if (part < 5.5) {
            let c = noised(i.model * 1.7 + tint * 11.0, 1024) * smoothstep(0.8, 0.15, fp);
            // (Heads close together, dark between them; old ones brown.)
            let d = noised(i.model * 9.0 + tint * 5.0, 1024) * smoothstep(0.11, 0.03, fp);
            let high = 0.5 + 0.9 * a.x + 0.8 * c.x + 0.7 * b.x + 0.5 * d.x;
            alb *= clamp(0.35 + 1.25 * high, 0.25, 2.0);
            alb = mix(alb, vec3f(dot(alb, vec3f(0.36, 0.50, 0.14))) * vec3f(1.25, 1.0, 0.62), smoothstep(0.0, 0.45, a.x - 0.4 * c.x) * 0.55);
            open = mix(0.40, 1.0, smoothstep(0.05, 0.65, high));
            n = normalize(n - a.yzw * 0.45 - c.yzw * 0.4 - b.yzw * 0.25 - d.yzw * 0.12);
            through = 0.10;
        } else if (part < 6.5) {
            if (dot(n, v) < 0.0) { n = -n; }
            // Thin blades glow through: never as dark as an underside.
            if (mono >= CASCADE && n.y < 0.0) { n = -n; }
            alb *= 0.8 + 0.5 * i.part.y;
            through = 0.45;
            if (!up_close()) {
                // Veins and scars along the blade, no two of one tone; a skin of wax.
                let c = noised(i.model * vec3f(3.0, 1.1, 3.0) + tint * 29.0, 1024).x * smoothstep(0.35, 0.08, fp);
                alb *= clamp(1.0 + 0.40 * a.x + 0.45 * c + 0.45 * b.x, 0.45, 1.6);
                alb = mix(alb, alb * vec3f(1.35, 1.05, 0.66), smoothstep(0.05, 0.40, c - 0.4 * b.x) * 0.6);
                n = normalize(n - a.yzw * 0.10 - b.yzw * 0.10);
                through = 0.28;
                rough_ = mix(0.58, 0.85, smoothstep(0.02, 0.15, fp));
            }
            if (up_close()) {
                // Across the leaf, -1 to 1 (flora.rs, foliage).
                let s = (part - 6.0) * 2.5;
                if (kind == 0) {
                    // A spray of needles: gaps between them, as long as a pixel can show one.
                    let w = max(fwidth(s) * 7.0, 1e-3);
                    let comb = abs(fract(s * 3.5 + 0.25) - 0.5) * 2.0;
                    if (w < 1.6 && dist < 110.0 && abs(s) > 1e-4 && comb < 0.52 * smoothstep(1.6, 0.6, w)) { discard; }
                } else {
                    // Folded along the rib, one half in the light.
                    alb *= 1.0 + 0.22 * sign(s) * smoothstep(0.0, 0.25, abs(s));
                    alb = mix(alb, alb * 1.5 + 0.015, smoothstep(0.12, 0.0, abs(s)) * step(1e-4, abs(s)) * 0.6);
                }
                if (kind < 4 && dist > 22.0) {
                    // From further away a card stands for a spray: ragged, sky between its twigs.
                    let seen_ = smoothstep(0.34, 0.10, fp) * smoothstep(22.0, 40.0, dist);
                    let twigs = noised(i.model * 3.6 + tint * 29.0, 1024).x + 0.55 * noised(i.model * 8.3, 1024).x * smoothstep(0.16, 0.05, fp);
                    if (twigs > mix(0.9, 0.10, seen_)) { discard; }
                }
                // No two sprigs of one green: dry ones, young ones.
                alb *= clamp(1.0 + 0.55 * a.x + 0.75 * b.x, 0.4, 1.8);
                alb = mix(alb, alb * vec3f(1.55, 1.18, 0.70), smoothstep(0.10, 0.45, b.x + 0.5 * a.x) * 0.55);
            }
        } else {
            alb = mix(mix(vec3f(0.42, 0.28, 0.46), vec3f(0.60, 0.50, 0.36), step(0.5, fract(tint * 9.1))), vec3f(0.75), 0.25 * i.part.y);
            through = 0.6;
            if (mono == GLASS) {
                // Black glass, clear brown where it is thin.
                alb = mix(vec3f(0.012, 0.012, 0.016), vec3f(0.075, 0.032, 0.018), step(0.75, fract(tint * 9.1)) * i.part.y) * (1.0 + 1.5 * a.x);
                through = 0.0;
            }
        }
        alb *= select(0.35, 0.65, part < 4.5) + select(0.65, 0.35, part < 4.5) * i.part.y;
    } else if (part < 0.5 && mono > 0) {
        alb = mono_wood(mono, kind, tint, i.model, fp) * (0.45 + 0.55 * i.part.y);
    } else if (part < 0.5) {
        // Browner or greyer from one tree to the next.
        alb = mix(vec3f(0.112, 0.084, 0.060), vec3f(0.104, 0.090, 0.071), fract(tint * 9.7));
    } else if (part < 1.5) {
        // The world's own flora: conifers darker and colder, savanna trees dustier.
        var leaf = G.wood.rgb;
        if (kind == 0) { leaf = G.wood.rgb * vec3f(0.62, 0.72, 0.78); }
        if (kind == 2) { leaf = mix(G.trop.rgb, G.wood.rgb, 0.25) * 0.85; }
        if (kind == 3) { leaf = mix(G.trop.rgb, G.dry.rgb, 0.4) * 0.8; }
        if (kind == 4) { leaf = mix(G.wood.rgb, G.dry.rgb, 0.1 + 0.3 * tint) * 0.7; }
        // Close to the colour the place has from above, so that the woods do not change as the
        // trees take over from it.
        leaf = mix(leaf * 0.7, i.tone.rgb, (0.45 + 0.35 * i.tone.w) * select(1.0, 0.45, kind == 0));
        if (urban() && kind < 8) { leaf = city_leaf(tint); } else if (kind >= 8) {
            // Underfoot: the colour of the place, greener below, bleached at the tips.
            leaf = underfoot(kind, tint, i.tone);
        } else if (mono > 0) { leaf = mono_leaf(mono, kind, tint, i.tone.rgb); }
        alb = leaf * select(mix(vec3f(0.72, 0.8, 0.8), vec3f(1.4, 1.22, 0.95), tint), vec3f(1.0), kind >= 8);
        // Clusters of leaves.
        let show = smoothstep(0.5, 0.12, fp);
        // A spray of leaves (flora.rs, foliage): how far across it, 0 along its rib.
        let card = !up_close() && part > 1.05;
        let rim = clamp((part - 1.1) / 0.35, 0.0, 1.0);
        let coarse = smoothstep(1.3, 0.3, fp);
        if (coarse > 0.0) {
            var a = vec4f(0.0);
            var b = vec4f(0.0);
            if (card) {
                // Ragged along its edges, twig by twig, and lighter there.
                // (A spray two metres long is many leaves: cut out one by one as far as they show.
                // Before all the rest: most of what is drawn here ends up as a gap.)
                a = noised(i.model * 3.4 + tint * 23.0, 1024) * smoothstep(0.45, 0.15, fp);
                if (rim * 0.74 + 1.35 * a.x > 0.80) { discard; }
                if (fp < 0.17) { b = noised(i.model * 7.3 + a.yzw * 1.6 + tint * 11.0, 1024) * smoothstep(0.17, 0.06, fp); }
                if (rim * 0.74 + 1.35 * a.x + 0.85 * b.x > 0.50) { discard; }
                alb *= clamp(1.12 + 0.20 * rim + 0.4 * b.x, 0.7, 1.6);
            }
            var o = vec4f(0.0);
            if (!card && !on_card) { o = noised(i.model * 0.62 + tint * 47.0, 1024); }
            if (show > 0.0 && !card && !on_card) {
                a = noised(i.model * 1.9 + tint * 31.0, 1024) * show;
                b = noised(i.model * 5.1 + tint * 17.0, 1024) * show;
            }
            // (Never down to black: light comes through the leaves, and from those around.)
            alb *= clamp(1.0 + coarse * 0.75 * o.x + 0.65 * a.x + 0.75 * b.x, 0.5, 1.7);
            // Sky through the edges of the crown.
            let edge = 1.0 - abs(dot(n, v));
            if (!card && !on_card && airy(mono, kind) && edge + (coarse * 0.7 * o.x + 0.75 * a.x + 0.65 * b.x) * smoothstep(0.15, 0.6, edge) > mix(1.05, 0.8, show)) { discard; }
            n = normalize(n - coarse * o.yzw * 0.45 - a.yzw * 0.28 - b.yzw * 0.2);
        }
        alb *= 0.45 + 0.55 * i.part.y;
        // (No leaf is as green as a colour of the palette, in the light of so much sky.)
        // (Gold and blossom keep theirs.)
        alb = mix(vec3f(dot(alb, vec3f(0.30, 0.55, 0.15))), alb, mix(1.0, 0.76, smoothstep(0.0, 0.22, (alb.g - max(alb.r, alb.b)) / max(alb.g, 1e-4))));
        through = select(0.45, 0.16, on_card);
        if (on_card) {
            let lean = picture.gb * 2.0 - 1.0;
            // Which way across and down the card lie.
            let det = uv_x.x * uv_y.y - uv_x.y * uv_y.x;
            let s_ = sign(det + 1e-20);
            let across = normalize((at_x * uv_y.y - at_y * uv_x.y) * s_ + vec3f(1e-9));
            let down = normalize((at_y * uv_x.x - at_x * uv_y.x) * s_ + vec3f(1e-9));
            let grass_ = tile == 12 || tile == 15 || tile == 16;
            let close_ = smoothstep(0.10, 0.02, fp) * select(1.0, 0.0, tile == 13);
            n = normalize(n + (across * lean.x - down * lean.y) * mix(0.75, 1.0, close_));
            // The leaf itself: those on top thin and bright, those behind in their shade.
            thin = smoothstep(0.14, 0.52, picture.r);
            open = mix(1.0, mix(0.50, 1.0, thin), smoothstep(0.35, 0.05, fp));
            rough_ = select(0.44 + 0.16 * fract(tint * 5.3), 0.62, tile == 11 || tile == 14 || grass_);
            if (tile == 11) { rough_ = 0.80; }
            rough_ = mix(rough_, 0.85, smoothstep(0.012, 0.12, fp));
            if (tile == 13 || fp > 0.06) { rough_ = 2.0; }
            // (At the foot of a tuft it is night: it grows out of the ground, it is not laid on it.)
            if (grass_ || kind >= 8) { open *= mix(0.38, 1.0, smoothstep(0.40, 0.72, i.part.y)); }
            // Each plant its own green, each leaf its own tone: old ones, young ones.
            let own = fract(tint * 13.7);
            let head = grass_ && lean.y < 0.12 && i.part.y > 0.62;
            if (tile == 15 && !head) { alb = mix(G.wood.rgb, i.tone.rgb, 0.6) * 0.9; }
            if (kind == 9) { alb = select(i.tone.rgb * 1.05, petals(i.tone.w, tint), head); }
            alb *= mix(vec3f(0.80, 0.88, 0.76), vec3f(1.12, 1.04, 0.88), own);
            if (close_ > 0.0) {
                // From spray to spray, and from leaf to leaf (the way each leans is its own).
                let spray_ = 1.6 * (textureSampleLevel(looks, soft, (i.model.xz + i.model.yy * vec2f(0.7, -0.5)) * select(0.16, 0.8, kind >= 8) + tint * 3.0, 8, 2.0).r - 0.5);
                let each = lean.x * 0.55 + lean.y * 0.35;
                alb *= 1.0 + close_ * (vec3f(0.42, 0.16, -0.12) * spray_ + vec3f(0.26, 0.05, -0.22) * each);
                // Twigs are of wood.
                if (tile == 9 || tile == 10 || tile == 11 || tile == 14) { alb = mix(alb, vec3f(0.095, 0.070, 0.048), 0.8 * close_ * smoothstep(0.24, 0.15, picture.r)); }
            }
            let t = picture.r * 1.9;
            alb *= mix(vec3f(0.68, 0.69, 0.60), vec3f(1.10, 1.09, 0.94), clamp(t * 0.8 - 0.25, 0.0, 1.0)) * (0.12 + 0.88 * t);
            // Stands of one kind, or of one age: no forest is even.
            let on_ = lattice(locate(i.at).xy);
            let stand_ = textureSampleLevel(looks, soft, vec2f(on_.x + 0.37 * on_.y, on_.z - 0.41 * on_.y) / 4096.0, 8, max(log2(fp * 0.25), 0.0));
            let seen_far = smoothstep(60.0, 15.0, fp);
            alb *= 1.0 + 0.95 * (stand_.r - 0.5) * seen_far;
            alb *= mix(vec3f(1.0), vec3f(1.20, 1.02, 0.72), clamp(1.6 * (stand_.a - 0.5), -0.12, 0.7) * seen_far);
            // From the inside of a crown to its rim there is more light than on a ball.
            alb *= select(0.94, 0.68, up_close());
            // (Great fronds hang one under the other: deeper green, the young ones on top paler.)
            if (tile == 17 && kind < 8) { alb *= vec3f(0.50, 0.46, 0.46) * mix(0.75, 1.25, i.part.y); }
            // (Needles are dark enough by themselves: young ones at the tips, lit along the boughs.)
            if (tile == 11) {
                alb *= mix(vec3f(1.55, 1.60, 1.50), vec3f(2.60, 2.70, 2.05), i.part.y * i.part.y);
                // (Their green is a dull one.)
                alb = mix(vec3f(dot(alb, vec3f(0.30, 0.55, 0.15))) * vec3f(1.05, 1.0, 0.86), alb, 0.96) * 1.25;
            }
        }
        if (mono == GIANT && kind == 2 && !card && !on_card) {
            // Clumps the size of ordinary trees make up a crown this wide.
            let c = noised(i.model * 0.075 + tint * 47.0, 1024);
            let e = noised(i.model * 0.21 + tint * 13.0, 1024);
            if (1.0 - abs(dot(normalize(i.normal), v)) + 0.9 * c.x + 0.8 * e.x > 1.0) { discard; }
            alb *= clamp(1.35 + 1.1 * c.x + 1.3 * e.x, 0.4, 2.2);
            n = normalize(n - c.yzw * 0.55 - e.yzw * 0.45);
            through = 0.55;
        }
    } else if (part < 0.5) {
        alb = vec3f(0.0);
    } else {
        let a = noised(i.model * 0.9 + tint * 31.0, 1024);
        let b = noised(i.model * 3.7, 1024);
        let calm = select(0.45, 1.0, up_close());
        n = normalize(n - (a.yzw * 0.35 + b.yzw * 0.2) * smoothstep(0.6, 0.1, fp) * calm);
        alb = mix(G.rock.rgb, i.tone.rgb, 0.45) * (0.85 + 0.3 * tint + (0.35 * a.x + 0.3 * b.x) * calm);
        if (mono >= CASCADE && kind < 8) {
            alb = ocean_stone(mono, kind, alb, tint, (0.35 * a.x + 0.3 * b.x * smoothstep(0.6, 0.1, fp)) * calm, i.model, locate(i.at).z, n.y) * mix(1.0, 0.5 + 0.5 * i.part.y, select(0.35, 1.0, kind != 5));
        }
    }
    if (part < 0.5 && dist < 260.0) {
        // Bark, laid on from two sides that melt into one another: ridges, furrows, the light along them.
        let on = smoothstep(260.0, 120.0, dist);
        var b = vec4f(0.0);
        var bump = vec3f(0.0);
        if (i.uv.x > 50.0) {
            // Wound round it: no side is the mirror of the next.
            b = bark(i.uv - vec2f(100.0, 0.0), uv_x, uv_y, fp, tint);
            let s_ = sign(uv_x.x * uv_y.y - uv_x.y * uv_y.x + 1e-20);
            let round_ = normalize((at_x * uv_y.y - at_y * uv_x.y) * s_ + vec3f(1e-9));
            let along = normalize((at_y * uv_x.x - at_x * uv_y.x) * s_ + vec3f(1e-9));
            bump = round_ * b.y + along * b.z;
        } else {
            let w0 = pow(abs(normalize(i.normal).xz), vec2f(4.0)) + 1e-4;
            let w = w0 / (w0.x + w0.y);
            if (w.x > 0.08) { let c = bark(i.model.zy, model_x.zy, model_y.zy, fp, tint); b += vec4f(c.x, 0.0, 0.0, c.w) * w.x; bump += vec3f(0.0, c.z, c.y) * w.x; }
            if (w.y > 0.08) { let c = bark(i.model.xy + 0.37, model_x.xy, model_y.xy, fp, tint); b += vec4f(c.x, 0.0, 0.0, c.w) * w.y; bump += vec3f(c.y, c.z, 0.0) * w.y; }
        }
        n = normalize(n - bump * on);
        // Weathered grey on the plates, dark and warm between them.
        let grey = vec3f(dot(alb, vec3f(0.34, 0.46, 0.20)));
        // (From afar, the mean of the two.)
        alb *= mix(vec3f(0.80, 0.77, 0.74), mix(vec3f(0.60, 0.53, 0.46), mix(alb, grey, 0.26) / max(alb, vec3f(1e-3)) * 0.98, b.x) * (0.80 + 0.36 * b.w), on);
        open = mix(1.0, mix(0.42, 1.0, smoothstep(0.05, 0.75, b.x)), on * smoothstep(0.14, 0.04, fp));
        rough_ = mix(0.97, 0.80, b.x);
        // Moss at the foot, on the side the sun leaves, first where the rain stays; lichen in blots.
        let side_ = 0.5 - 0.4 * dot(normalize(i.normal), G.sun.xyz);
        let blot = noised(i.model * 2.3 + tint * 13.0, 1024).x + 0.5 * noised(i.model * 7.9, 1024).x * smoothstep(0.10, 0.03, fp);
        let damp = smoothstep(0.35, 0.8, i.tone.w) * smoothstep(0.35, 0.75, side_ + 0.55 * smoothstep(3.0, 0.0, i.model.y) - 0.25 + 0.55 * blot + 0.2 * (b.w - 0.5)) * smoothstep(5.0, 1.0, i.model.y);
        alb = mix(alb, underfoot(8, 0.0, i.tone) * (0.35 + 0.45 * b.x), damp * 0.70 * on);
        rough_ = mix(rough_, 1.2, damp);
        let crust = smoothstep(0.22, 0.62, blot * 0.9 + 0.40 * (b.w - 0.5) + 0.10 * side_) * b.x * (0.55 + 0.75 * b.w) * (1.0 - damp);
        alb = mix(alb, mix(grey * 1.5, vec3f(0.17, 0.185, 0.14), 0.5), crust * 0.36 * on);
    }
    if (!up_close() && part > 1.5 && part < 2.5 && dist < 200.0) {
        // Stones of the matter of the rock around.
        let w0 = pow(abs(i.normal), vec3f(5.0));
        let w = w0 / (w0.x + w0.y + w0.z);
        let shift = tint * 9.0;
        var tone = 0.0;
        var high = 0.0;
        var bump = vec3f(0.0);
        for (var j = 0; j < 3; j++) {
            let k = select(select(1.0 / 0.21, 1.0 / 0.8, j == 1), 1.0 / 3.4, j == 0);
            let show = smoothstep(select(0.10, 0.03, j == 2), select(0.02, 0.006, j == 2), fp * k) * select(select(0.55, 0.85, j == 1), 1.0, j == 0);
            if (show <= 0.0) { continue; }
            if (w.x > 0.05) { let q = pieces(2, i.model.zy * k + shift, model_x.zy * k, model_y.zy * k, 4096, 1.0); tone += (q.r - 0.42) * w.x * show; high += q.g * w.x; bump += vec3f(0.0, q.w, q.z) * w.x * show; }
            if (w.y > 0.05) { let q = pieces(2, i.model.xz * k + shift, model_x.xz * k, model_y.xz * k, 4096, 1.0); tone += (q.r - 0.42) * w.y * show; high += q.g * w.y; bump += vec3f(q.z, 0.0, q.w) * w.y * show; }
            if (w.z > 0.05) { let q = pieces(2, i.model.xy * k + shift, model_x.xy * k, model_y.xy * k, 4096, 1.0); tone += (q.r - 0.42) * w.z * show; high += q.g * w.z; bump += vec3f(q.z, q.w, 0.0) * w.z * show; }
        }
        let on = smoothstep(200.0, 90.0, dist);
        alb *= max(1.0 + 2.3 * tone * on, 0.22);
        n = normalize(n - (bump - n * dot(bump, n)) * 2.2 * on);
        // Little light in its cracks and hollows; worn smooth where it stands out.
        open = mix(1.0, mix(0.42, 1.0, smoothstep(-0.16, 0.06, tone)) * mix(0.45, 1.0, smoothstep(0.05, 0.42, i.part.y)), on);
        rough_ = mix(0.90, 0.66, clamp(high * 0.7, 0.0, 1.0));
        // Lichen in round crusts, pale ones and a few of rust, on what sees the sky.
        let spot = textureSampleGrad(looks, soft, (i.model.xz + 0.4 * i.model.yy) / 1.7 + shift, 8, (model_x.xz + 0.4 * model_x.yy) / 1.7, (model_y.xz + 0.4 * model_y.yy) / 1.7);
        let crust = smoothstep(0.66, 0.74, spot.b + 0.35 * tone) * smoothstep(0.44, 0.56, spot.r) * smoothstep(-0.1, 0.5, normalize(i.normal).y) * on;
        let light_ = dot(alb, vec3f(0.30, 0.55, 0.15));
        alb = mix(alb, mix(vec3f(0.36, 0.38, 0.30), vec3f(0.42, 0.24, 0.07), step(0.62, spot.a)) * (0.35 + 1.6 * light_), crust * 0.55);
        // Earth at the foot; in the woods, moss where the rain stays.
        alb = mix(alb, i.tone.rgb * 0.55, 0.75 * smoothstep(0.45, 0.0, i.part.y + 0.8 * tone) * on);
        let moss = smoothstep(0.25, 0.8, i.tone.w) * smoothstep(0.62, 0.92, n.y * 0.62 + 1.1 * tone + 0.55 * noised(i.model * 1.7 + tint * 19.0, 1024).x + 0.22);
        alb = mix(alb, underfoot(8, 0.0, i.tone) * (0.34 + high * 0.55), moss * 0.75 * on);
    }
    if (up_close() && part > 1.5 && part < 2.5) {
        // The same stone as the cliffs.
        if (part > 2.05) {
            let warm = smoothstep(2.2, 3.4, i.tone.r / max(i.tone.b, 1e-3));
            alb = mix(mix(i.tone.rgb, vec3f(0.485, 0.455, 0.395), 0.72), mix(i.tone.rgb, vec3f(0.400, 0.150, 0.075), 0.5), warm * 0.6);
        }
        lay_stone(i.model + tint * 40.0);
        let r = limestone(i.model + tint * 40.0, i.model.y, alb, n.y, fp);
        alb = r.alb;
        n = normalize(n - (r.n - n * dot(r.n, n)) * 0.45);
    }
    let snow = select(1.0, 0.0, urban() && kind < 8) * smoothstep(0.2, 0.8, i.look.z) * smoothstep(0.0, 0.6, n.y) * 0.85;
    alb = mix(alb, vec3f(0.82, 0.85, 0.9), snow);
    let L = light_at(vec3f(0.0, 1.0, 0.0));
    let nl = dot(n, G.sun.xyz);
    var lit = max((nl + through) / (1.0 + through), 0.0) + through * 0.35 * pow(max(dot(-v, G.sun.xyz), 0.0), 3.0);
    var shade = i.look.w * tree_shade(i.at + G.sun.xyz * 0.3, normalize(i.normal));
    // Weed lying on the water: too thin for the shadow maps.
    if (mono >= CASCADE && part > 5.5 && i.look.w > 0.0 && locate(i.at).z < 1.5) { shade = i.look.w; }
    // (Under the giants the light comes from every side, green.)
    var ambient = around(n, L) * (0.45 + 0.55 * i.part.y) * select(1.0, 1.35, mono == GIANT);
    // Little of the sky finds its way into a crown, under it still less.
    // (More of it to whoever looks up from below: leaves let light through.)
    let foot = 1.0 - smoothstep(15.0, 110.0, G.eye.w);
    if (on_card) { ambient *= mix(0.22 + 0.78 * i.part.y, 0.40 + 0.60 * i.part.y, foot) * mix(0.50 + 0.50 * smoothstep(-0.5, 0.7, n.y), 0.72 + 0.28 * smoothstep(-0.5, 0.7, n.y), foot) * 0.92; }
    if (!up_close() && part > 0.5 && part < 1.5) {
        // Leaves with the sun behind them glow, yellower than it came.
        ambient += L.sun / PI * vec3f(1.12, 1.15, 0.34) * (max(-nl, 0.0) * 0.55 + 1.05 * pow(max(dot(-v, G.sun.xyz), 0.0), 4.0)) * shade * i.part.y * mix(0.25, 1.15, thin) * select(1.0, 0.35, tile == 13);
        // (What comes down from leaf to leaf, under a crown the sun is on.)
        if (kind < 8) { ambient += L.sun / PI * vec3f(0.42, 0.52, 0.15) * 0.16 * max(G.sun.y, 0.0) * i.look.w * thin * (0.35 + 0.65 * i.part.y) * foot; }
    }
    // (The trunks stand under all those leaves.)
    if (!up_close() && (part < 0.5 || (part > 1.5 && part < 2.5))) { ambient *= mix(vec3f(1.0), vec3f(0.50, 0.57, 0.42), i.tone.w * smoothstep(400.0, 100.0, dist)); }
    // (And go up into the dark of the crown: cut off against it, they would look broken.)
    if (!up_close() && part < 0.5 && i.uv.x > 50.0) { ambient *= mix(1.0, smoothstep(0.02, 0.62, i.part.y), 0.90 * smoothstep(400.0, 100.0, dist)); }
    ambient *= open;
    lit *= mix(1.0, open, 0.6);
    // (In the woods the sun comes to the trunks through more leaves than the crowns are drawn with.)
    if (!up_close() && part < 0.5) { lit *= mix(1.0, 0.55, i.tone.w); }
    if (on_card && kind < 8) { ambient *= 1.0 + 0.55 * foot * (1.0 - i.part.y); }
    if (up_close()) {
        ambient = around(n, L) * (0.50 + 0.50 * i.part.y) * 1.25;
        if (part > 5.5 && part < 6.5) {
            // Leaves let the sun through, yellower than it came.
            alb *= 1.0 + 0.35 * i.part.y;
            ambient += L.sun / PI * vec3f(0.95, 1.15, 0.35) * max(-nl, 0.0) * shade * 0.55;
        }
        if (part > 1.5 && part < 2.5) {
            // Stones in the water: soaked at the foot, weed on them, a pale line of salt above.
            let z = locate(i.at).z;
            let in_sea = smoothstep(0.02, -0.4, macro_relief(locate(i.at).xy).x);
            let line = z + 0.12 * noised(i.model * 1.3, 1024).x;
            alb = mix(alb, alb * vec3f(1.12, 1.10, 1.04), in_sea * smoothstep(0.9, 0.6, line));
            alb = mix(alb, alb * vec3f(0.40, 0.38, 0.30), in_sea * smoothstep(0.55, 0.30, line));
            alb = mix(alb, vec3f(0.060, 0.072, 0.024), in_sea * smoothstep(0.24, 0.08, line) * 0.75);
        }
    }
    if (cave) {
        let z = locate(i.at).z;
        shade = cloud_shade(locate(i.at).xy) * relief_shade(i.at + n * 0.5, 1.0) * i.part.y;
        ambient = cave_light(i.at, n, z, i.part.y, L);
        // Soaked and green near the water, black where it never dries.
        alb *= mix(vec3f(0.42, 0.46, 0.34), vec3f(0.85), smoothstep(0.2, 2.2, z + 0.5 * noised(i.model * 0.7, 1024).x));
    }
    var col = alb / PI * L.sun * lit * shade + alb * ambient;
    if (rough_ < 1.0) { col += sheen(n, v, rough_, L, shade * open * select(select(1.0, 0.25, part < 0.5), 0.40, on_card || (part > 5.5 && part < 6.5)), open * i.part.y * select(1.0, select(0.45, 0.10, kind >= 8 || tile == 12 || tile > 14), on_card)) * smoothstep(260.0, 120.0, dist) * select(1.0, smoothstep(0.06, 0.03, fp), on_card) * (1.0 - 0.8 * snow); }
    if (mono == GLASS && (part > 6.5 || kind == 5)) { col += glass_shine(n, v, L, 1.0 - snow, shade); }
    let night = night_life(mono);
    if (night > 0.0) { col += alb * u.bio.rgb * night * 0.012; col += plant_glow(mono, kind, part, i.part.y, tint, i.model) * night; }
    if (foggy(mono)) { let at = locate(i.at); col = mix(col, fog_light(L), fog_bank(mono, rel, at.z, lattice(at.xy))); }
    return vec4f(by_hand(col, hand_at(HAND_PLANTS + kind, i32(part + 0.5))), max(dist * 1e-3, 1e-6));
}

// What is under the pointer (touches.rs).
struct PickOut {
    @builtin(position) pos: vec4f,
    @location(0) at: vec3f,
    @location(1) part: vec2f,
    @location(2) uv: vec2f,
    @location(3) @interpolate(flat) look: f32,
    @location(4) @interpolate(flat) home: vec2f,
}
@vertex
fn vs_pick(i: PlantIn) -> PickOut {
    let o = plant_out(i);
    return PickOut(o.pos, o.at, o.part, o.uv, o.look.x, i.at.xz);
}
@fragment
fn fs_pick(i: PickOut) -> @location(0) vec4f {
    let dx = dpdx(i.uv);
    let dy = dpdy(i.uv);
    let kind = i32(floor(i.look / 10.0));
    let away = length(i.at - G.eye.xyz);
    if (i.part.x > 19.5) { return told(kind, hand_row(i.part), away, i.home); }
    if (i.part.x > 9.5) {
        let tile = floor(i.uv.x * 0.5);
        if (textureSampleGrad(looks, soft, vec2f(i.uv.x - 2.0 * tile, i.uv.y), i32(tile), dx, dy).a < leaf_cut(lod_of(dx, dy))) { discard; }
        return told(HAND_PLANTS + kind, 1, away, i.home);
    }
    return told(HAND_PLANTS + kind, i32(i.part.x + 0.5), away, i.home);
}
