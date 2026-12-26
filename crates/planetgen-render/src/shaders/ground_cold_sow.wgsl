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
