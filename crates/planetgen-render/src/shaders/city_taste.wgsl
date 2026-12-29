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
    return mix(steel * 0.82, pale * 0.62, step(share, fract(own.y * 12.7 + own.x))) * hue * 1.18;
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

// The roofs of the towns of glass: gravel, pale pavers, slabs, sheets that drink the sun, brick, boards. A
// district has two of them it likes best.
fn panes_roof(own: vec2f, zone: vec2f) -> vec3f {
    let h = fract(own.y * 12.7 + own.x);
    var k = fract(own.x * 21.3 + zone.x * 2.0);
    let mine = fract(own.y * 27.1 + own.x * 3.7);
    if (mine < 0.34) { k = fract(zone.x * 7.0 + zone.y * 3.0); } else if (mine < 0.52) { k = fract(zone.y * 11.0); }
    if (k < 0.20) { return mix(vec3f(0.185, 0.185, 0.182), vec3f(0.262, 0.255, 0.240), h); }
    if (k < 0.40) { return vec3f(0.440, 0.436, 0.424) * (0.80 + 0.30 * h); }
    if (k < 0.58) { return mix(vec3f(0.150, 0.146, 0.142), vec3f(0.330, 0.318, 0.300), h); }
    if (k < 0.67) { return vec3f(0.040, 0.058, 0.096) * (0.85 + 0.5 * h); }
    if (k < 0.75) { return vec3f(0.092, 0.094, 0.098) * (0.8 + 0.5 * h); }
    if (k < 0.84) { return vec3f(0.300, 0.140, 0.088) * (0.75 + 0.4 * h); }
    if (k < 0.93) { return vec3f(0.330, 0.245, 0.150) * (0.75 + 0.4 * h); }
    return vec3f(0.105, 0.170, 0.168) * (0.8 + 0.4 * h);
}

// The metals of the towns of steel. Half the houses are of the grey they all once were; of the others most
// have that of their district: brushed, rusted to the core, black from the fire, blue from the heat, bronze,
// copper gone green, or enamelled white.
fn steel_metal(own: vec2f, zone: vec2f) -> vec4f {
    let k = fract(own.y * 23.7 + own.x * 5.1);
    var t = fract(zone.x * 5.0 + zone.y * 3.0);
    if (k > 0.80) { t = fract(k * 29.0 + own.x); } else if (k > 0.44) { t = 0.0; }
    // (w: how much of it is its own colour.)
    if (t < 0.24) { return vec4f(0.074, 0.092, 0.113, 0.0); }
    if (t < 0.40) { return vec4f(0.245, 0.258, 0.272, 0.92); }
    if (t < 0.55) { return vec4f(0.150, 0.076, 0.044, 0.92); }
    if (t < 0.65) { return vec4f(0.026, 0.028, 0.033, 0.90); }
    if (t < 0.76) { return vec4f(0.056, 0.078, 0.118, 0.88); }
    if (t < 0.86) { return vec4f(0.178, 0.132, 0.074, 0.90); }
    if (t < 0.94) { return vec4f(0.092, 0.132, 0.117, 0.88); }
    return vec4f(0.420, 0.425, 0.420, 0.92);
}
// The decks of the towns of steel: plates one a shade off the other, half of them of the metal of the house.
fn steel_roof(own: vec2f, zone: vec2f) -> vec3f {
    let h = fract(own.y * 12.7 + own.x);
    var c = mix(vec3f(0.050, 0.063, 0.079), vec3f(0.090, 0.109, 0.130), h) * (0.80 + 0.4 * zone.x);
    if (h > 0.86) { c = vec3f(0.066, 0.072, 0.080); }
    let m = steel_metal(own, zone);
    return mix(c, m.rgb * (0.70 + 0.35 * h), m.w * select(0.45, 0.88, fract(own.x * 9.7) > 0.45));
}
// How much of a roof of theirs is planted, seen from so far that no tree shows.
fn planted(c: vec3f, own: vec2f) -> vec3f { return mix(c, vec3f(0.060, 0.092, 0.032), 0.14 + 0.62 * fract(own.y * 6.1)); }
// The terraces of the towns to come: pale paving, sand or grey by districts.
fn shells_roof(own: vec2f, zone: vec2f) -> vec3f {
    let h = fract(own.y * 12.7 + own.x);
    var c = mix(vec3f(0.400, 0.392, 0.372), vec3f(0.430, 0.385, 0.315), clamp(zone.y + 0.5 * (h - 0.5), 0.0, 1.0));
    if (h > 0.80) { c = vec3f(0.255, 0.262, 0.268); }
    return c * (0.86 + 0.25 * fract(own.x * 21.3));
}
