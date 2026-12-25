// What grows on the arid lands of one landscape each. In place of ground_tropic_sow.wgsl. The water
// plants find (aridworlds.wgsl, own_damp) says who lives where; over 1, a place of its own: flowers,
// crystals, mats, reefs.

fn tropic_sea_pick(b: i32, s: Spot, depth: f32) -> Pick {
    let drift = wave_at(s.p + 7.0, 64.0).x;
    // Rocks awash, domes built by microbes.
    if (b == YOUNG && depth < 7.0 && s.r < smoothstep(0.3, 0.7, s.make.x + 0.4 * drift) * 0.55) { return Pick(1, mix(1.5, 3.4, s.k)); }
    if (b == PROVENCE && depth < 6.0) {
        // Rocks fallen from the cliffs, awash, in heaps under the bold shores.
        let heap = smoothstep(-0.05, 0.25, wave_at(s.p + 133.0, 256.0).x + 0.5 * drift);
        if (s.r < 0.34 * heap) { return Pick(5, mix(1.0, 8.5, s.k * s.k * s.k)); }
        return Pick(-1, 0.0);
    }
    if (medi(b) && depth < 5.0 && s.r < 0.10 * smoothstep(0.10, 0.35, drift)) { return Pick(5, mix(1.5, 6.0, s.k * s.k)); }
    if (b == FOSSIL && depth < 5.0 && s.r < smoothstep(0.4, 0.8, s.make.x + 0.4 * drift) * 0.35) { return Pick(select(0, 2, s.k > 0.5), 2.6); }
    return Pick(-1, 0.0);
}

fn tropic_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let patchy = wave_at(s.p + 57.0, 32.0).x;
    let z = s.make.z;
    let sand = sandy(z);
    // Nothing holds on the walls.
    let still = smoothstep(0.95, 0.6, s.slope) * smoothstep(0.80, 0.45, s.make.w);
    let alive = s.alive * smoothstep(0.85, 0.45, s.make.w);
    if (s.water > 0.5) { return none; }
    let k2 = fract(s.k * 9.7);
    let woods = smoothstep(0.10, 0.55, s.woods + 0.30 * grove) * alive;
    let green = smoothstep(0.04, 0.5, s.make.y + 0.25 * patchy + 0.10 * grove) * alive;
    var stones = 0.6;
    switch (b) {
        case MESAS: {
            if (left < woods * 0.34) {
                if (s.k < 0.72) { return Pick(0, 5.6); }
                return either(Pick(4, 1.9), Pick(1, 5.0), s.k > 0.94);
            }
            left -= woods * 0.34;
            if (left < green * 0.42) {
                if (s.k < 0.55) { return Pick(4, 1.25); }
                return either(Pick(6, 0.75), Pick(7, 1.25), s.k > 0.90);
            }
            left -= green * 0.42;
            // Hoodoos in companies along the feet of the walls.
            let row = smoothstep(0.22, 0.40, wave_at(s.p + 171.0, 256.0).x + 0.4 * patchy) * smoothstep(0.03, 0.12, z) * smoothstep(0.55, 0.40, z);
            if (left < row * 0.030) { return Pick(2, mix(6.0, 24.0, s.k * s.k)); }
            left -= row * 0.030;
            if (left < 0.0012 * still) { return Pick(1, 4.5); }
            left -= 0.0012 * still;
            // Blocks fallen from above.
            stones = 0.5 + 2.2 * smoothstep(0.04, 0.14, z) * smoothstep(0.42, 0.30, z);
        }
        case FOGLAND: {
            if (sand > 0.35) {
                if (left < smoothstep(0.30, 0.05, z) * smoothstep(0.05, 0.35, grove) * 0.05 * s.alive) { return Pick(6, 0.8); }
                return none;
            }
            if (left < woods * 0.26) { return either(Pick(1, 5.2), Pick(4, 1.8), s.k > 0.45); }
            left -= woods * 0.26;
            let fog = smoothstep(0.15, 0.6, s.m) * alive;
            if (left < fog * 0.20 * smoothstep(-0.2, 0.2, patchy)) { return either(Pick(7, 0.55), Pick(4, 1.2), s.k > 0.72); }
            left -= fog * 0.20 * smoothstep(-0.2, 0.2, patchy);
            // Two leaves a thousand years old, one plant here and there on the gravel.
            if (left < 0.006 * still * smoothstep(-0.1, 0.25, grove)) { return Pick(2, 0.9); }
            left -= 0.006 * still * smoothstep(-0.1, 0.25, grove);
            if (left < green * 0.16) { return Pick(6, 0.7); }
            left -= green * 0.16;
            if (left < 0.0012 * still) { return either(Pick(3, 5.5), Pick(0, 6.0), k2 > 0.5); }
            left -= 0.0012 * still;
        }
        case MIDSEA, PROVENCE: {
            let bloom = smoothstep(1.08, 1.22, s.m);
            let gallery = smoothstep(0.93, 0.965, s.m) * (1.0 - smoothstep(1.0, 1.06, s.m));
            let forest = smoothstep(0.70, 0.84, s.m) * (1.0 - bloom) * (1.0 - gallery);
            let maquis = smoothstep(0.42, 0.54, s.m) * smoothstep(0.86, 0.72, s.m);
            let low = smoothstep(0.17, 0.28, s.m) * smoothstep(0.54, 0.42, s.m);
            let gold = smoothstep(0.24, 0.14, s.m) * smoothstep(0.35, 0.65, s.make.y);
            if (left < bloom * alive * 0.86) {
                // Rows of lavender run wild, an almond tree or an olive among them.
                if (s.k > 0.985) { return Pick(1, 5.0); }
                return either(Pick(6, 0.75), Pick(7, 0.55), s.k > 0.90);
            }
            left -= bloom * alive * 0.86;
            // One kind to a wood, mostly: umbrella pines near the sea and on the ridges.
            let kin = 0.5 + 1.15 * wave_at(s.p + 401.0, 1024.0).x + 0.35 * wave_at(s.p + 91.0, 256.0).x + select(0.28 * smoothstep(260.0, 60.0, h), 0.22 + 0.25 * smoothstep(420.0, 120.0, h), b == PROVENCE) + (s.k - 0.5) * 0.45;
            let t = forest * alive * smoothstep(-0.30, 0.10, s.woods - 0.45 + 0.45 * grove);
            if (b == PROVENCE) {
                // Woods with the sun in them: old pines apart from one another, young ones and
                // holm oaks between, clearings of scrub and stone.
                let glade = smoothstep(-0.22, 0.16, patchy + 0.7 * wave_at(s.p + 211.0, 64.0).x + 0.35 * grove) * smoothstep(1.0, 0.55, s.slope);
                let stand_ = t * (0.05 + 0.27 * glade);
                if (left < stand_) {
                    if (s.k < 0.05) { return Pick(2, 12.0); }
                    if (s.k < 0.12) { return Pick(1, 6.5); }
                    return either(Pick(3, mix(5.0, 9.5, k2)), Pick(0, mix(7.0, 15.0, sqrt(k2))), kin > 0.58);
                }
                left -= stand_;
                let under = t * mix(0.46, 0.24, glade);
                if (left < under) { return Pick(4, mix(0.9, 2.9, k2 * k2)); }
                left -= under;
            } else if (left < t * 0.58) {
                if (s.k < 0.035) { return Pick(2, 13.0); }
                return either(Pick(3, 9.5), Pick(0, 13.5), kin > 0.52);
            }
            else { left -= t * 0.58; }
            if (b != PROVENCE && left < t * 0.26) { return either(Pick(4, 1.9), Pick(4, 1.2), k2 > 0.5); }
            if (b != PROVENCE) { left -= t * 0.26; }
            if (left < gallery * woods * 0.55) { return either(Pick(3, 11.0), Pick(4, 3.0), s.k > 0.55); }
            left -= gallery * woods * 0.55;
            // Maquis: shrubs shoulder to shoulder, a small oak or a pine over them.
            if (left < maquis * alive * 0.035) { return either(Pick(3, 5.5), Pick(0, 8.5), kin > 0.6); }
            left -= maquis * alive * 0.035;
            if (left < maquis * alive * 0.78 * smoothstep(-0.42, -0.10, patchy + 0.4 * grove)) { return Pick(4, mix(1.8, 4.2, s.k)); }
            left -= maquis * alive * 0.78 * smoothstep(-0.42, -0.10, patchy + 0.4 * grove);
            // Garrigue: olives, cypresses standing alone, rosemary and thyme between white stones.
            let olives = low * alive * (0.012 + 0.20 * smoothstep(0.08, 0.30, grove + 0.5 * (s.woods - 0.15)));
            if (left < olives) {
                if (s.k < 0.13) { return Pick(2, 11.0); }
                return either(Pick(1, 5.4), Pick(4, 1.6), s.k > 0.80);
            }
            left -= olives;
            if (left < low * alive * 0.48 * smoothstep(-0.30, 0.15, patchy)) {
                if (s.k < 0.52) { return Pick(4, 0.95); }
                return either(Pick(7, 0.6), Pick(6, 0.6), s.k > 0.80);
            }
            left -= low * alive * 0.48 * smoothstep(-0.30, 0.15, patchy);
            // Grassland: lone round oaks, cypresses in single file here and there.
            let lone = gold * alive * (0.0035 + 0.030 * smoothstep(0.12, 0.40, grove + 0.6 * (s.woods - 0.1)));
            if (left < lone) {
                if (s.k < 0.18) { return Pick(2, 12.0); }
                return either(Pick(3, 9.0), Pick(0, 12.0), s.k > 0.80);
            }
            left -= lone;
            if (left < gold * alive * 0.72) { return Pick(7, 0.75); }
            left -= gold * alive * 0.72;
            stones = 0.9 * (1.0 - gold) + 0.8 * low;
        }
        case GULLIED: {
            if (left < woods * 0.28 + green * 0.020) { return either(Pick(0, 5.2), Pick(4, 2.0), s.k > 0.5); }
            left -= woods * 0.28 + green * 0.020;
            if (left < green * 0.60) { return either(Pick(6, 0.7), Pick(4, 0.9), s.k > 0.86); }
            left -= green * 0.60;
            // Caps of hard stone on stems of clay; trunks turned to stone, laid bare.
            let bare = smoothstep(0.35, 0.1, s.make.y) * smoothstep(1.3, 0.8, s.slope);
            let row = smoothstep(0.26, 0.42, wave_at(s.p + 171.0, 256.0).x + 0.4 * patchy) * bare;
            if (left < row * 0.040) { return Pick(2, mix(2.0, 11.0, s.k * s.k)); }
            left -= row * 0.040;
            let logs = smoothstep(0.24, 0.40, wave_at(s.p + 271.0, 512.0).x) * bare;
            if (left < logs * 0.030) { return either(Pick(3, 0.8), Pick(7, 1.0), s.k > 0.75); }
            left -= logs * 0.030;
            if (left < 0.0010 * alive) { return Pick(1, 4.5); }
            left -= 0.0010 * alive;
            stones = 0.35;
        }
        case FLESHY: {
            let wood = max(smoothstep(0.45, 0.85, s.m) * smoothstep(1.2, 1.0, s.m), 0.16 * smoothstep(0.1, 0.3, s.m)) * alive * smoothstep(-0.35, 0.10, grove + s.woods * 0.5);
            if (left < wood * 0.42) {
                // Columns on one hill, candle trees on the next.
                let kin = s.k * 0.5 + 0.25 + 1.1 * wave_at(s.p + 401.0, 512.0).x;
                if (s.k > 0.86) { return Pick(3, 2.6); }
                return either(Pick(0, 11.0), Pick(1, 8.5), kin > 0.5);
            }
            left -= wood * 0.42;
            if (left < green * 0.74) {
                if (s.k < 0.34) { return Pick(4, 0.75); }
                if (s.k < 0.58) { return Pick(3, 1.35); }
                if (s.k < 0.80) { return Pick(2, 1.05); }
                return either(Pick(7, 1.5), Pick(6, 0.6), s.k > 0.92);
            }
            left -= green * 0.74;
        }
        case STRIPED: {
            if (left < woods * 0.34) { return either(Pick(0, 5.4), Pick(4, 1.8), s.k > 0.62); }
            left -= woods * 0.34;
            if (left < green * 0.40) { return either(Pick(6, 0.7), either(Pick(4, 1.1), Pick(7, 1.1), s.k > 0.93), s.k > 0.60); }
            left -= green * 0.40;
            let row = smoothstep(0.28, 0.44, wave_at(s.p + 171.0, 256.0).x + 0.4 * patchy) * still;
            if (left < row * 0.020) { return Pick(2, mix(3.0, 15.0, s.k * s.k)); }
            left -= row * 0.020;
            if (left < 0.0012 * alive) { return Pick(3, 4.8); }
            left -= 0.0012 * alive;
        }
        case VIOLET: {
            // Points of amethyst: thickets in the craters and along the veins, single ones beyond.
            let gem = smoothstep(1.05, 1.25, s.m);
            let few = 0.010 * smoothstep(0.15, 0.35, wave_at(s.p + 171.0, 512.0).x + 0.4 * patchy);
            if (left < max(gem * 0.50, few)) { return either(Pick(7, mix(0.7, 2.4, k2)), Pick(0, mix(3.0, 15.0, k2 * k2 * k2)), s.k > 0.72); }
            left -= max(gem * 0.50, few);
            if (gem > 0.5) { return none; }
            if (left < woods * 0.40) { return either(Pick(1, 7.0), Pick(4, 2.0), s.k > 0.55); }
            left -= woods * 0.40;
            if (left < green * 0.46) {
                if (s.k < 0.40) { return Pick(4, 1.2); }
                return either(Pick(6, 0.8), Pick(3, 1.2), s.k > 0.78);
            }
            left -= green * 0.46;
            if (left < 0.0012 * alive) { return Pick(2, 5.0); }
            left -= 0.0012 * alive;
        }
        case YOUNG: {
            let mats = smoothstep(1.0, 1.2, s.m);
            if (left < mats * still * 0.10 * smoothstep(-0.1, 0.25, grove)) {
                if (s.k < 0.07) { return Pick(2, 26.0); }
                return either(Pick(3, 1.6), Pick(1, 1.3), s.k > 0.45);
            }
            left -= mats * still * 0.10 * smoothstep(-0.1, 0.25, grove);
            // Pillars of fungus over the first green film: the tallest things alive.
            if (left < woods * 0.085) { return Pick(0, 6.5); }
            left -= woods * 0.085;
            if (left < green * (1.0 - mats) * 0.42 * smoothstep(-0.25, 0.2, patchy)) { return either(Pick(4, 0.7), Pick(6, 0.55), s.k > 0.66); }
            left -= green * (1.0 - mats) * 0.42 * smoothstep(-0.25, 0.2, patchy);
            let vents = smoothstep(0.34, 0.46, wave_at(s.p + 171.0, 1024.0).x + 0.3 * grove) * still;
            if (left < vents * 0.004) { return Pick(2, 18.0); }
            left -= vents * 0.004;
            let organ = smoothstep(0.32, 0.42, wave_at(s.p + 271.0, 512.0).x) * smoothstep(0.02, 0.06, z);
            if (left < organ * 0.05) { return Pick(7, mix(2.0, 8.0, s.k)); }
            left -= organ * 0.05;
            stones = 1.3;
        }
        case FOSSIL: {
            let reef = smoothstep(0.95, 1.2, s.m) * still;
            let few = 0.030 * smoothstep(0.10, 0.35, wave_at(s.p + 171.0, 512.0).x + 0.4 * patchy) * still;
            let t = max(reef * 0.52 * smoothstep(-0.35, 0.10, patchy + 0.5 * grove), few);
            if (left < t) {
                // One kind to a garden, mostly.
                let kin = fract(wave_at(s.p + 401.0, 128.0).x * 1.9 + 0.5) + (s.k - 0.5) * 0.4;
                if (kin < 0.32) { return Pick(0, mix(1.4, 5.0, k2 * k2)); }
                if (kin < 0.52) { return Pick(1, mix(0.8, 2.4, k2)); }
                if (kin < 0.74) { return Pick(2, mix(1.0, 3.4, k2)); }
                return Pick(7, mix(0.8, 3.4, k2 * k2));
            }
            left -= t;
            if (left < woods * 0.30) { return either(Pick(3, 5.0), Pick(4, 1.8), s.k > 0.5); }
            left -= woods * 0.30;
            if (left < green * 0.42) { return either(Pick(6, 0.75), Pick(4, 1.1), s.k > 0.62); }
            left -= green * 0.42;
        }
        default: { return none; }
    }
    if (b == PROVENCE) {
        // Scree and fallen blocks where the ground steepens towards the walls.
        let scree = smoothstep(0.28, 0.50, s.slope) * smoothstep(1.05, 0.75, s.slope) * smoothstep(-0.15, 0.20, wave_at(s.p + 133.0, 128.0).x + 0.4 * patchy);
        let shore = smoothstep(9.0, 2.0, h) * smoothstep(0.0, 0.25, wave_at(s.p + 133.0, 256.0).x);
        if (left < max(scree * 0.42, shore * 0.30)) { return Pick(5, mix(0.6, 5.5, s.k * s.k * s.k)); }
        stones *= smoothstep(0.95, 0.55, s.slope);
    }
    if (left < s.rocks * stones * (1.0 - sand)) { return Pick(5, mix(0.5, 4.5, s.k * s.k * s.k)); }
    return none;
}

// How far a plant is drawn leaf by leaf.
fn close_reach(kind: i32, size: f32) -> f32 {
    if (kind < 4) { return 110.0; }
    return clamp(size * 26.0, 7.0, 60.0);
}

// What grows and lies between the shrubs, knee-high and smaller.
fn near_pick(b: i32, s: Spot, h: f32) -> Pick {
    if (b != PROVENCE || s.water > 0.3) { return Pick(-1, 0.0); }
    var left = s.r;
    let bare = smoothstep(0.35, 0.8, s.make.w);
    let patchy = wave_at(s.p + 57.0, 4.0).x + 0.6 * wave_at(s.p + 7.0, 16.0).x;
    let land = smoothstep(1.6, 3.2, h) * smoothstep(1.1, 0.7, s.slope);
    let live = land * (1.0 - bare);
    let k2 = fract(s.k * 9.7);
    // Stones everywhere, more of them on the shore and the screes.
    let loose = 0.09 + 0.18 * smoothstep(3.0, 1.0, h) + 0.24 * max(bare, smoothstep(0.25, 0.5, s.slope)) * smoothstep(1.0, 0.7, s.slope);
    if (left < loose) { return Pick(5, mix(0.05, 0.62, s.k * s.k * s.k)); }
    left -= loose;
    let wood = smoothstep(0.2, 0.6, s.woods);
    let grass = live * mix(0.36, 0.14, wood) * smoothstep(-0.35, 0.20, patchy);
    if (left < grass) { return Pick(7, mix(0.16, 0.42, s.k)); }
    left -= grass;
    // Rosemary, thyme, cistus seedlings.
    let herbs = live * 0.13 * smoothstep(-0.10, 0.30, patchy) * (1.0 - 0.5 * wood);
    if (left < herbs) {
        if (k2 < 0.20) { return Pick(6, mix(0.22, 0.42, s.k)); }
        return Pick(4, mix(0.18, 0.60, s.k));
    }
    return Pick(-1, 0.0);
}
