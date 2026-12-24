// What the wet tropical worlds of one flora grow, on land and on the water. As ocean_pick and
// sea_pick (ground_ocean_sow.wgsl).

// On the sea. `depth` metres.
fn tropic_sea_pick(b: i32, s: Spot, depth: f32) -> Pick {
    let none = Pick(-1, 0.0);
    let cover = s.make.x;
    let drift = wave_at(s.p + 7.0, 64.0).x + 0.6 * wave_at(s.p, 256.0).x;
    switch (b) {
        case ATOLLS: {
            // Palms on the islets, heads of coral breaking the surface around them.
            let isle = smoothstep(0.55, 0.8, s.make.y + 0.10 * drift);
            if (s.r < isle * 0.34) {
                if (s.k < 0.62) { return Pick(0, 14.0); }
                return either(Pick(4, 1.8), Pick(6, 1.2), s.k > 0.8);
            }
            if (s.make.y > 0.3) { return none; }
            if (s.r < smoothstep(0.35, 0.8, cover + 0.5 * drift) * 0.14) { return Pick(2, 1.3); }
        }
        case MANGROVE: {
            // Standing in the water on their roots.
            if (s.r < smoothstep(0.35, 0.75, cover + 0.25 * drift) * 0.85) { return Pick(0, 10.0); }
        }
        case LILIES: {
            let bed = smoothstep(0.1, 0.5, cover + 0.45 * drift);
            if (s.r < bed * 0.34) { return Pick(0, mix(0.35, 1.05, s.k)); }
            if (s.r < bed * 0.40) { return Pick(1, 3.4); }
            if (depth < 9.0 && s.r < 0.4 + 0.45 * smoothstep(0.1, 0.35, drift)) { return Pick(2, 4.6); }
        }
        case ALOFT: {
            // Living rafts, high over the water.
            let t = site(s.cell, 9, 3);
            if (t.here && t.h.z < smoothstep(0.1, 0.6, cover) * 0.4) { return Pick(3, mix(70.0, 190.0, t.h.w)); }
        }
        case GLOWING: {
            if (depth < 14.0 && s.r < 0.05 * smoothstep(0.0, 0.3, drift)) { return Pick(6, 1.6); }
        }
        case SINKHOLES, TEPUIS, STORMS: {
            if (depth < 12.0 && s.r < 0.03 * smoothstep(0.0, 0.25, drift)) { return Pick(5, 1.0 + 3.0 * s.k); }
        }
        case GLASS: {
            // Blades of glass the sea has not worn down yet.
            if (depth < 22.0 && s.r < 0.10 * smoothstep(0.05, 0.3, drift)) { return Pick(2, 2.0 + 6.0 * s.k); }
        }
        case VENTS: {
            let t = site(s.cell, 15, 2);
            if (depth < 60.0 && t.here && t.h.z < smoothstep(0.5, 0.9, cover)) { return Pick(3, mix(12.0, 34.0, t.h.w)); }
        }
        default: {}
    }
    return none;
}

fn tropic_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    let boulder = Pick(5, mix(0.8, 5.0, s.k * s.k * s.k));
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let tide = strand_of(s.p, h);
    let green = smoothstep(0.0, 0.18, s.m) * s.alive;
    let woods = smoothstep(0.08, 0.45, s.woods + 0.25 * grove) * s.alive * (1.0 - tide);
    let still = smoothstep(0.95, 0.6, s.slope);
    let own = s.make.z;
    // Shallow edges of the pools.
    let edge = smoothstep(0.02, 0.1, s.water) * smoothstep(0.85, 0.5, s.water);
    if (s.water > 0.3 && b != LILIES && b != MANGROVE) { return none; }
    // Second draw, for what stands among the first.
    let k2 = fract(s.k * 9.7);
    switch (b) {
        case ATOLLS: {
            let e = h / G.up.w;
            let belt = 1.0 - smoothstep(0.005, 0.016, e);
            let t = max(woods * 0.8, belt * 0.34 * smoothstep(0.95, 0.4, tide) * smoothstep(-0.3, 0.15, grove) * s.alive);
            if (left < t) {
                if (s.k < mix(0.3, 0.92, belt)) { return Pick(0, 16.0); }
                return either(Pick(1, 11.0), Pick(3, 7.0), k2 > 0.7);
            }
            left -= t;
            if (left < 0.26 * green * (1.0 - tide)) { return either(Pick(6, 1.4), Pick(4, 1.9), s.k > 0.5); }
            left -= 0.26 * green * (1.0 - tide);
            // Trunks brought by the storms.
            if (left < 0.02 * max(tide, 0.2) * still) { return either(Pick(7, 0.5), Pick(5, 0.8), s.k > 0.6); }
            if (tide > 0.6) { return none; }
            left -= 0.02;
        }
        case MANGROVE: {
            let low = smoothstep(0.10, 0.05, h / G.up.w);
            let wade = max(s.alive, edge * 0.9) * smoothstep(0.75, 0.4, s.water);
            let t = smoothstep(0.08, 0.42, s.woods + 0.2 * grove) * wade * 0.93;
            if (left < t) {
                if (s.k < 0.02) { return Pick(3, 9.0); }
                if (fract(s.k * 17.3) < low) { return either(Pick(0, 11.0), Pick(2, 10.0), k2 > 0.95); }
                return either(Pick(1, 25.0), Pick(2, 15.0), k2 > 0.8);
            }
            left -= t;
            // Breathing roots come up all around.
            if (left < low * wade * 0.45) { return Pick(7, 0.7); }
            left -= low * wade * 0.45;
            if (left < 0.10 * green) { return either(Pick(6, 1.7), Pick(4, 1.6), s.k > 0.6); }
            if (low > 0.5) { return none; }
            left -= 0.10 * green;
        }
        case TEPUIS: {
            // Nothing holds on the walls.
            if (own > 0.12 && own < 0.93) { return none; }
            if (own > 0.5) {
                // On the tables: pillars of worn rock, rosettes, dwarf woods.
                if (left < smoothstep(0.05, 0.3, grove) * 0.07) { return Pick(3, mix(3.0, 13.0, s.k * s.k)); }
                left -= smoothstep(0.05, 0.3, grove) * 0.07;
                if (left < smoothstep(0.0, 0.35, -grove) * 0.45) { return either(Pick(7, 1.1), either(Pick(4, 1.5), Pick(2, 4.0), k2 > 0.8), s.k > 0.55); }
                left -= smoothstep(0.0, 0.35, -grove) * 0.45;
                if (left < 0.05) { return Pick(5, mix(0.8, 4.0, s.k * s.k)); }
                return none;
            }
            let t = woods * 0.92;
            if (left < t) {
                if (s.k < 0.45) { return Pick(0, 30.0); }
                return either(Pick(1, 19.0), Pick(2, 9.0), k2 > 0.75);
            }
            left -= t;
            if (left < 0.34 * green) { return either(Pick(6, 1.8), Pick(4, 2.1), s.k > 0.6); }
            left -= 0.34 * green;
        }
        case SINKHOLES: {
            if (own > 0.12 && own < 0.93) { return none; }
            let t = woods * 0.88;
            if (left < t) {
                if (s.k < 0.012) { return Pick(3, 11.0); }
                // Great trees where their roots reach the water below.
                if (s.k < 0.14 + 0.5 * step(0.02, own)) { return Pick(1, 25.0); }
                return either(Pick(0, 13.0), Pick(2, 11.0), k2 > 0.78);
            }
            left -= t;
            if (left < 0.28 * green) { return either(Pick(6, 1.5), Pick(4, 2.0), s.k > 0.55); }
            left -= 0.28 * green;
            if (left < 0.03) { return Pick(5, mix(0.7, 4.0, s.k * s.k)); }
            left -= 0.03;
        }
        case SPORES: {
            let ring = colonies(s.p);
            // The oldest caps stand over all the others.
            let g = site(s.cell, 13, 1);
            if (g.here && g.h.z < smoothstep(0.1, 0.5, s.woods) * 0.85 && s.alive > 0.5) { return Pick(select(0, 1, g.h.w > 0.5), mix(38.0, 72.0, g.h.w)); }
            let t = max(smoothstep(0.1, 0.55, s.woods + 0.35 * grove) * 0.62, ring.x * 0.85) * s.alive;
            if (left < t) {
                if (ring.x > 0.5) { return Pick(2, 6.0); }
                if (s.k < 0.36) { return Pick(0, 16.0); }
                if (s.k < 0.62) { return Pick(1, 21.0); }
                if (s.k < 0.84) { return Pick(2, 8.0); }
                return Pick(3, 8.0);
            }
            left -= t;
            if (left < 0.30 * green) {
                if (s.k < 0.3) { return Pick(6, 2.4); }
                if (s.k < 0.6) { return Pick(7, 1.7); }
                return either(Pick(4, 1.3), Pick(2, 2.2), k2 > 0.5);
            }
            left -= 0.30 * green;
        }
        case ALOFT: {
            // Moored bladders among the trees, whole gardens adrift above them.
            let f = site(s.cell, 11, 3);
            if (f.here && f.h.z < 0.05 + 0.36 * smoothstep(0.2, 0.7, own)) { return Pick(3, mix(80.0, 200.0, f.h.w)); }
            let t = woods * 0.72;
            if (left < t) {
                if (s.k < 0.035) { return Pick(2, 46.0); }
                return either(Pick(0, 13.0), Pick(1, 8.5), k2 > 0.68);
            }
            left -= t;
            if (left < 0.018 * green) { return Pick(2, 30.0); }
            left -= 0.018 * green;
            if (left < 0.30 * green) { return either(Pick(6, 1.6), either(Pick(7, 1.5), Pick(4, 1.8), k2 > 0.5), s.k > 0.5); }
            left -= 0.30 * green;
        }
        case LILIES: {
            // Pads and flowers on the pools, papyrus around, flooded trees.
            if (s.water > 0.55) {
                let bed = smoothstep(-0.25, 0.15, grove + 0.4 * wave_at(s.p + 5.0, 32.0).x);
                if (left < bed * 0.34) { return Pick(0, mix(0.35, 1.0, s.k)); }
                if (left < bed * 0.42) { return Pick(1, 3.2); }
                return none;
            }
            let bank = max(edge, smoothstep(0.02, 0.3, grove + 0.25 * wave_at(s.p + 5.0, 32.0).x) * 0.65);
            let t = smoothstep(0.1, 0.5, s.woods + 0.3 * grove) * 0.7 * max(s.alive, edge * 0.5);
            if (left < t) { return either(Pick(3, 18.0), Pick(6, 12.0), s.k > 0.72); }
            left -= t;
            if (left < bank * 0.7) { return Pick(2, 4.4); }
            left -= bank * 0.7;
            if (left < 0.25 * green) { return either(Pick(7, 1.5), Pick(4, 1.8), s.k > 0.5); }
            return none;
        }
        case GLASS: {
            let flow = smoothstep(0.25, 0.7, own);
            // Pressure ridges bristle with blades of glass.
            let ridge = max(line_at(s.p + 17.0, 512.0, 0.04), line_at(s.p + 5.0, 256.0, 0.03) * 0.7) + 0.12 * smoothstep(0.1, 0.35, grove);
            if (left < flow * ridge * 0.6 * still) { return Pick(select(7, 2, s.k > 0.6), select(1.4, 4.6, s.k > 0.6) * (0.6 + k2)); }
            left -= flow * ridge * 0.6 * still;
            let t = woods * mix(0.93, 0.6, flow);
            if (left < t) {
                if (s.k < 0.40) { return Pick(0, 28.0); }
                return either(Pick(1, 8.0), Pick(3, 15.0), k2 > 0.45);
            }
            left -= t;
            if (left < 0.42 * green * (1.0 - 0.88 * flow)) { return either(Pick(6, 1.9), Pick(4, 2.0), s.k > 0.35); }
            left -= 0.42 * green * (1.0 - 0.88 * flow);
            if (left < 0.05 * flow) { return Pick(5, mix(0.6, 3.6, s.k * s.k)); }
            left -= 0.05 * flow;
        }
        case STORMS: {
            // Bent, broken, or laid down side by side.
            let down = smoothstep(0.45, 0.15, s.woods) * green;
            let t = woods * 0.86;
            if (left < t) {
                if (s.k < 0.06) { return Pick(3, 14.0); }
                return either(Pick(0, 13.0), Pick(1, 16.0), k2 > 0.5);
            }
            left -= t;
            if (left < down * 0.20 * still) { return either(Pick(2, 0.85), Pick(3, 7.0), s.k > 0.8); }
            left -= down * 0.20 * still;
            if (left < 0.012 * green) { return Pick(0, 9.0); }
            left -= 0.012 * green;
            if (left < 0.32 * green) { return either(Pick(6, 1.4), either(Pick(4, 1.5), Pick(7, 1.8), k2 > 0.6), s.k > 0.45); }
            left -= 0.32 * green;
        }
        case VENTS: {
            let crust = smoothstep(0.2, 0.7, own);
            // Geysers on the white ground, one to a few hectares.
            let v = site(s.cell, 9, 2);
            if (v.here && v.h.z < crust * 0.20) { return Pick(3, mix(9.0, 40.0, v.h.w * v.h.w)); }
            if (crust > 0.4) {
                if (left < 0.009 * still * smoothstep(-0.1, 0.3, grove)) { return Pick(7, 0.8 + 1.7 * s.k); }
                return none;
            }
            let t = woods * 0.9;
            if (left < t) {
                if (s.k < 0.5) { return Pick(0, 26.0); }
                return either(Pick(2, 8.0), Pick(1, 13.0), k2 > 0.62);
            }
            left -= t;
            if (left < 0.36 * green) { return either(Pick(6, 1.8), Pick(4, 1.9), s.k > 0.55); }
            left -= 0.36 * green;
        }
        case GLOWING: {
            let t = woods * 0.84;
            if (left < t) {
                if (s.k < 0.48) { return Pick(0, 18.0); }
                if (s.k < 0.72) { return Pick(1, 12.0); }
                return either(Pick(3, 8.5), Pick(2, 6.0), k2 > 0.72);
            }
            left -= t;
            if (left < 0.42 * green) {
                if (s.k < 0.35) { return Pick(4, 1.7); }
                if (s.k < 0.6) { return Pick(7, 1.8); }
                return either(Pick(6, 2.0), Pick(2, 1.9), k2 > 0.5);
            }
            left -= 0.42 * green;
        }
        default: { return none; }
    }
    if (left < s.rocks * 0.6 * smoothstep(0.2, 0.05, s.water)) { return boulder; }
    return none;
}

fn near_pick(b: i32, s: Spot, h: f32) -> Pick { return Pick(-1, 0.0); }
fn close_reach(kind: i32, size: f32) -> f32 { return 0.0; }
