// The clouds as one sees them from under them, in metres: the same for the picture of the sky
// (low_composite.wgsl) and for the shadows they cast on the ground (ground.wgsl). Where there are
// some, and how thick, is the weather's; the shape of each is its own. Needs the texture `fluff`
// and the sampler `soft`.

const CLOUD_DEEP: f32 = 2300.0;

// Carried by the wind.
fn cloud_drift() -> vec3f { return vec3f(0.8, 0.1, 0.6) * fract(u.wclock.x * 86400.0 * 9.0 / 163840.0) * 163840.0; }

// How much of the sky they fill over a direction of the planet, 0 to 1.
fn low_cover(nf: vec3f) -> f32 {
    let w = weather(nf, 2.5);
    // (Never quite none on a world that has some, nor a lid: from below one wants to see both.)
    return clamp(w.x * u.cloud.y, 0.0, 1.0) * 0.62 + 0.21 * smoothstep(0.02, 0.35, u.cloud.x);
}

// Broad shape at P (metres, planet-fixed), `h` its height in the layer, 0 to 1.
fn cloud_body(P: vec3f, h: f32, cover: f32) -> f32 {
    if (h <= 0.0 || h >= 1.0) { return 0.0; }
    let q = P + cloud_drift();
    let wide = textureSampleLevel(fluff, soft, q / 32768.0, 0.0).r;
    let a = textureSampleLevel(fluff, soft, q / 7168.0, 0.0);
    var c = clamp(cover + (wide - 0.56) * 1.5, 0.0, 1.0);
    // (Where there is hardly enough for one there is none: only crumbs came of it.)
    c *= smoothstep(0.24, 0.42, c);
    // Flat below, heaped above, higher where there is more of it.
    let top = mix(0.16, 1.0, smoothstep(0.15, 0.95, c) * (0.35 + 0.65 * smoothstep(0.35, 0.8, a.r)));
    let shape = smoothstep(0.0, 0.05, h) * (1.0 - smoothstep(top * 0.35, top, h));
    let v = a.r * 0.74 + 0.26 * a.g;
    return clamp((v * mix(0.55, 1.0, shape) - (0.86 - 0.62 * c)) / 0.34, 0.0, 1.0) * step(1e-3, shape) * smoothstep(0.0, 0.25, shape);
}

// The same with its billows and shreds.
fn cloud_full(P: vec3f, h: f32, cover: f32) -> f32 {
    let b = cloud_body(P, h, cover);
    if (b <= 0.0) { return 0.0; }
    let q = P + cloud_drift() * 1.15;
    let d = textureSampleLevel(fluff, soft, q / 1792.0, 0.0);
    let e = textureSampleLevel(fluff, soft, q / 420.0, 0.0);
    let grain = d.g * 0.55 + d.b * 0.22 + e.g * 0.16 + e.b * 0.07;
    // Shreds under them, heads on top.
    let worn = mix(1.0 - grain, grain, smoothstep(0.04, 0.22, h));
    let k = (1.0 - worn) * mix(1.15, 0.55, b);
    return clamp((b - k) / max(1.0 - k, 0.05), 0.0, 1.0);
}

// Share of the sun that comes through to P, on the ground; `sun`: planet-fixed.
fn cloud_shadow(P: vec3f, up: vec3f, sun: vec3f, cover: f32) -> f32 {
    let mu = max(dot(up, sun), 0.10);
    var thick = 0.0;
    for (var k = 0; k < 2; k++) {
        let h = 0.16 + 0.22 * f32(k);
        thick += cloud_body(P + sun * (cloud_low() + h * CLOUD_DEEP) / mu, h, cover);
    }
    return mix(0.10, 1.0, exp(-2.2 * thick));
}
