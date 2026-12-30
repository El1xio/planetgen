// ---------------------------------------------------------------- the racks
// Dwellings hung in trays between pylons, painted long ago in four colours, and all that shines on them:
// signs in Japanese over small shops, screens with their ads, lines of light along the edges.

const NEONS: array<vec3f, 4> = array<vec3f, 4>(vec3f(1.0, 0.035, 0.36), vec3f(0.035, 0.70, 1.0), vec3f(1.0, 0.56, 0.025), vec3f(1.0, 0.065, 0.025));

// How much neon a house has: 0 none at all, as most; 1 one or two of its signs; 2 all of it. So few that one looks at
// them. (A square always has some: it is where people go to see them.)
fn rack_neon(own: vec2f, kind: i32) -> i32 {
    let h = fract(own.x * 43.7 + own.y * 91.3);
    if (kind == 20) { return select(1, 2, h > 0.70); }
    return select(select(0, 1, h > 0.82), 2, h > 0.96);
}
// Whether one of its signs is lit (`code`: neon_sign). A stall always is, that is a room.
fn rack_shines(code: i32, own: vec2f, neon: i32) -> bool {
    if (code / 17 >= 4) { return true; }
    if (neon == 0) { return false; }
    // (Where a house pays for its light, all its screens run.)
    if (code / 17 == 3) { return true; }
    let h = fract(f32(code) * 0.618 + own.x * 17.0);
    if (neon == 1) { return (code >= 17) && (h < 0.40); }
    return h < 0.60;
}
// One that is not: a pipe, a painted board with its letters, a dark pane.
fn rack_unlit(i: PlantOut, N: vec3f, v: vec3f, code: i32, own: vec2f, fw: vec2f, L: Light) -> vec3f {
    let what = code / 17;
    let which = code % 17;
    var alb = vec3f(0.052, 0.053, 0.060);
    var pane = 0.0;
    if (what == 1 || what == 2) {
        alb = mix(vec3f(0.075), rack_paint(fract(own.x * 31.0 + f32(which) * 0.37)), 0.75) * 0.75;
        let f = max(max(fw.x, fw.y), 1e-4);
        let ink = clamp(letter_at(i.uv, which, own, false, f) / f + 0.5, 0.0, 1.0);
        alb = mix(alb, vec3f(0.36, 0.33, 0.28), mix(0.17, ink, smoothstep(1.4, 0.45, f)) * 0.8);
    } else if (what == 3) {
        // (The same ads, printed: they turn, and do not shine.)
        alb = ad_at(i.uv, which, own, false, fw) * 0.42;
    } else if (which == 16) {
        alb = vec3f(0.012, 0.014, 0.018);
        pane = 1.0;
    }
    var c = alb * around(N, L) * 0.8;
    let nl = dot(N, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5) { c += alb / PI * L.sun * nl * i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N); }
    if (pane > 0.0) { c += city_seen(reflect(-v, N), L, 0.15) * (0.05 + 0.95 * pow(1.0 - clamp(dot(N, v), 0.02, 1.0), 5.0)) * 0.7; }
    return c;
}

// The paint of a district and of a house (`tone`: the numbers of its district).
fn rack_paint(h: f32) -> vec3f {
    if (h < 0.22) { return vec3f(0.045, 0.165, 0.170); }
    if (h < 0.42) { return vec3f(0.330, 0.105, 0.040); }
    if (h < 0.66) { return vec3f(0.330, 0.295, 0.235); }
    if (h < 0.80) { return vec3f(0.185, 0.042, 0.080); }
    return vec3f(0.105, 0.115, 0.140);
}
fn rack_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let worn = 0.80 + 0.40 * fract(own.y * 5.3);
    let concrete = mix(vec3f(0.168, 0.160, 0.158), vec3f(0.118, 0.120, 0.132), h) * worn;
    let steel = vec3f(0.050, 0.052, 0.062) * worn;
    // (Most houses of a district are of its colour.)
    let paint = rack_paint(select(fract(tone.x * 5.0 + 0.3 * tone.y), fract(own.x * 17.3), h > 0.55)) * (0.85 + 0.3 * worn);
    let bare = vec3f(0.24, 0.23, 0.235);
    var alb = concrete;
    switch (id) {
        case 0: { alb = concrete * 0.92; }
        case 1: { alb = mix(concrete, paint, 0.62); }
        case 2: { alb = mix(concrete, paint, 0.45); }
        case 3: { alb = mix(steel, concrete, 0.45); }
        case 4: { alb = racks_roof(own, tone.xy); }
        case 5: { alb = vec3f(0.062, 0.062, 0.068); }
        case 6: { alb = rack_paint(fract(own.y * 19.7 + 0.3 * tone.y)) * (0.80 + 0.35 * worn); }
        case 7: { alb = steel * 0.9; }
        case 8: { alb = mix(steel, bare * 0.45, 0.4); }
        case 9: { alb = mix(steel, concrete, 0.25); }
        default: {}
    }
    return Made(concrete, steel, bare, alb, 0.0);
}

// Warm rooms for the most part, some white, hardly any of a colour.
fn rack_window(h: f32) -> vec3f {
    if (h < 0.55) { return vec3f(1.0, 0.66, 0.34); }
    if (h < 0.83) { return vec3f(1.0, 0.84, 0.62); }
    if (h < 0.960) { return vec3f(0.62, 0.86, 1.0); }
    if (h < 0.982) { return vec3f(1.0, 0.20, 0.52); }
    return vec3f(0.16, 0.90, 0.86);
}
// Few sleep, and hardly anybody by the streets.
fn rack_lights(id: i32, own: vec2f, high: f32) -> vec2f {
    let h = fract(own.y * 7.9 + own.x * 3.3);
    let awake = select(select(0.17, 0.46, h > 0.82), 0.035, h < 0.34);
    let low = mix(0.80, 1.7, smoothstep(DECK_AT + 60.0, DECK_AT - 60.0, high)) * mix(1.0, 1.25, smoothstep(250.0, 700.0, high));
    if (id == 9) { return vec2f(0.75, 0.30); }
    if (id == 4) { return vec2f(0.34, 0.13); }
    if (id == 5) { return vec2f(0.0, 0.0); }
    if (id == 8) { return vec2f(0.20, 0.12); }
    return vec2f(min(awake * low, 0.95), 0.15);
}

// One letter of theirs, in a cell one wide and one high: strokes on both sides of a line that runs through
// them all, some joined at their ends. (Never strokes hung from one side: that makes letters of ours.) How far a
// point is from the nearest, in cells.
fn letter(p: vec2f, h: vec3f) -> f32 {
    let q = p - 0.5;
    var d = abs(q.y);
    let bits = u32(h.x * 4095.0);
    let more = u32(h.y * 255.0);
    for (var k = 0; k < 3; k++) {
        let x = f32(k - 1) * 0.29;
        // (Each goes up, down, or through.)
        let way = (bits >> u32(3 * k)) & 7u;
        let up = array<f32, 8>(0.0, 0.37, 0.20, 0.37, 0.37, 0.0, 0.20, 0.37)[way];
        let down = array<f32, 8>(0.0, 0.20, 0.37, 0.37, 0.0, 0.37, 0.20, 0.37)[way];
        d = min(d, length(vec2f(q.x - x, max(max(q.y - up, -down - q.y), 0.0))));
        if (k < 2) {
            let to = max(abs(q.x - x - 0.145) - 0.145, 0.0);
            if (((more >> u32(k)) & 1u) == 1u) { d = min(d, length(vec2f(to, q.y - 0.37))); }
            if (((more >> u32(k + 2)) & 1u) == 1u) { d = min(d, length(vec2f(to, q.y + 0.37))); }
        }
    }
    // A point beside it, now and then.
    if (h.z > 0.55) { d = min(d, max(length(q - vec2f(0.29, select(0.20, -0.20, h.z > 0.78))) - 0.03, 0.0)); }
    return d;
}

// Which colour a sign has: as its number says, and not the same on two houses.
fn hue_of(which: i32, own: vec2f, fixed_: bool) -> i32 {
    return array<i32, 8>(0, 1, 0, 2, 1, 3, 0, 1)[(which + select(i32(own.x * 8.0), 0, fixed_)) & 7];
}

// How far inside a stroke of its Japanese letter a point of a sign is, in letters. `c` counts them, 64 more for each
// letter the sign has (signs.rs): words of one to four, a blank between. Those from 8 on read from above to below.
fn letter_at(c: vec2f, which: i32, own: vec2f, fixed_: bool, f: f32) -> f32 {
    let tall = which >= 8;
    let along = select(c.x, c.y, tall);
    let n = i32(along / 64.0);
    let at = vec2i(floor(select(vec2f(c.x - 64.0 * f32(n), c.y), vec2f(c.x, c.y - 64.0 * f32(n)), tall)));
    let k = clamp(select(at.x, n - 1 - at.y, tall), 0, max(n - 1, 0));
    let line = select(at.y, at.x, tall);
    let long = min(n - k / 5 * 5, 4);
    if (k % 5 >= long) { return -1.0; }
    let h = grain3(vec3f(f32(k / 5), f32(line), f32(which) * 7.0 + floor(own.x * 61.0) * select(1.0, 0.0, fixed_))).x;
    let glyph = (WORDS[(long - 1) * 8 + min(i32(h * 8.0), 7)] >> u32(8 * (k % 5))) & 255u;
    var p = clamp(fract(c), vec2f(0.02), vec2f(0.98));
    if (tall && glyph == LONG_STROKE) { p = vec2f(1.0 - p.y, p.x); }
    let q = (vec2f(f32(glyph % 8u), f32(glyph / 8u)) + p) / 8.0;
    return (textureSampleLevel(grain, soft, q, 3, clamp(log2(f * 128.0), 0.0, 5.0)).r - 0.5) * 0.25;
}

// The ads of a screen, two or three in turn. Its uv count ads (signs.rs); `which`: + 4 a long band where they go by
// without end, + 8 those that stand.
fn ad_at(c: vec2f, which: i32, own: vec2f, fixed_: bool, fw: vec2f) -> vec3f {
    let h = grain3(vec3f(f32(which) + 0.5, select(floor(own * 61.0), vec2f(3.0, 8.0), fixed_)));
    let many = select(2, 3, h.x > 0.35);
    let stands = which >= 8;
    let t = u.cam.w + 60.0 * h.y;
    var x = select(c.x, -c.y, stands);
    var turn_: i32;
    if ((which & 4) != 0) {
        x += t * 0.07;
        turn_ = i32(floor(x));
        x = fract(x);
    } else {
        // Seven seconds each, then the next one pushes it away. (None is wider than one and a half: no seam at rest.)
        if (stands) { x += 1.0; }
        turn_ = i32(floor(t / 7.0));
        x += 1.5 * smoothstep(6.1, 7.0, t - 7.0 * floor(t / 7.0));
        if (x > 1.25) { x -= 1.5; turn_ += 1; }
    }
    let n = (i32(h.z * 11.99) + 5 * (turn_ % many)) % 12;
    let sheet = select(vec2f(2.0, 3.0), vec2f(3.0, 2.0), stands);
    let lod = clamp(log2(max(fw.x / sheet.x, fw.y / sheet.y) * 1024.0) - 0.4, 0.0, 5.0);
    let rim = 0.5 * exp2(ceil(lod)) / 1024.0 * sheet;
    let p = clamp(select(vec2f(x, c.y), vec2f(c.x, 1.0 - x), stands), rim, 1.0 - rim);
    let k = n % 6;
    let q = (vec2f(f32(k % i32(sheet.x)), f32(k / i32(sheet.x))) + p) / sheet;
    return pow(textureSampleLevel(grain, soft, q, 4 + n / 6 + select(0, 2, stands), lod).rgb, vec3f(2.2));
}

// All that shines (matter 42). The generator says which it is (atelier.py, `signs`): 17 numbers to each of 0 a
// tube, 1 letters of light, 2 dark letters on a lit sheet, 3 a screen, 4 the inside of a stall. `c`: where on
// it, in cells or metres; `fw`: how much of that a pixel covers.
fn neon_sign(code: i32, c: vec2f, fw: vec2f, own: vec2f, fixed_: bool) -> vec3f {
    let kind = code / 17;
    let which = code % 17;
    let t = u.cam.w;
    let hue = NEONS[hue_of(which, own, fixed_)];
    let f = max(max(fw.x, fw.y), 1e-4);
    if (kind == 0 && which == 16) {
        // Glass houses: rows of leaves under violet lamps.
        let lamp = exp(-pow((fract(c.x / 1.6) - 0.5) * 6.0, 2.0));
        let leaf = grain3(vec3f(floor(c * 2.5), 5.0));
        let shown = smoothstep(1.2, 0.3, f);
        // (More than half of them are let go, dark behind their panes.)
        let on = select(0.16, 1.0, fract(own.x * 5.7 + own.y * 3.3) < 0.42);
        return vec3f(0.66, 0.075, 0.80) * on * mix(0.105, 0.05 + 0.30 * lamp * (0.6 + 0.6 * leaf.x), shown) + vec3f(0.004, 0.022, 0.012) * leaf.y * shown;
    }
    if (kind == 0) { return hue + 0.10; }
    if (kind == 1 || kind == 2) {
        let shown = smoothstep(1.4, 0.45, f);
        let d = letter_at(c, which, own, fixed_, f);
        // (Now and then a letter that has lost its hold.)
        let bad = select(1.0, step(0.35, fract(sin(floor(t * 11.0) * 12.9898 + floor(c.x)) * 43758.5)), grain3(vec3f(floor(c), f32(which) + floor(own.x * 61.0))).z > 0.965);
        let ink = clamp(d / f + 0.5, 0.0, 1.0);
        if (kind == 1) {
            let halo = exp(min(d, 0.0) * 14.0) * 0.14;
            return mix(hue * 0.30, (hue + 0.16) * ink * 1.15 * bad + hue * (halo + 0.035), shown);
        }
        return mix(hue * 0.40, hue * (0.60 - 0.56 * ink * bad), shown);
    }
    if (kind == 3) {
        // (Its points, close by.)
        let p = c * 160.0;
        let dots = mix(1.0, 1.7 * smoothstep(0.62, 0.20, length(p - floor(p) - 0.5)), 0.6 * smoothstep(0.0030, 0.0010, f));
        return ad_at(c, which, own, fixed_, fw) * dots * 0.24;
    }
    // The inside of a stall: its back wall lit from above, shelves, what is on them.
    let bay = floor(c.x / 2.6);
    let k = grain3(vec3f(bay, f32(which), floor(own.x * 61.0)));
    let light = mix(mix(vec3f(1.0, 0.52, 0.22), vec3f(1.0, 0.80, 0.55), k.x), hue + 0.12, step(0.72, k.y) * select(0.7, 0.0, city_style() == 2 && rack_neon(own, 0) == 0));
    let row = floor(c.y / 0.55);
    let y = c.y - row * 0.55;
    let item = grain3(vec3f(floor(c.x / 0.21), row, f32(which) + 40.0));
    let thing = step(y, 0.12 + 0.34 * item.y) * step(0.24, item.x) * step(0.4, c.y);
    let shown = smoothstep(0.30, 0.10, f);
    var see_ = (0.18 + 0.10 * c.y) * mix(vec3f(mix(1.0, 0.34, shown)), 0.12 + 1.9 * item * item, thing * shown);
    see_ *= mix(1.0, 0.25, smoothstep(0.05, 0.03, y) * shown);
    // (Someone stands before it.)
    let who = abs(c.x - (bay + 0.3 + 0.4 * k.z) * 2.6);
    see_ *= mix(1.0, 0.08, step(k.y, 0.55) * smoothstep(0.02 + f, -f, max(who - 0.24, c.y - 1.50)) );
    return light * see_ * 0.15;
}

// What the signs of a square throw on all that stands there (`plaza` in recettes_neon.py: SOURCES): `p` in
// metres of its mesh, from its middle and its floor.
const SOURCES: array<vec4f, 12> = array<vec4f, 12>(vec4f(-14.6, 9.5, -14.0, 60.0), vec4f(-14.6, 9.5, -27.0, 60.0), vec4f(-14.6, 9.5, -40.0, 60.0), vec4f(-14.8, 4.0, -20.0, 30.0), vec4f(-14.8, 4.0, -35.0, 30.0), vec4f(-29.0, 9.0, -2.6, 55.0), vec4f(-41.0, 4.0, -3.0, 34.0), vec4f(14.0, 8.0, 10.6, 50.0), vec4f(28.0, 4.2, 10.8, 36.0), vec4f(43.0, 8.0, 10.6, 50.0), vec4f(30.0, 9.0, -40.0, 130.0), vec4f(-33.0, 4.2, 27.0, 40.0));
const SOURCE_HUES: array<vec4f, 12> = array<vec4f, 12>(vec4f(1.0, 0.035, 0.36, 10.0), vec4f(0.035, 0.7, 1.0, 10.0), vec4f(1.0, 0.56, 0.025, 10.0), vec4f(1.0, 0.065, 0.025, 6.0), vec4f(1.0, 0.035, 0.36, 6.0), vec4f(0.035, 0.7, 1.0, 10.0), vec4f(1.0, 0.065, 0.025, 6.0), vec4f(1.0, 0.56, 0.025, 9.0), vec4f(1.0, 0.035, 0.36, 7.0), vec4f(0.035, 0.7, 1.0, 9.0), vec4f(1.0, 0.035, 0.36, 60.0), vec4f(1.0, 0.065, 0.025, 8.0));
fn neon_square(p: vec3f, n: vec3f) -> vec3f {
    var sum = vec3f(0.0);
    for (var k = 0; k < 12; k++) {
        let s = SOURCES[k];
        let d = s.xyz - p;
        let l2 = dot(d, d);
        // (As wide as they are, they light round corners.)
        let nl = clamp(dot(d, n) / sqrt(l2 + 0.01) * 0.75 + 0.25, 0.0, 1.0);
        sum += SOURCE_HUES[k].rgb * s.w * nl / (l2 + SOURCE_HUES[k].w);
    }
    return sum;
}

// Lanterns and signs. (`what`: on the plaza their colours are fixed, for what they throw is told by place.)
fn rack_lamp(sign_: bool, i: PlantOut, N: vec3f, v: vec3f, L: Light, own: vec2f, fw: vec2f, kind: i32, night: f32) -> vec3f {
    if (!sign_) { return mix(vec3f(1.0, 0.44, 0.14), vec3f(1.0, 0.68, 0.36), fract(own.y * 9.7)) * (0.10 * u.sun.w + 0.60 * night); }
    let code = i32(i.part.y * 85.0 + 0.5);
    if (!rack_shines(code, own, rack_neon(own, kind))) { return rack_unlit(i, N, v, code, own, fw, L); }
    return neon_sign(code, i.uv, fw, own, kind == 20) * (0.10 * u.sun.w + 0.62 * night);
}

// What they throw on the things round them: on a square lamp by lamp; elsewhere, where a house has some, rose from
// below and blue from above, or the other way. The others have but the lamps of the street.
fn rack_glow(i: PlantOut, n: vec3f, alb: vec3f, open: f32, kind: i32, high: f32, own: vec2f, night: f32) -> vec3f {
    if (night <= 0.0) { return vec3f(0.0); }
    if (kind == 20) {
        let s = max(i.look.z * 90.0 / 110.0, 0.2);
        let c = cos(i.look.x);
        let d = sin(i.look.x);
        let p = vec3f(i.model.x / s, i.model.y - DECK_AT, i.model.z / s);
        if (p.y < -12.0) { return vec3f(0.0); }
        return alb * neon_square(p, vec3f(c * n.x + d * n.z, n.y, c * n.z - d * n.x)) * open * (0.35 + 0.65 * i.part.y) * night * select(0.05, 0.10, rack_neon(own, kind) == 2);
    }
    let a = NEONS[i32(own.x * 7.0) & 1];
    let b = NEONS[1 - (i32(own.x * 7.0) & 1)];
    if (rack_neon(own, kind) == 0) {
        return alb * vec3f(1.0, 0.58, 0.30) * open * (0.3 + 0.7 * i.part.y) * night * 0.010 * exp(-max(high - 60.0, 0.0) / 90.0);
    }
    let side = 0.5 + 0.5 * n.x * cos(own.y * 6.28) + 0.5 * n.z * sin(own.y * 6.28);
    return alb * mix(a, b, clamp(side, 0.0, 1.0)) * open * (0.3 + 0.7 * i.part.y) * night * 0.016 * exp(-max(high - 60.0, 0.0) / 160.0);
}

// The black slabs of those who own the town, and the glass of what flies: a mirror without a sill; joints one sees
// from close by alone, a storey lit here and there, late.
fn monolith(i: PlantOut, N: vec3f, v: vec3f, fw: vec2f, own: vec2f, L: Light, night: f32, ship: bool) -> vec3f {
    let uv = i.uv;
    let cell = floor(uv / vec2f(3.0, 4.2));
    let q = uv - cell * vec2f(3.0, 4.2);
    let pane = grain3(vec3f(cell, own.x * 91.0));
    let f = max(fw.x, fw.y);
    // (No two panes hang quite alike.)
    let n = normalize(N + (pane - 0.5) * 0.012 * smoothstep(1.5, 0.3, f));
    let nv = clamp(dot(n, v), 0.02, 1.0);
    let open = 0.35 + 0.65 * i.part.y;
    let fr = 0.055 + 0.945 * pow(1.0 - nv, 5.0);
    var c = vec3f(0.007, 0.008, 0.011) * around(n, L) * open;
    c += city_seen(reflect(-v, n), L, 0.10) * fr * open;
    let nl = dot(n, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5) {
        let s = i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N);
        c += L.sun * s * (glint_of(n, v, G.sun.xyz, 0.03, vec3f(0.055)) * 0.6 + 0.002 * nl);
    }
    if (ship) { return c; }
    let line = min(min(q.x, 3.0 - q.x), min(q.y, 4.2 - q.y));
    c *= mix(1.0, 0.45, smoothstep(0.05 + f, 0.0, line) * smoothstep(0.8, 0.1, f));
    if (night > 0.0 && N.y < 0.6) {
        // Whole storeys, or none.
        let row = grain3(vec3f(cell.y, own * 53.0));
        let seen_ = smoothstep(9.0, 3.0, fw.y);
        let on = step(0.945, row.x) * step(row.y * 0.7, grain3(vec3f(floor(cell.x / 5.0), cell.y, 7.0)).x);
        let tall = smoothstep(0.0, 0.3, q.y - 0.7) * smoothstep(0.0, 0.3, 3.5 - q.y);
        c += mix(vec3f(0.75, 0.88, 1.0), vec3f(1.0, 0.82, 0.6), step(0.7, row.z)) * mix(0.004, on * mix(0.65, tall, smoothstep(2.0, 0.6, fw.y)), seen_) * 0.20 * night;
    }
    return c;
}
