// Surface layer: cube-sphere mesh displaced by the height field, PBR-ish shading,
// procedural micro-detail, liquid with sun glint, emission (lava), cloud and ring shadows.


struct VOut {
    @builtin(position) pos: vec4f,
    @location(0) dir: vec3f,
    @location(1) world: vec3f,
}

@vertex
fn vs_main(@location(0) dir_in: vec3f) -> VOut {
    let d = normalize(dir_in);
    let s = textureSampleLevel(surface_tex, lin, d, 0.0);
    var world = d * (u.planet.x + u.planet.y * s.w);
    // Fast-spinning giants are flattened at the poles.
    world.y *= 1.0 - u.atm2.w;
    // The planet turns under a fixed star; textures stay addressed by the fixed direction.
    world = to_world(world);
    var out: VOut;
    out.pos = u.view_proj * vec4f(world, 1.0);
    out.dir = d;
    out.world = world;
    return out;
}

fn ggx_specular(n: vec3f, v: vec3f, l: vec3f, roughness: f32, f0: f32) -> f32 {
    let h = normalize(v + l);
    let a = max(roughness * roughness, 0.002);
    let a2 = a * a;
    let ndh = max(dot(n, h), 0.0);
    let ndv = max(dot(n, v), 1e-3);
    let ndl = max(dot(n, l), 1e-3);
    let dd = ndh * ndh * (a2 - 1.0) + 1.0;
    let d = a2 / (PI * dd * dd);
    let k = a * 0.5;
    let g = (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));
    let f = f0 + (1.0 - f0) * pow(1.0 - max(dot(v, h), 0.0), 5.0);
    return d * g * f / (4.0 * ndv * ndl);
}

// Micro relief evaluated per pixel: resolution independent, sharper the closer you get.
// `oct` comes from the pixel footprint, so detail appears smoothly as the camera gets closer.
fn micro_height(p: vec3f, oct: f32) -> f32 {
    let q = p * u.detail.x + u.seed.zxy;
    return ridged_f(q, oct, 2.1, 0.5) * 0.25 + fbm_f(q * 0.5, oct, 2.0, 0.5) * 0.75;
}

fn wave_height(p: vec3f, oct: f32) -> f32 {
    let q = p * u.detail.x * 2.5 + u.seed.yzx + vec3f(u.cam.w * 0.02, 0.0, 0.0);
    return fbm_f(q, oct, 2.2, 0.5);
}

// ---------------------------------------------------------------- city worlds
//

// The depth of the crust at `p` (thousandths of a radian, see CityOut.trench), averaged over
// `size` radians.
fn crust_at(p: vec3f, size: f32) -> f32 {
    let tc = 1.5708 / f32(textureDimensions(albedo_tex).x);
    var t = textureSampleLevel(albedo_tex, lin, p, max(log2(size / tc), 0.0)).a;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(p);
        if (pu.z > 0.0) {
            let tp = 2.0 * u.patch_c.w / f32(textureDimensions(patch_albedo).x);
            t = mix(t, textureSampleLevel(patch_albedo, lin, pu.xy, 0, max(log2(size / tp), 0.0)).a, pu.z);
        }
    }
    return t;
}

// The light of the fields around `p`, averaged over `size` radians: strength (x), warmth (y).
fn light_at(p: vec3f, size: f32) -> vec2f {
    let tc = 1.5708 / f32(textureDimensions(material_tex).x);
    var t = textureSampleLevel(material_tex, lin, p, max(log2(size / tc), 0.0)).ga;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(p);
        if (pu.z > 0.0) {
            let tp = 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x);
            t = mix(t, textureSampleLevel(patch_material, lin, pu.xy, 0, max(log2(size / tp), 0.0)).ga, pu.z);
        }
    }
    return t;
}

// The relief of the built crust: how much of the sky it leaves to a point (x), and whether a roof
// or a tower stands between it and the sun (y). `lp`: the sun, in the planet's frame.
fn crust_shade(d: vec3f, footprint: f32, lp: vec3f) -> vec2f {
    let fade = smoothstep(9.0e-4, 4.0e-4, footprint);
    if (fade <= 0.0) { return vec2f(1.0); }
    let s0 = max(footprint, 4.0e-6);
    let h0 = crust_at(d, s0 * 0.7);
    // Deeper than what lies around it, near and far.
    var open = 0.0;
    var s = s0 * 2.5;
    for (var i = 0; i < 4; i++) {
        open += clamp((h0 - crust_at(d, s)) * 1.0e-3 / s * 5.0, 0.0, 1.0);
        s *= 2.4;
    }
    let ao = 1.0 / (1.0 + 1.6 * open);
    // Up towards the sun, in longer and longer steps, over what the farther ones average.
    let c = dot(lp, d);
    var shade = 0.0;
    if (c > -0.05) {
        let side = lp - d * c;
        let sl = max(length(side), 1e-3);
        let tl = side / sl;
        let rise = max(c, 0.0) / sl;
        var t = s0 * 1.2;
        for (var i = 0; i < 16; i++) {
            let up = (h0 - crust_at(normalize(d + tl * t), t * 0.30)) * 1.0e-3 / t;
            shade = max(shade, smoothstep(0.0, 0.06 + 0.35 * rise, up - rise));
            t *= 1.27;
        }
    }
    return mix(vec2f(1.0), vec2f(ao, 1.0 - 0.88 * shade), fade);
}

// A face of the cube and the place on it (0..1, in equal angles): cells of even size.
fn face_place(d: vec3f) -> vec3f {
    let a = abs(d);
    var q = d.xy / a.z;
    var f = select(4.0, 5.0, d.z < 0.0);
    if (a.x >= a.y && a.x >= a.z) {
        q = d.yz / a.x;
        f = select(0.0, 1.0, d.x < 0.0);
    } else if (a.y >= a.z) {
        q = d.xz / a.y;
        f = select(2.0, 3.0, d.y < 0.0);
    }
    return vec3f(atan(q) * (2.0 / PI) + 0.5, f);
}

fn cell_hash(c: vec2f, face: f32, salt: f32) -> vec3f {
    let far = floor(c / 1021.0);
    return cyc_hash(vec3f(c - far * 1021.0, face * 13.7 + salt + far.x * 3.1 + far.y * 5.3));
}

// Blocks finer than the fields hold, drawn per pixel where the camera is closer than they are:
// their tone, mean 1. `tex` is a texel, radians.
fn city_grain(d: vec3f, footprint: f32, tex: f32) -> f32 {
    var out = 1.0;
    let fp = face_place(d);
    // Cells of 1.5708 / 2^k: from the finest the fields hold down to three pixels.
    let k0 = floor(log2(1.5708 / (tex * 5.0)));
    for (var j = 1; j <= 6; j++) {
        let k = k0 + f32(j);
        let size = 1.5708 / exp2(k);
        let v = smoothstep(2.0, 4.5, size / footprint) * smoothstep(5.0, 3.0, size / tex) * smoothstep(1.2e-5, 2.0e-5, size);
        if (v <= 0.0) { continue; }
        let q = fp.xy * exp2(k);
        let c = floor(q);
        let h = cell_hash(c, fp.z, k * 1.9);
        // Each cell cut in two, its own way.
        var w = q - c;
        if (h.x < 0.5) { w = w.yx; }
        let m = mix(0.3, 0.7, h.y);
        let one = w.x < m;
        let e = min(min(select(1.0 - w.x, w.x, one), abs(w.x - m)), min(w.y, 1.0 - w.y));
        let cov = clamp((0.06 - e) * size / footprint + 0.5, 0.0, 1.0);
        out *= mix(1.0, (1.0 + 0.22 * (fract(h.z + select(0.0, 0.47, one)) - 0.5)) * (1.0 - 0.5 * cov) / 0.84, v);
    }
    return out;
}

// The lights of the night side: points of light, as sharp as the picture allows at any distance.
// They are strewn as thick as the fields are bright, and together shine as much, so a dim suburb
// is a few lost sparks and an avenue a string of them; closer, each parts into finer ones.
fn city_sparks(d: vec3f, footprint: f32, night: f32) -> vec3f {
    let fp = face_place(d);
    let x = log2(1.5708 / (3.4 * footprint));
    let x0 = floor(x);
    var out = vec3f(0.0);
    for (var o = 0; o < 2; o++) {
        let k = x0 + f32(o);
        let weight = select(1.0 - (x - x0), x - x0, o == 1);
        if (weight < 0.004) { continue; }
        let n = exp2(k);
        let s = 1.5708 / n;
        let g = light_at(d, s * 0.45);
        if (g.x < 1e-3) { continue; }
        let share = clamp(g.x * 1.15, 0.03, 0.85);
        let sig = 0.72;
        let peak = g.x * (s / footprint) * (s / footprint) / (share * 6.2832 * sig * sig);
        let q = fp.xy * n;
        let base = floor(q - 0.5);
        for (var j = 0; j < 4; j++) {
            let c = base + vec2f(f32(j & 1), f32(j >> 1));
            let h = cell_hash(c, fp.z, k * 7.3 + 2.0);
            if (h.z > share) { continue; }
            let r = length(q - (c + h.xy)) * s / footprint;
            if (r > 3.2) { continue; }
            let h2 = fract(h * vec3f(97.3, 61.7, 0.0) + vec3f(0.0, 0.0, h.x * 41.3 + h.y * 29.9));
            // They come on one after the other through the dusk.
            let on = smoothstep(h2.y * 0.75, h2.y * 0.75 + 0.25, night);
            let b = (0.35 + 2.6 * h2.x * h2.x * h2.x * h2.x) / 0.87;
            // Most of them of the district's own light, some white, a few red.
            var tint = city_tint(g.y, max(g.x, 0.45));
            if (h2.z > 0.86) { tint = mix(u.city2.rgb, vec3f(1.0), 0.25) * 0.9; }
            if (h2.z < 0.09) { tint = tint * vec3f(1.0, 0.35, 0.25); }
            out += tint * (weight * peak * b * on * exp(-r * r / (2.0 * sig * sig)));
        }
    }
    return out;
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

// ---------------------------------------------------------------- relief and matter, solid worlds
//
// The height fields read as a landscape at the size of a pixel and up: hollows see less of the
// sky, and what stands towards a low sun throws a soft shadow, longer as it sinks.

// Height at `p` (planet-fixed), planet radii, averaged over `size` radians.
fn height_over(p: vec3f, size: f32) -> f32 {
    let tc = 1.5708 / f32(textureDimensions(surface_tex).x);
    var h = textureSampleLevel(surface_tex, lin, p, max(log2(size / tc), 0.0)).w;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(p);
        if (pu.z > 0.0) {
            let tp = 2.0 * u.patch_c.w / f32(textureDimensions(patch_surface).x);
            h = mix(h, textureSampleLevel(patch_surface, lin, pu.xy, 0, max(log2(size / tp), 0.0)).w, pu.z);
        }
    }
    return h * u.planet.y;
}

// How much each colour of the land stands out from what is around it, a few pixels wide: more of
// it, and the ground reads crisp. Not along the shores, where it would draw a line. `a`: as read.
fn stands_out(d: vec3f, a: vec3f, footprint: f32) -> vec3f {
    let tc = 1.5708 / f32(textureDimensions(albedo_tex).x);
    let lod = max(log2(footprint / tc), 0.0) + 2.6;
    var c = textureSampleLevel(albedo_tex, lin, d, lod).rgb;
    var sea = textureSampleLevel(material_tex, lin, d, lod).r;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(d);
        if (pu.z > 0.0) {
            let tp = 2.0 * u.patch_c.w / f32(textureDimensions(patch_albedo).x);
            let lp = max(log2(footprint / tp), 0.0) + 2.6;
            c = mix(c, textureSampleLevel(patch_albedo, lin, pu.xy, 0, lp).rgb, pu.z);
            sea = mix(sea, textureSampleLevel(patch_material, lin, pu.xy, 0, lp).r, pu.z);
        }
    }
    let more = clamp((a - c) / max(c, vec3f(0.02)), vec3f(-0.40), vec3f(0.40));
    // (Lighter and darker more than of another hue: no confetti.)
    return 1.0 + 0.60 * mix(vec3f(dot(more, vec3f(0.30, 0.55, 0.15))), more, 0.35) * smoothstep(0.12, 0.0, sea);
}

// How open to the sky the point is (x), how much of the sun reaches it past the relief (y), and
// how rugged the land is around it (z). `lp`: the sun, planet-fixed.
fn relief_shade(d: vec3f, footprint: f32, lp: vec3f) -> vec3f {
    let s0 = max(footprint * 1.2, 1.0e-5);
    let h0 = height_over(d, s0);
    var shut = 0.0;
    var rough = 0.0;
    var s = s0 * 4.0;
    for (var i = 0; i < 4; i++) {
        let up = (height_over(d, s) - h0) / s;
        shut += clamp(up * 7.0, -0.25, 1.0);
        rough = max(rough, abs(up));
        s *= 3.0;
    }
    let ao = 1.0 / (1.0 + 0.75 * max(shut, 0.0)) * (1.0 + 0.10 * clamp(-shut, 0.0, 1.0));
    let c = dot(lp, d);
    var lit = 1.0;
    if (c > -0.03 && c < 0.75) {
        let side = lp - d * c;
        let sl = max(length(side), 1e-3);
        let tl = side / sl;
        let rise = max(c, 0.0) / sl;
        var t = s0 * 1.6;
        var shade = 0.0;
        for (var i = 0; i < 13; i++) {
            let up = 1.35 * (height_over(normalize(d + tl * t), t * 0.22) - h0) / t - t * 0.5;
            shade = max(shade, smoothstep(-0.01, 0.045 + 0.30 * rise, up - rise));
            t *= 1.42;
            if (t > 0.12) { break; }
        }
        lit = 1.0 - 0.92 * shade * smoothstep(0.75, 0.55, c);
    }
    return vec3f(ao, lit, clamp(rough * 9.0, 0.0, 1.0));
}

// What is left of the star's light, from its height over the horizon, once through the air: warm,
// then red, at the edge of the night. (As low_sun in composite.wgsl.)
fn dusk(mu: f32) -> vec3f {
    if (u.atm2.y < 0.5) { return vec3f(1.0); }
    let c = u.atm.xyz * u.atm.w * 0.15;
    let g = dot(c, vec3f(0.3, 0.4, 0.3));
    let blue = smoothstep(0.1, 0.6, (c.z - c.x) / max(c.z, 1e-6));
    let tau = mix(vec3f(0.45, 1.0, 1.75) * g, c, blue * 0.6) + u.atm2.x * u.atm.w * 0.06 * vec3f(0.5, 0.8, 1.15);
    let m = 1.0 / (max(mu, 0.0) + 0.055) - 0.95;
    return exp(-min(tau, vec3f(1.2)) * max(m, 0.0) * 0.8 * mix(1.0, 0.28, smoothstep(0.04, 0.30, (min(c.x, c.z) - c.y) / max(max(c.x, c.z), 1e-6))) * smoothstep(0.42, 0.04, mu));
}

@fragment
fn fs_main(in: VOut) -> @location(0) vec4f {
    let d = normalize(in.dir);
    var s = textureSample(surface_tex, lin, d);
    var a = textureSample(albedo_tex, lin, d);
    var m = textureSample(material_tex, lin, d);
    // Where the detail patch covers the planet, its finer fields replace the cube's.
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(d);
        let ps = textureSample(patch_surface, lin, pu.xy, 0);
        let pa = textureSample(patch_albedo, lin, pu.xy, 0);
        let pm = textureSample(patch_material, lin, pu.xy, 0);
        s = mix(s, ps, pu.z);
        a = mix(a, pa, pu.z);
        m = mix(m, pm, pu.z);
    }
    var liquid = m.r;
    var albedo = a.rgb;
    // Seasonal snow on the land and pack ice on the seas, as the simulated weather has them.
    var cover = seasonal_cover(d, s.w);
    // Snow settles on the roofs of a city but the streets are cleared: it never buries it.
    if (u.city.w > 0.0 && m.g > 0.0) {
        cover.x *= 0.09 * smoothstep(0.05, 0.25, dot(albedo, vec3f(0.333)));
    }
    if (cover.x + cover.y > 0.0) {
        let snow_col = vec3f(0.82, 0.85, 0.9);
        albedo = mix(albedo, snow_col, cover.x * (1.0 - liquid));
        albedo = mix(albedo, vec3f(0.72, 0.78, 0.84), cover.y * liquid);
        liquid = liquid * (1.0 - cover.y);
    }

    // A star shines by itself: black-body colour times the photosphere pattern, darker and
    // redder towards the limb (it is seen through cooler upper layers there).
    if (u.extra.y > 0.5) {
        let dw = to_world(d);
        let vv = normalize(u.cam.xyz - in.world);
        let mu = max(dot(dw, vv), 0.0);
        let t0 = u.thermal.x;
        // Local temperature: granule centres hotter, lanes and spots cooler; towards the limb
        // we see higher, cooler layers. Colour and brightness both follow it, the brightness
        // as T^4 (Stefan-Boltzmann): spots come out dark and red, granules white-hot.
        var tl = t0 * mix(0.6, 1.06, smoothstep(0.2, 1.05, a.r));
        // The granulation boils: cells brighten and fade as the simulation runs.
        let hrs = sim_hours();
        tl *= 1.0 + 0.035 * snoise(d * 140.0 + vec3f(hrs * 0.9, -hrs * 0.6, hrs * 0.7));
        // Flares: bright patches that flash up over active regions and fade within hours.
        let fl = events(d, hrs, 6, 1.0, 5.0, 0.55, 0.05, 11.0);
        tl *= 1.0 + 0.32 * fl.x * (0.6 + 0.4 * snoise(d * 60.0 + vec3f(hrs))) + 0.08 * fl.y;
        tl *= mix(0.72, 1.0, pow(mu, 0.35));
        let rel = tl / t0;
        let flux = rel * rel * rel * rel;
        // Inner glow: the disc brightens towards its centre, where we see deepest and hottest.
        let core = 1.0 + 0.35 * pow(mu, 2.0);
        return vec4f(blackbody(tl) * u.extra.w * flux * core, 1.0);
    }

    // Highest frequency this pixel can show; micro-detail octaves stop there (no shimmering).
    // Computed from distance and viewing angle rather than screen derivatives, which jump
    // along the mesh's cube edges.
    let dist = length(u.cam.xyz - in.world);
    let rot = u.ring_color.w;
    // World-space direction of this point, once the planet has turned.
    let dw = to_world(d);
    let incidence = max(abs(dot(dw, normalize(u.cam.xyz - in.world))), 0.2);
    let footprint = dist * u.screen.z / incidence;
    let pixel_freq = 0.35 / max(footprint, 1e-7);
    let land_oct = octaves_for(u.detail.x, pixel_freq, 2.1, 6.0);
    let wave_oct = octaves_for(u.detail.x * 2.5, pixel_freq, 2.2, 4.0);
    let detail_on = u.detail.z;

    let l = normalize(u.sun.xyz);
    let e = u.sun.w * u.sun_color.rgb * eclipse(in.world);
    let v = normalize(u.cam.xyz - in.world);
    var n = normalize(mix(normalize(s.xyz), d, liquid));
    // City worlds: blocks finer than the fields, and the shades of the relief.
    var crust = vec2f(1.0);
    let built = u.city.w > 0.0 && liquid < 0.5 && m.g > 0.0;
    if (built) {
        var tex = 1.5708 / f32(textureDimensions(material_tex).x);
        if (u.patch_t1.w > 0.5) {
            let pu = patch_uv(d);
            tex = mix(tex, 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x), pu.z);
        }
        albedo *= city_grain(d, footprint, tex);
        crust = crust_shade(d, footprint, to_planet(l));
    }

    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);

    var grain = 0.0;
    if (detail_on > 0.001 && !built) {
        let eps = 0.5 / pixel_freq;
        if (liquid < 0.5 && land_oct > 0.0) {
            let h0 = micro_height(d, land_oct);
            let hx = micro_height(normalize(d + t1 * eps), land_oct);
            let hy = micro_height(normalize(d + t2 * eps), land_oct);
            // Rough on broken ground, nearly smooth over plains, ice sheets and dunes: spread
            // evenly it wrapped the whole planet in one leather.
            let steep = smoothstep(0.02, 0.30, length(s.xyz - d));
            let some = mix(0.22, 1.15, steep) * mix(0.55, 1.35, smoothstep(-0.45, 0.45, snoise(d * 23.0 + u.seed.yzx) + 0.4 * snoise(d * 71.0)));
            let grad = vec2f(hx - h0, hy - h0) / eps * u.detail.y * detail_on * select(some, 1.0, u.city.w > 0.0);
            n = normalize(n - t1 * grad.x - t2 * grad.y);
            albedo *= 1.0 + 0.15 * h0 * detail_on;
            grain = h0 * detail_on;
        } else if (liquid >= 0.5 && wave_oct > 0.0) {
            let h0 = wave_height(d, wave_oct);
            let hx = wave_height(normalize(d + t1 * eps), wave_oct);
            let hy = wave_height(normalize(d + t2 * eps), wave_oct);
            let grad = vec2f(hx - h0, hy - h0) / eps * u.detail.w * detail_on;
            n = normalize(n - t1 * grad.x - t2 * grad.y);
        }
    }

    // Solid worlds without cities: matter and light of their own from here on.
    let wild = u.detail.z > 0.5 && u.city.w <= 0.0;
    let molten = u.planet.z > 0.0;
    if (wild && !molten && liquid > 0.0) {
        // From orbit the sea is smooth and dark: its waves only spread the glint. What tints it is
        // broad: currents, plankton, the wind.
        n = normalize(mix(n, d, 0.85 * liquid));
        let q = d * 5.0 + u.seed.zxy;
        let w = snoise(q) * 0.5;
        let tide = snoise(q * vec3f(2.3, 3.4, 2.3) + w) * 0.6 + snoise(q * vec3f(7.1, 10.3, 7.1) + w * 3.0) * 0.4;
        let deep = 1.0 - smoothstep(0.05, 0.22, dot(albedo, vec3f(0.30, 0.55, 0.15)));
        albedo *= mix(1.0, mix(0.9, 0.72, deep) * (1.0 + 0.16 * tide), liquid * (1.0 - cover.y));
    }

    if (wild && liquid < 0.5) {
        albedo *= mix(stands_out(d, a.rgb, footprint), vec3f(1.0), max(cover.x, liquid));
        // Minerals: what stands up is washed and pale, dust and iron lie in the hollows; on ice
        // the hollows are blue.
        let lo = min(albedo.r, min(albedo.g, albedo.b));
        let icy = smoothstep(0.38, 0.62, lo);
        let g = clamp(grain, -0.8, 0.8);
        albedo *= mix(vec3f(1.0) + g * vec3f(0.16, 0.21, 0.27), vec3f(1.0) + min(g, 0.25) * vec3f(0.34, 0.17, 0.06), icy);
    }

    // Seas of lava carry a skin of plates, which drift: the melt shows between them where it is hot,
    // rough and dark basalt where it has set.
    var skin = 0.0;
    if (molten && liquid > 0.02) {
        let w0 = snoise(d * 31.0 + u.seed.zxy);
        let bent = d + 0.0032 * vec3f(snoise(d * 90.0), snoise(d * 90.0 + vec3f(7.3)), snoise(d * 90.0 + vec3f(3.1)));
        var size = 48.0;
        for (var i = 0; i < 4; i++) {
            let k = smoothstep(0.30, 0.10, footprint * size);
            if (k <= 0.0) { break; }
            let f = vor(bent * size + u.seed.xyz + vec3f(sim_hours() * 0.004 * f32(i + 1)));
            skin += k * (0.42 - 0.09 * f32(i)) * (smoothstep(0.02, 0.30, f.y - f.x) - 0.5 + 0.5 * (0.45 - f.x));
            size *= 2.7;
        }
        let cold = 1.0 - smoothstep(0.05, 0.35, m.g);
        albedo *= mix(1.0, clamp(1.0 + 0.55 * skin + 0.22 * w0, 0.35, 1.6), liquid * cold);
        skin *= liquid;
    }

    // Normals of the flattened ellipsoid: (x, y / b, z) for a point (x, b y, z).
    if (u.atm2.w > 0.0) {
        n = normalize(vec3f(n.x, n.y / (1.0 - u.atm2.w), n.z));
    }
    n = to_world(n);
    // The great ranges, too small from here for the normals of the fields.
    let ranges = ranges_at(d, to_planet(l), footprint);
    if (liquid < 0.5) {
        n = normalize(n - to_world(ranges.slope));
        let grey = dot(albedo, vec3f(0.30, 0.55, 0.15));
        albedo = mix(albedo, grey * vec3f(1.34, 1.24, 1.14), 0.42 * ranges.bare * (1.0 - smoothstep(0.35, 0.6, grey)));
        albedo *= ranges.tone;
    }

    // Geometric terminator keeps bumps from lighting the night side.
    let day = smoothstep(-0.08, 0.12, dot(dw, l));
    var shadow = 1.0;
    if (u.cloud.y > 0.0) {
        let p = dw * (1.0 + u.cloud.w) + l * u.cloud.w * 1.5;
        var pn = to_planet(normalize(p));
        var soft_ = 0.0;
        if (wild) {
            // Where the way to the sun meets the deck: far off under a low sun, and blurred.
            let way = ray_sphere(dw, l, 1.0 + u.cloud.w).y;
            pn = to_planet(normalize(dw + l * min(way, 0.16)));
            soft_ = 1.0 + smoothstep(0.02, 0.14, way);
        }
        let over_ = combed(pn, cloud_density(pn, weather_lod(footprint) + soft_));
        shadow = 1.0 - 0.7 * u.cloud.y * select(over_, smoothstep(0.02, 0.85, over_) * 1.15, wild);
    }
    // Giants: the upper deck shades the bands below it, offset towards the star.
    if (u.seed.w > 0.0 && u.detail.z < 0.5) {
        let p = dw * 1.006 + l * 0.014;
        shadow *= 1.0 - 0.55 * gas_deck(to_planet(normalize(p)));
    }
    // Shadow cast by the rings.
    let rh = ring_hit(in.world, l);
    if (rh.x > 0.0) {
        shadow *= 1.0 - ring_density(rh.y);
    }
    var open_sky = 1.0;
    var lit_by = ranges.lit;
    var sun_c = vec3f(1.0);
    if (wild) {
        let r = relief_shade(d, footprint, to_planet(l));
        open_sky = mix(r.x, 1.0, liquid);
        lit_by = min(lit_by, r.y);
        sun_c = dusk(dot(dw, l));
    }
    shadow *= crust.y * mix(lit_by, 1.0, liquid);
    let ndl = max(dot(n, l), 0.0);

    var col = albedo / PI * e * ndl * day * shadow;
    if (wild) {
        col *= sun_c * mix(1.0, open_sky, 0.55);
        let ndv = max(dot(n, v), 0.0);
        let airless = u.atm2.y < 0.5;
        // Dust with no air over it sends light back evenly: its disc hardly darkens to the edge.
        if (airless) { col *= mix(1.0, clamp(1.7 / (ndl + ndv + 0.25), 0.6, 1.6), 0.45 * (1.0 - liquid)); }
        if (!airless) {
            // The sky fills the shadows, less down the valleys.
            let c = u.atm.xyz * u.atm.w;
            let sky = mix(vec3f(dot(c, vec3f(0.3, 0.4, 0.3))), c, 0.75);
            col += albedo / PI * e * min(sky, vec3f(1.2)) * 0.050 * open_sky * smoothstep(-0.12, 0.45, dot(dw, l)) * mix(1.0, shadow, 0.35);
        }
        if (liquid < 0.99 && !molten) {
            // Matter: ice and old snow glaze under the sun, rock and gravel hardly, sand less.
            let lo = min(albedo.r, min(albedo.g, albedo.b));
            let icy = smoothstep(0.38, 0.66, lo);
            let blue_ice = icy * smoothstep(0.0, 0.10, albedo.b - albedo.r);
            let rough = mix(0.66, mix(0.58, 0.44, blue_ice), icy);
            let spec = ggx_specular(n, v, l, rough, mix(0.030, 0.034, icy));
            col += (1.0 - liquid) * spec * e * sun_c * ndl * day * shadow * open_sky * mix(0.55, 1.0, icy);
        }
    }
    let around_ = tuned(dot(dw, l));
    if (built) {
        // Down in the canyons the walls hide the sky, and take their share of the sun's light too.
        col *= mix(1.0, crust.x, 0.6);
        col += albedo / PI * e * vec3f(0.055, 0.066, 0.085) * around_ * crust.x * day * smoothstep(-0.1, 0.5, dot(dw, l));
    }
    // Faint fill light so the night side is not pure black.
    col += albedo * 0.0015 * u.sun.w * around_;
    // (More of it when asked for by hand.)
    col += albedo * e * max(around_ - 1.0, 0.0) * 0.003;
    // The light of the planet a moon goes round, seas glinting under it.
    if (u.shine_color.w > 0.5) {
        let sl = u.shine.xyz;
        // As by day, bumps do not catch it past its own horizon.
        let open = smoothstep(-u.shine.w - 0.02, u.shine.w + 0.1, dot(dw, sl));
        col += albedo / PI * planetshine(n) * open;
        if (liquid > 0.0 && u.detail.z > 0.5) {
            var rough = max(u.planet.w, sqrt(u.shine.w) * 0.6);
            // A second sun glints as sharply as the first when it is as bright; a far one's
            // light, softened to show at night, spreads on the swell instead of burning a dot.
            if (u.shine_color.w > 1.5) { rough = max(rough, mix(0.42, u.planet.w, clamp(dot(u.shine_color.rgb, vec3f(0.2126, 0.7152, 0.0722)), 0.0, 1.0))); }
            let spec = ggx_specular(n, v, sl, rough, 0.02);
            col += liquid * spec * planetshine(n) * open;
        }
    }

    // Cities: glass and metal roofs give the built land a broad, soft sheen around the glint.
    if (u.city.w > 0.0 && liquid < 0.5 && m.g > 0.0) {
        let spec = ggx_specular(n, v, l, 0.42, 0.04);
        col += spec * e * ndl * day * shadow * crust.x * 0.16 * smoothstep(0.0, 0.05, m.g) * (1.0 - liquid);
    }
    // Giants are flagged liquid (smooth shading) but have no sea to glint.
    if (liquid > 0.0 && u.detail.z > 0.5) {
        if (u.planet.z > 0.0) {
            let spec = ggx_specular(n, v, l, u.planet.w, 0.02);
            col += liquid * spec * e * ndl * day * shadow;
        } else {
            // A sea: the sun spread by the waves, and the sky it mirrors towards the edge.
            col += liquid * sea_glint(n, v, l, d, footprint) * e * day * shadow * sun_c;
            // The far slopes of the swell carry it on, faint, over half a sea.
            if (wild) { col += liquid * ggx_specular(n, v, l, 0.62, 0.02) * e * ndl * day * shadow * sun_c * 0.8; }
            let rim = 0.98 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0) * 0.45;
            let sky = u.atm.xyz / max(max(u.atm.x, u.atm.y), max(u.atm.z, 1e-3));
            col += liquid * rim * e * ndl * day * shadow * mix(vec3f(0.6), sky, 0.7) * 0.10 * min(u.atm2.y, 1.0);
        }
    }
    // Giants: limb darkening. Light leaving near the edge crosses more of the upper haze,
    // which is what makes a giant read as a deep ball of gas rather than a painted sphere.
    if (u.detail.z < 0.5) {
        let mu = max(dot(n, v), 0.0);
        col *= mix(0.45, 1.0, pow(mu, 0.4));
    }
    // Emission. Hot giants and brown dwarfs: heat rising from the interior, brightest where
    // the clouds open onto deep, hot layers (belts, gaps), coloured by the temperature there
    // and tinted by the bands. Lava seas and cracks: their own colour.
    if (u.detail.z < 0.5 && u.thermal.y > 0.0) {
        let open = clamp((1.0 - m.a) * 0.7 + (1.0 - m.b) * 0.6, 0.0, 1.0);
        let tl = u.thermal.x * mix(0.82, 1.15, open);
        let rel = tl / u.thermal.x;
        // Tinted by the bands (the magenta of brown dwarfs), dim where the clouds are thick.
        let tint = mix(vec3f(1.0), albedo / max(max(albedo.r, albedo.g), max(albedo.b, 1e-3)), 0.6);
        col += blackbody(tl) * tint * u.thermal.y * rel * rel * rel * rel * (0.08 + 0.7 * open * open);
    } else if (u.planet.z > 0.0) {
        // Molten worlds: the material holds a heat (0..1); it shines as a black body, dull red
        // through warm crust, orange to yellow-white in fresh lava. Light-years from a flat
        // painted orange: the colour follows the temperature everywhere.
        // Live lava: the crust churns and cracks open, and eruptions pour fresh flows out of new
        // vents, white-hot at first and darkening as they cool.
        let hrs = sim_hours();
        let churn = snoise(d * 45.0 + vec3f(hrs * 0.05, hrs * 0.03, -hrs * 0.04));
        let er = events(d, hrs, 8, 6.0, 30.0, 0.7, 0.014, 3.0);
        var flow = 0.0;
        if (er.y > 0.001) {
            // Fresh lava runs in fingers and braided channels, not a round pool.
            let q = d * 160.0 + u.seed.xyz;
            let fingers = snoise(q) * 0.6 + snoise(q * 2.3 + vec3f(4.1)) * 0.3 + snoise(q * 5.1) * 0.1;
            flow = er.x * smoothstep(-0.25, 0.35, fingers + er.x * 0.6 - 0.3);
        }
        let heat = clamp(m.g * (1.0 + 0.25 * churn) * (1.0 - 0.62 * smoothstep(-0.15, 0.40, skin)) + flow, 0.0, 1.0);
        let tk = mix(0.5, 1.0, heat) * u.thermal.x;
        col += blackbody(tk) * u.planet.z * pow(heat, 2.4) * 1.8;
        col += blackbody(u.thermal.x * 0.75) * u.planet.z * er.y * 0.25;
        // Light of the lava scattered by fumes and thrown on the ground around it: a broad,
        // soft red glow over active regions.
        // Its reach is a few pixels on screen: from afar it spans whole regions, up close it
        // hugs each vein instead of drowning the detail in a red fog.
        let texel_rad = 1.5708 / f32(textureDimensions(material_tex).x);
        let glow_mip = clamp(log2(footprint / texel_rad) + 3.5, 1.0, 5.0);
        var wide = textureSampleLevel(material_tex, lin, d, glow_mip).g;
        // Up close the cube is far coarser than the pixels: inside the detail patch the halo
        // is read from the patch's own fields, at the matching scale.
        if (u.patch_t1.w > 0.5) {
            let pu = patch_uv(d);
            let ptex = 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x);
            let pmip = clamp(log2(footprint / ptex) + 3.5, 0.0, 6.0);
            let pw = textureSampleLevel(patch_material, lin, pu.xy, 0, pmip).g;
            wide = mix(wide, pw, pu.z);
        }
        col += blackbody(u.thermal.x * 0.72) * u.planet.z * wide * wide * 0.3;
    } else if (u.city.w > 0.0) {
        // City lights. Off by day (drowned by the sun anyway), they come on through the dusk;
        // or the neons stay on by day, as strong as the setting asks (city2.w, a share of
        // the night's). Their colour was baked with the city: ember along the avenues, white in
        // the hearts of the cities, each world its own blend.
        let night = max(1.0 - smoothstep(-0.16, 0.14, dot(dw, l)), u.city2.w);
        if (night > 0.0) {
            let lum = u.city.w * u.sun.w;
            // Sparks, over the dimmer light the streets throw on the walls.
            col += city_sparks(d, footprint, night) * lum * 0.075 * mix(0.22, 1.0, smoothstep(0.2, 0.65, incidence));
            col += city_tint(m.a, m.g) * m.g * lum * night * 0.075 * 0.10;
            // Light scattered in the air above the city: a soft halo a few pixels wide, so the
            // lit districts glow instead of looking painted on.
            let wide = light_at(d, footprint * 9.0);
            let far = light_at(d, footprint * 40.0);
            col += (city_tint(wide.y, wide.x) * wide.x * 0.006 + city_tint(far.y, far.x * 0.4) * far.x * 0.003) * lum * night;
        }
    } else if (u.bio.w > 0.0) {
        // Bioluminescence: cold light of life (fungal mats, mycelium, plankton). It is
        // drowned out by daylight, and the organisms light up mostly at night anyway; it
        // breathes slowly, in waves running across the colonies.
        let night = 1.0 - 0.85 * smoothstep(-0.12, 0.2, dot(dw, l));
        let pulse = 0.75 + 0.25 * sin(u.cam.w * 0.9 + snoise(d * 4.0) * 6.0 + snoise(d * 31.0) * 1.5);
        let tint = mix(u.bio.rgb, u.bio2.rgb, liquid);
        let lum = u.bio.w * night * u.sun.w;
        col += tint * m.g * lum * pulse * 0.09;
        // Its light scattered in the haze and the canopy around: a soft halo a few pixels
        // wide, so the glowing regions shine instead of looking painted on.
        let texel_rad = 1.5708 / f32(textureDimensions(material_tex).x);
        let glow_mip = clamp(log2(footprint / texel_rad) + 3.0, 1.0, 6.0);
        var wide = textureSampleLevel(material_tex, lin, d, glow_mip);
        if (u.patch_t1.w > 0.5) {
            let pu = patch_uv(d);
            let ptex = 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x);
            let pmip = clamp(log2(footprint / ptex) + 3.0, 0.0, 6.0);
            wide = mix(wide, textureSampleLevel(patch_material, lin, pu.xy, 0, pmip), pu.z);
        }
        col += mix(u.bio.rgb, u.bio2.rgb, wide.r) * wide.g * lum * pulse * 0.05;
    } else {
        col += albedo * m.g;
    }
    // Volcanic worlds without seas of lava: now and then a volcano erupts on the land, a
    // glowing vent and flows that shine through the night, under a lit plume of ash.
    if (u.axis.w > 0.0 && u.planet.z <= 0.0 && liquid < 0.5) {
        let er = events(d, sim_hours(), 6, 8.0, 40.0, u.axis.w, 0.008, 5.0);
        if (er.y > 0.001) {
            let lobes = 0.6 + 0.4 * snoise(d * 400.0 + u.seed.zxy);
            let hot = blackbody(1250.0) * (er.x * lobes * 2.5 + er.y * 0.12);
            col += hot * u.sun.w * 0.012;
            // The ash plume dims the ground around the vent by day.
            col *= 1.0 - 0.35 * er.y;
        }
    }
    return vec4f(col, 1.0);
}
