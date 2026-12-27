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

// City worlds: gravel finer than any texel, drawn per pixel once the camera is closer than
// the generated fields hold. x: tone (mean 1), y: lights (mean 1). `tex` is a texel, radians.
fn city_grain(d: vec3f, footprint: f32, tex: f32) -> vec2f {
    var out = vec2f(1.0);
    // The sizes of the generated gravel, and finer: wherever the fields cannot hold one (out
    // of the detail patch, or closer than it), it is drawn here instead. From the third size of the generated gravel (the first the whole-planet fields cannot
    // hold), each varying around the tone it lies on with its mean kept at 1, as the generated
    // ones do: the look stays the same whether a size is drawn here or in the fields.
    var size = 0.00075;
    for (var k = 0; k < 6; k++) {
        // Only where the fields cannot hold this size and the pixels can.
        let v = smoothstep(2.0, 4.0, size / footprint) * smoothstep(3.0, 1.5, size / tex);
        if (v > 0.0) {
            let p = d / size + vec3f(f32(k) * 17.3);
            let c0 = floor(p);
            var f1 = 9.0;
            var f2 = 9.0;
            var id = vec3f(0.0);
            for (var j = 0; j < 27; j++) {
                let c = c0 + vec3f(f32(j % 3) - 1.0, f32((j / 3) % 3) - 1.0, f32(j / 9) - 1.0);
                let q = c + cyc_hash(c + vec3f(3.7, f32(k), 1.9));
                let dd = length(p - q);
                if (dd < f1) { f2 = f1; f1 = dd; id = cyc_hash(c * 1.31 + vec3f(f32(k) * 5.1)); } else if (dd < f2) { f2 = dd; }
            }
            // Crevices cover 0.276 of a cell on average.
            let crev = 1.0 - smoothstep(0.0, 0.16, f2 - f1);
            let deep = max(0.45 - 0.05 * f32(k), 0.3);
            let tone = mix(1.0, (0.62 + 0.7 * id.y * id.y) / 0.853, 0.4) * (1.0 - deep * crev) / (1.0 - deep * 0.276);
            let lit = select(0.25, 2.4, id.x > 0.7) / 0.895 * (1.0 - 0.8 * crev) / (1.0 - 0.8 * 0.276);
            let contrast = array<f32, 6>(0.65, 0.5, 0.4, 0.35, 0.3, 0.3)[k];
            out *= mix(vec2f(1.0), vec2f(tone, lit), v * vec2f(1.0, contrast));
        }
        size *= 0.37;
    }
    return out;
}

// ---------------------------------------------------------------- trenches
//
// City worlds: the megastructures (rings, their links, the hexagonal tiling) are trenches
// cut deep into the city, vertical walls down to a floor where the gold lies. The fields hold
// their depth (albedo alpha, 0..1 of u.city3.w); the view ray goes down into them, so that
// seen from above the floor shows, and seen at a slant the walls do, one lit by the sun and
// the other in shade, their storeys lit at night, the floor in the shadow of the wall.

struct TrenchHit {
    d: vec3f,     // where the ray meets the city (on the floor, a wall or the top)
    n: vec3f,     // the shading normal there
    wall: f32,    // 1 on a wall
    z: f32,       // depth there, 0..1
    lit: f32,     // 1 in the sun, less in the shadow of a wall
    on: f32,      // the windows of the wall's storeys lit at night
}

fn trench_at(p: vec3f) -> f32 {
    var t = textureSampleLevel(albedo_tex, lin, p, 0.0).a;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(p);
        if (pu.z > 0.0) { t = mix(t, textureSampleLevel(patch_albedo, lin, pu.xy, 0, 0.0).a, pu.z); }
    }
    return t;
}

fn trench_march(d0: vec3f, world: vec3f) -> TrenchHit {
    var h: TrenchHit;
    h.d = d0;
    h.n = d0;
    h.wall = 0.0;
    h.z = 0.0;
    h.lit = 1.0;
    h.on = 0.0;
    let D = u.city3.w;
    // The view ray, into the surface, in the planet's frame.
    let rd = to_planet(normalize(world - u.cam.xyz));
    let cosv = max(-dot(rd, d0), 0.08);
    let tang = rd + d0 * cosv;
    let reach = D / cosv * length(tang);
    // Nothing to do where no trench lies within the ray's reach.
    let texel = 1.5708 / f32(textureDimensions(albedo_tex).x);
    let lod = clamp(log2(max(reach, texel) / texel) + 1.0, 0.0, 12.0);
    if (textureSampleLevel(albedo_tex, lin, d0, lod).a < 0.0005 && trench_at(d0) < 0.0005) { return h; }
    // Down along the ray until it meets the city: the top, a wall or the floor.
    let N = 40;
    var lo = 0.0;
    var hi = D;
    for (var i = 0; i <= N; i++) {
        let z = D * f32(i) / f32(N);
        let p = normalize(d0 + tang * (z / cosv));
        if (z >= D * trench_at(p)) { hi = z; break; }
        lo = z;
    }
    for (var k = 0; k < 6; k++) {
        let mid = 0.5 * (lo + hi);
        let p = normalize(d0 + tang * (mid / cosv));
        if (mid >= D * trench_at(p)) { hi = mid; } else { lo = mid; }
    }
    let z = hi;
    let ph = normalize(d0 + tang * (z / cosv));
    h.d = ph;
    h.z = z / D;
    if (z <= D * 0.002) { return h; }
    // The normal of the dug surface: walls face the middle of their trench.
    var tx = texel;
    if (u.patch_t1.w > 0.5) {
        let pu = patch_uv(ph);
        tx = mix(tx, 2.0 * u.patch_c.w / f32(textureDimensions(patch_albedo).x), pu.z);
    }
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(ph.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, ph));
    let t2 = cross(ph, t1);
    let eps = tx * 1.5;
    let H0 = D * trench_at(ph);
    let gx = (D * trench_at(normalize(ph + t1 * eps)) - D * trench_at(normalize(ph - t1 * eps))) / (2.0 * eps);
    let gy = (D * trench_at(normalize(ph + t2 * eps)) - D * trench_at(normalize(ph - t2 * eps))) / (2.0 * eps);
    h.n = normalize(ph + t1 * gx + t2 * gy);
    h.wall = smoothstep(0.15, 0.55, 1.0 - dot(h.n, ph));
    // The shadow of the walls: up towards the sun, through the solid city?
    let lp = to_planet(normalize(u.sun.xyz));
    let cosl = dot(lp, ph);
    if (cosl > 0.01) {
        let tl = z / cosl;
        var blocked = 0.0;
        for (var j = 1; j <= 16; j++) {
            let t = tl * f32(j) / 16.0;
            let pt = normalize(ph + lp * t);
            let zt = z - cosl * t;
            if (zt > D * trench_at(pt) + D * 0.03) { blocked = 1.0; break; }
        }
        h.lit = 1.0 - 0.65 * blocked;
    }
    // Storeys down the walls, their windows lit here and there at night.
    let fl = z / (D / 16.0);
    let row = 1.0 - smoothstep(0.12, 0.3, abs(fract(fl) - 0.5));
    let win = cyc_hash(floor(ph * (0.35 / max(tx, 1e-7))) + vec3f(floor(fl) * 3.1, 7.0, 1.0)).x;
    h.on = h.wall * row * step(0.55, win) * (0.5 + win);
    return h;
}

@fragment
fn fs_main(in: VOut) -> @location(0) vec4f {
    var d = normalize(in.dir);
    // City worlds: the view ray goes down into the megastructures' trenches.
    var th: TrenchHit;
    th.d = d;
    th.n = d;
    th.lit = 1.0;
    if (u.city.w > 0.0 && u.city3.w > 0.0) {
        th = trench_march(d, in.world);
        d = th.d;
    }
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
        cover.x *= 0.5 * smoothstep(0.08, 0.3, dot(albedo, vec3f(0.333)));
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
    // In a trench: the walls stand up, grey concrete in storeys; deep down, less of the sky.
    if (th.z > 0.0) {
        let storey = 0.8 + 0.2 * step(0.2, fract(th.z * 16.0));
        let concrete = vec3f(dot(albedo, vec3f(0.333))) * vec3f(0.8, 0.76, 0.72) * 0.75 * storey;
        albedo = mix(albedo, concrete, th.wall);
        albedo *= mix(1.0, 0.85, th.z);
        n = normalize(mix(n, th.n, th.wall));
    }
    // City worlds: gravel finer than the fields, per pixel.
    var grain = vec2f(1.0);
    if (u.city.w > 0.0 && liquid < 0.5 && m.g > 0.0) {
        var tex = 1.5708 / f32(textureDimensions(material_tex).x);
        if (u.patch_t1.w > 0.5) {
            let pu = patch_uv(d);
            tex = mix(tex, 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x), pu.z);
        }
        grain = city_grain(d, footprint, tex);
        albedo *= grain.x;
    }

    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);

    if (detail_on > 0.001) {
        let eps = 0.5 / pixel_freq;
        if (liquid < 0.5 && land_oct > 0.0) {
            let h0 = micro_height(d, land_oct);
            let hx = micro_height(normalize(d + t1 * eps), land_oct);
            let hy = micro_height(normalize(d + t2 * eps), land_oct);
            let grad = vec2f(hx - h0, hy - h0) / eps * u.detail.y * detail_on;
            n = normalize(n - t1 * grad.x - t2 * grad.y);
            albedo *= 1.0 + 0.15 * h0 * detail_on;
        } else if (liquid >= 0.5 && wave_oct > 0.0) {
            let h0 = wave_height(d, wave_oct);
            let hx = wave_height(normalize(d + t1 * eps), wave_oct);
            let hy = wave_height(normalize(d + t2 * eps), wave_oct);
            let grad = vec2f(hx - h0, hy - h0) / eps * u.detail.w * detail_on;
            n = normalize(n - t1 * grad.x - t2 * grad.y);
        }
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
        shadow = 1.0 - 0.7 * u.cloud.y * cloud_density(to_planet(normalize(p)), weather_lod(footprint));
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
    shadow *= th.lit * mix(ranges.lit, 1.0, liquid);
    let ndl = max(dot(n, l), 0.0);

    var col = albedo / PI * e * ndl * day * shadow;
    // Faint fill light so the night side is not pure black.
    col += albedo * 0.0015 * u.sun.w;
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
        let spec = ggx_specular(n, v, l, 0.38, 0.04);
        col += spec * e * ndl * day * shadow * 0.35 * smoothstep(0.0, 0.05, m.g) * (1.0 - liquid);
    }
    // Giants are flagged liquid (smooth shading) but have no sea to glint.
    if (liquid > 0.0 && u.detail.z > 0.5) {
        if (u.planet.z > 0.0) {
            let spec = ggx_specular(n, v, l, u.planet.w, 0.02);
            col += liquid * spec * e * ndl * day * shadow;
        } else {
            // A sea: the sun spread by the waves, and the sky it mirrors towards the edge.
            col += liquid * sea_glint(n, v, l, d, footprint) * e * day * shadow;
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
        let heat = clamp(m.g * (1.0 + 0.25 * churn) + flow, 0.0, 1.0);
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
        // the night's). Their colour was baked with the city: sodium along the avenues and
        // corridors, cold white in the towers, each district its own blend.
        let night = max(1.0 - smoothstep(-0.1, 0.16, dot(dw, l)), u.city2.w);
        let lum = u.city.w * night * u.sun.w;
        col += city_tint(m.a, m.g * grain.y) * m.g * grain.y * lum * 0.075;
        // The storeys of the trenches' walls.
        col += city_tint(m.a, 1.0) * th.on * lum * 0.075 * 1.2;
        // Light scattered in the air above the city: a soft halo a few pixels wide, so the
        // lit districts glow instead of looking painted on.
        let texel_rad = 1.5708 / f32(textureDimensions(material_tex).x);
        let glow_mip = clamp(log2(footprint / texel_rad) + 2.5, 1.0, 6.0);
        var wide = textureSampleLevel(material_tex, lin, d, glow_mip);
        if (u.patch_t1.w > 0.5) {
            let pu = patch_uv(d);
            let ptex = 2.0 * u.patch_c.w / f32(textureDimensions(patch_material).x);
            let pmip = clamp(log2(footprint / ptex) + 2.5, 0.0, 6.0);
            wide = mix(wide, textureSampleLevel(patch_material, lin, pu.xy, 0, pmip), pu.z);
        }
        col += city_tint(wide.a, wide.g) * wide.g * lum * 0.035;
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
