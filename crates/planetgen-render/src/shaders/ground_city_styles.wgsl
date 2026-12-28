// What the cities of another style than the first have of their own (flora_city::Style): their matters,
// and the light they work by.

// The yards: steel painted dark, pale plates gone rusty, ochre on the edges that lead, red-brown decks.
// Little of it is the world's own colour: it is paint.
fn yards_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    // (`tone`: the two numbers of its district, see tone_of in ground_city_sow.wgsl.)
    let c = city_stone(mix(G.rock.rgb, G.beach.rgb, 0.10));
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let worn = fract(own.y * 5.3);
    // (Each district has seen more or less sun.)
    let age = 1.0 + 0.35 * quarter;
    var steel = mix(vec3f(0.098, 0.093, 0.088), vec3f(0.128, 0.104, 0.082), h) * (0.80 + 0.45 * worn) * age;
    if (h > 0.90) { steel = vec3f(0.150, 0.062, 0.036) * age; }
    if (h < 0.10) { steel = vec3f(0.070, 0.082, 0.088) * age; }
    var pale = mix(vec3f(0.255, 0.238, 0.212), vec3f(0.215, 0.180, 0.142), fract(own.x * 13.1)) * (0.80 + 0.35 * worn) * age;
    pale = mix(pale, c * 1.05, 0.25);
    let bare = vec3f(0.27, 0.245, 0.215);
    let ochre = mix(vec3f(0.470, 0.215, 0.018), vec3f(0.400, 0.150, 0.026), fract(own.y * 17.9)) * (0.85 + 0.25 * fract(own.x * 3.31));
    var alb = steel;
    switch (id) {
        case 0: { alb = steel * 0.88; }
        case 2: { alb = pale; }
        case 3: { alb = mix(steel, pale, 0.12 + 0.20 * worn); }
        case 4: { alb = yards_plate(steel, pale, own, tone.xy); }
        case 5: { alb = yards_deck(own, tone.xy); }
        case 6: { alb = ochre; }
        // (Lattices: rust-black, some of them red lead.)
        case 7: { alb = select(vec3f(0.066, 0.056, 0.048), vec3f(0.190, 0.052, 0.028), fract(own.x * 29.3) > 0.80); }
        case 8: { alb = mix(steel, bare * 0.6, 0.35); }
        case 9: { alb = mix(steel, vec3f(g) * 0.4, 0.3) * 0.80; }
        default: {}
    }
    return Made(pale, steel, bare, alb, 0.0);
}

// Freight and hulls: one paint to a house, one to a ship.
fn yards_paint(own: vec2f) -> vec3f {
    let h = grain3(vec3f(7.0, floor(own * 97.0))).x;
    if (h < 0.24) { return vec3f(0.42, 0.175, 0.020); }
    if (h < 0.46) { return vec3f(0.205, 0.048, 0.026); }
    if (h < 0.62) { return vec3f(0.050, 0.088, 0.105); }
    if (h < 0.84) { return vec3f(0.205, 0.196, 0.182); }
    return vec3f(0.115, 0.100, 0.085);
}

// Its lamps: what looks up is the mouth of a stack; the others hard and white to work by, or the fire of
// a hall seen through its doors. `hard`: the white ones.
fn yards_lamp(hard: bool, up: f32, own: vec2f, at: vec3f, night: f32) -> vec3f {
    if (up > 0.75) {
        let t = u.cam.w * 1.7 + own.x * 40.0;
        let fire = 0.75 + 0.18 * sin(t + at.x * 0.7) + 0.12 * sin(2.7 * t + at.z);
        return vec3f(1.0, 0.24, 0.035) * fire * (0.10 * u.sun.w + 0.50 * night);
    }
    if (hard) { return vec3f(0.80, 0.93, 1.0) * (0.10 * u.sun.w + 1.05 * night); }
    return vec3f(1.0, 0.46, 0.13) * (0.8 + 0.3 * own.y) * (0.05 * u.sun.w + 0.34 * night);
}

// Behind its windows it is cold and white, or sodium.
fn yards_window(h: f32) -> vec3f {
    if (h < 0.46) { return vec3f(0.78, 0.92, 1.0); }
    if (h < 0.72) { return vec3f(1.0, 0.86, 0.62); }
    return u.city.rgb * vec3f(1.0, 0.86, 0.75);
}

// How many are lit, how strongly: a yard never stops, but works in one hall at a time.
fn yards_lights(id: i32, own: vec2f, high: f32) -> vec2f {
    let h = fract(own.y * 7.9 + own.x * 3.3);
    let awake = select(select(0.26, 0.80, h > 0.72), 0.04, h < 0.24);
    let low = mix(0.80, 1.7, smoothstep(DECK_AT + 60.0, DECK_AT - 60.0, high)) * mix(1.0, 1.5, smoothstep(250.0, 700.0, high));
    if (id == 9) { return vec2f(0.70, 0.34); }
    if (id == 4) { return vec2f(min(awake * 0.35, 0.3), 0.12); }
    if (id == 5) { return vec2f(0.95, 0.20); }
    if (id == 8) { return vec2f(0.25 * step(0.24, h), 0.14); }
    return vec2f(min(awake * low, 0.95), 0.24);
}

// The flood lights of a quay on its deck (`plaza` in recettes_consortium.py): `uv` in metres of the mesh.
fn yards_quay(uv: vec2f) -> vec3f {
    var at = array<vec2f, 6>(vec2f(-18.0, 14.0), vec2f(0.0, 14.0), vec2f(-18.0, -6.0), vec2f(0.5, -48.0), vec2f(49.0, 14.0), vec2f(-49.0, -5.0));
    var sum = 0.0;
    for (var k = 0; k < 6; k++) {
        let d = uv - at[k];
        sum += pow(1.0 + dot(d, d) / 150.0, -1.5);
    }
    return vec3f(0.80, 0.93, 1.0) * sum;
}

// The carried cities: concrete left as the boards made it, grey or a little warm by the sand of the day
// it was poured, never painted. Dark steel left to rust.
fn carried_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let c = city_stone(tone);
    let h = clamp(fract(own.x * 7.7 + own.y * 3.1) + 0.5 * quarter, 0.0, 1.0);
    let worn = fract(own.y * 5.3);
    var raw = mix(vec3f(0.268, 0.268, 0.266), vec3f(0.318, 0.292, 0.252), h) * (0.78 + 0.40 * worn) * (1.0 + 0.25 * quarter);
    // (One in nine of a darker, blue-black mix; one in fourteen nearly white.)
    if (h > 0.89) { raw = vec3f(0.150, 0.152, 0.156) * (0.9 + 0.3 * worn); }
    if (h < 0.07) { raw = vec3f(0.420, 0.405, 0.372); }
    raw = mix(raw, c, 0.12);
    let steel = mix(vec3f(0.060, 0.052, 0.046), vec3f(0.150, 0.066, 0.034), fract(own.x * 13.1) * 0.8);
    var alb = raw;
    switch (id) {
        // (What the hammer has broken is warmer and lighter than the skin.)
        case 0: { alb = raw * vec3f(1.12, 1.06, 0.98); }
        case 1: { alb = raw * 0.94; }
        case 2: { alb = raw * 1.02; }
        case 3: { alb = raw * 1.06; }
        case 4: { alb = mix(raw, vec3f(0.19, 0.187, 0.180), 0.42) * 1.06; }
        case 5: { alb = mix(raw, vec3f(0.26, 0.245, 0.222), 0.55) * 0.80; }
        case 6: { alb = raw; }
        case 7: { alb = steel; }
        case 8: { alb = mix(steel, raw, 0.30); }
        case 9: { alb = raw * 0.52; }
        default: {}
    }
    return Made(raw, steel * 1.4, steel, alb, 0.0);
}

// Light only in the hollows: the amber of stairs and undersides.
fn carried_lamp(own: vec2f, night: f32) -> vec3f {
    return mix(vec3f(1.0, 0.50, 0.17), vec3f(1.0, 0.70, 0.40), fract(own.y * 9.7)) * (0.045 * u.sun.w + 0.26 * night);
}

// Behind its windows it is warm: bulbs, a few white rooms.
fn carried_window(h: f32) -> vec3f {
    if (h < 0.55) { return vec3f(1.0, 0.60, 0.27); }
    if (h < 0.84) { return vec3f(1.0, 0.76, 0.48); }
    return vec3f(0.92, 0.94, 0.96);
}

// How many are lit, how strongly: flats, most of them asleep early; a house in six stays up. The rooms under
// a corbel and those low over the streets more than the rest.
fn carried_lights(id: i32, own: vec2f, high: f32) -> vec2f {
    let h = fract(own.y * 7.9 + own.x * 3.3);
    let awake = select(select(0.17, 0.52, h > 0.83), 0.035, h < 0.30);
    let low = mix(0.70, 1.8, smoothstep(DECK_AT + 60.0, DECK_AT - 60.0, high)) * mix(1.0, 1.4, smoothstep(250.0, 700.0, high));
    if (id == 1) { return vec2f(0.55, 0.16); }
    if (id == 9) { return vec2f(0.60, 0.28); }
    if (id == 4) { return vec2f(min(awake * 0.5, 0.25), 0.12); }
    if (id == 5) { return vec2f(0.9, 0.12); }
    return vec2f(min(awake * low, 0.95), 0.21);
}
