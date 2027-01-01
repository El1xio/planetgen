// The picture of a low flight, out of what the ground pass left: the air between, the sky, the
// clouds and the sun through them, then exposure. Appended to composite.wgsl, whose sky and stars
// it uses; that one still draws everything seen from orbit, and this one becomes it on the way up.

@group(1) @binding(1) var fluff: texture_3d<f32>;
@group(1) @binding(2) var soft: sampler;
struct Low {
    jitter: vec4f,   // of this frame, pixels; its number; how much of the clouds are those from below
    // How high the clouds begin, metres above the sphere; 1: standing on the ground; 1: with mist
    // (low_mist.wgsl); 1: on a world without cities.
    place: vec4f,
}
@group(1) @binding(3) var<uniform> low_u: Low;

fn cloud_low() -> f32 { return low_u.place.x; }

// ---------------------------------------------------------------- the air, in metres

const AIR_H: f32 = 8000.0;
const HAZE_H: f32 = 1300.0;

// What the air sends round (r), what it takes from the light that goes on (t), its haze (m).
// (And what its ozone, high up, keeps of a low sun: the green first, which leaves the dusk its rose.)
struct Air { r: vec3f, t: vec3f, m: f32, o: vec3f }
fn air_of() -> Air {
    // (lib.rs: what the planet's atmosphere was set to.)
    let r = u.atm.xyz * u.atm.w / 1.55;
    let m = u.atm2.x * u.atm.w / 0.92;
    let c = clamp(r, vec3f(0.02), vec3f(2.5)) * 31.0e-6;
    // (Under a sky that is not blue the clouds would turn the other colour: they stay nearly white.)
    let blue = smoothstep(0.1, 0.6, (c.b - c.r) / max(c.b, 1e-9));
    return Air(mix(mix(vec3f(dot(c, vec3f(0.3, 0.4, 0.3))), c, 0.42) * vec3f(0.92, 1.0, 1.12), c, blue), mix(vec3f(dot(c, vec3f(0.35, 0.40, 0.25))), c, mix(0.25, 1.0, blue)), clamp(m, 0.15, 2.5) * 0.85e-5, vec3f(0.0125, 0.0400, 0.0022) * blue);
}

// The same on the worlds without cities: a sky that deepens overhead whatever its hue, and a low sun
// that reddens under any of them, for the dust and the drops always take the blue first.
fn air_wild() -> Air {
    var a = air_of();
    let r = u.atm.xyz * u.atm.w / 1.55;
    let blue = smoothstep(0.1, 0.6, (r.b - r.r) / max(r.b, 1e-9));
    let grey = dot(a.r, vec3f(0.3, 0.4, 0.3));
    // (Thick air that is not blue turned the whole sky to one flat veil.)
    let thin = mix(min(1.0, 1.25e-5 / max(grey, 1e-9)), 1.0, blue);
    let t = dot(a.t, vec3f(0.35, 0.40, 0.25));
    a.r = max(mix(vec3f(grey), a.r, mix(1.30, 1.06, blue)), vec3f(0.1 * grey)) * thin;
    a.t = mix(mix(a.t, t * vec3f(0.60, 0.97, 1.42), 0.65), a.t, blue) * thin;
    a.o = mix(vec3f(0.004, 0.016, 0.004), a.o, blue);
    return a;
}

// Height above the ground's sphere after `t` metres, starting at `h0`; mu: cosine to the vertical.
fn height_on(h0: f32, mu: f32, t: f32, R: f32) -> f32 {
    let r0 = R + h0;
    let d = t * (2.0 * r0 * mu + t);
    return h0 + d / (sqrt(max(r0 * r0 + d, 1.0)) + r0);
}

// Air crossed on the way to the sun from height h, for each metre of it at the bottom.
fn sun_air(h: f32, mu: f32) -> vec2f {
    let deg = degrees(acos(clamp(mu, -1.0, 1.0)));
    let m = 1.0 / (max(mu, 0.0) + 0.15 * pow(max(93.885 - min(deg, 93.0), 0.5), -1.253));
    return vec2f(AIR_H * exp(-max(h, 0.0) / AIR_H), HAZE_H * exp(-max(h, 0.0) / HAZE_H)) * min(m, 60.0);
}
fn sunlight(h: f32, mu: f32, a: Air) -> vec3f {
    let o = sun_air(h, mu);
    return exp(-(a.t * o.x + a.m * 1.1 * o.y) - a.o * min(1.0 / (max(mu, 0.0) + 0.05), 20.0)) * smoothstep(-0.07, 0.02, mu);
}

fn mie(mu: f32) -> f32 {
    let g = 0.78;
    return 3.0 / (8.0 * PI) * ((1.0 - g * g) * (1.0 + mu * mu)) / ((2.0 + g * g) * pow(max(1.0 + g * g - 2.0 * g * mu, 1e-4), 1.5));
}

// Light the air adds along `t1` metres of the ray and what it lets through. `shafts`: the shadows
// of the clouds stand in it. ro: planet radii, in the planet's axes; l the sun there.
fn air_along(ro: vec3f, rd: vec3f, l: vec3f, t1: f32, steps: i32, e: vec3f, jitter: f32, shafts: bool) -> Scatter {
    return air_through(air_of(), ro, rd, l, t1, steps, e, jitter, shafts, 0.0);
}

// `wild`: 1 on the worlds without cities.
fn air_through(a: Air, ro: vec3f, rd: vec3f, l: vec3f, t1: f32, steps: i32, e: vec3f, jitter: f32, shafts: bool, wild: f32) -> Scatter {
    var out = Scatter(vec3f(0.0), vec3f(1.0));
    let R = u.occl_n.z;
    let up0 = normalize(ro);
    let h0 = (length(ro) - 1.0) * R;
    let mu = dot(rd, up0);
    let nu = dot(rd, l);
    let mus0 = dot(up0, l);
    let ph_r = 3.0 / (16.0 * PI) * (1.0 + nu * nu);
    // (A narrow glory close round the sun, on top of the wide glow.)
    let ph_m = mix(mie(nu), 0.70 * mie(nu) + 0.06 * hg(nu, 0.94), wild);
    var last = 0.0;
    var trans = vec3f(1.0);
    var cover = 0.0;
    if (shafts) { cover = low_cover(normalize(spin(ro + rd * min(t1, 12000.0) / R, -u.ring_color.w))); }
    let sun_p = spin(l, -u.ring_color.w);
    for (var i = 0; i < steps; i++) {
        // Finer near the eye.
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
            sun *= mix(mix(0.15, 0.03, wild), 1.0, cloud_shadow(pp * R, normalize(pp), sun_p, cover));
        }
        // Light come round by other ways: from the whole sky and off the ground.
        let round = (sr * 0.040 + vec3f(sm) * 0.030) * sunlight(max(h, 200.0), max(mus0, mus) + 0.05, a) * smoothstep(-0.16, 0.25, mus);
        let source = (sr * ph_r + sm * ph_m) * sun + round;
        out.inscatter += trans * source * (1.0 - step_) / max(ext, vec3f(1e-9));
        trans *= step_;
    }
    out.inscatter *= e;
    out.transmittance = trans;
    return out;
}

// How far the air goes on along a ray, metres.
fn air_ends(ro: vec3f, rd: vec3f) -> f32 {
    let R = u.occl_n.z;
    let t = ray_sphere(ro, rd, 1.0 + 60000.0 / R);
    return clamp(t.y * R, 1.0, 900000.0);
}

// ---------------------------------------------------------------- clouds

struct Clouds { light: vec3f, left: f32, far: f32 }

// The heaps of low_clouds.wgsl, firmer: without the thin skirts and the crumbs where there is hardly any,
// and worked by billows down to thirty metres, that stand out round the heads and hang in shreds below.
fn heap(b: f32) -> f32 { return clamp((b - 0.08) / 0.55, 0.0, 1.0); }
fn heap_fine(P: vec3f, h: f32, cover: f32, near_: f32) -> f32 {
    let b = heap(cloud_body(P, h, cover));
    if (b <= 0.0) { return 0.0; }
    let q = P + cloud_drift() * 1.15;
    let d = textureSampleLevel(fluff, soft, q / 1792.0, 0.0);
    let e = textureSampleLevel(fluff, soft, q / 448.0, 0.0);
    var grain = d.g * 0.50 + d.b * 0.24 + e.g * 0.17 + e.b * 0.09;
    if (near_ > 0.0) { grain += (textureSampleLevel(fluff, soft, q / 160.0, 0.0).g - 0.45) * 0.24 * near_; }
    let worn = mix(1.0 - grain, grain, smoothstep(0.04, 0.22, h));
    let k = (1.0 - worn) * mix(1.25, 0.88, b);
    return smoothstep(0.02, 0.60, (b - k) / max(1.0 - k, 0.05));
}

fn clouds_along(ro: vec3f, rd: vec3f, l: vec3f, t_hit: f32, e: vec3f, jitter: f32) -> Clouds {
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
    if (a >= b || a > 160000.0) { return out; }
    // (Fewer while the view moves.)
    let steps = i32(mix(42.0, 60.0, smoothstep(0.5, 1.0, u.bio2.w)));
    let air = air_wild();
    let up0 = normalize(ro);
    let mu = dot(rd, up0);
    let nu = dot(rd, l);
    let mus = dot(up0, l);
    let lp = spin(l, -u.ring_color.w);
    let ca = low_cover(normalize(spin(ro + rd * a / R, -u.ring_color.w)));
    let cb = low_cover(normalize(spin(ro + rd * b / R, -u.ring_color.w)));
    // Forward through thin edges, a little back, and even in their depth.
    let ph0 = 0.60 * hg(nu, 0.72) + 0.14 * hg(nu, 0.93) + 0.26 * hg(nu, -0.18);
    let ph1 = 0.6 * hg(nu, 0.40) + 0.4 * hg(nu, -0.08);
    let ph2 = 1.0 / (4.0 * PI);
    let sun = e * sunlight(cloud_low() + 0.5 * CLOUD_DEEP, mus, air);
    let day = smoothstep(-0.12, 0.3, mus);
    let sky_ = e * day * mix(vec3f(0.55), sky_hue(), 0.55) * 0.115;
    let ground = e * day * max(mus, 0.0) * vec3f(0.040, 0.038, 0.030);
    let sigma = 0.030 * clamp(u.haze.w, 0.4, 2.0);
    let up_p = spin(up0, -u.ring_color.w);
    // Steps grow with the distance, the more the longer the way.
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
        // (Told from the steps of a still view, however many there are: or the shape and the light of the
        // clouds would change each time the view sets off and stops.)
        let plain = smoothstep(350.0, 1100.0, dt * f32(steps) / 60.0);
        if (plain < 1.0) { d = heap_fine(P, h, cover, smoothstep(9000.0, 3000.0, t)); }
        if (plain > 0.0) { d = mix(d, heap(cloud_body(P, h, cover)) * 0.8, plain); }
        // (One flies between them, not blindly through.)
        d *= smoothstep(150.0, clear_, t);
        if (d <= 0.002) { continue; }
        // Towards the sun, further and further.
        var od = 0.0;
        var at = 0.0;
        var hop = 55.0;
        // (The first look sees the billows too: it is they that shade one another.)
        for (var j = 0; j < 5; j++) {
            let s = at + hop * 0.5;
            if (j == 0 && plain < 0.5) { od += heap_fine(P + lp * s, h + s * mus / CLOUD_DEEP, cover, 0.0) * hop * 1.3; }
            else { od += heap(cloud_body(P + lp * s, h + s * mus / CLOUD_DEEP, cover)) * hop * 1.2; }
            at += hop;
            hop *= 1.9;
        }
        od *= sigma;
        let ext = d * sigma;
        let powder = 1.0 - 0.75 * exp(-ext * 140.0) * smoothstep(0.6, -0.4, nu);
        let lit = sun * (exp(-od) * ph0 * powder + exp(-od * 0.40) * ph1 * 0.62 + exp(-od * 0.13) * ph2 * 0.60) * 3.3;
        // Dark below, where all that lies over it keeps the sky out.
        let over = cloud_body(P + up_p * 260.0, h + 260.0 / CLOUD_DEEP, cover) * 260.0 + d * 90.0;
        let amb = sky_ * (0.16 + 0.84 * exp(-over * sigma * 0.55)) * (0.45 + 0.55 * smoothstep(0.0, 0.7, h)) + ground * (1.0 - h) * 0.7;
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

// Thin ice high above: combed, seen through.
fn cirrus(ro: vec3f, rd: vec3f, l: vec3f, e: vec3f) -> vec4f {
    let R = u.occl_n.z;
    let h0 = (length(ro) - 1.0) * R;
    if (h0 > 8000.0) { return vec4f(0.0); }
    let t = ray_sphere(ro, rd, 1.0 + 9000.0 / R).y * R;
    let P = spin(ro + rd * t / R, -u.ring_color.w) * R + cloud_drift() * 2.5;
    let c = low_cover(normalize(P));
    let bend = textureSampleLevel(fluff, soft, P / 140000.0, 0.0).r;
    let q = vec3f(P.x * 0.35, P.y * 1.6, P.z * 0.8) + bend * 30000.0;
    let a = textureSampleLevel(fluff, soft, q / 52000.0, 0.0).r;
    let b = textureSampleLevel(fluff, soft, q / 13000.0, 0.0).r;
    // (Combed finer still, or they would be smears.)
    let comb = textureSampleLevel(fluff, soft, vec3f(P.x * 0.16, P.y * 1.7, P.z * 0.5) / 3600.0 + bend * 6.0, 0.0).r;
    let d = smoothstep(0.55, 1.02, (a * 0.72 + b * 0.32 + 0.22 * (c - 0.35)) + (comb - 0.5) * 0.26 * smoothstep(60000.0, 14000.0, t)) * smoothstep(0.42, 0.62, bend) * 0.42;
    let up = normalize(ro);
    let nu = dot(rd, l);
    let sun = sunlight(9000.0, dot(up, l), air_wild());
    let lit = mix(e, vec3f(luma3(e)), 0.5) * sun * (0.35 * hg(nu, 0.8) + 0.65 * hg(nu, 0.12)) * 4.2;
    return vec4f(lit + e * 0.034 * mix(vec3f(0.8), sky_hue(), 0.5) * smoothstep(-0.14, 0.2, dot(up, l)), d * exp(-t / 160000.0) * smoothstep(0.02, 0.12, dot(rd, up)));
}

fn sky_hue() -> vec3f { return u.atm.xyz / max(max(u.atm.x, u.atm.y), max(u.atm.z, 1e-3)); }

// ---------------------------------------------------------------- picture

// Filmic: a soft shoulder that lets strong colours go to white rather than burn (AgX, after
// T. Sobotka; polynomial by B. Wrensch).
fn agx(c0: vec3f) -> vec3f {
    let into = mat3x3f(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336, 0.0792237451477643, 0.0791661274605434, 0.879142973793104);
    let back = mat3x3f(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241, -0.0990297440797205, -0.0989611768448433, 1.15107367264116);
    var x = clamp((log2(max(into * c0, vec3f(1e-10))) + 12.47393) / 16.5, vec3f(0.0), vec3f(1.0));
    let x2 = x * x;
    let x4 = x2 * x2;
    x = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232;
    // A little contrast and colour of its own.
    let l = luma3(x);
    x = pow(max(x, vec3f(0.0)), vec3f(1.42)) * 1.09;
    x = max(mix(vec3f(luma3(x)), x, 1.20), vec3f(0.0));
    return pow(clamp(back * x, vec3f(0.0), vec3f(1.0)), vec3f(2.2));
}

// How dark it is where one stands, as eyes used to it would tell: 1 in the open, more under the
// trees and down the gorges. Out of the ground of the whole picture, read here and there; the sky
// counts as bright.
fn used_to_it(mus: f32) -> f32 {
    let size = vec2f(textureDimensions(hdr_tex));
    var sum = 0.0;
    var weight = 0.0;
    // (Of an evening the open is darker too.)
    let open_ = log2(max(u.sun.w * 0.10 * luma3(u.sun_color.rgb) * max(smoothstep(-0.10, 0.45, mus), 0.15), 1e-4));
    for (var y = 0; y < 14; y++) { for (var x = 0; x < 14; x++) {
        let at = (vec2f(f32(x), f32(y)) + 0.5) / 14.0;
        let c = textureLoad(hdr_tex, vec2i(at * size), 0);
        let w = exp(-3.0 * dot(at - 0.5, at - 0.5));
        let l = select(open_ + 0.5, log2(max(luma3(c.rgb), 1e-5)), c.a > 0.0 && c.a < 3.0);
        sum += w * clamp(l, open_ - 5.0, open_ + 1.0);
        weight += w;
    } }
    let seen_ = sum / weight;
    // (Before snow and white sand they close: on the worlds without cities, which `fs_low` reads.)
    let bright = clamp((seen_ - open_ + 0.45) * 0.60, 0.0, 0.42) * low_u.place.w * mix(0.45, 1.0, smoothstep(0.1, 0.5, mus));
    return exp2(clamp((open_ - 2.1 + 0.20 * low_u.place.w - seen_) * 0.90, 0.0, 2.7 + 0.7 * low_u.place.w) - bright);
}

// The share of a star that no wall, tree or hill hides, out of points spread over its disc (a few
// pixels at least, so that it goes out smoothly behind an edge).
fn star_open(at: vec3f, rs: f32) -> f32 {
    // (Behind the camera, nothing tells.)
    if (at.z <= 0.5) { return 1.0; }
    let size = vec2f(textureDimensions(hdr_tex));
    let to_px = size.y / (u.screen.z * u.screen.y);
    // (Just out of the picture, what stands at its edge tells for it.)
    let c = clamp(size * 0.5 + vec2f(at.x, -at.y) * to_px, vec2f(0.0), size - 1.0);
    let r = max(tan(min(rs, 1.0)) * to_px, size.y * 0.003);
    var open_ = 0.0;
    for (var k = 0; k < 32; k++) {
        let a = f32(k) * 2.3999632;
        let p = c + vec2f(cos(a), sin(a)) * r * sqrt((f32(k) + 0.5) / 32.0);
        open_ += select(1.0, 0.0, textureLoad(hdr_tex, vec2i(clamp(p, vec2f(0.0), size - 1.0)), 0).a > 0.0);
    }
    return open_ / 32.0;
}

// The glare and the flares of the stars are laid over the whole picture: none from a hidden one.
fn vs_stars(i: u32) -> ScreenOut {
    var o = vs_fullscreen(i);
    o.light0 *= star_open(o.at0, o.src0.w);
    o.light1 *= star_open(o.at1, o.src1.w);
    o.light2 *= star_open(o.at2, o.src2.w);
    return o;
}

@vertex
fn vs_low(@builtin(vertex_index) i: u32) -> ScreenOut {
    var o = vs_stars(i);
    // (By day: the night has its own way of being seen.)
    let mus = dot(normalize(tilt_inv(u.cam.xyz)), tilt_inv(normalize(u.sun.xyz)));
    // (Carried with whether the first star is before the camera.)
    let more = log2(used_to_it(mus)) * smoothstep(-0.10, 0.04, mus) * low_u.place.y;
    let wild = 8.0 * low_u.place.w;
    o.at0.z = select(-more - wild, 1.0 + more + wild, o.at0.z > 0.5);
    return o;
}

@fragment
fn fs_low(in: ScreenOut) -> @location(0) vec4f {
    let px = vec2i(in.pos.xy);
    let near = u.occl_n.w;
    // Clouds from below, or those of the view from orbit.
    let under = low_u.jitter.w;
    let R = u.occl_n.z;
    var hdr = textureLoad(hdr_tex, px, 0);
    let d = hdr.a;
    // (What stands within a few steps is no rim of a hollow: it would wear a dark halo.)
    let shut = mix(1.0, hollows(px, d), smoothstep(0.008, 0.070, d));
    let uv = (in.pos.xy - low_u.jitter.xy) / u.screen.xy;
    let ndc = vec2f(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
    let far = u.inv_view_proj * vec4f(ndc, 1.0, 1.0);
    let ro_w = u.cam.xyz;
    let rd_w = normalize(far.xyz / far.w - ro_w);
    let l_w = normalize(u.sun.xyz);
    if (u.occl_n.x > 0.5) { ecl_view = eclipse(ro_w); }
    let ro = tilt_inv(ro_w);
    let rd = tilt_inv(rd_w);
    let l = tilt_inv(l_w);
    let up = normalize(ro);
    let grain = fract(52.9829189 * fract(dot(in.pos.xy, vec2f(0.06711056, 0.00583715))) + low_u.jitter.z * 0.61803399);
    let on_ground = d > 0.0;
    let t_hit = select(1e9, d * 1000.0, on_ground);
    let mus = dot(up, l);

    var col = hdr.rgb * mix(1.0, shut, near);
    if (!on_ground) {
        col = vec3f(0.0);
        // (By day the light of the air hides them: not worth working out.)
        if (near < 0.999 || stars_left((length(ro) - 1.0) * R, mus) > 0.001) { col = stars(yrot_cs(rd_w, u.lean.z, -u.lean.w), near); }
        for (var k = 2; k >= 0; k--) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && (k == 0 || s.view.z < 1.5)) { col = star_disc(s, rd_w, col); }
        }
        for (var k = 1; k < 3; k++) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && s.view.z > 1.5) { col = star_disc(s, rd_w, col); }
        }
    }
    let e = u.sun.w * u.sun_color.rgb * ecl_view;
    let own = u.atm2.y > 0.5;
    let air = air_wild();
    // What hangs over the ground: its light, and what it lets through.
    let mist = vec4f(0.0, 0.0, 0.0, 1.0);

    // The view from orbit, as long as some of it is left.
    var high = col;
    if (near < 0.999 || under < 0.999) {
        let t_limit = select(1e9, t_hit / R, on_ground);
        if (u.cloud.y > 0.0 && u.deck2.w > 0.0 && under < 0.999) {
            let v = march_clouds(ro, rd, l, grain, t_limit, on_ground);
            high = mix(high, v.rgb + high * v.w, 1.0 - under);
            // (The same clouds stand in the air of the near view too, on the way.)
            col = high;
        }
    }
    if (near < 0.999) {
        let t_limit = select(1e9, t_hit / R, on_ground);
        let sc = atmosphere(ro, rd, t_limit, l, e);
        if (!on_ground) { high *= 1.0 - exp((1.0 - length(ro)) * R / 12000.0) * u.atm2.y * smoothstep(-0.25, -0.05, mus); }
        high = high * sc.transmittance + sc.inscatter;
    }

    if (own && near > 0.001) {
        let full = u.bio2.w > 0.75;
        let t_air = min(t_hit, air_ends(ro, rd));
        if (!on_ground) {
            // By day its light hides the stars.
            col *= 1.0 - exp(-max(length(ro) - 1.0, 0.0) * R / 12000.0) * smoothstep(-0.25, -0.05, mus) * (1.0 - smoothstep(0.9990, 0.9999, dot(rd_w, l_w)));
            if (u.cloud.y > 0.0 && under > 0.0) {
                let c = cirrus(ro, rd, l, e);
                col = mix(col, c.rgb, c.a * under);
            }
        }
        // Behind the clouds, then before them.
        if (on_ground) { col = col * mist.a + mist.rgb; }
        let all = air_through(air, ro, rd, l, t_air, select(12, 20, full), e, grain, under > 0.5 && u.cloud.y > 0.0, 1.0);
        var seen_ = col * all.transmittance + all.inscatter;
        if (u.cloud.y > 0.0 && under > 0.0) {
            let c = clouds_along(ro, rd, l, t_hit, e, grain);
            if (c.left < 0.999) {
                let before = air_through(air, ro, rd, l, min(c.far, t_air), 7, e, grain, false, 1.0);
                let shown = c.light * before.transmittance + before.inscatter * (1.0 - c.left);
                // (The furthest melt into the air at the horizon.)
                let k = under * exp(-max(c.far - 25000.0, 0.0) / 45000.0);
                seen_ = mix(seen_, seen_ * c.left + shown, k);
            }
        }
        if (!on_ground) { seen_ = seen_ * mist.a + mist.rgb; }
        // The air is never quite dark by night.
        let dark = smoothstep(0.02, -0.18, mus) * (1.0 - exp(-min(t_hit, 60000.0) / 22000.0));
        seen_ += e * vec3f(0.0004, 0.0007, 0.0014) * dark * (1.0 - 0.45 * smoothstep(0.0, 0.7, dot(rd, up)));
        col = mix(high, seen_, near);
    } else {
        col = high;
    }
    if (u.shine_color.w > 0.5 && own) {
        let sd = tilt_inv(u.shine.xyz);
        col += air_along(ro, rd, sd, min(t_hit, air_ends(ro, rd)), 8, u.shine_color.rgb * u.sun.w * u.sun_color.rgb, grain, false).inscatter;
    }
    let rh = ring_hit(ro_w, rd_w);
    if (rh.x > 0.0 && !on_ground) {
        let p = ro_w + rd_w * rh.x;
        let dens = ring_density(rh.y);
        var lit = 1.0;
        if (ray_sphere(p, l_w, u.planet.x).x > 0.0) { lit = 0.03; }
        col = mix(col, col + u.ring_color.rgb / PI * u.sun.w * u.sun_color.rgb * lit * 0.6, dens * 0.6);
    }
    let lights = array<vec3f, 3>(in.light0, in.light1, in.light2);
    let places = array<vec3f, 3>(in.at0, in.at1, in.at2);
    let sources = array<vec4f, 3>(in.src0, in.src1, in.src2);
    for (var k = 0; k < 3; k++) {
        let s = sky_star(k);
        if (s.dir.w <= 0.0) { continue; }
        col += star_glare(s, rd_w, sources[k], lights[k], on_ground);
        if (fract(s.view.z) > 0.25 && places[k].z > 0.5) {
            let half_v = u.screen.z * u.screen.y * 0.5;
            col += star_flares(ndc * vec2f(half_v * u.screen.x / u.screen.y, half_v), places[k].xy, sources[k].w, lights[k], star_small(s));
        }
    }
    col += spill(px) * 0.10 * near;

    // Exposed for the light there is: longer as the day goes down.
    let open = mix(1.0, 1.0 + 1.4 * smoothstep(0.35, 0.0, mus) + select(3.4, 0.0, u.bio.w > 0.0) * smoothstep(0.02, -0.12, mus), near) * exp2(select(-in.at0.z, in.at0.z - 1.0, in.at0.z > 0.5) - 8.0 * low_u.place.w);
    // In the dark one hardly sees colours, but for what shines.
    let dim = near * smoothstep(0.0, -0.22, mus) * smoothstep(0.10, 0.012, luma3(col) * u.sun_color.w * open);
    col = mix(col, luma3(col) * vec3f(0.62, 0.92, 1.55), 0.72 * dim * select(0.12, 1.0, on_ground));
    let was = aces(col * u.sun_color.w * 0.5);
    // (Half of each curve: the depth of the one in the shadows, the soft whites of the other.)
    // (Eyes made to the dark of a forest: the spots of sun keep their matter.)
    let used = max(select(-in.at0.z, in.at0.z - 1.0, in.at0.z > 0.5) - 8.0 * low_u.place.w, 0.0) * low_u.place.w;
    let bold = luma3(col) * u.sun_color.w * open;
    let lit = col * u.sun_color.w * open * pow(min(0.75 / max(bold, 1e-4), 1.0), 0.55 * smoothstep(0.2, 1.6, used) * near);
    var shown = mix(was, mix(agx(lit * 0.74), aces(lit * 0.49), 0.60), near);
    if (u.view2.x > 0.5 && on_ground && u.detail.z > 0.5) {
        let nf = spin(normalize(ro + rd * t_hit / R), -u.ring_color.w);
        let ov = climate_layer(nf, max(t_hit / R, 1e-7) * u.screen.z, in.pos.xy);
        shown = mix(shown, ov.rgb, ov.a * u.view2.y);
    }
    return vec4f(shown, 1.0);
}
