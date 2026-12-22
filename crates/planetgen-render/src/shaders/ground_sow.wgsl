// What the worlds of one flora grow (Preset::biota), in place of the usual woods: which of the
// eight kinds of flora.rs (`slots`) a cell holds, and how tall.

struct Pick { kind: i32, size: f32 }

struct Spot {
    r: f32,       // the draw that says whether something grows
    k: f32,       // the one that says what
    p: vec3f,     // on the noise lattice
    cell: vec2<i32>,
    tc: f32,
    m: f32,
    woods: f32,
    make: vec4f,
    water: f32,
    alive: f32,
    rocks: f32,   // chance of a boulder on any world
    slope: f32,
}

fn either(no: Pick, yes: Pick, c: bool) -> Pick {
    if (c) { return yes; }
    return no;
}

fn mono_pick(b: i32, s: Spot) -> Pick {
    // Draws in turn: each kind takes its share of the cells.
    var left = s.r;
    let none = Pick(-1, 0.0);
    let boulder = Pick(5, mix(0.8, 5.0, s.k * s.k * s.k));
    let cold = 1.0 - smoothstep(1.0, 9.0, s.tc);
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let green = smoothstep(0.03, 0.2, s.m) * s.alive;
    switch (b) {
        case RETINAL: {
            // Within the great vessels, lanes and glades between the strands.
            let v = max(s.woods * mix(0.2, 0.9, smoothstep(-0.12, 0.2, abs(grove) - 0.35 * wave_at(s.p + 61.0, 512.0).x)), capillaries(s.p) * 0.95) * s.alive;
            if (left < v * 0.8) {
                if (s.k < 0.62) { return Pick(0, 17.0); }
                if (s.k < 0.8) { return Pick(2, 27.0); }
                return Pick(1, 11.0);
            }
            left -= v * 0.8;
            if (left < v * 0.15 + 0.012 * green) { return Pick(3, 4.0); }
            left -= v * 0.15 + 0.012 * green;
            if (left < 0.035 * green) { return Pick(select(4, 7, s.k > 0.5), 1.8); }
            left -= 0.035 * green;
            if (left < 0.003 * green) { return Pick(6, 11.0); }
            left -= 0.003 * green;
        }
        case WOODED: {
            // Conifers in the cold and on the ridges, tall crowns in the heat, a mix between.
            let t = smoothstep(0.05, 0.45, s.woods + 0.15 * grove) * s.alive * 0.95;
            if (left < t) {
                if (s.k < 0.015) { return Pick(3, 17.0); }
                if (s.k < 0.03) { return Pick(7, 1.1); }
                let c = max(cold, smoothstep(0.02, 0.3, grove) * 0.75);
                if (fract(s.k * 17.3) < c) { return Pick(0, 27.0 * mix(0.45, 1.0, smoothstep(-6.0, 1.0, s.tc))); }
                if (fract(s.k * 5.9) < smoothstep(15.0, 22.0, s.tc) * 0.7) { return Pick(2, 29.0); }
                return Pick(1, 19.0);
            }
            left -= t;
            if (left < 0.4 * green) { return Pick(select(4, 6, s.k > 0.4), 2.0); }
            left -= 0.4 * green;
        }
        case LAKES: {
            // Reeds stand in the shallows, trees keep to the dry ground.
            let edge = smoothstep(0.03, 0.12, s.water) * smoothstep(0.75, 0.45, s.water);
            if (left < edge * 0.85) { return Pick(2, 2.6); }
            left -= edge * 0.85;
            let t = max(smoothstep(0.2, 0.7, s.woods + 0.4 * grove) * 0.8, smoothstep(0.22, 0.45, grove) * 0.4 * smoothstep(0.15, 0.4, s.m)) * s.alive * smoothstep(0.1, 0.02, s.water);
            if (left < t) {
                if (s.k < 0.04) { return Pick(3, 10.0); }
                return either(Pick(1, 12.0), Pick(0, 16.0), s.k > mix(0.7, 0.3, cold));
            }
            left -= t;
            if (left < 0.22 * green) { return either(Pick(6, 1.0), Pick(4, 1.7), s.k > 0.6); }
            left -= 0.22 * green;
            // Erratics, dropped by the ice.
            if (left < 0.006 * smoothstep(0.2, 0.05, s.water)) { return Pick(5, 3.0 + 6.0 * s.k); }
            left -= 0.006;
        }
        case MILD: {
            let t = max(smoothstep(0.15, 0.55, s.woods + 0.35 * grove) * 0.62, smoothstep(0.16, 0.4, grove) * 0.3 * smoothstep(0.1, 0.35, s.m)) * s.alive;
            if (left < t) {
                // One kind to a grove, mostly.
                let kin = fract(wave_at(s.p + 401.0, 512.0).x * 2.3 + 0.5) + (s.k - 0.5) * 0.35;
                if (kin < 0.24) { return Pick(0, 19.0); }
                if (kin < 0.5) { return Pick(2, 13.0); }
                if (kin < 0.74) { return Pick(3, 7.5); }
                return Pick(1, 15.0);
            }
            left -= t;
            if (left < 0.16 * green) { return either(Pick(6, 1.3), Pick(4, 2.0), s.k > 0.45); }
            left -= 0.16 * green;
        }
        case FUNGAL: {
            let ring = colonies(s.p);
            let t = max(smoothstep(0.15, 0.6, s.woods + 0.4 * grove) * 0.62, ring.x * 0.9) * s.alive;
            if (left < t) {
                if (ring.x > 0.5) { return either(Pick(0, 9.0), Pick(1, 6.0), s.k > 0.5); }
                if (s.k < 0.45) { return Pick(0, 17.0); }
                if (s.k < 0.6) { return Pick(2, 34.0); }
                if (s.k < 0.85) { return Pick(1, 9.0); }
                return Pick(3, 8.0);
            }
            left -= t;
            if (left < 0.015 * green) { return Pick(2, 23.0); }
            left -= 0.015 * green;
            if (left < 0.13 * green) { return either(Pick(4, 1.7), Pick(1, 2.6), s.k > 0.45); }
            left -= 0.13 * green;
            // The trees that were there before, long dead.
            if (left < 0.012 * green) { return either(Pick(6, 12.0), Pick(7, 0.9), s.k > 0.7); }
            left -= 0.012 * green;
        }
        case SAKURA: {
            let t = max(smoothstep(0.12, 0.55, s.woods + 0.4 * grove) * 0.66, smoothstep(0.2, 0.45, grove) * 0.35 * smoothstep(0.1, 0.35, s.m)) * s.alive;
            if (left < t) {
                if (s.k < mix(0.05, 0.3, cold)) { return Pick(0, 18.0); }
                if (s.k < 0.72) { return Pick(1, 10.0); }
                if (s.k < 0.9) { return Pick(2, 14.0); }
                return Pick(3, 12.0);
            }
            left -= t;
            if (left < 0.14 * green) { return either(Pick(4, 1.9), Pick(7, 1.2), s.k > 0.6); }
            left -= 0.14 * green;
            if (left < 0.004 * green) { return Pick(6, 0.7); }
            left -= 0.004 * green;
        }
        case MOSSY: {
            let t = smoothstep(-0.3, 0.25, grove + 0.5 * wave_at(s.p + 91.0, 512.0).x) * green * 0.8;
            if (left < t) { return either(Pick(0, 1.5), Pick(1, 3.4), s.k > 0.82); }
            left -= t;
            if (left < 0.1 * green) { return either(Pick(2, 1.6), Pick(7, 1.3), s.k > 0.7); }
            left -= 0.1 * green;
            // A few old trunks, overgrown.
            if (left < 0.004 * green) { return either(Pick(3, 8.0), Pick(6, 1.1), s.k > 0.5); }
            left -= 0.004 * green;
            if (left < 0.02) { return boulder; }
            left -= 0.02;
        }
        case MARSH: {
            let edge = smoothstep(0.02, 0.1, s.water) * smoothstep(0.85, 0.5, s.water);
            let bed = max(edge, smoothstep(0.0, 0.3, grove + 0.2 * wave_at(s.p + 5.0, 32.0).x) * smoothstep(0.4, 0.8, s.make.y) * 0.75);
            let t = max(smoothstep(0.1, 0.55, s.woods + 0.4 * grove) * 0.55, 0.02 * green) * max(s.alive, edge * 0.5);
            if (left < t) {
                if (s.k < 0.09) { return Pick(3, 13.0); }
                if (s.k < 0.72) { return Pick(0, 21.0); }
                return Pick(2, 11.0);
            }
            left -= t;
            if (left < bed * 0.75 * smoothstep(-6.0, -1.0, s.tc)) { return Pick(1, 3.0); }
            left -= bed * 0.75 * smoothstep(-6.0, -1.0, s.tc);
            if (left < 0.12 * green) { return either(Pick(4, 1.8), Pick(7, 1.5), s.k > 0.5); }
            left -= 0.12 * green;
            if (left < 0.006 * green) { return Pick(6, 0.7); }
            return none;
        }
        case CAROTENE: {
            let t = max(smoothstep(0.12, 0.6, s.woods + 0.4 * grove) * 0.82, smoothstep(0.2, 0.45, grove) * 0.35 * smoothstep(0.1, 0.35, s.m)) * s.alive;
            if (left < t) {
                if (s.k < max(cold, 0.24)) { return Pick(0, 21.0 * mix(0.5, 1.0, smoothstep(-6.0, 1.0, s.tc))); }
                if (s.k < 0.78) { return Pick(1, 16.0); }
                return either(Pick(2, 11.0), Pick(3, 9.0), s.tc > 17.0);
            }
            left -= t;
            if (left < 0.16 * green) { return either(Pick(4, 2.0), Pick(7, 1.4), s.k > 0.5); }
            left -= 0.16 * green;
            if (left < 0.004 * green) { return Pick(6, 0.7); }
            left -= 0.004 * green;
        }
        case GIANT: {
            // One giant, or none, to a block of cells: they need the room.
            let block = floor(vec2f(s.cell) / 19.0);
            let h = cell_hash(vec2<i32>(block) + vec2<i32>(500009, -300007));
            let at = vec2<i32>(block) * 19 + vec2<i32>(2 + i32(h.x * 15.0), 2 + i32(h.y * 15.0));
            if (all(s.cell == at)) {
                if (h.z < smoothstep(0.1, 0.45, s.woods) * 0.92 && s.alive > 0.4) { return Pick(2, mix(120.0, 250.0, h.w)); }
                return none;
            }
            let t = smoothstep(0.1, 0.5, s.woods + 0.3 * grove) * s.alive * 0.55;
            if (left < t) {
                if (s.k < 0.012) { return Pick(7, 6.0); }
                if (s.k < max(cold, 0.1)) { return Pick(0, 30.0); }
                return either(Pick(1, 21.0), Pick(3, 42.0), s.k > 0.72);
            }
            left -= t;
            if (left < 0.42 * green) { return either(Pick(4, 3.0), Pick(6, 4.6), s.k > 0.3); }
            left -= 0.42 * green;
        }
        case PETRIFIED: {
            // Dead for ages: neither cold nor drought says where they stand.
            let still = smoothstep(0.95, 0.6, s.slope);
            let t = max(smoothstep(0.1, 0.55, s.woods + 0.45 * grove) * 0.42, 0.012) * still;
            if (left < t) {
                if (s.k < 0.42) { return Pick(0, 16.0); }
                if (s.k < 0.66) { return Pick(1, 2.6); }
                if (s.k < 0.84) { return Pick(2, 17.0); }
                if (s.k < 0.95) { return Pick(6, 5.6); }
                return Pick(7, 1.4);
            }
            left -= t;
            let vein = line_at(s.p + 17.0, 512.0, 0.03);
            if (left < vein * 0.4 * still) { return Pick(3, 2.8); }
            left -= vein * 0.4 * still;
            if (left < 0.02 * green) { return Pick(4, 1.2); }
            left -= 0.02 * green;
        }
        default: { return none; }
    }
    if (left < s.rocks * 0.7 * smoothstep(0.2, 0.05, s.water)) { return boulder; }
    return none;
}
