// What grows in the deserts of one landscape each. In place of ground_tropic_sow.wgsl.

fn tropic_sea_pick(b: i32, s: Spot, depth: f32) -> Pick {
    let drift = wave_at(s.p + 7.0, 64.0).x;
    if (b == OASES && depth < 6.0 && s.r < smoothstep(0.3, 0.7, s.make.x + 0.5 * drift) * 0.7) { return Pick(3, 3.2); }
    return Pick(-1, 0.0);
}

fn tropic_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let patchy = wave_at(s.p + 57.0, 32.0).x;
    let z = s.make.z;
    let sand = sandy(z);
    let still = smoothstep(0.95, 0.6, s.slope);
    let edge = smoothstep(0.02, 0.1, s.water) * smoothstep(0.75, 0.45, s.water);
    if (s.water > 0.5) { return none; }
    let k2 = fract(s.k * 9.7);
    switch (b) {
        case SANDSEA: {
            // Tufts at the foot of the dunes; dead trees and acacias along the dry valleys.
            let foot = smoothstep(0.32, 0.05, z) * smoothstep(0.10, 0.34, grove + 0.5 * patchy);
            if (left < foot * 0.10 * s.alive) { return Pick(6, 0.9); }
            left -= foot * 0.10 * s.alive;
            if (sand > 0.35) { return none; }
            let green = smoothstep(0.08, 0.40, s.m);
            let t = green * smoothstep(-0.15, 0.25, grove) * 0.055 * s.alive;
            if (left < t) { return either(Pick(0, 7.5), Pick(4, 2.6), s.k > 0.55); }
            left -= t;
            if (left < 0.0016 * still * smoothstep(-0.1, 0.2, -grove)) { return Pick(1, 7.0); }
            left -= 0.0016 * still * smoothstep(-0.1, 0.2, -grove);
            if (left < green * 0.16 * s.alive) { return Pick(6, 0.8); }
            left -= green * 0.16 * s.alive;
            // Ridges the wind has carved, in families.
            let carved = smoothstep(0.24, 0.42, wave_at(s.p + 91.0, 512.0).x + 0.4 * grove) * still;
            if (left < carved * 0.016) { return Pick(3, mix(3.0, 15.0, s.k * s.k)); }
            left -= carved * 0.016;
            // Blocks, thick on the dark pavements.
            let blocks = 0.012 + 0.16 * smoothstep(0.12, 0.42, wave_at(s.p + 131.0, 256.0).x + 0.5 * patchy);
            if (left < blocks * still) { return Pick(5, mix(0.4, 2.6, s.k * s.k * s.k)); }
            left -= blocks * still;
        }
        case OASES: {
            if (left < edge * 0.75) { return Pick(3, 3.4); }
            left -= edge * 0.75;
            if (sand > 0.4) {
                if (left < smoothstep(0.35, 0.05, z) * smoothstep(0.0, 0.3, grove) * 0.07 * s.alive) { return Pick(6, 0.9); }
                return none;
            }
            // Palms with fruit trees under them near the water, acacias where it is far.
            let near = smoothstep(0.50, 0.80, s.m);
            let palms = near * smoothstep(0.10, 0.55, s.woods + 0.35 * grove) * s.alive;
            if (left < palms * 0.62) {
                if (s.k < 0.72) { return Pick(0, 15.0); }
                return either(Pick(1, 6.5), Pick(4, 2.6), k2 > 0.6);
            }
            left -= palms * 0.62;
            let green = smoothstep(0.08, 0.42, s.m) * s.alive;
            let thorn = green * (1.0 - near) * max(smoothstep(0.1, 0.5, s.woods + 0.3 * grove) * 0.30, 0.020 + 0.03 * smoothstep(0.1, 0.4, patchy));
            if (left < thorn) { return either(Pick(2, 7.0), Pick(4, 2.2), s.k > 0.5); }
            left -= thorn;
            if (left < green * 0.36 * smoothstep(-0.3, 0.2, patchy)) { return either(Pick(6, 1.15), Pick(4, 1.6), s.k > 0.78); }
            left -= green * 0.36 * smoothstep(-0.3, 0.2, patchy);
        }
        case OUTBACK: {
            if (z > 0.262) { return none; }
            // Broken off the lone rocks, around their foot.
            if (z > 0.249) { return either(none, Pick(5, mix(1.0, 7.0, s.k * s.k)), left < 0.20); }
            let gums = smoothstep(0.52, 0.80, s.m) * smoothstep(0.12, 0.55, s.woods + 0.3 * grove) * s.alive;
            if (left < gums * 0.34) { return either(Pick(0, 18.0), Pick(4, 3.0), s.k > 0.78); }
            left -= gums * 0.34;
            // Mulga in its bands, a lone tree elsewhere.
            let mulga = (1.0 - gums) * s.alive * max(smoothstep(0.10, 0.50, s.woods + 0.25 * grove) * 0.42, 0.0035 * smoothstep(0.02, 0.2, s.m));
            if (left < mulga) {
                if (s.k < 0.46) { return Pick(1, 5.8); }
                if (s.k < 0.92) { return Pick(4, 3.0); }
                return either(Pick(3, 6.0), Pick(0, 10.0), k2 > 0.6);
            }
            left -= mulga;
            // Hummocks of spinifex, all over.
            let grass = smoothstep(0.02, 0.45, s.make.y + 0.35 * patchy + 0.15 * grove) * s.alive;
            if (left < grass * 0.62) { return Pick(6, 0.85); }
            left -= grass * 0.62;
            // Towns of termites.
            let town = smoothstep(0.16, 0.36, wave_at(s.p + 171.0, 512.0).x + 0.35 * grove) * smoothstep(0.10, 0.3, s.make.y) * still;
            if (left < town * 0.045) { return Pick(2, mix(1.0, 4.6, s.k * s.k)); }
            left -= town * 0.045;
            if (left < 0.0015 * s.alive) { return Pick(7, 0.5); }
            left -= 0.0015 * s.alive;
            // Heaps of rounded boulders.
            let heap = smoothstep(0.36, 0.44, wave_at(s.p + 271.0, 256.0).x) * (1.0 - sand);
            if (left < heap * 0.30) { return Pick(5, mix(1.0, 5.5, s.k)); }
            left -= heap * 0.30;
        }
        default: { return none; }
    }
    if (left < s.rocks * 0.6 * (1.0 - sand)) { return Pick(5, mix(0.6, 4.5, s.k * s.k * s.k)); }
    return none;
}

fn near_pick(b: i32, s: Spot, h: f32) -> Pick { return Pick(-1, 0.0); }
fn close_reach(kind: i32, size: f32) -> f32 { return 0.0; }
