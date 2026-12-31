// What tints a town by the place it stands in, the same on its map, from orbit and house by house:
// ground_city.wgsl (sow and draw), city_mapped.wgsl (the readers of the map).

// ---------------------------------------------------------------- the giants
//
// What of a city shows from far out in space, and stands on the ground: a few hubs, each in its wheel of
// rings, and the great axes from hub to hub. A ring or an axis is a band of pale quarters thirty to fifty-five
// kilometres wide, a canyon along each of its edges, and behind it a wall of towers (plan::wall, which has the
// same widths). Pits ten kilometres wide were a hole in the town: the pale roofs do to show it. Nothing else knows of them: the houses (cleft_at and tint_of), the map and
// the look from orbit all ask here, so that they lie in the same place for all.

const HUBS: i32 = 8;
// Half the width of a band, metres: of the outer ring, the inner ones, the axes; and of the canyons along it.
const OUTER: f32 = 27000.0;
const INNER: f32 = 16000.0;
const AXIS: f32 = 17500.0;
const CANYON: f32 = 600.0;
// The heart of a hub: a round pit in a disc.
const HEART: vec2f = vec2f(2500.0, 70000.0);
// The hue of their roofs, over that of the others.
const GIANT_HUE: vec3f = vec3f(2.35, 2.0, 1.42);
// And of the quarters that lie in the great straight clefts of the fields, once pits twenty kilometres wide.
const DARK_HUE: vec3f = vec3f(0.42, 0.44, 0.50);

// Metres a pixel, where one asks from afar.
var<private> giant_fp: f32 = 60.0;
// The share of a pixel that what reaches `half` metres to both sides covers, its middle `x` away.
fn giant_cover(x: f32, half: f32) -> f32 {
    let a = abs(x);
    return clamp((min(a + giant_fp * 0.5, half) - max(a - giant_fp * 0.5, -half)) / giant_fp, 0.0, 1.0);
}
// (x: its canyons; y: the band between them.)
fn giant_band(x: f32, half: f32) -> vec2f {
    return vec2f(giant_cover(abs(x) - half, CANYON), giant_cover(x, half));
}

// How much of a place lies in one of their canyons (x), in one of their bands (y). `R`: radius of the planet,
// metres; `whole`: how the world is built (none where towns stand apart).
// (Asked twice for each house, once for the pits and once for the hue: worked out once.)
var<private> giant_last: vec4f = vec4f(0.0);
var<private> giant_said: vec2f = vec2f(0.0);
fn giants_at(d: vec3f, R: f32, whole: f32) -> vec2f {
    if (whole < -0.5) { return vec2f(0.0); }
    if (any(giant_last != vec4f(d, giant_fp))) {
        giant_last = vec4f(d, giant_fp);
        giant_said = giants_of(d, R);
    }
    return giant_said;
}
// (Where they lie, `giant_table`, is worked out once on the processor: plan::giants. First the hubs, w the
// radius of their outer ring; then two lines for each axis, across it and towards its middle; last how many.)
fn giants_of(d: vec3f, R: f32) -> vec2f {
    var o = vec2f(0.0);
    var near_ = 1e9;
    for (var i = 0; i < HUBS; i++) {
        let h = giant_table(i);
        let to = d - h.xyz;
        let far = h.w + (OUTER + CANYON + giant_fp) / R;
        if (dot(to, to) > far * far) { continue; }
        let x = length(to) * R;
        let r = h.w * R;
        near_ = min(near_, x);
        o = max(o, giant_band(x - r, OUTER));
        o = max(o, giant_band(x - 0.70 * r, INNER));
        o = max(o, giant_band(x - 0.40 * r, INNER));
        o = max(o, vec2f(giant_cover(x, HEART.x), giant_cover(x, HEART.y)));
    }
    // (The axes end at the disc of a hub.)
    if (near_ < HEART.y) { return o; }
    let reach = (AXIS + CANYON + giant_fp) / R;
    let many = i32(giant_table(40).x);
    for (var i = 0; i < many; i++) {
        let x = dot(d, giant_table(HUBS + 2 * i).xyz);
        if (abs(x) > reach) { continue; }
        let m = giant_table(HUBS + 2 * i + 1);
        if (dot(d, m.xyz) > m.w) { o = max(o, giant_band(x * R, AXIS)); }
    }
    return o;
}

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
    let band = giants_at(d, R, whole).y;
    let deep = textureSampleLevel(albedo_tex, lin, d, max(log2(giant_fp / texel), 0.0)).a;
    let giant = mix(mix(vec3f(1.0), DARK_HUE, cleft_of(deep, giant_fp)), GIANT_HUE, band);
    return giant * mix(vec3f(1.0), mix(vec3f(dot(r, vec3f(0.30, 0.55, 0.15))), r, 0.5), land);
}

// The towns of steel are of one hue wherever they stand: of what tints a place they only take how light it is, and half of that.
fn cold(style: i32, tint: vec3f) -> vec3f {
    if (style != 9) { return tint; }
    return vec3f(sqrt(max(dot(tint, vec3f(0.30, 0.55, 0.15)), 0.0)));
}

// How much of a place lies in one of the great clefts that part whole provinces, by the depth the fields
// have there (city.wgsl, `trench`): quarters with dark roofs. `fp`: metres a pixel; over many kilometres a cleft
// is but a share of it, and as much less deep.
fn cleft_of(trench: f32, fp: f32) -> f32 {
    return mix(smoothstep(1.7, 2.6, trench), clamp((trench - 1.0) / 2.5, 0.0, 1.0), smoothstep(5000.0, 20000.0, fp));
}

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

// The cold light of a town of steel is that of its planet: `was` is the hue it has under the first.
fn chilled(was: vec3f) -> vec3f {
    let own = u.city2.rgb / vec3f(0.456, 0.716, 1.0);
    let hue = was * own * dot(was, vec3f(0.30, 0.55, 0.15)) / max(dot(was * own, vec3f(0.30, 0.55, 0.15)), 1e-3);
    // (Never quite as deep as its lamps: the depths would glow like lava.)
    return mix(vec3f(dot(hue, vec3f(0.30, 0.55, 0.15))), hue, select(0.55, 1.0, all(abs(own - 1.0) < vec3f(0.03))));
}

// What lights the depths: the ember of the lower city, redder and redder.
fn ember_of(style: i32, deep: f32) -> vec3f {
    // (Rose, then violet, under the racks.)
    if (style == 2) { return mix(vec3f(0.56, 0.20, 0.28), vec3f(0.26, 0.16, 0.46), smoothstep(90.0, 1100.0, deep)); }
    // (Ice blue, then deep blue, under the glass; blue-green, then gold, under the shells.)
    if (style == 7) { return mix(vec3f(0.20, 0.46, 0.66), vec3f(0.12, 0.26, 0.62), smoothstep(120.0, 1300.0, deep)); }
    if (style == 8) { return mix(vec3f(0.16, 0.56, 0.62), vec3f(0.90, 0.46, 0.16), smoothstep(150.0, 1000.0, deep)); }
    if (style == 9) { return chilled(mix(vec3f(0.42, 0.52, 0.60), vec3f(0.26, 0.50, 0.58), smoothstep(200.0, 1500.0, deep))); }
    // (Paler and cooler under the ice.)
    let warm = mix(mix(u.city.rgb, vec3f(1.0, 0.52, 0.20), 0.55), u.city2.rgb, 0.55 * frost_world());
    return mix(warm, warm * vec3f(1.0, 0.62, 0.42), smoothstep(200.0, 2600.0, deep));
}

// The glow that wells up from the lowest quarters: the same lamps day and night, but an eye used to
// the day needs far more of it to see any. Shown from the ground (ground_city.wgsl) and from orbit (planet_city.wgsl).
const WELL_DAY: f32 = 0.400;
const WELL_NIGHT: f32 = 0.040;
// Its colour: the ember of the town; under the steel a cold white that turns to blue-green.
fn well_of(style: i32, deep: f32) -> vec3f {
    if (style == 9) { return chilled(mix(vec3f(0.32, 0.42, 0.50), vec3f(0.24, 0.52, 0.60), smoothstep(150.0, 1100.0, deep))); }
    return ember_of(style, deep);
}

// ---- the light of the town on itself, by night (ground_city_tones.wgsl; from orbit planet_city.wgsl)

// What millions of lamps send back from the air and from wall to wall: nothing above the deck is quite black.
const TOWN_FILL: f32 = 0.016;
// Projectors: at the foot of a tier, up the wall; on a mast, down on a roof.
const TOWN_WASH: f32 = 0.110;
const TOWN_POOL: f32 = 0.075;

fn projector_of(s: i32, cool: bool) -> vec3f {
    if (s == 7) { return select(vec3f(0.72, 0.88, 1.0), vec3f(0.34, 0.74, 0.90), cool); }
    if (s == 8) { return select(vec3f(1.0, 0.84, 0.60), vec3f(0.62, 0.90, 1.0), cool); }
    if (s == 9) { return chilled(select(vec3f(0.82, 0.92, 1.0), vec3f(0.40, 0.86, 0.92), cool)); }
    if (s == 3) { return select(vec3f(1.0, 0.60, 0.30), vec3f(0.80, 0.93, 1.0), cool); }
    return select(vec3f(1.0, 0.68, 0.38), vec3f(0.92, 0.94, 0.96), cool);
}
// (The brightest styles need less of it.)
fn share_of(s: i32) -> f32 {
    if (s == 7) { return 0.45; }
    if (s == 2) { return 0.60; }
    if (s == 8) { return 0.42; }
    if (s == 1) { return 0.68; }
    if (s == 3) { return 0.42; }
    return 1.0;
}
fn fill_of(s: i32, up_: f32) -> vec3f {
    // (Warm from the streets below, bluer from the sky above.)
    return mix(projector_of(s, false), vec3f(0.62, 0.78, 1.0), 0.30 + 0.30 * up_) * TOWN_FILL * share_of(s) * u.tune.x * u.tune.y;
}
