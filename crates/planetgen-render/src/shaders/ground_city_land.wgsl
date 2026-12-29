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
    let sky_ = around(n, L) + town_fill(1.0) * city_night() * 1.6;
    let tone = 1.0 + 0.7 * (blocks.r - 0.5) * show;
    let afar = roof * tone * (day * stand + sky_ * 0.60) * (1.0 - gap) + dark * 0.35 * (day * 0.12 + sky_ * 0.16) * gap;
    // (Nothing but the dark where a cleft goes through.)
    let empty = 1.0 - 0.94 * cleft_at(q, fp);
    if (seen.there <= 0.0) { return afar * empty; }
    return empty * mix(afar, town_above(d, on, seen, fp) * (day * stand + sky_ * 0.60), seen.there);
}

// Snow on the ground there: the season's, and on the cold worlds what never melts (as old_frost in
// ground_city_tones.wgsl).
fn lying_snow(q: vec2f, lp: vec3f) -> f32 {
    let d = dir_at(q);
    let old = frost_world() * clamp(0.42 + 0.9 * abs(d.y) + 0.9 * (wave_at(lp + 57.0, 512.0).x + 0.6 * wave_at(lp + 5.0, 128.0).x), 0.0, 0.92);
    return max(seasonal_cover(d, 0.0).x, old);
}

// The land around the towns, parted as people part it: districts a kilometre wide, each with its own
// way, cut into strips; a track between two districts, hedges between the strips.
struct Plot { id: vec4f, p: vec2f, hedge: f32, track: f32 }
fn plot_at(on: vec2f) -> Plot {
    let c = floor(on / 1024.0);
    var best = 1e9;
    var next = 1e9;
    var id = vec2f(0.0);
    var to = vec2f(0.0);
    var to2 = vec2f(0.0);
    for (var k = 0; k < 9; k++) {
        let o = c + vec2f(f32(k % 3) - 1.0, f32(k / 3) - 1.0);
        let h = lot_hash(vec2<i32>(o) & vec2<i32>(31), 1201u);
        let e = (o + 0.15 + 0.7 * h.xy) * 1024.0 - on;
        let d = dot(e, e);
        if (d < best) { next = best; to2 = to; best = d; id = o; to = e; } else if (d < next) { next = d; to2 = e; }
    }
    let edge = abs(dot(0.5 * (to + to2), normalize(to2 - to + vec2f(1e-4))));
    let h = lot_hash(vec2<i32>(id) & vec2<i32>(31), 1213u);
    let turn = h.x * 3.14159;
    let p = vec2f(cos(turn) * to.x + sin(turn) * to.y, cos(turn) * to.y - sin(turn) * to.x) + 4096.0;
    // Long strips, unequal: each row begins at a place of its own.
    let long = 210.0 + 190.0 * h.y;
    let row = floor(p.x / long);
    let r1 = lot_hash(vec2<i32>(i32(row), i32(id.x) & 31) + vec2<i32>(0, (i32(id.y) & 31) * 64), 1217u);
    let wide = 46.0 + 70.0 * r1.x;
    let y = p.y + 300.0 * r1.y;
    let col = floor(y / wide);
    let own = lot_hash(vec2<i32>(i32(col), i32(row) + (i32(id.x) & 31) * 128 + (i32(id.y) & 31) * 8192), 1223u);
    let ex = (0.5 - abs(p.x / long - row - 0.5)) * long;
    let ey = (0.5 - abs(y / wide - col - 0.5)) * wide;
    return Plot(own, vec2f(p.x, y), min(ex, ey + 40.0 * step(own.w, 0.45)), edge);
}

// How high the woods stand there, metres: soft at their edge, crowns on top.
fn wood_high(lp: vec3f, fp: f32) -> f32 {
    let m = wave_at(lp + 31.0, 512.0).x + 0.50 * wave_at(lp + 77.0, 128.0).x + 0.16 * wave_at(lp + 5.0, 32.0).x;
    let on = smoothstep(0.13, 0.24, m);
    if (on <= 0.0) { return 0.0; }
    let c = wave_at(lp + 13.0, 16.0).x * smoothstep(9.0, 3.0, fp) + 0.6 * wave_at(lp + 9.0, 8.0).x * smoothstep(5.0, 1.6, fp);
    return on * (12.0 + 9.0 * c);
}

// Whether there may be a wood within a few hundred metres of there: its broadest shape alone.
fn wood_near(lp: vec3f) -> bool { return wave_at(lp + 31.0, 512.0).x > -0.16; }

// The country between the towns, on the worlds that kept some: meadows, straw, ploughed land, hedges,
// tracks, woods that stand up from it, bare rock where it breaks off. `rel`: from the eye.
fn wild(q: vec2f, n0: vec3f, soil: Soil, L: Light, sun_in: f32, fp: f32, rel: vec3f) -> vec3f {
    let lp = lattice(q);
    let w = abs(G.up.xyz);
    let on2 = select(select(lp.xy, lp.yz, w.x > w.z), lp.xz, w.y > max(w.x, w.z));
    let mesh = normalize(cross(dpdy_rel, dpdx_rel));
    let flat_ = smoothstep(0.62, 0.80, abs(mesh.y));
    let snow = lying_snow(q, lp);
    let w256 = wave_at(lp + 31.0, 256.0).x;
    let w64 = wave_at(lp, 64.0).x;
    let w16 = wave_at(lp + 5.0, 16.0) * smoothstep(12.0, 4.0, fp);
    let w4 = wave_at(lp + 3.0, 4.0) * smoothstep(3.0, 0.9, fp);
    // (By night no lamp reaches it: darker than the town, not paler.)
    let dark = mix(0.45, 1.0, smoothstep(-0.12, 0.10, G.sun.y));
    let dist = length(rel);
    var col = vec3f(0.0);
    if (flat_ > 0.0) {
        // Its greens are a little those of the world, never loud.
        let own = dot(G.wood.rgb, vec3f(0.33));
        let green = mix(vec3f(0.070, 0.077, 0.041), G.wood.rgb * 0.070 / max(own, 0.02), 0.12);
        let straw = mix(vec3f(0.205, 0.172, 0.098), G.dry.rgb * 0.150 / max(dot(G.dry.rgb, vec3f(0.33)), 0.02), 0.15);
        let bare = vec3f(0.105, 0.080, 0.057);
        var alb = mix(green * 1.25, straw * 0.70, smoothstep(-0.20, 0.45, w256 + 0.5 * w64 + 0.3 * w16.x + 0.3 * w4.x));
        var hedge = 0.0;
        var track = 0.0;
        let plots = smoothstep(26.0, 11.0, fp);
        var g = w16.yzw * 0.05 + w4.yzw * 0.06;
        // (Not all of it is farmed.)
        let farmed = smoothstep(-0.10, 0.02, wave_at(lp + 211.0, 1024.0).x + 0.25 * w256 + 0.06);
        if (plots > 0.0) {
            let f = plot_at(on2);
            var crop = mix(green * 1.05, green * vec3f(1.42, 1.28, 1.10), fract(f.id.y * 7.0));
            if (f.id.x > 0.40) { crop = straw * (0.75 + 0.45 * f.id.y); }
            if (f.id.x > 0.68) { crop = mix(green, straw, 0.35 + 0.4 * f.id.y); }
            if (f.id.x > 0.86) { crop = bare * (0.85 + 0.4 * f.id.y); }
            // Rows, and the wheels that went through them.
            let rows = sin(f.p.y * 2.0944) * smoothstep(1.2, 0.35, fp);
            let wheels = smoothstep(1.0, 0.4, abs(fract(f.p.y / 24.0) * 24.0 - 12.0)) * smoothstep(3.0, 1.0, fp);
            crop *= (1.0 + 0.14 * rows) * (1.0 - 0.25 * wheels) * (1.0 + 0.45 * w64 + 0.30 * w16.x + 0.30 * w4.x);
            alb = mix(alb, crop, farmed * plots);
            let ragged = 0.9 * w4.x + 1.2 * w16.x;
            hedge = smoothstep(2.6 + 0.6 * fp, 1.4 - 0.4 * fp, f.hedge + ragged) * step(f.id.z, 0.72) * min(4.0 / max(fp, 1.0), 1.0) * farmed * plots;
            track = smoothstep(3.4 + 0.6 * fp, 2.4 - 0.4 * fp, f.track + 0.4 * w4.x) * min(6.0 / max(fp, 1.0), 1.0) * plots;
        }
        // What the fields hold there still tells: paler land here, greener there.
        let held = soil.albedo / max(dot(soil.albedo, vec3f(0.33)), 0.02);
        alb *= mix(vec3f(1.0), held, 0.25) * clamp(0.75 + 1.4 * dot(soil.albedo, vec3f(0.33)), 0.8, 1.25);
        alb = mix(alb, vec3f(0.215, 0.185, 0.140) * (1.0 + 0.5 * w4.x), track);
        lay_matter(place(q, 0.0));
        let on = smoothstep(2.5, 0.5, fp) * (1.0 - track);
        var turf_open = 1.0;
        if (on > 0.0) {
            let m = dressed(alb, lp, n0, vec4f(0.0, 0.75, 0.05, 0.05), 0.0, 0.0, snow, to_fixed(dpdx_rel), to_fixed(dpdy_rel), fp);
            alb = mix(alb, m.alb, on);
            g = mix(g, m.g * 0.8, on);
            turf_open = m.open;
        }
        alb = mix(alb, green * 0.42 * (1.0 + 1.2 * w4.x), hedge);
        // (The dark at the foot of a hedge, away from the sun.)
        alb = mix(alb, vec3f(0.80, 0.84, 0.89), snow * (1.0 - 0.6 * hedge));
        // The woods, as high as they are: what stands between the point and the eye hides it.
        var wood = 0.0;
        var up_ = 0.0;
        let flat_v = max(length(rel.xz), 1e-3);
        let slope = max(-rel.y, 0.0) / flat_v;
        let back = -rel.xz / flat_v;
        let reach = min(21.0 / max(slope, 0.02), 340.0);
        let woody = wood_near(lp) || wood_near(lp + to_fixed(vec3f(back.x, 0.0, back.y)) * reach);
        for (var k = select(-1, select(8, 4, dist > 3000.0), woody); k >= 0; k--) {
            // (Not at the same steps from one pixel to the next: they would show as terraces.)
            let d = reach * (f32(k) - select(0.0, turned / 6.2831853, k > 0)) / select(8.0, 4.0, dist > 3000.0);
            if (d > flat_v || (k > 0 && dist > 14000.0)) { continue; }
            let high = wood_high(lp + to_fixed(vec3f(back.x, 0.0, back.y)) * d, fp);
            let at = d * slope;
            if (high > at + 0.5) { wood = smoothstep(0.5, 3.0, high - at); up_ = clamp((at + 0.25 * (high - at)) / max(high, 1.0), 0.0, 1.0); break; }
        }
        // (And their shadow on what lies behind them.)
        var shadow = 1.0;
        if (woody && G.sun.y > 0.04 && wood < 1.0 && dist < 6000.0) {
            let away = G.sun.xz / max(length(G.sun.xz), 1e-3) * min(9.0 * length(G.sun.xz) / G.sun.y, 90.0);
            shadow = 1.0 - 0.75 * smoothstep(1.0, 7.0, wood_high(lp + to_fixed(vec3f(away.x, 0.0, away.y)), fp));
        }
        let n = normalize(n0 - vec3f(dot(g, G.t1.xyz), 0.0, dot(g, G.t2.xyz)));
        let open = mix(1.0, turf_open, on) * mix(0.75, 1.0, shadow);
        let field = alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sun_in * shadow * mix(1.0, open, 0.5) + alb * around(n, L) * open;
        col = field;
        if (wood > 0.0) {
        // Leaves: many tones of one green, lit on top, dark between the trunks.
        let c8 = wave_at(lp + 13.0, 8.0) * smoothstep(5.0, 1.6, fp);
        let c2 = wave_at(lp + 23.0, 2.0) * smoothstep(1.3, 0.4, fp);
        let leaf = mix(green * vec3f(0.62, 0.66, 0.60), green * vec3f(1.05, 0.90, 0.62), clamp(0.5 + 1.1 * w64 + 0.8 * w16.x, 0.0, 1.0)) * clamp(0.85 + 1.2 * c8.x + 1.0 * c2.x + 0.7 * w16.x, 0.3, 1.7);
        let snowy = mix(leaf, vec3f(0.80, 0.84, 0.89), snow * 0.45);
        let cg = c8.yzw * 0.6 + w16.yzw * 0.4 + c2.yzw * 0.5;
        let nw = normalize(n0 + vec3f(back.x, 0.0, back.y) * 0.45 * (1.0 - up_) - vec3f(dot(cg, G.t1.xyz), 0.0, dot(cg, G.t2.xyz)));
        let lit = 0.18 + 0.82 * up_;
        let trees = snowy / PI * L.sun * (0.25 + 0.75 * max(dot(nw, G.sun.xyz), 0.0)) * smoothstep(0.0, 0.10, G.sun.y) * sun_in * lit * lit + snowy * around(nw, L) * (0.25 + 0.60 * up_);
        col = mix(field, trees, wood);
        }
        col *= dark;
    }
    if (flat_ < 1.0) {
        // Where it breaks off: beds of pale rock, grass on the ledges, darker and wet at the foot.
        let p = rel + G.eye.xyz;
        let at = G.base.xyz + to_fixed(p);
        let z = locate(p).z;
        let side = normalize(vec3f(mesh.z, 0.0, -mesh.x) + vec3f(1e-6, 0.0, 0.0));
        let f = to_fixed(side);
        // (One of three ways round, or the pattern would swim with each triangle.)
        let e = abs(f);
        let across = select(select(at.z, at.y, e.y > e.z), at.x, e.x > max(e.y, e.z));
        let dax = to_fixed(dpdx_rel);
        let day = to_fixed(dpdy_rel);
        let ax = select(select(dax.z, dax.y, e.y > e.z), dax.x, e.x > max(e.y, e.z));
        let ay = select(select(day.z, day.y, e.y > e.z), day.x, e.x > max(e.y, e.z));
        let big = pieces(2, vec2f(across, z) / 34.0, vec2f(ax, dpdx_rel.y) / 34.0, vec2f(ay, dpdy_rel.y) / 34.0, 1024, 0.15);
        let small = pieces(2, vec2f(across, z) / 7.0, vec2f(ax, dpdx_rel.y) / 7.0, vec2f(ay, dpdy_rel.y) / 7.0, 4096, 0.3);
        let bed = 0.5 + 0.5 * sin(z * 0.55 + 3.0 * w64 + 1.5 * w16.x);
        var alb = mix(vec3f(0.215, 0.188, 0.150), vec3f(0.140, 0.122, 0.102), bed) * (0.35 + 0.95 * big.r) * (0.55 + 0.75 * small.r);
        alb = mix(alb, vec3f(0.060, 0.072, 0.032), 0.7 * smoothstep(0.50, 0.75, 0.6 * big.g + 0.5 * bed) * smoothstep(0.10, 0.40, mesh.y));
        alb *= mix(0.45, 1.0, smoothstep(1.0, 7.0, z));
        alb = mix(alb, vec3f(0.80, 0.84, 0.89), snow * smoothstep(0.25, 0.60, mesh.y + 0.3 * (big.g - 0.5)));
        let n = normalize(mesh * sign(mesh.y + 1e-6) - side * (big.b * 1.2 + small.b * 0.8) - vec3f(0.0, big.a * 1.2 + small.a * 0.8, 0.0));
        let rock = alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sun_in + alb * around(n, L) * (0.45 + 0.5 * big.g) * dark;
        col = mix(rock, col, flat_);
    }
    return col;
}

// The sun on the ground there. (None comes down to the bottom of its streets; and from kilometres off
// what stands in its way is but a share of a pixel.)
fn town_sun(cs: f32, q: vec2f, p: vec3f, up_l: vec3f, high: f32, fp: f32, near: f32) -> f32 {
    if (high - locate(p).z > 300.0) { return 0.0; }
    if (fp > 6.0) { return cs; }
    return cs * mix(1.0, relief_shade(place(q, high + 4.0), fp), near) * tree_shade(p, up_l);
}

// Whether the ground there is what the fields show of it from orbit: not down in the canyons.
fn town_top(q: vec2f, p: vec3f) -> f32 { return smoothstep(500.0, 60.0, macro_height(q) + 90.0 - locate(p).z) * (1.0 - cleft_at(q, 60.0)); }

// Which way the town lies from there, and how quickly it thickens, per metre; then how much of it there
// is, smoothed (the sampler takes it by steps of a metre or two, which would show along a road).
fn towards_town(q: vec2f) -> vec3f {
    let e = 90.0;
    let v = vec4f(built_at(q + vec2f(e, 0.0), 0.5), built_at(q - vec2f(e, 0.0), 0.5), built_at(q + vec2f(0.0, e), 0.5), built_at(q - vec2f(0.0, e), 0.5));
    return vec3f((v.x - v.y) / (2.0 * e), (v.z - v.w) / (2.0 * e), dot(v, vec4f(0.25)));
}

// What the last houses of a town stand on: yards of old concrete and beaten earth between them, a road
// along its edge with its lamps, tracks that leave it, and the fields.
fn outskirts(q: vec2f, n0: vec3f, soil: Soil, L: Light, sun_in: f32, fp: f32, town: f32, rel: vec3f) -> vec3f {
    let lp = lattice(q);
    let w256 = wave_at(lp + 71.0, 256.0).x;
    let w64 = wave_at(lp + 7.0, 64.0).x;
    let w16 = wave_at(lp + 3.0, 16.0).x * smoothstep(12.0, 4.0, fp);
    let w4 = wave_at(lp + 9.0, 4.0).x * smoothstep(3.0, 0.9, fp);
    let w1 = wave_at(lp + 1.0, 1.0).x * smoothstep(0.8, 0.2, fp);
    let night = city_night();
    let country = wild(q, n0, soil, L, sun_in, fp, rel);
    // Frayed: here the yards reach out, there a field comes in between two houses.
    let in_ = smoothstep(0.30, 0.42, town + 0.10 * w256 + 0.05 * w64);
    let stands = smoothstep(0.62, 0.80, abs(normalize(cross(dpdy_rel, dpdx_rel)).y));
    if (in_ <= 0.0 && town < 0.12 || stands <= 0.0) { return country; }
    let all = towards_town(q);
    let g = all.xy;
    let steep = max(length(g), 1e-5);
    // Metres along the edge of the town, on the lattice of its streets; metres to its road.
    let a = cell_at(q);
    let at = (vec2f(a.cell % 4096) + a.f) * 7.0;
    let road = abs(all.z - 0.33) / steep;
    let half = 7.0;
    let k = smoothstep(half + 1.6 + 0.5 * fp, half - 1.0 - 0.5 * fp, road + 0.8 * w4 + 0.4 * w1) * step(3e-5, steep) * min(2.0 * half / max(fp, 1.0), 1.0);
    // The yards.
    let slab = textureSampleLevel(walls, soft, at / 24.0, 5, max(log2(fp * 1024.0 / 24.0), 0.0));
    let grey = dot(G.rock.rgb, vec3f(0.30, 0.55, 0.15));
    let concrete = mix(vec3f(grey), G.rock.rgb, 0.4) * 0.48 * (0.36 + 1.28 * slab.r) * (1.0 + 0.35 * w64 + 0.25 * w16);
    let earth = mix(vec3f(0.115, 0.092, 0.066), soil.albedo * 0.55, 0.35) * (1.0 + 0.4 * w16 + 0.5 * w4 + 0.5 * w1);
    let tar = vec3f(0.040, 0.041, 0.043) * (1.0 + 0.30 * w16 + 0.35 * w4);
    var alb = mix(earth, concrete, smoothstep(-0.20, 0.16, w64 + 0.5 * w256 + 0.35 * w16 + 0.30 * w4 + 0.05));
    // (Tar where they drive, in ways that wind between the houses; weeds in the joints.)
    let bend = wave_at(lp + 47.0, 128.0);
    let lane = smoothstep(5.5 + fp, 4.0, abs(bend.x + 0.10 * w16 * 0.1) / max(length(bend.yzw) / 128.0, 1e-4)) * min(9.0 / max(fp, 1.0), 1.0);
    alb = mix(alb, tar, lane * 0.9);
    alb = mix(alb, mix(G.wood.rgb, G.dry.rgb, 0.4) * 0.7, 0.55 * smoothstep(-0.10, 0.45, w16 + 0.9 * w4 + 0.8 * w1 - 0.35 * w64) * (1.0 - lane));
    let snow = lying_snow(q, lp);
    alb = mix(alb, vec3f(0.78, 0.82, 0.87), snow * 0.7);
    // (Tall houses all round: half of the sky is gone.)
    let open = mix(1.0, 0.45, smoothstep(0.34, 0.55, town)) * mix(1.0, slab.g, 0.5);
    let day = L.sun / PI * max(dot(n0, G.sun.xyz), 0.0) * sun_in;
    var col = mix(country, alb * (day + around(n0, L) * open), in_);
    // The road: old tar, worn pale where they drive, mended.
    let r_alb = tar * (1.0 + 0.45 * smoothstep(2.2, 0.6, abs(road - 3.0)) + 0.5 * smoothstep(0.10, 0.22, w16));
    col = mix(col, r_alb * (day + around(n0, L) * 0.85), k);
    if (night > 0.0) {
        // Lamps: along the road, fewer in the lanes. Pools of light, nothing between them.
        let way = vec2f(-g.y, g.x) / steep;
        let along = dot(at, normalize(vec2f(dot(way, vec2f(G.lot_a.x, G.lot_a.y)), dot(way, vec2f(G.lot_b.x, G.lot_b.y))) + 1e-9));
        let far = smoothstep(4.0, 14.0, fp);
        let x = (fract(along / 42.0) - 0.5) * 42.0;
        let d2 = x * x + (road - half) * (road - half);
        let by_road = mix(30.0 / (30.0 + d2) * exp(-d2 / 320.0), 0.10 * step(road, 24.0), far) * step(3e-5, steep);
        let c = floor(at / 56.0);
        let h = lot_hash(vec2<i32>(c), 911u);
        let e = (at / 56.0 - c - 0.2 - 0.6 * h.xy) * 56.0;
        let e2 = dot(e, e);
        let by_lane = mix(18.0 / (18.0 + e2) * exp(-e2 / 170.0), 0.05, far) * step(h.z, 0.45) * in_;
        let hue = lamp_hue(0.0);
        let lit = mix(alb, r_alb, k);
        col += lit * hue * night * (0.085 * by_road + 0.075 * by_lane + 0.0018 * in_) * (1.0 - 0.45 * snow);
    }
    return mix(country, col, stands);
}

// The wall by which a town goes down into its depths, behind its last houses: a parapet of stone, then
// storeys of plates, galleries and windows upright in it, as on the feet of the buildings
// (ground_city_tones.wgsl). `under`: metres under the level of the ground.
fn town_wall(q: vec2f, p: vec3f, mesh: vec3f, L: Light, sun_in: f32, fp: f32, under: f32, town: f32) -> vec3f {
    // Metres along it: on the lattice of the city, by eighths of a turn, so that it runs straight and
    // breaks at corners.
    let g = towards_town(q).xy;
    let a = cell_at(q);
    let at = (vec2f(a.cell % 4096) + a.f) * 7.0;
    let la = vec2f(G.lot_a.x, G.lot_a.y);
    let lb = vec2f(G.lot_b.x, G.lot_b.y);
    let across = vec2f(dot(g, la), dot(g, lb)) + vec2f(1e-12, 0.0);
    let turn = floor(atan2(across.y, across.x) / 0.7853982 + 0.5) * 0.7853982;
    let way = vec2f(-sin(turn), cos(turn));
    let scale = 7.0 / G.lot_c.z;
    let x = dot(at, way);
    let dx = vec2f(dot(vec2f(dot(la, dpdx_rel.xz), dot(lb, dpdx_rel.xz)) * scale, way), dpdx_rel.y);
    let dy = vec2f(dot(vec2f(dot(la, dpdy_rel.xz), dot(lb, dpdy_rel.xz)) * scale, way), dpdy_rel.y);
    let y = -under;
    let fv = length(vec2f(dx.y, dy.y));
    // Its storeys, level by level; buttresses part it into stretches.
    let stretch = floor(x / 46.0);
    let tall = 36.0;
    let row = floor(y / tall);
    let e = y - row * tall;
    let h = lot_hash(vec2<i32>(i32(stretch), i32(row)), 677u);
    var layer = 9;
    var size = 32.0;
    if (h.x > 0.40) { layer = 1; }
    if (h.x > 0.62) { layer = 3; size = 24.0; }
    if (h.x > 0.84) { layer = 8; size = 16.0; }
    let top = 22.0;
    if (under < top) { layer = 2; size = 32.0; }
    let uv = vec2f(x + floor(h.y * 61.0) * 0.5, y + floor(h.z * 8.0) * 4.0);
    let t = tile_lit(layer, uv, dx, dy, size);
    let near_ = smoothstep(9.0, 2.5, fv);
    let ledge = max(smoothstep(1.7, 1.4, e), max(smoothstep(top + 1.5, top + 0.9, under) * smoothstep(top - 0.6, top, under), smoothstep(1.6, 1.0, under))) * near_;
    let under_ledge = smoothstep(tall - 10.0, tall, e) * near_ * step(top, under);
    // (A buttress every eleven metres and a half; the great ones between two stretches.)
    let bay = fract(x / 11.5) * 11.5;
    let great = smoothstep(3.0, 2.6, abs(x - (stretch + 0.5) * 46.0));
    let post = max(great, smoothstep(1.3, 1.0, abs(bay - 5.75)) * step(under, top)) * near_;
    let beside = max(smoothstep(3.6, 1.2, bay - 5.75) * step(5.75, bay) * step(under, top), smoothstep(6.5, 3.0, abs(x - (stretch + 0.5) * 46.0))) * near_ * (1.0 - post);
    let glass = t[0].a * (1.0 - max(ledge, post)) * step(top, under);
    let dark = mix(G.beach.rgb, vec3f(dot(G.beach.rgb, vec3f(0.33))), 0.45);
    var alb = select(mix(dark, G.rock.rgb, 0.30) * 0.75 * (0.6 + 0.7 * h.w), G.rock.rgb * 0.70, under < top);
    alb = mix(alb, G.rock.rgb * 0.5, 0.7 * max(ledge, post)) * (0.36 + 1.28 * t[0].r);
    alb = mix(alb, vec3f(0.016, 0.020, 0.024), glass);
    // Upright, whatever the mesh makes of it; its relief on it.
    let face = normalize(vec3f(mesh.x, 0.0, mesh.z) + vec3f(1e-6, 0.0, 0.0));
    let side = normalize(cross(vec3f(0.0, 1.0, 0.0), face));
    let lean = (t[1].rg - 0.5) * 2.0;
    let n = normalize(face + side * lean.x * near_ + vec3f(0.0, lean.y * near_, 0.0));
    let shaft = max(1.0 / (1.0 + under * under / 9000.0), smoothstep(330.0, 130.0, under) / (1.0 + under * under / 36000.0));
    let open = 0.60 * t[0].g * (1.0 - 0.7 * under_ledge) * (1.0 - 0.45 * beside) * shaft;
    let sunny = sun_in * smoothstep(220.0, 40.0, under);
    var col = alb / PI * L.sun * max(dot(n, G.sun.xyz), 0.0) * sunny * (1.0 - 0.6 * beside) * (1.0 - 0.6 * under_ledge) + alb * around(n, L) * open;
    // Its lamps never go out further down; higher up they do by day.
    let lamps = max(city_night(), lower_lights() * smoothstep(70.0, 220.0, under));
    if (lamps > 0.0) {
        let id = lot_hash(vec2<i32>(i32(floor(t[1].a * 255.0 + 0.5)) + i32(stretch) * 256, i32(floor(uv.y / 4.0))), 691u);
        let share = 0.30 * (0.25 + 1.5 * h.w);
        let one = step(id.x, share) * (0.4 + 1.6 * id.y * id.y);
        let shown = mix(one, 0.75 * share, smoothstep(0.35, 1.1, max(fp, fv * 0.5)));
        col += glass * shown * lamp_hue(id.z) * lamps * 0.15;
        col += alb * ember_at(under + 90.0) * lamps * (0.004 + 0.018 * h.w * h.w * h.w) * smoothstep(20.0, 160.0, under);
    }
    return col;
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
    if (town < 0.02) { return wild(q, n0, soil, L, sun_in, fp, rel); }
    // How the ground really stands there, by its mesh: upright where the town goes down into its depths.
    let mesh = normalize(cross(dpdy_rel, dpdx_rel));
    let under = deep - 90.0;
    // (A cliff of the land itself is none of the town's.)
    let level = max(smoothstep(0.42, 0.62, abs(mesh.y)), smoothstep(12.0, 5.0, under));
    if (town < 0.98 && beyond < 1.0 && (under < 260.0 || level < 1.0)) {
        // The edge of the town: what the last houses stand on, then the wall behind them.
        var edge = vec3f(0.0);
        if (level > 0.0) { edge = outskirts(q, n0, soil, L, sun_in, fp, town, rel); }
        if (level < 1.0 || under > 40.0) {
            let wall = town_wall(q, p, mesh, L, sun_in, fp, under, town);
            edge = mix(wall, edge, level * smoothstep(60.0, 20.0, under));
        }
        if (under > 12.0) { edge = abyss_air(edge, rel, dist, deep, L); }
        if (beyond > 0.0) { edge = mix(edge, town_from_afar(q, n0, soil, L, sun_in, fp), beyond); }
        return edge;
    }
    var col = vec3f(0.0);
    // (Down a street seen from kilometres away there is but the mist: as in house_afar.)
    // (Little by little: over a great cleft one sees where it begins.)
    let mist_ = select(0.0, smoothstep(4500.0, 7000.0, dist), deep > 400.0);
    let misty = mist_ >= 1.0;
    var afar_ = vec3f(0.0);
    if (mist_ > 0.0) {
        let tau = mist_to(deep) * min(dist / max(deep + G.eye.w, 1.0), 6.0);
        afar_ = (L.sky * 0.050 * exp(-deep / 460.0) + lower_lights() * (ember_at(deep) * 0.0006 + well_hue(deep) * afar_welling(deep))) * (1.0 - exp(-tau));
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
            let bead = exp(-(across * across) / (0.02 + fp * fp)) * exp(-pow((fract(along / 6.0) - 0.5) * 6.0, 2.0) / (0.03 + fp * fp));
            col += hue * bead * night * 0.35 * smoothstep(6.0, 1.5, fp);
            col += hue * mist * night * 0.006;
        }
    }
    if (!misty) { col = abyss_air(col * smoothstep(900.0, 200.0, deep), rel, dist, deep, L); }
    col = mix(col, afar_, mist_);
    if (beyond > 0.0) {
        let far = town_from_afar(q, n0, soil, L, sun_in, fp);
        col = mix(col, far, beyond);
    }
    return col;
}

fn lamp_hue(h: f32) -> vec3f { return select(mix(u.city.rgb, vec3f(1.0, 0.8, 0.55), 0.4), mix(u.city2.rgb, vec3f(1.0, 0.93, 0.85), 0.5), h > 0.8); }
