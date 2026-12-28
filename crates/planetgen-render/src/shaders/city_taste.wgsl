// What the roofs of the other styles than the first are painted, district by district: for the ground
// (ground_city_styles.wgsl) and for its map from above (city_map.wgsl) alike.

// Of a district (`zone`, its two numbers), the yards' decks: red lead, bare steel, pale and dusty, oily black,
// or a green gone grey; and one deck in three as it likes.
fn yards_deck(own: vec2f, zone: vec2f) -> vec3f {
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let k = fract(own.y * 9.7 + own.x * 2.3);
    var t = fract(zone.x * 3.0 + zone.y * 7.0);
    if (k > 0.70) { t = fract(k * 23.0); }
    if (t < 0.30) { return mix(vec3f(0.225, 0.074, 0.040), vec3f(0.165, 0.092, 0.062), h); }
    if (t < 0.52) { return mix(vec3f(0.104, 0.106, 0.104), vec3f(0.142, 0.132, 0.118), h); }
    if (t < 0.72) { return mix(vec3f(0.262, 0.214, 0.152), vec3f(0.205, 0.166, 0.120), h); }
    if (t < 0.86) { return vec3f(0.062, 0.058, 0.054) * (0.8 + 0.5 * h); }
    return mix(vec3f(0.084, 0.108, 0.086), vec3f(0.116, 0.124, 0.098), h);
}
// Their plates: `steel` dark, `pale` weathered, more of one or of the other.
fn yards_plate(steel: vec3f, pale: vec3f, own: vec2f, zone: vec2f) -> vec3f {
    let share = mix(0.88, 0.40, fract(zone.y * 5.0 + zone.x));
    let hue = mix(vec3f(0.92, 1.0, 1.06), vec3f(1.14, 0.98, 0.80), fract(zone.x * 11.0));
    return mix(steel * 0.82, pale * 0.62, step(share, fract(own.y * 12.7 + own.x))) * hue;
}

// The roofs of the racks: tar, sheets of old paint, some of the colour of the district.
fn racks_roof(own: vec2f, zone: vec2f) -> vec3f {
    let h = fract(own.y * 12.7 + own.x);
    var c = mix(vec3f(0.072, 0.070, 0.074), vec3f(0.112, 0.106, 0.104), fract(own.x * 21.3));
    if (h > 0.62) {
        let k = fract(zone.x * 5.0 + 0.3 * zone.y + 0.35 * step(0.86, h));
        var hue = vec3f(0.052, 0.120, 0.126);
        if (k > 0.25) { hue = vec3f(0.215, 0.080, 0.036); }
        if (k > 0.46) { hue = vec3f(0.215, 0.192, 0.156); }
        if (k > 0.72) { hue = vec3f(0.125, 0.038, 0.062); }
        c = mix(c, hue, 0.75);
    }
    return c;
}
