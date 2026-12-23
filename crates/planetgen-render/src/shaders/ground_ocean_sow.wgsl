// What the ocean worlds of one flora grow, on land and in the sea. As mono_pick (ground_sow.wgsl).

// One thing, or none, to a block of `n` cells a side: true in its cell. `h`: its own numbers.
struct Site { here: bool, h: vec4f }
fn site(cell: vec2<i32>, n: i32, salt: i32) -> Site {
    let block = floor(vec2f(cell) / f32(n));
    let h = cell_hash(vec2<i32>(block) + vec2<i32>(500009 + salt * 7919, -300007));
    let at = vec2<i32>(block) * n + vec2<i32>(h.xy * f32(n));
    return Site(all(cell == at), h);
}

// Which kinds stream with the wind or the current instead of standing any way round.
fn drawn_out(b: i32, kind: i32) -> bool {
    switch (b) {
        case CLIFFS: { return kind == 0; }
        case KELP: { return kind == 1 || kind == 2; }
        case PINKSEA, SILT, TIDES: { return kind == 2; }
        case COLUMNS, SHELLS: { return kind == 1; }
        case STORMS: { return kind == 0 || kind == 2; }
        default: { return false; }
    }
}

// On the sea: rafts of weed, heads of coral, pillars of rock. `depth` metres.
fn sea_pick(b: i32, s: Spot, depth: f32) -> Pick {
    let none = Pick(-1, 0.0);
    let cover = s.make.x;
    let drift = wave_at(s.p + 7.0, 64.0).x + 0.6 * wave_at(s.p, 256.0).x;
    let raft = smoothstep(0.15, 0.6, cover + 0.55 * drift);
    // Pillars stand in families off some of the coasts.
    let rocky = smoothstep(0.0, 0.2, wave_at(s.p + 301.0, 1024.0).x + 0.4 * wave_at(s.p + 91.0, 256.0).x) * smoothstep(70.0, 25.0, depth) * smoothstep(0.5, 3.0, depth);
    var stack = -1;
    var tall = vec2f(12.0, 46.0);
    var many = 0.7;
    switch (b) {
        case CASCADE: { stack = 2; }
        case CLIFFS: { stack = 2; many = 1.3; tall = vec2f(16.0, 70.0); }
        case KELP: { stack = 3; many = 0.4; tall = vec2f(8.0, 26.0); }
        case COLUMNS: { stack = 0; many = 1.4; tall = vec2f(9.0, 42.0); }
        case TIDES: { stack = 7; many = 0.25; tall = vec2f(6.0, 20.0); }
        case SHELLS: { stack = 3; many = 0.7; tall = vec2f(8.0, 30.0); }
        case ISLES: { stack = 3; many = 0.6; tall = vec2f(14.0, 55.0); }
        default: {}
    }
    if (stack >= 0) {
        let t = site(s.cell, 13, 1);
        if (t.here && t.h.z < rocky * many) { return Pick(stack, mix(tall.x, tall.y, t.h.w * t.h.w)); }
    }
    switch (b) {
        case KELP: { if (s.r < raft * 0.5) { return Pick(2, 0.62); } }
        case PINKSEA: {
            if (s.r < raft * 0.3) { return Pick(2, 0.5); }
        }
        case SILT: {
            if (depth < 12.0 && s.r < smoothstep(0.0, 0.25, drift) * 0.8) { return Pick(1, 3.2); }
            if (s.r < raft * 0.4) { return Pick(2, 0.5); }
        }
        case CASCADE: { if (s.r < raft * 0.25) { return Pick(-1, 0.0); } }
        case TIDES: { if (depth < 10.0 && s.r < 0.02) { return Pick(5, 1.6); } }
        case SHELLS: { if (depth < 14.0 && s.r < 0.10 * smoothstep(0.0, 0.3, drift)) { return Pick(0, 3.4); } }
        case REEFS: {
            // The highest heads come out of the water.
            if (s.r < smoothstep(0.35, 0.8, cover + 0.5 * drift) * 0.2) { return either(Pick(2, 1.5), Pick(6, 0.9), s.k > 0.55); }
        }
        case ISLES, CLIFFS, COLUMNS: { if (depth < 12.0 && s.r < 0.035 * smoothstep(0.0, 0.25, drift)) { return Pick(5, 1.2 + 4.0 * s.k); } }
        default: {}
    }
    return none;
}

fn ocean_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    let boulder = Pick(5, mix(0.8, 5.0, s.k * s.k * s.k));
    // Deep pools stay clear but for the reeds and pads of the mud lands.
    if (s.water > 0.3 && b != SILT) { return none; }
    let cold = 1.0 - smoothstep(1.0, 9.0, s.tc);
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let tide = strand_of(s.p, h);
    let green = smoothstep(0.0, 0.18, s.m) * s.alive;
    let woods = smoothstep(0.08, 0.5, s.woods + 0.35 * grove) * s.alive * (1.0 - tide);
    let still = smoothstep(0.95, 0.6, s.slope);
    switch (b) {
        case CASCADE: {
            // Old rain forest: great conifers, their dead lying under them.
            let t = woods * 0.88;
            if (left < t) {
                if (s.k < 0.03) { return Pick(3, 24.0); }
                if (s.k < 0.06) { return Pick(7, 1.4); }
                if (s.k < 0.78) { return Pick(0, 36.0 * mix(0.5, 1.0, smoothstep(-6.0, 1.0, s.tc))); }
                return Pick(1, 17.0);
            }
            left -= t;
            if (left < 0.45 * green * (1.0 - tide)) { return either(Pick(6, 1.7), Pick(4, 2.1), s.k > 0.65); }
            left -= 0.45 * green * (1.0 - tide);
            // Trunks thrown up by the storms.
            if (left < 0.05 * tide * still) { return Pick(7, 0.9); }
            left -= 0.05 * tide * still;
            if (left < 0.03) { return Pick(5, 1.0 + 5.0 * s.k * s.k); }
            left -= 0.03;
        }
        case CLIFFS: {
            let t = max(woods * 0.6, 0.012 * green);
            if (left < t) {
                if (s.k < 0.03) { return Pick(3, 7.0); }
                return either(Pick(0, 6.5), Pick(1, 11.0), s.k < 0.25 && s.woods > 0.5);
            }
            left -= t;
            if (left < 0.34 * green) {
                if (s.k < 0.45) { return Pick(6, 0.55); }
                return either(Pick(7, 0.9), Pick(4, 0.9), s.k > 0.72);
            }
            left -= 0.34 * green;
            if (left < 0.03) { return Pick(5, mix(0.7, 5.5, s.k * s.k * s.k)); }
            left -= 0.03;
        }
        case SILT: {
            let edge = smoothstep(0.02, 0.1, s.water) * smoothstep(0.85, 0.5, s.water);
            let bed = max(edge, smoothstep(-0.05, 0.25, grove + 0.25 * wave_at(s.p + 5.0, 32.0).x) * 0.8) * smoothstep(-6.0, -1.0, s.tc);
            let t = max(smoothstep(0.1, 0.55, s.woods + 0.4 * grove) * 0.6, 0.015 * green) * max(s.alive, edge * 0.5) * (1.0 - tide);
            if (left < t) {
                if (s.k < 0.1) { return Pick(6, 11.0); }
                return either(Pick(0, 16.0), Pick(3, 11.0), s.k > 0.5);
            }
            left -= t;
            if (s.water > 0.55 && left < 0.22) { return Pick(2, 0.35); }
            if (left < bed * 0.75) { return Pick(1, 3.1); }
            left -= bed * 0.75;
            if (left < 0.14 * green * (1.0 - tide)) { return either(Pick(4, 1.8), Pick(7, 1.5), s.k > 0.5); }
            return none;
        }
        case MISTS: {
            let t = woods * 0.85;
            if (left < t) {
                if (s.k < 0.04) { return Pick(3, 13.0); }
                if (s.k < 0.36) { return Pick(0, 9.0); }
                return either(Pick(1, 15.0), Pick(2, 24.0), s.k > mix(0.86, 0.45, cold));
            }
            left -= t;
            if (left < 0.06 * green * (1.0 - tide)) { return Pick(0, 5.0); }
            left -= 0.06 * green * (1.0 - tide);
            if (left < 0.42 * green) { return either(Pick(6, 1.6), either(Pick(7, 0.9), Pick(4, 1.9), s.k > 0.8), s.k > 0.5); }
            left -= 0.42 * green;
        }
        case KELP: {
            let t = max(woods * 0.7, 0.008 * green * (1.0 - tide));
            if (left < t) { return either(Pick(1, 7.5), Pick(0, 11.0), s.k < 0.45 && s.woods > 0.4); }
            left -= t;
            // Wrack thrown on the beach.
            let heap = tide * smoothstep(-0.1, 0.25, wave_at(s.p + 5.0, 32.0).x + 0.4 * grove);
            if (left < 0.22 * heap) { return either(Pick(2, 0.42), Pick(7, 0.9), s.k > 0.6); }
            left -= 0.22 * heap;
            if (left < 0.3 * green * (1.0 - tide)) { return either(Pick(6, 1.1), Pick(4, 1.7), s.k > 0.6); }
            left -= 0.3 * green * (1.0 - tide);
        }
        case PINKSEA: {
            let t = woods * 0.72;
            if (left < t) {
                if (s.k < 0.55) { return Pick(0, 11.0); }
                return either(Pick(1, 13.0), Pick(3, 5.8), s.k > 0.8);
            }
            left -= t;
            let shore = max(tide, 0.25 * smoothstep(0.05, 0.3, grove));
            if (left < 0.3 * shore * smoothstep(-6.0, -1.0, s.tc)) { return either(Pick(3, 1.7), either(Pick(2, 0.35), Pick(7, 1.3), s.k > 0.75), s.k > 0.5); }
            left -= 0.3 * shore * smoothstep(-6.0, -1.0, s.tc);
            if (left < 0.24 * green * (1.0 - tide)) { return either(Pick(6, 1.3), Pick(4, 1.8), s.k > 0.5); }
            left -= 0.24 * green * (1.0 - tide);
        }
        case COLUMNS: {
            // Colonnades along the edges of the flows, single organs beside them.
            let edge = line_at(s.p + 17.0, 1024.0, 0.028) + 0.6 * line_at(s.p + 5.0, 256.0, 0.02) + 0.5 * smoothstep(0.35, 0.8, s.slope);
            if (left < min(edge, 1.0) * 0.75) { return Pick(0, mix(4.5, 15.0, smoothstep(-0.3, 0.4, grove + 0.6 * (s.k - 0.5)))); }
            left -= min(edge, 1.0) * 0.75;
            let t = woods * 0.55;
            if (left < t) {
                if (s.k < 0.05) { return Pick(3, 8.0); }
                return either(Pick(1, 6.5), Pick(2, 14.0), s.k > mix(0.7, 0.35, cold));
            }
            left -= t;
            if (left < 0.2 * green) { return either(Pick(6, 0.6), either(Pick(7, 0.9), Pick(4, 1.2), s.k > 0.8), s.k > 0.6); }
            left -= 0.2 * green;
            if (left < 0.03) { return boulder; }
            left -= 0.03;
        }
        case TIDES: {
            let t = max(woods * 0.7, smoothstep(0.2, 0.45, grove) * 0.2 * green) * (1.0 - tide) * smoothstep(0.004, 0.009, h / G.up.w);
            if (left < t) {
                if (s.tc > 17.0 && s.k < 0.4) { return Pick(3, 11.0); }
                return either(Pick(0, 11.0), Pick(1, 15.0), s.k > mix(0.8, 0.4, cold));
            }
            left -= t;
            let wet = smoothstep(0.1, 0.4, s.water);
            if (left < tide * (0.012 + 0.05 * smoothstep(0.1, 0.35, grove))) { return either(Pick(2, 0.3), Pick(5, 0.6 + 1.6 * s.k), s.k > 0.7); }
            left -= tide * (0.012 + 0.05 * smoothstep(0.1, 0.35, grove));
            if (left < 0.34 * green * (1.0 - tide) * (1.0 - wet)) { return either(Pick(6, 1.0), Pick(4, 1.3), s.k > 0.75); }
            left -= 0.34 * green * (1.0 - tide) * (1.0 - wet);
            if (tide > 0.5) { return none; }
        }
        case SHELLS: {
            let bank = smoothstep(-0.05, 0.25, grove + 0.4 * wave_at(s.p + 91.0, 512.0).x);
            let c = max(tide * (0.12 + 0.5 * bank), 0.05 * bank) * still;
            if (left < c) { return either(Pick(7, 1.5), Pick(0, 3.6), s.k > 0.72); }
            left -= c;
            let t = woods * 0.55;
            if (left < t) { return either(Pick(1, 6.0), Pick(2, 7.0), s.tc > 14.0 && s.k > 0.5); }
            left -= t;
            if (left < 0.16 * green * (1.0 - tide)) { return either(Pick(6, 0.6), Pick(4, 1.2), s.k > 0.4); }
            left -= 0.16 * green * (1.0 - tide);
        }
        case REEFS, ISLES: {
            let e = h / G.up.w;
            let belt = (1.0 - smoothstep(0.004, 0.011, e)) * smoothstep(8.0, 14.0, s.tc);
            // Palms lean over the beach before the wood begins.
            let t = max(woods * 0.86, belt * 0.3 * smoothstep(0.95, 0.4, tide) * smoothstep(-0.25, 0.2, grove) * s.alive);
            if (left < t) {
                if (s.k < mix(0.22, 0.9, belt)) { return either(Pick(1, 12.0), Pick(0, 15.0), s.tc > 9.0); }
                let high = select(2, 3, b == REEFS);
                return either(Pick(1, 14.0), Pick(high, 25.0), s.tc > 15.0 && fract(s.k * 9.7) > 0.5);
            }
            left -= t;
            if (left < 0.3 * green * (1.0 - tide)) { return either(Pick(select(6, 7, b == REEFS), 1.5), Pick(4, 2.0), s.k > 0.5); }
            left -= 0.3 * green * (1.0 - tide);
            if (left < 0.012 * tide) { return either(Pick(5, 0.8), Pick(select(7, 2, b == REEFS), 0.7), s.k > 0.5); }
            if (tide > 0.6) { return none; }
            left -= 0.012 * tide;
        }
        default: { return none; }
    }
    if (left < s.rocks * 0.7 * smoothstep(0.2, 0.05, s.water)) { return boulder; }
    return none;
}
