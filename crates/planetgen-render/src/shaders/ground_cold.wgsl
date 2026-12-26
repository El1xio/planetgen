// The cold lands of one landscape each (Preset::biota 59 to 61) seen from close by: ice, bare or
// under its snow, moss, and the steps hot water builds. Appended to ground_drylands.wgsl; the
// heights come from coldworlds.wgsl (own_step). The water balance says over 2 where ice lies bare.

const PEAKS: i32 = 59;
const CRACKS: i32 = 60;
const SPRINGS: i32 = 61;

fn evenness(b: i32) -> f32 { return select(0.60, 0.34, b == SPRINGS); }

// Metres the ground is raised by. `z`: the share the fields have.
fn lift_of(b: i32, z: f32, p: vec3f) -> f32 {
    switch (b) {
        case PEAKS: { return z * 1150.0; }
        case CRACKS: { return z * 170.0; }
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
fn swept(m: f32) -> f32 { return max(smoothstep(1.9, 2.4, m), select(0.0, smoothstep(1.35, 1.55, m), biota() == SPRINGS)); }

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

fn tropic_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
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
fn tropic_pool(b: i32, body: vec3f, p: vec3f, fp: f32) -> vec4f { return vec4f(body, 0.0); }
