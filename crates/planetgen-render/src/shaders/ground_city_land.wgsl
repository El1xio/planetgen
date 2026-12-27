// The streets, the squares and the parks.

fn stripe(x: f32, half_: f32, fp: f32) -> f32 { return clamp((half_ - abs(x)) / max(fp, 0.01) + 0.5, 0.0, 1.0); }

fn street_ground(q: vec2f, p: vec3f, rel: vec3f, n0: vec3f, soil: Soil, L: Light, sun_in: f32, fp: f32) -> vec3f {
    let a = cell_at(q);
    let side = cell_side();
    let s = to_street(a) * side;
    let near_ = min(s.x, s.y);
    let along = max(s.x, s.y);
    let kind = block_kind(block_of(a.cell));
    let lp = lattice(q);
    let road_w = 1.22 * side;
    let walk_w = 2.0 * side;
    let night = city_night();
    let edge = smoothstep(road_w - fp * 0.5 - 0.02, road_w + fp * 0.5 + 0.02, near_);
    let grain = fine_wave(3.0, 0.5).x * smoothstep(0.12, 0.03, fp);
    let worn = 0.5 * wave_at(lp, 16.0).x * smoothstep(8.0, 3.0, fp) + 0.5 * wave_at(lp + 9.0, 4.0).x * smoothstep(1.2, 0.4, fp);
    // The roadway: asphalt, mended here and there, polished where the wheels run.
    var road = vec3f(0.050, 0.051, 0.054) * (1.0 + 0.35 * worn + 0.30 * grain);
    let lanes = stripe(near_, 0.09, fp) * step(0.45, fract(along / 6.0)) + 0.8 * stripe(near_ - road_w + 0.45, 0.07, fp);
    let cross_ = step(road_w + 0.8, along) * step(along, road_w + 3.8) * smoothstep(-0.05, 0.05, abs(fract(near_ / 1.1) - 0.5) - 0.25);
    road = mix(road, vec3f(0.62, 0.61, 0.57), clamp(max(lanes * step(road_w + 5.0, along), cross_) * smoothstep(1.2, 0.3, fp), 0.0, 1.0) * (0.75 + 0.5 * worn));
    // Pavements of slabs, a kerb; squares of wider ones.
    let slab = select(0.9, 1.8, near_ > walk_w);
    let cut = abs(fract(vec2f(near_, along) / slab) - 0.5) * slab;
    let joint = smoothstep(0.03, 0.0, slab * 0.5 - max(cut.x, cut.y) - 0.5 * fp) * smoothstep(0.10, 0.03, fp);
    let one = lot_hash(vec2<i32>(floor(vec2f(near_, along) / slab)) + a.cell / BLOCK * 64, 77u);
    var walk = mix(vec3f(0.300, 0.292, 0.280), mix(G.rock.rgb, vec3f(0.30), 0.4), 0.45) * (1.0 + 0.16 * (one.x - 0.5) * smoothstep(0.6, 0.2, fp) + 0.25 * worn + 0.12 * grain) * (1.0 - 0.45 * joint);
    walk = mix(walk, vec3f(0.40, 0.39, 0.375), stripe(near_ - road_w - 0.12, 0.13, fp));
    var alb = mix(road, walk, edge);
    var n = n0;
    // Grit of the asphalt, grain of the stone.
    let tex = smoothstep(0.050, 0.012, fp);
    if (tex > 0.0) {
        lay_matter(place(q, 0.0));
        let up = vec3f(0.0, 1.0, 0.0);
        let w = facings(up);
        let m = matter(SOIL, w, 1.0, 0.010, to_fixed(dpdx_rel), to_fixed(dpdy_rel));
        alb *= mix(1.0, mix(0.35 + 0.65 * m.tone, 0.72 + 0.28 * m.tone, edge), tex);
        let g3 = m.g * mix(1.0, 0.35, edge);
        n = normalize(n - vec3f(dot(g3, G.t1.xyz), 0.0, dot(g3, G.t2.xyz)) * tex);
    }
    var open = 1.0;
    if (kind == 1 && near_ > walk_w) {
        // Lawns, and paths of beaten sand.
        let green = city_make(q).y;
        let lawn = city_lawn(lp) * 0.72;
        var base = mix(vec3f(0.330, 0.270, 0.190), lawn, smoothstep(0.2, 0.6, green));
        lay_matter(place(q, 0.0));
        let m = dressed(base, lp, n0, vec4f(0.0, green, 0.0, 0.0), 0.0, 0.0, 0.0, to_fixed(dpdx_rel), to_fixed(dpdy_rel), fp);
        alb = m.alb;
        let g3 = m.g - to_fixed(n) * dot(m.g, to_fixed(n));
        n = normalize(n - vec3f(dot(g3, G.t1.xyz), dot(g3, G.up.xyz), dot(g3, G.t2.xyz)) * 0.8);
        open = m.open;
    }
    // From high up the mean of all that, then what the fields hold.
    alb = mix(alb, mix(vec3f(0.105), G.rock.rgb, 0.25), smoothstep(6.0, 22.0, fp));
    let snow = seasonal_cover(dir_at(q), 0.0).x * select(0.35, 0.9, near_ > road_w);
    alb = mix(alb, vec3f(0.72, 0.75, 0.80), clamp(snow, 0.0, 1.0));
    // Between the houses only a strip of the sky is seen.
    let shut = mix(0.62, 1.0, smoothstep(walk_w, walk_w * 3.0, near_) * step(0.5, f32(kind)));
    var col = alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sun_in + alb * around(n, L) * shut * open;
    if (night > 0.0) {
        // Pools of light under the lamps, the glow of the windows on the pavement.
        let pitch = 4.0 * side;
        let k = (fract(along / pitch) - 0.5) * pitch;
        let d2 = k * k + (near_ - road_w - 0.4) * (near_ - road_w - 0.4);
        let pool = 26.0 / (26.0 + d2) * exp(-d2 / 260.0);
        let mean = 0.16;
        let lit = mix(pool, mean, smoothstep(3.0, 14.0, fp)) + 0.05;
        col += alb * mix(u.city.rgb, u.city2.rgb, 0.25) * lit * night * 0.060;
    }
    return col;
}
