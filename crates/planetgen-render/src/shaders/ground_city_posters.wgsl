// The empire's posters on the signs of the great squares of the town on a floor: three take turns, and two slabs shut between them.
// Drawn on a sheet of 640 x 1920, y down, in colours as a screen has them (made linear at the very end). The emblems, the letters
// and the soldier are in the two pictures after the letters' own (tools/ville/affiches.py says how they are laid out).
const EMBLEMS: i32 = 4;
const SOLDIER: i32 = 5;
const POSTED: f32 = 12.0;

const BLACK_: vec3f = vec3f(0.055, 0.047, 0.043);
const SOOT: vec3f = vec3f(0.114, 0.098, 0.086);
const RED_: vec3f = vec3f(0.612, 0.071, 0.075);
const GREEN_: vec3f = vec3f(0.184, 0.322, 0.125);
const CREAM: vec3f = vec3f(0.922, 0.890, 0.812);
const STONE: vec3f = vec3f(0.659, 0.624, 0.545);
const STONE_DARK: vec3f = vec3f(0.365, 0.337, 0.294);

// How much of a pixel a drawing covers. `q`: its texel; `f`: a pixel, in texels; `k`: which of the four.
fn emblem(q: vec2f, k: i32, f: f32) -> f32 {
    let v = textureSampleLevel(grain, soft, q / 1024.0, EMBLEMS, clamp(log2(f), 0.0, 6.0))[k];
    return clamp((v - 0.5) * max(8.0 / max(f, 0.35), 1.0) + 0.5, 0.0, 1.0);
}
fn bar(p: vec2f, lo: vec2f, hi: vec2f, f: f32) -> f32 {
    let e = min(p - lo, hi - p) / f + 0.5;
    return clamp(min(e.x, e.y), 0.0, 1.0);
}
// The eagle, `wide` across, its middle at `m`. (x: how much it covers; y: the light that passes over it, now and then.)
fn eagle(p: vec2f, m: vec2f, wide: f32, f: f32, t: f32) -> vec2f {
    let q = (p - m) / wide;
    if (any(abs(q) > vec2f(0.502, 0.502 * EAGLE))) { return vec2f(0.0); }
    let ink = emblem(vec2f(512.0 + q.x * 1008.0, 4.0 + (q.y + 0.5 * EAGLE) * 1008.0), 2, f * 1008.0 / wide);
    let at = fract(t * 0.13 / 1.6) * 1.6 - 0.3;
    let axis = vec2f(0.44, 0.30 * EAGLE);
    let s = dot(q + vec2f(0.5 - at + 0.22, 0.5 * EAGLE), axis) / dot(axis, axis);
    return vec2f(ink, 0.9 * clamp(1.0 - abs(2.0 * s - 1.0), 0.0, 1.0));
}
const SHINE: vec3f = vec3f(1.0, 0.988, 0.941);

// Letters and digits of the name from the `from_`th on, in one line about the middle; narrowed when they would be too wide.
fn roman(p: vec2f, name: u32, from_: i32, many: i32, foot: f32, size: f32, gap: f32, most: f32, f: f32) -> f32 {
    if (p.y < foot - 0.75 * size || p.y > foot + 0.25 * size) { return 0.0; }
    var which: array<i32, 6>;
    which[0] = i32(name / 260000u);
    which[1] = i32((name / 10000u) % 26u);
    for (var k = 0; k < 4; k++) { which[k + 2] = digit(name % 10000u, 4, k); }
    var wide = -gap;
    for (var k = from_; k < from_ + many; k++) { wide += ROMAN[clamp(which[k], 0, 35)] * size + gap + select(0.0, 0.24 * size + gap, k == 2 && from_ == 0); }
    let thin = min(1.0, most / wide);
    let x = (p.x - 320.0) / thin + 0.5 * wide;
    var at = 0.0;
    var ink = 0.0;
    let s = 196.0 / size;
    for (var k = from_; k < from_ + many; k++) {
        let c = clamp(which[k], 0, 35);
        if (k == 2 && from_ == 0) { at += 0.24 * size + gap; }
        let q = vec2f(24.0 + (x - at) * s, 146.0 + (p.y - foot) * s);
        if (q.x > 3.0 && q.x < 252.0 && q.y > 1.0 && q.y < 203.0) { ink = max(ink, emblem(q + vec2f(f32((c % 20) & 3) * 256.0, f32((c % 20) / 4) * 204.0), c / 20, f * s)); }
        at += ROMAN[c] * size + gap;
    }
    return ink;
}
fn motto(p: vec2f, n: i32, foot: f32, f: f32) -> f32 {
    let q = vec2f(512.0 + (p.x - 320.0) * 1.8, 70.0 + (p.y - foot) * 1.8);
    if (q.y < 1.0 || q.y > 87.0 || q.x < 1.0 || q.x > 1023.0) { return 0.0; }
    return emblem(q + vec2f(0.0, 612.0 + 88.0 * f32(n)), 2, f * 1.8);
}

// How a cloth that waves takes the light, 0 to 1.
fn cloth(p: vec2f, t: f32) -> f32 {
    let c = p / vec2f(640.0, 1920.0);
    let w = sin(c.y * 8.5 - t * 1.3 + c.x * 1.6);
    let a = c.x * 8.0 + c.y * 5.0 - t * 1.2 + 1.5 * w;
    let b = c.x * 15.0 - c.y * 9.0 + t * 0.9 + 1.3 * sin(c.y * 13.0 - t * 1.7 + c.x * 3.0);
    let l = clamp(0.36 + 0.42 * (cos(a) + 0.5 * cos(b) + 0.35 * cos(c.y * 15.0 + c.x * 5.0 - t * 2.1 + w)), 0.0, 1.0);
    return l * l * (0.75 + 0.25 * w);
}

// The long shadow of the eagle: whether something of it lies back along `way`. (Steps as long as its field says is free.)
fn eagle_shadow(p: vec2f, way: vec2f, f: f32) -> f32 {
    var s = 0.0;
    var near = 1e3;
    for (var k = 0; k < 32; k++) {
        let q = (p - way * s - vec2f(320.0, 430.0)) / 3.5;
        let held = clamp(q, vec2f(-168.0, -100.0), vec2f(168.0, 100.0));
        let d = ((0.5 - textureSampleLevel(grain, soft, (held + vec2f(170.0, 918.0)) / 1024.0, EMBLEMS, 0.0).g) * 128.0 + length(q - held)) * 3.5;
        near = min(near, d);
        if (d < -f || s > 1200.0) { break; }
        s += max(d, 12.0);
    }
    return clamp(0.5 - near / max(f, 2.0), 0.0, 1.0);
}

// The eagle on its pillar, before the flag's two colours.
fn poster_eagle(p: vec2f, t: f32, f: f32) -> vec3f {
    let x = p.x - 320.0;
    let right = clamp((x - 13.0 * sin(p.y * 0.00517 - t * 1.3) * (0.35 + p.y / 1470.0)) / f + 0.5, 0.0, 1.0);
    let shade = eagle_shadow(p, normalize(vec2f(460.0 + 126.0 * sin(t * 0.25), 1100.0)), f);
    var c = mix(mix(GREEN_, RED_, right), mix(vec3f(0.047, 0.094, 0.031), vec3f(0.173, 0.016, 0.020), right), shade);
    let fold = cloth(p, t) - 0.2;
    c = mix(c, mix(vec3f(0.51, 0.843, 0.333), vec3f(1.0, 0.275, 0.196), right), clamp(fold * 0.745, 0.0, 1.0));
    c *= 1.0 - clamp(-fold * 3.06, 0.0, 1.0);
    // The pillar: fluted, its right side in the shade.
    let dark = clamp(x / f + 0.5, 0.0, 1.0);
    let down = (p.y - 640.0) / 830.0;
    let half_ = 106.0 + 30.0 * down;
    if (p.y > 638.0 && abs(x) < half_ + f) {
        var s = mix(STONE, STONE_DARK, dark);
        if (p.y > 690.0) {
            let wide = 13.0 + 4.0 * (p.y - 690.0) / 780.0;
            for (var k = 0; k < 4; k++) {
                let e = (0.10 + 0.24 * f32(k)) * (106.0 + 30.0 * (p.y - 690.0) / 780.0);
                s = mix(s, mix(STONE_DARK, SOOT, dark), clamp(min(abs(x) - e, e + wide - abs(x)) / f + 0.5, 0.0, 1.0));
            }
        }
        c = mix(c, s, clamp((half_ - abs(x)) / f + 0.5, 0.0, 1.0));
    }
    c = mix(c, STONE_DARK, bar(p, vec2f(196.0, 652.0), vec2f(444.0, 672.0), f));
    c = mix(c, mix(CREAM, STONE, dark), bar(p, vec2f(178.0, 606.0), vec2f(462.0, 652.0), f));
    c = mix(c, BLACK_, eagle(p, vec2f(326.0, 438.0), 700.0, f, t).x);
    let e = eagle(p, vec2f(320.0, 430.0), 700.0, f, t);
    return mix(c, mix(CREAM, SHINE, e.y), e.x);
}

// The eagle on the sun, and the army that marches past below.
fn poster_army(p: vec2f, t: f32, f: f32) -> vec3f {
    if (p.y < 1033.0) {
        let d = p - vec2f(320.0, 520.0);
        let a = t * 0.012;
        let q = vec2f(d.x * cos(a) + d.y * sin(a), d.y * cos(a) - d.x * sin(a)) * 1008.0 / 1180.0;
        var c = mix(CREAM, RED_, max(emblem(q + 512.0, 3, f * 0.854), clamp((277.0 - length(d)) / f + 0.5, 0.0, 1.0)));
        let e = eagle(p, vec2f(320.0, 526.0), 468.0, f, t);
        return mix(c, mix(CREAM, SHINE, e.y), e.x);
    }
    // One step each 0.8 s, all together: on, down, and on again.
    let beat = t / 0.8;
    let part = fract(beat);
    let on = smoothstep(0.0, 0.62, part);
    let step_ = sin(PI * clamp(part / 0.62, 0.0, 1.0)) * select(1.0, -1.0, (i32(floor(beat)) & 1) == 0);
    var c = vec3f(0.0);
    var left = 1.0;
    // (From the nearest rank to the farthest.)
    for (var j = 0; j < 16; j++) {
        let d = 0.98 + (f32(j) - on) * 0.62;
        let s = 196.0 / 190.0 / d;
        let y = (1054.0 + (392.0 - 4.0 * abs(step_)) / d - p.y) / s;
        if (y < 0.0) { break; }
        if (y > 294.0) { continue; }
        let x = (p.x - 320.0) / s / 100.8163;
        let side = fract(x + 0.5) - 0.5;
        // (One knee up, then the other.)
        if (y < 26.0 * max(sign(side) * step_, 0.0) && abs(side) < 0.28) { continue; }
        let w = f / s * 3.3857;
        let v = textureSampleLevel(grain, soft, vec2f(x / 3.0 + 0.5, (1016.0 - y * 3.3857) / 1024.0), SOLDIER, clamp(log2(max(w, 1.0)), 0.0, 8.0));
        let own = v.rgb / max(v.a, 1e-3);
        let far = 0.95 * clamp((d - 1.0) / 8.0, 0.0, 1.0) * (1.0 - smoothstep(0.2, 0.4, own.r - own.g));
        c += left * v.a * mix(own, mix(vec3f(0.106, 0.094, 0.082), vec3f(0.290, 0.263, 0.227), smoothstep(0.38, 0.55, own.g)), far);
        left *= 1.0 - v.a;
        if (left < 0.01) { break; }
    }
    return c + left * BLACK_;
}

// The letters, a rule, the digits, the eagle: nothing else, before a black flag.
fn poster_name(p: vec2f, name: u32, t: f32, f: f32) -> vec3f {
    let fold = cloth(p, t);
    var c = vec3f(0.035, 0.031, 0.027) + vec3f(0.282, 0.247, 0.220) * fold;
    let axis = vec2f(700.0, 300.0);
    let s = dot(p - vec2f(1800.0 * fract(t * 0.07) - 900.0, -200.0), axis) / dot(axis, axis);
    let lit = mix(CREAM, STONE, clamp(1.0 - abs(2.0 * s - 1.0), 0.0, 1.0));
    c = mix(c, lit, max(roman(p, name, 0, 2, 486.0, 470.0, 0.0, 540.0, f), roman(p, name, 2, 4, 868.0, 292.0, 0.0, 548.0, f)));
    c = mix(c, RED_, bar(p, vec2f(200.0, 586.0), vec2f(440.0, 598.0), f));
    c = mix(c, STONE, motto(p, 2, 1010.0, f));
    let e = eagle(p, vec2f(320.0, 1590.0), 540.0, f, t);
    return mix(c, mix(CREAM, SHINE, e.y), e.x);
}

// The same three, lying down: 1600 x 900, the picture on the left, the name beside it.
fn poster_wide(p: vec2f, which: i32, name: u32, t: f32, f: f32) -> vec3f {
    if (which == 2) {
        let fold = cloth(p, t);
        var c = vec3f(0.035, 0.031, 0.027) + vec3f(0.282, 0.247, 0.220) * fold;
        let q = p - vec2f(480.0, 0.0);
        c = mix(c, CREAM, roman(q, name, 0, 6, 400.0, 480.0, 8.0, 1380.0, f));
        c = mix(c, RED_, bar(p, vec2f(560.0, 462.0), vec2f(1040.0, 474.0), f));
        c = mix(c, STONE, motto(vec2f(320.0 + (q.x - 320.0) / 1.25, p.y / 1.25), 2, 440.0, f / 1.25));
        let e = eagle(p, vec2f(800.0, 726.0), 440.0, f, t);
        return mix(c, mix(CREAM, SHINE, e.y), e.x);
    }
    if (p.x > 960.0) {
        let q = p - vec2f(970.0, 0.0);
        var c = mix(BLACK_, CREAM, max(bar(p, vec2f(940.0, 0.0), vec2f(980.0, 900.0), f), max(roman(q, name, 0, 2, 360.0, 380.0, 0.0, 520.0, f), roman(q, name, 2, 4, 672.0, 276.0, 0.0, 520.0, f))));
        c = mix(c, RED_, bar(q, vec2f(200.0, 428.0), vec2f(440.0, 440.0), f));
        return mix(c, STONE, motto(q, which, 790.0, f));
    }
    if (which == 0) { return poster_eagle(p + vec2f(-160.0, 150.0), t, f); }
    if (p.y < 600.0) { return poster_army((p - vec2f(480.0, 300.0)) / 0.94 + vec2f(320.0, 520.0), t, f / 0.94); }
    return poster_army(vec2f((p.x - 480.0) / 0.686 + 320.0, (p.y - 600.0) / 0.686 + 1033.0), t, f / 0.686);
}

// One face of a sign. `c`: across it and up it, 0 to 1; `own`: this sign's own, so that two do not turn together; `wide`: 16 by 9.
fn poster(name: u32, own: f32, c_: vec2f, fw: vec2f, wide: bool) -> vec3f {
    let size = select(vec2f(640.0, 1920.0), vec2f(1600.0, 900.0), wide);
    let p = vec2f(c_.x, 1.0 - c_.y) * size;
    let f = max(max(fw.x * size.x, fw.y * size.y), 0.05);
    let clock = u.cam.w / POSTED + 3.0 * own;
    let which = i32(floor(fract(clock / 3.0) * 3.0));
    let turn_ = fract(clock) * POSTED;
    let t = turn_ + 3.0 * f32(which);
    var c = BLACK_;
    if (wide) { c = poster_wide(p, which, name, t, f); }
    else if (which == 2) { c = poster_name(p, name, t, f); }
    else if (p.y < 1470.0) { if (which == 0) { c = poster_eagle(p, t, f); } else { c = poster_army(p, t, f); } }
    else {
        c = mix(c, CREAM, max(bar(p, vec2f(0.0, 1460.0), vec2f(640.0, 1480.0), f), roman(p, name, 0, 6, 1716.0, 198.0, 4.0, 548.0, f)));
        c = mix(c, RED_, bar(p, vec2f(41.0, 1786.0), vec2f(599.0, 1791.0), f));
        c = mix(c, STONE, motto(p, which, 1852.0, f));
    }
    // Two slabs of stone part, then shut at once.
    let shut = clamp((turn_ - 11.2) / 0.6, 0.0, 1.0);
    let h = 0.5 * size.y * (1.0 - smoothstep(0.15, 1.5, turn_) * (1.0 - shut * shut * shut));
    if (h > 0.0) {
        let low = p.y > 0.5 * size.y;
        let in_ = h - select(p.y, size.y - p.y, low);
        c = mix(c, mix(select(SOOT, BLACK_, low), select(STONE, STONE_DARK, low), clamp((8.0 - in_) / f + 0.5, 0.0, 1.0)), clamp(in_ / f + 0.5, 0.0, 1.0));
    }
    c = mix(BLACK_, c, bar(p, vec2f(18.0), size - 18.0, f));
    // (The darks lifted a little: the town's own contrast would swallow the folds.)
    return pow(c, vec3f(2.2)) + 0.09 * c * (1.0 - c);
}
