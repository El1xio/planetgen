// The sky beyond the system: one and the same for every world. Stars of all sizes and colours, and
// the galaxy seen from within, a band across the sky with its bright heart, its clouds of stars, its
// lanes of dust and a few pink nebulae; two small galaxies that go with it and a great one far off.
// Worked out from the direction alone: it never swims nor repeats, and stays sharp at any zoom.
// Goes after composite.wgsl. (COSMOS_GLOW, COSMOS_STARS: how bright the band and the stars are.)

const COSMOS_GLOW: f32 = 0.29;
const COSMOS_STARS: f32 = 4.0;

// The galaxy's own axes: towards its heart, along its plane, out of its plane. It leans well over the
// equator of the worlds, so that it climbs high in the sky from nearly everywhere.
const GAL_HEART: vec3f = vec3f(0.6000, -0.2400, 0.7632);
const GAL_NORTH: vec3f = vec3f(0.6400, 0.7181, -0.2773);

struct Galaxy {
    light: vec3f,
    // How thick the stars lie there, 0..1.
    crowd: f32,
}

fn galaxy(g: vec3f) -> Galaxy {
    let flat_ = max(length(g.xy), 1e-4);
    let heart = 0.5 + 0.5 * g.x / flat_;
    let h4 = heart * heart * heart * heart;
    // Its middle line wavers a little.
    let sway = 0.045 * snoise(g * 1.6 + 3.1) + 0.020 * snoise(g * 4.3 + 9.7);
    let lat = asin(clamp(g.z, -1.0, 1.0)) + sway;
    let lon = atan2(g.y, g.x);
    let wide = mix(0.095, 0.200, h4);
    let disc = exp(-pow(abs(lat) / wide, 1.35)) * mix(0.34, 1.0, h4);
    let bulge = exp(-(lon * lon / 0.17 + lat * lat / 0.036));
    let veil = 0.035 * exp(-abs(lat) / 0.5);
    let all = disc + 1.15 * bulge;
    if (all < 0.0015) { return Galaxy(vec3f(0.62, 0.80, 1.10) * veil, 0.0); }
    // (Down to nothing there: no edge.)
    let edge = smoothstep(0.0015, 0.02, all);

    // Clouds of stars, bright and dim.
    let bend = vec3f(snoise(g * 3.1 + 21.0), snoise(g * 3.1 + 47.0), snoise(g * 3.1 + 83.0));
    let clumps = fbm(g * 6.5 + bend * 0.16 + 5.0, 6, 2.15, 0.60);
    let stuff = all * clamp(0.72 + 1.15 * clumps, 0.10, 2.4) * edge;

    // Dust: torn lanes near the middle, and wisps that leave it.
    let q = vec3f(g.xy * 5.0, g.z * 8.0) + bend * 0.20;
    let torn = fbm(q + 31.0, 7, 2.15, 0.60);
    let fine = 1.0 - abs(snoise(q * 3.1 + bend * 0.5 + 61.0));
    let mid = lat - 0.020 - 0.030 * snoise(g * 2.4 + 71.0);
    let lane = exp(-mid * mid / mix(0.0022, 0.0050, h4));
    let near_ = exp(-lat * lat / 0.030);
    let dust = lane * smoothstep(-0.50, 0.42, torn) * 2.4
        + near_ * smoothstep(0.08, 0.80, torn + 0.20 * fine) * 1.7;
    let through = exp(-dust * vec3f(0.80, 1.0, 1.22));

    // Bluish along the arms, golden at the heart.
    let gold = clamp(1.1 * bulge + 0.45 * h4 * disc, 0.0, 1.0);
    let tint = mix(vec3f(0.60, 0.80, 1.18), vec3f(1.20, 0.80, 0.62), gold);
    var light = tint * stuff * through;

    // Nebulae, where the gas glows: few, in the plane.
    if (abs(lat) < 0.15) {
        let gas = fbm(g * 11.0 + bend * 0.3 + 113.0, 6, 2.2, 0.60);
        let puff = smoothstep(0.34, 0.85, gas);
        let hue = mix(vec3f(1.05, 0.22, 0.42), vec3f(0.30, 0.55, 1.10), smoothstep(0.15, 0.55, snoise(g * 5.0 + 7.0)));
        light += hue * puff * exp(-lat * lat / 0.0050) * mix(1.0, through.y, 0.5) * 0.80 * edge;
    }
    return Galaxy(light + vec3f(0.62, 0.80, 1.10) * veil, clamp(stuff * luma3(through), 0.0, 1.0));
}

// A small galaxy: a soft patch, `long` radians by `thin`, lying along `way`.
fn far_galaxy(d: vec3f, at: vec3f, way: vec3f, long: f32, thin: f32) -> f32 {
    if (dot(d, at) < 0.9) { return 0.0; }
    let v = d - at;
    let a = dot(v, way);
    let b = dot(v, cross(at, way));
    let r = sqrt(a * a / (long * long) + b * b / (thin * thin));
    if (r > 4.0) { return 0.0; }
    // (Uneven, with knots of stars.)
    let knots = clamp(0.75 + 0.9 * fbm(d * 42.0 + at * 9.0, 4, 2.2, 0.62), 0.15, 1.8);
    return (exp(-2.6 * r) * knots + 0.35 * exp(-7.0 * r)) * smoothstep(4.0, 2.0, r);
}

fn star_tint(h: f32) -> vec3f {
    let cold = mix(vec3f(0.62, 0.76, 1.12), vec3f(0.92, 0.96, 1.04), smoothstep(0.0, 0.45, h));
    return mix(cold, mix(vec3f(1.08, 0.94, 0.74), vec3f(1.20, 0.70, 0.42), smoothstep(0.84, 1.0, h)), smoothstep(0.64, 0.86, h));
}

// One star at most in each cell of a grid of `n` by `n` on each face of a cube round the eye. Seen
// `chance` of the time; the faintest shines `least`, one in a thousand a hundred times more.
fn star_field(d: vec3f, n: f32, chance: f32, least: f32, most: f32, halo: f32) -> vec3f {
    let a = abs(d);
    var face = 0.0;
    var p = vec3f(d.yz, d.x);
    if (a.y >= a.x && a.y >= a.z) { face = 2.0; p = vec3f(d.zx, d.y); }
    else if (a.z >= a.x) { face = 4.0; p = vec3f(d.xy, d.z); }
    if (p.z < 0.0) { face += 1.0; }
    let w = atan(p.xy / abs(p.z)) * (4.0 / PI);
    let cell = min(floor((w * 0.5 + 0.5) * n), vec2f(n - 1.0));
    let h = hash3(vec3f(cell + 0.5, face * 41.0 + n));
    if (h.x >= chance) { return vec3f(0.0); }
    let k = hash3(vec3f(cell + 7.5, face * 41.0 + n + 13.0));
    let at = tan(((cell + 0.5 + (k.xy - 0.5) * 0.56) / n * 2.0 - 1.0) * (PI / 4.0));
    let s = normalize(vec3f(at, 1.0));
    let v = normalize(vec3f(p.xy, abs(p.z))) - s;
    let far2 = dot(v, v);
    let px = u.screen.z;
    let r = max(px * 0.78, 0.00030);
    // (A picture too small for so many stars leaves them out.)
    let room = smoothstep(0.30, 0.14, r * n);
    let power = min(least * pow(max(h.y, 1e-4), -0.67), most);
    var b = exp(-far2 / (r * r)) * power;
    if (halo > 0.0) {
        // The brightest spread a little in the eye.
        let x = sqrt(far2);
        b += halo * power * exp(-x / (r * 2.6)) * smoothstep(0.20 / n, 0.08 / n, x);
    }
    return star_tint(k.z) * b * room;
}

// What lies behind everything, in direction `rd` of the starry sky. `near`: 1 for eyes used to the night
// of the ground, 0 out in space, where the band stays behind the worlds instead of drowning them.
fn stars(rd: vec3f, near: f32) -> vec3f {
    let side = cross(GAL_NORTH, GAL_HEART);
    let g = normalize(vec3f(dot(rd, GAL_HEART), dot(rd, side), dot(rd, GAL_NORTH)));
    let way = galaxy(g);
    let glow = COSMOS_GLOW * mix(0.36, 1.0, near);
    var col = way.light * glow;
    col += COSMOS_STARS * (star_field(g, 13.0, 0.34, 0.45, 7.0, 0.12)
        + star_field(g, 44.0, 0.40, 0.10, 1.6, 0.0)
        + star_field(g, 128.0, 0.22 + 0.75 * way.crowd, 0.046, 0.9, 0.0)
        + star_field(g, 290.0, 0.08 + 0.92 * way.crowd, 0.034, 0.5, 0.0));
    let small = far_galaxy(g, vec3f(0.1961, -0.6864, -0.7003), vec3f(0.9806, 0.1373, 0.1401), 0.062, 0.036) * 0.22
        + far_galaxy(g, vec3f(-0.1961, -0.5883, -0.7845), vec3f(0.9806, -0.1177, -0.1569), 0.034, 0.021) * 0.20
        + far_galaxy(g, vec3f(-0.5970, 0.6965, -0.3980), vec3f(0.8, 0.5970, -0.1553), 0.042, 0.010) * 0.38;
    return col + vec3f(0.86, 0.90, 1.0) * small * glow;
}

// Seen from `h` metres up under a sun `mus` high (sine): what the light of the air leaves of it.
fn stars_left(h: f32, mus: f32) -> f32 {
    return 1.0 - exp(-max(h, 0.0) / 12000.0) * u.atm2.y * smoothstep(-0.25, -0.05, mus);
}
