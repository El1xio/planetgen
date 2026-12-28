// The floor of the city, 90 metres under its deck: the bottom of the canyons, all pipes, ducts and
// lamps; and the whole of the town once it is too far away to be drawn building by building.

fn tile_lit(layer: i32, uv: vec2f, dx: vec2f, dy: vec2f, size: f32) -> array<vec4f, 2> {
    return array<vec4f, 2>(textureSampleGrad(walls, soft, uv / size, layer, dx / size, dy / size), textureSampleGrad(slopes, soft, uv / size, layer, dx / size, dy / size));
}

// The town from far above: the mean of its roofs, its walls and the dark between them, broken up as
// megablocks are for as long as a pixel can tell, in the colours of the quarters from orbit.
fn town_from_afar(q: vec2f, n: vec3f, soil: Soil, L: Light, lit: f32, fp: f32) -> vec3f {
    let on = lattice(q);
    let uv = vec2f(on.x + 0.37 * on.y, on.z - 0.41 * on.y);
    let blocks = textureSampleLevel(looks, soft, uv / 1024.0, 8, max(log2(fp), 0.0));
    let wide = textureSampleLevel(looks, soft, uv.yx / 8192.0, 8, max(log2(fp / 8.0), 0.0));
    let show = smoothstep(90.0, 30.0, fp);
    var roof = mix(G.rock.rgb, G.beach.rgb, 0.14 + 0.25 * wide.a * wide.a);
    roof = mix(dot(roof, vec3f(0.30, 0.55, 0.15)) * vec3f(1.10, 1.0, 0.85), roof, 0.42);
    let dark = mix(G.beach.rgb, vec3f(dot(G.beach.rgb, vec3f(0.33))), 0.3);
    roof = mix(roof, dark, 0.20) * (0.72 + 0.55 * wide.r);
    let gap = mix(0.24, smoothstep(0.52, 0.30, blocks.b), show * 0.8);
    // Its map, where there is one: the same streets as from close by.
    let d = dir_at(q);
    let seen = mapped(d, fp);
    let day = L.sun / PI * lit * max(dot(n, G.sun.xyz), 0.0);
    // (Walls and roofs shade one another, the more the lower the sun.)
    let stand = mix(0.42, 0.74, smoothstep(0.1, 0.8, G.sun.y));
    let sky_ = around(n, L);
    let tone = 1.0 + 0.7 * (blocks.r - 0.5) * show;
    let afar = roof * tone * (day * stand + sky_ * 0.60) * (1.0 - gap) + dark * 0.35 * (day * 0.12 + sky_ * 0.16) * gap;
    if (seen.there <= 0.0) { return afar; }
    return mix(afar, seen.colour * province(d) * (day * stand + sky_ * 0.60), seen.there);
}

// The country between the towns, on the worlds that kept some.
fn wild(q: vec2f, n0: vec3f, soil: Soil, L: Light, sun_in: f32, fp: f32) -> vec3f {
    let lp = lattice(q);
    let green = smoothstep(-0.03, 0.03, soil.albedo.g - soil.albedo.r);
    lay_matter(place(q, 0.0));
    let snow = seasonal_cover(dir_at(q), 0.0).x;
    let w256 = wave_at(lp + 31.0, 256.0).x;
    let w64 = wave_at(lp, 64.0).x;
    let w16 = wave_at(lp + 5.0, 16.0) * smoothstep(12.0, 4.0, fp);
    let mott = 0.30 * w256 + 0.40 * w64 + 0.30 * w16.x;
    // What the fields hold there is pale: grass and scrub grow over it, bare between them.
    var alb = mix(soil.albedo * 0.80, mix(G.wood.rgb, G.dry.rgb, 0.45 + 0.8 * w256) * 0.85, 0.35 + 0.35 * green);
    alb *= 1.0 + 0.9 * mott;
    // Copses: crowns, lit on one side, dark at the foot.
    let copse = smoothstep(0.02, 0.16, w256 + 0.55 * w64 + 0.35 * w16.x - 0.16 + 0.20 * green);
    let c8 = wave_at(lp + 13.0, 8.0) * smoothstep(5.0, 1.6, fp);
    let crowns = clamp(1.0 + 1.5 * c8.x + 0.7 * w16.x, 0.35, 1.8);
    let m = dressed(alb, lp, n0, vec4f(0.0, 0.45 + 0.45 * green, 0.10, 0.10), 0.0, 0.0, snow, to_fixed(dpdx_rel), to_fixed(dpdy_rel), fp);
    let on = smoothstep(14.0, 4.0, fp);
    alb = mix(alb, m.alb, on);
    alb = mix(alb, G.wood.rgb * 0.42 * crowns, copse * 0.9);
    alb = mix(alb, vec3f(0.80, 0.84, 0.89), snow * (1.0 - 0.6 * copse));
    let g3 = m.g - to_fixed(n0) * dot(m.g, to_fixed(n0));
    let lean = g3 * 0.8 * on * (1.0 - copse) + (c8.yzw * 0.55 + w16.yzw * 0.30) * copse;
    let n = normalize(n0 - vec3f(dot(lean, G.t1.xyz), 0.0, dot(lean, G.t2.xyz)));
    let open = mix(mix(1.0, m.open, on), 0.62, copse);
    // (By night no lamp reaches it: darker than the town, not paler.)
    let dark = mix(0.45, 1.0, smoothstep(-0.12, 0.10, G.sun.y));
    return alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sun_in * mix(1.0, open, 0.5) + alb * around(n, L) * open * dark;
}

// The sun on the ground there. (None comes down to the bottom of its streets; and from kilometres off
// what stands in its way is but a share of a pixel.)
fn town_sun(cs: f32, q: vec2f, p: vec3f, up_l: vec3f, high: f32, fp: f32, near: f32) -> f32 {
    if (high - locate(p).z > 300.0) { return 0.0; }
    if (fp > 6.0) { return cs; }
    return cs * mix(1.0, relief_shade(place(q, high + 4.0), fp), near) * tree_shade(p, up_l);
}

fn street_ground(q: vec2f, p: vec3f, rel: vec3f, n0: vec3f, soil: Soil, L0: Light, sun_in: f32, fp: f32) -> vec3f {
    // (As city_light in ground_city_tones.wgsl.)
    let L = Light(L0.sun * mix(vec3f(1.10, 1.0, 0.85), vec3f(1.38, 0.86, 0.46), smoothstep(0.42, 0.05, G.sun.y)), mix(L0.sky, dot(L0.sky, vec3f(0.30, 0.45, 0.25)) * vec3f(0.89, 1.0, 1.15), 0.85));
    mist_at = turned / 6.2831853;
    let a = cell_at(q);
    let side = cell_side();
    let s = to_street(a) * side;
    let night = city_night();
    let dist = length(rel);
    // (Where ground_city_sow.wgsl lets its crust sink into its map: 34 kilometres off.)
    // (How far under the deck: the ground itself lies out of sight.)
    let at_h = locate(p).z;
    let deep = max(macro_height(q) + 90.0 - at_h, 0.0);
    let beyond = max(smoothstep(27000.0, 33000.0, distance(q, G.eye.xz)), select(1.0, 0.0, G.beach.w > 50.0));
    let town = built_at(q, 0.5);
    if (town < 0.02) { return wild(q, n0, soil, L, sun_in, fp); }
    var col = vec3f(0.0);
    // (Down a street seen from kilometres away there is but the mist: as in house_afar.)
    let misty = deep > 400.0 && dist > 7000.0;
    if (misty) {
        let tau = mist_to(deep) * min(dist / max(deep + G.eye.w, 1.0), 6.0);
        col = (L.sky * 0.050 * exp(-deep / 460.0) + ember_at(deep) * lower_lights() * 0.0006) * (1.0 - exp(-tau));
    }
    if (beyond < 1.0 && !misty) {
        // Where the point lies on the lattice of the city, metres: it runs along the streets.
        let at = (vec2f(a.cell % 4096) + a.f) * 7.0;
        let ax = normalize(vec2f(G.lot_a.x, G.lot_a.y) / G.lot_c.z + vec2f(1e-9, 0.0));
        let az = normalize(vec2f(G.lot_b.x, G.lot_b.y) / G.lot_c.z + vec2f(0.0, 1e-9));
        let hx = vec2f(dot(dpdx_rel, vec3f(1.0, 0.0, 0.0)), dot(dpdx_rel, vec3f(0.0, 0.0, 1.0)));
        let hy = vec2f(dot(dpdy_rel, vec3f(1.0, 0.0, 0.0)), dot(dpdy_rel, vec3f(0.0, 0.0, 1.0)));
        let dx = vec2f(dot(hx, ax), dot(hx, az));
        let dy = vec2f(dot(hy, ax), dot(hy, az));
        // Along the middle of each street a trench of pipes, on both sides plates and plant.
        let across = min(s.x, s.y);
        let trench = 1.0 - smoothstep(2.6 - 0.5 * fp, 2.8 + 0.5 * fp, across);
        let m = tile_lit(8, at + 3.0, dx, dy, 16.0);
        let w = tile_lit(9, at.yx + 7.0, dx.yx, dy.yx, 32.0);
        var t = w[0];
        var u_ = w[1];
        if (trench > 0.5) { t = m[0]; u_ = m[1]; }
        let lean = (u_.rg - 0.5) * 2.0;
        let g = select(ax * lean.y + az * lean.x, ax * lean.x + az * lean.y, trench > 0.5);
        let n = normalize(n0 + vec3f(g.x, 0.0, g.y));
        let dark = mix(G.beach.rgb, vec3f(dot(G.beach.rgb, vec3f(0.33))), 0.3);
        var alb = mix(dark, G.rock.rgb, 0.16) * 0.62 * (0.36 + 1.28 * t.r) * mix(1.0, 0.7, trench);
        let snow = seasonal_cover(dir_at(q), 0.0).x * 0.35;
        alb = mix(alb, vec3f(0.72, 0.75, 0.80), clamp(snow, 0.0, 1.0));
        // Of the sky, a strip.
        let open = t.g * 0.13;
        col = alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sun_in + alb * around(n, L) * open;
        // Wet: the strip of sky in it, and the lamps.
        let v = -rel / max(dist, 1e-3);
        let nv = clamp(dot(n, v), 0.0, 1.0);
        let f = 0.03 + 0.35 * pow(1.0 - nv, 5.0) * (1.0 - t.b);
        let strip = sky_towards(vec3f(0.0, 1.0, 0.0), L);
        col += dot(strip, vec3f(0.33)) * vec3f(0.86, 1.0, 1.16) * f * 0.12 * t.g;
        // Mist lies down there: what little light comes in, it holds.
        let mist = 0.35 * smoothstep(60.0, 900.0, dist);
        col = mix(col, mix(L.sky, L.sun * 0.030, 0.4) * 0.30, mist * 0.5);
        if (night > 0.0 || u.city2.w > 0.0) {
            // Lamps on both sides, a string of small ones down the trench, slots of neon.
            let along = select(s.x, s.y, s.x < s.y);
            let k = (fract(along / 24.0) - 0.5) * 24.0;
            let d2 = k * k + (across - 5.5) * (across - 5.5);
            let pool = mix(20.0 / (20.0 + d2) * exp(-d2 / 150.0), 0.16, smoothstep(5.0, 16.0, fp));
            let h = lot_hash(vec2<i32>(a.cell.x >> 4u, a.cell.y >> 4u) + vec2<i32>(select(0, 9000, s.x < s.y)), 733u);
            let ember = mix(u.city.rgb, vec3f(1.0, 0.52, 0.20), 0.55);
            let hue = select(ember, u.city2.rgb, h.x > 0.80);
            col += alb * hue * (pool * 1.6 + 0.12) * night * 0.07 * (0.4 + 1.2 * h.y);
            col += mix(hue, lamp_hue(u_.a), 0.5) * t.a * night * 0.20;
            let bead = exp(-(across * across) / (0.02 + fp * fp)) * exp(-pow((fract(along / 6.0) - 0.5) * 6.0, 2.0) / (0.03 + fp * fp));
            col += hue * bead * night * 0.35 * smoothstep(6.0, 1.5, fp);
            col += hue * mist * night * 0.006;
        }
    }
    if (!misty) { col = abyss_air(col * smoothstep(900.0, 200.0, deep), rel, dist, deep, L); }
    if (beyond > 0.0) {
        let far = town_from_afar(q, n0, soil, L, sun_in, fp);
        col = mix(col, far, beyond);
    }
    if (town < 0.98) { 
        // (Where the ground falls away into the depths of the town, it is a wall of the town.)
        col = mix(wild(q, n0, soil, L, sun_in, fp), col, max(smoothstep(0.35, 0.65, town), smoothstep(94.0, 108.0, deep)));
    }
    return col;
}

fn lamp_hue(h: f32) -> vec3f { return select(mix(u.city.rgb, vec3f(1.0, 0.8, 0.55), 0.4), u.city2.rgb, h > 0.7); }
