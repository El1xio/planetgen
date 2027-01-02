// The city worlds seen from their streets: the plan. Blocks of 16 cells a side (the cells of the
// plants, 7 metres each at the middle of a face of the planet's cube), streets between them, four
// lots to a block. The fields from orbit say where it is built and what colours it has; what
// stands on each lot is drawn from its number, so that it is the same whenever one comes back.

fn urban() -> bool { return true; }

// Which model a speeder is (flora_city.rs: MODELS), from its own number: the first, a van, a bike, a limousine, a racer,
// a catamaran; seldom a patrol car (6) or an ambulance (7).
fn speeder_model(own: f32) -> i32 {
    let x = fract(own * 61.0);
    return i32(x > 0.22) + i32(x > 0.38) + i32(x > 0.53) + i32(x > 0.67) + i32(x > 0.81) + i32(x > 0.94) + i32(x > 0.975);
}

// Whether there is a city there, 0 to 1: everywhere on a world built over, on dry land on the others,
// and where the fields have their lights on those with countries left between the towns. `own`: a
// number of what stands there, the outskirts fray out.
fn built_at(q: vec2f, own: f32) -> f32 {
    if (G.lot_b.w > 0.5) { return 1.0; }
    let soil = soil_at(q, 500.0);
    let dry_ = 1.0 - smoothstep(0.12, 0.40, soil.mat.x);
    if (G.lot_b.w > -0.5) { return dry_; }
    return dry_ * smoothstep(0.010, 0.030, soil.mat.y * (0.6 + 0.8 * own));
}

// Whether a canyon of the great rings and axes goes through there, 0 to 1.
fn cleft_at(q: vec2f, fp: f32) -> f32 {
    giant_fp = max(fp, 1.0);
    let pit = giants_at(dir_at(q), G.t1.w, G.lot_b.w).x;
    giant_fp = 60.0;
    return pit;
}

// Walls and roofs (city_looks.rs): tone, shade, roughness, glass; then slope, metal, which window.
@group(1) @binding(10) var walls: texture_2d_array<f32>;
@group(1) @binding(11) var slopes: texture_2d_array<f32>;
// Their grain from a step away, 2 m a side (stone, concrete, metal): slope, tone, roughness, about a half.
@group(1) @binding(12) var grain: texture_2d_array<f32>;

const BLOCK: i32 = 16;

// How far under their foot the buildings of a city go down, metres (town.rs), and the ground with them:
// no street shows its floor.
const ABYSS: f32 = 4000.0;

// How far the ground is let down there: not by the edge of a town, nor where its streets are too
// small to look into (from high up it is back before the last blocks go, or their walls would show).
fn sunk(q: vec2f) -> f32 {
    let far = (1.0 - smoothstep(19000.0, 30000.0, distance(q, G.eye.xz)));
    if (far <= 0.0) { return 0.0; }
    // (All at once behind the first row of houses, as a wall: a long slope would be neither town nor country.)
    // (Less steep far off, where the mesh is too coarse for it: it would stand in teeth.)
    let wide = smoothstep(1200.0, 7000.0, max(distance(q, G.eye.xz), G.eye.w));
    return ABYSS * far * smoothstep(0.56, mix(0.68, 1.0, wide), built_at(q, 0.5));
}

// Cell under the point q of the tangent plane, counted from the face's own origin: whole, then the rest.
struct At { cell: vec2<i32>, f: vec2f }
fn cell_at(q: vec2f) -> At {
    let v = vec3f(q, 1.0);
    let c = vec2f(dot(G.lot_a.xyz, v), dot(G.lot_b.xyz, v)) / dot(G.lot_c.xyz, v);
    let i = floor(c);
    return At(G.cell.xy + vec2<i32>(i), c - i);
}
// Side of a cell here, metres.
fn cell_side() -> f32 { return 7.0 * sqrt(G.cell_c.w); }

fn lot_hash(c: vec2<i32>, salt: u32) -> vec4f {
    var v = vec4u(bitcast<u32>(c.x), bitcast<u32>(c.y), u32(G.cell.w), salt);
    v = v * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}

// What a block is: 0 built, 1 a square.
fn block_kind(b: vec2<i32>) -> i32 { return select(0, 1, lot_hash(b, 501u).x < 0.035); }

// Where in its block a point is: distance to the middle of the nearest street along each axis, cells.
fn to_street(a: At) -> vec2f {
    let m = vec2f(((a.cell % BLOCK) + BLOCK) % BLOCK) + a.f;
    return min(m, f32(BLOCK) - m);
}

fn block_of(c: vec2<i32>) -> vec2<i32> { return vec2<i32>(floor(vec2f(c) / f32(BLOCK))); }

// No grass here.
fn city_make(q: vec2f) -> vec4f { return vec4f(0.0); }
fn city_lawn(lp: vec3f) -> vec3f { return vec3f(0.1); }

// A world built over from pole to pole has no sea: its lowest streets lie just above it.
fn city_floor(h: f32) -> f32 { return select(h, max(h, 2.0 / G.up.w), G.lot_b.w > 0.5); }

// How it is built (flora_city::Style): 0 the cleft, 1 carried (raw concrete), 3 the yards.
fn city_style() -> i32 { return i32(G.lot_c.w * 0.25); }

// The town on one floor (10; town/plan/floored.rs): its houses stand on it, not down in the streets.
fn floored() -> bool { return city_style() == 10; }
// How much of what the plan says a house is tall lies under its foot (flora_city::is_raised), metres.
fn on_deck(kind: i32) -> f32 {
    let house = kind < 14 || kind == 21 || (kind > 23 && kind < 88) || (kind > 94 && kind < 107);
    return select(0.0, 90.0, house && floored());
}

// The sign at the corners of a great square. (`LAME` in town/plan/floored.rs.)
const LAME: i32 = 128;
// The one that hovers over the avenues. (`FLYER` there.)
const FLYER: i32 = 122;
// The dice of a house there hold its letter (its quarter's, A to P) and its number: sixteen shades of chance over twenty bits stirred
// so that two neighbours have nothing in common. (`painted_number` takes them apart: STIRRED x UNSTIRRED is one more than a multiple of 2^20.)
const STIRRED: u32 = 648053u;
const UNSTIRRED: u32 = 759005u;
fn labelled(letter: u32, number: u32, chance: f32) -> f32 {
    return f32((u32(chance * 16.0) << 20u) | ((((letter << 16u) | number) * STIRRED) & 0xfffffu)) / 16777216.0;
}
// A whole block comes after the houses and holds a hundred numbers: twenty bits for the first of them, none for chance.
const UNSTIRRED_BLOCK: u32 = 3904733u;
fn block_labelled(letter: u32, number: u32) -> f32 {
    return f32((((letter << 20u) | number) * STIRRED) & 0xffffffu) / 16777216.0;
}

// How high the town goes there, 0 to 1: a few hearts of towers in a sea of houses.
fn heart(p: vec3f) -> f32 {
    let w = 0.75 * wave_at(p + 401.0, 4096.0).x + 0.45 * wave_at(p + 77.0, 1024.0).x + 0.6 * wave_at(p + 19.0, 16384.0).x;
    return smoothstep(-0.18, 0.62, w + 0.25 * (G.lot_c.w - 4.0 * f32(city_style()) - 0.5));
}

fn city_night() -> f32 { return u.city.w * max(1.0 - smoothstep(-0.10, 0.16, G.sun.y), u.city2.w) * u.sun.w; }

// 0 where one can stand: on a square, away from its edge. 1 in a canyon or a building.
fn city_shut(q: vec2f) -> f32 {
    let a = cell_at(q);
    let s = to_street(a);
    return select(1.0, 0.0, block_kind(block_of(a.cell)) == 1 && min(s.x, s.y) > 2.0);
}

// ---------------------------------------------------------------- the abyss

fn ember_at(deep: f32) -> vec3f { return ember_of(city_style(), deep); }
// How strong the lamps down there are to the eye: it is never day.
fn lower_lights() -> f32 { return u.city.w * u.sun.w * mix(0.75, 1.0, smoothstep(0.16, -0.10, G.sun.y)); }

// The glow that wells up from the lowest quarters (city_tint.wgsl): of the mist, and of the walls it lights.
fn eye_of_day() -> f32 { return smoothstep(-0.10, 0.20, G.sun.y); }
fn welling() -> f32 { return mix(WELL_NIGHT, WELL_DAY, eye_of_day()) * unseen_lamps(); }
// (Under the town on a floor there is nothing but what one sees shine: no glow of lamps nobody finds.)
fn unseen_lamps() -> f32 { return select(1.0, 0.0, floored()); }
fn wall_welling(deep: f32) -> f32 { return 4.5 * welling() * smoothstep(20.0, 500.0, deep) * exp(-deep / 2600.0); }
fn well_hue(deep: f32) -> vec3f { return well_of(city_style(), deep); }
// (The same in the mist seen from kilometres away, at its simplest: its mean on the way down.)
fn afar_welling(deep: f32) -> f32 { return 0.6 * welling() * smoothstep(150.0, 1400.0, deep) * exp(-deep / 3200.0); }

// ---------------------------------------------------------------- the light of the town on itself, by night

// (city_tint.wgsl)
fn town_fill(up_: f32) -> vec3f { return fill_of(city_style(), up_); }

// Where along its step each pixel looks into the mist (set from `turned`, ground_shade.wgsl).
var<private> mist_at: f32 = 0.5;

// Mist from the deck down to a depth, on a plumb line: next to none at first, then thicker and thicker.
fn mist_to(d: f32) -> f32 { return d * (0.00016 + 4.6e-10 * d * d); }
fn mist_in(d: f32) -> f32 { return 0.00016 + 1.38e-9 * d * d; }

// Nets of beams and platforms across the void, one under the other, for as long as the mist lets
// them be seen: x how much is there, y lamps on it. `q`: metres on the plane, `f`: of a pixel.
fn net_at(q0: vec2f, j: i32, f: f32) -> vec2f {
    let turn = 0.55 + 1.9 * f32(j);
    let c = vec2f(cos(turn), sin(turn));
    let q = vec2f(c.x * q0.x + c.y * q0.y, c.x * q0.y - c.y * q0.x);
    let cell = 150.0 + 40.0 * f32(j);
    var out = vec2f(0.0);
    for (var k = 0; k < 2; k++) {
        let p = select(q, q.yx, k == 1);
        let i = floor(p / cell);
        // A beam to each lane, now here, now not, each of its own width.
        let h = lot_hash(vec2<i32>(i32(i.y), i32(floor(p.x / (cell * 3.0))) + 71 * k), 811u + u32(j));
        if (h.x > 0.42) { continue; }
        let w = 3.0 + 9.0 * h.y * h.y;
        let e = abs(p.y - (i.y + 0.25 + 0.5 * h.z) * cell);
        out.x = max(out.x, clamp((w - e) / max(f, 0.6) + 0.5, 0.0, 1.0) * min(2.0 * w / max(f, 0.1), 1.0));
        // Lamps along it: as bright a point, however small it gets.
        let s = p.x / 26.0 + h.w;
        let g = lot_hash(vec2<i32>(i32(floor(s)), i32(i.y)), 823u + u32(j + 7 * k));
        let r = max(f * 0.75, 0.9);
        let to = vec2f((fract(s) - 0.5) * 26.0, e - w * 0.7) / r;
        out.y += step(g.x, 0.42) * (0.3 + 1.7 * g.y * g.y) * exp(-dot(to, to)) / (r * r);
    }
    return out;
}

// What lies between the eye and a point `deep` metres under the deck, `rel` from the eye: a mist
// without a floor. Dim and brown-blue where some day is left; lower down lit from place to place,
// in pools and in shafts, by quarters one never sees; whole districts dark. What crosses it grows
// fainter level by level.
fn abyss_air(col: vec3f, rel: vec3f, dist: f32, deep: f32, L: Light) -> vec3f {
    let eye = -G.eye.w;
    if (max(deep, eye) <= 0.0) { return col; }
    let fall = deep - eye;
    // The part of the way that lies under the deck; past 3400 metres nothing gets through.
    var t0 = 0.0;
    var t1 = 1.0;
    if (abs(fall) > 1.0) {
        let up_ = clamp(-eye / fall, 0.0, 1.0);
        let end_ = clamp((3400.0 - eye) / fall, 0.0, 1.0);
        if (fall > 0.0) { t0 = up_; t1 = end_; } else { t1 = up_; }
    }
    let lamps = lower_lights();
    let sky = (L.sky + L.sun * 0.05 * max(G.sun.y, 0.0)) * vec3f(0.92, 0.98, 1.05);
    // (Seen with day in one's eyes, ember is but a warm brown.)
    let pale = mix(vec3f(1.0), vec3f(0.70, 0.95, 1.5), 0.6 * eye_of_day());
    let well = welling();
    var nets = array<f32, 6>(760.0, 1060.0, 1400.0, 1780.0, 2200.0, 2660.0);
    let steps = select(3, 8, deep > 420.0);
    let on = G.base.xyz + to_fixed(vec3f(G.eye.x, 0.0, G.eye.z));
    var left = 1.0;
    var out = vec3f(0.0);
    var net = 0;
    var from_ = t0;
    for (var i = 0; i < steps; i++) {
        let to = mix(t0, t1, f32(i + 1) / f32(steps));
        let a = eye + fall * from_;
        let b = eye + fall * to;
        var tau = 0.0;
        if (abs(fall) > 20.0) { tau = abs(mist_to(b) - mist_to(a)) * dist / abs(fall); } else { tau = mist_in(max(a, 0.0)) * dist * (to - from_); }
        // The nets it goes through on the way.
        if (fall > 0.0 && dist < 9000.0) {
            for (; net < 6; net++) {
                let z = nets[net];
                if (z > b) { break; }
                if (z < a) { continue; }
                let t = (z - eye) / fall;
                let q = G.eye.xz + rel.xz * t;
                let p = G.base.xyz + to_fixed(vec3f(q.x, 0.0, q.y));
                let w = abs(G.up.xyz);
                let n = net_at(select(select(p.xy, p.yz, w.x > w.z), p.xz, w.y > max(w.x, w.z)), net, dist * t * u.screen.z);
                let here = left * exp(-abs(mist_to(z) - mist_to(a)) * dist / abs(fall));
                let dark = sky * 0.010 * exp(-z / 420.0) + ember_at(z) * pale * lamps * 0.00030 * unseen_lamps();
                out += here * (n.x * dark + min(n.y, 1.6) * ember_at(z) * lamps * 0.35 * exp(-z / 1500.0));
                left *= 1.0 - 0.9 * n.x;
            }
        }
        let through = exp(-tau);
        if (tau > 0.0005) {
            let t = mix(from_, to, mist_at);
            let d = max(eye + fall * t, 0.0);
            let at = on + to_fixed(vec3f(rel.x, 0.0, rel.z) * t);
            // Pools, the size of a quarter; and drawn out upwards, shafts between the walls.
            let big = textureSampleLevel(fluff, soft, (at - G.up.xyz * d) / 8192.0, 0.0).r;
            let spot = textureSampleLevel(fluff, soft, (at - G.up.xyz * d * 0.45) / 4096.0 + 0.31 + vec3f(0.00012 * u.cam.w), 0.0).g;
            let pool = smoothstep(0.50, 0.86, spot) * smoothstep(0.40, 0.62, big);
            let glow = (0.00016 + 0.034 * pool * pool) * smoothstep(120.0, 700.0, d) * exp(-d / 2100.0);
            // (Everywhere a little, more over the busy quarters.)
            let fine = textureSampleLevel(fluff, soft, (at - G.up.xyz * d * 0.45) / 1300.0 + 0.67, 0.0).g;
            let up_ = well * (0.22 + 0.5 * smoothstep(0.30, 0.70, spot) + 1.3 * smoothstep(0.42, 0.85, fine) * smoothstep(0.30, 0.65, big + 0.3 * spot)) * smoothstep(150.0, 1100.0, d) * exp(-d / 3200.0);
            let source = sky * vec3f(1.05, 0.98, 0.92) * 0.070 * exp(-d / 230.0) + lamps * (ember_at(d) * pale * glow * unseen_lamps() + well_hue(d) * up_);
            out += left * (1.0 - through) * source;
        }
        left *= through;
        from_ = to;
    }
    // (What the light of the last metres would show is a floor: none is shown.)
    return out + col * left * smoothstep(3900.0, 3000.0, deep);
}
