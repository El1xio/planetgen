// What tints a town by the place it stands in, the same on its map, from orbit and house by house:
// ground_city.wgsl (sow and draw), city_mapped.wgsl (the readers of the map).

// The colour of the province a place lies in, over that of the land around: what the fields from orbit
// tell of a city. `R`: radius of the planet, metres; `whole`: how the world is built (Chart.more.w).
// (Over sixty kilometres: finer than that one would see the streets the fields paint, that nobody finds there.)
// (By a coast the sea would be counted for land, and turn every roof yellow.)
fn province_at(d: vec3f, R: f32, whole: f32) -> vec3f {
    if (whole < -0.5) { return vec3f(1.0); }
    let texel = 1.5708 / f32(textureDimensions(albedo_tex).x) * R;
    let l = vec2f(max(log2(60000.0 / texel), 0.0), max(log2(500000.0 / texel), 0.0));
    let near_ = textureSampleLevel(albedo_tex, lin, d, l.x).rgb;
    let wide = textureSampleLevel(albedo_tex, lin, d, l.y).rgb;
    let wet = vec2f(textureSampleLevel(material_tex, lin, d, l.x).r, textureSampleLevel(material_tex, lin, d, l.y).r);
    let r = clamp((near_ + 0.02) / (wide + 0.02), vec3f(0.72), vec3f(1.35));
    let land = (1.0 - smoothstep(0.01, 0.10, wet.x)) * (1.0 - smoothstep(0.01, 0.14, wet.y));
    return mix(vec3f(1.0), mix(vec3f(dot(r, vec3f(0.30, 0.55, 0.15))), r, 0.5), land);
}

// How much of a place lies in one of the great clefts that part whole provinces, by the depth the fields
// have there (city.wgsl, `trench`): nothing stands in them, from space down to the street.
fn cleft_of(trench: f32) -> f32 { return smoothstep(1.7, 2.6, trench); }

// A kilometre or two paler or darker than the next. `p`: metres, on the lattice of the noise.
fn mottled(p: vec3f) -> f32 { return noised((p + 311.0) / 4096.0, 8).x; }

fn frost_world() -> f32 { return smoothstep(-0.45, -0.68, u.clim.y); }

// What never quite melts on a world as cold as that, `d`: planet-fixed: frost in patches, more of it
// towards the poles, on whatever faces up.
fn old_frost(d: vec3f, p: vec3f) -> f32 {
    let cold = frost_world();
    if (cold <= 0.0) { return 0.0; }
    let w = noised((p + 57.0) / 512.0, 64).x + 0.6 * noised((p + 5.0) / 128.0, 256).x;
    return cold * clamp(0.42 + 0.9 * abs(d.y) + 0.9 * w, 0.0, 0.92);
}

// Whether it may snow there at all: most cities never see any, and to know how much costs a lot.
fn may_snow(d: vec3f) -> bool {
    if (u.simu.x < 0.5 || u.clim2.z < 0.5) { return false; }
    return textureSampleLevel(sim_a, lin, d, 2, 0.0).x < 0.30;
}

// What lights the depths: the ember of the lower city, redder and redder.
fn ember_of(style: i32, deep: f32) -> vec3f {
    // (Rose, then violet, under the racks.)
    if (style == 2) { return mix(vec3f(0.58, 0.13, 0.30), vec3f(0.24, 0.11, 0.56), smoothstep(90.0, 1100.0, deep)); }
    // (Ice blue, then violet, under the glass; blue-green, then gold, under the shells.)
    if (style == 7) { return mix(vec3f(0.20, 0.46, 0.66), vec3f(0.30, 0.17, 0.62), smoothstep(120.0, 1300.0, deep)); }
    if (style == 8) { return mix(vec3f(0.16, 0.56, 0.62), vec3f(0.90, 0.46, 0.16), smoothstep(150.0, 1000.0, deep)); }
    if (style == 9) { return mix(vec3f(0.42, 0.52, 0.60), vec3f(0.62, 0.42, 0.24), smoothstep(200.0, 1500.0, deep)); }
    // (Paler and cooler under the ice.)
    let warm = mix(mix(u.city.rgb, vec3f(1.0, 0.52, 0.20), 0.55), u.city2.rgb, 0.55 * frost_world());
    return mix(warm, warm * vec3f(1.0, 0.62, 0.42), smoothstep(200.0, 2600.0, deep));
}

// The glow that wells up from the lowest quarters: the same lamps day and night, but an eye used to
// the day needs far more of it to see any. Shown from the ground (ground_city.wgsl) and from orbit (planet_city.wgsl).
const WELL_DAY: f32 = 0.085;
const WELL_NIGHT: f32 = 0.0045;
// Its colour: the ember of the town, and the gold of furnaces under the steel.
fn well_of(style: i32, deep: f32) -> vec3f {
    if (style == 9) { return mix(vec3f(0.62, 0.36, 0.17), vec3f(1.0, 0.43, 0.14), smoothstep(150.0, 1100.0, deep)); }
    return ember_of(style, deep);
}
