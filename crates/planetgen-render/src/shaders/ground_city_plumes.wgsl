// ---------------------------------------------------------------- steam and smoke
// What the works breathe out (plumes.rs): puffs that leave a mouth one after the other, rise, swell and go with
// the wind. Where each is follows from the clock alone. A disc turned to the eye for each, lit as a ball of
// cloud. Drawn over the finished picture, with the air that lies before them.

@group(3) @binding(0) var<uniform> sight: vec4f;     // (plumes.rs: Sight)
@group(3) @binding(1) var sight_depth: texture_depth_2d;
@group(3) @binding(2) var sight_left: texture_2d<f32>;
@group(3) @binding(3) var sight_light: texture_2d<f32>;

struct PuffIn {
    @location(0) pos: vec3f,     // the mouth, on a building 1 wide and 1 high
    @location(1) what: vec4f,    // its radius over the width; what comes out; which puff, of how many
    @location(2) corner: vec2f,
    @location(3) at: vec4f,
    @location(4) look: vec4f,
    @location(5) tone: vec4f,
}
struct PuffOut {
    @builtin(position) pos: vec4f,
    @location(0) corner: vec2f,
    @location(1) @interpolate(flat) ball: vec4f,    // radius, how thick, seed, how far ahead
    @location(2) @interpolate(flat) matter: vec4f,  // albedo; its age, 0 to 1, 2: a flame
    @location(3) @interpolate(flat) sun: vec3f,     // the light it stands in: of the sun, of the sky, of the town below
    @location(4) @interpolate(flat) sky: vec3f,
    @location(5) @interpolate(flat) town: vec3f,
    @location(6) @interpolate(flat) clear_: vec3f,  // what the air before it lets through
    @location(7) @interpolate(flat) side: vec3f,
    @location(8) @interpolate(flat) over: vec3f,
}

// How each goes: how far the wind takes it, how high it rises, how wide it ends, how long it lasts (metres,
// seconds); how thick it is.
struct Way { far: f32, high: f32, wide: f32, long: f32, thick: f32 }
fn way_of(what: i32) -> Way {
    switch (what) {
        case 0: { return Way(340.0, 200.0, 78.0, 95.0, 1.5); }
        case 1: { return Way(620.0, 135.0, 50.0, 115.0, 1.15); }
        case 2: { return Way(42.0, 34.0, 10.0, 17.0, 0.55); }
        case 3: { return Way(5.0, 14.0, 0.5, 1.5, 1.6); }
        default: { return Way(260.0, 85.0, 24.0, 48.0, 0.45); }
    }
}
// How dirty the works of a town burn, 0 to 1.
fn dirty() -> f32 {
    switch (city_style()) {
        case 3: { return 0.62; }
        case 7: { return 0.12; }
        case 8: { return 0.0; }
        case 9: { return 0.42; }
        default: { return 0.34; }
    }
}
fn puff_dice(a: f32, b: f32) -> vec4f {
    return fract(sin(vec4f(a * 127.1 + b * 311.7, a * 269.5 + b * 183.3, a * 419.2 + b * 371.9, a * 97.3 + b * 157.1)) * 43758.5453);
}
// The way of the wind, that of the low clouds.
fn wind_here() -> vec2f {
    let w = -vec3f(0.8, 0.1, 0.6);
    let a = vec2f(dot(w, G.t1.xyz), dot(w, G.t2.xyz));
    return normalize(a + vec2f(0.05, 0.02));
}

// The haze of the streets between two heights over the deck (smog_between in low_city.wgsl).
fn haze_under(h: f32) -> f32 { return select(60.0 * exp(h / 60.0), 60.0 + 260.0 * (1.0 - exp(-h / 260.0)), h > 0.0); }
fn haze_between(a: f32, b: f32) -> f32 {
    if (abs(b - a) < 2.0) { return exp(-max(a, 0.0) / 260.0); }
    return (haze_under(b) - haze_under(a)) / (b - a);
}

@vertex
fn vs_plume(i: PuffIn) -> PuffOut {
    var o: PuffOut;
    o.pos = vec4f(0.0);
    o.corner = i.corner;
    let what = i32(i.what.y);
    let shape = vec2f(min(i.look.z, 1.0), min(1.0 / max(i.look.z, 1e-3), 1.0)) * i.at.w;
    // What this mouth does: some are cold today.
    let own = puff_dice(fract(i.look.y * 7.31) * 9.0, i.pos.x * 13.0 + i.pos.z * 29.0);
    let house = puff_dice(fract(i.look.y * 7.31) * 9.0, 5.0);
    let lit = array<f32, 5>(0.80, 0.55, 0.30, 0.28, 0.28)[what];
    // (The forges never rest; elsewhere fewer burn at once, least of all in the towns of glass and those to come.)
    let busy = select(select(0.66, 0.52, city_style() == 7 || city_style() == 8), 1.0, city_style() == 3);
    if (select(own.x, house.x, what > 2) > lit * busy) { return o; }

    let c = cos(i.look.x);
    let s = sin(i.look.x);
    let v = i.pos * shape.xyx;
    let mouth = i.at.xyz + vec3f(c * v.x - s * v.z, v.y, s * v.x + c * v.z) - G.eye.xyz;
    let w = way_of(what);
    let wind = wind_here();
    // Which puff of the line: the furthest from the eye are drawn first.
    let away_ = dot(vec3f(wind.x, 0.0, wind.y), mouth) > 0.0;
    let n = i.what.w;
    let k = select(i.what.z, n - 1.0 - i.what.z, away_);
    let gone = u.cam.w / w.long * n + own.y * n;
    let a = (k + fract(gone)) / n;
    let r = puff_dice(floor(gone) - k, own.z * 17.0);

    // Its way: up at first, then along.
    let r0 = i.what.x * shape.x;
    let gust = mix(0.75, 1.20, own.w) * (1.0 + 0.10 * sin(u.cam.w * 0.05 + own.x * 40.0 - a * 5.0));
    let rise = w.high * mix(0.8, 1.2, own.z) * (1.0 - exp(-2.6 * a)) * 1.08;
    let along = w.far * gust * pow(a, 1.7);
    var wide = mix(r0 * 0.98, w.wide, pow(a, 0.9));
    if (what == 3) { wide = r0 * (0.9 + 1.5 * a) * (1.25 - a); }
    // (It winds a little, all of it together, and each puff goes a little its own way.)
    let sway = vec2f(sin(along * 0.011 - u.cam.w * 0.07 + own.x * 30.0), sin(along * 0.017 - u.cam.w * 0.05 + own.y * 30.0)) * wide * 0.35 * smoothstep(0.05, 0.6, a);
    let loose = (r.xyz - 0.5) * wide * 0.75 * smoothstep(0.0, 0.25, a);
    let across = vec2f(-wind.y, wind.x);
    let flat_ = wind * (along + loose.x) + across * (sway.x + loose.z);
    let rel = mouth + vec3f(flat_.x, rise + sway.y * 0.6 + loose.y, flat_.y);
    wide *= mix(0.85, 1.2, r.w);

    let far = length(rel);
    let ahead = dot(rel, G.fore.xyz);
    // Thinner and thinner as it swells; nothing leaps into being or out of it.
    var thick = w.thick * smoothstep(1.0, 0.35, a) * smoothstep(0.0, 0.03, a) * mix(1.0, 0.60, smoothstep(0.0, 0.8, a));
    // (Never less than a dot, fainter instead.)
    let pixel = far * u.screen.z;
    let drawn = max(wide, 1.3 * pixel);
    thick *= (wide * wide) / (drawn * drawn);
    // (Who flies through sees it part.)
    if (what != 3) { thick *= smoothstep(0.6 * drawn, 3.2 * drawn, far); }
    thick *= 1.0 - sight.y;
    if (thick < 0.004 || ahead < -drawn || far < 1.0) { return o; }

    // What it is made of.
    let steam = vec3f(0.80, 0.82, 0.84);
    var alb = steam;
    if (what == 1) {
        let sooty = own.w < dirty();
        // (Dark at the mouth, paler as it thins; brown-grey, not black.)
        alb = select(vec3f(0.70, 0.71, 0.72), mix(vec3f(0.115, 0.100, 0.088), vec3f(0.27, 0.25, 0.235), smoothstep(0.0, 0.6, a)), sooty);
    }
    if (what == 4) { alb = vec3f(0.12, 0.105, 0.095); }
    o.matter = vec4f(alb, select(a, 2.0, what == 3));

    let L = city_light();
    // (Under a cloud: that of the house, whose number may stand for a change of mesh as well.)
    let sunny = clamp(select(i.look.w, i.look.w - 1000.0, i.look.w > 900.0), 0.0, 1.0);
    o.sun = L.sun * sunny;
    // (In the dust of the forges the sky has their colour.)
    let grey = dot(L.sky, vec3f(0.30, 0.45, 0.25));
    o.sky = mix(L.sky, select(vec3f(grey), grey * vec3f(1.20, 0.98, 0.76), city_style() == 3), select(0.45, 0.95, city_style() == 3));
    // By night the town lights it from under, less and less higher up; at the mouth the fire of the stack.
    let night = city_night();
    o.town = mix(u.city.rgb, vec3f(1.0, 0.62, 0.32), 0.45) * night * (0.010 * exp(-(v.y + rise) / 300.0) + 0.0018);
    if (what == 1) { o.town += vec3f(1.0, 0.36, 0.10) * night * 0.10 * exp(-a * 26.0); }

    // The air before it.
    let m = clamp(mix(1.0, u.atm2.x * u.atm.w / 0.92, 0.6), 0.5, 2.0);
    let murk = select(select(1.0, 1.75, city_style() == 7), 2.1, city_style() == 9);
    let sigma = (0.35 + 0.65 * sight.w) * m * murk / mix(9500.0, 14500.0, smoothstep(0.08, 0.40, G.sun.y));
    let tau = far * sigma * haze_between(sight.z, v.y + rise - 90.0);
    o.clear_ = exp(-vec3f(tau) - far * vec3f(0.6, 1.0, 1.9) / 90000.0 * max(u.atm2.y, 0.0));

    let to = rel / far;
    o.side = normalize(cross(to, vec3f(0.0, 1.0, 0.0)) + vec3f(1e-5, 0.0, 0.0));
    o.over = cross(o.side, to);
    o.ball = vec4f(drawn, thick, r.x * 7.0 + r.y, ahead);
    // (Its torn edges need a little room.)
    let p = rel + (o.side * i.corner.x + o.over * i.corner.y) * drawn * 1.25;
    o.pos = G.view_proj * vec4f(p, 1.0);
    return o;
}

@fragment
fn fs_plume(i: PuffOut) -> @location(0) vec4f {
    let q = i.corner * 1.25;
    let d2 = dot(q, q);
    if (d2 > 1.5) { discard; }
    // What stands before it hides it, softly where it goes round or into it.
    let z = sight_near() / max(textureLoad(sight_depth, vec2i(i.pos.xy), 0), 1e-12);
    let R = i.ball.x;
    let seen = smoothstep(-0.55, 0.45, (z - i.ball.w) / R);
    if (seen <= 0.0) { discard; }
    let deep = sqrt(max(1.0 - d2, 0.0));
    let to = cross(i.over, i.side);
    let n = i.side * q.x + i.over * q.y - to * deep;   // (`to`: away from the eye)
    // (Its matter is looked up on a flatter shell: on the ball itself it would draw rings at the edge.)
    let at = (i.side * q.x + i.over * q.y - to * (0.7 - 0.35 * d2)) * 0.17 + vec3f(i.ball.z, i.ball.z * 1.7, i.ball.z * 2.3) + vec3f(0.0, -0.006, 0.0) * u.cam.w;
    let a = textureSampleLevel(fluff, soft, at, 0.0);
    var billow = (a.r - 0.5) * 1.5 + (a.g - 0.45) * 0.55 + (a.b - 0.45) * 0.22;
    // (Large in the picture, it has shreds as fine as its size asks for.)
    let fine = smoothstep(30.0, 140.0, R / (i.ball.w * u.screen.z));
    if (fine > 0.0) {
        let f = textureSampleLevel(fluff, soft, at.yzx * 3.7 + vec3f(0.0, 0.011, 0.0) * u.cam.w, 0.0);
        billow += ((f.r - 0.5) * 0.75 + (f.g - 0.45) * 0.42 + (f.b - 0.45) * 0.25) * fine;
    }
    if (i.matter.w > 1.5) {
        // The flame: white-yellow at its heart, red at its edges.
        let hot = clamp((1.0 - d2) * 1.1 + billow * 0.9, 0.0, 1.0) * min(i.ball.y, 1.0) * seen;
        let col = mix(vec3f(1.0, 0.16, 0.02), vec3f(1.0, 0.62, 0.22), smoothstep(0.25, 0.9, hot)) * u.sun.w * (0.12 + 0.9 * hot);
        return vec4f(col * i.clear_ * hot, hot * 0.6);
    }
    let body = smoothstep(0.0, 0.95, (1.0 - d2) * 1.15 + billow * mix(0.95, 1.7, i.matter.w) - 0.12 - 0.55 * i.matter.w) * smoothstep(1.35, 0.55, d2);
    let alpha = (1.0 - exp(-body * i.ball.y * 1.5)) * seen;
    if (alpha < 0.003) { discard; }
    // Lit as a cloud: by the side it turns to the sun, by how much of it lies that way, and through its edges
    // when the sun is behind.
    let b = textureSampleLevel(fluff, soft, at + G.sun.xyz * 0.030, 0.0);
    let less = clamp(0.5 + ((a.r - b.r) * 3.2 + (a.g - b.g) * 1.1), 0.0, 1.0);
    let side_ = 0.5 + 0.5 * dot(n, G.sun.xyz);
    let through = pow(max(dot(to, G.sun.xyz), 0.0), 5.0) * (1.0 - alpha);
    let sun = i.sun / PI * (side_ * side_ * (0.45 + 0.85 * less) + 0.10 + 1.1 * through);
    let sky = i.sky * mix(0.75, 1.75, 0.5 + 0.5 * n.y) * (0.75 + 0.5 * less);
    let town = i.town * (0.65 - 0.35 * n.y) * (0.7 + 0.6 * less);
    let col = i.matter.rgb * (sun + sky + town);
    // The air of the picture, as much of it as lies before the puff.
    let uv = i.pos.xy / u.screen.xy;
    let left = textureSampleLevel(sight_left, soft, uv, 0.0).rgb;
    let air = textureSampleLevel(sight_light, soft, uv, 0.0).rgb;
    let share = clamp((1.0 - i.clear_) / max(1.0 - left, vec3f(1e-3)), vec3f(0.0), vec3f(1.0));
    return vec4f((col * i.clear_ + air * share) * alpha, alpha);
}
fn sight_near() -> f32 { return sight.x; }
