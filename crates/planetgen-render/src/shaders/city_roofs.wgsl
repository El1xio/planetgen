// The colours of the roofs of a city from above: for its map (city_map.wgsl) and for the look from orbit
// (city_plan.wgsl), where `Q.` reads `chart.`.

// (As in ground_city_sow.wgsl.)
fn dice(s: u32) -> vec4f {
    var v = vec4u(s, s ^ 0x9E3779B9u, s * 1664525u, s + 77u) * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}
fn tone_of(zone: vec2f, r: vec4f) -> vec3f {
    if (Q.rock.w > 1.5) { return vec3f(zone, r.y); }
    let c = mix(Q.rock.rgb, Q.beach.rgb, clamp(0.06 + 0.34 * zone.x * zone.x + 0.22 * r.x * r.x * r.x, 0.0, 1.0));
    return mix(c, Q.trop.rgb, 0.16 * zone.y * zone.y) * (0.84 + 0.30 * r.y);
}
// What lies between the houses, seen from above: the dark of the streets, or a pavement.
fn between_houses() -> vec3f {
    if (Q.rock.w > 9.5) { return Q.rock.rgb * 0.11; }
    return dark() * 0.10;
}
fn dark() -> vec3f { return mix(Q.beach.rgb, vec3f(dot(Q.beach.rgb, vec3f(0.33))), 0.3); }

// A roof as `made_of` (ground_city_tones.wgsl) has it, less what dirt and shade take of it.
fn city_stone(c: vec3f) -> vec3f {
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let loud = (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(g, 1e-3);
    return mix(c, g * vec3f(1.06, 1.0, 0.90), smoothstep(0.35, 1.3, loud) * 0.75);
}
// (Of the yards: their decks, steel, pale plates, a share of ochre.)
fn yards_roof(own: vec2f, zone: vec2f) -> vec3f {
    let plate = yards_plate(vec3f(0.115, 0.104, 0.092), vec3f(0.262, 0.234, 0.198), own, zone);
    return mix(plate, yards_deck(own, zone), 0.38 + 0.25 * (fract(own.x * 21.3) - 0.5)) * 0.90 + vec3f(0.022, 0.010, 0.001);
}
// (Of the carried cities: their stained roofs, paving, the pale tops of parapets.)
fn carried_roof(own: vec2f) -> vec3f {
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let c = mix(vec3f(0.236, 0.236, 0.232), vec3f(0.268, 0.252, 0.222), h);
    return c * (0.80 + 0.36 * fract(own.x * 3.31));
}
// (With the gardens on them, on the worlds that are green: house_afar in ground_city_tones.wgsl.)
fn roof_of(tone: vec3f, own: vec2f) -> vec3f {
    let bare = bare_roof(tone, own);
    if (Q.rock.w > 6.5) { return bare; }
    return mix(bare, vec3f(0.062, 0.078, 0.032), 0.50 * Q.beach.w);
}
fn bare_roof(tone: vec3f, own: vec2f) -> vec3f {
    if (Q.rock.w > 0.5 && Q.rock.w < 1.5) { return carried_roof(own); }
    if (Q.rock.w > 1.5 && Q.rock.w < 2.5) { return racks_roof(own, tone.xy) * 0.95; }
    if (Q.rock.w > 9.5) { return floored_grey(own, tone.xy, Q.rock.rgb) * 1.10; }
    if (Q.rock.w > 8.5) { return steel_roof(own, Q.rock.rgb); }
    if (Q.rock.w > 7.5) {
        return planted(shells_roof(own, tone.xy) * 0.95, own);
    }
    if (Q.rock.w > 6.5) { return panes_roof(own, Q.rock.rgb) * 0.55; }
    if (Q.rock.w > 2.5) { return yards_roof(own, tone.xy); }
    let c = city_stone(tone);
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let h = fract(own.x * 7.7 + own.y * 3.1);
    var stone = c * vec3f(1.10, 1.11, 1.12);
    if (h > 0.46) { stone = c * vec3f(1.04, 0.92, 0.74); }
    if (h > 0.58) { stone = mix(c, vec3f(g), 0.75) * vec3f(0.60, 0.67, 0.76); }
    if (h > 0.86) { stone = mix(c, vec3f(g), 0.80) * vec3f(0.27, 0.29, 0.325); }
    if (h < 0.02) { stone = c * vec3f(1.34, 1.34, 1.33); }
    stone *= 0.84 + 0.34 * fract(own.x * 3.31);
    let plate = mix(vec3f(g), c, 0.35) * vec3f(0.62, 0.68, 0.76);
    let roof = mix(mix(stone, c * 0.92, 0.35), plate * 0.86, step(0.45, fract(own.y * 12.7 + own.x)) * 0.80);
    return roof * select(1.0, 0.50, fract(own.x * 21.3) > 0.90) * 0.86;
}
// The mean of the roofs of a district. (Sixteen of them, picked to have of every matter as much as thousands:
// with twelve taken blindly the metals of the towns of steel went missing, and all was grey from afar.)
fn roofs_of(zone: vec2f) -> vec3f {
    let tone = tone_of(zone, vec4f(0.63, 0.5, 0.0, 0.0));
    var sum = vec3f(0.0);
    for (var k = 0u; k < 16u; k++) { sum += roof_of(tone, dice(k * 40289u + 5u).xy); }
    return sum / 16.0;
}

