// What the cities of another style than the first have of their own (flora_city::Style): their matters,
// and the light they work by.

// The yards: steel painted dark, pale plates gone rusty, ochre on the edges that lead, red-brown decks.
// Little of it is the world's own colour: it is paint.
fn yards_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let c = city_stone(tone);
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
        case 4: { alb = mix(steel * 0.82, pale * 0.62, step(0.68, fract(own.y * 12.7 + own.x))); }
        // (Red lead, or what is left of it; one deck in three was never painted.)
        case 5: {
            let k = fract(own.y * 9.7 + own.x * 2.3);
            alb = mix(vec3f(0.225, 0.074, 0.040), vec3f(0.165, 0.092, 0.062), h);
            if (k > 0.52) { alb = mix(vec3f(0.128, 0.098, 0.076), vec3f(0.158, 0.132, 0.104), h); }
            if (k > 0.82) { alb = vec3f(0.076, 0.070, 0.064) * (0.8 + 0.5 * h); }
        }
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
