// The picture of a low flight over a city world: that of low_composite.wgsl, whose air and clouds
// it draws on, with what a city adds. Its hollows are dark (low_occlusion.wgsl), a haze of its own
// lies on its streets, layer behind layer, and by night it lights that haze and the clouds from
// below. Drawn before exposure (fs_city), then exposed with the glare of its lights (fs_expose).

struct City {
    lens: vec4f,    // (low_occlusion.wgsl)
    size: vec4f,
    up: vec4f,
    sun: vec4f,
    look: vec4f,
    more: vec4f,    // how much of the view from orbit lies over this one; how near the ground is without it; the dust
                    // the works of the town fill its air with; how much the town is one of neon, wet and rose
    here: vec4f,    // the ground under the eye, on the lattice of 32768 m of the planet; the style of the town
    right: vec4f,   // the axes of the view, planet-fixed
    above: vec4f,
    ahead: vec4f,
}
@group(1) @binding(4) var<uniform> C: City;
@group(1) @binding(5) var hidden: texture_2d<f32>;   // light from the walls around, share of the sky seen
@group(1) @binding(6) var facing: texture_2d<f32>;   // facing (axes of the view), share of what is close by
@group(1) @binding(7) var deep: texture_2d<f32>;     // distance ahead, metres, and shrunk
@group(1) @binding(8) var from_orbit: texture_2d<f32>;

const SMOG_H: f32 = 260.0;

// Its lights by night, as the ground has them (city_night in ground_city.wgsl).
fn town_night(mus: f32) -> f32 { return u.city.w * (1.0 - smoothstep(-0.10, 0.16, mus)) * u.sun.w; }
// What they colour the air with: embers, whatever the hue of the lamps.
// The dust of the works; less of its colour where the star is an ember already.
fn dust() -> f32 { return C.more.z * mix(1.0, 0.25, smoothstep(1.15, 1.9, u.sun_color.r / max(u.sun_color.b, 0.05))); }
// (Style 7, of glass: blue. Style 8, the towns to come: gold over blue-green.)
fn glassy() -> bool { return C.here.w > 6.5 && C.here.w < 7.5; }
fn steely() -> bool { return C.here.w > 8.5; }
fn embers() -> vec3f {
    if (glassy()) { return vec3f(0.24, 0.50, 0.78); }
    if (steely()) { return vec3f(0.46, 0.60, 0.70); }
    if (C.here.w > 7.5) { return vec3f(0.72, 0.62, 0.40); }
    return mix(mix(u.city.rgb, u.city2.rgb, 0.22), vec3f(1.0, 0.50, 0.17), 0.60);
}

// How much longer the picture is exposed as the day goes down.
fn longer(mus: f32, near: f32) -> f32 { return mix(1.0, 1.0 + 1.4 * smoothstep(0.35, 0.0, mus) + 3.4 * smoothstep(0.02, -0.12, mus), near); }

// ---------------------------------------------------------------- the air over a city

// As air_of, with less of the ozone: its evenings are gold and grey-blue, not rose.
fn town_air() -> Air {
    let a = air_of();
    return Air(mix(vec3f(dot(a.r, vec3f(0.3, 0.4, 0.3))), a.r, 0.86), a.t, a.m, a.o * vec3f(0.55, 0.50, 1.0));
}

// air_along (low_composite.wgsl), for that air.
fn air_over(ro: vec3f, rd: vec3f, l: vec3f, t1: f32, steps: i32, e: vec3f, jitter: f32, shafts: bool, a: Air) -> Scatter {
    var out = Scatter(vec3f(0.0), vec3f(1.0));
    let R = u.occl_n.z;
    let up0 = normalize(ro);
    let h0 = (length(ro) - 1.0) * R;
    let mu = dot(rd, up0);
    let nu = dot(rd, l);
    let mus0 = dot(up0, l);
    let ph_r = 3.0 / (16.0 * PI) * (1.0 + nu * nu);
    let ph_m = mie(nu);
    var last = 0.0;
    var trans = vec3f(1.0);
    var cover = 0.0;
    if (shafts) { cover = low_cover(normalize(spin(ro + rd * min(t1, 12000.0) / R, -u.ring_color.w))); }
    let sun_p = spin(l, -u.ring_color.w);
    for (var i = 0; i < steps; i++) {
        let f = (f32(i) + 1.0) / f32(steps);
        let to = t1 * f * f;
        let dt = to - last;
        let t = last + dt * jitter;
        last = to;
        let h = height_on(h0, mu, t, R);
        let mus = (mus0 * (R + h0) + nu * t) / (R + h);
        let dr = exp(-max(h, 0.0) / AIR_H);
        let dm = exp(-max(h, 0.0) / HAZE_H);
        let sr = a.r * dr;
        let sm = a.m * dm;
        let ext = a.t * dr + sm * 1.1;
        let step_ = exp(-ext * dt);
        var sun = sunlight(h, mus, a);
        if (shafts && h < cloud_low() && t < 30000.0) {
            let p = ro + rd * (t / R);
            let pp = spin(p, -u.ring_color.w);
            sun *= mix(0.15, 1.0, cloud_shadow(pp * R, normalize(pp), sun_p, cover));
        }
        // (Of an evening the high air is still blue when the sun has left the low one.)
        let round = (sr * 0.044 + vec3f(sm) * 0.030) * sunlight(max(h, 2500.0), max(mus0, mus) + 0.09, a) * smoothstep(-0.18, 0.22, mus);
        let source = (sr * ph_r + sm * ph_m) * sun + round;
        out.inscatter += trans * source * (1.0 - step_) / max(ext, vec3f(1e-9));
        trans *= step_;
    }
    out.inscatter *= e;
    out.transmittance = trans;
    return out;
}

// Where a ray comes a hundred metres under the deck: all that lies below has a mist of its own.
fn into_the_depths(up0: vec3f, rd: vec3f) -> f32 {
    let mu = dot(rd, up0);
    let h = C.up.w + 100.0;
    let d = mu * mu - 2.0 * h / u.occl_n.z;
    if (mu >= 0.0 || d <= 0.0) { return 1e9; }
    return 2.0 * h / (sqrt(d) - mu);
}

// ---------------------------------------------------------------- the haze of the streets

struct Smog { light: vec3f, left: f32, far: f32 }

// How thick it is at a height over the deck: under it, the mist of the depths takes over
// (abyss_air in ground_city_tones.wgsl).
fn smog_at(h: f32) -> f32 { return select(exp(h / 60.0), exp(-h / SMOG_H), h > 0.0); }
fn smog_under(h: f32) -> f32 { return select(60.0 * exp(h / 60.0), 60.0 + SMOG_H * (1.0 - exp(-h / SMOG_H)), h > 0.0); }
// Mean of it between two heights.
fn smog_between(a: f32, b: f32) -> f32 {
    if (abs(b - a) < 2.0) { return smog_at((a + b) * 0.5); }
    return (smog_under(b) - smog_under(a)) / (b - a);
}

// `open`: share of the sun that comes between the towers to this ray.
fn smog_along(ro: vec3f, rd: vec3f, l: vec3f, t1: f32, e: vec3f, a: Air, open: f32) -> Smog {
    let R = u.occl_n.z;
    let up0 = normalize(ro);
    let mu = dot(rd, up0);
    let nu = dot(rd, l);
    let mus = dot(up0, l);
    // Height above the deck (it lies `base` above the sphere).
    let h_eye = (length(ro) - 1.0) * R;
    let h0 = C.up.w;
    let base = h_eye - h0;
    let m = clamp(mix(1.0, u.atm2.x * u.atm.w / 0.92, 0.6), 0.5, 2.0);
    // Banks of it, thicker here than there.
    let mid = spin(ro + rd * (min(t1, 9000.0) * 0.6 / R), -u.ring_color.w) * R;
    let bank = textureSampleLevel(fluff, soft, mid / 21000.0, 0.0).r;
    let sigma = C.look.z * m * (1.0 + 0.5 * C.more.w * smoothstep(0.10, -0.10, mus) + select(0.0, 0.75, glassy()) + select(0.0, 1.1, steely())) * mix(0.6, 1.45, smoothstep(0.35, 0.75, bank)) / mix(9500.0, 14500.0, smoothstep(0.08, 0.40, mus));
    var tau = 0.0;
    var was = 0.0;
    var h = h0;
    var mean_h = 0.0;
    for (var k = 0; k < 3; k++) {
        let to = min(t1, array<f32, 3>(9000.0, 32000.0, 110000.0)[k]);
        if (to <= was) { break; }
        let h1 = height_on(h_eye, mu, to, R) - base;
        tau += smog_between(h, h1) * (to - was) * sigma;
        was = to;
        h = h1;
    }
    let left = exp(-tau);
    // How far off, and how high, most of what one sees of it is.
    let far = clamp(min(t1, was) * (1.0 / max(tau, 1e-3) - left / max(1.0 - left, 1e-3)), 0.0, t1);
    let hm = max(height_on(h_eye, mu, far, R) - base, 0.0);
    // Low sun: gold on top, less and less further down.
    let above = sigma * SMOG_H * exp(-hm / SMOG_H) / max(mus + 0.06, 0.05);
    let sun = sunlight(hm + 60.0, mus + 0.012, a) * exp(-above * 0.55);
    let phase = 0.62 * hg(nu, 0.74) + 0.38 * hg(nu, -0.05);
    // What has been round many times: the whole sky, and the roofs in the sun.
    let day = smoothstep(-0.20, 0.30, mus);
    // (Of an evening that is mostly the sky's: grey-blue away from the sun.)
    let sunny = sunlight(900.0, max(mus, 0.0) + 0.10, a);
    let round_ = mix(sunny, vec3f(0.80, 0.98, 1.22) * luma3(sunny), 0.55 * smoothstep(0.30, 0.02, mus) * smoothstep(0.95, 0.10, nu)) * day;
    let cool = mix(vec3f(1.0, 0.96, 0.92), vec3f(0.68, 0.92, 1.28), smoothstep(0.05, 0.40, mus));
    var light = e * (sun * phase * open + round_ * cool * 0.085);
    light *= mix(vec3f(1.0), vec3f(1.06, 0.985, 0.88), dust()) * mix(vec3f(1.0), vec3f(1.05, 0.95, 1.08), C.more.w);
    // By night, the town below: embers low down, and the blue of the sky over them.
    let lamps = town_night(mus);
    // (Over the racks rose, and blue-green in banks.)
    let rose = mix(vec3f(1.0, 0.22, 0.60), vec3f(0.20, 0.52, 0.86), smoothstep(0.54, 0.80, textureSampleLevel(fluff, soft, mid / 9000.0 + 0.37, 0.0).r)) * (0.75 + 0.5 * bank);
    if (glassy()) {
        // (Over the glass blue, teal in banks, here and there a stain of rose.)
        let k = textureSampleLevel(fluff, soft, mid / 7000.0 + 0.37, 0.0).r;
        light += mix(mix(vec3f(0.16, 0.40, 0.72), vec3f(0.10, 0.62, 0.66), smoothstep(0.50, 0.72, k)), vec3f(0.62, 0.24, 0.62), smoothstep(0.42, 0.28, k) * 0.7) * lamps * (0.014 + 0.012 * bank) * exp(-hm / 330.0);
    }
    if (steely()) {
        // (Over the steel a grey mist that floodlights whiten from place to place, one bank in five green or amber.)
        let k = textureSampleLevel(fluff, soft, mid / 5200.0 + 0.61, 0.0);
        let hue = mix(vec3f(0.36, 0.50, 0.60), mix(vec3f(0.24, 0.62, 0.54), vec3f(0.72, 0.60, 0.36), step(0.5, k.b)), smoothstep(0.62, 0.78, k.g) * 0.6);
        light += hue * lamps * (0.010 + 0.040 * smoothstep(0.52, 0.80, k.r)) * exp(-hm / 420.0);
    }
    light += mix(embers(), rose, 0.45 * C.more.w) * lamps * (0.0085 + 0.0028 * C.more.z + 0.0035 * C.more.w) * exp(-hm / mix(170.0, 260.0, C.more.w)) + e * vec3f(0.0010, 0.0024, 0.0046) * smoothstep(0.04, -0.18, mus) * (1.0 - 0.85 * exp(-hm / 170.0));
    return Smog(light, left, far);
}

// ---------------------------------------------------------------- the light of the town on its sky

// What the lamps of the whole town light in the air over them: a dome, bright at the horizon and thin
// overhead, that drowns the stars. How high that air reaches, how bright it is where it is thick, how
// much of it hides the stars and the galaxy.
const DOME_H: f32 = 1700.0;
const DOME_GLOW: f32 = 0.0085;
const DOME_VEIL: f32 = 11.0;

// (Blue light as strong as that of the other towns would pass for day over the glass, rose for a sunset over the racks.)
fn dome_share() -> f32 { return select(mix(1.0, 0.5, C.more.w), 0.5, glassy()) * dome_set(); }
// (As the light of the towns is set by hand, 0.2 being the usual, but less steeply: it stays seen in dark nights.)
fn dome_set() -> f32 { return 1.8 * sqrt(u.tune.y); }

// How much of that air a ray goes through: about 0.09 straight up from the streets.
fn dome_along(ro: vec3f, rd: vec3f, t1: f32) -> f32 {
    let R = u.occl_n.z;
    let h_eye = (length(ro) - 1.0) * R;
    let base = h_eye - C.up.w;
    let mu = dot(rd, normalize(ro));
    var sum = 0.0;
    var was = 0.0;
    var a = max(C.up.w, 0.0);
    for (var k = 0; k < 4; k++) {
        let to = min(t1, array<f32, 4>(3000.0, 12000.0, 40000.0, 110000.0)[k]);
        if (to <= was) { break; }
        let b = max(height_on(h_eye, mu, to, R) - base, 0.0);
        let mean = select((exp(-a / DOME_H) - exp(-b / DOME_H)) * DOME_H / (b - a), exp(-(a + b) * 0.5 / DOME_H), abs(b - a) < 2.0);
        sum += mean * (to - was);
        was = to;
        a = b;
    }
    return sum / 19000.0;
}

// Its light, for so much of it. Brighter over some quarters than others.
fn dome_light(ro: vec3f, rd: vec3f, much: f32, mus: f32) -> vec3f {
    let R = u.occl_n.z;
    let there = spin(ro + rd * (14000.0 / R), -u.ring_color.w) * R;
    let lively = mix(0.65, 1.45, smoothstep(0.35, 0.72, textureSampleLevel(fluff, soft, there / 47000.0 + 0.19, 0.0).r));
    // (Paler where the air is thin: the blue of it spreads further up.)
    let thick = 1.0 - exp(-much);
    let hue = mix(mix(embers(), vec3f(0.55, 0.62, 0.78), 0.45), embers(), smoothstep(0.05, 0.55, thick));
    return hue * thick * lively * dome_share() * DOME_GLOW * town_night(mus);
}

// Share of the sun that comes to the air before a pixel, past what stands between: rays between
// the towers. Told from the picture, so only as long as the sun is in it or not far.
fn between_towers(px: vec2f, l_w: vec3f, grain: f32) -> f32 {
    let s = u.view_proj * vec4f(l_w, 0.0);
    if (s.w < 0.05) { return 1.0; }
    let ndc = s.xy / s.w;
    let near = 1.0 - smoothstep(1.1, 1.9, max(abs(ndc.x), abs(ndc.y)));
    if (near <= 0.0) { return 1.0; }
    let to = vec2f(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5) * C.size.xy;
    let hi = vec2i(textureDimensions(deep, 2)) - 1;
    var sum = 0.0;
    var n = 0.0;
    for (var k = 0; k < 20; k++) {
        let f = (f32(k) + grain) / 20.0;
        let q = mix(px, to, f * f * 0.98);
        if (any(q < vec2f(0.0)) || any(q >= C.size.xy)) { break; }
        // (The further along the way, the further the light has gone past the towers.)
        let w = 1.0 - 0.55 * f;
        sum += w * smoothstep(2500.0, 14000.0, textureLoad(deep, clamp(vec2i(q) / 4, vec2i(0), hi), 2).r);
        n += w;
    }
    if (n <= 0.0) { return 1.0; }
    return mix(1.0, 0.12 + 0.88 * smoothstep(0.0, 0.85, sum / n), near);
}

// ---------------------------------------------------------------- clouds over a city

fn clouds_over(ro: vec3f, rd: vec3f, l: vec3f, t_hit: f32, e: vec3f, jitter: f32, a_: Air) -> Clouds {
    var out = Clouds(vec3f(0.0), 1.0, 0.0);
    let R = u.occl_n.z;
    let low_ = ray_sphere(ro, rd, 1.0 + cloud_low() / R) * R;
    let high = ray_sphere(ro, rd, 1.0 + (cloud_low() + CLOUD_DEEP) / R) * R;
    let h0 = (length(ro) - 1.0) * R;
    if (high.y <= 0.0) { return out; }
    var a = max(high.x, 0.0);
    var b = high.y;
    if (h0 < cloud_low()) { a = low_.y; } else if (low_.x > 0.0) { b = min(b, low_.x); }
    b = min(b, min(t_hit, a + 60000.0));
    if (a >= b || a > 170000.0) { return out; }
    // (Fewer while the view moves, but only on a short way: on a long one the shape and the light of the
    // clouds would change each time it sets off and stops.)
    let steps = i32(mix(28.0, 60.0, max(smoothstep(0.5, 1.0, u.bio2.w), smoothstep(4000.0, 8000.0, b - a))));
    let up0 = normalize(ro);
    let mu = dot(rd, up0);
    let nu = dot(rd, l);
    let mus = dot(up0, l);
    let lp = spin(l, -u.ring_color.w);
    let ca = low_cover(normalize(spin(ro + rd * a / R, -u.ring_color.w)));
    let cb = low_cover(normalize(spin(ro + rd * b / R, -u.ring_color.w)));
    let ph0 = 0.72 * hg(nu, 0.75) + 0.28 * hg(nu, -0.15);
    let ph1 = 0.6 * hg(nu, 0.40) + 0.4 * hg(nu, -0.08);
    let ph2 = 1.0 / (4.0 * PI);
    let sun = e * sunlight(cloud_low() + 0.5 * CLOUD_DEEP, mus + 0.02, a_);
    let day = smoothstep(-0.16, 0.3, mus);
    let sky_ = e * day * vec3f(0.50, 0.58, 0.70) * 0.125;
    let ground = e * day * max(mus, 0.0) * vec3f(0.040, 0.038, 0.034) + embers() * town_night(mus) * dome_share() * 0.0036;
    let sigma = 0.030 * clamp(u.haze.w, 0.4, 2.0);
    var last = 0.0;
    let clear_ = mix(1600.0, 6500.0, smoothstep(cloud_low() - 900.0, cloud_low() - 100.0, h0) * (1.0 - smoothstep(cloud_low() + 0.5 * CLOUD_DEEP, cloud_low() + 1.1 * CLOUD_DEEP, h0)));
    let bend = 1.0 + 0.9 * smoothstep(6000.0, 30000.0, b - a);
    var weight = 0.0;
    var w_far = 0.0;
    for (var i = 0; i < steps; i++) {
        let f = (f32(i) + 1.0) / f32(steps);
        let to = (b - a) * pow(f, bend);
        let dt = to - last;
        let t = a + last + dt * jitter;
        last = to;
        let p = ro + rd * (t / R);
        let h = (height_on(h0, mu, t, R) - cloud_low()) / CLOUD_DEEP;
        let P = spin(p, -u.ring_color.w) * R;
        let cover = mix(ca, cb, clamp((t - a) / max(b - a, 1.0), 0.0, 1.0));
        var d = 0.0;
        let plain = smoothstep(350.0, 1100.0, dt);
        if (plain < 1.0) { d = cloud_full(P, h, cover); }
        if (plain > 0.0) { d = mix(d, cloud_body(P, h, cover) * 0.7, plain); }
        d *= smoothstep(150.0, clear_, t);
        if (d <= 0.002) { continue; }
        var od = 0.0;
        var at = 0.0;
        var hop = 55.0;
        for (var j = 0; j < 5; j++) {
            let s = at + hop * 0.5;
            od += cloud_body(P + lp * s, h + s * mus / CLOUD_DEEP, cover) * hop;
            at += hop;
            hop *= 1.9;
        }
        od *= sigma;
        let ext = d * sigma;
        let powder = 1.0 - 0.75 * exp(-ext * 140.0) * smoothstep(0.6, -0.4, nu);
        let lit = sun * (exp(-od) * ph0 * powder + exp(-od * 0.36) * ph1 * 0.62 + exp(-od * 0.12) * ph2 * 0.70) * 2.5;
        let amb = sky_ * (0.30 + 0.70 * smoothstep(0.0, 0.9, h)) + ground * (1.0 - h) * 0.9;
        let gone = 1.0 - exp(-ext * dt);
        out.light += out.left * gone * (lit + amb);
        w_far += out.left * gone * t;
        weight += out.left * gone;
        out.left *= 1.0 - gone;
        if (out.left < 0.01) { out.left = 0.0; break; }
    }
    out.far = w_far / max(weight, 1e-4);
    return out;
}

// Long streaks high above, combed by the wind, and rows of small tufts under them.
fn streaks(ro: vec3f, rd: vec3f, l: vec3f, e: vec3f, a_: Air) -> vec4f {
    let R = u.occl_n.z;
    let h0 = (length(ro) - 1.0) * R;
    if (h0 > 6500.0) { return vec4f(0.0); }
    let up = normalize(ro);
    let mus = dot(up, l);
    let nu = dot(rd, l);
    // (Along the wind, across it: the same wind as that of the low clouds.)
    let wind = normalize(vec3f(0.8, 0.1, 0.6));
    var sum = vec3f(0.0);
    var left = 1.0;
    for (var k = 0; k < 2; k++) {
        let high = array<f32, 2>(7000.0, 10500.0)[k];
        let t = ray_sphere(ro, rd, 1.0 + high / R).y * R;
        let P = spin(ro + rd * t / R, -u.ring_color.w) * R + cloud_drift() * (1.5 + f32(k));
        let along = dot(P, wind);
        let bend = textureSampleLevel(fluff, soft, P / 160000.0, 0.0);
        var d = 0.0;
        if (k == 1) {
            let q = P - wind * along * 0.86 + (bend.rgb - 0.5) * 5000.0;
            let a = textureSampleLevel(fluff, soft, q / 30000.0, 0.0);
            let b = textureSampleLevel(fluff, soft, q / 7000.0, 0.0);
            d = smoothstep(0.52, 1.02, a.r * 0.74 + b.r * 0.32) * smoothstep(0.42, 0.66, bend.r) * 0.40;
        } else {
            let q = P - wind * along * 0.45 + (bend.rgb - 0.5) * 3000.0;
            let a = textureSampleLevel(fluff, soft, q / 26000.0, 0.0);
            let b = textureSampleLevel(fluff, soft, q / 4600.0, 0.0);
            d = smoothstep(0.66, 1.00, a.r * 0.78 + b.g * 0.34) * smoothstep(0.60, 0.42, bend.r) * 0.32;
        }
        d *= exp(-t / 150000.0) * smoothstep(0.015, 0.10, dot(rd, up));
        // (A low sun lights them from under.)
        let lit = e * sunlight(high, mus + 0.03, a_) * (0.45 * hg(nu, 0.75) + 0.55 * hg(nu, 0.1)) * 1.9 + e * vec3f(0.010, 0.012, 0.015) * smoothstep(-0.2, 0.2, mus) + embers() * town_night(mus) * dome_share() * 0.0006;
        sum += left * d * lit;
        left *= 1.0 - d;
    }
    return vec4f(sum, left);
}

// ---------------------------------------------------------------- the hollows

// The picture's colour of the ground with the light of the sky kept out where little of it is seen.
// Its light has come from both sun and sky: how much of each is guessed from how it faces the sun
// and how bright it is.
fn hollowed(h: vec4f, f: vec4f, c: vec3f, rel: vec3f, mus: f32, e: vec3f) -> vec3f {
    let le = luma3(e);
    let day = smoothstep(-0.12, 0.25, mus);
    let l = luma3(c);
    let ndl = max(dot(f.xyz, C.sun.xyz), 0.0);
    // Far off a pixel holds whole streets, and their shade already.
    let far_ = 1.0 - 0.75 * smoothstep(5000.0, 22000.0, length(rel));
    // Down the canyons the light dies by itself, and glows again (ground_city_tones.wgsl).
    let deep_ = -(C.up.w + dot(rel, C.up.xyz));
    let near = far_ * (1.0 - smoothstep(60.0, 300.0, deep_));
    let open = mix(1.0, pow(h.a, 1.25) * mix(0.75, 1.0, f.a), near);
    let from_sky = le * (0.28 * day + 0.006) * tuned(mus);
    let in_sun = day * smoothstep(0.02, 0.10, ndl) * smoothstep(0.22, 0.48, l / max(le * 0.30, 1e-6));
    let sun_share = in_sun * 0.318 * ndl / (0.318 * ndl + 0.28);
    // What shines by itself does not care.
    let own = smoothstep(0.55, 1.6, l / max(from_sky + le * 0.318 * ndl * day, 1e-6));
    // (Light that has bounced around in there: hollows in pale stone are less dark, and warmer.)
    let alb = clamp(c / max(from_sky + in_sun * le * 0.318 * ndl, 1e-6), vec3f(0.03), vec3f(0.75)) * (1.0 - own) + own * 0.2;
    let a = 2.0404 * alb - 0.3324;
    let b = -4.7951 * alb + 0.6417;
    let g = 2.7552 * alb + 0.6903;
    let shut = max(vec3f(open), ((open * a + b) * open + g) * open);
    let keep = mix(shut, vec3f(1.0), max(sun_share, own));
    let tint = mix(vec3f(luma3(alb)), alb, 0.7);
    return c * keep + tint * h.rgb * near * 0.8;
}

// ---------------------------------------------------------------- picture

@group(1) @binding(9) var veil_left: texture_2d<f32>;
@group(1) @binding(10) var veil_light: texture_2d<f32>;

@vertex
fn vs_city(@builtin(vertex_index) i: u32) -> ScreenOut { return vs_fullscreen(i); }

// What lies before a thing: how much of its light comes through, and the light that is added.
struct Veil { left: vec3f, light: vec3f }
fn before(v: Veil, left: vec3f, light: vec3f) -> Veil { return Veil(v.left * left, v.light * left + light); }

// The axes the air is worked out in.
struct Ray { ro_w: vec3f, rd_w: vec3f, l_w: vec3f, ro: vec3f, rd: vec3f, l: vec3f, up: vec3f, ndc: vec2f }
fn ray_at(pos: vec2f) -> Ray {
    let uv = (pos - low_u.jitter.xy) / u.screen.xy;
    let ndc = vec2f(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
    let far = u.inv_view_proj * vec4f(ndc, 1.0, 1.0);
    let ro_w = u.cam.xyz;
    let rd_w = normalize(far.xyz / far.w - ro_w);
    let l_w = normalize(u.sun.xyz);
    if (u.occl_n.x > 0.5) { ecl_view = eclipse(ro_w); }
    let ro = tilt_inv(ro_w);
    return Ray(ro_w, rd_w, l_w, ro, tilt_inv(rd_w), tilt_inv(l_w), normalize(ro), ndc);
}

// Air, haze and clouds, for one pixel in four (each frame looks through another point of it): they
// change slowly from one to the next, and cost more than all the rest.
struct Both { @location(0) left: vec4f, @location(1) light: vec4f }
@fragment
fn fs_veil(in: ScreenOut) -> Both {
    // (The pixel whose distance the next size down has kept: `shrink` in low_occlusion.wgsl.)
    let id = vec2u(in.pos.xy);
    let px = vec2i(min(id * 2u + (vec2u(id.x + id.y, id.y) & vec2u(1u)), vec2u(C.size.xy) - 1u));
    let pos = vec2f(px) + 0.5;
    let near = u.occl_n.w;
    let under = low_u.jitter.w;
    let R = u.occl_n.z;
    let r = ray_at(pos);
    // (Told from one pixel of this smaller picture to the next: any nine of them side by side even out.)
    let grain = fract(52.9829189 * fract(dot(in.pos.xy, vec2f(0.06711056, 0.00583715))) + low_u.jitter.z * 0.61803399);
    let z = textureLoad(deep, px, 0).r;
    let on_ground = z < 1e8;
    let t_hit = select(1e9, z * length(vec3f(r.ndc * C.lens.xy, 1.0)), on_ground);
    let mus = dot(r.up, r.l);
    let e = u.sun.w * u.sun_color.rgb * ecl_view;
    let one = vec3f(1.0);
    var col = Veil(one, vec3f(0.0));

    // The view from orbit, as long as some of it is left (as in fs_low).
    var high = col;
    let t_limit = select(1e9, t_hit / R, on_ground);
    if (u.cloud.y > 0.0 && u.deck2.w > 0.0 && under < 0.999) {
        let v = march_clouds(r.ro, r.rd, r.l, grain, t_limit, on_ground);
        high = before(high, vec3f(mix(1.0, v.w, 1.0 - under)), v.rgb * (1.0 - under));
        col = high;
    }
    if (near < 0.999) {
        let sc = atmosphere(r.ro, r.rd, t_limit, r.l, e);
        if (!on_ground) { high = before(high, vec3f(1.0 - exp((1.0 - length(r.ro)) * R / 12000.0) * u.atm2.y * smoothstep(-0.25, -0.05, mus)), vec3f(0.0)); }
        high = before(high, sc.transmittance, sc.inscatter);
    }

    if (u.atm2.y > 0.5 && near > 0.001) {
        let air = town_air();
        let t_air = min(min(t_hit, into_the_depths(r.up, r.rd)), air_ends(r.ro, r.rd));
        let dome = dome_along(r.ro, r.rd, t_air);
        if (!on_ground) {
            // (The stars drown in the light of the town.)
            col.left *= mix(1.0, exp(-dome * DOME_VEIL), clamp(u.city.w * dome_set(), 0.0, 1.0) * (1.0 - smoothstep(-0.10, 0.16, mus)));
            col = before(col, vec3f(1.0 - exp(-max(length(r.ro) - 1.0, 0.0) * R / 12000.0) * smoothstep(-0.25, -0.05, mus) * (1.0 - smoothstep(0.9990, 0.9999, dot(r.rd_w, r.l_w)))), vec3f(0.0));
            if (u.cloud.y > 0.0 && under > 0.0) {
                let c = streaks(r.ro, r.rd, r.l, e, air);
                col = before(col, vec3f(mix(1.0, c.a, under)), c.rgb * under);
            }
        }
        let all = air_over(r.ro, r.rd, r.l, t_air, select(12, 20, u.bio2.w > 0.75), e, grain, under > 0.5 && u.cloud.y > 0.0, air);
        var seen_ = before(col, all.transmittance, all.inscatter);
        if (u.cloud.y > 0.0 && under > 0.0) {
            let c = clouds_over(r.ro, r.rd, r.l, t_hit, e, grain, air);
            if (c.left < 0.999) {
                let first = air_over(r.ro, r.rd, r.l, min(c.far, t_air), 7, e, grain, false, air);
                let shown = c.light * first.transmittance + first.inscatter * (1.0 - c.left);
                let k = under * exp(-max(c.far - 25000.0, 0.0) / 45000.0);
                seen_ = before(seen_, vec3f(mix(1.0, c.left, k)), shown * k);
            }
        }
        // The haze of the streets, before all that.
        let open = between_towers(pos, r.l_w, grain);
        let smog = smog_along(r.ro, r.rd, r.l, t_air, e, air, open);
        seen_ = before(seen_, vec3f(smog.left), smog.light * (1.0 - smog.left));
        // (Seen from high above the ground shows its own lamps: less of it there.)
        seen_.light += dome_light(r.ro, r.rd, dome, mus) * mix(1.0, smog.left, 0.5) * select(1.0, mix(1.0, 0.2, smoothstep(1200.0, 6000.0, C.up.w)), on_ground);
        // By night, a sky of deep blue.
        let violet = mix(vec3f(1.0), vec3f(2.3, 0.85, 1.25), C.more.w);
        let dark = smoothstep(0.04, -0.18, mus) * (1.0 - exp(-min(t_air, 60000.0) / 22000.0)) * mix(1.0, smog.left, 0.8);
        seen_.light += e * vec3f(0.0005, 0.0011, 0.0024) * violet * dark * select(1.0, 0.45 * mix(1.0, 0.2, smoothstep(1200.0, 6000.0, C.up.w)), on_ground) * (0.55 + 1.1 * exp(-6.0 * max(dot(r.rd, r.up), 0.0)));
        col = Veil(mix(high.left, seen_.left, near), mix(high.light, seen_.light, near));
    } else {
        col = high;
    }
    if (u.shine_color.w > 0.5 && u.atm2.y > 0.5) {
        let sd = tilt_inv(u.shine.xyz);
        col.light += air_along(r.ro, r.rd, sd, min(min(t_hit, into_the_depths(r.up, r.rd)), air_ends(r.ro, r.rd)), 8, u.shine_color.rgb * u.sun.w * u.sun_color.rgb, grain, false).inscatter;
    }
    let rh = ring_hit(r.ro_w, r.rd_w);
    if (rh.x > 0.0 && !on_ground) {
        let p = r.ro_w + r.rd_w * rh.x;
        var lit = 1.0;
        if (ray_sphere(p, r.l_w, u.planet.x).x > 0.0) { lit = 0.03; }
        col.light += u.ring_color.rgb / PI * u.sun.w * u.sun_color.rgb * lit * 0.6 * ring_density(rh.y) * 0.6;
    }
    // (Ochre by day, all of it, up to the clouds.)
    let dusty = dust() * u.occl_n.w * smoothstep(-0.12, 0.10, dot(r.up, r.l));
    col.light *= mix(vec3f(1.0), vec3f(1.10, 0.97, 0.85), dusty);
    return Both(vec4f(col.left, 1.0), vec4f(min(col.light, vec3f(6.0e4)), 1.0));
}

// The four of the smaller picture round a pixel, and how much each has to do with it: what lies as
// far off as it does.
struct Four { at: array<vec2i, 4>, w: vec4f }
fn four_of(px: vec2i, z: f32) -> Four {
    let hi = vec2i(textureDimensions(deep, 1)) - 1;
    let q = (vec2f(px) - 0.5) * 0.5;
    let c = vec2i(floor(q));
    let f = q - floor(q);
    var o: Four;
    var best = 0;
    var least = 1e30;
    for (var k = 0; k < 4; k++) {
        let s = vec2i(k & 1, k >> 1);
        let at = clamp(c + s, vec2i(0), hi);
        o.at[k] = at;
        let zq = textureLoad(deep, at, 1).r;
        let off = abs(zq - z) / min(zq, z);
        if (off < least) { least = off; best = k; }
        let b = mix(1.0 - f, f, vec2f(s));
        o.w[k] = (b.x * b.y + 0.02) * exp(-off * off * 400.0);
    }
    let sum = o.w.x + o.w.y + o.w.z + o.w.w;
    if (sum < 0.02) { o.w = vec4f(0.0); o.w[best] = 1.0; } else { o.w /= sum; }
    return o;
}

// The colours of the picture round its pixel `q`, smaller and smaller (low_occlusion.wgsl: colours, melt).
@group(1) @binding(11) var tints: texture_2d<f32>;
fn tint_at(q: vec2f, lod: f32) -> vec3f {
    let uv = q * C.size.zw;
    let k = floor(lod);
    return mix(textureSampleLevel(tints, soft, uv, k).rgb, textureSampleLevel(tints, soft, uv, k + 1.0).rgb, lod - k);
}

// What the wet floors mirror, looked for in the picture itself: from a floor's pixel the way goes on over the
// picture, by the distances, until it runs into something. (What the picture does not show, the ground has
// put there already: city_seen.)
fn in_the_wet(px: vec2i, at: vec3f, n: vec3f, under: vec3f) -> vec3f {
    let up = C.up.xyz;
    let flat_ = smoothstep(0.965, 0.992, dot(n, up));
    let far_ = length(at);
    let fade = flat_ * smoothstep(900.0, 500.0, far_);
    // (The town on a floor is of dull steel, and dry.)
    if (fade <= 0.0 || C.here.w > 9.5) { return under; }
    let rel = C.right.xyz * at.x + C.above.xyz * at.y + C.ahead.xyz * at.z;
    let zenith = C.right.xyz * up.x + C.above.xyz * up.y + C.ahead.xyz * up.z;
    let p = C.here.xyz + rel - zenith * dot(rel, zenith);
    let fp = far_ * u.screen.z / max(abs(dot(at, up)) / far_, 0.05);
    let pool = puddle(p, min(fp, 4.0));
    let v = at / far_;
    // Water barely stirs; damp stone breaks the picture up, most along the way one looks.
    let grain = fract(52.9829189 * fract(dot(vec2f(px), vec2f(0.06711056, 0.00583715))) + low_u.jitter.z * 0.61803399);
    let stir = (vec2f(wet_noise(p * 4.0, 131072.0), wet_noise(p.zxy * 4.0 + 9.0, 131072.0)) - 0.5) * 0.008 * smoothstep(0.3, 0.05, fp);
    // (By looking at it blurred, below: thrown about pixel by pixel, a neon falls to sparks.)
    let rough = mix(0.085, 0.004, pool);
    let side = normalize(cross(up, v) + 1e-6);
    let m = normalize(up + side * stir.x + cross(side, up) * stir.y);
    var d = reflect(v, m);
    if (dot(d, up) < 0.004) { d = normalize(d + up * (0.004 - dot(d, up))); }
    // Its way over the picture: a straight line, 1/z even along it.
    let size = C.size.xy;
    let long = min(select(1e5, (at.z - 0.2) / max(-d.z, 1e-6), d.z < 0.0), 6000.0);
    let end = at + d * long;
    let to_px = vec2f(0.5, -0.5) * size / C.lens.xy;
    let a = vec2f(px) + 0.5;
    var b = end.xy / end.z * to_px + 0.5 * size + C.look.xy;
    // (No further than the edge of the picture.)
    let way = b - a;
    var most = 1.0;
    if (way.x > 0.0) { most = min(most, (size.x - 1.0 - a.x) / way.x); } else if (way.x < 0.0) { most = min(most, (1.0 - a.x) / way.x); }
    if (way.y > 0.0) { most = min(most, (size.y - 1.0 - a.y) / way.y); } else if (way.y < 0.0) { most = min(most, (1.0 - a.y) / way.y); }
    most = max(most, 0.0);
    let w0 = 1.0 / at.z;
    let w1 = 1.0 / end.z;
    let steps = 56;
    var last = 0.0;
    var found = -1.0;
    var thin = 1.0;
    for (var k = 0; k < steps; k++) {
        let s = most * pow((f32(k) + 0.35 + 0.65 * grain) / f32(steps), 1.35);
        let q = vec2i(a + way * s);
        let zs = textureLoad(deep, q, 0).r;
        let zr = 1.0 / mix(w0, w1, s);
        let hop = abs(zr - 1.0 / mix(w0, w1, last));
        if (zr > zs * 1.0015 + 0.02 && zr - zs < max(1.2 * hop, 0.6) + 0.10 * zs) {
            // Back between the last two, closer and closer.
            var lo = last;
            var hi = s;
            for (var j = 0; j < 5; j++) {
                let mid = 0.5 * (lo + hi);
                if (1.0 / mix(w0, w1, mid) > textureLoad(deep, vec2i(a + way * mid), 0).r) { hi = mid; } else { lo = mid; }
            }
            // What the way passes far behind it does not run into: taken for it, a lamp a pixel thin would spread
            // into a pool of light that comes and goes.
            let behind = 1.0 / mix(w0, w1, hi) - textureLoad(deep, vec2i(a + way * hi), 0).r;
            let deepest = 0.15 + 0.008 * zs;
            if (behind < deepest) {
                thin = smoothstep(1.0, 0.4, behind / deepest);
                found = hi;
                break;
            }
        }
        last = s;
    }
    let nv = clamp(-dot(v, m), 0.0, 1.0);
    let f = (0.045 + 0.955 * pow(1.0 - nv, 4.0)) * mix(0.55, 1.0, pool);
    if (found < 0.0) { return under; }
    let q = a + way * found;
    let hit = textureLoad(hdr_tex, vec2i(q), 0);
    let rim = min(min(q.x, size.x - q.x) / (0.06 * size.x), min(q.y, size.y - q.y) / (0.05 * size.y));
    let sure = fade * clamp(rim, 0.0, 1.0) * thin * step(1e-6, abs(hit.a));
    // (The tints are a quarter of the picture.)
    let blur = log2(max(length(q - a) * rough * 2.0, 1e-3) * 0.25);
    let soft_hit = tint_at(q, clamp(blur, 0.0, f32(textureNumLevels(tints)) - 1.0));
    let seen_ = mix(min(hit.rgb, vec3f(40.0)), soft_hit, smoothstep(-2.0, 0.0, blur));
    return mix(under, under * (1.0 - 0.75 * f) + seen_ * f, sure);
}

// No edge is as sharp as its mesh: over the breadth of a thumb the light of one face turns into that of the other;
// corners that go in keep some dust. Told from the distances: over a flat face 1/z runs straight in the picture, so
// that two lines say where two faces meet. `col`: the picture there once `seen_` was shaded.
const ROUNDED: f32 = 0.055;
fn near_at(p: vec2i) -> f32 { return 1.0 / textureLoad(deep, clamp(p, vec2i(0), vec2i(C.size.xy) - 1), 0).r; }
fn edges_worn(px: vec2i, z: f32, col: vec3f, seen_: vec3f) -> vec3f {
    let foot = z * C.lens.y * 2.0 * C.size.w;
    let hi = vec2i(C.size.xy) - 1;
    let w0 = 1.0 / z;
    let bent = z * z / foot;
    let reach = clamp(i32(round(ROUNDED / foot)), 2, 28);
    let wide = f32(reach);
    let dust = clamp(i32(round(0.11 / foot)), 1, 5);
    let shows = smoothstep(0.4, 1.2, ROUNDED / foot);
    var in_ = 0.0;
    var best = 1.0;
    var other = vec2i(0);
    for (var k = 0; k < 4; k++) {
        let line = array<vec2i, 4>(vec2i(1, 0), vec2i(0, 1), vec2i(1, 1), vec2i(1, -1))[k];
        let long = length(vec2f(line));
        in_ = max(in_, (near_at(px - line * dust) + near_at(px + line * dust) - 2.0 * w0) * bent / (long * f32(dust)));
        // (Too small to show; or nothing turns away there, as nearly everywhere.)
        if (shows <= 0.0) { continue; }
        let ends = vec2f(near_at(px - line * reach), near_at(px + line * reach));
        if ((2.0 * w0 - ends.x - ends.y) * bent < 0.02 * long * wide) { continue; }
        for (var side = 0; side < 2; side++) {
            let way = select(line, -line, side == 1);
            // This face, from behind; the next one, from two points ahead; where they cross.
            let own = (w0 - select(ends.x, ends.y, side == 1)) / wide;
            let b = select(ends.y, ends.x, side == 1);
            let next = (near_at(px + way * 2 * reach) - b) / wide;
            let turn = own - next;
            if (turn * bent < 0.20 * long) { continue; }
            let t = (b - next * wide - w0) / turn;
            if (t < 0.0 || t * long >= best * wide) { continue; }
            // (They do meet there: past the edge one is on the next face, not on what lies behind.)
            let over = i32(ceil(2.0 * t + 0.5));
            let just = i32(ceil(1.2 * t + 0.5));
            let slack = (0.2 * ROUNDED + 0.5 * foot) * w0 * w0;
            if (abs(near_at(px + way * over) - b - next * (f32(over) - wide)) > slack || abs(near_at(px + way * just) - b - next * (f32(just) - wide)) > slack) { continue; }
            best = t * long / wide;
            other = way * over;
        }
    }
    var out = col;
    if (best < 1.0) {
        let there = textureLoad(hdr_tex, clamp(px + other, vec2i(0), hi), 0);
        // (Half and half on the edge itself. A lamp does not run over its frame.)
        let share = 0.5 * (1.0 - best) * (1.0 - best) * shows * step(1e-6, there.a);
        out *= mix(vec3f(1.0), clamp(there.rgb / max(seen_, vec3f(1e-4)), vec3f(0.2), vec3f(4.0)), share);
    }
    let dusty = smoothstep(0.5, 2.0, in_) * (1.0 - smoothstep(6.0, 14.0, in_)) * min(1.0, 0.16 / foot);
    return out * (1.0 - 0.28 * dusty);
}

@fragment
fn fs_city(in: ScreenOut) -> @location(0) vec4f {
    let px = vec2i(in.pos.xy);
    let near = u.occl_n.w;
    let hdr = textureLoad(hdr_tex, px, 0);
    let r = ray_at(in.pos.xy);
    let on_ground = hdr.a != 0.0;
    let z = textureLoad(deep, px, 0).r;
    let t_hit = select(1e9, z * length(vec3f(r.ndc * C.lens.xy, 1.0)), on_ground);
    let mus = dot(r.up, r.l);
    let e = u.sun.w * u.sun_color.rgb * ecl_view;
    let four = four_of(px, z);

    var col = vec3f(0.0);
    if (on_ground) {
        var h = vec4f(0.0);
        var f = vec4f(0.0);
        for (var k = 0; k < 4; k++) {
            h += four.w[k] * textureLoad(hidden, four.at[k], 0);
            f += four.w[k] * textureLoad(facing, four.at[k], 0);
        }
        col = hollowed(h, f, hdr.rgb, vec3f(r.ndc * C.lens.xy, 1.0) * z, mus, e);
        if (hdr.a > 0.0 && z < 1200.0) { col = edges_worn(px, z, col, hdr.rgb); }
        let show = C.look.w;
        if (show > 0.5) {
            if (show < 1.5) { return vec4f(vec3f(h.a), -1.0); }
            if (show < 2.5) { return vec4f(vec3f(f.a), -1.0); }
            if (show < 3.5) { return vec4f(f.xyz * vec3f(1.0, 1.0, -1.0) * 0.5 + 0.5, -1.0); }
            return vec4f(h.rgb * u.sun_color.w, -1.0);
        }
        col = mix(hdr.rgb, col, near);
        if ((C.more.w > 0.0 || glassy() || steely()) && t_hit < 900.0) { col = in_the_wet(px, vec3f(r.ndc * C.lens.xy, 1.0) * z, normalize(f.xyz + vec3f(0.0, 0.0, 1e-6)), col); }
        if (C.more.x > 0.0) {
            let o = textureLoad(from_orbit, px, 0);
            // (Each as bright as it would be on its own: they are not exposed alike by night.)
            let now = longer(mus, near);
            col = mix(col * longer(mus, C.more.y) / now, o.rgb / now, C.more.x * step(0.5, o.a));
        }
    } else {
        if (near < 0.999 || stars_left((length(r.ro) - 1.0) * u.occl_n.z, mus) > 0.001) { col = stars(yrot_cs(r.rd_w, u.lean.z, -u.lean.w), near); }
        for (var k = 2; k >= 0; k--) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && (k == 0 || s.view.z < 1.5)) { col = star_disc(s, r.rd_w, col); }
        }
        for (var k = 1; k < 3; k++) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && s.view.z > 1.5) { col = star_disc(s, r.rd_w, col); }
        }
    }
    var left = vec3f(0.0);
    var light = vec3f(0.0);
    for (var k = 0; k < 4; k++) {
        left += four.w[k] * textureLoad(veil_left, four.at[k], 0).rgb;
        light += four.w[k] * textureLoad(veil_light, four.at[k], 0).rgb;
    }
    col = col * left + light;
    let lights = array<vec3f, 3>(in.light0, in.light1, in.light2);
    let sources = array<vec4f, 3>(in.src0, in.src1, in.src2);
    for (var k = 0; k < 3; k++) {
        let s = sky_star(k);
        if (s.dir.w <= 0.0) { continue; }
        col += star_glare(s, r.rd_w, sources[k], lights[k], on_ground);
    }
    // (With what is close enough to keep its own warmth: fs_expose.)
    return vec4f(min(max(col, vec3f(0.0)), vec3f(6.0e4)), select(0.0, exp(-t_hit / 5000.0), on_ground));
}

// ---------------------------------------------------------------- exposure

@group(2) @binding(0) var scene: texture_2d<f32>;
@group(2) @binding(1) var glow: texture_2d<f32>;
@group(2) @binding(2) var smooth_: sampler;

@fragment
fn fs_expose(in: ScreenOut) -> @location(0) vec4f {
    let px = vec2i(in.pos.xy);
    let near = u.occl_n.w;
    let s = textureLoad(scene, px, 0);
    if (s.a < 0.0) { return vec4f(pow(s.rgb, vec3f(2.2)), 1.0); }
    let mus = dot(normalize(tilt_inv(u.cam.xyz)), tilt_inv(normalize(u.sun.xyz)));
    let spread = textureSampleLevel(glow, smooth_, in.pos.xy * C.size.zw, 0.0).rgb;
    // (As much is taken from the lights as is spread round them.)
    var col = mix(s.rgb, spread, mix(0.05, 0.07, smoothstep(0.05, -0.12, mus)) * near);
    let lights = array<vec3f, 3>(in.light0, in.light1, in.light2);
    let places = array<vec3f, 3>(in.at0, in.at1, in.at2);
    let sources = array<vec4f, 3>(in.src0, in.src1, in.src2);
    let uv = (in.pos.xy - low_u.jitter.xy) / u.screen.xy;
    let ndc = vec2f(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
    for (var k = 0; k < 3; k++) {
        let s_ = sky_star(k);
        if (s_.dir.w <= 0.0 || fract(s_.view.z) <= 0.25) { continue; }
        // (Its place comes with how dark it is around: see vs_low.)
        if (k > 0 && places[k].z <= 0.5) { continue; }
        if (k == 0 && in.at0.z <= 0.5) { continue; }
        let half_v = u.screen.z * u.screen.y * 0.5;
        col += star_flares(ndc * vec2f(half_v * u.screen.x / u.screen.y, half_v), places[k].xy, sources[k].w, lights[k], star_small(s_));
    }
    let open = longer(mus, near) * exp2(select(-in.at0.z, in.at0.z - 1.0, in.at0.z > 0.5) * 0.6);
    let dim = near * smoothstep(0.0, -0.22, mus) * smoothstep(0.10, 0.012, luma3(col) * u.sun_color.w * open);
    col = mix(col, luma3(col) * vec3f(0.62, 0.92, 1.55), 0.30 * dim);
    let was = aces(col * u.sun_color.w * 0.5);
    let lit = col * u.sun_color.w * open;
    let shown = mix(was, mix(agx(lit * 0.74), aces(lit * 0.49), 0.60), near);
    // Warm in the light, blue-grey in the shade.
    let tone = luma3(shown);
    return vec4f(shown * mix(vec3f(1.0), mix(vec3f(0.955, 1.0, 1.045), mix(vec3f(0.985, 1.0, 1.015), vec3f(1.030, 1.004, 0.945), s.a), smoothstep(0.03, 0.45, tone)), near), 1.0);
}
