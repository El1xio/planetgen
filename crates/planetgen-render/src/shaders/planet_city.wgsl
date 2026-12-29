// What the look from orbit of a city world has more, close enough to it: its map (planet.wgsl calls
// these where lib.rs writes them in).

// How much of the map there is here, and of the plan worked out pixel by pixel further out
// (city_plan.wgsl); how much of the pixel its streets cover there.
var<private> charted: f32 = 0.0;
var<private> planned: f32 = 0.0;
var<private> streets: f32 = 0.0;
// How much of a great cleft it is, down to where the depths glow.
var<private> clefts: f32 = 0.0;

// Whether there is a town at all (built_at in ground_city.wgsl). `sea`: how much of the pixel is water;
// `trench`: how deep it lies (cleft_of: the fields keep their great clefts, and their light).
fn town_there(d: vec3f, sea: f32, trench: f32) -> f32 {
    let whole = 1.0 - cleft_of(trench);
    if (chart.more.w > 0.5) { return whole; }
    let dry = whole * (1.0 - smoothstep(0.35, 0.60, sea));
    if (chart.more.w > -0.5) { return dry; }
    return dry * smoothstep(0.006, 0.020, light_at(d, 700.0 / chart.more.z).x);
}

fn on_chart(d: vec3f, footprint: f32, sea: f32, trench: f32) -> Mapped {
    let fp = footprint * chart.more.z;
    var o = mapped(d, fp);
    // From high up its streets are too thin for it: the plan itself takes over.
    let up = (length(u.cam.xyz) - 1.0) * chart.more.z;
    o.there *= (1.0 - smoothstep(170000.0, 330000.0, up)) * (1.0 - smoothstep(170.0, 330.0, fp));
    if (o.there > 0.0) {
        o.there *= town_there(d, sea, trench);
        // (Over a hundred metres and more: in the narrow streets the roofs hide it.)
        clefts = o.there * smoothstep(0.050, 0.0, mapped(d, max(fp, 130.0)).high);
    }
    return o;
}

// The town further out: its colour, and how much of it there is.
fn from_plan(d: vec3f, footprint: f32, sea: f32, trench: f32) -> vec3f {
    let fp = footprint * chart.more.z;
    // (Nor on the far side of the globe, drawn before what hides it.)
    let at = to_world(d);
    if (charted > 0.999 || dot(at, u.cam.xyz - at) < 0.0) { return vec3f(0.0); }
    let o = plan_afar(d, fp);
    planned = o.there;
    if (planned > 0.0) { planned *= town_there(d, sea, trench); }
    streets = o.street;
    clefts = mix(planned * smoothstep(0.45, 1.0, o.street), clefts, charted);
    // (As high as a sheet of the map would have it: snow lies on the roofs alone.)
    return town_above(d, d * chart.more.z, Mapped(o.colour * chart.accord.rgb, 0.03 + 0.095 * (1.0 - min(1.6 * o.street, 1.0)), 1.0), fp);
}

fn calmer(x: f32) -> f32 {
    let over = max(x - 0.06, 0.0);
    return min(x, 0.06) + over / (1.0 + over / 0.07);
}
// The halo of the lights: from so close it hangs over the streets, not over whole provinces.
fn halo_at(d: vec3f, size: f32) -> vec2f {
    // (And of whole wards: the fields draw streets of their own, which nobody finds down there.)
    let town = max(charted, planned);
    let g = light_at(d, mix(size, max(size, 26000.0 / chart.more.z), town));
    return vec2f(mix(g.x, calmer(g.x), town), g.y);
}

// The light of the fields, gathered in the streets of the map.
fn town_light(d: vec3f, size: f32) -> vec2f {
    var own = light_at(d, size);
    if (planned > 0.0) {
        // (Of the fields the lights of a whole quarter, along its own avenues.)
        let far = light_at(d, max(size, 14000.0 / chart.more.z));
        own = mix(own, vec2f(max(far.x / (1.0 + 0.6 * far.x), 0.030) * (0.22 + 13.0 * streets), far.y), planned);
    }
    if (charted <= 0.0) { return own; }
    let wide = light_at(d, max(size, 14000.0 / chart.more.z));
    let street = 1.0 - smoothstep(0.02, 0.17, mapped(d, size * chart.more.z * 1.27).high);
    // (Somebody lives everywhere: no part of it is quite dark to one so close.)
    // (And the brightest districts, one glare from orbit, are streets again from here.)
    return mix(own, vec2f(max(calmer(wide.x), 0.030) * (0.05 + 8.0 * street * street * street * street), wide.y), charted);
}

// The picture lingers on the evening and the night as that of a low flight does (`longer` in
// low_city.wgsl), less and less from further up; and a low sun reddens.
fn city_shown(c: vec3f, mu: f32) -> vec3f {
    let up = (length(u.cam.xyz) - 1.0) * chart.more.z;
    let k = chart.middle.w * (1.0 - smoothstep(60000.0, 330000.0, up));
    let red = mix(vec3f(1.0), vec3f(1.10, 0.96, 0.84), smoothstep(0.42, 0.05, mu) * smoothstep(-0.10, 0.02, mu));
    // (And in its clefts the glow of the depths, as abyss_air in ground_city.wgsl shows it; lost from far up.)
    let well = clefts * (1.0 - smoothstep(40000.0, 330000.0, up)) * u.city.w * u.sun.w * 0.20 * mix(WELL_NIGHT, WELL_DAY, smoothstep(-0.10, 0.20, mu)) * well_of(i32(chart.rock.w + 0.5), 1200.0);
    // (Down in its streets hangs the blue of the air.)
    let air = charted * k * u.sun.w * vec3f(0.0011, 0.0014, 0.0034) * smoothstep(-0.12, 0.25, mu);
    return (c * mix(vec3f(1.0), vec3f(1.22), k * smoothstep(0.35, 0.05, mu) * smoothstep(-0.12, 0.0, mu)) + air + well) * mix(vec3f(1.0), red * (1.0 + 1.4 * smoothstep(0.35, 0.0, mu) + 3.4 * smoothstep(0.02, -0.12, mu)), k);
}
