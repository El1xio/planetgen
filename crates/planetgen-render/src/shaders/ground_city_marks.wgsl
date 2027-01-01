// What is written in the town on a floor: the number of each house, once, in red stencil, high on a wall or on a roof; the name of
// a great square on its signs. The letters and the bare places of each kind of house are in one picture, the fourth of the
// grains (tools/ville/numeros.py says how it is laid out).
const LETTERS: i32 = 3;
const MARKS: i32 = 640;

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

const TENS: array<u32, 5> = array<u32, 5>(1u, 10u, 100u, 1000u, 10000u);
fn digits_of(n: u32) -> i32 { return 1 + i32(n > 9u) + i32(n > 99u) + i32(n > 999u) + i32(n > 9999u); }
fn digit(n: u32, many: i32, k: i32) -> i32 { return 26 + i32((n / TENS[clamp(many - 1 - k, 0, 4)]) % 10u); }

const STEP_: f32 = 0.84;
// A line: a letter (-1: none), a space, a number. `q`: from its left end and its foot, in heights of a capital.
fn mark_line(q: vec2f, letter: i32, n: u32, many: i32, f: f32) -> vec3f {
    let from_ = select(0.0, 1.45 * STEP_, letter >= 0);
    if (letter >= 0 && q.x < 1.2 * STEP_) { return stencil_at(letter, q - vec2f(0.5 * STEP_, 0.5), f); }
    let k = i32(floor((q.x - from_) / STEP_));
    if (k < 0 || k >= many) { return vec3f(0.0); }
    return stencil_at(digit(n, many, k), q - vec2f(from_ + (f32(k) + 0.5) * STEP_, 0.5), f);
}

// The two numbers of a place of a kind of house, 0 to 1.
fn mark_word(kind: i32, place_: i32, k: i32) -> vec2f {
    let c = round(textureLoad(grain, vec2i(place_ * 4 + k, MARKS + kind), LETTERS, 0) * 255.0);
    return (c.rb * 256.0 + c.ga) / 65535.0;
}

// The paint there is on a house: its colour, how much it hides. `label`: what `labelled` (ground_city_sow.wgsl) made of its letter
// and its number; `size`: how wide and how tall it stands over its first metres; `fp`: a pixel, metres.
fn painted_number(kind: i32, label: f32, size: vec2f, at: vec3f, n_: vec3f, fp: f32) -> vec4f {
    let code = ((u32(label * 16777216.0) & 0xfffffu) * UNSTIRRED) & 0xfffffu;
    let rank = code & 0xffffu;
    if (rank == 0u || fp > 3.5) { return vec4f(0.0); }
    let letter = i32(code >> 16u);
    let told = i32(round(mark_word(kind, 0, 3).y * 65535.0));
    if (told == 0) { return vec4f(0.0); }
    let h1 = grain3(vec3f(f32(rank) * 0.731, f32(letter) * 7.1, 3.0));
    let h2 = grain3(vec3f(f32(rank) * 1.137, f32(letter) * 3.3, 11.0));
    let which = min(i32(h1.x * f32(told >> 4u)), (told >> 4) - 1);
    let a = mark_word(kind, which, 0);
    let b = mark_word(kind, which, 1);
    let c = mark_word(kind, which, 2);
    let d = mark_word(kind, which, 3);
    let middle = vec3f((a.x - 0.5) * size.x, DECK_AT + SETTLED + a.y * size.y, (b.x - 0.5) * size.x);
    let slope = d.x * 2.0 - 1.0;
    let roof = slope > 0.9;
    let way = vec2f(cos(b.y * 6.2831853), sin(b.y * 6.2831853));
    // (Drawn taller or lower than it was made, a wall that leans does not lean as much.)
    let lie = sqrt(max(1.0 - slope * slope, 0.0));
    let out_ = select(normalize(vec3f(way.x * lie, slope * mark_word(kind, 8, 0).x * 16.0 * size.x / size.y, way.y * lie)), vec3f(0.0, 1.0, 0.0), roof);
    let rel = at - middle;
    if (dot(n_, out_) < 0.93 || abs(dot(rel, out_)) > 0.45 + 1.2 * fp) { return vec4f(0.0); }
    var up = select(normalize(vec3f(0.0, 1.0, 0.0) - out_ * out_.y), vec3f(way.x, 0.0, way.y), roof);
    var right = cross(up, out_);
    var room = vec2f(c.x * 2.0 * size.x, c.y * 2.0 * select(size.y, size.x, roof));
    if ((told_way(d.y) & 15) == 2) { let t = up; up = -right; right = t; room = room.yx; }
    var q = vec2f(dot(rel, right), dot(rel, up));
    if (any(abs(q) > room * 0.5)) { return vec4f(0.0); }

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
    let red = vec3f(0.290, 0.0065, 0.0045);
    var paint_ = vec4f(red, 0.0);
    // Worn here and there, and a mist round the letters.
    let worn = smoothstep(0.02, 0.006, fp) * 0.35 * smoothstep(0.10, 0.45, noised(at * 9.0, 1024).x) + 0.55 * smoothstep(0.22, 0.50, noised(at * 0.9 + h1 * 50.0, 1024).x);
    if (two) {
        let big = stencil_at(letter, (q - vec2f(0.84, 1.0)) * 0.5, f * 0.5);
        let small = mark_line((q - vec2f(1.90, 0.0)) / 0.86, -1, rank, many, f / 0.86);
        let bar = vec2f(1.90 + 0.06, 1.90 + 0.723 * f32(many) - 0.06);
        let e = min(min(q.x - bar.x, bar.y - q.x), min(q.y - 1.80, 1.98 - q.y));
        paint_.a = max(max(big.x, small.x), clamp(e / max(f, 0.005) + 0.5, 0.0, 1.0));
        paint_.a = max(paint_.a * (1.0 - worn), 0.10 * max(big.z, small.z));
        return paint_;
    }
    let ink = mark_line(q, letter, rank, many, f);
    paint_.a = max(ink.x * (1.0 - worn), 0.10 * ink.z);
    if (h1.y > 0.89) {
        // Painted over: an old number in white, a patch of grey that does not quite hide it, the new one.
        let old = mark_line((q - vec2f(0.34, 0.16)) / 0.84, letter, max((rank * 7u + 311u) % 9973u, 1u), min(many, 4), f / 0.84).x * 0.42 * (1.0 - worn);
        let e = min(min(q.x + 0.16, long.x + 0.10 - q.x), min(q.y + 0.18, 0.96 - q.y)) + 0.05 * noised(at * 1.7, 1024).x;
        let patch_ = 0.80 * clamp(e / max(f, 0.03) + 0.5, 0.0, 1.0);
        var col = mix(vec3f(0.50, 0.49, 0.45), vec3f(0.066, 0.070, 0.079), patch_);
        let hid = old + patch_ * (1.0 - old);
        return vec4f(mix(col, red, paint_.a), hid + paint_.a * (1.0 - hid));
    }
    return paint_;
}
fn told_way(w: f32) -> i32 { return i32(round(w * 65535.0)); }

// One face of the Lame, lit from within: the two letters, a rule, the four digits by twos. `c`: across it and up it, 0 to 1.
// (x: black, y: how evenly the light comes through.)
fn name_face(name: u32, c: vec2f, fw: vec2f) -> vec2f {
    let p = vec2f(c.x * 640.0, 1920.0 - c.y * 1920.0);
    let f = max(fw.x * 640.0, fw.y * 1920.0);
    let edge = 27.0 - min(min(p.x, 640.0 - p.x), min(p.y, 1920.0 - p.y));
    var ink = clamp((7.0 - abs(edge + 14.0)) / max(f, 1.0) + 0.5, 0.0, 1.0);
    ink = max(ink, clamp(min(9.0 - abs(p.y - 681.0), 230.0 - abs(p.x - 320.0)) / max(f, 1.0) + 0.5, 0.0, 1.0));
    let row = select(select(0, 1, p.y > 740.0), 2, p.y > 1280.0);
    let right = i32(p.x > 320.0);
    let number = name % 10000u;
    let which = select(digit(number, 4, (row - 1) * 2 + right), select(i32(name / 260000u), i32((name / 10000u) % 26u), right == 1), row == 0);
    let middle = vec2f(select(192.0, 448.0, right == 1), array<f32, 3>(365.0, 1015.0, 1545.0)[row]);
    ink = max(ink, stencil_at(which, vec2f(p.x - middle.x, middle.y - p.y) / vec2f(296.0, 430.0), f / 350.0).y);
    let v = abs(c - 0.5) * 2.0;
    return vec2f(ink, 1.0 - 0.16 * v.x * v.x * v.x - 0.16 * v.y * v.y * v.y);
}
