// The map of a city seen from above (town/map.rs), read by the look from orbit and by the ground far
// from a low flight.

// (The first four: the sheets, middle.w 0 where there are none. Then the city itself, `ChartU` in town/map.rs.)
struct Chart {
    middle: vec4f, x: vec4f, y: vec4f, more: vec4f,
    rock: vec4f,   // its colours; w: the style it is built in
    beach: vec4f,
    trop: vec4f,
    mean: vec4f,   // of all its roofs; w: how much of a lot they cover
    accord: vec4f, // what brings the roofs and the fields from orbit to one hue: of the roofs,
    gain: vec4f,   // of the fields
    plan: vec4f,   // districts across a face, shares of rings and of combs, provinces across a face
    dice: vec4u,   // where its dice start
    giants: array<vec4f, 41>, // its great rings and axes (city_tint.wgsl)
    trades: array<vec4f, 3>, // up to where a throw means each trade (plan::Temper); then its centres of affairs (plan::core), its lands of works (plan::forge)
}
@group(CHART) @binding(0) var<uniform> chart: Chart;
@group(CHART) @binding(1) var chart_colours: texture_2d_array<f32>;
@group(CHART) @binding(2) var chart_heights: texture_2d_array<f32>;
@group(CHART) @binding(3) var chart_soft: sampler;

fn giant_table(i: i32) -> vec4f { return chart.giants[i]; }

struct Mapped { colour: vec3f, high: f32, there: f32 }

fn chart_place(d: vec3f) -> vec2f { return vec2f(dot(d, chart.x.xyz), dot(d, chart.y.xyz)) / max(dot(d, chart.middle.xyz), 1e-3); }
fn chart_uv(q: vec2f) -> vec2f { return vec2f(0.5 + 0.5 * q.x, 0.5 - 0.5 * q.y); }

// What it shows at a direction, over `fp` metres.
fn mapped(d: vec3f, fp: f32) -> Mapped {
    if (chart.middle.w < 0.5 || dot(d, chart.middle.xyz) < 0.5) { return Mapped(vec3f(0.0), 0.0, 0.0); }
    let q = chart_place(d);
    let far = q / chart.more.x;
    let near_ = smoothstep(0.98, 0.86, max(abs(q.x), abs(q.y)));
    let there = smoothstep(0.98, 0.80, length(far));
    if (there <= 0.0) { return Mapped(vec3f(0.0), 0.0, 0.0); }
    let lod = max(log2(fp / chart.more.y) + 0.10, 0.0);
    var c = vec4f(0.0);
    if (near_ < 1.0) {
        let l = max(lod - log2(chart.more.x), 0.0);
        c = vec4f(textureSampleLevel(chart_colours, chart_soft, chart_uv(far), 1, l).rgb, textureSampleLevel(chart_heights, chart_soft, chart_uv(far), 1, l).r);
    }
    if (near_ > 0.0) {
        c = mix(c, vec4f(textureSampleLevel(chart_colours, chart_soft, chart_uv(q), 0, lod).rgb, textureSampleLevel(chart_heights, chart_soft, chart_uv(q), 0, lod).r), near_);
    }
    return Mapped(c.rgb, c.a, there);
}

// Metres over the floor of the streets, about.
fn chart_high(q: vec2f, lod: f32) -> f32 {
    let h = textureSampleLevel(chart_heights, chart_soft, chart_uv(q), 0, lod).r;
    return h * h * 2600.0;
}

// Whether the sun reaches it past what stands around: `l`, planet-fixed.
fn chart_lit(d: vec3f, l: vec3f, fp: f32) -> f32 {
    let q = chart_place(d);
    let c = dot(l, d);
    if (max(abs(q.x), abs(q.y)) > 0.94 || c < 0.0) { return 1.0; }
    let side = l - d * c;
    let s = max(length(side), 1e-3);
    let rise = c / s;
    let way = vec2f(dot(side, chart.x.xyz), dot(side, chart.y.xyz)) / (s * chart.more.z);
    let lod0 = max(log2(fp / chart.more.y), 0.0);
    let h0 = chart_high(q, lod0);
    var shade = 0.0;
    var t = max(fp, chart.more.y) * 1.3;
    for (var i = 0; i < 11; i++) {
        let up = chart_high(q + way * t, max(log2(t * 0.22 / chart.more.y), lod0)) - h0;
        shade = max(shade, smoothstep(0.0, 0.25 * rise * t + 12.0, up - rise * t));
        t *= 1.62;
        if (rise * t > 2600.0) { break; }
    }
    // (As small as a pixel, shadows are but a share of it.)
    return 1.0 - shade * mix(1.0, 0.5, smoothstep(40.0, 200.0, fp));
}

// The roofs as they lie there, seen from above: the colour of the province, the mottles of the quarters,
// the snow. `p`: the place on the lattice of the noise, metres.
fn town_above(d: vec3f, p: vec3f, seen: Mapped, fp: f32) -> vec3f {
    giant_fp = max(fp, 1.0);
    // (The light of the sky is greyer to the ground in the town on a floor, `greyed` in ground_city_towns.wgsl: as much here.)
    let neutral = select(vec3f(1.0), vec3f(1.13, 1.05, 0.95), chart.rock.w > 9.5);
    let c = neutral * seen.colour * cold(i32(chart.rock.w + 0.5), province_at(d, chart.more.z, chart.more.w)) * (1.0 + 0.40 * mottled(p) * smoothstep(1700.0, 600.0, fp));
    var snow = old_frost(d, p);
    if (may_snow(d)) { snow = max(snow, seasonal_cover(d, 0.0).x); }
    if (snow <= 0.0) { return c; }
    // (The pavement of the town on a floor is cleared, `cleared` in ground_city_tones.wgsl: told by its dark, 0.11 of the
    // rock against 0.7 and more, as the sheets do not all have the same heights.)
    let grey = vec3f(0.30, 0.55, 0.15);
    let roofs = clamp((dot(seen.colour, grey) / max(dot(chart.rock.rgb, grey), 1e-3) - 0.14) / 0.46, 0.0, 1.0);
    let on = select(smoothstep(0.03, 0.20, seen.high), roofs, chart.rock.w > 9.5);
    return mix(c, vec3f(0.80, 0.84, 0.89), 0.8 * snow * on);
}
