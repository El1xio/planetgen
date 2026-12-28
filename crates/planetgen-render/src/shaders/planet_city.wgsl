// What the look from orbit of a city world has more, close enough to it: its map (planet.wgsl calls
// these where lib.rs writes them in).

// How much of the map there is here.
var<private> charted: f32 = 0.0;

// (`sea`: how much of the pixel is water.)
fn on_chart(d: vec3f, footprint: f32, sea: f32) -> Mapped {
    let fp = footprint * chart.more.z;
    var o = mapped(d, fp);
    // From high up its streets are too thin to tell: the fields of the planet have it all.
    let up = (length(u.cam.xyz) - 1.0) * chart.more.z;
    o.there *= (1.0 - smoothstep(170000.0, 330000.0, up)) * (1.0 - smoothstep(170.0, 330.0, fp));
    if (o.there > 0.0 && chart.more.w < 0.5) {
        // (Where there is a town: built_at in ground_city.wgsl.)
        o.there *= 1.0 - smoothstep(0.35, 0.60, sea);
        if (chart.more.w < -0.5) { o.there *= smoothstep(0.006, 0.020, light_at(d, 700.0 / chart.more.z).x); }
    }
    return o;
}

fn calmer(x: f32) -> f32 {
    let over = max(x - 0.06, 0.0);
    return min(x, 0.06) + over / (1.0 + over / 0.07);
}
// The halo of the lights: from so close it hangs over the streets, not over whole provinces.
fn halo_at(d: vec3f, size: f32) -> vec2f {
    let g = light_at(d, size);
    return vec2f(mix(g.x, calmer(g.x), charted), g.y);
}

// The light of the fields, gathered in the streets of the map.
fn town_light(d: vec3f, size: f32) -> vec2f {
    let own = light_at(d, size);
    if (charted <= 0.0) { return own; }
    let wide = light_at(d, max(size, 5000.0 / chart.more.z));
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
    // (Down in its streets hangs the blue of the air.)
    let air = charted * k * u.sun.w * vec3f(0.0011, 0.0014, 0.0034) * smoothstep(-0.12, 0.25, mu);
    return (c * mix(vec3f(1.0), vec3f(1.22), k * smoothstep(0.35, 0.05, mu) * smoothstep(-0.12, 0.0, mu)) + air) * mix(vec3f(1.0), red * (1.0 + 1.4 * smoothstep(0.35, 0.0, mu) + 3.4 * smoothstep(0.02, -0.12, mu)), k);
}
