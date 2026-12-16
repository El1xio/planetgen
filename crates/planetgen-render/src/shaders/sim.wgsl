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

// Cube face (x) and face coordinates (yz, -1..1) of a direction: the inverse of face_dir.
fn cube_coords(d: vec3f) -> vec3f {
    let a = abs(d);
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { return vec3f(0.0, -d.z / a.x, -d.y / a.x); }
        return vec3f(1.0, d.z / a.x, -d.y / a.x);
    }
    if (a.y >= a.z) {
        if (d.y > 0.0) { return vec3f(2.0, d.x / a.y, d.z / a.y); }
        return vec3f(3.0, d.x / a.y, -d.z / a.y);
    }
    if (d.z > 0.0) { return vec3f(4.0, d.x / a.z, -d.y / a.z); }
    return vec3f(5.0, -d.x / a.z, -d.y / a.z);
}

// One cell of a face, by index; indices past the face's edge are looked up on the
// neighbouring face (the direction of that cell centre, carried over the edge), so the grid
// has no seams.
fn tap(tex: texture_2d_array<f32>, face: i32, x: i32, y: i32, n: i32) -> vec4f {
    if (x >= 0 && y >= 0 && x < n && y < n) {
        return textureLoad(tex, vec2i(x, y), face, 0);
    }
    let a = (f32(x) + 0.5) / f32(n) * 2.0 - 1.0;
    let b = (f32(y) + 0.5) / f32(n) * 2.0 - 1.0;
    var d: vec3f;
    switch face {
        case 0: { d = vec3f(1.0, -b, -a); }
        case 1: { d = vec3f(-1.0, -b, a); }
        case 2: { d = vec3f(a, 1.0, b); }
        case 3: { d = vec3f(a, -1.0, -b); }
        case 4: { d = vec3f(a, -b, 1.0); }
        default: { d = vec3f(-a, -b, -1.0); }
    }
    // Interpolated on the neighbouring face too (a nearest read there leaves a kink at every
    // edge, which sends ripples along the grid).
    let fc = cube_coords(normalize(d));
    let f2 = i32(fc.x);
    let p = (fc.yz * 0.5 + 0.5) * f32(n) - 0.5;
    let p0 = floor(p);
    let f = clamp(p - p0, vec2f(0.0), vec2f(1.0));
    let x0 = clamp(i32(p0.x), 0, n - 1);
    let y0 = clamp(i32(p0.y), 0, n - 1);
    let x1 = clamp(i32(p0.x) + 1, 0, n - 1);
    let y1 = clamp(i32(p0.y) + 1, 0, n - 1);
    let t00 = textureLoad(tex, vec2i(x0, y0), f2, 0);
    let t10 = textureLoad(tex, vec2i(x1, y0), f2, 0);
    let t01 = textureLoad(tex, vec2i(x0, y1), f2, 0);
    let t11 = textureLoad(tex, vec2i(x1, y1), f2, 0);
    return mix(mix(t00, t10, f.x), mix(t01, t11, f.x), f.y);
}

// Bilinear read of a state at any direction, seamless across the faces.
fn load_at(tex: texture_2d_array<f32>, d: vec3f) -> vec4f {
    let n = i32(textureDimensions(tex).x);
    let fc = cube_coords(d);
    let face = i32(fc.x);
    let p = (fc.yz * 0.5 + 0.5) * f32(n) - 0.5;
    let p0 = floor(p);
    let f = p - p0;
    let x0 = i32(p0.x);
    let y0 = i32(p0.y);
    let a = tap(tex, face, x0, y0, n);
    let b = tap(tex, face, x0 + 1, y0, n);
    let c = tap(tex, face, x0, y0 + 1, n);
    let e = tap(tex, face, x0 + 1, y0 + 1, n);
    return mix(mix(a, b, f.x), mix(c, e, f.x), f.y);
}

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

fn cell_dir(id: vec3u, n: u32) -> vec3f {
    return face_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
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

// Divergence of a wind field at n over a spacing e.
fn divergence(tex: texture_2d_array<f32>, n: vec3f, bs: mat2x3f, e: f32) -> f32 {
    return (dot(load_at(tex, normalize(n + bs[0] * e)).xyz, bs[0]) - dot(load_at(tex, normalize(n - bs[0] * e)).xyz, bs[0])
        + dot(load_at(tex, normalize(n + bs[1] * e)).xyz, bs[1]) - dot(load_at(tex, normalize(n - bs[1] * e)).xyz, bs[1])) / (2.0 * e);
}

// Step, second half: heat, water and pressure, carried by the new winds.
@compute @workgroup_size(8, 8, 1)
fn scalar_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(in_a).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let n = cell_dir(id, n_cells);
    let dt = stp.dt;
    let a0 = textureLoad(in_a, vec2i(id.xy), i32(id.z), 0);
    let w1 = textureLoad(in_b, vec2i(id.xy), i32(id.z), 0).xyz;
    let w2 = textureLoad(in_c, vec2i(id.xy), i32(id.z), 0).xyz;
    // The column's heat moves with the mean wind, the vapour with the lower air, the clouds
    // with the wind of mid-levels.
    let wm = (w1 + w2) * 0.5;
    var temp = load_at(in_a, normalize(n - wm * dt)).x;
    var q = max(load_at(in_a, normalize(n - w1 * dt)).y, 0.0);
    var c = max(load_at(in_a, normalize(n - wm * dt)).z, 0.0);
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
    // divergence as a weaker second witness. (The upper one alone carries a slight bias on
    // the grid, which would warm the whole planet by sinking that does not happen.)
    let rise = -div1w * 0.8 + (div2w - div1w) * 0.1;

    let td = stp.t / 24.0;
    let sp = sun_planet(td);
    let tr = temp_rad(n, td, sp);
    let sea = textureSampleLevel(material_tex, lin, n, 2.0).r;
    let land = 1.0 - sea;
    // The star's warmth: land answers within a day or so, the sea in days.
    temp += dt * (tr - temp) / mix(48.0, 24.0, land);
    // Rising air cools, sinking air warms.
    temp -= dt * SIM_STABLE * rise;
    let qs = qsat(temp);
    // Evaporation: from the surface, at the surface's temperature (the sea's, not the air's:
    // otherwise latent heat would feed on itself without end). Seas most, damp ground a
    // little, faster in wind (strong winds stir the sea: the fuel of hurricanes).
    let evap = (sea + 0.06 * land) * u.clim2.z * max(qsat(tr) - q, 0.0) / 24.0 * (1.0 + length(w1) * 150.0);
    // Condensation: saturated air condenses, rising air sooner.
    let lift = clamp(rise / 0.02, 0.0, 1.0);
    var cond = min(max(q - qs * (1.0 - 0.3 * lift), 0.0), q) * min(dt, 1.0);
    // Convection: warm, moist air near the ground is unstable; past ~75 % humidity it rises
    // in storms that condense part of it within hours (more over a sun-warmed land by day).
    // Storms come in clusters a few hundred kilometres wide that flare up and die down over
    // hours: a random field smooth in space and time (cell-by-cell triggers would heat the air
    // like white noise and fill the tropics with ripples of pressure).
    let warm = smoothstep(u.clim2.x + 0.1, u.clim2.x + 0.9, temp);
    let heating = 1.0 + land * 1.5 * max(dot(n, sp), 0.0);
    let trig = snoise(n * 14.0 + u.seed.yzx + vec3f(stp.t * 0.06, -stp.t * 0.04, stp.t * 0.05)) * 0.5 + 0.5;
    let fire = smoothstep(0.4, 0.85, trig) * 1.8;
    cond += min(max(q - 0.75 * qs, 0.0) * warm * heating * fire * min(dt / 4.0, 1.0), q - min(cond, q));
    // Moisture brought in by rising air condenses (the feedback that grows storms: heat, a
    // deeper low, more converging moist air).
    cond += min(q * max(rise, 0.0) * smoothstep(0.55, 0.85, q / qs) * dt * 2.0, q - min(cond, q));
    // Sinking air comes down dry from aloft: deserts, highs.
    let subside = q * clamp(max(-rise, 0.0) * 1.5 * dt, 0.0, 0.5);
    q += dt * evap - cond - subside;
    // Cloud water: rains out in hours, evaporates in dry air.
    let rh = q / qs;
    let rain = c * min(dt / 6.0, 1.0);
    let dry = c * min(dt * 0.5 * max(1.0 - rh, 0.0), 1.0);
    c += cond - rain - dry;
    q += dry;
    // Latent heat warms the air where it condenses (and evaporating cloud cools it).
    temp += SIM_LATENT * (cond - dry);
    // A whisper of noise, smooth in space and time (cell-by-cell noise would ripple the
    // pressure aloft): the weather never repeats; chaos needs no more than that.
    temp += snoise(n * 9.0 + vec3f(stp.t * 0.37, stp.t * 0.21, -stp.t * 0.29)) * 0.0006 * dt;
    // The air radiates any large departure away.
    temp = clamp(temp, tr - 0.8, tr + 0.8);
    // Surface pressure: the columns' convergence piles air up; it relaxes slowly towards the
    // circulation's pattern, lower where the air is warmer than the air around it (a thermal
    // low: relative to its surroundings, so the planet's mean pressure does not drift).
    let ring = d * 6.0;
    let around = (load_at(in_a, normalize(n + bs[0] * ring)).x + load_at(in_a, normalize(n - bs[0] * ring)).x
        + load_at(in_a, normalize(n + bs[1] * ring)).x + load_at(in_a, normalize(n - bs[1] * ring)).x) * 0.25;
    let warm_air = clamp(temp - around, -1.0, 1.0);
    let pl = (load_at(in_a, normalize(n + bs[0] * d)).w + load_at(in_a, normalize(n - bs[0] * d)).w
        + load_at(in_a, normalize(n + bs[1] * d)).w + load_at(in_a, normalize(n - bs[1] * d)).w - 4.0 * p) / (d * d);
    p += dt * (-SIM_K * (div1 + div2) * 0.5 - (p - p_equilibrium(n, sp, warm_air)) / 96.0 + SIM_NU * 1.6 * pl);
    p = clamp(p, -90.0, 60.0);
    textureStore(out_a, vec2i(id.xy), i32(id.z), vec4f(temp, max(q, 0.0), max(c, 0.0), p));
}
