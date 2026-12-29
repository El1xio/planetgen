// Full-screen layer: starfield, cloud layer, single-scattering atmosphere, tonemapping.

@group(1) @binding(0) var hdr_tex: texture_2d<f32>;


// ---------------------------------------------------------------- volumetric giants
//
// The clouds of a giant as a participating medium in a shell above the painted bands
// (which become the deep layer seen through the gaps). Density comes from the weather
// map the generator wrote (cloud-top altitude, coverage), shaped by a vertical profile and
// eroded by noise drawn out along the jets; light is marched towards the star for
// self-shadowing, with a soft multiple-scattering term.

struct VolSample {
    dens: f32,
    alb: vec3f,
    // Thermal glow of hot giants, from deep in the shell.
    glow: f32,
}

fn vol_sample(p: vec3f, fine: bool) -> VolSample {
    var out: VolSample;
    out.dens = 0.0;
    out.alb = vec3f(0.0);
    out.glow = 0.0;
    let H = u.deck2.w;
    let r = length(p);
    let h = (r - 1.0) / H;
    if (h < 0.0 || h > 1.0) { return out; }
    let n = p / r;
    let nl = spin(n, -u.ring_color.w);
    // A blurred read of the weather map: clouds thin out gradually at band edges.
    let w = mix(textureSampleLevel(material_tex, lin, nl, 4.0), textureSampleLevel(material_tex, lin, nl, 1.0), 0.35);
    let top = w.b;
    let cov = w.a;
    // Rounded base, cloud tops at the local altitude.
    let prof = smoothstep(0.0, 0.15, h) * (1.0 - smoothstep(top - 0.3, top, h));
    let base = cov * prof;
    if (base <= 0.002) { return out; }

    // Erosion by noise stretched along the flow and sheared by the jets: fibrous decks,
    // billowy tops. Coordinates include the altitude so the structure changes with height.
    let bands = max(u.ring_normal.w, 1.0);
    let lat = asin(clamp(nl.y, -1.0, 1.0));
    let q0 = spin(nl, cos(lat * bands * 1.5708) * 0.25);
    // Three scales: broad billows, puffy cells, fine fibres along the flow.
    let f = 14.0;
    // The noise drifts with the weather time: the decks churn while the planet turns.
    let q = vec3f(q0.x * f, q0.y * f * 2.2, q0.z * f) + u.seed.xyz + weather_drift(u.wclock.x) * 0.5 + vec3f(h * 0.8, h * 0.4, -h * 0.6);
    var e = snoise(q) * 0.5;
    e += (1.0 - abs(snoise(q * 2.7 + vec3f(7.1)))) * 0.35 - 0.2;
    if (fine) {
        let qf = vec3f(q0.x * 55.0, q0.y * 170.0, q0.z * 55.0) + u.seed.zxy;
        e += (1.0 - abs(snoise(q * 7.5 + vec3f(3.3)))) * 0.16 - 0.09;
        e += snoise(qf) * 0.05;
    }
    let ero = (e * 0.5 + 0.5) * 0.7;
    out.dens = clamp((base - ero) / max(1.0 - ero, 1e-3), 0.0, 1.0);
    // Cloud colour from the bands below, brighter and paler towards the tops.
    let alb = deck_alb;
    out.alb = mix(alb * 0.85, mix(alb, vec3f(luma3(alb)), 0.25) * 1.15, smoothstep(0.2, 1.0, h));
    // Thermal glow reaches the lower cloud layers from the hot interior.
    out.glow = select(0.0, 1.0 - smoothstep(0.0, 0.8, h), u.thermal.y > 0.0);
    return out;
}

fn luma3(c: vec3f) -> f32 { return dot(c, vec3f(0.2126, 0.7152, 0.0722)); }

fn hg(mu: f32, g: f32) -> f32 {
    let g2 = g * g;
    return (1.0 - g2) / (4.0 * PI * pow(1.0 + g2 - 2.0 * g * mu, 1.5));
}

// ---------------------------------------------------------------- volumetric clouds, rocky worlds
//
// A cloud layer of real depth: flat-bottomed, cauliflower-topped cumulus whose height grows
// with the local cover. The cover itself is the existing weather field (systems, cells,
// cyclones), baked into a cube texture and read at every step; the steps add the vertical
// profile and the 3D erosion.

fn cloud_shell() -> vec2f {
    let H = u.deck2.w;
    let r0 = 1.0 + max(u.cloud.w - H * 0.5, 0.002);
    return vec2f(r0, r0 + H);
}

// Density at p, given the optical density of the cover there (0..1). `fine` adds the
// small billows. The texture modulates the density rather than cutting it at a threshold:
// thin cover breaks into wisps and soft cells, thick cover keeps its mass and only its tops
// rise and fall in billows, so no cut-out outline appears at any scale.
fn cloud_tex(p: vec3f, fine: bool) -> f32 {
    // Carried by the wind with the cover (weather()), and boiling faster than it.
    if (u.simu.x < 0.5) {
        return cloud_tex_at(spin(p, -u.ring_color.w - WEATHER_WIND * u.wclock.x), fine);
    }
    // Along the simulated winds: read at each keyframe's origin of the air (cloud_flow_mix).
    let pl = spin(p, -u.ring_color.w);
    let r = length(pl);
    let n = pl / max(r, 1e-6);
    let g = cloud_flow_mix(n);
    var t = 0.0;
    if (g < 1.0) { t = cloud_tex_at(cloud_from(n, false) * r, fine); }
    if (g > 0.0) { t = mix(t, cloud_tex_at(cloud_from(n, true) * r, fine), g); }
    return t;
}

fn cloud_tex_at(pl: vec3f, fine: bool) -> f32 {
    // Drawn out a little along the zonal wind.
    let q = vec3f(pl.x * 38.0, pl.y * 60.0, pl.z * 38.0) + u.seed.zxy + weather_drift(u.wclock.x) * 3.0;
    var t = snoise(q) * 0.5 + snoise(q * 2.3 + vec3f(5.3)) * 0.27;
    if (fine) {
        t += snoise(q * 5.4 + vec3f(1.9)) * 0.14 + snoise(q * 12.5 + vec3f(8.1)) * 0.07;
    }
    return clamp(t * 0.85 + 0.5, 0.0, 1.0);
}

fn cumulus(p: vec3f, cov: f32, top_in: f32, fine: bool) -> f32 {
    let sh = cloud_shell();
    let H = sh.y - sh.x;
    let h = (length(p) - sh.x) / H;
    if (h < 0.0 || h > 1.0 || cov <= 0.004) { return 0.0; }
    // Cloud tops by regime, taller where the cover is dense, billowing with the texture.
    // Above the highest top the texture could raise, there is no cloud: skip the noise.
    let top_base = top_in * mix(0.7, 1.05, cov);
    if (h >= clamp(top_base * 1.15, 0.08, 1.0)) { return 0.0; }
    var tex = top_puff;
    if (top_on < 1.0) { tex = mix(cloud_tex(p, fine), tex, top_on); }
    let top = clamp(top_base * (0.7 + 0.45 * tex), 0.08, 1.0);
    let prof = smoothstep(0.0, 0.07, h) * (1.0 - smoothstep(top * 0.4, top, h));
    // Thin cover is broken up by the texture, dense cover barely.
    let breakup = mix(0.9, 0.45, smoothstep(0.1, 0.85, cov))
        * (1.0 - 0.85 * smoothstep(0.95, 1.0, u.cloud.x));
    let t = smoothstep(0.15, 0.85, tex);
    return cov * prof * mix(1.0, t * 1.4, breakup);
}

// Overcast worlds (Venus-like decks): from orbit their clouds are not a blank white but
// patterned by the super-rotating winds: zonal streaks, dark and bright chevrons bending
// towards the equator (Venus' Y feature), a darker polar collar around a bright vortex.
// Returns a tint for the cloud colour (1 on partly cloudy worlds).
fn overcast_tint(n_ground: vec3f) -> vec3f {
    let over = smoothstep(0.95, 1.0, u.cloud.x);
    if (over <= 0.0) { return vec3f(1.0); }
    // The deck super-rotates over the ground and its pattern slowly changes.
    let n = spin(n_ground, -WEATHER_WIND * u.wclock.x);
    let s = u.seed.xyz + weather_drift(u.wclock.x) * 0.5;
    let lat = asin(clamp(n.y, -1.0, 1.0));
    let alat = abs(lat);
    let lon = atan2(n.z, n.x);
    let streaks = fbm(vec3f(n.x * 2.5, n.y * 16.0, n.z * 2.5) + s, 5, 2.0, 0.55);
    let warp = fbm(n * 3.0 + s.zxy, 4, 2.0, 0.5);
    let chevron = sin(lon * 2.0 + 2.6 * alat + warp * 2.2) * (1.0 - smoothstep(0.9, 1.2, alat));
    let cells = fbm(n * 14.0 + s.yzx, 3, 2.0, 0.5) * (1.0 - smoothstep(0.3, 0.7, alat));
    let collar = exp(-pow((alat - 1.12) / 0.09, 2.0));
    let vortex = 1.0 - smoothstep(1.3, 1.45, alat);
    var v = 0.55 + 0.3 * streaks + 0.24 * chevron + 0.14 * cells - 0.3 * collar + 0.2 * (1.0 - vortex);
    v = clamp(v, 0.0, 1.0);
    let tint = mix(vec3f(0.5, 0.4, 0.27), vec3f(1.05, 1.03, 1.0), v);
    return max(mix(vec3f(1.0), tint, over * u.thermal.y), vec3f(0.05));
}

// Lightning in the storm clouds (dense, towering cover): brief flashes lighting the cloud
// from inside, seen above all on the night side. Timed by the animation clock (real
// seconds), so a flash stays a flash at any simulation speed; none in a still image.
// `n`: planet-fixed direction, `w`: the weather there.
fn lightning(n: vec3f, w: vec2f) -> f32 {
    if (u.cam.w <= 0.0) { return 0.0; }
    // Only the deepest, towering storm cores.
    let storm = smoothstep(0.65, 0.92, w.x) * smoothstep(0.7, 0.95, w.y);
    if (storm <= 0.0) { return 0.0; }
    // Strike points in cells of a 3D grid; the 8 cells around the point are looked at, so
    // a flash spreads as a round glow across the cell borders.
    let g = n * 40.0;
    let base = floor(g - 0.5);
    var light = 0.0;
    for (var k = 0; k < 8; k++) {
        let cell = base + vec3f(f32(k & 1), f32((k >> 1) & 1), f32((k >> 2) & 1));
        let h = cyc_hash(cell + u.seed.xyz);
        // A flash is brief (a twentieth of a second, fading fast) and rare: in the most
        // active cell, about one every fifteen seconds of real time.
        let ph = u.cam.w * 20.0 + h.x * 97.0;
        let slot = floor(ph);
        let f = cyc_hash(vec3f(slot * 0.137, cell.x + cell.z * 1.3, cell.y + h.y * 7.0));
        if (f.x > 0.0033 * storm) { continue; }
        let c = cell + 0.5 + (h - 0.5) * 0.5;
        let r = length(g - c);
        light += exp(-r * r * 6.0) * exp(-(ph - slot) * 3.0) * (0.4 + 0.6 * f.y);
    }
    return storm * light;
}

// Light of the cities thrown up onto the cloud base: the orange glow of low cloud over a
// metropolis at night. The ground's light averaged over a few dozen kilometres, its colour
// as baked with the city. `n`: planet-fixed direction.
fn city_glow_on_cloud(n: vec3f, up_sun: f32) -> vec3f {
    // Drowned by the sun: only through the dusk and the night (or as much as the lights left on).
    let night = max(1.0 - smoothstep(-0.14, 0.10, up_sun), u.city2.w);
    if (night <= 0.0) { return vec3f(0.0); }
    let gm = textureSampleLevel(material_tex, lin, n, 4.5);
    if (gm.g <= 0.001) { return vec3f(0.0); }
    return city_tint(min(gm.a + 0.25, 1.6), gm.g) * gm.g * u.city.w * u.sun.w * 0.07 * night;
}

// City worlds have few clouds, combed into streaks by the winds: what the weather's cover `c`
// leaves of them at `n` (planet-fixed).
fn combed(n: vec3f, c: f32) -> f32 {
    if (u.city.w <= 0.0 || c <= 0.004) { return c; }
    let g = cloud_flow_mix(n);
    let m = cloud_from(n, g > 0.5);
    let w = vec3f(snoise(m * 4.1 + u.seed.yzx), snoise(m * 4.1 + u.seed.zxy + vec3f(5.0)), snoise(m * 9.7 + u.seed.yzx)) * 0.09;
    let q = (m + w) * vec3f(11.0, 25.0, 11.0) + u.seed.zxy;
    let s = fbm(q, 6, 2.2, 0.58) * 1.25;
    return c * smoothstep(-0.12, 0.75, s + 0.75 * (c - 0.60)) * 0.9;
}

// ---------------------------------------------------------------- the tops of the clouds, from above
//
// Seen from high up a cloud deck is a landscape: billows of every size, from the great masses
// down to what a pixel can show, lit on one side and shaded on the other. It is worked out once
// per ray where the ray meets the deck, as heights over the sphere; the march shapes its density
// with it, which spares it a noise at every step.

// How far above the clouds the view is (0: among them or below, everything as it was).
var<private> top_on: f32 = 0.0;
// The billows there (0..1), and what the relief leaves of the direct light and of the sky's.
var<private> top_puff: f32 = 0.5;
var<private> top_lit: f32 = 1.0;
var<private> top_sky: f32 = 1.0;
// How far along the ray the cloud stands (0: none): the air is counted up to there (atmosphere).
var<private> cloud_far: f32 = 0.0;
var<private> cloud_left: f32 = 1.0;

// Billows at `m` (where the air came from), about 0..1. Each size is drawn aside by the larger
// ones, and grows or fades by region, so no single size shows as a pattern.
fn billows(m: vec3f, oct: f32) -> f32 {
    let drift = u.seed.zxy + weather_drift(u.wclock.x) * 3.0;
    var q = vec3f(m.x, m.y * 1.35, m.z) * 7.0 + drift;
    var amp = 0.5;
    var sum = 0.0;
    var norm = 0.0;
    var last = 0.0;
    let n = i32(ceil(oct));
    for (var i = 0; i < n; i++) {
        let w = clamp(oct - f32(i), 0.0, 1.0);
        let s = snoise(q + vec3f(last * 0.35));
        // Broad swells first, then rounded heads with creases between them.
        let b = select(mix(s, 2.4 * sqrt(s * s + 0.03) - 0.88, 0.45), s, i < 2);
        sum += w * amp * b * (0.55 + 0.45 * clamp(0.5 + last * 1.4, 0.0, 1.6));
        norm += amp;
        last = s;
        amp *= 0.62;
        q = q * 2.27 + vec3f(3.7, 9.2, 5.1);
    }
    return clamp(sum / norm * 1.05 + 0.46, 0.0, 1.0);
}

// The same over the planet-fixed place `n`, read at each weather keyframe where the air came from
// and blended (g: cloud_flow_mix), so that the relief travels and changes with the clouds.
fn billows_at(n: vec3f, g: f32, oct: f32) -> f32 {
    if (g <= 0.0) { return billows(cloud_from(n, false), oct); }
    if (g >= 1.0) { return billows(cloud_from(n, true), oct); }
    let f = mix(billows(cloud_from(n, false), oct), billows(cloud_from(n, true), oct), g);
    return clamp(0.46 + (f - 0.46) * inverseSqrt(g * g + (1.0 - g) * (1.0 - g)), 0.0, 1.0);
}

// Where the cover is read, drawn aside in curls of two sizes: the fields are combed in straight
// strokes and end in sheer edges, which show from close by.
var<private> top_bend: vec3f = vec3f(0.0);
fn curls(m: vec3f) -> vec3f {
    let q = m * 34.0 + u.seed.yzx;
    let a = vec3f(snoise(q), snoise(q + vec3f(17.3)), snoise(q + vec3f(41.9)));
    let r = m * 105.0 + a * 0.7 + u.seed.zxy;
    return a * 0.0026 + vec3f(snoise(r), snoise(r + vec3f(13.1)), snoise(r + vec3f(29.7))) * 0.0022;
}

// The cover for the whole ray, seen from above: gathered softly around the place, since the fields
// hold sheer plates and combed strokes that no cloud has. The billows give it its edges back.
var<private> top_cover: vec2f = vec2f(0.0);
fn soft_cover(n: vec3f, lod: f32, fp: f32) -> vec2f {
    let r = mix(0.0065, 0.0016, smoothstep(0.0005, 0.0014, fp));
    let e1 = normalize(cross(select(vec3f(0.0, 1.0, 0.0), vec3f(1.0, 0.0, 0.0), abs(n.y) > 0.95), n));
    let e2 = cross(n, e1);
    var sum = vec2f(0.0);
    var all = 0.0;
    for (var i = 0; i < 12; i++) {
        let q = (f32(i) + 0.5) / 12.0;
        let a = f32(i) * 2.399963;
        let w = exp(-1.6 * q);
        sum += w * weather(normalize(n + (e1 * cos(a) + e2 * sin(a)) * r * sqrt(q)), lod);
        all += w;
    }
    // (What is thin would vanish, spread so.)
    let c = sum / all;
    return vec2f(min(c.x * mix(1.0, mix(1.6, 1.0, smoothstep(0.10, 0.60, c.x)), smoothstep(0.0016, 0.0050, r)), 1.0), c.y);
}

// Sets the four values above for a ray meeting the deck at `p` (axis frame). `fp`: a pixel, radians.
fn cloud_tops(p: vec3f, l: vec3f, lod: f32, fp: f32) {
    let up = normalize(p);
    let rot = u.ring_color.w;
    let n = spin(up, -rot);
    top_bend = vec3f(0.0);
    let g = cloud_flow_mix(n);
    // (Not over the even decks of the overcast worlds, which have no edges.)
    let bent = top_on * (1.0 - smoothstep(0.95, 1.0, u.cloud.x));
    if (bent > 0.0) {
        var b = vec3f(0.0);
        if (g < 1.0) { b = curls(cloud_from(n, false)) * (1.0 - g); }
        if (g > 0.0) { b += curls(cloud_from(n, true)) * g; }
        top_bend = b * bent;
    }
    let c0 = soft_cover(normalize(n + top_bend), lod, fp);
    top_cover = c0;
    top_puff = 0.5;
    top_lit = 1.0;
    top_sky = 1.0;
    if (c0.x <= 0.004) { return; }
    let mu = dot(up, l);
    let lp = spin(l, -rot);
    let side = lp - n * mu;
    let tl = side / max(length(side), 1e-3);
    let oct = clamp(octaves_for(7.0, 0.42 / fp, 2.27, 8.0), 1.0, 8.0);
    let f0 = billows_at(n, g, oct);
    top_puff = f0;
    // The billows' own slope towards the star, over a pixel and a half and over a wider step.
    // (Not the finest of them: from close by their slopes would make plaster of a cloud.)
    let s1 = max(fp * 1.6, 0.0016);
    let s2 = max(fp * 7.0, 0.006);
    let o1 = min(oct, octaves_for(7.0, 0.5 / s1, 2.27, 8.0));
    let near_f = select(billows_at(n, g, o1), f0, o1 >= oct - 0.01);
    let f1 = billows_at(normalize(n + tl * s1), g, o1);
    let f2 = billows_at(normalize(n + tl * s2), g, min(oct, octaves_for(7.0, 0.5 / s2, 2.27, 8.0)));
    let over = smoothstep(0.95, 1.0, u.cloud.x);
    let tall = 0.010 * mix(1.0, 0.55, over);
    var slope = clamp((near_f - f1) * tall / s1, -0.9, 0.9) * 0.34 + clamp((f0 - f2) * tall * 1.5 / s2, -1.0, 1.0) * 0.75;
    // The masses themselves: higher cloud towards the star shades what lies behind it, far under
    // a low sun.
    var shut = 0.0;
    let h0 = c0.x * c0.y;
    for (var i = 0; i < 3; i++) {
        let t = 0.006 * exp2(f32(i) * 1.5);
        // (Three reads along the way: a sheer edge in the fields would cast a splinter.)
        let far_ = max(lod, 1.0 + f32(i));
        let c = (weather(normalize(n + top_bend + tl * t * 0.6), far_) + weather(normalize(n + top_bend + tl * t), far_) + weather(normalize(n + top_bend + tl * t * 1.45), far_)) / 3.0;
        let rise = (c.x * c.y - h0) * 0.022 / t * smoothstep(0.0, 0.012, t) * (1.0 - 0.85 * over);
        shut = max(shut, smoothstep(0.0, 0.5, rise - max(mu, 0.0) * 0.55));
        slope += clamp(-rise, -0.5, 0.5) * 0.25;
    }
    // The sun over the slope, against the sun over a flat deck.
    let flat_ = max(mu, 0.0) + 0.10;
    let lit = clamp((flat_ + slope * sqrt(max(1.0 - mu * mu, 0.0)) * 0.95) / flat_, 0.0, 1.0 + 0.3 * flat_);
    top_lit = mix(1.0, mix(0.20, 0.94, lit) * (1.0 - 0.62 * shut), top_on);
    // Creases see less of the sky.
    top_sky = mix(1.0, mix(0.45, 1.15, smoothstep(0.15, 0.75, f0)), top_on);
}

// What the billows make of the cover: solid hearts, broken and frayed margins.
// (Thin bands keep their cover: they fray, they do not go.)
fn carve(c: f32) -> f32 {
    if (top_on <= 0.0 || c <= 0.004) { return c; }
    let over = smoothstep(0.95, 1.0, u.cloud.x);
    let cut = smoothstep(0.00, 0.56, c * 1.60 + (top_puff - 0.56) * 1.35);
    let k = top_on * (1.0 - 0.8 * over);
    // (Thin veils stay, combed as the wind left them.)
    return mix(c, clamp(c * mix(0.70, 1.28, top_puff), 0.0, 1.0) * mix(mix(0.85, 0.40, smoothstep(0.12, 0.60, c)), 1.0, cut), k);
}

// How pink the sky is (0..1): less green sent round than red and blue.
fn pink_sky() -> f32 {
    let a = u.atm.xyz;
    return smoothstep(0.04, 0.30, (min(a.x, a.z) - a.y) / max(max(a.x, a.z), 1e-6));
}

// What is left of the star's light, from its height over the horizon, once through the air: warm,
// then red, at the edge of the night. (Odd skies redden too, rather than turning green.)
fn low_sun(mu: f32, high: f32) -> vec3f {
    if (u.atm2.y < 0.5) { return vec3f(1.0); }
    let c = u.atm.xyz * u.atm.w * 0.15;
    let g = dot(c, vec3f(0.3, 0.4, 0.3));
    let blue = smoothstep(0.1, 0.6, (c.z - c.x) / max(c.z, 1e-6));
    let tau = mix(vec3f(0.45, 1.0, 1.75) * g, c, blue * 0.6) + u.atm2.x * u.atm.w * 0.06 * vec3f(0.5, 0.8, 1.15);
    let m = 1.0 / (max(mu, 0.0) + 0.055) - 0.95;
    // (Less of it under a pink sky: it would add to a colour already strong.)
    return exp(-min(tau, vec3f(1.2)) * max(m, 0.0) * high * mix(1.0, 0.28, pink_sky()) * smoothstep(0.42, 0.04, mu));
}

fn march_clouds(ro: vec3f, rd: vec3f, l: vec3f, jitter: f32, t_ground: f32, hits_ground: bool) -> vec4f {
    let sh = cloud_shell();
    let H = sh.y - sh.x;
    let ts = ray_sphere(ro, rd, sh.y);
    if (ts.y <= 0.0) { return vec4f(0.0, 0.0, 0.0, 1.0); }
    var t_in = max(ts.x, 0.0);
    // Under the clouds: from their base up.
    if (length(ro) < sh.x) { t_in = ray_sphere(ro, rd, sh.x).y; }
    var t_out = ts.y;
    // Seen from above, the layer ends where the ray reaches the cloud base.
    let tb = ray_sphere(ro, rd, sh.x);
    if (hits_ground) {
        t_out = min(t_out, t_ground);
        if (tb.x > 0.0) { t_out = min(t_out, tb.x); }
    }
    if (t_out <= t_in) { return vec4f(0.0, 0.0, 0.0, 1.0); }

    // Cover from the baked weather field, read at every step (it used to be evaluated at
    // three points along the ray and interpolated, the field being too costly to compute).
    let rot = u.ring_color.w;
    let lod = weather_lod(max(t_in, 1e-3) * u.screen.z);
    let ctint = u.cloud_color.rgb * overcast_tint(spin(normalize(ro + rd * t_in), -rot));
    // From far enough above, the tops are a relief of their own (not on the streaks of the cities);
    // along the limb the ray runs through many clouds, and the noise is read at each step again.
    let p_in = ro + rd * t_in;
    let down = abs(dot(rd, normalize(p_in)));
    top_on = 0.0;
    top_bend = vec3f(0.0);
    if (u.city.w <= 0.0) {
        top_on = smoothstep(0.004, 0.035, length(ro) - sh.y) * smoothstep(0.14, 0.38, down);
    }
    if (top_on > 0.0) {
        cloud_tops(p_in + rd * min(H * 0.5 / max(down, 0.1), (t_out - t_in) * 0.5), l, lod, max(t_in, 1e-3) * u.screen.z / max(down, 0.25));
    }
    // (Straight down the way through is short.)
    let steps = march_steps(i32(mix(40.0, 24.0, top_on * smoothstep(0.25, 0.6, down))));
    let dt = (t_out - t_in) / f32(steps);
    let sigma = 10.0 / H * u.haze.w;
    let above_ = smoothstep(0.004, 0.035, length(ro) - sh.y) * select(1.0, 0.0, u.city.w > 0.0);
    var far_sum = 0.0;
    let e = u.sun.w * u.sun_color.rgb * ecl_view;
    let mu = dot(rd, l);
    let phase = 0.7 * hg(mu, 0.6) + 0.3 * hg(mu, -0.2);
    // Sky light from above, tinted by the atmosphere.
    let sky = normalize(u.atm.xyz + vec3f(1e-3)) * 0.06;

    var trans = 1.0;
    var acc = vec3f(0.0);
    var t = t_in + dt * jitter;
    cloud_lag_ray(spin(normalize(ro + rd * (t_in + t_out) * 0.5), -rot));
    for (var i = 0; i < steps; i++) {
        let p = ro + rd * t;
        var wk = top_cover;
        if (top_on < 1.0) { wk = mix(weather(spin(normalize(p), -rot), lod), top_cover, top_on); }
        let c = carve(combed(spin(normalize(p), -rot), wk.x) * u.cloud.y);
        let tp = wk.y;
        let d = cumulus(p, c, tp, true);
        if (d > 0.003) {
            // Optical thickness close to proportional to the cover (with the density and the
            // cloud-top height it multiplies, a steeper law turns every margin into a cliff).
            let thick = 0.3 + 0.7 * c;
            let sig = d * sigma * thick;
            var od = 0.0;
            let lstep = H * 0.3;
            for (var j = 1; j <= 3; j++) {
                od += cumulus(p + l * lstep * f32(j), c, tp, false) * lstep * thick;
            }
            let ndl = dot(normalize(p), l);
            let day = smoothstep(-0.08, 0.1, ndl);
            let tl = exp(-od * sigma);
            let tms = exp(-od * sigma * 0.2) * 0.3;
            let powder = 1.0 - exp(-sig * dt * 4.0);
            let hh = (length(p) - sh.x) / H;
            let warm = mix(vec3f(1.0), low_sun(ndl, 0.55), above_);
            var light = e * ctint * warm * (day * (tl * phase * 4.0 * PI * mix(0.55, 1.0, powder) * top_lit + tms * mix(0.45, 1.0, top_lit)) / PI)
                + e * ctint * sky * mix(0.5, 1.0, hh) * day * top_sky;
            if (u.shine_color.w > 0.5) {
                light += ctint * planetshine(tilt_fwd(normalize(p))) * mix(0.35, 0.8, hh) / PI;
            }
            if (u.city.w > 0.0) {
                light += city_glow_on_cloud(spin(normalize(p), -rot), ndl) * ctint
                    * exp(-cumulus(p - normalize(p) * H * 0.3, c, tp, false) * H * 0.3 * thick * sigma * 0.8)
                    * mix(1.0, 0.35, hh);
            }
            let a = 1.0 - exp(-sig * dt);
            acc += trans * a * light;
            far_sum += trans * a * t;
            trans *= 1.0 - a;
            if (trans < 0.01) { break; }
        }
        t += dt;
    }
    ray_lag_set = false;
    if (above_ > 0.0 && trans < 0.999) {
        cloud_far = far_sum / (1.0 - trans);
        cloud_left = mix(1.0, trans, above_);
    }
    return vec4f(acc, trans);
}

// ---------------------------------------------------------------- the decks of a giant, as a relief
//
// The generator wrote how high the clouds stand; their colour tells the rest, bright zones above
// dark belts. Read once per ray as a landscape: slopes, the shade one band throws on the next,
// and threads finer than the fields hold, drawn out along the flow.

var<private> deck_lit: f32 = 1.0;
var<private> deck_sky: f32 = 1.0;
var<private> deck_alb: vec3f = vec3f(0.0);

fn deck_height(n: vec3f, lod: f32) -> f32 {
    return textureSampleLevel(material_tex, lin, n, lod).b * 0.62 + sqrt(luma3(textureSampleLevel(albedo_tex, lin, n, lod).rgb)) * 0.75;
}

fn deck_relief(p: vec3f, l: vec3f, fp: f32) {
    let up = normalize(p);
    let rot = u.ring_color.w;
    let n = spin(up, -rot);
    let lp = spin(l, -rot);
    let mu = dot(n, lp);
    let texel = 1.5708 / f32(textureDimensions(albedo_tex).x);
    let lod0 = max(log2(fp / texel), 0.0);
    let side = lp - n * mu;
    let tl = side / max(length(side), 1e-3);

    // Slopes towards the star at three sizes, and what stands in its way.
    let s0 = max(fp, texel) * 1.5;
    var slope = 0.0;
    var shut = 0.0;
    var hollow = 0.0;
    var s = s0;
    let h = deck_height(n, lod0);
    for (var i = 0; i < 5; i++) {
        let lod = max(log2(s / texel) - 0.5, lod0);
        let hs = deck_height(normalize(n + tl * s), lod);
        // (Clouds are soft: from close by the threads of the fields are no ridges.)
        let big = smoothstep(0.0010, 0.0070, s);
        let rise = (hs - deck_height(n, lod)) * 0.030 / s * big;
        slope += clamp(-rise, -0.6, 0.6) * min(0.07 + 0.09 * f32(i), 0.30);
        shut = max(shut, smoothstep(0.0, 0.55, rise - max(mu, 0.0) * 0.6));
        hollow += clamp((deck_height(n, lod + 1.5) - h) * 0.030 / s * big, -0.25, 1.0);
        s *= 3.0;
    }
    // Billows over them, on the bright zones above all.
    let oct = clamp(octaves_for(7.0, 0.42 / fp, 2.27, 7.0), 1.0, 7.0);
    let sb = max(fp * 3.0, 0.0012);
    let m = spin(n, -WEATHER_WIND * u.wclock.x);
    let puff = billows(m, oct);
    let ahead = billows(normalize(m + spin(tl, -WEATHER_WIND * u.wclock.x) * sb), min(oct, octaves_for(7.0, 0.5 / sb, 2.27, 7.0)));
    slope += clamp((puff - ahead) * 0.006 / sb, -0.8, 0.8) * mix(0.25, 0.75, smoothstep(0.35, 0.9, h));
    let flat_ = max(mu, 0.0) + 0.24;
    let lit = clamp((flat_ + slope * 0.95 * sqrt(max(1.0 - mu * mu, 0.0))) / flat_, 0.0, 1.7);
    deck_lit = mix(0.12, 1.0, lit) * (1.0 - 0.60 * shut);
    deck_sky = clamp(1.0 - 0.38 * hollow, 0.45, 1.12);

    // The flow follows the lines of even colour, or the parallel where there are none.
    let c0 = textureSampleLevel(albedo_tex, lin, n, lod0).rgb;
    let c2 = textureSampleLevel(albedo_tex, lin, n, lod0 + 2.0).rgb;
    let c5 = textureSampleLevel(albedo_tex, lin, n, max(lod0, 1.0) + 4.0).rgb;
    let east = normalize(cross(vec3f(0.0, 1.0, 0.0), n) + vec3f(1e-5, 0.0, 0.0));
    let north = cross(n, east);
    let e = texel * exp2(max(lod0, 1.0)) * 2.0;
    let gl = max(lod0, 1.0) + 1.6;
    let ge = luma3(textureSampleLevel(albedo_tex, lin, normalize(n + east * e), gl).rgb - textureSampleLevel(albedo_tex, lin, normalize(n - east * e), gl).rgb);
    let gn = luma3(textureSampleLevel(albedo_tex, lin, normalize(n + north * e), gl).rgb - textureSampleLevel(albedo_tex, lin, normalize(n - north * e), gl).rgb);
    var along = vec2f(gn, -ge);
    if (along.x < 0.0) { along = -along; }
    along += vec2f(0.012, 0.0);
    let dir = east * along.x / length(along) + north * along.y / length(along);
    // Threads: a noise smeared along the flow, in two sizes that take over from one another as one
    // comes closer (so they stay where they are).
    let x = clamp(log2(0.20 / fp), 4.0, 11.0);
    var threads = 0.0;
    for (var o = 0; o < 2; o++) {
        let f = exp2(floor(x) + f32(o));
        var t = 0.0;
        for (var j = -2; j <= 2; j++) {
            t += snoise((n + dir * (f32(j) * 0.75 / f)) * f + u.seed.xyz) * (1.0 - 0.28 * abs(f32(j)));
        }
        threads += t / 3.32 * select(1.0 - fract(x), fract(x), o == 1);
    }
    // Sharper than the fields, colour evened over a few pixels: no confetti of odd hues.
    let l0 = luma3(c0);
    let l2 = max(luma3(c2), 1e-3);
    let sharp = clamp(1.0 + 0.40 * (l0 - l2) / l2, 0.8, 1.2);
    let hue = mix(c0 / max(l0, 1e-3), c5 / max(luma3(c5), 1e-3), 0.55);
    deck_alb = max(hue, vec3f(0.0)) * l0 * sharp * (1.0 + 0.15 * threads) * mix(0.90, 1.08, puff);
}

// Returns rgb in-scattered light and, in w, the transmittance through the volume.
fn march_giant(ro: vec3f, rd: vec3f, l: vec3f, jitter: f32) -> vec4f {
    let H = u.deck2.w;
    let ts = ray_sphere(ro, rd, 1.0 + H);
    if (ts.y <= 0.0) { return vec4f(0.0, 0.0, 0.0, 1.0); }
    let t_in = max(ts.x, 0.0);
    var t_out = ts.y;
    let tb = ray_sphere(ro, rd, 1.0);
    if (tb.x > 0.0) { t_out = min(t_out, tb.x); }
    if (t_out <= t_in) { return vec4f(0.0, 0.0, 0.0, 1.0); }

    let p_in = ro + rd * t_in;
    let down = abs(dot(rd, normalize(p_in)));
    deck_relief(p_in + rd * min(H * 0.5 / max(down, 0.1), (t_out - t_in) * 0.5), l, max(t_in, 1e-3) * u.screen.z / max(down, 0.25));
    var far_sum = 0.0;
    let steps = march_steps(i32(mix(48.0, 34.0, smoothstep(0.3, 0.7, down))));
    let dt = (t_out - t_in) / f32(steps);
    // Extinction per unit length at density 1: about 8 optical depths across the shell.
    let sigma = 8.0 / H * u.haze.w;
    let e = u.sun.w * u.sun_color.rgb * ecl_view;
    let mu = dot(rd, l);
    let phase = 0.65 * hg(mu, 0.55) + 0.35 * hg(mu, -0.25);
    let ambient = 0.03;

    var trans = 1.0;
    var acc = vec3f(0.0);
    var t = t_in + dt * jitter;
    for (var i = 0; i < steps; i++) {
        let p = ro + rd * t;
        let s = vol_sample(p, true);
        if (s.dens > 0.002) {
            let sig = s.dens * sigma;
            // Light towards the star: optical depth through the shell above this point.
            var od = 0.0;
            let lstep = H * 0.3;
            for (var j = 1; j <= 4; j++) {
                let pj = p + l * lstep * f32(j);
                od += vol_sample(pj, false).dens * lstep;
            }
            // Upwelling heat: light from below, dimmed by the cloud underneath this point,
            // colouring the cloud bases and leaving the tops dark against it.
            var glow_light = vec3f(0.0);
            if (s.glow > 0.0) {
                var od_down = 0.0;
                let dn = -normalize(p);
                for (var j = 1; j <= 2; j++) {
                    od_down += vol_sample(p + dn * H * 0.25 * f32(j), false).dens * H * 0.25;
                }
                let hh = (length(p) - 1.0) / H;
                glow_light = blackbody(u.thermal.x * mix(1.0, 0.85, hh)) * u.thermal.y * s.glow
                    * exp(-od_down * sigma * 0.9) * mix(vec3f(1.0), s.alb / max(max(s.alb.r, s.alb.g), max(s.alb.b, 1e-3)), 0.6) * 0.25;
            }
            let ndl = dot(normalize(p), l);
            // The planet's own shadow beyond the terminator.
            let day = smoothstep(-0.1, 0.12, ndl);
            let tl = exp(-od * sigma);
            // Multiple scattering lets light leak deeper than single scattering does.
            let tms = exp(-od * sigma * 0.2) * 0.35;
            // Powder: the sunlit edges of dense clouds are darker than their cores.
            let powder = 1.0 - exp(-sig * dt * 4.0);
            let light = e * s.alb * low_sun(ndl, 0.45) * day * (tl * phase * 4.0 * PI * mix(0.6, 1.0, powder) * deck_lit + tms * mix(0.4, 1.0, deck_lit) * deck_sky) / PI
                + e * s.alb * ambient * smoothstep(-0.35, 0.25, ndl) * deck_sky / PI
                + s.alb * planetshine(tilt_fwd(normalize(p))) * 0.7 / PI
                + glow_light;
            let a = 1.0 - exp(-sig * dt);
            acc += trans * a * light;
            far_sum += trans * a * t;
            trans *= 1.0 - a;
            if (trans < 0.01) { break; }
        }
        t += dt;
    }
    if (trans < 0.999) {
        cloud_far = far_sum / (1.0 - trans);
        cloud_left = trans;
    }
    return vec4f(acc, trans);
}

@vertex
fn vs_fullscreen(@builtin(vertex_index) i: u32) -> ScreenOut {
    let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u));
    var out: ScreenOut;
    out.pos = vec4f(p * 2.0 - 1.0, 0.0, 1.0);
    var light: array<vec3f, 3>;
    var at: array<vec3f, 3>;
    var src: array<vec4f, 3>;
    for (var k = 0; k < 3; k++) {
        let s = sky_star(k);
        if (s.dir.w <= 0.0) { continue; }
        // The light comes from the part of the disc still in view when the planet hides the
        // rest of it: a sliver at the limb.
        let side = u.cam.xyz - s.dir.xyz * dot(u.cam.xyz, s.dir.xyz);
        // (A vast disc keeps its glare all around it.)
        let part = mix(1.0, s.view.w, star_small(s));
        let lift = s.dir.w * (1.0 - part);
        let dir = normalize(s.dir.xyz + side / max(length(side), 1e-6) * lift);
        src[k] = vec4f(dir, s.dir.w * part);
        light[k] = s.color.rgb * s.color.w * s.view.x * star_transmittance(dir);
        // (Through the camera's own matrix: it may look away from the planet's centre.)
        let c = u.view_proj * vec4f(dir, 0.0);
        if (c.w > 0.05) {
            at[k] = vec3f(c.xy / c.w * u.screen.xy * u.screen.z * 0.5, 1.0);
        }
    }
    out.light0 = light[0];
    out.light1 = light[1];
    out.light2 = light[2];
    out.at0 = at[0];
    out.at1 = at[1];
    out.at2 = at[2];
    out.src0 = src[0];
    out.src1 = src[1];
    out.src2 = src[2];
    return out;
}

struct ScreenOut {
    @builtin(position) pos: vec4f,
    // Light of each star reaching the lens (same for every pixel: worked out once per vertex).
    @location(0) @interpolate(flat) light0: vec3f,
    @location(1) @interpolate(flat) light1: vec3f,
    @location(2) @interpolate(flat) light2: vec3f,
    // Where it falls in the picture (tangents of the view angles), in front or not.
    @location(3) @interpolate(flat) at0: vec3f,
    @location(4) @interpolate(flat) at1: vec3f,
    @location(5) @interpolate(flat) at2: vec3f,
    // The part of the disc in view, where the glare comes from: direction, angular radius.
    @location(6) @interpolate(flat) src0: vec4f,
    @location(7) @interpolate(flat) src1: vec4f,
    @location(8) @interpolate(flat) src2: vec4f,
}

// A star of the sky, as the uniforms hold it: the main one, then its companions.
struct SkyStar { dir: vec4f, color: vec4f, view: vec4f }

fn sky_star(k: i32) -> SkyStar {
    if (k == 0) { return SkyStar(u.star_dir, u.star_color, u.star_view); }
    return SkyStar(u.more_dir[k - 1], u.more_color[k - 1], u.more_view[k - 1]);
}

// ---------------------------------------------------------------- the star in the sky

// What the planet's air lets through of the star's light on its way to the camera: it
// reddens and fades as it sets behind the limb.
fn star_transmittance(dir: vec3f) -> vec3f {
    if (u.atm2.y < 0.5) { return vec3f(1.0); }
    let b = 1.0 - u.atm2.w;
    var ro = tilt_inv(u.cam.xyz);
    var rd = tilt_inv(dir);
    ro.y /= b;
    rd.y /= b;
    rd = normalize(rd);
    let t = ray_sphere(ro, rd, u.planet.x + u.atm.w);
    if (t.y <= 0.0) { return vec3f(1.0); }
    let t0 = max(t.x, 0.0);
    let ds = (t.y - t0) / 48.0;
    var od = vec2f(0.0);
    for (var i = 0; i < 48; i++) {
        let h = max(length(ro + rd * (t0 + (f32(i) + 0.5) * ds)) - u.planet.x, 0.0);
        od += exp(-h / (u.atm.w * vec2f(0.15, 0.06))) * ds;
    }
    return exp(-(u.atm.xyz * od.x + u.atm2.x * 1.1 * od.y));
}

// Angle between a ray and the star (atan2: precise for tiny angles).
fn star_angle(rd: vec3f, dir: vec3f) -> f32 {
    return atan2(length(cross(rd, dir)), dot(rd, dir));
}

// A star that fills much of the sky stops the lens down: 1 for a small disc, towards 0 for a
// vast one, whose surface then shows instead of a burnt-out patch.
fn star_small(s: SkyStar) -> f32 {
    let q = s.dir.w / 0.025;
    return 1.0 / (1.0 + q * q);
}

// The photosphere: surface brightness as T^4 whatever the distance (only the size of the
// disc changes), darker and redder at the limb, granulated when seen from close by. A disc
// smaller than a pixel spreads its light over it.
fn star_disc(s: SkyStar, rd: vec3f, behind: vec3f) -> vec3f {
    let px = u.screen.z;
    let rs = s.dir.w;
    let r = max(rs, px * 0.7);
    let th = star_angle(rd, s.dir.xyz);
    let cover = clamp((r - th) / px + 0.5, 0.0, 1.0);
    if (cover <= 0.0) { return behind; }
    let mu = sqrt(max(1.0 - (th * th) / (r * r), 0.0));
    let t = s.view.y / 5772.0;
    let limb = pow(vec3f(0.3 + 0.7 * mu), vec3f(0.75, 1.0, 1.35));
    var grain = 1.0;
    let fine = smoothstep(20.0, 80.0, rs / px);
    if (fine > 0.0) {
        let q = (rd - s.dir.xyz) / rs;
        grain += fine * (0.22 * snoise(q * 14.0) + 0.14 * snoise(q * 37.0 + 5.0));
    }
    let full = 45.0 * clamp(t * t * t * t, 0.04, 6.0);
    let light = s.color.rgb * mix(min(full, 3.0), full, star_small(s)) * limb * grain;
    return mix(behind, light, cover * min(rs * rs / (r * r), 1.0));
}

// Light scattered in the eye and the lens around the star: a tight blaze, then a long faint
// veil. It is laid over everything, the planet's dark limb included.
fn star_glare(s: SkyStar, rd: vec3f, src: vec4f, light: vec3f, over_planet: bool) -> vec3f {
    let out_by = star_angle(rd, src.xyz) - src.w;
    let x = max(out_by, 0.0);
    let k = star_small(s);
    var f = 5.0 * k * sqrt(k) * exp(-x / 0.0045) + 0.75 * mix(0.4, 1.0, k) * exp(-x / 0.018) + 0.13 * exp(-x / 0.06) + 0.022 / (1.0 + x * x / 0.012) * smoothstep(1.4, 0.4, x);
    // Over a vast disc the veil thins, so that its surface shows through.
    if (!over_planet) { f *= mix(mix(0.12, 1.0, k), 1.0, smoothstep(-0.25 * src.w - 1e-6, 0.0, out_by)); }
    return light * f;
}

// A reflection between two lenses: an out-of-focus image of the six-bladed diaphragm.
fn ghost(p: vec2f, c: vec2f, r: f32, rim: f32) -> f32 {
    let q = abs(p - c);
    let d = max(max(q.x * 0.866 + q.y * 0.5, q.y), length(q) * 0.96) / r;
    return smoothstep(1.0, 0.88, d) * mix(1.0, 0.25 + 0.75 * d * d * d, rim);
}

// Lens effects: diffraction spikes of the diaphragm's blades, fine uneven rays, and the
// ghosts strung along the line from the star through the middle of the picture.
fn star_flares(p: vec2f, s: vec2f, rs: f32, light: vec3f, small: f32) -> vec3f {
    let d = p - s;
    let r = length(d);
    let g = max(light.r, max(light.g, light.b));
    if (g < 1e-4) { return vec3f(0.0); }
    let x = max(r - rs, 0.0);
    // Brighter stars throw longer spikes; red light is diffracted further than blue.
    let reach = 0.038 * sqrt(clamp(g, 0.05, 6.0)) * vec3f(1.15, 1.0, 0.86);
    var col = vec3f(0.0);
    let w = max(u.screen.z * 0.9, 0.0007) + rs * 0.12;
    for (var k = 0; k < 3; k++) {
        let a = 0.26 + f32(k) * PI / 3.0;
        let ax = vec2f(cos(a), sin(a));
        let across = abs(d.x * ax.y - d.y * ax.x);
        col += light * 1.0 * exp(-across / (w * (1.0 + 0.4 * exp(-x / 0.02)))) * exp(-vec3f(x) / reach);
    }
    col *= mix(smoothstep(-0.3 * rs, 0.02, r - rs), 1.0, small);
    let around = d / max(r, 1e-6);
    let ray = pow(clamp(0.5 + 0.5 * snoise(vec3f(around * 9.0, 3.7)), 0.0, 1.0), 3.0)
        + 0.6 * pow(clamp(0.5 + 0.5 * snoise(vec3f(around * 23.0, 8.1)), 0.0, 1.0), 4.0);
    col += light * 0.35 * ray * exp(-x / 0.03) * smoothstep(0.0, 0.01, x);

    // The ghosts go out as the star leaves the picture.
    let half_v = u.screen.z * u.screen.y * 0.5;
    let half_h = half_v * u.screen.x / u.screen.y;
    let out_by = max(abs(s.x) - half_h, abs(s.y) - half_v) / half_v;
    let seen = 1.0 - smoothstep(-0.05, 0.3, out_by);
    if (seen > 0.0) {
        let l = light * seen;
        // (Not the brightest ones over the star itself, when it stands in the middle.)
        let apart = smoothstep(0.02, 0.12, length(s));
        var gh = vec3f(0.0);
        gh += vec3f(0.35, 0.75, 1.0) * ghost(p, s * 0.52, 0.013, 0.2) * 0.060;
        gh += vec3f(1.0, 0.62, 0.3) * ghost(p, s * 0.27, 0.026, 0.7) * 0.036;
        gh += vec3f(0.45, 1.0, 0.6) * ghost(p, -s * 0.22, 0.009, 0.0) * 0.065;
        gh += vec3f(0.55, 0.6, 1.0) * ghost(p, -s * 0.48, 0.042, 0.8) * 0.030;
        gh += vec3f(1.0, 0.5, 0.42) * ghost(p, -s * 0.70, 0.018, 0.3) * 0.045;
        // The largest one is split into its colours, as at the edge of a lens.
        gh += vec3f(ghost(p, -s * 1.08, 0.088, 0.95), ghost(p, -s * 1.05, 0.084, 0.95), ghost(p, -s * 1.02, 0.080, 0.95)) * 0.024;
        col += l * gh * apart;
    }
    return col;
}

fn hash3(p: vec3f) -> vec3f {
    var q = fract(p * vec3f(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

fn stars(rd: vec3f) -> vec3f {
    let scale = 220.0;
    let p = rd * scale;
    let cell = floor(p);
    let h = hash3(cell);
    if (h.x < 0.92) { return vec3f(0.0); }
    let centre = cell + 0.25 + 0.5 * hash3(cell + 17.0);
    let dist = length(p - centre);
    let size = 0.06 + 0.05 * h.y;
    let b = smoothstep(size, 0.0, dist) * pow((h.x - 0.92) / 0.08, 6.0) * 3.0;
    let tint = mix(vec3f(0.75, 0.85, 1.0), vec3f(1.0, 0.85, 0.7), h.z);
    return tint * b;
}

struct Scatter {
    inscatter: vec3f,
    transmittance: vec3f,
}

// `e`: the light that comes from `l`.
fn atmosphere(ro: vec3f, rd: vec3f, t_limit: f32, l: vec3f, e: vec3f) -> Scatter {
    var out: Scatter;
    out.inscatter = vec3f(0.0);
    out.transmittance = vec3f(1.0);
    if (u.atm2.y < 0.5) { return out; }

    let thickness = u.atm.w;
    let top = u.planet.x + thickness;
    let t = ray_sphere(ro, rd, top);
    if (t.y < 0.0) { return out; }
    let t0 = max(t.x, 0.0);
    var t1 = min(t.y, t_limit);
    if (t1 <= t0) { return out; }
    // The air behind a cloud does not show: without this, clouds past the limb had twice the air
    // of those before it, and a line ran between them.
    if (cloud_left < 1.0 && cloud_far > t0) { t1 = mix(min(cloud_far, t1), t1, cloud_left); }
    // From high up: light scattered many times over, and the thin upper air, which deepen the limb.
    // Along grazing rays only, so that the ground keeps its contrast.
    let near_c = ro + rd * max(-dot(ro, rd), 0.0);
    let past = length(near_c) - u.planet.x;
    let graze = sqrt(clamp(1.0 - min(length(near_c) / u.planet.x, 1.0) * min(length(near_c) / u.planet.x, 1.0), 0.0, 1.0));
    let far_up = smoothstep(0.02, 0.12, length(ro) - u.planet.x);
    let rim = far_up * smoothstep(0.50, 0.0, graze);

    // Thin scale heights, closer to a real atmosphere (Earth: H/R ~ 0.0013): looking down
    // crosses little air, so the ground keeps its contrast, while the long grazing path at
    // the limb still builds a bright rim. lib.rs scales beta so the limb stays as bright.
    let hr = thickness * 0.15;
    let hm = thickness * 0.06;
    let beta_r = u.atm.xyz;
    let beta_m = u.atm2.x;

    let steps = march_steps(i32(mix(40.0, 24.0, far_up * smoothstep(0.3, 0.6, graze))));
    let light_steps = i32(mix(8.0, 6.0, far_up));
    let ds = (t1 - t0) / f32(steps);
    var od_r = 0.0;
    var od_m = 0.0;
    var sum_r = vec3f(0.0);
    var sum_m = vec3f(0.0);
    var sum_x = vec3f(0.0);
    // What the way takes from the light seen through it: evener than the sky's own colour, or the
    // clouds at the limb of a pink sky would turn green.
    let g_ext = dot(beta_r, vec3f(0.3, 0.4, 0.3));
    let blue = smoothstep(0.1, 0.6, (beta_r.z - beta_r.x) / max(beta_r.z, 1e-6));
    // (The light of the air itself is dimmed as before under pink skies: they stay discreet.)
    let pink = pink_sky();
    let own_r = mix(beta_r, vec3f(g_ext), 0.30 * pink * far_up);
    let more = rim * mix(1.0, 0.40, pink);
    let ext_r = mix(beta_r, mix(vec3f(g_ext), beta_r, mix(0.3, 0.8, blue)), far_up);

    for (var i = 0; i < steps; i++) {
        let p = ro + rd * (t0 + (f32(i) + 0.5) * ds);
        let h = max(length(p) - u.planet.x, 0.0);
        let high_air = 0.11 * more * exp(-h / (thickness * 0.32)) * smoothstep(1.0, 0.45, h / thickness);
        let dr = (exp(-h / hr) + high_air) * ds;
        let dm = exp(-h / hm) * ds;
        od_r += dr;
        od_m += dm;

        if (rim > 0.0) {
            // Light come round by other ways: it reaches past the edge of the night.
            let mus = dot(p, l) / (u.planet.x + h);
            sum_x += exp(-(ext_r * od_r + beta_m * 1.1 * od_m) * 0.8) * (dr * own_r + dm * beta_m * 0.20) * smoothstep(-0.13, 0.45, mus) * low_sun(mus + 0.06, 0.35);
        }

        // Points in the planet's shadow receive no sunlight.
        let sp = ray_sphere(p, l, u.planet.x);
        if (sp.x > 0.0) { continue; }
        let exit = ray_sphere(p, l, top).y;
        let ls = exit / f32(light_steps);
        var lod_r = 0.0;
        var lod_m = 0.0;
        for (var j = 0; j < light_steps; j++) {
            let q = p + l * (f32(j) + 0.5) * ls;
            let hq = max(length(q) - u.planet.x, 0.0);
            lod_r += exp(-hq / hr) * ls;
            lod_m += exp(-hq / hm) * ls;
        }
        let tau = mix(ext_r, beta_r, 0.45 * pink) * (od_r + lod_r) + beta_m * 1.1 * (od_m + lod_m);
        let att = exp(-tau);
        sum_r += att * dr;
        sum_m += att * dm;
    }

    let mu = dot(rd, l);
    let g = u.atm2.z;
    let phase_r = 3.0 / (16.0 * PI) * (1.0 + mu * mu);
    let phase_m = 3.0 / (8.0 * PI) * ((1.0 - g * g) * (1.0 + mu * mu))
        / ((2.0 + g * g) * pow(1.0 + g * g - 2.0 * g * mu, 1.5));

    out.inscatter = (sum_r * own_r * phase_r + sum_m * beta_m * phase_m + sum_x * more * 0.034) * e;
    out.transmittance = exp(-(ext_r * od_r + beta_m * 1.1 * od_m));
    return out;
}

fn aces(x: vec3f) -> vec3f {
    let a = 2.51;
    let b = 0.03;
    let c = 2.43;
    let d = 0.59;
    let e = 0.14;
    return clamp((x * (a * x + b)) / (x * (c * x + d) + e), vec3f(0.0), vec3f(1.0));
}

// The starlight left by eclipses where this pixel's ray meets the planet (or passes
// closest to it, at the limb): clouds, haze and air are lit by it. 1 with no eclipse.
var<private> ecl_view: f32 = 1.0;

// The finer picture of the worlds seen up close (occl_n.w), out of what the ground pass left:
// colour, and the distance in alpha (0: sky).
fn hdr_at(p: vec2i) -> vec4f { return textureLoad(hdr_tex, clamp(p, vec2i(0), vec2i(textureDimensions(hdr_tex)) - 1), 0); }
fn squeeze(c: vec3f) -> vec3f { return c / (1.0 + luma3(c) * u.sun_color.w); }

// Edges drawn over again along their own direction: leaves and ridges do not crawl.
fn smooth_edges(px: vec2i, mid: vec4f) -> vec4f {
    let n = hdr_at(px + vec2i(0, -1));
    let s = hdr_at(px + vec2i(0, 1));
    let e = hdr_at(px + vec2i(1, 0));
    let w = hdr_at(px + vec2i(-1, 0));
    let l = vec4f(luma3(squeeze(n.rgb)), luma3(squeeze(s.rgb)), luma3(squeeze(e.rgb)), luma3(squeeze(w.rgb)));
    let m = luma3(squeeze(mid.rgb));
    let hi = max(m, max(max(l.x, l.y), max(l.z, l.w)));
    let lo = min(m, min(min(l.x, l.y), min(l.z, l.w)));
    if (mid.a <= 0.0 || min(min(n.a, s.a), min(e.a, w.a)) <= 0.0) { return mid; }
    let k = smoothstep(0.10, 0.40, (hi - lo) / max(hi, 1e-4));
    if (k <= 0.0) { return mid; }
    // Across the strongest change: mostly along the edge, a little across.
    let g = vec2f(abs(l.z - l.w), abs(l.x - l.y));
    let t = g / max(g.x + g.y, 1e-4);
    let along = (n.rgb + s.rgb) * 0.5 * t.x + (e.rgb + w.rgb) * 0.5 * t.y;
    let all = (n.rgb + s.rgb + e.rgb + w.rgb) * 0.25;
    return vec4f(mix(mid.rgb, mix(along, all, 0.35), 0.52 * k), mid.a);
}

// How much of the sky the hollows around a point hide: distances compared round it.
fn hollows(px: vec2i, d0: f32) -> f32 {
    if (d0 <= 0.0) { return 1.0; }
    // A seam of the mesh, a pixel wide, is no crevice.
    let across = max(hdr_at(px + vec2i(2, 0)).a, hdr_at(px - vec2i(2, 0)).a);
    let along = max(hdr_at(px + vec2i(0, 2)).a, hdr_at(px - vec2i(0, 2)).a);
    var d = d0;
    if (across > 0.0) { d = min(d, across); }
    if (along > 0.0) { d = min(d, along); }
    // (The same places round every pixel: turned at random they drew a weave over the ground.)
    // Two reaches: half a metre to a few, and tens of metres.
    var shut = 0.0;
    for (var i = 0; i < 16; i++) {
        let a = f32(i) * 2.399963;
        let far = select(1.6, 14.0, (i & 1) == 0) * (0.25 + 0.75 * f32(i) / 15.0);
        let r = min(far * 0.001 / (d * u.screen.z), 90.0);
        // (Closer than that it is the mesh one would see, not the ground.)
        if (r < 4.0) { continue; }
        let o = vec2f(cos(a), sin(a)) * r;
        // (Past the edge of the picture there is nothing to compare.)
        let e = vec2i(round(abs(o)));
        if (any(px < e) || any(px + e >= vec2i(textureDimensions(hdr_tex)))) { continue; }
        let p = hdr_at(px + vec2i(round(o))).a;
        let q = hdr_at(px - vec2i(round(o))).a;
        if (p <= 0.0 || q <= 0.0) { continue; }
        // (Both sides together: a slope seen aslant hides nothing.)
        let size = r * u.screen.z * d;
        // (Half floats: what their last digits could make up, and ditches far off, do not count.)
        let near_ = (2.0 * d - p - q - 0.0110 * d) / size;
        shut += clamp(near_ - 0.08, 0.0, 1.0) * smoothstep(6.0, 2.5, near_);
    }
    return 1.0 - 0.62 * clamp(shut / 16.0 * 2.1, 0.0, 1.0);
}

// Light spilling from what is very bright.
fn spill(px: vec2i) -> vec3f {
    var sum = vec3f(0.0);
    let turn = fract(52.9829189 * fract(dot(vec2f(px), vec2f(0.06711056, 0.00583715)))) * 6.2832;
    let wide = u.screen.y * 0.030;
    for (var i = 0; i < 18; i++) {
        let a = turn + f32(i) * 2.399963;
        let r = wide * pow((f32(i) + 0.5) / 18.0, 1.4);
        let c = hdr_at(px + vec2i(vec2f(cos(a), sin(a)) * r));
        let l = luma3(c.rgb) * u.sun_color.w;
        sum += c.rgb * smoothstep(1.3, 3.5, l) * min(1.0, 7.0 / max(l, 1e-3)) * select(0.0, 1.0, c.a > 0.0);
    }
    return sum / 18.0;
}

// Colours of a clear day by the sea: warm lights, cool shadows, a little more of each colour.
fn grade(c0: vec3f) -> vec3f {
    let l = luma3(c0);
    var c = mix(vec3f(l), c0, 1.13);
    c *= mix(vec3f(0.980, 1.000, 1.030), vec3f(1.030, 1.005, 0.960), smoothstep(0.06, 0.55, l));
    return max(mix(c, c * c * (3.0 - 2.0 * c), 0.16), vec3f(0.0));
}

@fragment
fn fs_composite(in: ScreenOut) -> @location(0) vec4f {
    let frag = in.pos;
    let px = vec2i(frag.xy);
    var hdr = textureLoad(hdr_tex, px, 0);
    let fine = u.occl_n.w > 0.01 && u.occl_n.z > 0.0;
    if (fine) {
        let d = hdr.a;
        // (Little by little on the way down.)
        hdr = mix(hdr, smooth_edges(px, hdr), u.occl_n.w);
        hdr = vec4f(hdr.rgb * mix(1.0, hollows(px, d), u.occl_n.w) + spill(px) * 0.16 * u.occl_n.w, hdr.a);
    }
    let uv = frag.xy / u.screen.xy;
    let ndc = vec2f(uv.x * 2.0 - 1.0, 1.0 - uv.y * 2.0);
    let far = u.inv_view_proj * vec4f(ndc, 1.0, 1.0);
    let ro_w = u.cam.xyz;
    let rd_w = normalize(far.xyz / far.w - ro_w);
    let l_w = normalize(u.sun.xyz);
    if (u.occl_n.x > 0.5) {
        let th = ray_sphere(ro_w, rd_w, u.planet.x);
        let t_e = select(max(-dot(ro_w, rd_w), 0.0), th.x, th.x > 0.0);
        ecl_view = eclipse(ro_w + rd_w * t_e);
    }
    // The planet's axis frame (spin axis along y, before the tilt): clouds, atmosphere and
    // the flattening of giants are worked out there. Stars and rings stay in world space.
    let ro = tilt_inv(ro_w);
    let rd = tilt_inv(rd_w);
    let l = tilt_inv(l_w);

    // Low over the ground, alpha holds the distance (km) and occl_n.z the radius (metres).
    let low = u.occl_n.z > 0.0;
    let on_planet = select(hdr.a > 0.5, hdr.a > 0.0, low);
    // Transparent background: no stars, and coverage kept in alpha (premultiplied colour,
    // so the glow around the body adds light to what lies under it).
    let transparent = u.view2.z > 0.5;
    var col = select(select(stars(yrot_cs(rd_w, u.lean.z, -u.lean.w)), vec3f(0.0), transparent), hdr.rgb, on_planet);
    if (!on_planet && u.view2.w < 1.5) {
        // The farthest first: the companions, then the main star, unless they pass before it.
        for (var k = 2; k >= 0; k--) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && (k == 0 || s.view.z < 1.5)) { col = star_disc(s, rd_w, col); }
        }
        for (var k = 1; k < 3; k++) {
            let s = sky_star(k);
            if (s.dir.w > 0.0 && s.view.z > 1.5) { col = star_disc(s, rd_w, col); }
        }
    }
    // Space alone: the body and the glare come in a layer of their own.
    if (u.view2.w > 0.5 && u.view2.w < 1.5) { return vec4f(aces(col * u.sun_color.w * 0.5), 1.0); }
    var alpha = select(0.0, 1.0, on_planet);

    // Distance to the surface: analytic sea-level sphere, or the closest approach at the limb.
    // A flattened giant is a sphere once y is stretched back by 1 / b: the atmosphere
    // is integrated in that space so its shell hugs the poles. Identity for round bodies.
    let b = 1.0 - u.atm2.w;
    let ros = vec3f(ro.x, ro.y / b, ro.z);
    let rds = normalize(vec3f(rd.x, rd.y / b, rd.z));
    let ls = normalize(vec3f(l.x, l.y / b, l.z));
    var t_limit = 1e9;
    let tp = ray_sphere(ros, rds, u.planet.x);
    if (on_planet) {
        t_limit = select(-dot(ros, rds), tp.x, tp.x > 0.0);
        if (low) { t_limit = hdr.a * 1000.0 / u.occl_n.z; }
    }

    // Volumetric clouds over rocky worlds.
    if (u.cloud.y > 0.0 && u.detail.z > 0.5 && u.deck2.w > 0.0) {
        let jitter = fract(sin(dot(frag.xy, vec2f(12.9898, 78.233))) * 43758.5453);
        let v = march_clouds(ros, rds, ls, jitter, t_limit, on_planet);
        col = v.rgb + col * v.w;
        alpha = 1.0 - (1.0 - alpha) * v.w;
        if (v.w < 0.95 && u.cam.w > 0.0) {
            let te = max(ray_sphere(ros, rds, cloud_shell().y).x, 0.0);
            let nf = spin(normalize(ros + rds * te), -u.ring_color.w);
            col += vec3f(0.8, 0.85, 1.0) * lightning(nf, weather(nf, 0.0)) * (1.0 - v.w) * u.sun.w * 0.025;
        }
    }
    // Flat cloud layer: a thin shell above the surface.
    if (u.cloud.y > 0.0 && u.deck2.w <= 0.0) {
        let tc = ray_sphere(ro, rd, u.planet.x + u.cloud.w);
        if (tc.x > 0.0 && tc.x < t_limit + 0.05) {
            let p = ro + rd * tc.x;
            let n = normalize(p);
            let rot = u.ring_color.w;
            let lod = weather_lod(tc.x * u.screen.z);
            let raw = cloud_density(spin(n, -rot), lod);
            let dens = raw * u.cloud.y;
            // Cheap self-shadowing: denser cover towards the sun darkens the cloud.
            let toward = cloud_density(spin(normalize(p + l * u.cloud.w * 3.0), -rot), lod);
            let selfshadow = 1.0 - 0.35 * toward * raw;
            let light = smoothstep(-0.1, 0.25, dot(n, l)) * (0.75 + 0.25 * max(dot(n, l), 0.0)) * selfshadow;
            var cc = u.cloud_color.rgb / PI * u.sun.w * u.sun_color.rgb * light * 1.15 * ecl_view
                + u.cloud_color.rgb * 0.0015 * u.sun.w
                + u.cloud_color.rgb / PI * planetshine(tilt_fwd(n));
            if (u.city.w > 0.0) {
                cc += city_glow_on_cloud(spin(n, -rot), dot(n, l)) * u.cloud_color.rgb * 0.8;
            }
            col = mix(col, cc, dens);
            alpha = mix(alpha, 1.0, dens);
            let nf = spin(n, -rot);
            col += vec3f(0.8, 0.85, 1.0) * lightning(nf, weather(nf, lod)) * dens * u.sun.w * 0.025;
        }
    }

    // Giants with volumetric clouds: the painted bands are the deep layer, seen through
    // the gaps of the cloud shell and darkened as such.
    if (u.detail.z < 0.5 && u.deck2.w > 0.0) {
        let jitter = fract(sin(dot(frag.xy, vec2f(12.9898, 78.233))) * 43758.5453);
        let v = march_giant(ros, rds, ls, jitter);
        var behind = col;
        // The deep layer is shaded by the clouds above it, but a hot interior shines through.
        if (on_planet) { behind *= mix(0.42, 0.85, clamp(u.thermal.y, 0.0, 1.0)) * mix(1.0, deck_lit, 0.7); }
        col = v.rgb + behind * v.w;
        alpha = 1.0 - (1.0 - alpha) * v.w;
    }

    // Giants: an upper cloud deck floating above the bands, then a translucent top haze.
    // Both turn with the planet; integrated in the flattened body's space.
    if (u.detail.z < 0.5 && u.seed.w > 0.0) {
        let rot = u.ring_color.w;
        let td = ray_sphere(ros, rds, u.planet.x + 0.006);
        if (td.x > 0.0 && td.x < t_limit + 0.02) {
            let p = ros + rds * td.x;
            let n = normalize(p);
            let raw = gas_deck(spin(n, -rot));
            let toward = gas_deck(spin(normalize(p + ls * 0.02), -rot));
            let ndl = dot(n, ls);
            let mu = max(dot(n, -rds), 0.0);
            let light = smoothstep(-0.1, 0.25, ndl) * (0.6 + 0.4 * max(ndl, 0.0)) * (1.0 - 0.4 * toward * raw)
                * mix(0.55, 1.0, pow(mu, 0.4));
            // The deck drifts between its two tints, in broad patches.
            let dn = spin(n, -rot);
            let dt = fbm(vec3f(dn.x * 3.0, dn.y * 8.0, dn.z * 3.0) + u.seed.zxy + vec3f(2.2), 4, 2.0, 0.5);
            let deck_col = mix(u.cloud_color.rgb, u.deck2.rgb, smoothstep(-0.25, 0.35, dt));
            let dc = deck_col / PI * u.sun.w * u.sun_color.rgb * light * 1.1 * ecl_view
                + deck_col * 0.0015 * u.sun.w
                + deck_col / PI * second_sun(tilt_fwd(n));
            col = mix(col, dc, raw * 0.8);
        }
    }
    if (u.detail.z < 0.5 && u.screen.w > 0.0) {
        let th = ray_sphere(ros, rds, u.planet.x + 0.02);
        if (th.y > 0.0) {
            let t0 = max(th.x, 0.0);
            var last = min(th.y, t_limit);
            if (cloud_left < 1.0 && cloud_far > t0) { last = mix(min(cloud_far, last), last, cloud_left); }
            let path = max(last - t0, 0.0);
            if (path > 0.0) {
                let pm = ros + rds * (t0 + path * 0.5);
                let ndl = dot(normalize(pm), ls);
                let light = smoothstep(-0.15, 0.3, ndl) * (0.5 + 0.5 * max(ndl, 0.0));
                // Thicker along grazing paths: a soft bright rim, and a veil near the limb.
                let a = 1.0 - exp(-u.screen.w * path / 0.02 * 0.3);
                let hc = u.haze.rgb * 0.9 / PI * u.sun.w * u.sun_color.rgb * light * ecl_view
                    + u.haze.rgb * 0.9 / PI * second_sun(tilt_fwd(normalize(pm)));
                // (Thin where one looks straight down: the bands keep their depth.)
                let straight = dot(normalize(ros + rds * t0), -rds);
                col = mix(col, hc, a * mix(0.75, 0.30, smoothstep(0.15, 0.75, straight)));
            }
        }
    }

    // Stars: corona and glow around the disc, with streamers.
    if (u.extra.y > 0.5 && u.extra.z > 0.0) {
        let tca = max(-dot(ro, rd), 0.0);
        let pc = ro + rd * tca;
        let b = length(pc);
        if (b > 0.97) {
            let x = max(b - 1.0, 0.0);
            let around = normalize(pc);
            let streamer = 0.5 + 0.9 * (fbm(around * 3.0 + u.seed.xyz, 4, 2.0, 0.55) * 0.5 + 0.5);
            let glow = exp(-x / 0.04) * 0.8 + exp(-x / 0.22) * 0.28 * streamer + exp(-x / 0.8) * 0.03;
            let add = u.cloud_color.rgb * u.extra.w * u.extra.z * glow;
            col += select(add * smoothstep(0.97, 1.0, b) * 0.4, add, !on_planet);
        }
    }

    let sc = atmosphere(ros, rds, t_limit, ls, u.sun.w * u.sun_color.rgb * ecl_view);
    if (low && !on_planet) {
        let up = normalize(ros);
        col *= 1.0 - exp((u.planet.x - length(ros)) * u.occl_n.z / 12000.0) * u.atm2.y * smoothstep(-0.25, -0.05, dot(up, ls));
    }
    col = col * sc.transmittance + sc.inscatter;
    if (low) {
        // Under the sky: its light hides the stars, and the haze of the lower air, which a view
        // from orbit has no use for, takes the far hills. (Metres; scale height 8 km.)
        let n = normalize(ros);
        let h = (length(ros) - u.planet.x) * u.occl_n.z;
        let near = exp(-h / 12000.0) * u.atm2.y;
        let day = smoothstep(-0.14, 0.2, dot(n, ls));
        let e = u.sun.w * u.sun_color.rgb * ecl_view * day;
        let tint = u.atm.xyz / max(max(u.atm.x, u.atm.y), max(u.atm.z, 1e-3));
        var path = 8.0 / (max(dot(rds, n), 0.0) + 0.055);
        if (on_planet) { path = min(path * 2.0, hdr.a); }
        let veil_l = (1.0 - exp(-path / 62.0)) * near;
        let toward = pow(max(dot(rds, ls), 0.0), 6.0);
        if (fine) { col = mix(col, col * vec3f(0.90, 0.98, 1.10), veil_l); }
        let pale = select(mix(tint, vec3f(1.0), 0.35 + 0.4 * veil_l), mix(vec3f(0.42, 0.62, 0.95), vec3f(0.86, 0.93, 1.0), 0.25 + 0.6 * veil_l), fine);
        let haze = e * (pale * 0.115 + u.sun_color.rgb * 0.09 * toward);
        if (!on_planet) { col += e * tint * 0.05 * near; }
        if (!on_planet && fine) { col = col * vec3f(0.80, 0.94, 1.10) + e * vec3f(0.006, 0.020, 0.050) * near * smoothstep(0.0, 0.5, dot(rds, n)); }
        col = col * (1.0 - veil_l) + haze * veil_l;
    }
    if (u.shine_color.w > 0.5) {
        // The air catches the neighbour's light too.
        let sd = tilt_inv(u.shine.xyz);
        let sh = atmosphere(ros, rds, t_limit, normalize(vec3f(sd.x, sd.y / b, sd.z)), u.shine_color.rgb * u.sun.w * u.sun_color.rgb);
        col += sh.inscatter;
    }

    // Rings, in front of the planet or against space.
    let rh = ring_hit(ro_w, rd_w);
    if (rh.x > 0.0 && (!on_planet || rh.x < t_limit)) {
        let p = ro_w + rd_w * rh.x;
        let dens = ring_density(rh.y);
        var lit = 1.0;
        if (ray_sphere(p, l_w, u.planet.x).x > 0.0) { lit = 0.03; }
        lit *= eclipse(p);
        let facing = 0.35 + 0.65 * abs(dot(u.ring_normal.xyz, l_w));
        var rc = u.ring_color.rgb / PI * u.sun.w * u.sun_color.rgb * lit * facing;
        if (u.shine_color.w > 1.5 && ray_sphere(p, u.shine.xyz, u.planet.x).x <= 0.0) {
            rc += u.ring_color.rgb / PI * second_sun(u.shine.xyz) * (0.35 + 0.65 * abs(dot(u.ring_normal.xyz, u.shine.xyz)));
        }
        col = mix(col, rc, dens);
        alpha = mix(alpha, 1.0, dens);
    }

    var veil = 0.0;
    let lights = array<vec3f, 3>(in.light0, in.light1, in.light2);
    let places = array<vec3f, 3>(in.at0, in.at1, in.at2);
    let sources = array<vec4f, 3>(in.src0, in.src1, in.src2);
    for (var k = 0; k < 3; k++) {
        let s = sky_star(k);
        if (s.dir.w <= 0.0) { continue; }
        // A vast disc behind the limb must not show its hidden outline on the planet: its glow
        // dies away from the limb instead.
        var dim = 1.0;
        if (on_planet) {
            let d = length(ro_w);
            let depth = asin(min(1.0 / d, 1.0)) - acos(clamp(dot(rd_w, -ro_w / d), -1.0, 1.0));
            dim = mix(0.5 * exp(-max(depth, 0.0) / 0.012), 1.0, star_small(s));
        }
        let glare = star_glare(s, rd_w, sources[k], lights[k], on_planet) * dim;
        veil = max(veil, clamp(luma3(glare) * 500.0 - 0.1, 0.0, 1.0));
        col += glare;
        if (fract(s.view.z) > 0.25 && places[k].z > 0.5) {
            let half_v = u.screen.z * u.screen.y * 0.5;
            col += dim * star_flares(ndc * vec2f(half_v * u.screen.x / u.screen.y, half_v), places[k].xy, sources[k].w, lights[k], star_small(s));
        }
    }

    // Exposure is set like a photo from orbit: sunlit clouds just below white. ACES at
    // full exposure crushed the clouds and lifted the mid-tones, which washed out the ground.
    var mapped = aces(col * u.sun_color.w * 0.5);
    if (fine) { mapped = mix(mapped, grade(mapped), u.occl_n.w); }
    if (veil > 0.0) {
        // The glare fades over hundreds of pixels: a half-step of noise hides its bands.
        let n = fract(52.9829189 * fract(dot(frag.xy, vec2f(0.06711056, 0.00583715)))) - 0.5;
        mapped = max(mapped + veil * n / 255.0 * 2.2 * pow(mapped, vec3f(0.55)), vec3f(0.0));
    }
    // Display layers: a map of the simulated climate laid over the globe.
    if (u.view2.x > 0.5 && on_planet && u.detail.z > 0.5) {
        let nf = spin(normalize(ros + rds * t_limit), -u.ring_color.w);
        let ov = climate_layer(nf, max(t_limit, 1e-3) * u.screen.z, frag.xy);
        mapped = mix(mapped, ov.rgb, ov.a * u.view2.y);
    }
    return vec4f(mapped, select(1.0, alpha, transparent));
}

// ---------------------------------------------------------------- display layers
//
// Colour scales (the same stops as planetgen_render::Layer::legend, for the app's legend).

fn hexc(c: u32) -> vec3f {
    let s = vec3f(f32((c >> 16u) & 255u), f32((c >> 8u) & 255u), f32(c & 255u)) / 255.0;
    return s * s;
}

fn ramp5(x: f32, a: u32, b: u32, c: u32, d: u32, e: u32) -> vec3f {
    let y = clamp(x, 0.0, 1.0) * 4.0;
    if (y < 1.0) { return mix(hexc(a), hexc(b), y); }
    if (y < 2.0) { return mix(hexc(b), hexc(c), y - 1.0); }
    if (y < 3.0) { return mix(hexc(c), hexc(d), y - 2.0); }
    return mix(hexc(d), hexc(e), y - 3.0);
}

// Dark contour lines every `step` of value v; `px` is the value's change across one pixel.
fn contour(v: f32, step: f32, px: f32) -> f32 {
    let d = abs(fract(v / step + 0.5) - 0.5) * step;
    return 1.0 - smoothstep(px * 0.6, px * 1.6, d);
}

// The layer at the planet-fixed direction nf; fp: size of a pixel there, radians.
// Returns the colour (display space, before the mix) and its opacity.
fn climate_layer(nf: vec3f, fp: f32, px: vec2f) -> vec4f {
    let mode = i32(u.view2.x + 0.5);
    let t = u.wclock.x;
    let sp = sun_planet(t);
    // A neighbour one pixel to the east, for the width of contour lines.
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(nf.y) > 0.995) { up = vec3f(1.0, 0.0, 0.0); }
    let nb = normalize(nf + normalize(cross(nf, up)) * fp * 1.5);
    // Coastlines, so the map still reads.
    let sea = textureSampleLevel(material_tex, lin, nf, 1.0).r;
    let dsea = max(abs(textureSampleLevel(material_tex, lin, nb, 1.0).r - sea), 0.02);
    let coast = (1.0 - smoothstep(0.0, dsea, abs(sea - 0.5))) * u.clim2.z;
    var c = vec3f(0.0);
    var a = 0.85;
    if (mode == 1 || mode == 7 || mode == 8) {
        // 0: wind near the ground, 1: aloft, 2: the sea's surface currents.
        let high = select(select(0, 1, mode == 7), 2, mode == 8);
        let vscale = select(select(40.0, 80.0, high == 1), 2.0, high == 2);
        // Wind: speed in colour, arrows on a grid of the cube faces, dashes running along
        // them with the flow.
        let w = layer_wind(nf, t, sp, high);
        c = ramp5(length(w) / vscale, 0x0b1d3au, 0x1f6e8cu, 0x47b39du, 0xe9d96du, 0xf26b38u);
        if (high == 2) {
            // The sea: its surface temperature in colour (the currents in the arrows and
            // streaks), the land greyed out.
            let tc = slider_kelvin(textureSampleLevel(sim_a, lin, nf, 1, 0.0).w) - 273.15;
            c = ramp5((tc + 2.0) / 32.0, 0x3b1f8eu, 0x2c7bb6u, 0xf7f7f7u, 0xfdae61u, 0xd7191cu);
            c = mix(vec3f(0.22), c, smoothstep(0.35, 0.65, sea));
        }
        // Streamlines: fine streaks drawn along the flow, rippling downstream.
        c = mix(c, vec3f(1.0), wind_streaks(nf, fp, t, sp, high) * 0.55);
        // Arrows about 60 pixels apart, at any zoom (the grid halves or doubles).
        let gc = grid_cell(nf, fp, 60.0);
        let q = gc.q;
        let wc = layer_wind(gc.dir, t, sp, high);
        let spd = length(wc);
        let w2 = vec2f(dot(wc, gc.fu), dot(wc, gc.fv));
        let dir = w2 / max(length(w2), 1e-5);
        let len = 0.42 * clamp(spd / (vscale * 0.6), 0.25, 1.0);
        let along = dot(q, dir);
        let across = abs(dot(q, vec2f(-dir.y, dir.x)));
        let shaft = step(abs(along + 0.06), len - 0.06) * (1.0 - smoothstep(0.025, 0.05, across));
        let head = step(len - 0.2, along) * step(along, len) * (1.0 - smoothstep(0.0, 0.03, across - (len - along) * 0.55));
        let dash = 0.45 + 0.55 * fract(along * 2.0 - u.cam.w * (0.8 + spd * 0.06));
        let arrow = clamp(max(shaft * dash, head), 0.0, 1.0) * step(vscale * 0.0125, spd);
        c = mix(c, vec3f(1.0), arrow);
    } else if (mode == 9) {
        // The great overturning of the seas: its deep, cold ribbon, and over it the warm one at
        // the surface, with arrows that move along them.
        a = 1.0;
        c = mix(hexc(0x215b86u), hexc(0xb5e4f2u), smoothstep(0.35, 0.65, sea));
        let cold = hexc(0x5cabbdu);
        let warm = hexc(0xf0834au);
        c = ribbon(c, textureSampleLevel(sim_a, lin, nf, 4, 0.0), textureSampleLevel(sim_a, lin, nf, 3, 0.0).w, cold, warm, hexc(0x0f4450u), fp, 0.012);
        let top = textureSampleLevel(sim_a, lin, nf, 3, 0.0);
        c = ribbon(c, top, top.w, warm, cold, hexc(0x6b1d0cu), fp, 0.04);
    } else if (mode == 2) {
        // Temperature, degrees Celsius, isotherms every 10.
        let tc = slider_kelvin(layer_temp(nf, t, sp)) - 273.15;
        let tb = slider_kelvin(layer_temp(nb, t, sp)) - 273.15;
        c = ramp5((tc + 40.0) / 80.0, 0x3b1f8eu, 0x2c7bb6u, 0xf7f7f7u, 0xfdae61u, 0xd7191cu);
        c *= 1.0 - 0.45 * contour(tc, 10.0, abs(tb - tc) / 1.5);
        // Each zone between two isotherms is labelled with its value (the middle of its 10
        // degree band) in a small round badge, upright on screen, about 230 pixels apart,
        // wherever the badge fits inside its zone.
        let gc = grid_cell(nf, fp, 230.0);
        let wpos = to_world(gc.dir);
        let view_dir = normalize(u.cam.xyz - wpos);
        let radius = 17.0;
        // Only where the whole badge fits in its cell on screen (not cut by the cell's edges,
        // foreshortened towards the limb and smaller near the cube's edges).
        let mu = dot(view_dir, wpos);
        // (Half a cell: 1 / cells in face units, at least ~0.6 of that in radians.)
        let half_cell = 1.0 / gc.cells / fp * mu * 0.6;
        if (mu > 0.3 && half_cell > radius * 1.15) {
            let tcen = slider_kelvin(layer_temp(gc.dir, t, sp)) - 273.15;
            var up2 = vec3f(0.0, 1.0, 0.0);
            if (abs(gc.dir.y) > 0.995) { up2 = vec3f(1.0, 0.0, 0.0); }
            let e1 = normalize(cross(gc.dir, up2));
            let e2 = cross(e1, gc.dir);
            let step_r = fp * 8.0;
            let te = slider_kelvin(layer_temp(normalize(gc.dir + e1 * step_r), t, sp)) - 273.15;
            let tn = slider_kelvin(layer_temp(normalize(gc.dir + e2 * step_r), t, sp)) - 273.15;
            // Degrees per pixel around the badge.
            let grad = length(vec2f(te - tcen, tn - tcen)) / 8.0;
            let band = floor(tcen / 10.0);
            let margin = min(tcen - band * 10.0, (band + 1.0) * 10.0 - tcen);
            // Mostly inside its zone (an isotherm may graze the badge's rim).
            if (margin > grad * radius * 0.7) {
                let clip = u.view_proj * vec4f(wpos, 1.0);
                let ndc = clip.xy / clip.w;
                let centre = vec2f(ndc.x * 0.5 + 0.5, 0.5 - ndc.y * 0.5) * u.screen.xy;
                let b = (px - centre) / radius;
                let badge = number_badge(b, i32(band * 10.0 + 5.0));
                c = mix(c, vec3f(0.97), badge.x);
                c = mix(c, vec3f(0.04), badge.y);
            }
        }
    } else if (mode == 3) {
        // Relative humidity, percent.
        let rh = layer_humid(nf, t, sp);
        c = ramp5(rh, 0x8c510au, 0xd8b365u, 0xf5f5f5u, 0x5ab4acu, 0x01665eu);
    } else if (mode == 4) {
        // Sea-level pressure, hPa, isobars every 4.
        let p = layer_press(nf, t, sp);
        let pb = layer_press(nb, t, sp);
        c = ramp5((p - 980.0) / 60.0, 0x2166acu, 0x67a9cfu, 0xf7f7f7u, 0xef8a62u, 0xb2182bu);
        c *= 1.0 - 0.45 * contour(p, 4.0, abs(pb - p) / 1.5);
    } else if (mode == 5) {
        // Cloud cover.
        let w = weather(nf, weather_lod(fp));
        c = ramp5(w.x, 0x0d1530u, 0x2b3a67u, 0x7d8bb0u, 0xc9d1e6u, 0xffffffu);
    } else if (mode == 6) {
        // Rain: the thick, tall clouds, in moist air; mm per hour.
        var rain: f32;
        if (u.simu.x > 0.5) {
            // The simulation's rain (cloud water raining out per hour; a unit is ~19 mm of
            // water in the column), shaped by the clouds' fine structure.
            let w = weather(nf, weather_lod(fp));
            rain = sim_rain(nf) * 19.0 * mix(0.4, 1.2, smoothstep(0.2, 0.9, w.x));
        } else {
            let w = weather(nf, weather_lod(fp));
            let rh = layer_humid(nf, t, sp);
            rain = pow(smoothstep(0.35, 1.0, w.x), 1.5) * smoothstep(0.25, 0.9, w.y) * mix(0.4, 1.0, rh) * 20.0;
        }
        c = ramp5(rain / 20.0, 0xdeebf7u, 0x9ecae1u, 0x4292c6u, 0x08519cu, 0x7a0177u);
        a = 0.85 * smoothstep(0.1, 0.8, rain);
    }
    c = mix(c, vec3f(0.05), coast * 0.7);
    return vec4f(c, max(a, coast * 0.6));
}

// A ribbon of the great overturning over the colour c. r: distance to it (radians), cosine and
// sine of the place between two arrows; ends: how near it is to where the water sinks or comes
// up, and turns from one colour to the other. speed: arrows passed per second.
fn ribbon(c: vec3f, r: vec4f, ends: f32, own: vec3f, other: vec3f, ink: vec3f, fp: f32, speed: f32) -> vec3f {
    let w = max(0.021, fp * 2.5);
    let aa = max(fp, 0.0015);
    let on = 1.0 - smoothstep(w - aa, w + aa, r.x);
    let rim = 1.0 - smoothstep(w * 1.3 - aa, w * 1.3 + aa, r.x);
    var col = mix(c, vec3f(0.93, 0.97, 0.98), rim * 0.75);
    col = mix(col, mix(own, other, 0.5 * ends), on);
    let place = atan2(r.z, r.y) / 6.2831853 - u.cam.w * speed;
    // (Half a period of 0.42 radians either side of the arrow's middle: PERIOD in conveyor.rs.)
    let along = (fract(place + 0.5) - 0.5) * 0.42;
    let shaft = step(abs(along + 0.015), 0.07) * (1.0 - smoothstep(0.0055, 0.0055 + aa, r.x));
    let head = step(0.04, along) * step(along, 0.085) * (1.0 - smoothstep(0.0, aa, r.x - (0.085 - along) * 0.38));
    return mix(col, ink, max(shaft, head) * smoothstep(0.012, 0.004, fp));
}

// Cell of a grid on the cube faces around the planet-fixed direction nf, about `spacing`
// pixels wide at any zoom (the grid halves or doubles): the pixel's position in it (q,
// -0.5..0.5), the direction of its centre and the face's axes.
struct GridCell {
    q: vec2f,
    dir: vec3f,
    fu: vec3f,
    fv: vec3f,
    cells: f32,
}

fn grid_cell(nf: vec3f, fp: f32, spacing: f32) -> GridCell {
    let ab = abs(nf);
    var fnm: vec3f;
    var fu: vec3f;
    var fv: vec3f;
    if (ab.x >= ab.y && ab.x >= ab.z) {
        fnm = vec3f(sign(nf.x), 0.0, 0.0); fu = vec3f(0.0, 0.0, 1.0); fv = vec3f(0.0, 1.0, 0.0);
    } else if (ab.y >= ab.z) {
        fnm = vec3f(0.0, sign(nf.y), 0.0); fu = vec3f(1.0, 0.0, 0.0); fv = vec3f(0.0, 0.0, 1.0);
    } else {
        fnm = vec3f(0.0, 0.0, sign(nf.z)); fu = vec3f(1.0, 0.0, 0.0); fv = vec3f(0.0, 1.0, 0.0);
    }
    let pr = nf / dot(nf, fnm);
    let uv = vec2f(dot(pr, fu), dot(pr, fv));
    let cells = exp2(clamp(round(log2(1.5708 / max(fp * spacing, 1e-6))), 1.0, 10.0));
    let g = (uv * 0.5 + 0.5) * cells;
    let cell = floor(g);
    let cuv = (cell + 0.5) / cells * 2.0 - 1.0;
    var out: GridCell;
    out.q = g - cell - 0.5;
    out.dir = normalize(fnm + fu * cuv.x + fv * cuv.y);
    out.fu = fu;
    out.fv = fv;
    out.cells = cells;
    return out;
}

fn seg_dist(p: vec2f, a: vec2f, b: vec2f) -> f32 {
    let pa = p - a;
    let ba = b - a;
    let h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h);
}

// Distance to a seven-segment glyph (bits: a top, b top right, c bottom right, d bottom,
// e bottom left, f top left, g middle), half-width w, half-height h, y up.
fn glyph_dist(p: vec2f, mask: u32, w: f32, h: f32) -> f32 {
    var d = 1e9;
    if ((mask & 1u) != 0u) { d = min(d, seg_dist(p, vec2f(-w, h), vec2f(w, h))); }
    if ((mask & 2u) != 0u) { d = min(d, seg_dist(p, vec2f(w, h), vec2f(w, 0.0))); }
    if ((mask & 4u) != 0u) { d = min(d, seg_dist(p, vec2f(w, 0.0), vec2f(w, -h))); }
    if ((mask & 8u) != 0u) { d = min(d, seg_dist(p, vec2f(-w, -h), vec2f(w, -h))); }
    if ((mask & 16u) != 0u) { d = min(d, seg_dist(p, vec2f(-w, -h), vec2f(-w, 0.0))); }
    if ((mask & 32u) != 0u) { d = min(d, seg_dist(p, vec2f(-w, 0.0), vec2f(-w, h))); }
    if ((mask & 64u) != 0u) { d = min(d, seg_dist(p, vec2f(-w, 0.0), vec2f(w, 0.0))); }
    return d;
}

fn digit_mask(k: i32) -> u32 {
    switch k {
        case 0: { return 0x3fu; }
        case 1: { return 0x06u; }
        case 2: { return 0x5bu; }
        case 3: { return 0x4fu; }
        case 4: { return 0x66u; }
        case 5: { return 0x6du; }
        case 6: { return 0x7du; }
        case 7: { return 0x07u; }
        case 8: { return 0x7fu; }
        default: { return 0x6fu; }
    }
}

// A round badge holding the number v, at b (badge units, radius 1, y down as on screen).
// Returns the coverage of the badge's light disc (x) and of its dark ink, ring and figures (y).
fn number_badge(b: vec2f, v: i32) -> vec2f {
    let r = length(b);
    let aa = 0.09;
    let disc = 1.0 - smoothstep(1.0 - aa, 1.0, r);
    if (disc <= 0.0) { return vec2f(0.0); }
    let ring = (1.0 - smoothstep(0.08 - aa * 0.5, 0.08 + aa * 0.5, abs(r - 0.9))) * disc;
    // The characters: an optional minus sign, then one to three figures.
    let neg = v < 0;
    let a = abs(v);
    var digits = 1;
    if (a >= 10) { digits = 2; }
    if (a >= 100) { digits = 3; }
    let n = digits + select(0, 1, neg);
    let adv = 0.46;
    let w = 0.14;
    let h = 0.3;
    let x0 = -f32(n - 1) * adv * 0.5;
    let p = vec2f(b.x, -b.y);
    var ink = 0.0;
    for (var i = 0; i < n; i++) {
        let lp = p - vec2f(x0 + f32(i) * adv, 0.0);
        var mask = 0x40u;
        if (!neg || i > 0) {
            // Figure of rank (digits - 1 - j) from the right.
            let j = i - select(0, 1, neg);
            var div = 1;
            for (var k = 0; k < digits - 1 - j; k++) { div = div * 10; }
            mask = digit_mask((a / div) % 10);
        }
        let d = glyph_dist(lp, mask, w, h);
        ink = max(ink, 1.0 - smoothstep(0.04, 0.04 + aa, d));
    }
    return vec2f(disc, max(ring, ink * disc));
}

// The fields the layers show: the stateful atmosphere's on solid worlds, else the analytic
// climate's. Wind in m/s (the simulation's is in radians per hour).
// Streamlines of the wind at nf (0..1): a fine noise smeared along the flow over ~55 pixels
// (line integral convolution), weighted by a saw-tooth that slides upstream with time, so
// the streaks ripple along with the wind; and fade where the air is calm.
fn wind_streaks(nf: vec3f, fp: f32, t: f32, sp: vec3f, high: i32) -> f32 {
    let steps = 14;
    let ds = fp * 4.0;
    let freq = 1.0 / (fp * 6.0);
    let ph = fract(u.cam.w * 0.5);
    var acc = 0.0;
    var ksum = 1e-4;
    var x = nf;
    var calm = 0.0;
    for (var i = 0; i < steps; i++) {
        let w = layer_wind(x, t, sp, high);
        let l = length(w);
        if (i == 0) { calm = select(smoothstep(0.3, 2.0, l), smoothstep(0.02, 0.1, l), high == 2); }
        if (l < 1e-5) { break; }
        let k = fract(f32(i) / f32(steps) - ph);
        acc += max(snoise(x * freq + u.seed.xyz), 0.0) * k;
        ksum += k;
        // Upstream.
        x = normalize(x - w / l * ds);
    }
    return smoothstep(0.12, 0.42, acc / ksum) * calm;
}

fn layer_wind(n: vec3f, t: f32, sp: vec3f, high: i32) -> vec3f {
    if (u.simu.x > 0.5) {
        var w = textureSampleLevel(sim_b, lin, n, 0.0).xyz;
        if (high == 1) { w = textureSampleLevel(sim_c, lin, n, 0.0).xyz; }
        if (high == 2) { w = textureSampleLevel(sim_a, lin, n, 1, 0.0).xyz; }
        return w * u.simu.y * 1000.0 / 3600.0;
    }
    if (high == 2) { return vec3f(0.0); }
    return wind_at(n, t, sp);
}

fn layer_temp(n: vec3f, t: f32, sp: vec3f) -> f32 {
    if (u.simu.x > 0.5) { return textureSampleLevel(sim_a, lin, n, 0, 0.0).x; }
    return temp_at(n, t, sp).x;
}

fn layer_humid(n: vec3f, t: f32, sp: vec3f) -> f32 {
    if (u.simu.x > 0.5) { return clamp(textureSampleLevel(sim_a, lin, n, 0, 0.0).y, 0.0, 1.0); }
    let tp = temp_at(n, t, sp).x;
    return humid_at(n, t, tp, pressure_at(n, t, sp));
}

fn layer_press(n: vec3f, t: f32, sp: vec3f) -> f32 {
    if (u.simu.x > 0.5) {
        // Smoothed over about a cell of the simulation, so the isobars run clean.
        var up = vec3f(0.0, 1.0, 0.0);
        if (abs(n.y) > 0.995) { up = vec3f(1.0, 0.0, 0.0); }
        let e1 = normalize(cross(n, up)) * 0.012;
        let e2 = cross(n, e1);
        let p = textureSampleLevel(sim_a, lin, n, 0, 0.0).w * 2.0
            + textureSampleLevel(sim_a, lin, normalize(n + e1), 0, 0.0).w + textureSampleLevel(sim_a, lin, normalize(n - e1), 0, 0.0).w
            + textureSampleLevel(sim_a, lin, normalize(n + e2), 0, 0.0).w + textureSampleLevel(sim_a, lin, normalize(n - e2), 0, 0.0).w;
        return 1013.0 + p / 6.0;
    }
    return pressure_at(n, t, sp);
}
