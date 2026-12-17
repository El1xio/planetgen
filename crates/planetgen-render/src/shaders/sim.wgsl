// Stateful atmosphere: a coarse grid on the cube faces (6 layers of N x N cells, rgba32float),
// stepped on the GPU. Unlike the rest of the weather, which is a function of place and time,
// this one remembers: what happens now follows from what was there a moment ago, so storms
// can build themselves, travel and die out.
//
// Two layers of air: the lower one, near the ground, and the upper one, around 300 hPa.
// State A: temperature of the air column (climate settings' scale), water vapour q of the
// lower air (1 = saturation at 0 °C), cloud water c (same unit), surface pressure anomaly p
// (hPa, about 1013). State B: wind of the lower layer, C: of the upper layer, vectors tangent
// to the sphere (radians per hour), xyz.
//
// The upper layer feels the surface pressure plus the thickness of the column (a warm column
// stands taller, so the pressure aloft is higher above it): the thermal wind, the jets above
// the boundaries between warm and cold air. Air converging below and diverging aloft rises
// and cools (and the reverse sinks and warms): that coupling lets the jets break into the
// travelling highs and lows of the mid-latitudes by themselves (baroclinic instability), and
// makes the weather chaotic.
//
// Each step: the wind is carried along by itself, pushed down the pressure slope, turned by
// the planet's spin (Coriolis) and slowed by friction (more over land); then temperature,
// vapour and cloud water are carried by the new wind, the air relaxes towards the warmth the
// star gives it (season, day and night), the seas evaporate, rising saturated air condenses,
// releasing its latent heat (which warms the air, lowers the pressure and draws in more moist
// air: the feedback that organises storms), and the clouds rain out. The pressure answers the
// convergence of the wind and the temperature.
//
// Clouds come in kinds, each made by its own process (ideas from Tempestarium, kosbrown):
// layer cloud where air is lifted to saturation (fronts, the travelling lows, the windward
// side of mountains), convective cloud where moist air over a warmer ground rises (afternoon
// cumulus over the land, tropical storm clusters), cirrus from the storms' anvils and the
// lifted air of the lows, carried far by the wind aloft. The land holds the rain it gets and
// gives it back to the air by day, so continents grow their own clouds after a rainy spell.

struct Step {
    // Simulated time of the step and its length, hours.
    t: f32,
    dt: f32,
    pad0: f32,
    pad1: f32,
}

@group(1) @binding(0) var in_a: texture_2d_array<f32>;
@group(1) @binding(1) var in_b: texture_2d_array<f32>;
@group(1) @binding(2) var out_a: texture_storage_2d_array<rgba32float, write>;
@group(1) @binding(3) var out_b: texture_storage_2d_array<rgba32float, write>;
@group(1) @binding(4) var in_c: texture_2d_array<f32>;
@group(1) @binding(5) var out_c: texture_storage_2d_array<rgba32float, write>;
// State D, in layers 6..11 of state A: convective cloud water (cumulus, storms), cirrus ice,
// soil moisture of the land (0..1), convective vigour (0..1, diagnostic).
const D: i32 = 6;
@group(2) @binding(0) var<uniform> stp: Step;

// Coupling constants (planet radius 1, hours, hPa).
// Push of the pressure slope on the wind (rad^2/h^2 per hPa), and of the wind's convergence on
// the pressure (hPa per unit of divergence per hour): gravity waves at sqrt(G K) ~ 0.05 rad/h.
const SIM_G: f32 = 0.0001;
const SIM_K: f32 = 25.0;
// Pressure drop per unit of warming above the star's equilibrium (hPa).
const SIM_HEAT_LOW: f32 = 60.0;
// Latent heat: warming per unit of condensed vapour (settings' scale).
const SIM_LATENT: f32 = 0.35;
// Pressure aloft per unit of column temperature (hPa): the thermal wind.
const SIM_THICK: f32 = 50.0;
// Cooling of rising air (and warming of sinking air) per unit of vertical motion.
const SIM_STABLE: f32 = 0.2;

// Smoothing of the fields (diffusion), radians^2 per hour: damps the grid-scale ripples
// a collocated grid lets through, without blurring the weather.
const SIM_NU: f32 = 0.0001;

// Temperature the star alone would give the column of air here (temp_at without the drifting
// air masses, nor the day and night, which only stir the air near the ground: diurnal_swing).
fn temp_rad(n: vec3f, t_days: f32, sp: vec3f) -> f32 {
    let locked = u.extra.x;
    let t_lat = mix(u.clim.x, u.clim.y, pow(abs(n.y), 1.4));
    let t_tidal = mix(u.clim.y, u.clim.x, pow(clamp(dot(n, sp) * 0.5 + 0.5, 0.0, 1.0), 1.6));
    var temp = mix(t_lat, t_tidal, locked);
    let range = max(u.clim.x - u.clim.y, 0.2);
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 4.0).r;
    let qd = day_insolation(n.y, sp.y);
    let season = (qd - day_insolation(n.y, 0.0)) / 0.318 * range * mix(0.3, 0.8, land) * (1.0 - locked);
    let elev = max(textureSampleLevel(surface_tex, lin, n, 3.0).w, 0.0);
    return temp + season - u.clim.z * elev;
}

// Pressure the circulation cells and the warmth of the air lead to (hPa anomaly).
fn p_equilibrium(n: vec3f, sp: vec3f, warm: f32) -> f32 {
    let lat = asin(clamp(n.y, -1.0, 1.0));
    let dec = asin(clamp(sp.y, -1.0, 1.0));
    let locked = u.extra.x;
    let cells = clamp(3.0 * sqrt(24.0 / max(u.clim2.w, 0.05)), 1.0, 5.0);
    var p = -cos(2.0 * cells * (lat - dec * 0.45)) * 7.0;
    p = mix(p, -dot(n, sp) * 10.0, locked);
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 7.0).r;
    let qs = day_insolation(n.y, sp.y) - day_insolation(n.y, 0.0);
    p -= land * qs / 0.318 * 8.0 * (1.0 - locked);
    return p - SIM_HEAT_LOW * warm;
}

// East (the way the planet turns) and north at n.
fn basis(n: vec3f) -> mat2x3f {
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(n.y) > 0.995) { up = vec3f(1.0, 0.0, 0.0); }
    let east = normalize(cross(n, up));
    return mat2x3f(east, cross(east, n));
}

// A fresh atmosphere at rest, at the star's temperature, three quarters saturated, with
// small random departures: the seeds the weather grows from.
@compute @workgroup_size(8, 8, 1)
fn init_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(out_a).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let n = cell_dir(id, n_cells);
    let sp = sun_planet(stp.t / 24.0);
    let h = cyc_hash(n * 61.7 + u.seed.xyz);
    let tr = temp_rad(n, stp.t / 24.0, sp) + (h.x - 0.5) * 0.06;
    let q = (0.65 + 0.2 * h.y) * qsat(tr) * u.clim2.z;
    textureStore(out_a, vec2i(id.xy), i32(id.z), vec4f(tr, q, 0.0, p_equilibrium(n, sp, 0.0)));
    textureStore(out_b, vec2i(id.xy), i32(id.z), vec4f(0.0));
    textureStore(out_c, vec2i(id.xy), i32(id.z), vec4f(0.0));
    textureStore(out_a, vec2i(id.xy), D + i32(id.z), vec4f(0.0, 0.0, mix(0.08, 0.75, vegetation(n)), 0.0));
}

// Laplacian of a wind field at n, brought into n's tangent plane.
fn wind_lap(tex: texture_2d_array<f32>, n: vec3f, w0: vec3f, bs: mat2x3f, d: f32) -> vec3f {
    let s = load_at(tex, normalize(n + bs[0] * d)).xyz + load_at(tex, normalize(n - bs[0] * d)).xyz
        + load_at(tex, normalize(n + bs[1] * d)).xyz + load_at(tex, normalize(n - bs[1] * d)).xyz;
    var l = (s - 4.0 * w0) / (d * d);
    return l - n * dot(l, n);
}

// Divergence of a wind field at the point x (its own local axes), over the spacing e.
fn div_at(tex: texture_2d_array<f32>, x: vec3f, e: f32) -> f32 {
    let b = basis(x);
    return (dot(load_at(tex, normalize(x + b[0] * e)).xyz, b[0]) - dot(load_at(tex, normalize(x - b[0] * e)).xyz, b[0])
        + dot(load_at(tex, normalize(x + b[1] * e)).xyz, b[1]) - dot(load_at(tex, normalize(x - b[1] * e)).xyz, b[1])) / (2.0 * e);
}

// Divergence damping: pushes the wind down the slope of its own divergence, which smooths
// out gravity waves (the ripples of converging and diverging air the weak Coriolis force of
// the tropics lets run) while leaving the swirls of the weather untouched.
const SIM_DIV_DAMP: f32 = 0.0001;

fn div_grad(tex: texture_2d_array<f32>, n: vec3f, bs: mat2x3f, d: f32) -> vec3f {
    let de = div_at(tex, normalize(n + bs[0] * d), d);
    let dw = div_at(tex, normalize(n - bs[0] * d), d);
    let dn = div_at(tex, normalize(n + bs[1] * d), d);
    let ds = div_at(tex, normalize(n - bs[1] * d), d);
    return (bs[0] * (de - dw) + bs[1] * (dn - ds)) / (2.0 * d);
}

// One layer's wind after a step: carried along by itself, down its pressure slope `grad`,
// smoothed, turned by the Coriolis force, slowed by `drag` (per hour), at most `vmax`.
fn wind_step(tex: texture_2d_array<f32>, id: vec3u, n: vec3f, bs: mat2x3f, d: f32, dt: f32, grad: vec3f, drag: f32, vmax: f32) -> vec3f {
    let w0 = textureLoad(tex, vec2i(id.xy), i32(id.z), 0).xyz;
    var w = load_at(tex, normalize(n - w0 * dt)).xyz;
    w -= n * dot(w, n);
    w -= dt * SIM_G * grad;
    w += dt * SIM_NU * wind_lap(tex, n, w0, bs, d);
    w += dt * SIM_DIV_DAMP * div_grad(tex, n, bs, d);
    // An exact rotation, so fast spinners stay stable.
    let omega = 6.2831853 / max(u.clim2.w, 0.05);
    let ang = -2.0 * omega * n.y * dt;
    w = w * cos(ang) + cross(n, w) * sin(ang);
    w /= 1.0 + dt * drag;
    let s = length(w);
    if (s > vmax) { w *= vmax / s; }
    return w;
}

// Step, first half: the winds of both layers.
@compute @workgroup_size(8, 8, 1)
fn wind_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(in_a).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let n = cell_dir(id, n_cells);
    let dt = stp.dt;
    let bs = basis(n);
    let d = 1.5708 / f32(n_cells);
    // Slopes of the surface pressure (w) and of the column's temperature (x).
    let ae = load_at(in_a, normalize(n + bs[0] * d));
    let aw = load_at(in_a, normalize(n - bs[0] * d));
    let an = load_at(in_a, normalize(n + bs[1] * d));
    let as_ = load_at(in_a, normalize(n - bs[1] * d));
    let grad_p = (bs[0] * (ae.w - aw.w) + bs[1] * (an.w - as_.w)) / (2.0 * d);
    let grad_t = (bs[0] * (ae.x - aw.x) + bs[1] * (an.x - as_.x)) / (2.0 * d);
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 4.0).r;
    // Below: friction with the ground, stronger over land (it also turns the wind in towards
    // the lows, feeding them). Aloft: the thermal wind, little friction.
    let w1 = wind_step(in_b, id, n, bs, d, dt, grad_p, mix(1.0 / 24.0, 1.0 / 10.0, land), 0.05);
    let w2 = wind_step(in_c, id, n, bs, d, dt, grad_p + grad_t * SIM_THICK, 1.0 / 240.0, 0.07);
    textureStore(out_b, vec2i(id.xy), i32(id.z), vec4f(w1, 0.0));
    textureStore(out_c, vec2i(id.xy), i32(id.z), vec4f(w2, 0.0));
}

// ---------------------------------------------------------------- travelling systems
//
// The highs and lows of the mid-latitudes, and the tropical cyclones: each is born somewhere,
// deepens, travels with the flow that steers it and dies, then another is born elsewhere
// (the idea of Tempestarium's synoptic systems). They are pressure anomalies the surface
// pressure is pulled towards; the simulated winds then turn round them by themselves
// (Coriolis), and the air they lift makes the cloud. Returns at n the pressure anomaly (x,
// hPa), how much the systems hold the pressure there (y, 0..1) and the lifting they force
// (z, same unit as the convergence of the wind: positive rises, negative sinks).

const SYN_MID: i32 = 14;
const SYN_TROP: i32 = 5;

fn sys_center(lat: f32, lon: f32) -> vec3f {
    return vec3f(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
}

fn synoptic(n: vec3f, hours: f32) -> vec3f {
    var p = 0.0;
    var hold = 0.0;
    var lift = 0.0;
    let locked = u.extra.x;
    // Weather systems are as broad as the planet's spin lets them (the Rossby radius):
    // smaller on fast spinners, continent-sized on slow ones.
    let spinf = clamp(sqrt(24.0 / max(u.clim2.w, 0.05)), 0.5, 2.0);
    let s = u.seed.xyz * 0.53 + vec3f(3.7, 1.9, 8.3);
    for (var i = 0; i < SYN_MID; i++) {
        let fi = f32(i);
        let k = cyc_hash(s + vec3f(fi * 5.17, 7.3, fi * 2.31));
        let life = mix(60.0, 150.0, k.x);
        let ph = hours / life + k.y * 17.0;
        let spell = floor(ph);
        let x = ph - spell;
        let age = x * life;
        let h = cyc_hash(s + vec3f(fi * 1.73 + 0.11, spell * 0.917, fi * 0.37 + spell * 1.31));
        // Two lows for each high.
        let low = (i % 3) != 2;
        let hemi = select(-1.0, 1.0, h.z > 0.5);
        var lat: f32;
        if (low) {
            // Born along the polar front, drifting poleward as they deepen.
            lat = mix(0.6, 0.95, h.x) + 0.0007 * age;
        } else {
            lat = mix(0.45, 0.85, h.x);
        }
        lat = hemi * min(lat, 1.35);
        // Steered east by the westerlies, the lows faster than the highs.
        let speed = mix(0.004, 0.008, fract(h.z * 13.7)) * select(0.55, 1.0, low) * mix(1.0, 0.0, locked);
        let lon = h.y * 6.2831853 + speed * age / max(cos(lat), 0.25);
        let c = sys_center(lat, lon);
        let r = select(mix(0.2, 0.3, fract(h.x * 7.1)), mix(0.09, 0.15, fract(h.x * 7.1)), low) / spinf;
        let dd = length(n - c);
        if (dd > r * 3.5) { continue; }
        // Deepens over a day or so, fills slowly.
        let env = smoothstep(0.0, 0.25, x) * (1.0 - smoothstep(0.6, 1.0, x)) * (1.0 - 0.6 * locked);
        let g = exp(-dd * dd / (r * r));
        p += select(mix(6.0, 12.0, h.y), -mix(10.0, 24.0, h.y), low) * env * g;
        hold = max(hold, env * exp(-dd * dd / (r * r) * 0.5));
        if (low) {
            // The cloud of a low is a comma: a head wrapped round the poleward side of the
            // centre, a band spiralling out of it (the warm front ahead, the cold front
            // curving away towards the equator behind), and the dry slot of sinking air
            // winding in between. The band winds tighter as the low matures (occlusion).
            let b = basis(c);
            let ex = dot(n - c, b[0]) / r;
            let ny = dot(n - c, b[1]) / r * hemi;
            let rho = sqrt(ex * ex + ny * ny);
            let th = atan2(ny, ex);
            let wind_up = mix(1.2, 3.2, x);
            let arm = cos(th - 1.4 - wind_up * log(rho + 0.15) + fract(h.x * 31.0) * 0.8);
            let band = smoothstep(0.1, 0.85, arm) * exp(-rho * 0.55) * smoothstep(0.15, 0.6, rho);
            let head = exp(-((ex + 0.25) * (ex + 0.25) + (ny - 0.35) * (ny - 0.35)) * 1.8);
            let slot = smoothstep(0.2, 0.9, -arm) * exp(-rho * 0.8) * smoothstep(0.2, 0.6, rho);
            lift += env * 0.022 * (band + 0.8 * head - 0.7 * slot + 0.25 * g);
        } else {
            lift -= env * g * 0.008;
        }
    }
    // Tropical cyclones: born over warm seas, drifting west and poleward, then recurving
    // east into the westerlies; they weaken fast over land and cold water.
    let amount = u.cloud_color.w;
    if (amount > 0.0 && locked < 0.5) {
        for (var i = 0; i < SYN_TROP; i++) {
            let fi = f32(i);
            let k = cyc_hash(s + vec3f(fi * 3.31, 11.1, fi * 4.93));
            let life = mix(110.0, 230.0, k.x);
            let ph = hours / life + k.y * 23.0;
            let spell = floor(ph);
            let x = ph - spell;
            let age = x * life;
            let h = cyc_hash(s + vec3f(fi * 2.71 + 0.53, spell * 0.611, fi * 1.13 + spell * 0.77));
            let hemi = select(-1.0, 1.0, h.z > 0.5);
            let lat0 = mix(0.15, 0.3, h.x);
            let lon0 = h.y * 6.2831853;
            let c0 = sys_center(hemi * lat0, lon0);
            // Only over a warm sea.
            let sea0 = textureSampleLevel(material_tex, lin, c0, 5.0).r;
            let t0 = mix(u.clim.x, u.clim.y, pow(abs(c0.y), 1.4));
            let warm = smoothstep(u.clim2.x + 0.6, u.clim2.x + 0.85, t0) * smoothstep(0.6, 0.85, sea0);
            if (warm <= 0.0) { continue; }
            let lat_a = min(lat0 + 0.0011 * age, 1.2);
            let t_rec = max((0.45 - lat0) / 0.0011, 0.0);
            let run = -0.0045 * min(age, t_rec) + 0.007 * max(age - t_rec, 0.0);
            let c = sys_center(hemi * lat_a, lon0 + run / max(cos(lat_a), 0.3));
            let r = mix(0.045, 0.075, fract(h.x * 9.3)) / spinf;
            let dd = length(n - c);
            if (dd > r * 4.0) { continue; }
            let sea_now = textureSampleLevel(material_tex, lin, c, 4.0).r;
            let env = smoothstep(0.0, 0.15, x) * (1.0 - smoothstep(0.6, 1.0, x));
            let depth = mix(25.0, 50.0, h.z) * min(amount * 1.5, 1.0) * warm * env * mix(0.2, 1.0, sea_now)
                * (1.0 - smoothstep(0.7, 1.0, lat_a));
            let g = exp(-dd * dd / (r * r));
            p -= depth * g;
            hold = max(hold, env * exp(-dd * dd / (r * r) * 0.5));
            // Spiral rain bands winding into the eyewall, clear lanes between them, the eye
            // itself sinking and clear.
            let b = basis(c);
            let ex = dot(n - c, b[0]) / r;
            let ny = dot(n - c, b[1]) / r * hemi;
            let rho = sqrt(ex * ex + ny * ny);
            let arm = cos(2.0 * atan2(ny, ex) - 3.5 * log(rho + 0.1) + h.y * 6.28);
            let bands = smoothstep(-0.1, 0.8, arm) * exp(-rho * 0.45) * smoothstep(0.25, 0.7, rho);
            let wall = exp(-pow((rho - 0.45) / 0.22, 2.0));
            let eye = 1.0 - smoothstep(0.12, 0.3, rho);
            lift += depth / 40.0 * 0.04 * (bands + 1.2 * wall - 1.5 * eye - 0.3 * smoothstep(0.0, -0.8, arm) * exp(-rho * 0.5));
        }
    }
    return vec3f(p, clamp(hold, 0.0, 1.0), lift);
}

// Divergence of a wind field at n over a spacing e.
fn divergence(tex: texture_2d_array<f32>, n: vec3f, bs: mat2x3f, e: f32) -> f32 {
    return (dot(load_at(tex, normalize(n + bs[0] * e)).xyz, bs[0]) - dot(load_at(tex, normalize(n - bs[0] * e)).xyz, bs[0])
        + dot(load_at(tex, normalize(n + bs[1] * e)).xyz, bs[1]) - dot(load_at(tex, normalize(n - bs[1] * e)).xyz, bs[1])) / (2.0 * e);
}

// How green the land is, 0..1, from its colour: forests and grasslands are dark, deserts,
// rock and ice bright. Plants hold water in the ground and breathe it out (transpiration).
fn vegetation(n: vec3f) -> f32 {
    let a = textureSampleLevel(albedo_tex, lin, n, 4.0).rgb;
    return smoothstep(0.32, 0.14, dot(a, vec3f(0.3, 0.5, 0.2)));
}

// Height of the ground above the sea, at the scale of the grid.
fn ground_elev(n: vec3f) -> f32 {
    // (Less the coastal lowlands: a shore is no mountain.)
    return max(textureSampleLevel(surface_tex, lin, n, 4.0).w - 0.03, 0.0);
}

// Lifting from warm-air advection per unit of (wind x temperature slope): the fronts.
const SIM_FRONT: f32 = 1.0;
// Lifting per unit of wind blowing up the ground's slope: orographic cloud and rain on the
// windward side of the ranges, dry sinking air (rain shadow, foehn) on the lee side.
const SIM_ORO: f32 = 0.6;

// Step, second half: heat, water and pressure, carried by the new winds.
@compute @workgroup_size(8, 8, 1)
fn scalar_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(in_a).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let n = cell_dir(id, n_cells);
    let dt = stp.dt;
    let a0 = textureLoad(in_a, vec2i(id.xy), i32(id.z), 0);
    let d0 = textureLoad(in_a, vec2i(id.xy), D + i32(id.z), 0);
    let w1 = textureLoad(in_b, vec2i(id.xy), i32(id.z), 0).xyz;
    let w2 = textureLoad(in_c, vec2i(id.xy), i32(id.z), 0).xyz;
    // The column's heat moves with the mean wind, the vapour with the lower air, the clouds
    // with the wind of mid-levels; cirrus with the wind aloft, so the anvils of the storms
    // stream far downwind of them.
    let wm = (w1 + w2) * 0.5;
    var temp = load_at(in_a, normalize(n - wm * dt)).x;
    var q = max(load_at(in_a, normalize(n - w1 * dt)).y, 0.0);
    var c = max(load_at(in_a, normalize(n - wm * dt)).z, 0.0);
    var cv = max(load_in(in_a, D, normalize(n - wm * dt)).x, 0.0);
    var ci = max(load_in(in_a, D, normalize(n - w2 * dt)).y, 0.0);
    // The ground's water stays where it is.
    var soil = d0.z;
    var p = a0.w;
    let bs = basis(n);
    let d = 1.5708 / f32(n_cells);
    let div1 = divergence(in_b, n, bs, d);
    let div2 = divergence(in_c, n, bs, d);
    // Over two cells: storms are triggered by the convergence of the broader flow, not by
    // single cells (which would feed on themselves into grid-scale noise).
    let div1w = divergence(in_b, n, bs, d * 2.0);
    let div2w = divergence(in_c, n, bs, d * 2.0);
    // Rising air: what converges below must go up (mass continuity), with the upper layer's
    // divergence as a weaker second witness.
    let rise = -div1w * 0.8 + (div2w - div1w) * 0.1;

    let td = stp.t / 24.0;
    let sp = sun_planet(td);
    let tr = temp_rad(n, td, sp);
    let sea = textureSampleLevel(material_tex, lin, n, 2.0).r;
    let land = 1.0 - sea;
    // Heat spreads between neighbouring columns like the winds and the pressure do (it damps
    // the grid-scale stripes the thermal wind would otherwise grow).
    let te = load_at(in_a, normalize(n + bs[0] * d)).x;
    let tw = load_at(in_a, normalize(n - bs[0] * d)).x;
    let tn = load_at(in_a, normalize(n + bs[1] * d)).x;
    let ts = load_at(in_a, normalize(n - bs[1] * d)).x;
    temp += dt * SIM_NU * 1.6 * (te + tw + tn + ts - 4.0 * a0.x) / (d * d);
    // Vapour and cloud are stirred between columns too, by the eddies the grid cannot hold
    // (as fast as a step allows: dt K / d^2 under 1/4), around where the air comes from:
    // sea air spreads inland, and no cloud bank stops dead at a coast.
    let sq = normalize(n - w1 * dt);
    let bq = basis(sq);
    let lq = load_at(in_a, normalize(sq + bq[0] * d)) + load_at(in_a, normalize(sq - bq[0] * d))
        + load_at(in_a, normalize(sq + bq[1] * d)) + load_at(in_a, normalize(sq - bq[1] * d));
    q = max(q + dt * SIM_NU * 2.2 * (lq.y - 4.0 * q) / (d * d), 0.0);
    let sc = normalize(n - wm * dt);
    let bc = basis(sc);
    let lc = load_at(in_a, normalize(sc + bc[0] * d)).z + load_at(in_a, normalize(sc - bc[0] * d)).z
        + load_at(in_a, normalize(sc + bc[1] * d)).z + load_at(in_a, normalize(sc - bc[1] * d)).z;
    c = max(c + dt * SIM_NU * 1.6 * (lc - 4.0 * c) / (d * d), 0.0);
    // The star's warmth: land answers within a day or so, the sea in days.
    temp += dt * (tr - temp) / mix(48.0, 24.0, land);
    // Rising air cools, sinking air warms.
    temp -= dt * SIM_STABLE * rise;

    // Fronts: where the wind brings warmer air, it glides up over the colder air ahead (warm
    // fronts, broad cloud shields); where it brings colder air, it sinks behind the front.
    // Away from the tropics, where the temperature hardly changes from place to place.
    // (Over three cells: the air masses' contrasts, not the step from sea to land at a coast,
    // which would hang a cloud bank on every shore.)
    let f3 = d * 3.0;
    let grad_t = (bs[0] * (load_at(in_a, normalize(n + bs[0] * f3)).x - load_at(in_a, normalize(n - bs[0] * f3)).x)
        + bs[1] * (load_at(in_a, normalize(n + bs[1] * f3)).x - load_at(in_a, normalize(n - bs[1] * f3)).x)) / (2.0 * f3);
    let front = clamp(-dot(wm, grad_t) * SIM_FRONT, -0.02, 0.02) * smoothstep(0.2, 0.55, abs(n.y));
    // Mountains: wind blowing up a slope is lifted, down a slope it sinks and warms.
    let e2 = d * 2.0;
    let ge = (bs[0] * (ground_elev(normalize(n + bs[0] * e2)) - ground_elev(normalize(n - bs[0] * e2)))
        + bs[1] * (ground_elev(normalize(n + bs[1] * e2)) - ground_elev(normalize(n - bs[1] * e2)))) / (2.0 * e2);
    let oro = clamp(dot(w1, ge) * SIM_ORO, -0.04, 0.04);
    temp -= dt * SIM_STABLE * 0.5 * oro;
    // The travelling highs and lows.
    let syn = synoptic(n, stp.t);
    // Locked worlds: the air rises for ever under the star (a vast permanent storm) and
    // sinks on the night side.
    let below = dot(n, sp);
    let star = u.extra.x * (0.02 * smoothstep(0.25, 0.95, below) - 0.008 * smoothstep(-0.1, -0.6, below));
    let lift_all = rise + oro + front + syn.z + star;
    // The lifting the convergence of the grid's own winds contributes counts less where it
    // feeds back on itself (the heat of the cloud it makes deepens the low that makes it).
    let forced = rise * 0.4 + oro + front + syn.z + star;

    let qs = qsat(temp);
    let rh0 = q / qs;
    // The ground near the air: the land warms by day (most in the early afternoon: the sun of
    // a couple of hours before) and cools by night, the sea hardly.
    let sp_lag = sun_planet(td - 2.5 / 24.0);
    let tsurf = tr + diurnal_swing(n, sp_lag);
    let sun = max(dot(n, sp), 0.0);
    // Evaporation: from the surface, at the surface's temperature (the sea's, not the air's:
    // otherwise latent heat would feed on itself without end). Seas most, faster in wind. The
    // air over the sea settles short of saturation: it saturates only once it is lifted (in
    // the lows, the fronts, over the ranges, in convection), not merely by lying on the sea.
    // (Air colder than the sea is not brought past saturation by it: it is warmed from below
    // and rises in cumulus instead, the convection below: lake-effect showers, cloud streets
    // over the sea behind cold fronts.)
    let evap_sea = sea * u.clim2.z * max(0.9 * min(qsat(tr), qsat(temp)) - q, 0.0) / 24.0 * (1.0 + length(w1) * 150.0);
    // Land gives back the rain it holds, by day: after a rainy spell the ground steams and the
    // afternoon cumulus boil up; a dry continent gives nothing.
    let veg = vegetation(n);
    let evap_land = land * u.clim2.z * soil * max(0.9 * min(qsat(tsurf), qsat(temp)) - q, 0.0) / 12.0 * (0.25 + 1.6 * sun)
        * (0.4 + 0.8 * veg);

    // Layer cloud: saturated air condenses, rising air sooner.
    let lift = clamp(lift_all / 0.02, 0.0, 1.0);
    var cond = min(max(q - qs * (1.0 - 0.45 * lift), 0.0), q) * min(dt, 1.0);
    // Moisture brought in by rising air condenses (the feedback that grows storms: heat, a
    // deeper low, more converging moist air). Air lifted a few kilometres by a front or a
    // low saturates from half humid at the ground: so do the continents' fronts.
    cond += min(q * max(forced, 0.0) * smoothstep(0.3, 0.7, rh0) * dt * 2.0, q - min(cond, q));

    // Convection: moist air over a warmer ground rises in cumulus, which grow into showers
    // and storms when the air is humid, warm and lifted. It takes one of: a ground warmer
    // than the air (the land by day: it starts late in the morning, peaks in the afternoon,
    // dies away in the evening; cold air flowing over warmer water), a very warm sea (the
    // tropical storm clusters), or air forced up (fronts, lows, the convergence of the trade
    // winds). Elsewhere the sea only raises small trade cumulus, and sinking air none.
    let warm = smoothstep(u.clim2.x + 0.1, u.clim2.x + 0.9, temp);
    let sst_warm = sea * smoothstep(u.clim2.x + 0.78, u.clim2.x + 0.95, tr);
    let trigger = smoothstep(0.03, 0.25, tsurf - temp)
        + sst_warm * smoothstep(0.45, 0.65, rh0) * 0.7
        + smoothstep(0.004, 0.02, forced) * 0.8
        + sea * smoothstep(0.45, 0.65, rh0) * 0.15;
    let vig = clamp(trigger, 0.0, 1.0) * smoothstep(0.25, 0.5, rh0) * warm * (1.0 - smoothstep(0.0, 0.012, -lift_all));
    // Storms come in clusters a few hundred kilometres wide that flare up and die down over
    // hours: a random field smooth in space and time.
    let trig = snoise(n * 14.0 + u.seed.yzx + vec3f(stp.t * 0.11, -stp.t * 0.08, stp.t * 0.1)) * 0.5 + 0.5;
    let fire = mix(0.08, 2.0, smoothstep(0.3, 0.8, trig));
    let conv = min(max(q - 0.35 * qs, 0.0) * vig * fire * min(dt / 3.0, 1.0), q - min(cond, q));

    // Sinking air comes down dry from aloft: deserts, highs, lee sides of the ranges.
    let subside = q * clamp(max(-lift_all, 0.0) * 1.5 * dt, 0.0, 0.5);
    q += dt * (evap_sea + evap_land) - cond - conv - subside;
    soil -= dt * evap_land * 0.6;
    let rh = q / qs;
    // Layer cloud rains out in hours, evaporates in dry or sinking air.
    let rain = c * min(dt / 6.0, 1.0);
    let dry = c * min(dt * (0.5 * max(1.0 - rh, 0.0) + 3.0 * max(-lift_all, 0.0)), 1.0);
    c += cond - rain - dry;
    // Convective cloud: the big ones shower within the hour or two and spread their anvils
    // into cirrus; the rest evaporates as the heating fades.
    let rain_cv = cv * min(dt / 1.5, 1.0) * smoothstep(0.02, 0.15, cv);
    let anvil = cv * min(dt / 3.0, 1.0) * smoothstep(0.03, 0.2, cv);
    let fade = cv * min(dt * 0.6 * (1.0 - vig), 1.0);
    cv += conv - rain_cv - anvil - fade;
    // Cirrus: from the anvils, and from moist air lifted in the fronts and lows; it
    // sublimates in a day, sooner in sinking air.
    let lifted = min(max(lift_all, 0.0) * smoothstep(0.6, 1.0, rh) * q * dt * 0.5, max(q, 0.0));
    ci += anvil * 0.8 + lifted - ci * min(dt * (1.0 / 18.0 + 4.0 * max(-lift_all, 0.0)), 1.0);
    q += dry + fade - lifted;
    // Latent heat warms the air where it condenses (and evaporating cloud cools it). (A share of
    // it only: the rest goes into the sinking air around, over a wider area than a cell; all
    // of it would let each cloud dig its own low and draw in the moist air that feeds it, a
    // runaway that fills the grid with round clouds.)
    temp += SIM_LATENT * (0.25 * (cond - dry) + 0.7 * (conv - fade));
    // Rain soaks the ground, which also slowly returns to its usual wetness (rivers, lakes,
    // the water table, the plants: wet under forests, dry in deserts).
    soil += (rain + rain_cv) * land * 1.2;
    soil = clamp(soil + dt * (mix(0.08, 0.75, veg) - soil) / 120.0, 0.0, 1.0);
    // A whisper of noise, smooth in space and time: the weather never repeats.
    temp += snoise(n * 9.0 + vec3f(stp.t * 0.37, stp.t * 0.21, -stp.t * 0.29)) * 0.0006 * dt;
    // The air radiates any large departure away.
    temp = clamp(temp, tr - 0.8, tr + 0.8);
    // Surface pressure: the columns' convergence piles air up; it relaxes slowly towards the
    // circulation's pattern, lower where the air is warmer than the air around it (a thermal
    // low), and quickly towards the travelling systems where they are.
    let ring = d * 6.0;
    let around = (load_at(in_a, normalize(n + bs[0] * ring)).x + load_at(in_a, normalize(n - bs[0] * ring)).x
        + load_at(in_a, normalize(n + bs[1] * ring)).x + load_at(in_a, normalize(n - bs[1] * ring)).x) * 0.25;
    let warm_air = clamp(temp - around, -1.0, 1.0);
    let pl = (load_at(in_a, normalize(n + bs[0] * d)).w + load_at(in_a, normalize(n - bs[0] * d)).w
        + load_at(in_a, normalize(n + bs[1] * d)).w + load_at(in_a, normalize(n - bs[1] * d)).w - 4.0 * p) / (d * d);
    let tau = mix(96.0, 8.0, syn.y);
    p += dt * (-SIM_K * (div1 + div2) * 0.5 - (p - p_equilibrium(n, sp, warm_air) - syn.x) / tau + SIM_NU * 1.6 * pl);
    p = clamp(p, -90.0, 60.0);
    textureStore(out_a, vec2i(id.xy), i32(id.z), vec4f(temp, max(q, 0.0), max(c, 0.0), p));
    textureStore(out_a, vec2i(id.xy), D + i32(id.z), vec4f(max(cv, 0.0), max(ci, 0.0), soil, vig));
}
