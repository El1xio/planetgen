// The cold lands of one landscape each (Preset::biota 59 to 66) seen from close by: ice, bare or
// under its snow, moss, the steps hot water builds, needles under the spruces, painted beds, sand. Appended to ground_drylands.wgsl; the
// heights come from coldworlds.wgsl (own_step). The water balance says over 2 where ice lies bare.

const PEAKS: i32 = 59;
const CRACKS: i32 = 60;
const SPRINGS: i32 = 61;
const BOREAL: i32 = 62;
const SNOWS: i32 = 63;
const HIGHLAND: i32 = 64;
const DUNEWOOD: i32 = 65;
const FJORDS: i32 = 66;

fn evenness(b: i32) -> f32 { return select(0.60, 0.34, b == SPRINGS || b == SNOWS || b == DUNEWOOD); }

// Metres the ground is raised by. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    switch (b) {
        case PEAKS: { return z * 1150.0; }
        case CRACKS: { return z * 170.0; }
        case BOREAL: { return z * 300.0; }
        case SNOWS: { return z * 820.0; }
        case HIGHLAND: { return z * 560.0; }
        case DUNEWOOD: { return z * 105.0; }
        case FJORDS: { return z * 1000.0; }
        default: { return z * 120.0; }
    }
}

// Walls no plant holds on.
fn sheer(q: vec2f) -> bool { return length(lift_slope(q, 0.0, 6.0, 8.0)) > 1.1; }

// The same for a plant: as the ground is drawn there (vs_land), coarser further away.
fn lift_seen(b: i32, z: f32, q: vec2f) -> f32 {
    let away = max(abs(q.x - G.eye.x), abs(q.y - G.eye.z)) / (GRID * 0.5);
    let s = G.base.w * exp2(max(ceil(log2(max(away / G.base.w, 1e-3))), 0.0));
    let fp = s * (1.0 + smoothstep(0.72, 0.94, away / s)) * 4.0;
    return lift_of(b, step_at(q, fp), vec3f(0.0));
}

// How much of the usual ground shows.
fn usual_floor() -> f32 { return 0.20; }

fn sandy(z: f32) -> f32 { return 0.0; }
fn on_rock(z: f32) -> f32 { return 0.0; }

// Ice the snow does not cover; nor does it the warm ground of the springs.
fn swept(m: f32) -> f32 {
    if (biota() >= BOREAL) { return select(0.0, smoothstep(1.9, 2.4, m), biota() == SNOWS); }
    return max(smoothstep(1.9, 2.4, m), select(0.0, smoothstep(1.35, 1.55, m), biota() == SPRINGS));
}

// Old ice: blue, veined with white, cracked.
fn ice_skin(p: vec3f, fp: f32) -> vec3f {
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let a = wave_at(p + 19.0, 64.0).x + 0.6 * wave_at(p + 7.0, 16.0).x * f8;
    var c = mix(vec3f(0.250, 0.440, 0.580), vec3f(0.520, 0.670, 0.740), smoothstep(-0.35, 0.40, a));
    let v = abs(wave_at(p + 3.0 * wave_at(p, 32.0).yzw, 16.0).x);
    c = mix(c, vec3f(0.720, 0.800, 0.840), smoothstep(0.05, 0.01, v) * f8 * 0.7);
    let k = paving(p + wave_at(p, 8.0).yzw, 4.0);
    return c * (1.0 + (0.18 * (k.y - 0.5) - 0.22 * smoothstep(0.08, 0.02, k.x)) * f2);
}

// Moss that melts its way out of the snow, on the worlds of ice alone: the season's snow lies on the
// meadows of the others.
fn snow_free(sward: f32) -> f32 { return select(smoothstep(0.15, 0.5, sward), 0.0, biota() >= BOREAL); }

// How far lakes are drawn as water, in texels of their fields: big ones, as far as they are seen.
fn pool_reach() -> f32 { return select(2.0, 40.0, biota() >= BOREAL); }

// Fallen snow: not one white, but the blue of its hollows and the cream of its backs.
fn snow_tone(p: vec3f, mott: f32, near: f32) -> vec3f {
    let usual = vec3f(0.82, 0.85, 0.9) * mix(1.0, 0.8 + 0.14 * mott, near);
    if (biota() < BOREAL) { return usual; }
    let a = wave_at(p + 19.0, 512.0).x + 0.6 * wave_at(p + 7.0, 128.0).x + 0.35 * wave_at(p + 31.0, 32.0).x;
    return mix(usual, mix(vec3f(0.400, 0.465, 0.555), vec3f(0.560, 0.585, 0.615), smoothstep(-0.55, 0.55, a)) * (0.94 + 0.12 * mott), near);
}

// The lands that are not of ice alone.
fn cold_floor(b: i32, alb0: vec3f, p: vec3f, soil: Soil, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f4 = smoothstep(1.5, 4.0, 4.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let f1 = smoothstep(1.2, 3.0, 1.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * smoothstep(1.5, 4.0, 32.0 / fp) + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    let m = soil.mat.z;
    let wood = smoothstep(0.20, 0.60, soil.make.x);
    // (Old snow has its own number, and shows as such.)
    let snow = max(smoothstep(0.42, 0.60, l), select(0.0, smoothstep(2.7, 3.0, m), b == SNOWS)) * select(1.0, 0.0, b == HIGHLAND || b == DUNEWOOD);
    let ice = select(0.0, smoothstep(1.9, 2.4, m) * smoothstep(3.0, 2.7, m), b == SNOWS);
    let special = smoothstep(1.42, 1.56, m) * (1.0 - snow) * (1.0 - ice);
    let turf = smoothstep(0.15, 0.60, soil.make.y + 0.35 * c) * (1.0 - ice) * (1.0 - snow);
    var bare = (1.0 - turf) * (1.0 - ice) * (1.0 - snow);
    if (b == DUNEWOOD) { bare *= 0.15 * (1.0 - special); }
    if (b == HIGHLAND) { bare *= 0.6; }
    if (ice > 0.0) { alb = mix(alb, alb * ice_skin(p, fp) / vec3f(0.400, 0.565, 0.665), ice * 0.85); }
    if (bare > 0.0 && f2 > 0.0) {
        // Stones and gravel where little grows.
        let k = paving(p + wave_at(p, 16.0).yzw * 0.8, 2.0);
        let k2 = paving(p + 7.0, 8.0);
        let stone = smoothstep(0.10, 0.24, k.x) * step(0.50, k.y) * f2;
        let block = smoothstep(0.08, 0.16, k2.x) * step(0.88, k2.y) * f8;
        let grey = mix(vec3f(0.300, 0.290, 0.275), alb, select(0.35, 0.80, b == HIGHLAND));
        alb = mix(alb, grey * (0.55 + 0.9 * k.z), bare * max(stone * 0.55, block * 0.75) * smoothstep(-0.3, 0.15, a));
        g += ((vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.5 * stone + (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.7 * block) * bare;
    }
    if (turf > 0.0) {
        // Tussocks, moss and low heath, each its own tone.
        let t = paving(p + wave_at(p, 8.0).yzw * 0.7, 1.0);
        let t4 = paving(p + 13.0 + wave_at(p, 16.0).yzw, 4.0);
        alb *= 1.0 + turf * ((0.50 * (t.z - 0.5) - 0.45 * smoothstep(0.18, 0.0, t.x)) * f1 + 0.40 * (t4.y - 0.5) * f2 + 0.34 * a + 0.30 * c);
        g += (vec3f(t.y, t.z, fract(t.y * 7.0)) - 0.5) * 0.36 * f1 * turf;
        let other = mix(alb * vec3f(1.28, 1.02, 0.70), alb * vec3f(0.72, 0.98, 0.74), step(0.5, t4.z));
        alb = mix(alb, other, turf * smoothstep(0.05, 0.35, abs(c)) * 0.5);
    }
    switch (b) {
        case BOREAL: {
            // Needles and moss under the trees; lichen in foam-white cushions where they stand apart.
            alb = mix(alb, mix(vec3f(0.105, 0.070, 0.042), vec3f(0.085, 0.115, 0.032), smoothstep(-0.10, 0.22, c)), wood * 0.72);
            let k = paving(p + wave_at(p, 4.0).yzw * 0.8, 1.0);
            let pale = smoothstep(0.30, 0.12, m) * smoothstep(0.06, 0.22, k.x) * smoothstep(-0.30, 0.10, a);
            alb = mix(alb, vec3f(0.430, 0.435, 0.335) * (0.7 + 0.5 * k.z), pale * 0.45 * mix(0.6, 1.0, f1));
            // Mires: quaking moss, wet between.
            alb = mix(alb, vec3f(0.060, 0.044, 0.028), special * smoothstep(0.10, 0.34, -c) * 0.6);
            alb = mix(alb, vec3f(0.235, 0.048, 0.030), special * smoothstep(0.12, 0.34, c) * 0.45);
        }
        case HIGHLAND: {
            // Painted ground: rills down the soft beds. Bogs: hard green cushions, water between.
            let paint = smoothstep(1.12, 1.26, m) * smoothstep(1.50, 1.38, m) * (1.0 - turf);
            let r = noised(p * vec3f(0.125, 0.03125, 0.125) + wave_at(p + 5.0, 64.0).yzw * 0.5, i32(NOISE_PERIOD * 0.03125));
            alb *= 1.0 + paint * 0.35 * r.x * f8;
            g += r.yzw * 0.5 * paint * f8;
            let k = paving(p + wave_at(p, 16.0).yzw * 1.2, 4.0);
            let seam = (1.0 - smoothstep(0.02, 0.16, k.x)) * smoothstep(-0.20, 0.25, c);
            alb = mix(alb, mix(vec3f(0.085, 0.125, 0.034), vec3f(0.165, 0.175, 0.052), k.y), special * 0.45 * f2);
            alb = mix(alb, vec3f(0.040, 0.055, 0.038), special * seam * 0.60 * f4);
            g += (vec3f(k.y, k.z, fract(k.y * 7.0)) - 0.5) * 0.35 * special * f4;
        }
        case DUNEWOOD: {
            if (special > 0.0) {
                let r = ripples(p, 4.0);
                let r2 = ripples(p + 9.0, 1.0);
                g += (r.yzw * 0.24 * f4 + r2.yzw * 0.20 * f1) * special;
                alb *= 1.0 + special * (0.28 * r.x * f4 + 0.20 * r2.x * f1);
            }
            // Needles on the sand, thick under the pines.
            alb = mix(alb, mix(vec3f(0.215, 0.120, 0.058), vec3f(0.120, 0.120, 0.045), smoothstep(-0.05, 0.25, c)), wood * 0.70);
            alb = mix(alb, vec3f(0.520, 0.395, 0.230), (1.0 - special) * (1.0 - wood) * (1.0 - turf) * smoothstep(0.02, 0.30, c) * 0.5);
        }
        case FJORDS: {
            alb = mix(alb, mix(vec3f(0.090, 0.070, 0.044), vec3f(0.095, 0.130, 0.032), smoothstep(-0.10, 0.22, c)), wood * 0.60);
            // Rock scraped smooth by the ice, scored one way.
            let q = p + 6.0 * wave_at(p + 9.0, 64.0).yzw;
            let score = noised(vec3f(q.x * 0.5, q.y * 0.5, q.z * 0.0625), i32(NOISE_PERIOD * 0.0625)).x;
            alb *= 1.0 + special * (1.0 - turf) * 0.45 * score * f2;
        }
        default: {}
    }
    if (snow > 0.0) { alb = mix(alb, snow_tone(p, 1.6 * c, 1.0), snow * select(0.7, 1.0, b == SNOWS)); }
    // Snow worked by the wind: long low steps, all one way.
    let drift = select(snow * 0.6, 1.0 - ice, b == SNOWS) * (1.0 - turf);
    if (drift > 0.0) {
        let q = p + wave_at(p + 5.0, 128.0).yzw * 3.0;
        let s1 = noised(q * vec3f(0.0625, 0.25, 0.25), i32(NOISE_PERIOD * 0.0625));
        let s2 = noised(q * vec3f(0.25, 1.0, 1.0) + 9.0, i32(NOISE_PERIOD * 0.25));
        g += (s1.yzw * 0.34 * f4 + s2.yzw * 0.20 * f1) * drift;
        alb *= 1.0 + drift * (0.10 * s1.x * f4 + 0.06 * a);
    }
    alb = mix(alb, vec3f(0.070, 0.056, 0.038), smoothstep(0.02, 0.35, soil.mat.x) * (1.0 - snow) * (1.0 - ice) * 0.45);
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), 0.4 * (1.0 - snow));
    // (Water too far to be drawn as such keeps its colour.)
    let far_water = smoothstep(0.35, 0.55, soil.mat.x);
    alb = mix(alb, alb0, far_water);
    g *= 1.0 - far_water;
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    if (b >= BOREAL) { return cold_floor(b, alb0, p, soil, fp); }
    var alb = alb0;
    var g = vec3f(0.0);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let f1 = smoothstep(1.2, 3.0, 1.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * smoothstep(1.5, 4.0, 32.0 / fp) + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let m = soil.mat.z;
    let ice = smoothstep(1.9, 2.4, m);
    let turf = smoothstep(0.15, 0.60, soil.make.y + 0.35 * c) * (1.0 - ice);
    let warm = select(0.0, smoothstep(1.35, 1.55, m) * (1.0 - ice), b == SPRINGS);
    let bare = (1.0 - turf) * (1.0 - ice) * (1.0 - warm);
    if (ice > 0.0) { alb = mix(alb, alb * ice_skin(p, fp) / vec3f(0.400, 0.565, 0.665), ice * 0.85); }
    if (bare > 0.0 && f2 > 0.0) {
        // Ground sorted by the frost: rings of stones round finer earth.
        let k = paving(p + wave_at(p, 16.0).yzw * 1.2, 8.0);
        let ring = 1.0 - smoothstep(0.06, 0.22, k.x);
        let k2 = paving(p + 7.0, 1.0);
        alb = mix(alb, vec3f(0.330, 0.320, 0.305) * (0.6 + 0.8 * k2.y), bare * mix(0.18, 0.62, ring * f8));
        g += (vec3f(k2.y, k2.z, fract(k2.y * 7.0)) - 0.5) * 0.45 * bare * f1;
    }
    if (turf > 0.0) {
        // Moss in cushions, lichens pale between them.
        let t = paving(p + wave_at(p, 8.0).yzw * 0.7, 2.0);
        alb *= 1.0 + turf * ((0.45 * (t.z - 0.5) - 0.40 * smoothstep(0.16, 0.0, t.x)) * f2 + 0.30 * a);
        alb = mix(alb, mix(vec3f(0.340, 0.345, 0.250), vec3f(0.290, 0.080, 0.042), step(0.6, t.y)), turf * step(0.72, t.z) * f2 * 0.55);
        g += (vec3f(t.y, t.z, fract(t.y * 7.0)) - 0.5) * 0.45 * f2 * turf;
    }
    if (warm > 0.0) {
        // Travertine: ripples of stone, rust and cream, wet.
        let q = p + 5.0 * wave_at(p + 5.0, 32.0).yzw;
        let r = noised(q * 0.5, i32(NOISE_PERIOD * 0.5));
        alb *= 1.0 + warm * (0.35 * r.x * f2 + 0.18 * a);
        alb = mix(alb, vec3f(0.500, 0.250, 0.085), warm * smoothstep(0.10, 0.36, c) * 0.40);
        g += r.yzw * 0.30 * warm * f2;
    }
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}

// Steep ground. As ocean_cliff.
fn tropic_cliff(b: i32, alb: vec3f, p: vec3f, h: f32, slope: f32, cliff: f32, fp: f32) -> vec3f {
    if (cliff <= 0.0) { return alb; }
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let rib = noised(p * vec3f(0.0625, 0.015625, 0.0625), i32(NOISE_PERIOD * 0.015625)).x * smoothstep(1.5, 4.0, 16.0 / fp);
    if (b == SPRINGS) {
        // Curtains of stone where the water runs over.
        let run = noised(p * vec3f(0.5, 0.125, 0.5), i32(NOISE_PERIOD * 0.125)).x;
        var c = mix(vec3f(0.690, 0.640, 0.540), vec3f(0.520, 0.300, 0.130), smoothstep(0.0, 0.35, rib + 0.6 * wave_at(p + 9.0, 64.0).x));
        c *= 1.0 + 0.8 * run * f2;
        return mix(alb, mix(alb, c, 0.75), cliff);
    }
    if (b >= BOREAL) {
        // Rock: beds, ribs, blocks down to those a hand could move.
        let far = smoothstep(1.5, 4.0, 64.0 / fp);
        let y = h + 9.0 * wave_at(p, 1024.0).x + 1.2 * wave_at(p + 63.0, 32.0).x;
        let r0 = mix(0.5, fract(sin(floor(y / 21.0) * 12.9898) * 43758.547), far);
        let r1 = mix(0.5, fract(sin(floor(y / 5.0) * 78.233) * 43758.547), f8);
        let t = 0.6 * r0 + 0.4 * r1;
        var c = mix(vec3f(0.135, 0.136, 0.140), vec3f(0.265, 0.258, 0.248), t);
        var stain = vec3f(0.150, 0.165, 0.060);
        // (Banks of peat and earth, more than rock.)
        if (b == BOREAL) { c = mix(vec3f(0.072, 0.052, 0.036), vec3f(0.165, 0.135, 0.105), t); stain = vec3f(0.100, 0.120, 0.042); }
        if (b == SNOWS) { stain = vec3f(0.640, 0.690, 0.740); }
        if (b == HIGHLAND) { c = mix(mix(vec3f(0.330, 0.130, 0.080), vec3f(0.470, 0.310, 0.150), smoothstep(0.1, 0.5, t)), mix(vec3f(0.270, 0.270, 0.190), vec3f(0.520, 0.440, 0.340), smoothstep(0.7, 0.9, t)), smoothstep(0.55, 0.68, t)); stain = vec3f(0.120, 0.070, 0.052); }
        if (b == DUNEWOOD) { c = mix(vec3f(0.420, 0.300, 0.165), vec3f(0.540, 0.410, 0.250), t); stain = vec3f(0.250, 0.170, 0.095); }
        let joint = (1.0 - smoothstep(0.03, 0.12, fract(y / 5.0))) * f8 + (1.0 - smoothstep(0.02, 0.07, fract(y / 21.0))) * far;
        let k = paving(p + wave_at(p, 32.0).yzw * 1.5, 8.0);
        let k2 = paving(p + 21.0 + wave_at(p, 8.0).yzw * 0.4, 2.0);
        c *= (1.0 - 0.30 * joint * select(0.4, 1.0, b == HIGHLAND)) * (1.0 + 0.9 * rib) * (1.0 + 0.6 * wave_at(p, 4.0).x * f2);
        c *= 1.0 + (0.55 * (k.y - 0.5) - 0.55 * smoothstep(0.12, 0.02, k.x)) * f8 + (0.40 * (k2.y - 0.5) - 0.40 * smoothstep(0.14, 0.02, k2.x)) * f2;
        c = mix(c, stain, smoothstep(0.06, 0.40, rib + 0.6 * wave_at(p + 9.0, 64.0).x) * 0.50);
        // White water keeps its white.
        let white = smoothstep(0.32, 0.50, dot(alb, vec3f(0.2126, 0.7152, 0.0722))) * select(0.0, 1.0, b == FJORDS);
        return mix(alb, mix(c, alb, white), cliff * 0.88);
    }
    // Layers of the years, laid down one a winter; bluer the deeper.
    let y = h + 5.0 * wave_at(p, 256.0).x;
    let layer = mix(0.5, fract(sin(floor(y / 7.0) * 12.9898) * 43758.547), f8);
    var c = ice_skin(p, fp) * vec3f(0.62, 0.84, 1.0) * (0.78 + 0.40 * layer) * (1.0 + 0.9 * rib);
    if (b == PEAKS) {
        // Black rock comes through on the steepest faces.
        let rock = mix(vec3f(0.070, 0.074, 0.084), vec3f(0.185, 0.185, 0.195), paving(p + wave_at(p, 32.0).yzw * 2.0, 8.0).y) * (1.0 + 0.9 * rib + 0.5 * wave_at(p, 4.0).x * f2);
        c = mix(c, rock, smoothstep(-0.02, 0.16, wave_at(p + 71.0, 256.0).x + 0.6 * wave_at(p + 9.0, 64.0).x + 0.25 * rib));
    }
    return mix(alb, c, cliff * 0.95);
}

fn tropic_water(b: i32, body: vec3f, p: vec3f, depth: f32, own: vec4f, fp: f32) -> vec4f { return vec4f(body, 0.0); }
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f {
    if (b == FJORDS) {
        // Deep, clouded green by the flour of the glaciers.
        return vec4f(mix(body, mix(vec3f(0.006, 0.040, 0.050), vec3f(0.020, 0.105, 0.112), smoothstep(-0.35, 0.35, wave_at(p + 3.0, 1024.0).x)), 0.88), 0.0);
    }
    if (b != BOREAL && b != DUNEWOOD) { return vec4f(body, 0.0); }
    // Dark over peat, pads where it is still.
    let peat = mix(vec3f(0.010, 0.014, 0.015), vec3f(0.024, 0.022, 0.012), smoothstep(-0.2, 0.3, wave_at(p + 3.0, 64.0).x));
    let k = paving(p + wave_at(p, 16.0).yzw, 2.0);
    let mat_ = smoothstep(0.18, 0.38, wave_at(p + 19.0, 32.0).x + 0.4 * wave_at(p + 7.0, 8.0).x);
    let pad = mat_ * mix(0.5, smoothstep(0.08, 0.18, k.x), smoothstep(1.5, 4.0, 2.0 / fp));
    return vec4f(mix(mix(body, peat, select(0.7, 0.92, b == BOREAL)), vec3f(0.070, 0.092, 0.028) * (0.7 + 0.6 * k.y), pad * 0.6), 0.5 * pad);
}
