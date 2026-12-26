// What grows on the grasslands of one landscape each. In place of ground_tropic_sow.wgsl. The water
// plants find (grassworlds.wgsl, own_damp) says who lives where; over 1, a place of its own:
// flowers, granite, cracked mud.

fn tropic_sea_pick(b: i32, s: Spot, depth: f32) -> Pick { return Pick(-1, 0.0); }

fn tropic_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let patchy = wave_at(s.p + 57.0, 32.0).x;
    let z = s.make.z;
    // Nothing holds on the walls.
    let still = smoothstep(0.95, 0.6, s.slope) * smoothstep(0.80, 0.45, s.make.w);
    let alive = s.alive * smoothstep(0.85, 0.45, s.make.w);
    if (s.water > 0.5) { return none; }
    let k2 = fract(s.k * 9.7);
    let woods = smoothstep(0.10, 0.60, s.woods + 0.25 * grove) * alive;
    let green = smoothstep(0.02, 0.45, s.make.y + 0.20 * patchy) * alive;
    let special = smoothstep(1.02, 1.18, s.m);
    let cold = 1.0 - smoothstep(1.0, 9.0, s.tc);
    // (Reeds stand where the water of the ponds begins to show in the fields.)
    let edge = smoothstep(0.02, 0.10, s.water) * smoothstep(0.62, 0.40, s.water);
    var stones = 0.6;
    switch (b) {
        case STEPPE: {
            if (left < woods * 0.60) {
                if (s.k < cold) { return Pick(3, 15.0); }
                // Poplars in rows along the valleys, oaks and birches in the round groves.
                let kin = 0.30 + 0.9 * wave_at(s.p + 401.0, 512.0).x + (s.k - 0.5) * 0.3;
                return either(Pick(0, 11.0), Pick(1, 17.0), kin > 0.42);
            }
            left -= woods * 0.60;
            if (left < woods * 0.16) { return Pick(4, 2.0); }
            left -= woods * 0.16;
            if (left < special * green * 0.62) { return Pick(6, 0.55); }
            left -= special * green * 0.62;
            // Sagebrush on the driest ground, one round bush here and there elsewhere.
            let dry = smoothstep(0.42, 0.18, s.m) * alive;
            let sage = dry * 0.34 * smoothstep(-0.30, 0.15, patchy) + 0.012 * alive;
            if (left < sage) { return Pick(4, mix(0.7, 1.4, s.k)); }
            left -= sage;
            if (left < green * 0.92) { return Pick(2, mix(1.0, 1.35, k2)); }
            left -= green * 0.92;
            // Saltwort, red, round the lakes.
            let salt = smoothstep(0.10, 0.02, s.m) * still;
            if (left < salt * 0.40 * smoothstep(-0.2, 0.2, patchy)) { return Pick(7, 0.45); }
            left -= salt * 0.40 * smoothstep(-0.2, 0.2, patchy);
        }
        case PRAIRIE: {
            if (left < edge * 0.80) { return Pick(3, 2.6); }
            left -= edge * 0.80;
            if (left < woods * 0.44) {
                let kin = 0.35 + 1.0 * wave_at(s.p + 401.0, 512.0).x + (s.k - 0.5) * 0.5;
                return either(Pick(0, 14.0), Pick(1, 10.5), kin > 0.40);
            }
            left -= woods * 0.44;
            if (left < woods * 0.10 + 0.010 * green) { return Pick(4, 1.9); }
            left -= woods * 0.10 + 0.010 * green;
            if (left < special * green * 0.66) { return Pick(6, mix(0.9, 1.3, k2)); }
            left -= special * green * 0.66;
            let tall = smoothstep(0.42, 0.62, s.m);
            if (left < green * 0.96) { return Pick(2, select(mix(0.95, 1.35, k2), mix(1.35, 2.1, k2), s.k < tall)); }
            left -= green * 0.96;
            stones = 0.25;
        }
        case VELD: {
            if (special > 0.5) {
                // Boulders piled on the kopjes, aloes and candle trees between them.
                if (left < 0.13 * s.alive) { return either(Pick(1, 4.6), either(Pick(7, 6.0), Pick(0, 5.5), s.k > 0.75), s.k > 0.45); }
                left -= 0.13 * s.alive;
                if (left < 0.10 * s.alive) { return Pick(4, 1.6); }
                left -= 0.10 * s.alive;
                if (left < 0.50 * smoothstep(1.3, 0.8, s.slope)) { return Pick(5, mix(1.2, 10.0, s.k * s.k)); }
                left -= 0.50;
                if (left < 0.2 * s.alive) { return Pick(2, 0.8); }
                return none;
            }
            if (left < woods * 0.36) {
                // Flat crowns, one kind to a plain; thorn scrub under them.
                if (s.k < 0.62) { return Pick(0, mix(5.5, 9.0, k2)); }
                return either(Pick(4, 2.6), Pick(7, 6.5), s.k > 0.965);
            }
            left -= woods * 0.36;
            if (left < 0.0030 * green) { return either(Pick(0, 7.5), Pick(1, 4.0), s.k > 0.72); }
            left -= 0.0030 * green;
            // Towns of termites.
            let town = smoothstep(0.16, 0.36, wave_at(s.p + 171.0, 512.0).x + 0.35 * grove) * smoothstep(0.10, 0.3, s.make.y) * still;
            if (left < town * 0.030) { return Pick(3, mix(0.8, 3.2, s.k * s.k)); }
            left -= town * 0.030;
            if (left < green * 0.90) { return either(Pick(2, mix(1.0, 1.45, k2)), Pick(4, 0.9), s.k > 0.955); }
            left -= green * 0.90;
        }
        case SAHEL: {
            if (special > 0.5) { return none; }
            if (left < woods * 0.40) {
                let far_ = smoothstep(0.70, 0.90, s.m);
                if (s.k < 0.018 && s.tc > 15.0) { return Pick(1, 14.0); }
                if (s.k < 0.018 + 0.40 * far_) { return Pick(6, 10.0); }
                return either(Pick(0, mix(4.5, 7.5, k2)), Pick(4, 2.2), s.k > 0.60);
            }
            left -= woods * 0.40;
            let lone = 0.0022 * alive * smoothstep(-0.1, 0.2, grove);
            // A baobab alone on the plain, a dead tree, a termite tower.
            if (left < lone) { return either(Pick(0, 7.0), Pick(1, 14.0), s.k > 0.70 && s.tc > 15.0); }
            left -= lone;
            if (left < 0.0030 * still) { return either(Pick(3, 5.5), Pick(7, 2.6), s.k > 0.55); }
            left -= 0.0030 * still;
            let scrub = (0.012 + 0.10 * smoothstep(0.12, 0.45, s.m)) * alive;
            if (left < scrub) { return Pick(4, mix(0.8, 1.7, s.k)); }
            left -= scrub;
            if (left < green * 0.66) { return Pick(2, mix(0.75, 1.1, k2)); }
            left -= green * 0.66;
            stones = 0.5 + 1.6 * smoothstep(0.10, 0.30, z) * smoothstep(0.62, 0.45, z);
        }
        case ASPENS: {
            let firs = smoothstep(0.68, 0.82, s.m) * (1.0 - special);
            if (left < woods * 0.56) {
                // Mostly the clone, in two lists for there are so many of them; a fir here and there.
                if (s.k < max(firs * 0.94, 0.05)) { return Pick(1, mix(13.0, 23.0, k2)); }
                return Pick(select(0, 3, fract(s.k * 31.7) < 0.28), mix(12.0, 17.0, k2));
            }
            left -= woods * 0.56;
            if (left < woods * 0.14) { return either(Pick(7, 0.9), Pick(4, 1.6), s.k > 0.55); }
            left -= woods * 0.14;
            if (left < 0.004 * green) { return either(Pick(0, 9.0), Pick(1, 9.0), s.k > 0.6); }
            left -= 0.004 * green;
            if (left < special * green * 0.66) { return Pick(6, mix(0.7, 1.0, k2)); }
            left -= special * green * 0.66;
            if (left < 0.02 * green + edge * 0.5) { return Pick(4, 1.7); }
            left -= 0.02 * green + edge * 0.5;
            if (left < green * 0.88) { return Pick(2, mix(0.95, 1.4, k2)); }
            left -= green * 0.88;
        }
        case SANDROCK: {
            // Arches where the walls wear through, hoodoos in companies at their feet.
            let near = smoothstep(0.02, 0.08, z) * smoothstep(0.34, 0.24, z);
            let row = near * smoothstep(0.10, 0.30, wave_at(s.p + 171.0, 512.0).x + 0.3 * grove);
            if (left < row * 0.0011 * still) { return Pick(3, mix(16.0, 44.0, s.k)); }
            left -= row * 0.0011 * still;
            if (left < row * 0.016 * still) { return Pick(6, mix(5.0, 22.0, k2 * k2)); }
            left -= row * 0.016 * still;
            if (special > 0.5) {
                if (left < 0.030 * s.alive) { return either(Pick(0, 4.2), Pick(4, 1.3), s.k > 0.55); }
                left -= 0.030 * s.alive;
                stones = 1.2;
            } else {
                if (left < woods * 0.40) {
                    let tall = smoothstep(0.62, 0.82, s.m);
                    if (s.k < tall * 0.85) { return either(Pick(1, 17.0), Pick(7, 12.0), k2 > 0.72); }
                    return either(Pick(0, 5.4), Pick(4, 1.7), s.k > 0.78);
                }
                left -= woods * 0.40;
                let sage = alive * 0.26 * smoothstep(-0.30, 0.15, patchy) * smoothstep(0.70, 0.35, s.m) + 0.010 * alive;
                if (left < sage) { return Pick(4, mix(0.7, 1.4, s.k)); }
                left -= sage;
                if (left < green * 0.80) { return Pick(2, mix(0.8, 1.2, k2)); }
                left -= green * 0.80;
                stones = 0.5 + 1.8 * near;
            }
        }
        case COPPER: {
            if (left < woods * 0.50) {
                let kin = 0.45 + 1.0 * wave_at(s.p + 401.0, 512.0).x + (s.k - 0.5) * 0.4;
                if (s.k < cold) { return Pick(3, 14.0); }
                return either(Pick(1, 13.0), Pick(0, 8.0), kin > 0.55);
            }
            left -= woods * 0.50;
            if (left < woods * 0.14 + 0.02 * alive) { return either(Pick(4, 1.6), Pick(6, 1.1), s.k > 0.6); }
            left -= woods * 0.14 + 0.02 * alive;
            if (left < special * 0.10 * alive) { return either(Pick(7, 0.5), Pick(6, 0.9), s.k > 0.7); }
            left -= special * 0.10 * alive;
            if (left < green * 0.86) { return Pick(2, mix(0.8, 1.2, k2)); }
            left -= green * 0.86;
            stones = 0.6 + 1.5 * special;
        }
        case CHALK: {
            // Needles of white stone, shoulder to shoulder.
            let teeth = smoothstep(1.20, 1.36, s.m) * still;
            if (left < teeth * 0.52 * smoothstep(-0.45, 0.0, patchy + 0.5 * grove)) { return Pick(3, mix(2.0, 15.0, s.k * s.k)); }
            left -= teeth * 0.52 * smoothstep(-0.45, 0.0, patchy + 0.5 * grove);
            if (teeth > 0.5) { return either(none, Pick(4, 0.9), left < 0.04 * alive); }
            if (left < woods * 0.46) {
                if (s.k < 0.55 + 0.4 * cold) { return Pick(0, 6.5); }
                return either(Pick(1, 11.0), Pick(4, 2.0), s.k > 0.90);
            }
            left -= woods * 0.46;
            if (left < 0.012 * alive) { return either(Pick(4, 1.3), Pick(3, 2.4), s.k > 0.80); }
            left -= 0.012 * alive;
            let bloom = smoothstep(0.88, 1.05, s.m) * green;
            if (left < bloom * 0.60) { return Pick(6, mix(0.45, 0.7, k2)); }
            left -= bloom * 0.60;
            if (left < green * 0.78) { return Pick(2, mix(0.65, 1.0, k2)); }
            left -= green * 0.78;
            stones = 0.9;
        }
        case MONSOON: {
            if (left < edge * 0.75) { return Pick(6, 2.3); }
            left -= edge * 0.75;
            if (special > 0.5) {
                if (left < 0.06 * s.alive) { return either(Pick(4, 1.8), Pick(1, 8.0), s.k > 0.8); }
                left -= 0.06 * s.alive;
                stones = 1.0;
            } else {
                if (left < woods * 0.50) {
                    // Teak and palms, a banyan here and there, clumps of bamboo.
                    if (s.k < 0.60) { return Pick(0, mix(19.0, 28.0, k2)); }
                    if (s.k < 0.625) { return Pick(3, 17.0); }
                    if (s.k < 0.78) { return Pick(1, 15.0); }
                    return either(Pick(6, 7.0), Pick(4, 2.6), s.k > 0.88);
                }
                left -= woods * 0.50;
                if (left < 0.0040 * alive) { return either(Pick(1, 13.0), either(Pick(3, 14.0), Pick(7, 2.4), s.k > 0.75), s.k > 0.5); }
                left -= 0.0040 * alive;
                // (Not under a closed canopy, that hides it.)
                let sun = green * (1.0 - 0.9 * smoothstep(0.55, 0.9, woods));
                if (left < sun * 0.96) { return Pick(2, mix(1.0, 1.7, k2)); }
                left -= sun * 0.96;
                stones = 0.25;
            }
        }
        case SILVERY: {
            if (special > 0.5) {
                // Blades of slate standing on edge.
                if (left < 0.10 * still) { return Pick(3, mix(1.2, 6.5, s.k * s.k)); }
                left -= 0.10 * still;
                stones = 1.3;
            }
            if (left < woods * 0.52) {
                let kin = 0.45 + 1.0 * wave_at(s.p + 401.0, 512.0).x + (s.k - 0.5) * 0.4;
                return either(Pick(0, 9.0), Pick(1, 14.0), max(kin, cold) > 0.55);
            }
            left -= woods * 0.52;
            if (left < woods * 0.12 + 0.008 * alive) { return Pick(4, 1.7); }
            left -= woods * 0.12 + 0.008 * alive;
            // Cotton grass round the tarns and in the hollows.
            let cotton = green * max(smoothstep(0.12, 0.34, patchy + 0.5 * grove) * smoothstep(0.35, 0.55, s.m) * 0.5, edge * 0.8);
            if (left < cotton) { return Pick(6, 0.75); }
            left -= cotton;
            if (left < green * 0.95) { return Pick(2, mix(0.95, 1.4, k2)); }
            left -= green * 0.95;
        }
        case SINKS: {
            let sunken = smoothstep(0.80, 0.92, s.m) * (1.0 - special);
            if (left < woods * mix(0.46, 0.78, sunken)) {
                // Taller, and stranger, down in the holes.
                if (s.k < 0.16 + 0.34 * sunken) { return either(Pick(0, 13.0), Pick(7, 6.5), sunken > 0.5); }
                if (s.k < cold) { return Pick(3, 14.0); }
                return either(Pick(0, 12.0), Pick(1, 9.0), k2 > 0.72);
            }
            left -= woods * mix(0.46, 0.78, sunken);
            if (left < special * 0.10 * s.alive) { return Pick(4, 1.5); }
            left -= special * 0.10 * s.alive;
            if (left < 0.010 * alive + woods * 0.12) { return Pick(4, 1.8); }
            left -= 0.010 * alive + woods * 0.12;
            let flowers = green * smoothstep(0.18, 0.36, grove + 0.4 * patchy) * 0.35;
            if (left < flowers) { return Pick(6, 0.6); }
            left -= flowers;
            if (left < green * 0.92 * (1.0 - 0.8 * sunken * woods)) { return Pick(2, mix(0.85, 1.25, k2)); }
            left -= green * 0.92;
            stones = 0.8 + 1.4 * special;
        }
        case HEARTLAND: {
            if (special > 0.4) {
                if (left < smoothstep(0.16, 0.03, z) * smoothstep(0.0, 0.3, grove) * 0.05 * s.alive) { return Pick(2, 0.9); }
                return none;
            }
            if (left < woods * 0.66) {
                // Tall crowns of the old conifers, tree ferns under them, squat cycads.
                let deep = smoothstep(0.52, 0.72, s.m);
                if (s.k < mix(0.25, 0.46, deep) || s.k < cold) { return Pick(1, mix(18.0, 30.0, k2)); }
                if (s.k < mix(0.25, 0.84, deep)) { return Pick(0, mix(5.0, 9.0, k2)); }
                return either(Pick(3, 2.6), Pick(4, 2.0), k2 > 0.70);
            }
            left -= woods * 0.66;
            if (left < 0.0014 * still) { return either(Pick(7, 1.0), Pick(1, 17.0), s.k > 0.55 && s.alive > 0.5); }
            left -= 0.0014 * still;
            if (left < 0.030 * smoothstep(0.10, 0.4, s.m) * alive) { return either(Pick(3, 1.9), Pick(4, 1.3), s.k > 0.6); }
            left -= 0.030 * smoothstep(0.10, 0.4, s.m) * alive;
            let horsetail = green * smoothstep(0.50, 0.68, s.m) * smoothstep(-0.05, 0.25, patchy) * 0.4;
            if (left < horsetail) { return Pick(6, 2.2); }
            left -= horsetail;
            if (left < green * 0.88 * (1.0 - 0.7 * woods)) { return Pick(2, mix(0.8, 1.2, k2)); }
            left -= green * 0.88;
        }
        default: { return none; }
    }
    if (left < s.rocks * stones) { return Pick(5, mix(0.5, 4.5, s.k * s.k * s.k)); }
    return none;
}

fn near_pick(b: i32, s: Spot, h: f32) -> Pick { return Pick(-1, 0.0); }
fn close_reach(kind: i32, size: f32) -> f32 { return 0.0; }
