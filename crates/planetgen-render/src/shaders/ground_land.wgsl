// The land and the sea of the ground view: nested square grids around the camera, each twice
// as coarse as the one inside it, whose edges melt into the next one.

struct LandOut {
    @builtin(position) pos: vec4f,
    @location(0) q: vec2f,       // tangent point, metres
    @location(1) rel: vec3f,     // from the eye, metres
    @location(2) @interpolate(flat) level: u32,
    @location(3) cover: f32,
}

fn grid_centre(s: f32) -> vec2f {
    // On even vertices of the grid outside, so the two meet.
    return floor(G.eye.xz / (2.0 * s) + 0.5) * 2.0 * s;
}

@vertex
fn vs_land(@builtin(vertex_index) vi: u32, @builtin(instance_index) sheet: u32) -> LandOut {
    // From 32 on, the same grids again, for a sheet of water of its own: up close the ground goes
    // on under it, and the two meet where they really do.
    let level = sheet & 31u;
    let side = sheet_side(sheet);
    let n = u32(side) + 1u;
    let ij = vec2f(f32(vi % n), f32(vi / n)) - side * 0.5;
    let s = G.base.w * f32(1u << level) * (grid_side() / side);
    let c = grid_centre(s);
    var q = c + ij * s;
    // Odd vertices slide onto their even neighbours towards the edge.
    let m = max(abs(q.x - G.eye.x), abs(q.y - G.eye.z)) / (side * 0.5 * s);
    let morph = smoothstep(0.72, 0.94, m);
    q -= fract(ij * 0.5) * 2.0 * s * morph;
    let fp = s * (1.0 + morph) * 0.8;
    var e = 0.0;
    if (sheet < 32u) {
        let r = relief(q, fp).x;
        e = select(max(r, 0.0), max(r, -60.0), up_close());
    }
    var o: LandOut;
    o.q = q;
    // Eye-relative: both are small numbers near the camera.
    o.rel = place(q, e) - G.eye.xyz;
    o.pos = G.view_proj * vec4f(o.rel, 1.0);
    o.level = sheet;
    o.cover = cover_at(q);
    return o;
}

// The sky mirrored by the water, or behind the haze.
fn sky_towards(r: vec3f, l: Light) -> vec3f {
    let z = clamp(r.y, 0.0, 1.0);
    let e = l.sun + l.sky;
    return e * mix(mix(vec3f(0.8), sky_tint(), 0.35), sky_tint() * vec3f(0.55, 0.6, 0.7), pow(z, 0.45)) * 0.16 * u.atm2.y;
}

// How much of a wall it is, and which way that faces.
var<private> stood: f32 = 0.0;
var<private> stood_out: vec3f = vec3f(0.0, 1.0, 0.0);
// How much of the sun gets to the ground past the relief and the trees.
// From the relief of the fields, the one the shadows are looked for in: a hollow of the fine
// relief alone would seem buried.
fn sun_at(q: vec2f, p: vec3f, up_l: vec3f, base_h: f32, fp: f32, near: f32) -> f32 {
    // (On a wall, from in front of the mesh: the height of the fields beats there from texel to texel.)
    var from_ = place(q, base_h + select(4.0, 0.7 + fp * 2.0, up_close()));
    if (stood > 0.0) { from_ = mix(from_, p + stood_out * 8.0, stood); }
    var s = mix(1.0, relief_shade(from_, fp), near);
    if (near > 0.5) { s *= tree_shade(p, up_l); }
    return s;
}

// How far the next pixels are (known to the first stage of the fragment alone).
var<private> dpdx_rel: vec3f;
var<private> dpdy_rel: vec3f;

@fragment
fn fs_land(in: LandOut) -> @location(0) vec4f {
    let over_x = dpdx(in.rel);
    let over_y = dpdy(in.rel);
    let face = cross(over_y, over_x);
    // Where the finer grid already draws the ground.
    let level = in.level & 31u;
    if (level > 0u) {
        let side = sheet_side(in.level);
        let s = G.base.w * f32(1u << (level - 1u)) * (grid_side() / side);
        let d = abs(in.q - grid_centre(s));
        if (max(d.x, d.y) < side * 0.5 * s) { discard; }
    }
    cover_here = in.cover;
    turn_shade(in.pos.xy);
    var q = in.q;
    if (up_close() && in.level < 32u) {
        // The mouth of a cave.
        let o = in.rel + G.eye.xyz;
        let at = locate(o).z;
        if (at < 34.0) {
            // (Ragged, as rock breaks.)
            let edge = 1.0 + 0.20 * noised((lattice(q) + G.up.xyz * at) / 8.0, 4096).x + 0.05 * noised((lattice(q) + G.up.xyz * at) / 2.0, 16384).x;
            if (cave_at(o, at, edge).y > 0.0) { discard; }
        }
    }
    let dist = length(in.rel);
    let v = -in.rel / dist;
    let up_l = normalize(vec3f(q.x / G.t1.w, 1.0, q.y / G.t1.w));
    // Size of a pixel on the ground, across the view (the finer the relief, the more it shows).
    let across = dist * u.screen.z;
    let fp = across / clamp(sqrt(abs(dot(v, up_l))), 0.25, 1.0);
    if (up_close() && in.level < 32u) {
        q = on_the_wall(q, locate(in.rel + G.eye.xyz).z, normalize(face), G.base.w * f32(1u << level) * 1.8, fp);
    }
    var big = macro_relief(q);
    // (The sheet of water shows a little past the shore, under the edge of a coarse mesh.)
    if (up_close() && in.level >= 32u) { big.x = min(big.x, -0.04); }
    let soil = soil_at(q, fp);
    let stream = smoothstep(0.90, 0.99, watered);
    let near = closeness();
    let L = light_at(up_l);
    let p = in.rel + G.eye.xyz;
    var col: vec3f;
    var h = big.x;
    var fine = Fine(0.0, vec2f(0.0));
    if (big.x > 0.0) {
        fine = fine_relief(q, big, soil.make, fp);
        if (G.flora.x > 0.5) { fine.h = settle(fine.h, soil.mat.x); }
        h += fine.h * near;
        // Inland water is no sea, however low it lies.
        if (G.flora.x > 0.5) { h = max(h, 0.05); }
    }
    let mono = select(biota(), 0, urban());
    // Table mountains and sinkholes: their own height, and slope.
    var lift = 0.0;
    var lift_g = vec2f(0.0);
    if (stepped(mono) && big.x > 0.0) {
        lift = lift_of(mono, soil.make.z, lattice(q)) * near;
        lift_g = lift_slope(q, lift, soil.texel, fp);
        h = max(h + lift, 0.05);
    }
    // What the shadows of the relief are looked for from.
    let base_h = big.x + select(0.0, lift, towering(mono));
    let cs = cloud_shade(q);
    if (urban() && h > 0.0 && soil.mat.x < 0.5) {
        dpdx_rel = over_x;
        dpdy_rel = over_y;
        lay_fine(p);
        let n = slope_normal(q, big.yz);
        let sun_in = cs * mix(1.0, relief_shade(place(q, big.x + 4.0), fp), near) * tree_shade(p, up_l);
        var c = street_ground(q, p, in.rel, n, soil, L, sun_in, fp);
        // From high up, what the fields hold.
        let old = soil.albedo * (L.sun / PI * max(dot(n, G.sun.xyz), 0.0) * cs + L.sky);
        c = mix(old, c, near * smoothstep(60.0, 25.0, fp));
        let night = city_night() * smoothstep(20.0, 60.0, fp);
        c += city_tint(soil.mat.w, soil.mat.y) * soil.mat.y * night * 0.075;
        return vec4f(by_hand(c, hand_at(HAND_LAND, 0)), max(dist * 1e-3, 1e-6));
    }
    // Fields coarser than the ground (far away) carry their water in the material alone.
    var wet = select(0.0, 1.0, h <= 0.0);
    // The foot of a cliff, on a coarse mesh: it stands above the water, it is no water.
    let foot = !up_close() && wet > 0.5 && locate(p).z > 2.0 + 0.5 * fp;
    if (foot) { wet = 0.0; h = locate(p).z; }
    if (up_close()) {
        // (Far away a wall is a few wide triangles: where they stand, they are rock down to the water.)
        if (in.level >= 32u) { wet = 1.0; } else { wet = 0.0; h = max(h, max(locate(p).z, 0.05)); }
    }
    var lp = lattice(q);
    if (up_close()) { lay_fine(p); if (wet > 0.5) { lp = lattice(q); } }
    // (Up close the patterns go round the rock in depth, instead of being drawn out down it.)
    // (The height of the mesh itself: on a wall, that of the fields leaps from pixel to pixel.)
    let at_h = select(h, locate(p).z, up_close());
    if (up_close() && wet < 0.5) { lp = G.base.xyz + to_fixed(p); }
    if (up_close() && wet > 0.5) {
        sky_from = dir_at(q) * G.t1.w;
        let hole = cave_at(p, 0.0, 1.3);
        let inside = hole.y > 0.0 && big.x > -0.05;
        let depth = max(max(-big.x, 0.0), select(3.2 * hole.w, mix(3.2 + 5.0 * (1.0 - hole.x), 0.25, hole.z), inside));
        // Sheltered at the head of the creeks, choppy out at sea.
        let calm = mix(0.30, 1.0, smoothstep(2.0, 45.0, depth)) * near;
        let s = swell(lp, fp, calm);
        let n = normalize(up_l - vec3f(s.x, 0.0, s.y));
        let nv = clamp(dot(n, v), 0.0, 1.0);
        let shade = cs * mix(1.0, relief_shade(p + up_l, fp), near) * tree_shade(p, up_l);
        // Light goes into the water and comes back out of it, whatever way the ripples lean.
        let shallow = mix(vec3f(0.520, 0.480, 0.390), soil.albedo, smoothstep(20.0, 60.0, fp));
        var body = clear_water(lp, depth, v, s.xy, fp, shallow);
        var down = L.sun / PI * max(G.sun.y, 0.0) * shade * 0.94 + L.sky * 0.95;
        let open = select(1.0, hole.x, inside);
        // (Little by little from the mouth.)
        let deep_in = clamp((1.0 - open) * 4.0, 0.0, 1.0);
        if (inside) {
            // No sun down here: the sea outside lights it from below.
            down = mix(down, L.sky * open * open + L.sun / PI * 0.10 * open * open, deep_in);
            body += L.sun * vec3f(0.004, 0.090, 0.130) * (0.14 + 0.86 * open) * 0.62 * deep_in / max(down, vec3f(1e-4)) * smoothstep(0.0, 2.5, depth);
        }
        // Rough water mirrors less at a grazing angle.
        let f = 0.02 + 0.98 * pow(1.0 - nv, 5.0) / (1.0 + 14.0 * s.z);
        let foam = sea_foam(lp, depth, fp) * select(1.0, 0.15, inside);
        body = wave_tone(body, foam, near * (1.0 - deep_in), fp);
        col = body * down * (1.0 - f);
        if (!inside) { col += through_crest(body, n, v, fp, shade, L) * near * (1.0 - f); }
        var r = reflect(-v, normalize(mix(n, up_l, 0.35)));
        r.y = abs(r.y) + 0.35 * sqrt(s.z);
        var seen_ = mirrored(p, normalize(r), L, sea_sky(normalize(r), L));
        if (inside) { seen_ = mix(seen_, vec3f(0.22, 0.21, 0.19) * cave_light(p, vec3f(0.0, -1.0, 0.0), 3.0, open, L), deep_in); }
        col += seen_ * f;
        // The path of the sun: one mirror for each facet a pixel can show, a sheen for the rest.
        let hv = normalize(v + G.sun.xyz);
        let a2 = clamp(0.0009 + 0.9 * s.z, 0.0009, 0.05);
        let ndh = max(dot(n, hv), 0.0);
        let dd = ndh * ndh * (a2 - 1.0) + 1.0;
        if (!inside) { col += L.sun * shade * min(a2 / (PI * dd * dd), 220.0) * (0.02 + 0.98 * pow(1.0 - max(dot(v, hv), 0.0), 5.0)) * max(dot(n, G.sun.xyz), 0.0) * 0.11 / max(nv, 0.3); }
        col = mix(col, foam_light(n, up_l, foam.z, shade, L), foam.x * near);
        return vec4f(by_hand(col, hand_at(HAND_LAND, 1)), max(dist * 1e-3, 1e-6));
    }
    // Ponds and marsh pools lie above the sea, at the level of the ground.
    let pool = smoothstep(0.42, 0.5, soil.mat.x + min(soil.mat.x * 4.0, 1.0) * (0.25 * wave_at(lp + 9.0, 32.0).x + 0.12 * wave_at(lp + 9.0, 8.0).x)) * near * smoothstep(0.25, 0.1, length(big.yz));
    if (wet > 0.5 || (pool > 0.5 && fp < soil.texel * 2.0)) {
        let near_ = near;
        let state = sea_state(mono);
        let depth = select(mix(0.8, 11.0, smoothstep(0.5, 1.0, pool)), max(-big.x, 0.0), wet > 0.5);
        lay_fine(p);
        let calm = select(0.16, mix(0.35, 1.0, smoothstep(1.0, 40.0, depth)) * state, wet > 0.5);
        let s = swell(lp, fp, calm * near_);
        let gl = s.xy;
        let n = normalize(up_l - vec3f(gl.x, 0.0, gl.y));
        let nv = clamp(dot(n, v), 0.0, 1.0);
        sky_from = dir_at(q) * G.t1.w;
        // (Shadows are looked for over the broad relief: a flat pond may lie under it.)
        var over = p + up_l;
        if (mono > 0 && wet < 0.5) { over = place(q, base_h + 4.0); }
        let shade = cs * mix(1.0, relief_shade(over, fp), near);
        net_sun = shade * smoothstep(0.02, 0.25, G.sun.y);
        // From far up, the colour the generator gives; nearer, water of that colour.
        var body = mix(soil.albedo, through_water(lp, soil.albedo, depth, v, gl, fp), near);
        // (A river of the mountains is no lagoon: its water is dark over the stones, but for the foam.)
        body = mix(body, min(body, max(soil.albedo * 0.75, body * 0.42)), stream * near * step(wet, 0.5));
        var matte = 0.0;
        if (TROPIC) {
            var w = vec4f(0.0);
            if (wet > 0.5) { w = tropic_water(mono, body, lp, depth, soil.make, fp); } else { w = tropic_pool(mono, body, lp, fp); }
            body = mix(body, w.rgb, near);
            matte = w.a * near;
        } else if (mono >= CASCADE && wet > 0.5) {
            let w = ocean_water(mono, body, lp, depth, soil.make.x, fp);
            body = mix(body, w.rgb, near);
            matte = w.a * near;
        }
        let foam = sea_foam(lp, depth, fp) * wet * (1.0 - matte);
        body = wave_tone(body, foam, near * wet * (1.0 - matte), fp);
        let ndl = mix(max(dot(n, G.sun.xyz), 0.0), max(G.sun.y, 0.0), near);
        col = body / PI * L.sun * ndl * shade + body * L.sky * 0.9;
        let f = (0.02 + 0.98 * pow(1.0 - nv, 5.0) / (1.0 + 14.0 * s.z)) * near * (1.0 - 0.75 * matte);
        var r = reflect(-v, normalize(mix(n, up_l, 0.10)));
        r.y = abs(r.y) + 0.35 * sqrt(s.z);
        r = normalize(r);
        var seen_ = sea_sky(r, L) * mix(1.0, cs, 0.3);
        if (f > 0.03 && fp < 12.0) { seen_ = mirrored(p, r, L, seen_); }
        col = mix(col, seen_, f);
        col += L.sun * shade * mix(sea_glint(n, v, G.sun.xyz, to_fixed(up_l), fp / G.t1.w), sun_path(n, v, s.z), near) * (1.0 - 0.9 * matte);
        col += through_crest(body, n, v, fp, shade, L) * near * wet * (1.0 - matte) * (1.0 - f);
        col = mix(col, foam_light(n, up_l, foam.z, shade, L), foam.x * near);
        // Pack ice.
        let ice = max(soil.mat.y, seasonal_cover(dir_at(q), 0.0).y);
        col = mix(col, vec3f(0.72, 0.78, 0.84) * (L.sun * shade * max(dot(up_l, G.sun.xyz), 0.0) / PI + L.sky), ice);
        let night = night_life(mono);
        if (night > 0.0) { col += sea_glow(mono, lp, soil.make.x * wet, foam.x * wet, smoothstep(0.0, 0.30, length(gl))) * night * (1.0 - ice); }
        if (foggy(mono)) { col = mix(col, fog_light(L), fog_bank(mono, in.rel, max(h, 0.0), lp)); }
    return vec4f(by_hand(col, hand_at(HAND_LAND, select(0, 1, wet > 0.5))), max(dist * 1e-3, 1e-6));
    }

    // The look from orbit exaggerates the slopes; coming down, they get their own back.
    let far_g = big.yz * (G.t2.w / G.up.w);
    let g = mix(far_g, big.yz + fine.g, near);
    var n = slope_normal(q, g);
    var slope = length(big.yz + fine.g + lift_g);
    if (stepped(mono)) { n = slope_normal(q, g + lift_g); }
    // How much steeper the ground stands than the fields say (the walls of gullies and gorges, cut
    // finer than their slope is known): there the mesh itself tells.
    var stands_ = 0.0;
    let mesh_n = normalize(face) * select(-1.0, 1.0, face.y >= 0.0);
    // The same for its true walls, and which way they face; how high over their foot.
    var wall_ = 0.0;
    var wall_n = mesh_n;
    var over_foot = 1e3;
    if (!up_close() && near > 0.0) {
        let real = min(length(mesh_n.xz) / max(mesh_n.y, 0.05), 6.0);
        // (Frayed, and well over it: a lone triangle that happens to lean is no cliff.)
        stands_ = smoothstep(0.75, 1.5, real - slope + 0.8 * wave_at(lp, 4.0).x * shows(4.0 / fp) + 0.6 * wave_at(lp, 16.0).x) * near;
        slope = mix(slope, real, stands_);
        wall_ = smoothstep(0.85, 1.4, real) * smoothstep(40.0, 15.0, fp);
        if (wall_ > 0.0) {
            // On a wall the fields beat from texel to texel, and the triangles from one to the next:
            // upright stripes. Which way it faces, and where its foot lies, are read more widely.
            let e = max(soil.texel * 3.0, G.base.w * f32(1u << level) * 2.5);
            let gw = vec2f(macro_height(q + vec2f(e, 0.0)) - macro_height(q - vec2f(e, 0.0)), macro_height(q + vec2f(0.0, e)) - macro_height(q - vec2f(0.0, e))) / (2.0 * e);
            let l = max(length(gw), 1e-3);
            // (Never the other side of a blade of rock thinner than that.)
            let agree = smoothstep(0.15, 0.55, dot(-gw / l, mesh_n.xz / max(length(mesh_n.xz), 1e-3)));
            wall_n = normalize(mix(mesh_n, normalize(vec3f(-gw / l * max(l, 2.8), 1.0).xzy), smoothstep(0.15, 0.5, l) * agree));
            over_foot = locate(p).z - macro_height(q + normalize(wall_n.xz + vec2f(1e-4, 0.0)) * e * 1.3);
            slope = max(slope, 1.6 * wall_);
        }
    }

    // The generated colours, then what they are made of as it shows from closer and closer.
    var alb = soil.albedo;
    // The dark under the ledges of a wall; the sun that gets here.
    var pent = 0.0;
    var reached = 0.0;
    stood = wall_;
    stood_out = wall_n;
    if (!up_close()) { reached = cs * sun_at(q, p, up_l, base_h, fp, near); }
    if (foot) { alb = G.rock.rgb; }
    // The foot of a far wall, over what the fields hold for sea: rock, not water.
    if (up_close()) {
        let stands = smoothstep(0.30, 0.60, length(face.xz) / max(abs(face.y), 1e-9)) * smoothstep(1.0, 2.0, locate(p).z / (1.0 + 0.5 * fp));
        let sea_like = max(select(0.0, 1.0, big.x <= 0.0), stands * smoothstep(0.02, 0.18, soil.mat.x));
        alb = mix(alb, vec3f(0.400, 0.370, 0.315), sea_like);
    }
    let close = near * smoothstep(1.2, 0.35, fp / max(soil.texel, 6.0) * 0.6);
    // On steep ground the patterns go round the rock in depth: laid from above, they would be
    // drawn out all the way down it.
    let walls = !up_close() && slope > 0.60 && near > 0.0;
    if (walls) {
        lp = G.base.xyz + to_fixed(p);
        // Nor its colour: that of the ground around, not of each texel drawn out.
        alb = mix(alb, soil_at(q, max(fp, soil.texel * 10.0)).albedo, smoothstep(0.60, 1.0, slope) * near);
    }
    let w64 = wave_at(lp, 64.0) * shows(64.0 / fp);
    let n64 = w64.x;
    let w16 = wave_at(lp + 5.0, 16.0) * shows(16.0 / fp);
    // (What is but a few pixels wide is grain, not ground: the finest come in late.)
    let late = select(vec2f(4.0, 14.0), vec2f(1.5, 4.0), up_close());
    let w4 = wave_at(lp + 11.0, 4.0) * smoothstep(late.x, late.y, 4.0 / fp);
    let w1 = wave_at(lp + 3.0, 1.0) * smoothstep(late.x, late.y, 1.0 / fp);
    let n16 = w16.x;
    let n4 = w4.x;
    let n1 = w1.x;
    let mott = n64 * 0.7 + n16 * 0.6 + n4 * select(0.35, 0.5, up_close()) + n1 * select(0.15, 0.4, up_close());
    let woods = soil.make.x;
    let grass = soil.make.y;
    let warm = smoothstep(14.0, 24.0, soil.mat.w);
    // Tufts and bare patches between them.
    let bare = mix(G.beach.rgb, G.rock.rgb, 0.45) * 0.8;
    let gaps = smoothstep(0.05, 0.4, mott * 0.9 + 0.32 - grass * 0.6) * (1.0 - woods);
    // (Sand lies smooth.)
    let rag = near * usual_floor() * select(0.45, 1.0, up_close()) * select(1.0, 1.0 - 0.92 * sandy(soil.make.z), DRY);
    alb = mix(alb, mix(alb, bare, 0.55), gaps * rag);
    alb *= 1.0 + rag * 0.35 * mott;
    var own_g = vec2f(0.0);
    if (mono > 0) {
        var fl: Floor;
        if (TROPIC) { fl = tropic_floor(mono, alb, lp, h, soil, mott, fp); } else if (mono >= CASCADE) { fl = ocean_floor(mono, alb, lp, h, soil, mott, fp); } else { fl = mono_floor(mono, alb, lp, h, soil, mott, fp); }
        // Neither over the canopy that hides it from afar, nor on bare rock.
        let hidden = woods * smoothstep(G.flora.y * 0.5, G.flora.y * 0.9, dist);
        let k = near * smoothstep(40.0, 8.0, fp) * (1.0 - hidden) * (1.0 - 0.85 * smoothstep(0.2, 0.7, soil.make.w));
        alb = mix(alb, fl.alb, k);
        own_g = fl.g * k;
    }
    // Steep ground sheds its soil: ledges of rock, scree at their foot.
    // (Up to thirty degrees the turf holds; beyond, it tears into patches; past forty, bare rock. Where
    // the fields are coarse they smooth the slopes away: a gentler one tells of a steep one there.
    // Worlds in steps show the weave of their own heights: later there.)
    var cliff = 0.0;
    var worn = 0.0;
    if (up_close()) { cliff = smoothstep(0.75, 1.15, slope + mott * 0.25) * near; } else {
        let lean = slope * (1.0 + 0.45 * smoothstep(20.0, 400.0, soil.texel)) + 0.16 * mott - select(0.0, 0.20, stepped(mono));
        cliff = smoothstep(0.66, 0.86, lean) * near;
        worn = smoothstep(0.42, 0.62, lean) * near;
    }
    // (Sand slides off what is steeper than it can lie.)
    if (DRY) { cliff *= 1.0 - (1.0 - wall_) * sandy(soil.make.z) * smoothstep(1.7, 1.0, length(big.yz + lift_g)); worn *= 1.0 - sandy(soil.make.z); }
    // Debris heaped at its foot.
    cliff = max(cliff, wall_ * near) * (1.0 - 0.85 * wall_ * smoothstep(1.0, 0.3, over_foot / (9.0 + 16.0 * n64 + 5.0 * n16 + 4.0)));
    worn *= 1.0 - cliff;
    if (up_close()) {
        let ledge = 0.8 + 0.35 * sin(h * 0.35 + n64 * 5.0) * smoothstep(3.0, 0.8, fp) + 0.3 * mott;
        alb = mix(alb, G.rock.rgb * ledge, cliff * 0.9);
    } else if (cliff + worn > 0.0) {
        // The rock itself, greyer than the ground it feeds; and the scree it sheds, paler, which
        // thins the grass out before it is gone.
        let grey = dot(G.rock.rgb, vec3f(0.30, 0.50, 0.20));
        let stone = mix(G.rock.rgb, vec3f(grey) * vec3f(1.02, 1.0, 0.97), 0.45);
        alb = mix(alb, stone * (1.02 + 0.25 * mott), 0.62 * worn);
        alb = mix(alb, stone * (0.88 + 0.22 * mott), cliff * 0.95);
    }
    // (At the height of the mesh: that of the fields leaps from texel to texel down a wall.)
    var wall = Wall(vec3f(1.0), vec3f(0.0), 0.0, h);
    if (cliff > 0.01 && !up_close()) {
        wall = wall_of(lp, locate(p).z, fp);
        // (Its ledges and clefts are those of a wall: on a mere steep slope they would run round the
        // mountain like the lines of a map.)
        let sheer = max(wall_, smoothstep(0.95, 1.7, slope));
        wall.dark *= mix(0.12, 1.0, sheer);
        wall.g *= mix(0.40, 1.0, sheer);
    }
    let wall_h = mix(h, locate(p).z, select(0.0, smoothstep(0.75, 1.1, slope), walls));
    if (mono >= CASCADE && near > 0.0) { 
        // (On most walls, the colours of its beds alone, at one point of the lattice where all its
        // other patterns are still: what the wall is broken into, and stained with, is `wall_of`.)
        let still = walls && ((mono >= 34 && mono <= 44) || (mono >= 47 && mono <= 58) || mono >= 62);
        alb = mix(alb, ocean_cliff(mono, alb, select(lp, vec3f(8192.0), still), select(wall_h, wall.y, still), slope, cliff, fp), near);
    }
    if (mono > 0) { n = slope_normal(q, g + lift_g + own_g * (1.0 - cliff)); }
    n = normalize(mix(n, wall_n, max(stands_, wall_)));
    if (!up_close()) {
        // The grain of the ground takes the light too: clods and tufts, and more so bare rock.
        let grain = w16.yzw * 0.05 + w4.yzw * 0.06 + w1.yzw * 0.04;
        let k = 0.45 * near * (1.0 - 0.7 * woods) * select(1.0, 1.0 - 0.75 * sandy(soil.make.z), DRY) * (1.0 - cliff);
        n = normalize(n - vec3f(dot(grain, G.t1.xyz), 0.0, dot(grain, G.t2.xyz)) * k);
        if (cliff > 0.0) {
            // Rock: spurs, blocks and cracks, and beds that stand out one over the other.
            let rock = w16.yzw * 0.22 + w4.yzw * 0.20 + w1.yzw * 0.10;
            let lean = rock + wall.g - to_fixed(n) * dot(rock + wall.g, to_fixed(n));
            n = normalize(n - vec3f(dot(lean, G.t1.xyz), dot(lean, G.up.xyz), dot(lean, G.t2.xyz)) * cliff * near);
            alb *= mix(vec3f(1.0), wall.tone * (1.0 - 0.62 * wall.dark) * (1.0 + 0.24 * n16 + 0.16 * n4), cliff * near);
            pent = wall.dark * cliff * near;
        }
    }
    // Under the trees, and the canopy itself where they are too far to be drawn one by one.
    let far_wood = smoothstep(G.flora.y * 0.65, G.flora.y * 0.95, dist);
    let canopy = woods * near * (1.0 - cliff) * (1.0 - 0.6 * worn);
    if (canopy > 0.0) {
        let c8 = wave_at(lp, 8.0);
        let c16 = wave_at(lp + 7.0, 16.0);
        let show = smoothstep(1.2, 3.5, 8.0 / fp);
        let crowns = 1.0 + show * (0.55 * c8.x + 0.45 * c16.x);
        let floor_col = mix(select(G.wood.rgb * 0.45, vec3f(0.078, 0.055, 0.034), DRY), bare * 0.35, 0.3 + 0.3 * n4);
        alb = mix(alb, mix(floor_col, alb * crowns * (0.62 + 0.25 * n64), far_wood), smoothstep(0.1, 0.6, canopy) * mix(usual_floor(), 1.0, far_wood));
    }
    if (up_close() && near > 0.0) {
        let sk = skin(mono, alb, n, lp, at_h, cliff, soil, canopy * far_wood, fp);
        alb = sk.alb;
        n = sk.n;
    }
    // Snow: what the fields hold, and the season's.
    let cover = seasonal_cover(dir_at(q), select(unraised(max(h, 0.0) / G.up.w - datum()), max(h, 0.0) / G.up.w - datum(), up_close()));
    let snow = max(cover.x, soil.mat.y * near) * (1.0 - cliff * 0.8);
    // Fresh and wind-packed snow.
    alb = mix(alb, vec3f(0.82, 0.85, 0.9) * mix(1.0, 0.8 + 0.14 * mott, near), snow);
    // (A little darker than it is, or the light would leave nothing of its shapes.)
    alb *= 1.0 - 0.20 * snow * near;
    // What it is made of.
    var open = 1.0;
    var blades = 0.0;
    // How it shines: roughness, water lying on it, and the sun left by its own relief.
    var rough = 0.9;
    var film = 0.0;
    var own_lit = 1.0;
    // Wet near the pools and the shore, and where the rains are heavy.
    var soaked = 0.0;
    if (near > 0.0 && fp < 0.35) {
        soaked = max(smoothstep(0.02, 0.30, soil.mat.x), smoothstep(1.6, 0.3, at_h) * step(0.0, h) * select(0.0, 1.0, big.x < 2.0));
        if (!DRY) { soaked = max(soaked, 0.55 * smoothstep(0.55, 0.95, soil.mat.z)); }
        soaked *= near * smoothstep(0.35, 0.15, fp);
    }
    if (!up_close() && near > 0.0) {
        let on = near * (1.0 - far_wood * canopy);
        if (on > 0.02) {
            var sand = 0.0;
            if (DRY) { sand = sandy(soil.make.z); } else if (!TROPIC && mono == 0) { sand = smoothstep(0.15, 0.6, soil.make.z); }
            sand *= 1.0 - wall_;
            let at = select(lp, G.base.xyz + to_fixed(p), walls);
            lay_matter(select(place(q, 0.0), p, walls || slope > 0.45));
            if (fp < 0.35) {
                sunlit = reached > 0.02;
                // (In the shade of the woods only what lies at one's feet.)
                delve = 1.0 - select(0.0, smoothstep(0.004, 0.010, fp), !sunlit || canopy > 0.5);
                look_along(v, soaked);
            }
            // (Laid by the broad lie of the land: each ripple of a dune would turn the tile its way.)
            let lie_n = normalize(mix(slope_normal(q, big.yz + lift_g), mix(mesh_n, wall_n, smoothstep(0.10, 0.50, fp)), smoothstep(0.6, 1.0, slope)));
            let m = dressed(alb, at, lie_n, vec4f(woods, grass, sand, soil.make.w), slope - select(0.0, 0.25, stepped(mono)), cliff, clamp(snow, 0.0, 1.0), to_fixed(over_x), to_fixed(over_y), fp);
            alb = mix(alb, m.alb, on);
            let g3 = m.g - to_fixed(n) * dot(m.g, to_fixed(n));
            n = normalize(n - vec3f(dot(g3, G.t1.xyz), dot(g3, G.up.xyz), dot(g3, G.t2.xyz)) * on * mix(0.85, 1.15, smoothstep(0.03, 0.01, fp)));
            open = mix(1.0, m.open, on) * (1.0 - 0.45 * pent);
            blades = m.turf * on;
            rough = mix(rough, m.rough, on);
            film = m.wet * on;
            own_lit = mix(1.0, m.lit, on);
        }
    }

    if (up_close() && near > 0.0) { rough = mix(0.80, 0.34, smoothstep(0.55, 0.15, at_h)); }
    if (film > 0.0) { n = normalize(mix(n, up_l, film)); }
    let ndl = max(dot(n, G.sun.xyz), 0.0);
    // (What is turned away from the sun has no use for shadows.)
    var shade = reached;
    if (up_close() && ndl > 0.0) { shade = sun_at(q, p, up_l, base_h, fp, near) * cs; }
    let ao = open * mix(1.0, 0.65 + 0.35 * clamp(dot(n, up_l), 0.0, 1.0), near) * (1.0 - 0.3 * canopy * (1.0 - far_wood));
    shade *= own_lit;
    col = alb / PI * L.sun * ndl * shade * mix(1.0, open, 0.5);
    // Grass with the sun behind it glows.
    col += alb / PI * L.sun * vec3f(1.05, 1.10, 0.55) * shade * blades * (0.10 + 0.55 * pow(max(dot(-v, G.sun.xyz), 0.0), 4.0)) * max(G.sun.y + 0.1, 0.0);
    // (From high up, the flat light of the view from orbit.)
    var round = around(n, L) * hemmed(q, mix(base_h, max(base_h, locate(p).z), stood), near);
    // (Under the trees little of the sky is left.)
    if (!up_close()) { round *= 1.0 - 0.45 * canopy * (1.0 - far_wood) * smoothstep(400.0, 100.0, dist); }
    col += alb * select(mix(L.sky, round, near), round, up_close()) * ao;
    // What the surface itself throws back: the sun, and the sky at a grazing angle.
    let shines = near * smoothstep(0.35, 0.12, fp) * (1.0 - far_wood * canopy);
    // (Dry ground in the dark of the woods has nothing to mirror.)
    if (shines > 0.02 && (reached > 0.02 || up_close() || canopy < 0.5 || film > 0.05)) {
        let k = shines;
        let f0 = mix(0.04, 0.02, max(film, snow));
        let nv = clamp(dot(n, v), 0.02, 1.0);
        var r = reflect(-v, n);
        r.y = abs(r.y);
        var sky = vec3f(0.0);
        if (film > 0.3) { sky_from = dir_at(q) * G.t1.w; sky = sea_sky(r, L); } else { sky = sky_towards(normalize(r + up_l * rough * rough), L); sky = 0.28 * mix(sky, vec3f(dot(sky, vec3f(0.33))), 0.6); }
        let hid = ao * ao * mix(1.0, 0.12, canopy) * mix(0.5, 1.0, own_lit);
        col += k * (L.sun * shade * sun_shine(n, v, G.sun.xyz, rough, f0) + sky * hid * sky_share(nv, rough, f0) * (1.0 - 0.6 * smoothstep(0.6, 0.9, rough)));
        if (snow > 0.4 && ndl > 0.0) { col += k * snow * L.sun * shade * sparkle(n, v, fp) * 1.6; }
    }
    if (mono == GLASS) { col += glass_shine(n, v, L, smoothstep(0.3, 0.7, soil.make.z) * (1.0 - woods) * near * (1.0 - snow) * 0.8, shade); }
    let night = night_life(mono);
    if (night > 0.0) { col += alb * u.bio.rgb * night * 0.012; col += ground_glow(lp, soil, fp) * night * (1.0 - snow) * (1.0 - cliff); }
    if (foggy(mono)) { col = mix(col, fog_light(L), fog_bank(mono, in.rel, max(h, 0.0), lp)); }
    return vec4f(by_hand(col, hand_at(HAND_LAND, 0)), max(dist * 1e-3, 1e-6));
}

// What is under the pointer (touches.rs).
@fragment
fn fs_pick_land(in: LandOut) -> @location(0) vec4f {
    let level = in.level & 31u;
    if (level > 0u) {
        let side = sheet_side(in.level);
        let s = G.base.w * f32(1u << (level - 1u)) * (grid_side() / side);
        let d = abs(in.q - grid_centre(s));
        if (max(d.x, d.y) < side * 0.5 * s) { discard; }
    }
    let sea = in.level >= 32u || (!up_close() && macro_relief(in.q).x <= 0.0);
    return vec4f(f32(HAND_LAND), select(0.0, 1.0, sea), length(in.rel) * 1e-3, 1.0);
}
