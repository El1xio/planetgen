// What stands on the cold lands of one landscape each. In place of ground_tropic_sow.wgsl.

fn tropic_sea_pick(b: i32, s: Spot, depth: f32) -> Pick { return Pick(-1, 0.0); }

fn tropic_pick(b: i32, s: Spot, h: f32) -> Pick {
    var left = s.r;
    let none = Pick(-1, 0.0);
    if (s.water > 0.45) { return none; }
    let grove = wave_at(s.p + 7.0, 128.0).x;
    let patchy = wave_at(s.p + 57.0, 32.0).x;
    let still = smoothstep(0.95, 0.6, s.slope);
    let alive = s.alive * smoothstep(0.85, 0.45, s.make.w);
    let k2 = fract(s.k * 9.7);
    let woods = smoothstep(0.10, 0.60, s.woods + 0.25 * grove) * alive;
    let green = smoothstep(0.04, 0.50, s.make.y + 0.20 * patchy) * alive;
    let ice = smoothstep(1.9, 2.4, s.m);
    let bloom = smoothstep(1.00, 1.15, s.m) * smoothstep(1.40, 1.30, s.m);
    var stones = 0.8 * (1.0 - ice);
    switch (b) {
        case PEAKS: {
            // Blades the sun has cut in old snow, all one way; towers where the glacier breaks.
            let blades = ice * still * smoothstep(0.02, 0.28, wave_at(s.p + 171.0, 512.0).x + 0.3 * grove);
            if (left < blades * 0.34) { return Pick(0, mix(2.0, 14.0, s.k * s.k * s.k)); }
            left -= blades * 0.34;
            let fall = ice * smoothstep(0.24, 0.40, wave_at(s.p + 271.0, 1024.0).x + 0.3 * grove) * still;
            if (left < fall * 0.05) { return Pick(3, mix(8.0, 30.0, s.k * s.k)); }
            left -= fall * 0.05;
        }
        case CRACKS: {
            let fall = ice * smoothstep(0.16, 0.36, wave_at(s.p + 271.0, 512.0).x + 0.4 * grove) * still;
            if (left < fall * 0.10) { return either(Pick(0, mix(2.0, 9.0, k2 * k2)), Pick(3, mix(6.0, 22.0, k2 * k2)), s.k > 0.6); }
            left -= fall * 0.10;
        }
        case SPRINGS: {
            let warm = smoothstep(1.40, 1.55, s.m) * (1.0 - ice);
            if (warm > 0.4) {
                // Steam, here and there; cones that built themselves round a spring.
                if (left < 0.0035 * smoothstep(0.0, 0.3, grove)) { return Pick(1, mix(9.0, 24.0, k2)); }
                left -= 0.0035 * smoothstep(0.0, 0.3, grove);
                return none;
            }
            if (left < woods * 0.62) { return either(Pick(0, mix(8.0, 16.0, k2)), Pick(4, 1.6), s.k > 0.82); }
            left -= woods * 0.62;
            if (left < 0.10 * green * smoothstep(-0.1, 0.25, patchy)) { return Pick(4, mix(0.6, 1.2, s.k)); }
            left -= 0.10 * green * smoothstep(-0.1, 0.25, patchy);
        }
        case BOREAL: {
            let hardy = smoothstep(-11.0, -7.0, s.tc) * still * smoothstep(0.35, 0.15, s.water) * smoothstep(0.85, 0.45, s.make.w);
            let taiga = smoothstep(0.12, 0.62, s.woods + 0.22 * grove) * hardy;
            let mire = smoothstep(1.42, 1.56, s.m);
            let tall = mix(0.40, 1.0, smoothstep(-8.0, -1.0, s.tc));
            if (left < taiga * 0.80) {
                let birch = smoothstep(0.70, 0.84, s.m) * smoothstep(1.05, 0.95, s.m);
                if (k2 < 0.018) { return Pick(3, 11.0 * tall); }
                if (s.k < birch * 0.85) { return Pick(1, 13.0 * tall); }
                return Pick(0, mix(11.0, 24.0, k2) * tall);
            }
            left -= taiga * 0.80;
            // Stunted ones in the mires, standing dead after the fires.
            if (left < mire * hardy * 0.030) { return either(Pick(0, mix(2.5, 6.0, k2)), Pick(3, 5.0), s.k > 0.8); }
            left -= mire * hardy * 0.030;
            let weed = bloom * hardy;
            if (left < weed * 0.030) { return Pick(3, mix(8.0, 15.0, k2)); }
            left -= weed * 0.030;
            if (left < weed * green * 0.70) { return Pick(6, mix(1.0, 1.5, k2)); }
            left -= weed * green * 0.70;
            if (left < green * mire * 0.70) { return Pick(2, mix(0.7, 1.1, k2)); }
            left -= green * mire * 0.70;
            if (left < green * 0.10) { return Pick(4, mix(0.7, 1.4, s.k)); }
            left -= green * 0.10;
            // Lichen.
            if (left < green * 0.30 * smoothstep(0.55, 0.20, s.m)) { return Pick(7, mix(0.35, 0.7, k2)); }
            left -= green * 0.30 * smoothstep(0.55, 0.20, s.m);
            stones = 1.0;
        }
        case SNOWS: {
            let hardy = smoothstep(-24.0, -18.0, s.tc) * still * smoothstep(0.35, 0.15, s.water) * smoothstep(0.85, 0.45, s.make.w) * (1.0 - ice * smoothstep(3.0, 2.7, s.m));
            let firs = smoothstep(0.12, 0.70, s.woods + 0.30 * grove) * hardy;
            if (left < firs * 0.55) {
                let buried = 0.68 * max(smoothstep(2.0, 2.8, s.m), smoothstep(-6.0, -9.0, s.tc));
                if (k2 < 0.02) { return Pick(3, 7.0); }
                return either(Pick(1, mix(6.0, 13.0, k2)), Pick(0, mix(3.5, 10.0, k2)), s.k < buried);
            }
            left -= firs * 0.55;
            let open_ = green * smoothstep(2.0, 1.6, s.m);
            if (left < open_ * 0.40) { return Pick(4, mix(0.5, 1.1, s.k)); }
            left -= open_ * 0.40;
            stones = 0.6 * smoothstep(3.1, 2.2, s.m) * (1.0 - 0.9 * ice);
        }
        case HIGHLAND: {
            let bog = smoothstep(1.42, 1.56, s.m);
            let paint = smoothstep(1.12, 1.26, s.m) * (1.0 - bog);
            if (left < woods * 0.34) { return either(Pick(1, mix(4.5, 8.0, k2)), Pick(0, mix(4.0, 8.0, k2)), s.k < 0.42); }
            left -= woods * 0.34;
            // Groundsels by the company in the wet, candle plants alone on the slopes.
            let crowd = smoothstep(0.14, 0.34, grove + 0.6 * wave_at(s.p + 171.0, 512.0).x) * green * (1.0 - paint);
            if (left < crowd * 0.060) { return Pick(0, mix(3.0, 6.5, k2)); }
            left -= crowd * 0.060;
            if (left < 0.0022 * green * (1.0 - bog)) { return Pick(3, mix(2.5, 5.0, k2)); }
            left -= 0.0022 * green * (1.0 - bog);
            if (left < bog * green * 0.12) { return Pick(6, 0.4); }
            left -= bog * green * 0.12;
            if (left < green * (0.05 + 0.25 * bog)) { return Pick(7, mix(0.5, 1.5, k2 * k2)); }
            left -= green * (0.05 + 0.25 * bog);
            if (left < green * (1.0 - bog) * (1.0 - 0.8 * paint) * 0.74) { return Pick(2, mix(0.75, 1.15, k2)); }
            left -= green * (1.0 - bog) * (1.0 - 0.8 * paint) * 0.74;
            if (left < s.rocks * (1.0 + paint)) { return Pick(5, mix(0.5, 5.5, s.k * s.k * s.k)); }
            return none;
        }
        case DUNEWOOD: {
            let sand = smoothstep(1.42, 1.56, s.m);
            if (left < woods * 0.62) {
                if (k2 < 0.012) { return Pick(3, 8.0); }
                if (k2 > 0.985) { return Pick(7, 0.8); }
                return either(Pick(0, mix(11.0, 20.0, k2)), Pick(1, mix(12.0, 21.0, k2)), s.k > 0.46);
            }
            left -= woods * 0.62;
            // Dead trunks the sand has reached and left again; marram on its edges.
            let near = sand * smoothstep(0.05, 0.30, grove + 0.4 * patchy) * still;
            if (left < near * 0.010) { return Pick(3, mix(4.0, 9.0, k2)); }
            left -= near * 0.010;
            if (left < near * 0.26) { return Pick(2, mix(0.8, 1.3, k2)); }
            left -= near * 0.26;
            if (left < green * 0.006) { return Pick(0, mix(4.0, 9.0, k2)); }
            left -= green * 0.006;
            if (left < green * bloom * 0.66) { return Pick(6, mix(0.55, 0.95, k2)); }
            left -= green * bloom * 0.66;
            if (left < green * 0.05) { return Pick(4, mix(0.8, 1.8, s.k)); }
            left -= green * 0.05;
            if (left < green * 0.50) { return Pick(2, mix(0.7, 1.1, k2)); }
            return none;
        }
        case FJORDS: {
            let high = smoothstep(1.42, 1.56, s.m);
            let hold = s.alive * smoothstep(0.95, 0.65, s.make.w);
            let trees = smoothstep(0.10, 0.60, s.woods + 0.25 * grove) * hold;
            if (left < trees * 0.66) {
                let tall = mix(0.45, 1.0, smoothstep(-6.0, 1.0, s.tc));
                let firs = smoothstep(0.66, 0.82, s.m);
                if (k2 < 0.010) { return Pick(3, 9.0 * tall); }
                return either(Pick(1, mix(9.0, 15.0, k2) * tall), Pick(0, mix(12.0, 23.0, k2) * tall), s.k < mix(0.15, 0.88, firs));
            }
            left -= trees * 0.66;
            if (left < trees * 0.16) { return either(Pick(4, 1.6), Pick(7, 0.9), s.k > 0.5); }
            left -= trees * 0.16;
            if (left < green * bloom * 0.66) { return Pick(6, mix(0.8, 1.2, k2)); }
            left -= green * bloom * 0.66;
            if (left < green * 0.03) { return Pick(4, mix(0.8, 1.6, s.k)); }
            left -= green * 0.03;
            if (left < green * mix(0.80, 0.22, high)) { return Pick(2, mix(0.55, 0.95, k2)); }
            left -= green * mix(0.80, 0.22, high);
            if (left < s.rocks * mix(0.8, 1.8, high) * smoothstep(3.0, 2.0, s.m)) { return Pick(5, mix(0.6, 6.0, s.k * s.k * s.k)); }
            return none;
        }
        default: { return none; }
    }
    if (left < green * bloom * 0.60) { return Pick(6, mix(0.35, 0.6, k2)); }
    left -= green * bloom * 0.60;
    if (left < green * 0.20 * smoothstep(-0.1, 0.25, patchy)) { return Pick(7, mix(0.35, 0.8, k2)); }
    left -= green * 0.20 * smoothstep(-0.1, 0.25, patchy);
    if (left < green * 0.42) { return Pick(2, mix(0.5, 0.8, k2)); }
    left -= green * 0.42;
    if (left < s.rocks * stones) { return Pick(5, mix(0.5, 4.5, s.k * s.k * s.k)); }
    return none;
}

fn near_pick(b: i32, s: Spot, h: f32) -> Pick { return Pick(-1, 0.0); }
fn close_reach(kind: i32, size: f32) -> f32 { return 0.0; }
