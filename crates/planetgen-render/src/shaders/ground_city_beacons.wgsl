// ---------------------------------------------------------------- the red lamps on the towers
// So that nothing flies into them: one that flashes on each summit, by night steady ones on the
// shoulders (beacons.rs). A disc turned to the eye for each, on the instances of the towers themselves.

struct LampIn {
    @location(0) pos: vec3f,     // on the building, 1 wide and 1 high
    @location(1) corner: vec3f,  // of its square, -1 to 1; 1: it flashes, 0: it does not
    @location(3) at: vec4f,
    @location(4) look: vec4f,
    @location(5) tone: vec4f,
}
struct LampOut {
    @builtin(position) pos: vec4f,
    @location(0) corner: vec2f,
    @location(1) @interpolate(flat) light: vec3f,
    @location(2) @interpolate(flat) dist: f32,
}

// How lit it is, 0 to 1: each tower keeps its own time, a flash every second and a half to two seconds and
// a half; the lamp takes a moment to warm up and to go dark.
fn flash(own: f32) -> f32 {
    let t = fract(u.cam.w / mix(1.5, 2.5, fract(own * 13.7)) + fract(own * 91.3));
    return smoothstep(0.0, 0.07, t) * (1.0 - smoothstep(0.34, 0.50, t));
}

@vertex
fn vs_beacon(i: LampIn) -> LampOut {
    var o: LampOut;
    o.corner = i.corner.xy;
    let shape = vec2f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0)) * i.at.w;
    let c = cos(i.look.x);
    let s = sin(i.look.x);
    var v = i.pos * shape.xyx;
    let under_ = on_deck(i32(floor(i.look.x / 10.0)));
    if (under_ > 0.0) { v.y = under_ + i.pos.y * (shape.y - under_); }
    // (On the plates that hover, seen from close by, they are small, and those of the town on a floor are smaller still.)
    let plate = i.look.x > 890.0;
    var rel = i.at.xyz + vec3f(c * v.x - s * v.z, v.y + select(1.2, select(0.5, 0.16, floored()), plate), s * v.x + c * v.z) - G.eye.xyz;
    let far = length(rel);
    let pixel = far * u.screen.z;
    // A lamp of a metre or so, never less than a dot; further off a dot stands for less and less light, and
    // there are fewer: thousands of towers would make the horizon red.
    let real = select(select(0.7, 1.1, i.corner.z > 0.5), select(0.42, 0.14, floored()), plate);
    let wide = max(real, 1.25 * pixel);
    let share = 1.0 / (1.0 + pow(far / 5000.0, 2.0));
    let less = share * smoothstep(0.0, 0.08, share * 1.4 + 0.02 - fract(i.look.y * 57.1));
    let on = select(0.22, flash(i.look.y), i.corner.z > 0.5);
    let night = city_night();
    let day = smoothstep(-0.05, 0.25, G.sun.y);
    // (The steady ones are not lit by day.)
    let strong = (BEACON_NIGHT * night + BEACON_DAY * u.sun.w * day * step(0.5, i.corner.z)) * on * less;
    let hand = hand_at(HAND_TOWER_LAMPS, 0);
    o.light = by_hand(vec3f(1.0, 0.035, 0.015) * strong, hand);
    // (A little before what it stands on: the far meshes are not as fine as the one it was placed on.)
    rel *= 1.0 - min((2.0 + 1.5 * pixel) / max(far, 1.0), 0.2);
    let side = normalize(G.right.xyz);
    let over = normalize(cross(G.right.xyz, G.fore.xyz));
    let p = rel + (side * i.corner.x + over * i.corner.y) * wide;
    // (Out: no disc at all, what is behind shows.)
    o.pos = select(vec4f(0.0, 0.0, 0.0, 0.0), G.view_proj * vec4f(p, 1.0), strong * hand.x > 1e-4 && far > 3.0);
    o.dist = far;
    return o;
}

const BEACON_NIGHT: f32 = 18.0;
const BEACON_DAY: f32 = 2.6;

@fragment
fn fs_beacon(i: LampOut) -> @location(0) vec4f {
    let r = dot(i.corner, i.corner);
    if (r > 1.0) { discard; }
    // (Whiter at its heart; told to the picture as a spark: it comes and goes, settle_city in finish.rs.)
    let heart = smoothstep(0.45, 0.0, r);
    return vec4f(i.light * (1.0 + heart * vec3f(1.0, 3.0, 2.5)), min(-i.dist * 1e-3, -1e-6) - 100.0);
}

@fragment
fn fs_pick_beacon(i: LampOut) -> @location(0) vec4f {
    if (dot(i.corner, i.corner) > 1.0) { discard; }
    return vec4f(f32(HAND_TOWER_LAMPS), 0.0, i.dist * 1e-3, 1.0);
}
