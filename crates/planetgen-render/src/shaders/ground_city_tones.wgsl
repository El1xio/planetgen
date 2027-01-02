// The buildings and the ships of the cities (flora_city.rs), out of the textures of city_looks.rs.

fn city_leaf(tint: f32) -> vec3f { return vec3f(0.05, 0.08, 0.03); }

// Of each matter (30 to 40): side of its tile, metres; how much its relief spreads the light once
// too far to be seen; by what steps each building is moved along it
// (the bays of 8 m stay where they are: town/fronts.rs stands between them).
const TILE_SIDE: array<f32, 11> = array<f32, 11>(24.0, 32.0, 32.0, 24.0, 48.0, 24.0, 40.0, 8.0, 16.0, 32.0, 8.0);
const TILE_ROUGH: array<f32, 11> = array<f32, 11>(0.10, 0.09, 0.05, 0.09, 0.07, 0.006, 0.04, 0.05, 0.12, 0.10, 0.02);
const TILE_STEP: array<f32, 11> = array<f32, 11>(8.0, 8.0, 8.0, 8.0, 0.5, 6.0, 0.625, 0.25, 0.25, 0.4, 0.5);
// Most tiles are made of cases that may stand in any order (tools/ville/matieres/dessins.py): metres across
// and up, 0: the tile is one piece.
const CELL: array<vec2f, 11> = array<vec2f, 11>(vec2f(8.0, 24.0), vec2f(8.0), vec2f(8.0, 16.0), vec2f(8.0, 4.0), vec2f(16.0), vec2f(0.0), vec2f(10.0), vec2f(0.0), vec2f(0.0), vec2f(6.4, 32.0), vec2f(0.0));
// The storeys at whose foot the cases of the piers may begin again.
const FEET: array<vec4f, 3> = array<vec4f, 3>(vec4f(0.0, 1.0, 3.0, 4.0), vec4f(0.0, 2.0, 3.0, 5.0), vec4f(0.0, 1.0, 3.0, 5.0));
// How high the deck lies over the feet of the buildings.
const DECK_AT: f32 = 90.0;

// The stone of a world: its own colour, a little greyer where that is loud.
fn city_stone(c: vec3f) -> vec3f {
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let loud = (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(g, 1e-3);
    return mix(c, g * vec3f(1.06, 1.0, 0.90), smoothstep(0.35, 1.3, loud) * 0.75);
}

// What marks the worlds apart, beside their colours: the forges and their smoke, the frost.
fn forge_world() -> f32 { return smoothstep(1.1, 1.9, u.atm2.x * u.atm.w / 0.92); }

fn grain3(p: vec3f) -> vec3f {
    var q = fract(p * vec3f(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

// What a matter sends back of a light all round (split sum, after B. Karis).
fn mirror_of(f0: vec3f, rough: f32, nv: f32) -> vec3f {
    let r = rough * vec4f(-1.0, -0.0275, -0.572, 0.022) + vec4f(1.0, 0.0425, 1.04, -0.04);
    let a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y;
    let ab = vec2f(-1.04, 1.04) * a + r.zw;
    return f0 * ab.x + ab.y;
}

fn glint_of(n: vec3f, v: vec3f, l: vec3f, rough2: f32, f0: vec3f) -> vec3f {
    let h = normalize(v + l);
    let nh = max(dot(n, h), 0.0);
    let nl = max(dot(n, l), 0.0);
    let nv = max(dot(n, v), 1e-3);
    let a2 = rough2 * rough2;
    let d = nh * nh * (a2 - 1.0) + 1.0;
    let see = 0.5 / (nl * sqrt(nv * nv * (1.0 - a2) + a2) + nv * sqrt(nl * nl * (1.0 - a2) + a2) + 1e-4);
    let f = f0 + (1.0 - f0) * pow(1.0 - max(dot(v, h), 0.0), 5.0);
    return f * min(a2 / (PI * d * d) * see, 60.0) * nl;
}

// What stands around as a wall or a floor mirrors it: the sky, the crowd of towers against it, the
// roofs below.
fn city_seen(r: vec3f, L: Light, rough: f32) -> vec3f {
    // (As sky_towards in ground_land.wgsl.)
    var up = (L.sun + L.sky) * mix(mix(vec3f(0.8), sky_tint(), 0.35), sky_tint() * vec3f(0.55, 0.6, 0.7), pow(clamp(r.y, 0.0, 1.0), 0.45)) * 0.16 * u.atm2.y;
    let d = max(dot(r, G.sun.xyz), 0.0);
    let halo = L.sun * vec3f(0.60, 0.46, 0.30) * (0.30 * pow(d, mix(40.0, 5.0, rough)) + 0.05 * d);
    up = mix(up, dot(up, vec3f(0.30, 0.45, 0.25)) * vec3f(0.90, 1.0, 1.13), 0.35);
    // (Towers stand in the lower sky, unevenly.)
    let turn = atan2(r.z, r.x);
    let rim = 0.10 + 0.07 * sin(turn * 9.0) * sin(turn * 23.0 + 1.0) + 0.05 * sin(turn * 57.0);
    let soft_ = 0.03 + 0.5 * rough;
    let mass = 1.0 - smoothstep(rim - soft_, rim + soft_, r.y);
    let stone_ = mix(G.rock.rgb, G.beach.rgb, 0.45) * (L.sun * (0.05 + 0.13 * max(G.sun.y, 0.0)) + L.sky * 0.55);
    // (By night, their windows.)
    let lamps = mix(u.city.rgb, vec3f(1.0, 0.70, 0.42), 0.5) * city_night() * 0.011 * (0.4 + 0.6 * sin(turn * 31.0) * sin(turn * 13.0));
    return mix(up + halo, max(lamps, vec3f(0.0)) + stone_ + 0.25 * halo * smoothstep(-0.3, 0.1, r.y), mass);
}

// A light of its own colour behind each window: most warm, some white, now and then a coloured one.
// (On the worlds of neon, pinks and blues by halves.)
// (The racks are of them whatever the colour of their streets.)
fn neon_world() -> f32 { return select(smoothstep(0.0, 0.10, u.city.b - u.city.g), 1.0, city_style() == 2); }
fn lamp_tone(h0: f32) -> vec3f {
    if (city_style() == 1) { return carried_window(h0); }
    if (city_style() == 2) { return rack_window(h0); }
    if (city_style() == 3) { return yards_window(h0); }
    if (city_style() > 6) { return town_window(h0); }
    let warm = u.city.rgb;
    let h = mix(h0, sqrt(sqrt(h0)), max(0.75 * neon_world(), 0.60 * frost_world()));
    if (h < 0.62) { return mix(warm, vec3f(1.0, 0.80, 0.52), 0.35); }
    if (h < 0.80) { return warm * vec3f(1.0, 0.82, 0.70); }
    if (h < 0.96) { return mix(u.city2.rgb, vec3f(1.0, 0.95, 0.88), 0.45) * 1.15; }
    return u.city2.rgb * 1.2;
}

// How many of a building's windows are lit, and how strongly. A house in three sleeps, one in five
// is awake from top to bottom; all of them more so low down, by the canyons, and hardly on the roofs:
// it is by this that their masses are told apart.
fn lights_of(id: i32, own: vec2f, high: f32) -> vec2f {
    if (city_style() == 1) { return carried_lights(id, own, high); }
    if (city_style() == 2) { return rack_lights(id, own, high); }
    if (city_style() == 3) { return yards_lights(id, own, high); }
    if (city_style() > 6) { return town_lights(id, own, high); }
    let h = fract(own.y * 7.9 + own.x * 3.3);
    let awake = select(select(0.20, 0.62, h > 0.80), 0.012, h < 0.36);
    let low = mix(0.55, 1.9, smoothstep(DECK_AT + 60.0, DECK_AT - 60.0, high)) * mix(1.0, 1.5, smoothstep(250.0, 700.0, high));
    if (id == 6) { return vec2f(mix(0.25, 0.85, step(0.36, h)), 0.20); }
    if (id == 9) { return vec2f(0.70, 0.30); }
    if (id == 4) { return vec2f(min(awake * 0.22, 0.2), 0.09); }
    if (id == 5) { return vec2f(0.9, 0.10); }
    if (id == 8) { return vec2f(0.25 * step(0.36, h), 0.12); }
    return vec2f(min(awake * low, 0.95), 0.16);
}

// Windows by night, `uv` in metres on the wall. Close by, each as its number says; from further than
// a pixel can hold one, single points still, which add up to as much light: no even glow.
fn windows_lit(uv: vec2f, glass: f32, id: f32, place: vec2f, own: vec2f, fu: f32, fv: f32, share: f32, eve: f32) -> vec3f {
    var out = vec3f(0.0);
    let far_ = smoothstep(0.30, 0.95, max(fu, fv * 0.55));
    let storey = floor(uv.y / 4.0);
    // Some floors are dark, some lit from end to end; along the others, runs of rooms (whole ones: 4 m).
    let level = grain3(vec3f(storey, own * 977.0));
    let group = grain3(vec3f(floor(uv.y / 24.0), floor(uv.x / 48.0), own.x * 613.0));
    let run = grain3(vec3f(storey, floor((floor(uv.x / 4.0) * 4.0 + 2.0) / 9.0 + 3.0 * level.z), own.y * 433.0));
    let of_floor = clamp(share * (0.15 + 1.7 * group.x) * select(select(0.35, 2.4, run.x < 0.36), 0.06, level.x < 0.34) + select(0.0, 0.85, level.x > 0.94 && share > 0.03), 0.0, 0.95);
    if (far_ < 1.0) {
        let h = grain3(vec3f(floor(id * 255.0 + 0.5) + 256.0 * level.y, place + own * 131.0));
        // (They come on one after the other as it gets dark.)
        let on = step(h.x, of_floor * eve);
        let bright = 0.35 + 1.9 * h.y * h.y * h.y;
        // Lit from the ceiling; a wall across the room, things standing in it, a blind half down.
        let y = fract(uv.y / 4.0);
        let near_ = smoothstep(0.12, 0.03, max(fu, fv));
        let inside = grain3(vec3f(floor(uv.x * 1.7), floor(uv.y * 0.5), h.y * 91.0));
        let blind = smoothstep(0.02, 0.0, y - (0.62 - 0.5 * h.x / max(of_floor, 0.05) * step(h.y, 0.35)));
        let flat_room = mix(1.0, (0.45 + 0.75 * y) * mix(1.0, 0.45, step(0.62, inside.x) * step(y, 0.30 + 0.3 * inside.y)) * mix(0.55, 1.15, blind), near_);
        let room = mix(vec3f(flat_room), behind.rgb * 1.35, behind.a);
        out += (1.0 - far_) * glass * on * bright * lamp_tone(by_house(h.z, own)) * room;
    }
    if (far_ > 0.0) {
        // (The mean of `bright`.)
        let mean = 0.80 * share * eve * 0.95;
        var dots = vec3f(0.0);
        let size = log2(max(vec2f(fu * 3.4, fv * 3.4), vec2f(1.2, 2.0)));
        let step0 = floor(max(size.x, size.y));
        let on1 = max(size.x, size.y) - step0;
        for (var k = 0; k < 2; k++) {
            let w = select(1.0 - on1, on1, k == 1);
            if (w < 0.02) { continue; }
            let c = exp2(vec2f(step0 + f32(k)));
            let q = uv / c;
            let i = floor(q);
            let h = grain3(vec3f(i, own.y * 571.0 + step0 + f32(k)));
            let g = grain3(vec3f(i.yx, own.x * 389.0 + 17.0));
            let to = (q - i - 0.2 - 0.6 * h.xy) * c / vec2f(max(fu, 0.25), max(fv, 0.4));
            let room = (c.x / max(fu, 0.25)) * (c.y / max(fv, 0.4));
            // (One cell in three has a light: a few of them far brighter than the others.)
            let bright = step(h.z, 0.42) * (0.30 + 5.4 * pow(g.x, 5.0)) / (0.42 * 1.2);
            dots += w * lamp_tone(by_house(g.y, own)) * bright * exp(-dot(to, to) * 1.35) * min(room * 0.43, 34.0);
        }
        out += far_ * glass * mean * (0.80 * dots + 0.20 * lamp_tone(by_house(0.3, own))) * (0.06 + 2.82 * group.x * group.x);
    }
    return out;
}

// The light there: shadows of the city are blue-grey, whatever the air of the world is.
fn city_light() -> Light {
    let l = light_at(vec3f(0.0, 1.0, 0.0));
    // (Gold of an evening: more of it than the clear air of the open country gives.)
    let low = smoothstep(0.42, 0.05, G.sun.y);
    return Light(l.sun * mix(vec3f(1.05, 1.0, 0.93), vec3f(1.38, 0.86, 0.46), low), mix(l.sky, dot(l.sky, vec3f(0.30, 0.45, 0.25)) * mix(vec3f(0.82, 0.99, 1.24), vec3f(0.89, 1.0, 1.15), low), 0.85));
}

// Still water in a basin: next to black, a mirror; lit from the bottom by night.
fn basin(i: PlantOut, v: vec3f, dist: f32, L: Light, night: f32) -> vec3f {
    let p = vec3f(i.uv, i.look.y * 40.0);
    let fp = dist * u.screen.z;
    let t = u.cam.w * 0.35;
    let a = noised(p * vec3f(0.9, 0.9, 1.0) + vec3f(0.3 * t, -0.2 * t, t * 0.4), 1024).yzw * smoothstep(0.8, 0.2, fp);
    let b = noised(p * vec3f(3.1, 3.1, 1.0) - vec3f(0.5 * t, 0.3 * t, -t), 1024).yzw * smoothstep(0.25, 0.06, fp);
    let n = normalize(vec3f(0.0, 1.0, 0.0) + vec3f(a.x + 0.5 * b.x, 0.0, a.y + 0.5 * b.y) * 0.010);
    let nv = clamp(dot(n, v), 0.02, 1.0);
    let f = 0.02 + 0.98 * pow(1.0 - nv, 5.0);
    let nl = max(dot(n, G.sun.xyz), 0.0);
    var shade = 0.0;
    if (nl > 0.0) { shade = i.look.w * tree_shade(i.at + G.sun.xyz * 0.3, vec3f(0.0, 1.0, 0.0)); }
    let open = i.part.y / (1.0 - 0.45 * (1.0 - i.part.y));
    var c = vec3f(0.010, 0.022, 0.024) * (L.sun / PI * nl * shade + around(n, L) * open) * (1.0 - f);
    c += city_seen(reflect(-v, n), L, 0.05) * f * mix(open, 1.0, 0.4);
    c += L.sun * shade * glint_of(n, v, G.sun.xyz, 0.010, vec3f(0.02));
    // (By night a line of small lamps under its rim, hardly more than a breath on the stone.)
    let rim = smoothstep(0.75, 0.35, i.part.y);
    c += mix(u.city.rgb, vec3f(1.0, 0.74, 0.46), 0.6) * night * (0.00008 + 0.0009 * rim) * (1.0 - f);
    return c;
}

// Where a place of a wall is on its tile: the cases of the tile dealt out again over the wall, some of
// them turned round, so that nothing comes back at a fixed distance.
// (The Monoliths, when their plates take the place of the lines of the tiles.)
var<private> replated: bool = false;
struct Moved { uv: vec2f, flip: vec2f, turn: bool, tag: vec2f }
fn moved(id: i32, uv: vec2f, own: vec2f) -> Moved {
    var m = Moved(uv, vec2f(1.0), false, vec2f(0.0));
    let c = CELL[id];
    if (c.x == 0.0) { return m; }
    let row = floor(uv.y / c.y);
    var x = uv.x;
    // (Where nothing has to stand on what is below, the rows are not in line.)
    if (id == 1 || id == 4) { x += floor(grain3(vec3f(row, own * 211.0)).x * 4.0) * 0.25 * c.x; }
    let col = floor(x / c.x);
    let n = round(TILE_SIDE[id] / c);
    // Piers go all the way up; a floor is the same all along.
    let h = grain3(vec3f(col, select(row, 7.0, id == 0), own.x * 313.0 + own.y * 97.0));
    var pick = min(floor(h.xy * n), n - 1.0);
    if (id == 3) { pick.y = min(floor(grain3(vec3f(row, own * 127.0)).x * n.y), n.y - 1.0); }
    if (replated) { pick = plain_case(id, pick); }
    var at = vec2f(x - col * c.x, uv.y - row * c.y);
    if (h.z < 0.5) { at.x = c.x - at.x; m.flip.x = -1.0; }
    if (id == 4) {
        let g = grain3(vec3f(row, col, own.y * 71.0));
        if (g.x < 0.5) { at.y = c.y - at.y; m.flip.y = -1.0; }
        if (g.y < 0.5) { at = at.yx; m.turn = true; }
    }
    if (id == 0) { at.y += 4.0 * FEET[i32(pick.x)][i32(grain3(vec3f(col, row, own.x * 59.0)).y * 3.999)]; }
    m.uv = pick * c + at;
    m.tag = vec2f(col, select(0.0, row, id == 1 || id == 2 || id == 6));
    return m;
}

struct Made { stone: vec3f, dark: vec3f, bronze: vec3f, alb: vec3f, glazed: f32 }
// `quarter`: -0.5 to 0.5, what the houses of a district have in common.
fn made_of(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    // (With its tone comes how the place it stands in is tinted: `tinted` in ground_city_sow.wgsl.)
    var m = made_plain(id, fract(tone), own, quarter);
    let tint = cold(city_style(), exp2(floor(tone) / 21.0 - 1.5));
    m.alb *= tint;
    m.stone *= tint;
    return m;
}
fn made_plain(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    if (city_style() == 1) { return carried_made(id, tone, own, quarter); }
    if (city_style() == 2) { return rack_made(id, tone, own, quarter); }
    if (city_style() == 3) { return yards_made(id, tone, own, quarter); }
    if (of_glass()) { return panes_made(id, tone, own, quarter); }
    if (to_come()) { return shells_made(id, tone, own, quarter); }
    if (of_steel()) { return steel_made(id, own, tone); }
    let c = city_stone(tone);
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    // Houses are not of one stone: pale ones, warm ones, plates of grey steel, a few nearly black. Each
    // district has more of one kind.
    let h = (fract(own.x * 7.7 + own.y * 3.1) + 0.75 * quarter) * select(1.0, 0.55, of_port);
    var stone = c * vec3f(1.10, 1.11, 1.12);
    if (h > 0.46) { stone = c * vec3f(1.04, 0.92, 0.74); }
    if (h > 0.58) { stone = mix(c, vec3f(g), 0.75) * vec3f(0.60, 0.67, 0.76); }
    if (h > 0.86) { stone = mix(c, vec3f(g), 0.80) * vec3f(0.27, 0.29, 0.325); }
    if (h < 0.02) { stone = c * vec3f(1.34, 1.34, 1.33); }
    stone *= 0.84 + 0.34 * fract(own.x * 3.31);
    let dark = mix(G.beach.rgb, vec3f(dot(G.beach.rgb, vec3f(0.33))), 0.45);
    // Old bronze: brown under a dark skin.
    let bronze = mix(vec3f(0.250, 0.200, 0.132), dark, 0.10) * (0.75 + 0.4 * fract(own.y * 5.3));
    let plate = mix(vec3f(g), c, 0.35) * vec3f(0.62, 0.68, 0.76);
    // A third of the great vaults are glass between their ribs.
    let glazed = select(0.0, 1.0, id == 6 && fract(own.y * 6.7 + own.x) < mix(0.36, 0.70, max(frost_world(), G.lot_a.w)));
    var alb = stone;
    switch (id) {
        case 0: { alb = stone * 1.05; }
        case 1: { alb = mix(stone, plate, 0.30 + 0.45 * fract(own.y * 3.1)); }
        case 2: { alb = stone * vec3f(1.10, 1.09, 1.07); }
        case 3: { alb = mix(stone, plate, 0.15 + 0.35 * fract(own.y * 9.1)); }
        // (Roofs have a tone of their own: slabs, plate, now and then tar.)
        case 4: { alb = mix(mix(stone, c * 0.92, 0.35), plate * 0.86, step(0.45, fract(own.y * 12.7 + own.x)) * 0.80) * select(1.0, 0.50, fract(own.x * 21.3) > 0.90); }
        case 5: { alb = mix(stone, vec3f(0.30, 0.265, 0.22), 0.45) * 0.52; }
        case 6: { alb = mix(plate * 1.12, vec3f(0.050, 0.074, 0.098), glazed); }
        case 7: { alb = bronze; }
        case 8: { alb = mix(dark, plate, 0.45); }
        case 9: { alb = mix(dark, plate, 0.30) * 0.75; }
        default: {}
    }
    return Made(stone, dark, bronze, alb, glazed);
}

// How much of the sky comes down a canyon, `down` metres under its edge: enough for one to two hundred
// metres to make out what hangs on the walls, then it dies away.
fn sky_down(down: f32, reach2: f32) -> f32 {
    return max(1.0 / (1.0 + down * down / reach2), smoothstep(330.0, 130.0, down) / (1.0 + down * down / 36000.0));
}

// The light inside a cleft, told by how little of the sky its bronze sees: brightest where its lamps
// stand, in stretches of storeys, deeper gold further in. By day a last warmth of it.
fn cleft_light(sky_part: f32, N: vec3f, high: f32, own: vec2f, along: f32) -> vec3f {
    let inside = smoothstep(0.40, 0.14, sky_part) * (1.0 - smoothstep(0.5, 0.8, abs(N.y)));
    if (inside <= 0.0) { return vec3f(0.0); }
    let h = grain3(vec3f(floor(high / 24.0), own * 71.0));
    let lamps = pow(0.5 + 0.5 * cos(high * 0.5236 + 6.0 * h.y), 3.0);
    let glow = (0.30 + 0.85 * h.x * h.x + 0.20 * sin(along * 0.35 + 6.0 * own.x)) * (0.45 + 1.0 * lamps);
    // (One house in seven keeps it out.)
    let lit = step(0.14, fract(own.x * 17.3));
    let warm = mix(mix(u.city.rgb, vec3f(1.0, 0.62, 0.26), 0.55), u.city2.rgb, step(0.86, fract(own.y * 31.7)) * 0.7 + 0.3 * neon_world() + 0.25 * frost_world());
    return warm * inside * inside * glow * lit * 0.40;
}

// What grows in the gardens (kind 55, its shells): lawns and beds underfoot, leaves on all that stands.
// `p`: metres; `fp`: metres a pixel; `up`: how much it faces the sky. A colour, and how it leans.
struct Grown { alb: vec3f, lean: vec3f }
fn grown_of(p: vec3f, own: vec2f, up: f32, fp: f32) -> Grown {
    let q = p + vec3f(own.x, 0.0, own.y) * 911.0;
    let wide = noised(q * 0.021, 1024).x + 0.5 * noised(q * 0.083, 1024).x * smoothstep(16.0, 5.0, fp);
    let clump = noised(q * 0.55, 1024) * smoothstep(2.2, 0.6, fp);
    let leaf = noised(q * 2.7, 4096) * smoothstep(0.45, 0.12, fp);
    let blade = noised(q * 11.0, 4096) * smoothstep(0.11, 0.03, fp);
    let flat_ = smoothstep(0.80, 0.97, up);
    // (Meadow, mown grass, then trees of several greens.)
    var lawn = mix(vec3f(0.072, 0.108, 0.030), vec3f(0.108, 0.122, 0.044), clamp(0.5 + 1.3 * wide, 0.0, 1.0));
    lawn *= 0.9 + 0.35 * fract(own.y * 9.7);
    let tree = mix(vec3f(0.034, 0.058, 0.018), vec3f(0.066, 0.086, 0.026), clamp(0.5 + 1.6 * wide + 0.3 * up, 0.0, 1.0));
    var c = mix(tree, lawn, flat_);
    c *= max(1.0 + mix(1.5, 0.5, flat_) * clump.x + mix(1.6, 0.9, flat_) * leaf.x + 1.2 * blade.x, 0.15);
    return Grown(c, clump.yzw * mix(0.55, 0.10, flat_) + leaf.yzw * mix(0.45, 0.16, flat_) + blade.yzw * 0.12);
}

// The same on a wall or a roof, for a matter of albedo 1. `seen`: how open the place is.
// (No projectors on the buildings: rows of cones and pools were ugly by night.)
fn town_lit(up_: f32, seen: f32) -> vec3f { return town_fill(max(up_, 0.0)) * seen; }

// The whole blocks of the town on a floor (`is_isle` of flora_city.rs): what their own lamps give a corner goes with its matter
// (`found`), 0.45 more at most. Those of passages and of the lower streets burn by day as well.
var<private> isle_lit: f32 = 0.0;
// How far from the open sky: under it the day drowns them. (And they are at the height of a shop, some metres over the street:
// without this each light climbs its wall to the next corner of the mesh.)
var<private> isle_shut: f32 = 0.0;
fn isle_lamps() -> vec3f { return vec3f(1.0, 0.87, 0.70) * isle_lit * isle_lit * (0.55 * u.sun.w * isle_shut + 0.07 * city_night()); }

// What shines near by: street lamps, shop windows, signs, neons, each a source of its own (town/glows.rs). Nothing else
// lights a town by night but them, its sky, and what its own windows and baked lamps show.
struct Glow { at: vec4f, way: vec4f, hue: vec4f }
struct Glows { from_: vec2f, count: u32, none: u32, cells: array<vec4u, 6912>, all: array<Glow, 3072>, far_from: vec4f, far: array<vec4u, 9216> }
@group(1) @binding(15) var<storage, read> glows: Glows;
// (How much each of them counts, `far` from the eye: further off what they give is told by its mean, `street_lit`.)
fn one_by_one(far: f32) -> f32 { return 1.0 - smoothstep(210.0, 310.0, far); }
// What they throw on a surface of albedo 1; and in `lamp_shine` what it mirrors of them, as rough as `rough2` (0: not asked).
var<private> lamp_shine: vec3f = vec3f(0.0);
fn lamps_on(at: vec3f, n: vec3f, v: vec3f, rough2: f32) -> vec3f {
    lamp_shine = vec3f(0.0);
    let k = city_night() * one_by_one(distance(at, G.eye.xyz));
    if (k <= 0.0 || glows.count == 0u) { return vec3f(0.0); }
    let l = locate(at);
    let c = vec2i(floor((l.xy - glows.from_) / 16.0));
    if (any(c < vec2i(0)) || any(c > vec2i(47))) { return vec3f(0.0); }
    let here = vec3f(l.x, l.z - macro_height(l.xy), l.y);
    var sum = vec3f(0.0);
    for (var j = 0; j < 12; j++) {
        let id = glows.cells[(c.y * 48 + c.x) * 3 + j / 4][j % 4];
        if (id == 0u) { break; }
        let g = glows.all[id - 1u];
        let to = g.at.xyz - here;
        let d2 = dot(to, to);
        let left = 1.0 - d2 / (g.at.w * g.at.w);
        if (left <= 0.0) { continue; }
        let w = to / sqrt(max(d2, 1e-4));
        // (A sheet of some metres: near it, its light grows no further.)
        // (A street lamp, w of its way: made to throw its light wide.)
        let ahead = max(-dot(w, g.way.xyz), 0.0);
        let e = g.hue.rgb * mix(ahead, smoothstep(0.0, 0.45, ahead), g.way.w) * left * left / (d2 + 1.5);
        sum += e * max(dot(n, w), 0.0);
        if (rough2 > 0.0) { lamp_shine += e * PI * glint_of(n, v, w, rough2, vec3f(0.045)); }
    }
    lamp_shine *= k;
    return sum * k;
}

// What the same sources give the streets where they are too far to be told one by one: their sum, in squares of 32 m, gone
// some storeys up.
fn street_lit(at: vec3f, high: f32, far: f32) -> vec3f {
    let k = city_night() * (1.0 - one_by_one(far)) * exp(-abs(high - 90.0) / 9.0);
    if (k < 1e-4) { return vec3f(0.0); }
    let p = (locate(at).xy - glows.far_from.xy) / 32.0 - 0.5;
    let c = vec2i(floor(p));
    let edge = min(min(p.x, p.y), 190.0 - max(p.x, p.y));
    if (edge <= 0.0) { return vec3f(0.0); }
    let f = fract(p);
    var sum = vec2f(0.0);
    for (var j = 0; j < 4; j++) {
        let o = vec2i(j & 1, j >> 1u);
        let id = (c.y + o.y) * 192 + c.x + o.x;
        let w = mix(1.0 - f, f, vec2f(o));
        sum += unpack2x16unorm(glows.far[id / 4][id % 4]) * w.x * w.y;
    }
    return (vec3f(1.0, 0.78, 0.54) * sum.x + u.city2.rgb * sum.y) * 4.0 * k * smoothstep(0.0, 12.0, edge);
}
// How much of them comes where little of the sky does: they stand in the open.
fn lamps_in(seen: f32) -> f32 { return mix(0.15, 1.0, smoothstep(0.0, 0.5, seen)); }
// Under closed roofs hardly any of the sky; the older towns keep a little of it for the light their walls throw about.
fn least_sky() -> f32 { return select(0.12, 0.02, floored()); }

// The pavement of the town on a floor: cleared of snow and frost, or it is white on a cold world, whatever its tone.
// (The whole part of the tone is the tint: roofs are told from it by the rest alone.)
fn cleared(tone: f32) -> bool { return floored() && fract(tone) > 0.9; }

// A building kilometres off, a wall a few pixels wide, and there are tens of thousands of them: the
// mean of all that `house` shows, one look at the texture, one at the widest map of the shadows.
// What is set by hand (touches.wgsl): all its light, or that of the town alone.
fn hand_of(i: PlantOut) -> vec4f { return hand_at(i32(floor(i.look.x / 10.0)), hand_row(i.part)); }
fn touched(c: vec4f, i: PlantOut) -> vec4f { return vec4f(by_hand(c.rgb, hand_of(i)), c.a); }
fn lit_by_hand(unlit: vec3f, lit: vec3f, i: PlantOut) -> vec3f {
    let gain = hand_of(i).y;
    if (gain == 1.0) { return lit; }
    return unlit + (lit - unlit) * gain;
}

fn house_afar(i: PlantOut, uv_x: vec2f, uv_y: vec2f, rel: vec3f, dist: f32, id0: i32, own: vec2f, deep: f32, small: bool, grown: bool) -> vec4f {
    let N = normalize(i.normal);
    let L = city_light();
    let high = select(i.model.y, 200.0, small);
    let flat_ = N.y > 0.75;
    let id = select(id0, 9, high < 0.0 && id0 < 10);
    let size = TILE_SIDE[id];
    let fu = length(vec2f(uv_x.x, uv_y.x));
    let fv = length(vec2f(uv_x.y, uv_y.y));
    let uv = i.uv + floor(own * 97.0) * 4.0;
    let a = textureSampleLevel(walls, soft, uv / size, id, log2(max(0.5 * (fu + fv), 0.05) * 1024.0 / size));
    let quarter = mottled(lattice(locate(i.at).xy));
    let made = made_of(id, i.tone.rgb, own, quarter);
    var alb = made.alb * (0.36 + 1.28 * a.r);
    let sky_part = max(i.part.y / (1.0 - 0.45 * (1.0 - i.part.y)), least_sky());
    let dirt = clamp(0.52 * (1.0 - i.part.y) + smoothstep(85.0, 10.0, high) * select(0.55, 0.25, flat_), 0.0, 0.85) * select(1.0, 0.55, city_style() > 7);
    alb = mix(alb, alb * vec3f(0.42, 0.38, 0.35), dirt) * mix(vec3f(1.0), vec3f(1.14, 1.11, 1.05), smoothstep(180.0, 900.0, high));
    alb *= 1.0 + select(0.40, 0.12, of_steel()) * quarter;
    // (Not the pavement of the town on a floor: `steel_paving` keeps its tone by night.)
    if (of_port && flat_ && !(floored() && i.tone.y > 0.9)) { alb *= mix(1.0, 0.40, clamp(city_night() / max(u.city.w * u.sun.w, 1e-4), 0.0, 1.0)); }
    if (to_come() && flat_ && id != 9 && !of_port) { alb = planted(alb, own); }
    else if (G.lot_a.w > 0.02 && flat_ && (id == 4 || id == 5)) { alb = mix(alb, vec3f(0.068, 0.085, 0.035), G.lot_a.w * select(0.61, 0.29, id == 5)); }
    alb = mix(alb, vec3f(0.014, 0.018, 0.022), a.a);
    if (grown && high > 0.0) { alb = grown_of(i.model, own, N.y, max(fu, fv)).alb; }
    if (flat_ && !cleared(i.tone.y)) {
        let at = locate(i.at);
        let d = dir_at(at.xy);
        var cover = old_frost(d, lattice(at.xy));
        if (may_snow(d)) { cover = max(cover, seasonal_cover(d, at.z / G.up.w - datum()).x); }
        alb = mix(alb, vec3f(0.80, 0.84, 0.89), 0.8 * cover);
    }
    let down = max(82.0 - high, 0.0);
    // (The light baked into a whole block knows its own streets.)
    let isle = i.look.x >= 1350.0;
    let shaft = select(select(sky_down(down, 5700.0), 1.0 / (1.0 + down * 0.010), flat_), 1.0, isle);
    let open = sky_part * a.g * shaft;
    let nl = dot(N, G.sun.xyz);
    var col = alb * greyed(around(N, L)) * open * 1.12 + alb * isle_lamps();
    let lit = i.look.w * smoothstep(-100.0, 20.0, high);
    if (nl > 0.0 && lit > 0.0 && L.sun.r > 1e-5) {
        let s = lit * shade_in(3, i.at + N * 0.4, N).x;
        col += alb / PI * L.sun * nl * s * (0.65 + 0.35 * a.g);
        // (Glass and bronze still flash with a low sun behind one's back.)
        let hv = normalize(G.sun.xyz - rel / dist);
        col += L.sun * s * nl * 0.05 * pow(max(dot(N, hv), 0.0), 24.0) * (0.3 + 3.0 * a.a);
    }
    if (of_steel() && id < 9) { col += greyed(city_seen(reflect(rel / dist, N), L, 0.45)) * vec3f(0.060, 0.068, 0.078) * open * select(1.0, 0.45, floored() && flat_ && i.tone.y > 0.9); }
    if (of_glass() && a.a > 0.02) {
        let nv = clamp(-dot(N, rel) / dist, 0.02, 1.0);
        let coat = pane_coat(own);
        col += city_seen(reflect(rel / dist, N), L, 0.15) * (coat + (1.0 - coat) * pow(1.0 - nv, 5.0)) * a.a * open;
    }
    let unlit = col;
    let night = city_night();
    let power = u.city.w * u.sun.w;
    if (deep > 70.0 && !small) { 
        // (Some levels lit, most of them dark, as long as they can be told apart.)
        let h = grain3(vec3f(floor(high / 36.0), own * 411.0)).x;
        let level = mix(1.0, 0.15 + 3.4 * h * h * h, smoothstep(26.0, 9.0, fv));
        col += alb * ember_at(deep) * lower_lights() * unseen_lamps() * 0.035 * level * smoothstep(70.0, 190.0, deep) * mix(1.0, 0.45, smoothstep(150.0, 2200.0, deep));
        col += alb * well_hue(deep) * lower_lights() * wall_welling(deep);
    }
    if (night > 0.0 && id == 7 && !small && high > 0.0 && city_style() == 0) { col += cleft_light(i.part.y * 0.8, N, high, own, 0.0) * (alb * 1.3 + 0.022) * night * 1.4; }
    if (night > 0.0 && high > 0.0 && !small && !((of_port || floored() && i.tone.y > 0.9) && flat_)) { col += alb * town_lit(N.y, i.part.y * a.g) * night; }
    else if (night > 0.0 && high > 0.0 && !small) {
        // (Floors and quays: all that `house` lights them with, or they go black where this takes over.)
        col += alb * town_fill(N.y) * a.g * night;
    }
    if (night > 0.0 && high > 0.0) {
        col += alb * lamps_on(i.at, N, vec3f(0.0), 0.0) * a.g * lamps_in(i.part.y);
        if (!small) { col += alb * street_lit(i.at, high, dist) * a.g * lamps_in(i.part.y); }
    }
    if (night > 0.0 && a.a > 0.004 && high > 0.0) {
        let lights = lights_of(id, own, high);
        let share = lights.x;
        let strong = lights.y * select(1.0, 0.55, city_style() == 2);
        // (Far enough for windows_lit to show its points of light.)
        col += windows_lit(uv, a.a, 0.5, floor(own * 64.0), own, max(fu, 1.0), max(fv, 1.8), clamp(share, 0.0, 0.95), clamp(night / max(power, 1e-4), 0.0, 1.0)) * strong * power;
    }
    col = lit_by_hand(unlit, col, i);
    if (deep > 0.0 && dist < 7000.0) { col = abyss_air(col, rel, dist, deep, L); } else if (deep > 0.0) {
        // (Further off the mist at its simplest, of the same mean.)
        let tau = mist_to(deep) * min(dist / max(deep + G.eye.w, 1.0), 6.0);
        col = mix(L.sky * 0.050 * exp(-deep / 460.0) + lower_lights() * (ember_at(deep) * 0.0006 * unseen_lamps() + well_hue(deep) * afar_welling(deep)), col, exp(-tau));
    }
    return vec4f(max(col, vec3f(0.0)), max(dist * 1e-3, 1e-6));
}

// Handrails and ladders, or (`painted`) doors, lockers and machines: quiet greys, near the tone of the town.
fn metalwork_of(painted: bool, made: Made) -> vec3f {
    let s = city_style();
    var c = vec3f(0.150, 0.153, 0.155);
    if (s == 0) { c = vec3f(0.128, 0.112, 0.094); }
    if (s == 2 || s == 3) { c = vec3f(0.080, 0.079, 0.078); }
    if (s == 7) { c = vec3f(0.200, 0.208, 0.215); }
    if (s == 8) { c = vec3f(0.205, 0.207, 0.206); }
    if (s == 9 || s == 10) { c = vec3f(0.110, 0.116, 0.124); }
    return select(c, mix(c * 1.35, made.stone, 0.40), painted);
}

// How long a speeder is drawn, metres, as `fly` in ground_city_sow.wgsl has it.
fn speeder_long(own: f32, dist: f32) -> f32 { return max(5.5 + 3.5 * fract(own * 37.0), min(0.0011 * dist, 14.0)); }

// The lights of a patrol car, blue on one side and red on the other, or of an ambulance, blue: two quick flashes a side,
// each side in its turn. Never quite out.
fn speeder_flash(own: vec2f, side: f32) -> vec3f {
    let left = side < 0.0;
    let t = fract(u.cam.w * 1.3 + own.y * 17.0 + select(0.0, 0.5, left));
    let lit_ = 0.05 + 0.95 * (smoothstep(0.0, 0.03, t) * smoothstep(0.16, 0.11, t) + smoothstep(0.22, 0.25, t) * smoothstep(0.38, 0.33, t));
    return select(vec3f(0.03, 0.16, 1.0), vec3f(1.0, 0.03, 0.02), left && speeder_model(own.x) == 6) * lit_;
}

fn house(i_: PlantOut, uv_x: vec2f, uv_y: vec2f, at_x: vec3f, at_y: vec3f) -> vec4f {
    var i = i_;
    mist_at = turned / 6.2831853;
    let rel = i.at - G.eye.xyz;
    let dist = length(rel);
    let v = -rel / dist;
    let N = normalize(i.normal);
    let L = city_light();
    let night = city_night();
    let eve = clamp(night / max(u.city.w * u.sun.w, 1e-4), 0.0, 1.0);
    let kind = i32(floor(i.look.x / 10.0));
    let ship = kind == 14 || kind == 15;
    // (And the slab of the quarters of affairs, one floor from end to end: no tile of another steel than the next, no plant on it.)
    of_port = kind == 88 || kind == 56 || (kind > 114 && kind < 122) || (kind > 131 && kind < 135);
    // (Below nought: it flies by itself, and the picture must not look for it where it was; a hundred further
    // off, it is but a spark, thinner than a pixel: settle_city in finish.rs.)
    let spark = dist * u.screen.z > select(1.1, 5.5, kind == 15);
    let far = vec4f(0.0, 0.0, 0.0, select(max(dist * 1e-3, 1e-6), min(-dist * 1e-3, -1e-6) - select(0.0, 100.0, spark), ship));
    var own = vec2f(i.look.y, fract(i.tone.w));
    // (Towns of glass and of steel have houses of many shades; their ports are white and silver, or of cold grey.)
    if (of_port && of_glass()) { own = vec2f(0.009, 0.5); }
    if (of_port && of_steel()) { own = vec2f(0.24, 0.9); }
    var id = i32(i.part.x + 0.5) - 30;
    // What the program lays on the buildings (town/dress.rs): copings of the matter of their wall, four tenths under
    // its number; metalwork as much over it. Plain pieces all, without windows nor relief.
    let isle = kind > 134 && kind < 147;
    // (Where none of its lamps reaches it is dark.)
    isle_lit = select(0.0, clamp((i.part.x - f32(id + 30)) / 0.45, 0.0, 1.0), isle && id < 12);
    // (On a wall only what the pavement sends back: no pane lights the wall it is in.)
    isle_lit *= exp(-0.5 * max(i.model.y - 94.0, 0.0) / 1.5) * mix(0.65, 1.0, smoothstep(0.3, 0.7, abs(N.y)));
    // (The gold of an altar has its own lamp just over it.)
    if (isle && id == 32) { isle_lit = 1.0; }
    isle_shut = 1.0 - 0.85 * smoothstep(0.04, 0.35, i.part.y);
    if (isle && id == 5 && N.y > 0.75) {
        // (Its ground is the pavement of the town, without a seam: the light of its own lamps ends before its edge.)
        own = vec2f(0.24, 0.9);
        // (PAVEMENT in town/plan/floored.rs; the whole part is the tint: `made_of` reads the rest alone.)
        i.tone.y = floor(i.tone.y) + 0.97;
        isle_lit *= max(smoothstep(120.0, 112.0, max(abs(i.model.x), abs(i.model.z))), smoothstep(84.0, 80.0, i.model.y));
    }
    let set_ = select(i.part.x - round(i.part.x), 0.0, isle);
    let laid = abs(set_) > 0.33;
    // (And real panes, in the windows of town/fronts.rs.)
    let pane = set_ > 0.33 && id == 6;
    let metalwork = set_ > 0.33 && !pane;
    let painted = id == 8;
    if (metalwork) { id = 8; }
    if (pane) { id = 3; }
    // (Metres under the deck. The small things carry theirs, tens of metres, with their number.)
    let small = kind >= 14 && kind <= 19 || kind == 22 || kind == 23 || kind > 88 && kind < 95 || kind > 118 && kind < 135 || kind > 146;
    let deep = select(DECK_AT - i.model.y, floor(i.tone.w) * 10.0 + select(-1.0, 90.0, i.tone.w >= 1.0) - i.model.y, small);
    // How wide the gap is it stands on: streets, or the great wells.
    let gap = select(select(24.0, floor(i.tone.w) * 10.0, i.tone.w >= 1.0), 60.0, small);
    let power = u.city.w * u.sun.w;
    if (id == 13 && (city_style() == 2 || ship)) { return vec4f(abyss_air(monolith(i, N, v, vec2f(length(vec2f(uv_x.x, uv_y.x)), length(vec2f(uv_x.y, uv_y.y))), own, L, night, ship), rel, dist, deep, L), far.w); }
    if (id == 13 && of_glass()) { return vec4f(abyss_air(glass_wall(i, N, v, uv_x, uv_y, axes_of(N, uv_x, uv_y, at_x, at_y), dist, own, L, night), rel, dist, deep, L), far.w); }
    if (id == 13) { return vec4f(abyss_air(basin(i, v, dist, L, night), rel, dist, deep, L), far.w); }
    shop_own = i.look.y;
    if (id > 13) { return vec4f(abyss_air(ware(i, N, v, uv_x, uv_y, L, own, night), rel, dist, deep, L), far.w); }
    if (id == 11 || id == 12) {
        var c = vec3f(0.0);
let stall = id == 12 && !ship && shop_pane(i.part.y);
        let what = i32(i.part.y * 85.0 + 0.5);
        if (stall || (floored() && (what == 11 || what == 12))) {
            // (Told by the wall itself: its uv carry too large a number for their differences to be true.)
            let up = normalize(vec3f(0.0, 1.0, 0.0) - N * N.y + vec3f(0.0, 0.0, 1e-5));
            shop_way = way_to(Axes(cross(up, N), up), N, v, 6.0);
            shop_fine = sqrt(max(length(cross(at_x, at_y)), 1e-10));
        }
        if (city_style() == 3 && !ship) { c = yards_lamp(id == 12, N.y, own, i.model, night); }
        else if (city_style() == 1 && id == 11 && !ship) { c = carried_lamp(own, night); }
        else if (city_style() == 2 && !ship) { c = rack_lamp(id == 12, i, N, v, L, own, max(abs(uv_x), abs(uv_y)), kind, night); }
        else if (city_style() > 6 && id == 12 && !ship) { c = town_shine(i, N, v, own, max(abs(uv_x), abs(uv_y)), dist, L, kind, night); }
        else if (city_style() > 6 && id == 11 && !ship) { c = town_lamp(own, night); }
        else if (id == 12 && kind == 14 && speeder_model(own.x) > 5 && i.model.y > speeder_long(own.y, dist) * 0.21) {
            // (The bar on its roof, day and night.)
            c = speeder_flash(own, i.model.z) * (0.5 * u.sun.w + 0.5 * night);
        }
        else if (id == 12) { c = vec3f(0.45, 0.72, 1.0) * (0.10 * u.sun.w + 0.25 * night); }
        else if (ship) {
            // Lights ahead white, behind red.
            c = select(vec3f(1.0, 0.05, 0.02) * 0.16, vec3f(1.0, 0.93, 0.80) * 0.30, i.model.x > 0.0) * (0.10 * u.sun.w + 0.9 * night);
        } else if (kind >= 16 && kind <= 19 || kind > 88 && kind < 95) {
            c = mix(u.city.rgb, vec3f(1.0, 0.86, 0.66), 0.6) * (0.030 * u.sun.w + 0.34 * night);
        } else {
            let red = own.x < 0.6 && i.model.y > DECK_AT + 60.0;
            let slow = 0.65 + 0.35 * sin(u.cam.w * 2.2 + own.x * 40.0);
            c = select(mix(vec3f(1.0, 0.90, 0.75), u.city.rgb, 0.5) * 0.22, vec3f(1.0, 0.06, 0.03) * 0.45 * slow, red) * (0.10 * u.sun.w + night);
        }
        // Lit panes in a wall are windows: a room behind each, not a sheet of light.
        let fp_ = max(length(vec2f(uv_x.x, uv_y.x)), length(vec2f(uv_x.y, uv_y.y)));
        let sheet_ = id == 12 && of_steel() && i32(i.part.y * 85.0 + 0.5) / 17 == 3;
        if (!ship && !small && !of_port && (id == 11 || sheet_) && abs(N.y) < 0.4 && fp_ < 0.34) {
            look_inside(i.uv + floor(own.x * 97.0) * vec2f(0.0, 4.0), way_to(axes_of(N, uv_x, uv_y, at_x, at_y), N, v, 6.0), own, fp_);
            c *= mix(vec3f(1.0), behind.rgb * 1.5 + 0.06, behind.a);
        }
        // (The pane itself: the street in it, more at a slant.)
        if (stall) { c += city_seen(reflect(-v, N), L, 0.08) * (0.05 + 0.95 * pow(1.0 - clamp(dot(N, v), 0.02, 1.0), 5.0)) * 0.7; }
        // (It is never day down there.)
        c *= mix(1.0, 3.0, smoothstep(60.0, 260.0, deep) * (1.0 - eve));
        return vec4f(abyss_air(c, rel, dist, deep, L), far.w);
    }

    // (In the gardens the shells are what grows.)
    let grown = (kind == 55 || kind == 63) && id == 6 && !floored();
    if (grown) { id = 4; }
    if (max(length(uv_x), length(uv_y)) > 5.0 && !ship) { return house_afar(i, uv_x, uv_y, rel, dist, id, own, deep, small, grown); }

    // ------------------------------------------------ its place on the tile
    // (Light thrown from wall to wall softens what was baked.)
    let sky_part = max(i.part.y / (1.0 - 0.45 * (1.0 - i.part.y)), least_sky());
    let flat_ = N.y > 0.75;
    // (Things that stand on the deck, and ships, have nothing to do with the canyons.)
    let high = select(i.model.y, 200.0, kind >= 14 && kind <= 19 || kind > 88 && kind < 95);
    var uv = i.uv;
    var place = floor(own * 64.0);
    let fv0 = length(vec2f(uv_x.y, uv_y.y));
    // Under the feet of the buildings, level upon level: each some storeys high, of a matter of its own,
    // on a ledge.
    let below = !small && i.model.y < 0.0 && id < 10;
    var level = vec4f(0.5);
    var e = 0.0;
    var tall_ = 36.0;
    var ledge = 0.0;
    var under_ledge = 0.0;
    if (below) {
        let two = floor(i.model.y / 72.0);
        let t = grain3(vec3f(two, own * 411.0));
        let cut_ = 24.0 + 4.0 * floor(t.x * 7.0);
        let y = i.model.y - two * 72.0;
        let first = y < cut_;
        tall_ = select(72.0 - cut_, cut_, first);
        e = select(y - cut_, y, first);
        let n = two * 2.0 + select(1.0, 0.0, first);
        level = vec4f(grain3(vec3f(n, own * 173.0)), fract(t.y * 7.0 + select(0.5, 0.0, first)));
        let seen_ = smoothstep(9.0, 2.5, fv0);
        ledge = smoothstep(1.7, 1.4, e) * step(0.22, level.w) * seen_;
        under_ledge = smoothstep(tall_ - mix(5.0, 14.0, level.y), tall_, e) * seen_;
        id = 9;
        if (fv0 < 12.0) {
            if (level.x > 0.42) { id = 1; }
            if (level.x > 0.58) { id = 3; }
            if (level.x > 0.72) { id = 8; }
            if (level.x > 0.90) { id = 0; }
        }
        place += n * 5.0 + 17.0;
        uv += vec2f(floor(level.y * 61.0) * 0.5, floor(level.z * 8.0) * 4.0);
    }
    if (!below) { uv += vec2f(floor(own.x * 97.0) * TILE_STEP[id], floor(own.y * 53.0) * select(4.0, TILE_STEP[id], id == 4 || id == 5)); }
    let size = TILE_SIDE[id];
    // (The pavement of the town on a floor is drawn by itself: `steel_paving`.)
    let paved = floored() && flat_ && i.tone.y > 0.9 && !ship;
    // (The houses of the town on a floor, its Monoliths: `MATTER` in ground_city_relief.wgsl.)
    let monolithic = floored() && !paved && !ship && !small && !of_port && !laid && !flat_ && id < 9 && id != 5;
    replated = monolithic && LINES.x == 2.0;
    let on_tile = moved(id, uv, own);
    place += on_tile.tag * vec2f(3.0, 7.0);
    let tile_x = select(uv_x, uv_x.yx, on_tile.turn) * select(on_tile.flip, on_tile.flip.yx, on_tile.turn);
    let tile_y = select(uv_y, uv_y.yx, on_tile.turn) * select(on_tile.flip, on_tile.flip.yx, on_tile.turn);
    // Within a few steps the tiles have no more to show: edges a little worn rather than blurred, and
    // the grain of the matter itself.
    let step_ = max(length(uv_x), length(uv_y));
    let near_ = smoothstep(0.045, 0.012, step_);
    var at_uv = on_tile.uv;
    var close = vec4f(0.0);
    if (near_ > 0.0) {
        // Two looks at it, at two scales and turned another way, each taking over where the other fades:
        // it never repeats.
        let q = i.uv + own * 13.0;
        let p1 = q * 0.5;
        let p2 = vec2f(0.8 * q.x - 0.6 * q.y, 0.6 * q.x + 0.8 * q.y) * 0.37;
        let turn_ = mat2x2f(0.8, 0.6, -0.6, 0.8);
        let which_ = smoothstep(-0.12, 0.12, noised(vec3f(q * 0.9, own.x * 19.0), 4096).x);
        let metal_ = select(select(0, 1, id == 1 || id == 3 || id == 4 || id == 8 || id == 9), 2, id == 6 || id == 7 || id == 10);
        var g1 = textureSampleGrad(grain, soft, p1, metal_, uv_x * 0.5, uv_y * 0.5) - 0.5;
        var g2 = textureSampleGrad(grain, soft, p2, metal_, turn_ * uv_x * 0.37, turn_ * uv_y * 0.37) - 0.5;
        g2 = vec4f(g2.xy * turn_, g2.zw);
        // (Painted metal is smooth.)
        close = mix(g1, g2, which_) * near_ * select(1.0, 0.18, metalwork);
        let worn = noised(vec3f(uv * 47.0, own.x * 19.0), 4096).yz * 0.0018 + noised(vec3f(uv * 6.0, own.x * 19.0), 4096).yz * 0.0018;
        at_uv += worn * smoothstep(0.016, 0.004, step_) * select(1.0, 0.0, ship);
    }
    // What a pixel covers of the wall, across and up.
    let fu = length(vec2f(uv_x.x, uv_y.x));
    let fv = length(vec2f(uv_x.y, uv_y.y));
    let fp = max(fu, fv);

    // ------------------------------------------------ its depth (ground_city_relief.wgsl)
    let axes = axes_of(N, uv_x, uv_y, at_x, at_y);
    let sharp = sqrt(max(fu * fv, 1e-8));
    let solid = select(0.0, smoothstep(0.42, 0.16, fp), !ship && !laid && OUT_TO[id] > 0.0 && !paved);
    let way = way_to(axes, N, v, 3.2) * solid;
    deeper = select(1.0, MATTER.z, monolithic && id < 4);
    var lies = 0.0;
    var slid = vec2f(0.0);
    var hung = Hung(vec2f(0.0), -1, false, false, vec2f(0.0));
    var hung_b = hung;
    var on_it = laid;
    let roof = N.y > 0.96 && (id == 4 || (id == 5 && kind != 20 && !to_come()));
    let cell_ = cell_of(roof);
    let tall_most = tallest(roof);
    // (Appliances: on upright walls, more on some houses than on others; the towns of glass and those to come hide theirs.)
    // (On those of steel nothing is: their walls are bare.)
    var hangs = select(select(0.12, 0.07, city_style() > 6), 0.0, ship || small || of_port || of_steel() || abs(N.y) > 0.25 || (id > 3 && id != 9)) * (0.35 + 1.3 * fract(own.x * 43.7)) * smoothstep(0.75, 0.40, fp);
    if (roof && !ship && !small && !of_port && !grown) { hangs = select(select(0.20, 0.10, city_style() == 8), 0.0, of_steel()) * smoothstep(1.3, 0.8, fp); }
    if (!wide_enough(i.part.x)) { hangs = 0.0; }
    var trim = Trim(vec2f(0.0), vec2f(0.0), vec2f(0.0));
    if (!ship && !small && !of_port && !laid && abs(N.y) < 0.25 && !to_come() && !of_steel()) {
        trim = trim_of(id, own);
        trim.out_ *= smoothstep(1.1, 0.5, fp);
    }
    let trimmed = max(trim.every.x, trim.every.y) > 0.0;
    var on_trim = laid;
    if (hangs > 0.0) {
        hung = hung_at(id, floor(uv / cell_), own, hangs, roof);
        let first = floor((uv + way * tall_most) / cell_);
        hung_b = hung;
        if (any(first != hung.cell)) { hung_b = hung_at(id, first, own, hangs, roof); }
    }
    if (hung.which >= 0 || hung_b.which >= 0 || trimmed) {
        let lod = max(log2(sharp * select(64.0, 32.0, roof)) + 0.2, 0.0);
        let from_ = max(max(trim.out_.x, trim.out_.y) + 0.02, select(0.0, tall_most, hung.which >= 0 || hung_b.which >= 0));
        let n = i32(clamp(length(way) * from_ / (0.8 * sharp), 4.0, 24.0));
        var before_ = from_;
        for (var k = 1; k <= n; k++) {
            let z = from_ * (1.0 - f32(k) / f32(n));
            if (max(hung_height(hung, hung_b, uv + way * z, lod), trim_height(trim, uv + way * z)) > z + 0.012) {
                var lo = z;
                var hi = before_;
                for (var j = 0; j < 3; j++) {
                    let m = 0.5 * (lo + hi);
                    if (max(hung_height(hung, hung_b, uv + way * m, lod), trim_height(trim, uv + way * m)) > m) { lo = m; } else { hi = m; }
                }
                on_it = true;
                on_trim = trim_height(trim, uv + way * lo) > hung_height(hung, hung_b, uv + way * lo, lod);
                lies = lo;
                slid = way * lo;
                break;
            }
            before_ = z;
        }
    }
    let lod_ = max(log2(sharp * 1024.0 / size) + 0.2, 0.0);
    // (Metres on the wall, told on the tile: the case may lie turned.)
    if (!on_it && length(way) * (OUT_TO[id] + IN_TO[id]) > 0.8 * sharp) {
        let tw = select(way, way.yx, on_tile.turn) * select(on_tile.flip, on_tile.flip.yx, on_tile.turn);
        let top = OUT_TO[id];
        let whole = top + IN_TO[id];
        let n = i32(clamp(length(way) * whole / (1.7 * sharp), 2.0, 18.0));
        var above = top;
        lies = -IN_TO[id];
        for (var k = 1; k <= n; k++) {
            let z = top - whole * f32(k) / f32(n);
            if (height_of(textureSampleLevel(heights, soft, (at_uv + tw * z) / size, id, lod_).r) >= z) {
                var lo = z;
                var hi = above;
                for (var j = 0; j < 3; j++) {
                    let m = 0.5 * (lo + hi);
                    if (height_of(textureSampleLevel(heights, soft, (at_uv + tw * m) / size, id, lod_).r) >= m) { lo = m; } else { hi = m; }
                }
                lies = 0.5 * (lo + hi);
                break;
            }
            above = z;
        }
        at_uv += tw * lies;
        slid = way * lies;
    }
    uv += slid;
    // Its plates: the look slides into their joints, the sun is stopped at their lips.
    var plate_lean = vec2f(0.0);
    var plate_shut = 0.0;
    var plate_sun = 1.0;
    let of_tile = LINES.x == 1.0;
    let drawn_ = select(id < 9, id < 4, of_tile) && (LINES.x != 2.0 || id == 1 || id == 2 || id == 4);
    let plated = smoothstep(0.30, 0.06, fp) * f32(monolithic && drawn_ && abs(lies) < 0.03);
    if (plated * MATTER.w > 0.0 && (!of_tile || cast_line(min(id, 3), at_uv) < 0.5)) {
        let soft_ = 0.012 + fp;
        // (The lines of the tile are told on it, and it may lie turned over.)
        let over = select(vec2f(1.0), on_tile.flip, of_tile);
        let way_ = way * over;
        let from_ = select(uv, at_uv, of_tile);
        var q = from_;
        for (var k = 1; k <= 8; k++) {
            let z = -PLATES_IN * MATTER.w * f32(k - 1) / 8.0;
            if (plates_at(q, own, soft_, id) * MATTER.w >= z) { break; }
            q = from_ + way_ * (z - PLATES_IN * MATTER.w / 8.0);
        }
        let went = (q - from_) * over;
        at_uv += select(went, went.yx, on_tile.turn) * select(on_tile.flip, on_tile.flip.yx, on_tile.turn);
        uv += went;
        let here = plates_at(q, own, soft_, id);
        let e = 0.5 * soft_ + 0.004;
        plate_lean = -vec2f(plates_at(q + vec2f(e, 0.0), own, soft_, id) - plates_at(q - vec2f(e, 0.0), own, soft_, id),
            plates_at(q + vec2f(0.0, e), own, soft_, id) - plates_at(q - vec2f(0.0, e), own, soft_, id)) * over * MATTER.w / (2.0 * e) * plated;
        plate_shut = clamp(-here / 0.05 - select(0.6, 0.1, of_tile), 0.0, 1.0) * plated * min(MATTER.w, 1.0);
        let to_sun = way_to(axes, N, G.sun.xyz, 4.0) * over;
        for (var k = 1; k < 5; k++) {
            let r = 0.0125 * f32(k);
            if ((plates_at(q + to_sun * r * MATTER.w, own, soft_, id) - here) > r + 0.004) { plate_sun = 0.35; }
        }
        plate_sun = mix(1.0, plate_sun, plated * min(MATTER.w, 1.0));
    }
    var a = textureSampleGrad(walls, soft, at_uv / size, id, tile_x / size, tile_y / size);
    var b = textureSampleGrad(slopes, soft, at_uv / size, id, tile_x / size, tile_y / size);
    var numbered = vec3f(at_uv / size, f32(id));
    var stains = 0.0;
    var lot = vec2f(0.0);
    var shut_in = 1.0;
    {
        let c = floor(uv / cell_);
        let on_tile_ = cell_ * 4.0;
        let sheet = select(11, 12, roof);
        var here = hung_b;
        if (all(c == hung.cell)) { here = hung; }
        if (here.which >= 0 && all(c == here.cell)) {
            let q = on_hung(here, uv);
            lot = here.lot;
            let ha = textureSampleGrad(walls, soft, q, sheet, uv_x / on_tile_, uv_y / on_tile_);
            if (on_it && !on_trim) {
                a = ha;
                b = textureSampleGrad(slopes, soft, q, sheet, uv_x / on_tile_, uv_y / on_tile_);
                if (here.mirror) { b.r = 1.0 - b.r; }
                numbered = vec3f(q, f32(sheet));
            } else {
                // What runs down from it, and the shade it lies in.
                stains = ha.r - 0.5;
                shut_in = ha.g * ha.g;
            }
        }
    }
    if (on_trim) {
        // Ribs and ledges are of the stuff of the wall, whole pieces of it, their edges planed.
        let e = 0.03;
        let dx = trim_height(trim, uv + vec2f(e, 0.0)) - trim_height(trim, uv - vec2f(e, 0.0));
        let dy = trim_height(trim, uv + vec2f(0.0, e)) - trim_height(trim, uv - vec2f(0.0, e));
        let lean_ = clamp(-vec2f(dx, dy) / (2.0 * e) * 0.35, vec2f(-1.0), vec2f(1.0)) * smoothstep(0.35, 0.10, fp);
        let piece = grain3(vec3f(floor(uv / 4.0), own.x * 19.0));
        // (A joint each 4 m.)
        let at4 = abs(uv - round(uv / 4.0) * 4.0);
        let joint = smoothstep(0.02 + fp, 0.01, select(at4.y, at4.x, lies <= trim.out_.y && abs(uv.y - round(uv.y / max(trim.every.y, 1.0)) * trim.every.y) < trim.wide.y && trim.every.y > 0.0)) * smoothstep(0.20, 0.05, fp);
        a = vec4f(0.52 + 0.10 * (piece.x - 0.5) - 0.18 * joint + 0.05 * min(length(lean_), 1.0), 1.0 - 0.3 * joint, 0.62, 0.0);
        b = vec4f(0.5 + 0.5 * lean_, 0.15, 0.5);
    } else if (trimmed && !on_it) {
        // In their lee it is darker, and what runs off a ledge stains the wall under it.
        let near2 = trim_height(Trim(trim.every, trim.wide + 0.80, vec2f(1.0)), uv);
        shut_in *= 1.0 - 0.50 * smoothstep(0.0, 1.0, near2) * smoothstep(2.4, 1.0, fp);
        if (trim.every.y > 0.0) {
            let under = ceil(uv.y / trim.every.y) * trim.every.y - uv.y;
            stains -= 0.13 * exp(-under / 1.6) * (0.3 + 0.7 * grain3(vec3f(floor(uv.x * 3.0), floor(uv.y / trim.every.y), own.x * 7.0)).x) * smoothstep(0.30, 0.10, fp);
        }
    }
    if (pane) {
        a = vec4f(0.5, 1.0, 0.1, 1.0);
        b = vec4f(0.5, 0.5, 0.0, grain3(vec3f(floor(uv / 4.0), own.y * 41.0)).x);
    }
    // (The ground of a whole block and the fronts of its steps have no slots of glass.)
    if (isle && id == 5) { a.a = 0.0; }
    a.g *= shut_in;
    a.r = clamp(a.r + stains * (1.0 - a.a), 0.0, 1.0);
    behind = vec4f(0.0);
    if (a.a > 0.3 && fp < 0.34 && !ship && !flat_) { look_inside(uv, way_to(axes, N, v, 6.0), own, fp); }

    // The way u and v run on the wall, from how they change on the screen.
    let px = cross(at_y, N);
    let py = cross(N, at_x);
    let turned_ = sign(dot(N, cross(at_x, at_y)));
    let tu = (px * uv_x.x + py * uv_y.x) * turned_;
    let tv = (px * uv_x.y + py * uv_y.y) * turned_;
    let k = inverseSqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-20));
    var lean = (b.rg - 0.5) * 2.0;
    // (As the case lies on the wall, not on its tile.)
    if (!on_it) { lean = select(lean, lean.yx, on_tile.turn) * on_tile.flip; }
    // (Told a third stronger than cast: from the air it is what draws the relief.)
    lean *= 1.35;
    let bare_ = 1.0 - a.a;
    // (A polished floor has less to feel than a cast wall.)
    lean += close.xy * 1.33 * bare_ * smoothstep(0.10, 0.55, a.b) * select(1.0, MATTER.y, monolithic);
    if (monolithic) {
        // The skin of its steel: the grain again, seen ten times larger, where the one from close by has died away.
        let skin = textureSampleGrad(grain, soft, i.uv * 0.083 + own, 1, uv_x * 0.083, uv_y * 0.083);
        lean += ((skin.xy - 0.5) * 2.0 * MATTER.x + clamp(plate_lean, vec2f(-1.0), vec2f(1.0)) * 0.8) * bare_;
        a.g *= 1.0 - 0.55 * plate_shut;
        a.r *= 1.0 - 0.18 * plate_shut;
    }
    var glass = a.a;
    if (glass > 0.004 && !on_trim) {
        // (The number of a window is read whole: between two of them lies that of any other, whose lamp would dot its edges.)
        let level_ = i32(clamp(lod_, 0.0, 10.0));
        let many_ = 1024 >> u32(level_);
        b.a = textureLoad(slopes, min(vec2i(fract(numbered.xy) * f32(many_)), vec2i(many_ - 1)), i32(numbered.z), level_).a;
    }
    // No two panes hang quite alike: each has a sun and a sky of its own.
    let pane_ = grain3(vec3f(floor(b.a * 255.0 + 0.5), place));
    let see_panes = glass * smoothstep(0.5, 0.15, fp);
    lean = mix(lean, (pane_.xy - 0.5) * 0.05, see_panes);
    var n = normalize(N + (tu * lean.x + tv * lean.y) * k);

    // ------------------------------------------------ what it is made of
    // (The quarters of the town: a kilometre or two of one taste.)
    var quarter = 0.0;
    if (!ship) { quarter = mottled(lattice(locate(i.at).xy)); }
    let made = made_of(id, i.tone.rgb, own, quarter);
    let stone = made.stone;
    let bronze = made.bronze;
    let dark = made.dark;
    var alb = made.alb;
    var metal = b.b;
    var rough = a.b;
    // (Upright, as dirty as the walls round them.)
    if (laid && !metalwork) { alb *= mix(0.72, 1.0, smoothstep(0.0, 0.7, abs(N.y))); }
    if (metalwork) {
        alb = metalwork_of(painted, made);
        rough = 0.48;
    }
    if (id == 10) {
        // Painted hulls: creams and greys, some of them bright.
        let h = fract(own.x * 13.7);
        alb = vec3f(0.27, 0.255, 0.23);
        if (h > 0.30) { alb = vec3f(0.16, 0.18, 0.20); }
        if (h > 0.50) { alb = vec3f(0.42, 0.055, 0.035); }
        if (h > 0.62) { alb = vec3f(0.52, 0.33, 0.055); }
        if (h > 0.74) { alb = vec3f(0.055, 0.15, 0.24); }
        if (h > 0.84) { alb = vec3f(0.10, 0.20, 0.13); }
        if (h > 0.91) { alb = G.trop.rgb; }
        if (city_style() == 2 && !ship) { alb = rack_paint(fract(own.y * 23.1 + 0.37)) * 1.3; }
        if (city_style() == 3) { alb = yards_paint(own) * 1.3; }
        if (to_come() && !ship) { alb = shells_paint(own) * 1.3; }
        if ((of_glass() || of_steel()) && !ship) {
            // (White or pale grey for the most part; what stands on a square always, and all of the towns of glass.)
            let k = select(fract(own.x * 13.7), 0.0, of_glass() || (kind >= 16 && kind < 24) || (kind > 88 && kind < 95) || kind == 59 || kind == 61);
            alb = vec3f(0.60, 0.61, 0.62) * 1.3;
            if (k > 0.66) { alb = vec3f(0.27, 0.115, 0.080); }
            if (k > 0.76) { alb = vec3f(0.46, 0.27, 0.050); }
            if (k > 0.86) { alb = vec3f(0.060, 0.160, 0.170); }
            // (The shops and the monuments of the slab: bronze.)
            if (kind > 121 && kind < 132) { alb = vec3f(0.27, 0.19, 0.115); }
            if (of_steel()) { alb *= 0.6; }
        }
        alb = mix(alb * 0.72, vec3f(0.16, 0.155, 0.145), select(0.15, 0.60, kind == 15));
        if (kind == 14) {
            let model = speeder_model(own.x);
            // (In metres of the mesh, 7 long.)
            let at = i.model * 7.0 / speeder_long(own.y, dist);
            if (model == 6) {
                // White doors on midnight blue.
                alb = select(vec3f(0.012, 0.022, 0.070), vec3f(0.55, 0.56, 0.58), at.x > -1.0 && at.x < 0.8 && abs(N.y) < 0.8);
            } else if (model == 7) {
                // White, a broad red band round it, a thin one over that.
                alb = select(vec3f(0.62, 0.63, 0.63), vec3f(0.42, 0.018, 0.012), at.y > 0.62 && at.y < 0.92 || at.y > 1.0 && at.y < 1.05);
            }
        }
        // (From afar they are drawn larger than they are: quieter too.)
        alb *= mix(1.0, 0.55, smoothstep(250.0, 1500.0, dist));
    }
    if (on_it && !on_trim) {
        // Appliances: painted the grey of plant rooms, some as the house, a few ochre or green; bare steel.
        let h = grain3(vec3f(lot, own.x * 71.0));
        var coat = mix(vec3f(0.37, 0.365, 0.35), vec3f(0.125, 0.13, 0.135), step(0.60, h.x));
        coat = mix(coat, vec3f(0.33, 0.20, 0.055), step(0.97, h.x));
        coat = mix(coat, vec3f(0.085, 0.13, 0.115), step(0.92, h.x) * step(h.x, 0.97));
        alb = mix(coat, alb, 0.45 + 0.35 * h.y);
    }
    // Glass between the ribs of some vaults (their panels, not the frames that stand out or lie in shade).
    let panes = made.glazed * smoothstep(0.66, 0.86, a.g) * (1.0 - glass);
    var tone_ = a.r;
    if (city_style() == 3 && id == 6) { tone_ = mix(0.5, tone_, 0.36); }
    if (made.glazed > 0.5) {
        alb = mix(bronze * 1.3, alb, panes);
        metal = mix(0.85, 0.0, panes);
        rough = mix(rough, 0.16, panes);
    }
    if (id == 7) {
        // Bronze: smooth and dark, drawn along its length, its skin in cloudy patches of brown and green;
        // of the relief of the tile only a breath is left.
        lean = (lean - close.xy * 1.33 * bare_ * smoothstep(0.10, 0.55, a.b)) * 0.22 + close.xy * 0.05;
        tone_ = mix(0.5, a.r, 0.30);
        close.z *= 0.12;
        let cloud = noised(vec3f(i.uv * vec2f(0.55, 0.23), own.x * 61.0), 1024).x + 0.5 * noised(vec3f(i.uv * vec2f(2.3, 0.7), own.y * 47.0), 1024).x * smoothstep(1.2, 0.3, fp);
        let drawn = noised(vec3f(i.uv * vec2f(31.0, 0.35), own.x * 23.0), 4096).x * smoothstep(0.05, 0.010, fp);
        // (The new towns keep theirs clean.)
        let skin = smoothstep(0.02, 0.50, cloud + 0.55 * (1.0 - sky_part)) * select(1.0, 0.22, city_style() > 6);
        alb = mix(alb, vec3f(0.052, 0.064, 0.058), 0.60 * skin);
        metal = mix(0.97, 0.80, skin);
        rough = clamp(0.25 + 0.22 * skin + 0.10 * drawn + 0.25 * (a.b - 0.42), 0.16, 0.70);
        n = normalize(N + (tu * lean.x + tv * lean.y) * k);
    }
    // The bare metal of the texture: bronze in stone walls, steel among plates.
    let steel = select(mix(dark, vec3f(0.36, 0.35, 0.33), 0.35), made.bronze, of_steel());
    alb = mix(alb, select(steel, bronze, !on_it && (id == 0 || id == 2 || id == 5 || id == 3)), metal * select(0.75, 0.0, id == 7 || id == 10 || made.glazed > 0.5));
    alb *= clamp(0.36 + 1.28 * tone_, 0.0, 1.6) * max(1.0 + 2.2 * close.z * bare_, 0.1);
    // (Dirt is brown, what the rain washed is cooler; the towns that are washed show less of it.)
    let soiled = clamp(1.0 - 2.0 * tone_, -0.5, 0.8) * bare_ * select(0.30, 0.12, city_style() > 6);
    if (!ship) { alb *= vec3f(1.0 + 0.55 * soiled, 1.0, 1.0 - soiled); }
    rough = clamp(rough + close.w * bare_ + 0.10 * f32(id == 5), 0.05, 1.0);

    if (below) {
        // Older and older the further down: soot, rust, wet; no two levels of one tone.
        alb *= (0.55 + 0.75 * level.z) * mix(vec3f(1.0), vec3f(0.80, 0.66, 0.54), smoothstep(100.0, 900.0, deep) * level.w);
        alb = mix(alb, stone * 0.55, 0.7 * ledge);
        rough = mix(rough, 0.35, 0.5 * step(0.6, level.y));
    }

    // ------------------------------------------------ what each world adds
    let forge = forge_world();
    if (forge > 0.0 && !ship && id != 7) {
        // Forges: rust running down the plates, bands of worn ochre round some of the works, soot on all.
        let run = noised(vec3f(i.uv * vec2f(0.42, 0.045), own.x * 77.0), 1024).x + 0.4 * noised(vec3f(i.uv * vec2f(1.7, 0.22), own.y * 31.0), 1024).x * smoothstep(2.0, 0.5, fp);
        alb = mix(alb, vec3f(0.175, 0.066, 0.026) * (0.6 + 0.8 * a.r), forge * 0.62 * smoothstep(0.02, 0.36, run) * (1.0 - glass));
        let band = smoothstep(3.2, 3.0, abs(fract(i.uv.y / 38.0 + own.y) * 38.0 - 19.0)) * step(0.62, fract(own.x * 5.3)) * f32(id < 4);
        alb = mix(alb, vec3f(0.36, 0.185, 0.030) * (0.5 + 1.0 * a.r), forge * 0.75 * band * smoothstep(0.42, 0.10, run) * (1.0 - glass));
        alb *= mix(1.0, 0.80, forge);
    }
    let neon_ = select(neon_world(), 0.75, of_glass());
    if (neon_ > 0.0 && !ship && flat_) {
        // It has just rained on the worlds of neon: dark roofs, water standing in their hollows.
        // (The same puddles as in low_city.wgsl, which mirrors the town in them.)
        var pool = puddle(lattice(locate(i.at).xy), fp);
        if (city_style() != 2 && !of_glass()) { pool = smoothstep(-0.02, 0.16, noised(vec3f(i.uv * 0.16, own.x * 41.0), 1024).x + 0.35 * (0.5 - a.g)); }
        alb *= mix(1.0, 0.62, neon_);
        rough = mix(rough, mix(0.42, 0.07, pool), neon_ * 0.9 * (1.0 - glass));
        n = normalize(mix(n, N, neon_ * pool * 0.9));
    }
    if (G.lot_a.w > 0.35 && city_style() < 7 && !ship && !flat_ && id < 4 && high > 25.0 && fp < 5.0) {
        // Green worlds: creepers that hang down the walls from ledge to ledge.
        var w = i.uv + own * 53.0;
        // (From ledges at unequal heights.)
        w.y += 7.0 * noised(vec3f(w.x * 0.045, own.y * 33.0, 3.0), 1024).x + 6.0 * grain3(vec3f(floor(w.x / 21.0), own * 87.0)).x;
        let fall_ = noised(vec3f(w.x * 0.10, floor(w.y / 16.0) * 3.7, own.x * 90.0), 1024).x;
        let hang = fract(w.y / 16.0);
        let leaf = noised(vec3f(w * 1.1, own.y * 60.0), 1024).x * smoothstep(1.6, 0.4, fp) + 0.6 * noised(vec3f(w * 4.3, own.y * 20.0), 4096).x * smoothstep(0.4, 0.1, fp);
        let on = smoothstep(0.0, 0.14, fall_ * 1.7 + 0.55 * hang - 0.62 + 0.45 * leaf + 0.55 * (G.lot_a.w - 0.5));
        alb = mix(alb, max(mix(vec3f(0.040, 0.062, 0.022), vec3f(0.082, 0.094, 0.036), hang) * (1.0 + 1.6 * leaf), vec3f(0.010)), on * 0.92);
        rough = mix(rough, 0.9, on);
        metal *= 1.0 - on;
        glass *= 1.0 - 0.9 * on;
    }

    if (grown && !below) {
        let g = grown_of(i.model, own, N.y, fp);
        alb = g.alb;
        // (`lean` is told in the frame of the building; its yaw does not show in leaves.)
        n = normalize(N - (g.lean - N * dot(g.lean, N)));
        rough = 0.92;
        metal = 0.0;
        glass = 0.0;
    }

    // (By night a landing floor lies dark between its lines of light, whatever it is made of.)
    if (of_port && flat_) { alb *= mix(1.0, 0.40, eve); }

    // ------------------------------------------------ time and weather
    if (!ship) {
        // Blotches and streaks in metres, over many tiles: what no repeated picture can have.
        let flip = select(vec2f(1.0, 0.16), vec2f(1.0), flat_ || id == 4 || id == 5);
        let w = i.uv * flip;
        // (Out of the clouds of the stone, seen so large that its crystals are gone: the plates of the machinery showed as a plaid.)
        let of_ = log2(max(max(length(uv_x * flip), length(uv_y * flip)), 1e-4) * 1024.0);
        let g1 = textureSampleLevel(grain, soft, w / 61.0 + own, 0, max(of_ - 5.93, 3.0)).b;
        let g2 = textureSampleLevel(grain, soft, w.yx / 340.0 + own.yx, 0, max(of_ - 8.41, 2.5)).b;
        let stain = 3.5 * ((g1 - 0.5) * 0.9 + (g2 - 0.5) * 1.1);
        // (Those to come are looked after.)
        let kept = select(select(1.0, 0.55, city_style() > 7), 0.16, of_steel());
        alb *= clamp(1.0 + 0.55 * stain * kept, 0.55, 1.4);
        if (!flat_ && !small && glass < 0.5 && (id < 4 || id == 9)) {
            // No two slabs were cast or replaced the same day: what a wall still shows from afar.
            let slab = grain3(vec3f(floor(uv / vec2f(8.0, 4.0)), own.x * 57.0));
            let bay = grain3(vec3f(floor(uv / vec2f(32.0, 24.0)), own.y * 57.0));
            let told = kept * smoothstep(3.5, 1.2, fp);
            alb *= 1.0 + told * (0.34 * (slab.x - 0.5) + 0.20 * (bay.x - 0.5) - 0.22 * step(0.93, slab.y));
            rough = clamp(rough + 0.18 * told * (slab.z - 0.5), 0.05, 1.0);
            if (of_steel()) {
                // One plate in sixty was changed since, higher than wide: a shade paler or darker, sharp-edged.
                let c = vec2f(floor(uv.x / 6.0), floor(uv.y / 14.0 + fract(floor(uv.x / 6.0) * 0.37)));
                let p = grain3(vec3f(c, own.x * 83.0));
                alb *= 1.0 + step(0.984, p.x) * select(-0.13, 0.14, p.y > 0.5) * smoothstep(5.0, 2.0, fp);
            }
        }
        // Dirt where the light hardly comes, soot down in the canyons, tops bleached by the sun.
        let shut = 1.0 - i.part.y;
        let sooty = smoothstep(DECK_AT - 5.0, 10.0, high) * select(mix(0.26, 0.55, smoothstep(-90.0, -240.0, high)), 0.25, flat_);
        let dirt = clamp(0.75 * shut * (0.7 + 1.2 * stain) + sooty, 0.0, 0.85) * (1.0 - 0.6 * glass) * kept;
        alb = mix(alb, alb * vec3f(0.42, 0.38, 0.35), dirt);
        rough = mix(rough, 0.85, 0.6 * dirt);
        alb = mix(alb, alb * vec3f(1.14, 1.11, 1.05), smoothstep(180.0, 900.0, high) * (1.0 - glass));
        alb *= 1.0 + select(0.40, 0.12, of_steel()) * quarter;
    }
    if (floored() && !small && !of_port && !laid && !on_it && id < 9 && (isle || i.model.y > DECK_AT + SETTLED)) {
        let c_ = cos(i.look.x);
        let s_ = sin(i.look.x);
        let size = vec2f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0)) * i.size - vec2f(0.0, DECK_AT + SETTLED);
        let mark = painted_number(kind, i.look.y, size, i.model, vec3f(c_ * N.x + s_ * N.z, N.y, c_ * N.z - s_ * N.x), max(length(at_x), length(at_y)));
        alb = mix(alb, mark.rgb * clamp(0.55 + 0.9 * tone_, 0.6, 1.3), mark.a);
        metal *= 1.0 - mark.a;
        rough = mix(rough, 0.62, mark.a);
    }
    alb = mix(alb, vec3f(0.014, 0.018, 0.022), glass);
    metal *= 1.0 - glass;
    rough = mix(rough, select(0.10, 0.06, ship), glass);

    if (paved) {
        let to_ = vec2f(cos(i.look.x), sin(i.look.x));
        let q_x = vec2f(to_.x * at_x.x + to_.y * at_x.z, to_.x * at_x.z - to_.y * at_x.x);
        let q_y = vec2f(to_.x * at_y.x + to_.y * at_y.z, to_.x * at_y.z - to_.y * at_y.x);
        let p = steel_paving(i.model.xz + 10.0, lattice(locate(i.at).xy), q_x, q_y, max(length(q_x), length(q_y)), own);
        alb = made.alb * p.tone * select(1.0, 0.70, id == 8);
        rough = clamp(p.rough, 0.45, 0.95);
        metal = 0.0;
        a.g = p.ao;
        n = normalize(N + vec3f(to_.x * p.lean.x - to_.y * p.lean.y, 0.0, to_.y * p.lean.x + to_.x * p.lean.y));
    } else if (floored() && !ship && abs(N.y) < 0.35 && (!small || kind > 131) && fp < 1.2) {
        let up = i.model.y - select(DECK_AT, 0.0, small);
        let s = soiled_wall(i.uv.x, up, own, fp) * smoothstep(1.2, 0.6, fp) * (1.0 - 0.6 * glass);
        alb *= mix(vec3f(1.0), vec3f(0.40, 0.37, 0.34), s.x) * (1.0 - 0.17 * s.y);
        rough = mix(rough, 0.92, s.x);
        // Brushed too, up and down, and scratched where hands and carts reach.
        let k_ = vec2f(1.1, 0.05);
        alb *= 1.0 + 0.55 * (textureSampleGrad(grain, soft, i.uv * k_ + own, 1, uv_x * k_, uv_y * k_).b - 0.5) * (1.0 - glass);
        let cut_ = noised(vec3f(i.uv.x * 0.9 + up * 0.35, up * 31.0 - i.uv.x * 5.0, own.y * 13.0), 4096).x;
        alb *= 1.0 + 0.22 * smoothstep(0.50, 0.66, cut_) * smoothstep(2.2, 0.8, up) * smoothstep(0.03, 0.008, fp) * (1.0 - glass);
    }

    // Gardens on the roofs of the green worlds: beds between paths, shrubs in them.
    let up_ = smoothstep(0.80, 0.95, N.y);
    var ao_leaf = 1.0;
    var bump = vec3f(0.0);
    if (G.lot_a.w > 0.02 && up_ > 0.0 && (id == 4 || id == 5) && !ship) {
        let bed = vec2f(14.0, 9.0);
        let q = i.uv + own * 40.0;
        let c = floor(q / bed);
        let h = grain3(vec3f(c, own.x * 771.0));
        let e = min((0.5 - abs(q / bed - c - 0.5)) * bed, vec2f(9.0));
        let inside = smoothstep(0.7, 1.0 + fp, min(e.x, e.y));
        let on = up_ * step(h.x, G.lot_a.w * select(0.85, 0.40, id == 5)) * mix(inside, 0.72, smoothstep(1.5, 6.0, fp));
        if (on > 0.0) {
            let bush = noised(vec3f(q * 0.55, own.y * 90.0), 1024) * smoothstep(1.6, 0.5, fp);
            let leaf = noised(vec3f(q * 2.3, own.y * 50.0), 1024) * smoothstep(0.45, 0.12, fp);
            let green = mix(vec3f(0.044, 0.066, 0.026), vec3f(0.092, 0.104, 0.044), h.y) * (1.0 + 1.1 * bush.x + 0.9 * leaf.x);
            alb = mix(alb, max(green, vec3f(0.012)), on);
            ao_leaf = mix(1.0, clamp(0.75 + 0.9 * bush.x + 0.5 * leaf.x, 0.3, 1.0), on);
            bump = vec3f(bush.y + leaf.y, 0.0, bush.z + leaf.z) * 0.55 * on;
            rough = mix(rough, 0.9, on);
            metal *= 1.0 - on;
        }
    }
    var nn = normalize(n - bump);
    // Snow lies on what faces up.
    var snow = 0.0;
    if (N.y > 0.25 && !ship && !cleared(i.tone.y)) {
        let at = locate(i.at);
        var cover = 0.0;
        if (may_snow(dir_at(at.xy))) { cover = seasonal_cover(dir_at(at.xy), at.z / G.up.w - datum()).x; }
        cover = max(cover, old_frost(dir_at(at.xy), lattice(at.xy)));
        snow = cover * smoothstep(0.30, 0.75, nn.y + 0.25 * (a.g - 0.7)) * (0.55 + 0.45 * i.part.y) * (1.0 - 0.7 * glass);
        alb = mix(alb, vec3f(0.80, 0.84, 0.89), snow);
        rough = mix(rough, 0.75, snow);
        metal *= 1.0 - snow;
        nn = normalize(mix(nn, N, snow * 0.7));
    }

    // ------------------------------------------------ light
    // Less and less of the sky down a canyon; none of it comes from the wall across.
    let down = max(82.0 - high, 0.0);
    // (In a street hardly any is left 300 metres down; the great wells let it in as far as they are wide.)
    let reach = 62.0 + 0.55 * gap;
    let shaft = select(select(sky_down(down, reach * reach), 1.0 / (1.0 + down * 0.010), flat_ && !below), 1.0, isle);
    let sky_here = select(sky_part, min((0.62 * (1.0 - 0.75 * under_ledge) + 0.35 * ledge) * mix(1.9, 1.0, smoothstep(110.0, 330.0, deep)), 1.5), below);
    let open = sky_here * a.g * ao_leaf * shaft;
    // (A sun that grazes the wall would draw nothing but noise out of the relief.)
    let ns = normalize(mix(N, nn, smoothstep(0.02, 0.34, abs(dot(N, G.sun.xyz)))));
    let nl = max(dot(ns, G.sun.xyz), 0.0);
    var shade = 0.0;
    if (dot(N, G.sun.xyz) > -0.15 && L.sun.r > 1e-5) {
        // (A light that grazes a wall is stopped by its relief. The maps of the shadows only know the first hundreds of metres.)
        let known = smoothstep(-min(60.0 + 1.2 * gap, 500.0), -min(20.0 + 0.6 * gap, 300.0), high);
        if (known > 0.0) { shade = known * i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N) * (0.88 * smoothstep(-0.02, 0.26, dot(N, G.sun.xyz)) + 0.12 * smoothstep(-0.12, 0.05, dot(N, G.sun.xyz))); }
    }
    if (shade > 0.0 && solid > 0.0) {
        // The sun is stopped by the relief as well, softly further off.
        let sw = way_to(axes, N, G.sun.xyz, 4.0) * solid;
        let up_to = max(max(OUT_TO[id], max(trim.out_.x, trim.out_.y)), select(0.0, tall_most, hung.which >= 0 || hung_b.which >= 0));
        let climb = up_to - lies;
        if (climb > 0.01 && length(sw) * climb > 1.2 * sharp) {
            let tw = select(sw, sw.yx, on_tile.turn) * select(on_tile.flip, on_tile.flip.yx, on_tile.turn);
            var kept_out = 0.0;
            for (var k = 0; k < 6; k++) {
                let t = (f32(k) + 0.7) / 6.0;
                let r = climb * t * t;
                let z = lies + r;
                var hh = max(max(hung_height(hung, hung_b, uv + sw * r, 1.0 + max(log2(fp * 64.0), 0.0)), trim_height(trim, uv + sw * r)), 0.0);
                // (From an appliance on, the wall under it is not known on its tile: it is taken as flat.)
                if (!on_it) { hh = max(select(-1.0, hh, hh > 0.012), height_of(textureSampleLevel(heights, soft, (at_uv + tw * r) / size, id, lod_).r)); }
                kept_out = max(kept_out, clamp((hh - z - 0.012) / (0.03 + 0.7 * fp + 0.14 * r), 0.0, 1.0));
            }
            shade *= 1.0 - 0.94 * kept_out * smoothstep(0.42, 0.20, fp);
        }
    }
    shade *= plate_sun;
    let base = alb * (1.0 - metal);
    // (Pale matter fills its own hollows with light of its colour.)
    let am = clamp(alb, vec3f(0.0), vec3f(0.9));
    let many = max(vec3f(open), ((open * (2.0404 * am - 0.3324) + (0.6417 - 4.7951 * am)) * open + (2.7552 * am + 0.6903)) * open);
    var col = base / PI * L.sun * nl * shade * mix(1.0, a.g * ao_leaf, 0.35);
    // (Of the sun on the walls high up, a little comes all the way down.)
    let round = greyed(around(nn, L)) + L.sun * max(G.sun.y, 0.0) * vec3f(0.60, 0.54, 0.45) * 0.05 * smoothstep(90.0, 40.0, high) * mix(1.0, shaft, step(high, 0.0));
    col += (base + select(0.55, 0.16, id == 7) * alb * metal) * round * many;

    // Mirrors: sharp glass, dull metal, polished floors.
    let nv = clamp(dot(nn, v), 0.02, 1.0);
    var f0 = mix(vec3f(select(0.035, 0.05, id == 5)), alb, metal);
    f0 = mix(f0, select(vec3f(0.07, 0.075, 0.085), pane_coat(own), of_glass()), max(glass, panes));
    // (Bare steel, brushed and dull: the sky in it is hardly more than a sheen.)
    if (paved) { f0 = vec3f(0.045); }
    else if (of_steel() && !ship && id != 5 && id != 9 && id != 10) {
        f0 = mix(f0, vec3f(0.075, 0.085, 0.098) * clamp(0.30 + 1.4 * tone_, 0.25, 1.6), (1.0 - glass) * (1.0 - snow));
        rough = clamp(rough * 0.90, 0.30, 0.70);
    }
    // (What the pixel no longer shows of the relief spreads the shine.)
    let lost = TILE_ROUGH[id] * smoothstep(0.02, 0.5, fp) * (1.0 - 0.6 * see_panes);
    let rough2 = sqrt(clamp(rough * rough * rough * rough + 2.0 * lost, 0.0009, 1.0));
    let dull = sqrt(rough2);
    // (Drawn metal smears what it mirrors along its length.)
    var facing = nn;
    if (id == 7) {
        let along = normalize(tv + N * 1e-6);
        facing = normalize(mix(nn, cross(normalize(cross(along, v)), along) * sign(dot(cross(normalize(cross(along, v)), along), v)), 0.45));
    }
    let r = reflect(-v, facing);
    let shown = clamp(pow(nv + open, exp2(-16.0 * dull - 1.0)) - 1.0 + open, 0.0, 1.0);
    col += greyed(city_seen(r, L, dull)) * mirror_of(f0, dull, nv) * shown * select(1.0, 0.45, paved) * select(1.0, 1.65, id == 7);
    // (Dust takes most of the glare off a floor; off so dark a pavement nearly all, or it is white against the sun.)
    if (shade > 0.0) { col += L.sun * shade * glint_of(ns, v, G.sun.xyz, rough2, f0) * select(select(select(1.0, 0.42, of_steel()), 0.30, id == 5), 0.08, paved); }
    if (shade > 0.0 && id == 7) {
        // The long line of light down a rib with the sun on it.
        let h = normalize(v + G.sun.xyz);
        let along = normalize(tv + N * 1e-6);
        let t = dot(h, along);
        let side = max(dot(nn, h), 0.0);
        col += L.sun * shade * f0 * 0.55 * pow(max(1.0 - t * t * 0.10, 0.0), 8.0) * pow(side, 90.0) * nl;
    }

    if (behind.a > 0.0) {
        // By day the rooms are dim, dimmer further in; in some the lamps are on.
        let through = glass * behind.a * (1.0 - 0.85 * pow(1.0 - nv, 4.0)) * (1.0 - snow);
        let busy = step(0.80, grain3(vec3f(floor(uv / 4.0), own.y * 87.0)).x);
        let day_in = (L.sky * open + L.sun * 0.10 * shade) * 0.10 * exp(-2.6 * far_in);
        col += behind.rgb * through * (day_in + mix(vec3f(1.0, 0.80, 0.56), vec3f(0.86, 0.94, 1.0), step(0.5, fract(own.y * 9.7))) * busy * 0.020 * u.sun.w * (1.0 - eve));
    }

    // ------------------------------------------------ the city's own light
    let unlit = col;
    col += alb * isle_lamps() * a.g;
    if (night > 0.0 && !ship && !below) {
        let shiny = select(0.0, max(rough2, 0.12), paved || flat_ && of_steel());
        col += (base + alb * metal * 0.5) * lamps_on(i.at, nn, v, shiny) * a.g * lamps_in(i.part.y);
        col += lamp_shine * a.g * lamps_in(i.part.y) * (1.0 - snow);
        if (!small) { col += alb * street_lit(i.at, high, dist) * a.g * lamps_in(i.part.y); }
    }
    if (deep > 70.0 && !ship) {
        // Down there the lamps never go out. An ember glow wells up, some levels are lit from end to end, most
        // are dark; windows and slots of neon grow scarce, small and red.
        let lamps = lower_lights();
        let on = smoothstep(70.0, 190.0, deep);
        let far_down = smoothstep(150.0, 2200.0, deep);
        var hue = ember_at(deep);
        // (Under the racks each level has lamps of its own: rose, blue, a few of them amber.)
        if (city_style() == 2 || city_style() > 6) { hue = mix(hue, select(vec3f(0.07, 0.34, 0.62), vec3f(0.70, 0.34, 0.12), level.w > 0.72), select(0.0, 0.85, level.x > select(0.45, 0.80, city_style() == 2))); }
        let busy = select(0.4, level.y * level.y * level.y * 2.6, below);
        let up_ = 0.55 + 0.45 * smoothstep(tall_, 0.0, e) * f32(below);
        col += alb * hue * lamps * unseen_lamps() * on * a.g * (0.010 + 0.075 * busy * smoothstep(90.0, 330.0, deep)) * up_ * (1.0 - 0.5 * under_ledge) * mix(1.0, 0.45, far_down);
        col += alb * well_hue(deep) * lamps * a.g * wall_welling(deep);
        if (glass > 0.004 && below) {
            let share = clamp((0.08 + 0.75 * level.z * level.z) * mix(1.0, 0.16, smoothstep(100.0, 1500.0, deep)), 0.0, 0.95);
            var lit = windows_lit(uv, glass, b.a, place, own, fu, fv, share, 1.0) * lamps * 0.17;
            lit *= mix(vec3f(1.0), vec3f(1.0, 0.56, 0.30), far_down);
            if (id == 9) {
                let c = grain3(vec3f(floor(b.a * 255.0 + 0.5), place + 3.0));
                let neon = mix(mix(u.city.rgb, u.city2.rgb, step(0.62, c.x)), vec3f(1.0, 0.14, 0.30), step(0.86, c.x));
                lit = mix(lit, dot(lit, vec3f(0.4)) * neon * 2.0, 0.65);
            }
            col += lit;
        }
        if (below) {
            // Lamps along the ledges.
            let q = vec2f(uv.x / 14.0, 0.0);
            let c = floor(q.x);
            let h = grain3(vec3f(c, place));
            let size_ = max(vec2f(fu, fv) * 0.75, vec2f(0.28));
            let to = vec2f((q.x - c - 0.3 - 0.4 * h.x) * 14.0, e - 2.6) / size_;
            let bright = step(h.y, mix(0.65, 0.12, far_down) * level.w) * (0.4 + 2.2 * h.z * h.z);
            col += hue * lamps * bright * (exp(-dot(to, to)) * 0.9 * 0.078 / (size_.x * size_.y) * 3.0 + 0.10 * alb * exp(-dot(to * size_, to * size_) / 14.0));
        }
    }
    if ((night > 0.0 || u.city2.w > 0.0 || neon_ + forge > 0.0) && !below) {
        // Ember light welling up from the canyons, and off the streets lower still.
        let well = exp(-max(high - 20.0, 0.0) / 26.0) * (0.55 + 0.45 * smoothstep(-0.4, 0.4, -N.y + 0.35));
        let from_below = select(1.0, 0.12, flat_);
        let q = grain3(vec3f(floor(own * 91.0), 5.0));
        let ember = ember_at(0.0);
        let hue = mix(ember, u.city2.rgb, select(0.0, 0.75, q.x > 0.86));
        if (!ship) { col += alb * hue * night * unseen_lamps() * 0.020 * well * from_below * mix(0.35, 1.0, i.part.y * a.g); }
        if (night > 0.0 && !ship && !small && high > 0.0 && !(of_port && flat_)) { col += alb * town_lit(N.y, i.part.y * a.g) * a.g * night; }
        else if (night > 0.0 && !ship) { col += alb * town_fill(max(N.y, 0.0)) * a.g * night; }
        // The clefts, all bronze, are lit from inside: the mark of these cities.
        // (Not the benches and arches on the squares.)
        if (id == 7 && !small && !(kind == 20 && high > DECK_AT - 6.0) && city_style() == 0) { col += cleft_light(i.part.y, N, high, own, uv.x) * (alb * 1.3 + 0.022) * a.g * night; }
        // (None in that of the town on a floor: it has real ones.)
        if (id == 5 && !floored()) {
            // The lamps let into the paving light it around them.
            let pool = textureSampleLevel(walls, soft, uv / size, 5, 6.0).a + 0.5 * textureSampleLevel(walls, soft, uv / size, 5, 7.0).a;
            col += alb * mix(u.city.rgb, vec3f(1.0, 0.80, 0.55), 0.6) * pool * night * 1.6;
            // (The mesh of a square is 110 m wide and 90 tall.)
            if (city_style() == 2 && rack_neon(own, kind) > 0) { col += alb * NEONS[i32(own.x * 7.0) & 1] * pool * night * 0.5; }
            if (city_style() == 3 && kind == 20) { col += alb * yards_quay(i.uv / max(i.look.z * 90.0 / 110.0, 0.2)) * a.g * i.part.y * night * 0.20; }
        }
        // Great glass roofs glow from the halls under them, dimly, some of them.
        if (panes > 0.0) {
            // (Pane by pane, brighter towards the foot of the vault.)
            let hall = step(0.45, fract(own.x * 9.1));
            let one = pane_.z * pane_.z;
            col += mix(u.city.rgb, vec3f(1.0, 0.62, 0.30), 0.6) * panes * hall * night * 0.0030 * (0.15 + 2.2 * one) * (1.0 - 0.65 * max(N.y, 0.0)) * (0.4 + 1.2 * a.r);
        }
        if (glass > 0.004 && !ship) {
            // More lights low down, where the crowds are, and up in the crowns.

            let lights = lights_of(id, own, high);
            let share = lights.x;
            let strong = lights.y;
            var lit = windows_lit(uv, glass, b.a, place, own, fu, fv, clamp(share, 0.0, 0.95), eve) * strong * power;
            if (id == 9 && !(city_style() == 2 && rack_neon(own, kind) == 0)) {
                // Neon of all colours.
                let c = grain3(vec3f(floor(b.a * 255.0 + 0.5), place + 3.0));
                let neon = mix(mix(u.city.rgb, u.city2.rgb, step(0.45, c.x)), vec3f(1.0, 0.16, 0.42), step(0.82, c.x));
                lit = mix(lit, dot(lit, vec3f(0.4)) * neon * 1.6, 0.75);
            }
            col += lit * (1.0 - snow);

        }
        if (forge > 0.0 && (id == 4 || id == 8) && !ship && city_style() != 3) {
            // Fires under the gratings of the forges.
            let hot = smoothstep(0.55, 0.30, a.g) * step(0.55, fract(own.x * 19.0 + own.y * 7.0)) * (1.0 - glass);
            col += vec3f(1.0, 0.30, 0.055) * hot * forge * power * 0.075;
        }
        // Lines of neon drawn on the walls, by night and by day: many on the worlds that live by them, elsewhere
        // one house in a hundred.
        if (id < 4 && !ship) {
            let bold = neon_world();
            let lane = floor(uv.x / 12.0);
            let h = grain3(vec3f(lane, floor(uv.y / 88.0), own.x * 511.0));
            let g = grain3(vec3f(floor(uv.y / 44.0), own.y * 377.0, 9.0));
            let house_ = select(step(fract(own.y * 23.7), mix(0.02, 0.60, bold)), f32(rack_neon(own, kind) == 2), city_style() == 2) * select(1.0, 0.0, city_style() > 6);
            // (Never thinner than a pixel, dimmer instead.)
            let wu = max(0.16, fu * 0.6);
            let wv = max(0.16, fv * 0.6);
            let up = exp(-pow((uv.x - (lane + 0.5) * 12.0) / wu, 2.0)) * 0.16 / wu * step(h.x, 0.16);
            let along = exp(-pow((fract(uv.y / 44.0) - 0.5) * 44.0 / wv, 2.0)) * 0.16 / wv * step(g.x, 0.22);
            var hue_ = select(select(u.city2.rgb, u.city.rgb, h.y < 0.5), vec3f(1.0, 0.75, 0.10), h.y > 0.90);
            var hue2 = select(u.city2.rgb, u.city.rgb, g.y < 0.5);
            if (city_style() == 2) {
                hue_ = NEONS[hue_of(i32(h.y * 8.0), own, true)];
                hue2 = NEONS[hue_of(i32(g.y * 8.0), own, true)];
                // (What such a line throws on the wall round it.)
                let near2 = vec2f((uv.x - (lane + 0.5) * 12.0) / 2.6, (fract(uv.y / 44.0) - 0.5) * 44.0 / 3.4);
                col += alb * a.g * house_ * (hue_ * step(h.x, 0.16) / (1.0 + near2.x * near2.x) + hue2 * step(g.x, 0.22) / (1.0 + near2.y * near2.y)) * night * 0.10;
            }
            col += house_ * (up * hue_ + along * hue2) * mix(0.5, 1.0, bold) * 0.75 * max(night, 0.42 * u.sun.w * bold);
        }
        if (ship && glass > 0.01) { col += glass * vec3f(1.0, 0.80, 0.50) * 0.02 * night; }
        if (city_style() == 2 && !ship) { col += rack_glow(i, nn, alb, a.g, kind, high, own, night); }
    }
    if (ship) {
        // White ahead, red behind, a line of light under the flanks; in the depths by day too. From afar
        // nothing else is left of them, strings of points that come or go.
        // (As long as `fly` in ground_city_sow.wgsl made it.)
        let long = select(speeder_long(own.y, dist), max(34.0 + 22.0 * fract(own.y * 91.0), min(0.0011 * dist, 14.0)), kind == 15);
        let x = i.model.x / long;
        let on = max(night, u.city.w * u.sun.w * 0.30 * smoothstep(60.0, 260.0, deep));
        let small_ = smoothstep(120.0, 900.0, dist);
        let big = f32(kind == 15);
        let nose = smoothstep(mix(0.44 + 0.045 * big, 0.16, small_), mix(0.475 + 0.02 * big, 0.30, small_), x) * mix(1.0, 0.45, big)
            * select(1.0, small_, kind == 14 && speeder_model(own.x) > 5);
        let tail = smoothstep(mix(0.43, 0.16, small_), mix(0.47, 0.30, small_), -x);
        let under = smoothstep(-0.3, -0.9, N.y) * (1.0 - nose - tail);
        col += on * (nose * vec3f(1.0, 0.92, 0.78) * mix(0.20, 0.34, small_) + tail * vec3f(1.0, 0.045, 0.02) * mix(0.22, 0.36, small_) + under * vec3f(0.35, 0.62, 1.0) * 0.012);
        // (Too far for its bar to be seen: all its top flashes.)
        if (kind == 14 && speeder_model(own.x) > 5) { col += speeder_flash(own, i.model.z) * small_ * smoothstep(0.2, 0.9, N.y) * (0.12 * u.sun.w + 0.5 * on); }
    }
    col = lit_by_hand(unlit, col, i);
    return vec4f(abyss_air(max(col, vec3f(0.0)), rel, dist, deep, L), far.w);
}

// The buildings alone: nothing here is ever cut out of its triangles (fs_plant does), so what stands
// behind is told apart before it is coloured.
@fragment
fn fs_house(i: PlantOut) -> @location(0) vec4f {
    let uv_x = dpdx(i.uv);
    let uv_y = dpdy(i.uv);
    let at_x = dpdx(i.at);
    let at_y = dpdy(i.at);
    turn_shade(i.pos.xy);
    return touched(house(i, uv_x, uv_y, at_x, at_y), i);
}

// The squares of the towns with trees, close by: their crowns are cut out. (Only these: to drop pixels at all costs
// a third of the time of all the houses.)
@fragment
fn fs_leafy(i: PlantOut) -> @location(0) vec4f {
    let uv_x = dpdx(i.uv);
    let uv_y = dpdy(i.uv);
    let at_x = dpdx(i.at);
    let at_y = dpdy(i.at);
    turn_shade(i.pos.xy);
    let c = house(i, uv_x, uv_y, at_x, at_y);
    if (cut_out) { discard; }
    return touched(c, i);
}

// A building that passes from one of its meshes to the next (put_up in ground_city_sow.wgsl): some of
// its pixels, and the other mesh has the rest.
@fragment
fn fs_fade(i: PlantOut) -> @location(0) vec4f {
    let uv_x = dpdx(i.uv);
    let uv_y = dpdy(i.uv);
    let at_x = dpdx(i.at);
    let at_y = dpdy(i.at);
    turn_shade(i.pos.xy);
    let code = i.look.w - 2.0;
    let step_ = floor(code);
    let next = step_ >= 100.0;
    let t = (step_ - select(0.0, 100.0, next) + 0.5) / 64.0;
    if ((turned / 6.2831853 < t) != next) { discard; }
    var one = i;
    one.look.w = fract(code) * 2.0;
    return touched(house(one, uv_x, uv_y, at_x, at_y), i);
}
