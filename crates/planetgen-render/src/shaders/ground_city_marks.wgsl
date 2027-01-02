// What is written in the town on a floor: the number of each house, once, in red stencil, high on a wall or on a roof; the name of
// a great square on its signs. The letters and the bare places of each kind of house are in one picture, the fourth of the
// grains (tools/ville/numeros.py says how it is laid out).
const LETTERS: i32 = 3;
const MARKS: i32 = 640;
// The whole blocks (`is_isle` of flora_city.rs): which of their houses are marked over each 3 m, four at most, and a row for each
// block of where.
const ISLE_CELLS: i32 = 800;
const ISLE_MARKS: i32 = 880;

// How much of a pixel a letter covers. `p`: from its middle, in parts of a capital's height, up; `f`: a pixel, in the same.
// (x: the stencil, y: the whole letter; z: how near, for the mist of the spray.)
fn stencil_at(which: i32, p: vec2f, f: f32) -> vec3f {
    let q = vec2f(p.x, -p.y) * 0.75 + 0.5;
    if (any(q < vec2f(0.0)) || any(q > vec2f(1.0)) || which < 0) { return vec3f(0.0); }
    let wide = max(f * 96.0, 0.5);
    let at = (vec2f(f32(which & 7), f32(which >> 3u)) + clamp(q, vec2f(0.03), vec2f(0.97))) / 8.0;
    let d = (textureSampleLevel(grain, soft, at, LETTERS, clamp(log2(wide), 0.0, 3.0)).rg - 0.5) * 24.0;
    return vec3f(clamp(d / wide + 0.5, vec2f(0.0), vec2f(1.0)), smoothstep(-11.0, 0.0, d.x));
}

const TENS: array<u32, 6> = array<u32, 6>(1u, 10u, 100u, 1000u, 10000u, 100000u);
fn digits_of(n: u32) -> i32 { return 1 + i32(n > 9u) + i32(n > 99u) + i32(n > 999u) + i32(n > 9999u) + i32(n > 99999u); }
fn digit(n: u32, many: i32, k: i32) -> i32 { return 26 + i32((n / TENS[clamp(many - 1 - k, 0, 5)]) % 10u); }

const STEP_: f32 = 0.84;
// A line: a letter (-1: none), a space, a number. `q`: from its left end and its foot, in heights of a capital.
fn mark_line(q: vec2f, letter: i32, n: u32, many: i32, f: f32) -> vec3f {
    let from_ = select(0.0, 1.45 * STEP_, letter >= 0);
    if (letter >= 0 && q.x < 1.2 * STEP_) { return stencil_at(letter, q - vec2f(0.5 * STEP_, 0.5), f); }
    let k = i32(floor((q.x - from_) / STEP_));
    if (k < 0 || k >= many) { return vec3f(0.0); }
    return stencil_at(digit(n, many, k), q - vec2f(from_ + (f32(k) + 0.5) * STEP_, 0.5), f);
}

// The two numbers of a place, 0 to 1. `row`: that of a kind of house or of a whole block.
fn mark_word(row: i32, place_: i32, k: i32) -> vec2f {
    let c = round(textureLoad(grain, vec2i(place_ * 4 + k, row), LETTERS, 0) * 255.0);
    return (c.rb * 256.0 + c.ga) / 65535.0;
}

// Where a point is on a place, from its middle, and how large that is; no room: it is not on it. `foot`: from how high the heights
// are told; `size`: what the numbers are parts of; `lean`: how much less a wall leans than it was made.
struct Spot { q: vec2f, room: vec2f }
fn spot_of(row: i32, which: i32, foot: f32, size: vec2f, lean: f32, at: vec3f, n_: vec3f, fp: f32) -> Spot {
    let none = Spot(vec2f(0.0), vec2f(0.0));
    let a = mark_word(row, which, 0);
    let b = mark_word(row, which, 1);
    let c = mark_word(row, which, 2);
    let d = mark_word(row, which, 3);
    let middle = vec3f((a.x - 0.5) * size.x, foot + a.y * size.y, (b.x - 0.5) * size.x);
    let slope = d.x * 2.0 - 1.0;
    let roof = slope > 0.9;
    let way = vec2f(cos(b.y * 6.2831853), sin(b.y * 6.2831853));
    // (Drawn taller or lower than it was made, a wall that leans does not lean as much.)
    let lie = sqrt(max(1.0 - slope * slope, 0.0));
    let out_ = select(normalize(vec3f(way.x * lie, slope * lean, way.y * lie)), vec3f(0.0, 1.0, 0.0), roof);
    let rel = at - middle;
    if (dot(n_, out_) < 0.93 || abs(dot(rel, out_)) > 0.45 + 1.2 * fp) { return none; }
    var up = select(normalize(vec3f(0.0, 1.0, 0.0) - out_ * out_.y), vec3f(way.x, 0.0, way.y), roof);
    var right = cross(up, out_);
    var room = vec2f(c.x * 2.0 * size.x, c.y * 2.0 * select(size.y, size.x, roof));
    if ((told_way(d.y) & 15) == 2) { let t = up; up = -right; right = t; room = room.yx; }
    let q = vec2f(dot(rel, right), dot(rel, up));
    if (any(abs(q) > room * 0.5)) { return none; }
    return Spot(q, room);
}

// The paint there is on a house (in a whole block, on that of its houses which is there: its number is so much after the first): its colour, how much it hides. `label`: what `labelled` (ground_city_sow.wgsl) made of its letter
// and its number; `size`: how wide and how tall it stands over its first metres; `fp`: a pixel, metres.
fn painted_number(kind: i32, label: f32, size: vec2f, at: vec3f, n_: vec3f, fp: f32) -> vec4f {
    let block = kind > 134 && kind < 147;
    let told_ = u32(label * 16777216.0);
    let code = select(((told_ & 0xfffffu) * UNSTIRRED) & 0xfffffu, (told_ * UNSTIRRED_BLOCK) & 0xffffffu, block);
    var rank = code & select(0xffffu, 0xfffffu, block);
    if (rank == 0u || fp > 3.5) { return vec4f(0.0); }
    let letter = i32(code >> select(16u, 20u, block));
    var spot = Spot(vec2f(0.0), vec2f(0.0));
    var told = 0;
    if (block) {
        let cell = clamp(vec2i(floor(at.xz / 3.0)) + 40, vec2i(0), vec2i(79));
        let there = round(textureLoad(grain, vec2i((kind - 135) * 80, ISLE_CELLS) + cell, LETTERS, 0) * 255.0);
        for (var k = 0; k < 4 && there[k] > 0.5 && spot.room.x == 0.0; k++) {
            spot = spot_of(ISLE_MARKS + kind - 135, i32(there[k]) - 1, 0.0, vec2f(240.0), 1.0, at, n_, fp);
            if (spot.room.x > 0.0) { rank += u32(there[k]) - 1u; }
        }
        if (spot.room.x == 0.0) { return vec4f(0.0); }
    } else {
        told = told_way(mark_word(MARKS + kind, 0, 3).y);
        if (told == 0) { return vec4f(0.0); }
    }
    let h1 = grain3(vec3f(f32(rank) * 0.731, f32(letter) * 7.1, 3.0));
    let h2 = grain3(vec3f(f32(rank) * 1.137, f32(letter) * 3.3, 11.0));
    if (told > 0) {
        let which = min(i32(h1.x * f32(told >> 4u)), (told >> 4) - 1);
        spot = spot_of(MARKS + kind, which, DECK_AT + SETTLED, size, mark_word(MARKS + kind, 8, 0).x * 16.0 * size.x / size.y, at, n_, fp);
        if (spot.room.x == 0.0) { return vec4f(0.0); }
    }
    let room = spot.room;
    var q = spot.q;

    // On one line, or the letter tall before the number and a bar: one in eight, and where the place asks for it.
    let many = digits_of(rank);
    let long = vec2f(STEP_ * (1.45 + f32(many)), 1.90 + 0.723 * f32(many));
    let fits = vec2f(min(room.y, room.x / long.x), min(room.y * 0.5, room.x / long.y));
    let two = h1.y < 0.13 || fits.y > 1.4 * fits.x;
    let fit = select(fits.x, fits.y, two);
    // (Half as tall as the place would bear: the user's wish.)
    let high = clamp(0.5 * fit, min(fit, 2.2), 14.0);
    let box_ = select(vec2f(long.x, 1.0), vec2f(long.y, 2.0), two) * high;
    q = (q - (h2.xy - 0.5) * 0.6 * (room - box_) + 0.5 * box_) / high;
    let f = fp / high;
    // (An orange yellow, dulled: a bright red cried out.)
    var paint_ = vec4f(0.235, 0.105, 0.012, 0.0);
    // (One in four is laid on thick, the others let more or less of the wall through.)
    let thick = mix(1.0, 0.22, smoothstep(0.15, 0.9, h2.z));
    // Worn here and there, and a mist round the letters.
    let worn = smoothstep(0.02, 0.006, fp) * 0.35 * smoothstep(0.10, 0.45, noised(at * 9.0, 1024).x) + 0.55 * smoothstep(0.22, 0.50, noised(at * 0.9 + h1 * 50.0, 1024).x);
    if (two) {
        let big = stencil_at(letter, (q - vec2f(0.84, 1.0)) * 0.5, f * 0.5);
        let small = mark_line((q - vec2f(1.90, 0.0)) / 0.86, -1, rank, many, f / 0.86);
        let bar = vec2f(1.90 + 0.06, 1.90 + 0.723 * f32(many) - 0.06);
        let e = min(min(q.x - bar.x, bar.y - q.x), min(q.y - 1.80, 1.98 - q.y));
        paint_.a = max(max(big.x, small.x), clamp(e / max(f, 0.005) + 0.5, 0.0, 1.0));
        paint_.a = max(paint_.a * (1.0 - worn), 0.10 * max(big.z, small.z)) * thick;
        return paint_;
    }
    let ink = mark_line(q, letter, rank, many, f);
    paint_.a = max(ink.x * (1.0 - worn), 0.10 * ink.z) * thick;
    return paint_;
}
fn told_way(w: f32) -> i32 { return i32(round(w * 65535.0)); }
