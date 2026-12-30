// Shared by the render layers. Prepended with planetgen-core's noise.wgsl.

const PI: f32 = 3.14159265;

struct Frame {
    view_proj: mat4x4f,
    inv_view_proj: mat4x4f,
    cam: vec4f,          // camera position xyz, time
    sun: vec4f,          // direction to the star xyz, intensity
    sun_color: vec4f,    // linear rgb, exposure
    planet: vec4f,       // radius (1), displacement, liquid emission, liquid roughness
    atm: vec4f,          // rayleigh beta rgb (per radius unit), thickness
    atm2: vec4f,         // mie beta, enabled, mie g, polar flattening
    cloud: vec4f,        // coverage, opacity, frequency, altitude
    cloud_color: vec4f,  // linear rgb (giants: upper deck colour), cyclones
    seed: vec4f,         // cloud seed offset xyz, giant upper deck
    screen: vec4f,       // width, height, angle covered by one pixel, giant top haze
    ring: vec4f,         // inner radius, outer radius, opacity, enabled
    ring_color: vec4f,   // linear rgb, planet spin
    ring_normal: vec4f,  // ring plane normal xyz, giant band count
    detail: vec4f,       // micro-detail frequency, strength, enabled, wave strength
    deck2: vec4f,        // giants: second upper-deck tint (linear rgb), volumetric shell depth
    haze: vec4f,         // giants: top haze colour (linear rgb), volumetric density
    extra: vec4f,        // tidal locking, star body, corona, star brightness
    thermal: vec4f,      // emission temperature (K), giant glow strength, unused x2
    patch_c: vec4f,      // detail patch: centre direction xyz, half-size (tangent units)
    patch_t1: vec4f,     // patch axis 1, enabled
    patch_t2: vec4f,     // patch axis 2, opacity (a new patch fades in)
    bio: vec4f,          // bioluminescence on land: linear rgb, strength
    bio2: vec4f,         // bioluminescence in the seas: linear rgb; march quality (steps scale)
    axis: vec4f,         // cos and sin of the axial tilt, weather patch valid, volcanic activity
    wclock: vec4f,       // weather time (days), times of keyframes A and B, blend towards B
    lean: vec4f,         // cos and sin of the azimuth the axis leans towards, then of the turn of the starry sky
    view2: vec4f,        // display layer (0 normal, 1 wind, 2 temperature, 3 humidity, 4 pressure, 5 clouds, 6 rain), its opacity, transparent background, part drawn (0 all, 1 space alone, 2 the body alone)
    clim: vec4f,         // climate: equator and pole temperatures, cooling with altitude, moisture frequency
    clim2: vec4f,        // freezing, boiling, water available (0..1), length of the day (hours)
    simu: vec4f,         // stateful atmosphere on (1), planet radius (km), unused x2
    city: vec4f,         // city lights: warm light (linear rgb), strength (0: no city)
    city2: vec4f,        // cold light of the towers (linear rgb), lights left on by day
    city3: vec4f,        // light of the megastructures (linear rgb), depth of their trenches
    occl: array<vec4f, 4>, // eclipses: bodies of the system, centre xyz (world, planet radii), radius
    occl_n: vec4f,       // how many of them, angular radius of the star (radians), unused x2
    star_dir: vec4f,     // the star in the sky: direction from the camera, angular radius (0: not drawn)
    star_color: vec4f,   // linear rgb, glare (1: the Sun from the Earth)
    star_view: vec4f,    // share of the disc in view, temperature (K), lens effects (0.5; +2: a companion passing before the main star), share left by the planet alone
    shine: vec4f,        // planetshine: direction to the neighbouring world, sine of its angular radius
    shine_color: vec4f,  // its light over the star's (linear rgb), 1 when there is some, 2 when it is another star
    more_dir: array<vec4f, 2>, // the other stars of the system, as star_dir, star_color, star_view
    more_color: array<vec4f, 2>,
    more_view: array<vec4f, 2>,
    tune: vec4f,         // set by hand for every world (View::lights), 1 as made: by night, light from all round; of the towns; their projectors
}

// The light from all round set by hand, where the sun stands that high (sine): days stay as made.
fn tuned(mu: f32) -> f32 { return mix(u.tune.x, 1.0, smoothstep(-0.20, 0.05, mu)); }

// Light of the neighbouring world falling on a surface facing `n` (world space). It comes from
// a wide disc: it fades softly where that disc sinks below the horizon.
fn planetshine(n: vec3f) -> vec3f {
    if (u.shine_color.w < 0.5) { return vec3f(0.0); }
    let mu = dot(n, u.shine.xyz);
    let w = u.shine.w;
    let f = select(max(mu, 0.0), (mu + w) * (mu + w) / (4.0 * w), abs(mu) < w);
    return u.shine_color.rgb * u.sun.w * u.sun_color.rgb * f;
}

// The same light when it is a second sun's, where a neighbouring world's is left out.
fn second_sun(n: vec3f) -> vec3f {
    if (u.shine_color.w < 1.5) { return vec3f(0.0); }
    return planetshine(n);
}

// Eclipses: the share of the star's disc still seen from `p` (world space) past the bodies
// of the system that stand in front of it. 1 exactly when there are none.
fn eclipse(p: vec3f) -> f32 {
    let n = i32(u.occl_n.x);
    if (n == 0) { return 1.0; }
    let l = normalize(u.sun.xyz);
    let rs = u.occl_n.y;
    var lit = 1.0;
    for (var k = 0; k < 4; k++) {
        if (k >= n) { break; }
        let o = u.occl[k];
        let d = o.xyz - p;
        let dist = length(d);
        if (dist <= o.w || dot(d, l) <= 0.0) { continue; }
        let dn = d / dist;
        let ro = asin(clamp(o.w / dist, 0.0, 1.0));
        // Angle between the body and the star (atan2: precise for tiny angles).
        let sep = atan2(length(cross(dn, l)), dot(dn, l));
        // Total when the body's disc holds the star's, nothing once they part, smooth
        // between; a body smaller than the star leaves a ring (annular eclipse).
        let full = min(ro * ro / (rs * rs), 1.0);
        lit *= 1.0 - full * (1.0 - smoothstep(abs(ro - rs), ro + rs, sep));
    }
    return lit;
}

// Colour of the city's light from its baked warmth (0 cold white, 1 sodium, 2 the
// megastructures' gold) and intensity: dim light reads deep red-orange, as sodium does from
// orbit, the brightest cores burn towards white.
fn city_tint(warm: f32, g: f32) -> vec3f {
    let base = mix(mix(u.city2.rgb, u.city.rgb, clamp(warm, 0.0, 1.0)), u.city3.rgb, clamp(warm - 1.0, 0.0, 1.0));
    let m = max(max(base.r, base.g), max(base.b, 1e-3));
    let deep = base * base / m;
    let hot = mix(base, vec3f(1.0, 0.95, 0.86), 0.75);
    // The megastructures stay golden however bright they burn.
    // Thin rings averaged over a texel are dim, but still gold, never reddened.
    let gold = clamp(warm - 1.0, 0.0, 1.0);
    let whiten = smoothstep(1.5, 4.0, g) * (1.0 - 0.8 * gold);
    let low = mix(mix(deep, base, smoothstep(0.08, 0.45, g)), base, gold);
    return mix(low, hot, whiten);
}

// Linear RGB of a black body, brightest channel 1, slightly saturated (same fit as
// planetgen_core::blackbody).
fn blackbody(t_k: f32) -> vec3f {
    let t = clamp(t_k, 500.0, 40000.0) / 100.0;
    var r = 255.0;
    var g = 0.0;
    var b = 255.0;
    if (t <= 66.0) {
        g = 99.4708 * log(t) - 161.11957;
    } else {
        r = 329.69873 * pow(t - 60.0, -0.13320476);
        g = 288.12216 * pow(t - 60.0, -0.07551485);
    }
    if (t < 66.0) {
        b = select(138.51773 * log(max(t - 10.0, 1e-3)) - 305.0448, 0.0, t <= 19.0);
    }
    let c = clamp(vec3f(r, g, b) / 255.0, vec3f(0.0), vec3f(1.0));
    let lin = select(pow((c + 0.055) / 1.055, vec3f(2.4)), c / 12.92, c <= vec3f(0.04045));
    let sat = pow(lin, vec3f(1.5));
    return sat / max(max(sat.r, sat.g), max(sat.b, 1e-6));
}

@group(0) @binding(0) var<uniform> u: Frame;
// The planet's generated fields, read by both layers (weather needs land and sea).
@group(0) @binding(1) var lin: sampler;
@group(0) @binding(2) var surface_tex: texture_cube<f32>;
@group(0) @binding(3) var albedo_tex: texture_cube<f32>;
@group(0) @binding(4) var material_tex: texture_cube<f32>;
// Local high-resolution patch over the region in view (see planetgen_core::PatchSpec).
@group(0) @binding(5) var patch_surface: texture_2d_array<f32>;
@group(0) @binding(6) var patch_albedo: texture_2d_array<f32>;
@group(0) @binding(7) var patch_material: texture_2d_array<f32>;
// The weather field (cover, cloud-top altitude) baked once per planet and cloud settings by
// bake_weather.wgsl: far too costly to evaluate several times per pixel and frame.
@group(0) @binding(8) var weather_tex: texture_cube<f32>;
// The same over the detail patch, finer, for close views (in the patch layout).
@group(0) @binding(9) var weather_patch: texture_2d<f32>;
// Live weather: the field is baked at keyframes (WEATHER_KEY_DAYS apart, lib.rs) and the
// frame blends the two around its time. binding 8 holds keyframe A, this one keyframe B.
@group(0) @binding(10) var weather_next: texture_cube<f32>;
// The stateful atmosphere (sim.wgsl), as the render layers read it: temperature, relative
// humidity, cloud water, pressure anomaly (sim_a); wind (radians per hour) and rain (sim_b).
// The air (cube 0: temperature, relative humidity, cloud water, pressure anomaly) and the
// sea (cube 1: surface current xyz, surface temperature): sim_view.wgsl.
@group(0) @binding(11) var sim_a: texture_cube_array<f32>;
@group(0) @binding(12) var sim_b: texture_cube<f32>;
// Wind of the upper layer (radians per hour).
@group(0) @binding(13) var sim_c: texture_cube<f32>;
// Where the air over each place was at the weather keyframes, carried back along the
// simulated winds (sim_lag.wgsl), as a displacement: a cube per phase.
@group(0) @binding(14) var lag_tex: texture_cube_array<f32>;
// (sim_b.w holds the cirrus ice, sim_c.w the convective cloud water: sim_view.wgsl.)

// Rain from the stateful atmosphere at n (cloud water raining out per hour): layer cloud
// rains out in hours, showers in an hour or two (sim.wgsl).
fn sim_rain(n: vec3f) -> f32 {
    let c = textureSampleLevel(sim_a, lin, n, 0, 0.0).z;
    let cv = textureSampleLevel(sim_c, lin, n, 0.0).w;
    return c / 6.0 + cv / 1.5 * smoothstep(0.02, 0.15, cv);
}

// Days between two baked weather keyframes (same as lib.rs).
const WEATHER_KEY_DAYS: f32 = 0.125;
// The weather turns as a whole relative to the ground (radians a day, ~11 degrees), carried
// by the winds, so clouds slide over the continents...
const WEATHER_WIND: f32 = 0.19;
// ...while the noise behind every system drifts through its domain, so they form, change
// shape and break up (noise units a day).
fn weather_drift(t: f32) -> vec3f {
    return vec3f(0.31, 0.12, -0.36) * t;
}

// Whether the stateful atmosphere makes the clouds (sim_clouds), rather than only carrying
// the stateless field along its winds (worlds whose clouds are not of water: lib.rs,
// cloud_threshold).
fn sim_clouds_on() -> bool { return u.simu.x > 0.5 && u.simu.w > 0.5; }

// Simulated time, hours (the weather clock is in days).
fn sim_hours() -> f32 { return u.wclock.x * 24.0; }

// ---------------------------------------------------------------- events
//
// Things that happen and pass as the simulation runs: `count` sites at a time, each busy for
// a spell of `len_lo`..`len_hi` hours then replaced by another, somewhere else on the
// sphere, drawn anew each spell. Only a `rate` share of the spells is active. Returns, at
// the planet-fixed direction d, the event's core (x, 0..1, its size growing through its
// life as flows spread) and a broad halo around it (y). `size`: radius in radians at the
// height of the event; `salt` separates the kinds of event.
fn events(d: vec3f, hours: f32, count: i32, len_lo: f32, len_hi: f32, rate: f32, size: f32, salt: f32) -> vec2f {
    var core = 0.0;
    var halo = 0.0;
    let s = u.seed.xyz * 0.37 + vec3f(salt);
    for (var i = 0; i < count; i++) {
        let fi = f32(i);
        let k = cyc_hash(s + vec3f(fi * 7.31, 2.9, fi * 1.7));
        let len = mix(len_lo, len_hi, k.x);
        let ph = hours / len + k.y * 13.0;
        let spell = floor(ph);
        let x = ph - spell;
        let h = cyc_hash(s + vec3f(fi * 3.1 + 0.37, spell * 0.713, fi + spell * 1.93));
        if (h.z > rate) { continue; }
        // A site anywhere on the sphere, evenly spread.
        let z = h.x * 2.0 - 1.0;
        let lon = h.y * 6.2831853;
        let r = sqrt(max(1.0 - z * z, 0.0));
        let c = vec3f(r * cos(lon), z, r * sin(lon));
        let dist = length(d - c);
        if (dist > size * 6.0) { continue; }
        // Bursts quickly, then dies away slowly.
        let env = smoothstep(0.0, 0.06, x) * pow(1.0 - x, 1.6);
        let rad = size * mix(0.35, 1.0, sqrt(x)) * mix(0.7, 1.3, fract(h.z * 17.0));
        core = max(core, env * (1.0 - smoothstep(rad * 0.25, rad, dist)));
        halo = max(halo, env * exp(-dist * dist / (rad * rad * 6.0)));
    }
    return vec2f(core, halo);
}

// Axial tilt: the spin axis leans by the tilt angle towards the azimuth in u.lean (towards
// the star in northern summer), from the planet's axis frame to the world and back.
fn yrot_cs(p: vec3f, c: f32, s: f32) -> vec3f {
    return vec3f(c * p.x - s * p.z, p.y, s * p.x + c * p.z);
}
fn tilt_fwd(p: vec3f) -> vec3f {
    let c = u.axis.x;
    let s = u.axis.y;
    let q = yrot_cs(p, u.lean.x, -u.lean.y);
    return yrot_cs(vec3f(q.x, c * q.y - s * q.z, s * q.y + c * q.z), u.lean.x, u.lean.y);
}
fn tilt_inv(p: vec3f) -> vec3f {
    let c = u.axis.x;
    let s = u.axis.y;
    let q = yrot_cs(p, u.lean.x, -u.lean.y);
    return yrot_cs(vec3f(q.x, c * q.y + s * q.z, -s * q.y + c * q.z), u.lean.x, u.lean.y);
}
// Planet-fixed <-> world directions: spin about the axis, then the axis' tilt.
fn to_world(p: vec3f) -> vec3f { return tilt_fwd(spin(p, u.ring_color.w)); }
fn to_planet(p: vec3f) -> vec3f { return spin(tilt_inv(p), -u.ring_color.w); }

// Steps of a ray march at the frame's quality: fewer while the view moves (lib.rs).
fn march_steps(full: i32) -> i32 {
    return max(i32(f32(full) * clamp(u.bio2.w, 0.25, 1.0) + 0.5), 4);
}

// Mip level of the weather cube for a footprint of `angle` radians on the sphere.
fn weather_lod(angle: f32) -> f32 {
    let texel = 1.5708 / f32(textureDimensions(weather_tex).x);
    return clamp(log2(max(angle, 1e-9) / texel), 0.0, 8.0);
}

// Where the cloud now at n was at the frame's weather keyframe A (b false) or B: carried
// back along the simulated winds, or with the stateless weather turned back with the
// planet-wide drift.
fn cloud_from(n: vec3f, b: bool) -> vec3f {
    if (u.simu.x < 0.5) {
        return spin(n, -WEATHER_WIND * (u.wclock.x - select(u.wclock.y, u.wclock.z, b)));
    }
    if (ray_lag_set) {
        return normalize(n + select(ray_lag_a, ray_lag_b, b));
    }
    return normalize(n + cloud_lag(n, b));
}

// The displacement behind cloud_from. Keyframe A's trajectories are in phase u.simu.z, B's
// in the other.
fn cloud_lag(n: vec3f, b: bool) -> vec3f {
    let one = (u.simu.z > 0.5) != b;
    return textureSampleLevel(lag_tex, lin, n, select(0, 1, one), 0.0).xyz;
}

// The displacements, read once for a whole ray through the cloud deck (cloud_lag_ray): the
// flow is smooth on the scale of the deck's depth, and the march reads them at every step.
var<private> ray_lag_set: bool = false;
var<private> ray_lag_a: vec3f;
var<private> ray_lag_b: vec3f;
// (And which keyframe their small texture is of there: a noise too dear for every step.)
var<private> ray_flow: f32;

fn cloud_lag_ray(n: vec3f) {
    if (u.simu.x < 0.5) { return; }
    ray_lag_a = cloud_lag(n, false);
    ray_lag_b = cloud_lag(n, true);
    ray_flow = cloud_flow_mix(n);
    ray_lag_set = true;
}

// Blend of the two keyframes' cloud fields (a, b), keeping the contrast of the cover: a plain
// mix of two different fields washes out halfway (thin veils where either has a cloud) and
// sharpens again at the keyframe, a pulse every keyframe. Departures from the local mean
// (ma, mb: the fields read coarser) are scaled back up by the blend's loss of variance.
// With the stateful atmosphere both channels are textures (weather_texture), both kept so.
fn weather_mix(a: vec2f, b: vec2f, ma: vec2f, mb: vec2f, f: f32) -> vec2f {
    let m = mix(ma, mb, f);
    let g = inverseSqrt(f * f + (1.0 - f) * (1.0 - f));
    let d = clamp(m + (mix(a, b, f) - m) * g, vec2f(0.0), vec2f(1.0));
    if (sim_clouds_on()) { return d; }
    return vec2f(d.x, mix(a.y, b.y, f));
}

// Levels coarser than the read that give the local mean of the cover (weather_mix).
const WEATHER_MEAN_LOD: f32 = 3.0;

// Baked weather at a planet-fixed direction: (optical density 0..1, cloud-top altitude 0..1).
// Each keyframe is read where the cloud now here was at its time (cloud_from), then the two
// are blended: the clouds travel and change shape smoothly between keyframes.
fn weather(n: vec3f, lod: f32) -> vec2f {
    let na = cloud_from(n, false);
    var w = textureSampleLevel(weather_tex, lin, na, lod).xy;
    var nb = na;
    if (u.wclock.w > 0.0) {
        nb = cloud_from(n, true);
        let b = textureSampleLevel(weather_next, lin, nb, lod).xy;
        let ma = textureSampleLevel(weather_tex, lin, na, lod + WEATHER_MEAN_LOD).xy;
        let mb = textureSampleLevel(weather_next, lin, nb, lod + WEATHER_MEAN_LOD).xy;
        w = weather_mix(w, b, ma, mb, u.wclock.w);
    }
    if (u.patch_t1.w > 0.5 && u.axis.z > 0.5) {
        // (The patch, then the atmosphere's clouds over both, below.)
        let pu = patch_uv(n);
        if (pu.z > 0.0) {
            w = mix(w, textureSampleLevel(weather_patch, lin, pu.xy, 0.0).xy, pu.z);
        }
    }
    if (sim_clouds_on()) {
        w = sim_clouds(n, w, lod, na, nb);
    }
    return w;
}

// The stateful atmosphere's clouds, applied as the field is read, so they follow every step
// of the simulation (minutes) rather than the baked keyframes (hours). The simulation says
// where there is cloud and of which kind; the baked field (here only a texture:
// weather_texture) gives it its shape. Each kind's amount is a threshold on its texture: a
// little water shows as scattered cells or the densest hearts of a mass, more fills it in,
// so the cover grows, frays and breaks up as the simulated water comes and goes, wherever the
// winds carry it, over sea and land alike.
fn sim_clouds(n: vec3f, w: vec2f, lod: f32, na: vec3f, nb: vec3f) -> vec2f {
    let sa = textureSampleLevel(sim_a, lin, n, 0, 0.0);
    let cv = textureSampleLevel(sim_c, lin, n, 0.0).w;
    let ice = textureSampleLevel(sim_b, lin, n, 0.0).w;
    let rh = clamp(sa.y, 0.0, 1.2);
    // How readily the simulated water shows as cloud: measured so that the share of the sky
    // the coverage setting asks for is clouded on average (cloud_threshold, sim::cloud_gain:
    // the same formulas as here, keep them in step).
    let gain = select(mix(0.35, 2.5, clamp(u.cloud.x, 0.0, 1.0)), u.thermal.z, u.thermal.z > 0.0 && u.thermal.z < 1e8);
    // Layer cloud: fronts, lows, the windward side of ranges; and, as climate models have
    // it, humid air short of saturation partly clouded already (the air is not uniform within
    // a cell of the grid): broken fields that thicken as the air moistens.
    // (Under a high the air sinks and the sky clears, however moist the ground.)
    let humid = smoothstep(0.3, 0.72, rh) * mix(0.25, 0.95, smoothstep(8.0, -8.0, sa.w)) * min(gain, 1.0);
    let la = clamp(max(smoothstep(0.0, 0.1, sa.z * gain), humid), 0.0, 1.0);
    let e1 = 1.0 - 0.72 * la;
    // Thick inside, thinning to frayed veils at the margins; never a uniform sheet.
    let layer = smoothstep(e1 - 0.16, e1 + 0.14, w.x) * mix(0.4, 1.0, la) * (0.45 + 0.55 * smoothstep(e1, e1 + 0.5, w.x));
    // Convective cloud: fair-weather cumulus cells, growing into towering storm clusters.
    // (Cells with clear air between them even when vigorous: only the storm clusters, the
    // heaviest convection, merge into solid masses.)
    let ca = smoothstep(0.0, 0.3, cv * gain);
    let e2 = 1.02 - mix(0.6, 0.85, smoothstep(0.6, 1.0, ca)) * ca;
    // (Soft-edged: from orbit cumulus fields read as a grain of small soft puffs, not cut-out
    // flakes.)
    let cumu = smoothstep(e2 - 0.24, e2 + 0.2, w.y) * mix(0.15, 0.85, ca) * (0.45 + 0.55 * smoothstep(e2, e2 + 0.45, w.y));
    // Cirrus: thin fibres, the layer texture read at another place of the sphere.
    var fib = textureSampleLevel(weather_tex, lin, na.zxy, lod).x;
    if (u.wclock.w > 0.0) {
        fib = mix(fib, textureSampleLevel(weather_next, lin, nb.zxy, lod).x, u.wclock.w);
    }
    let ia = smoothstep(0.0, 0.12, ice * gain);
    let veil = ia * smoothstep(0.4, 0.8, fib) * 0.3;
    var dens = max(layer, cumu);
    // Cloud tops: low decks, higher thick frontal shields; cumulus from shallow puffs to
    // towers as the convection grows vigorous.
    let top_l = mix(0.3, 0.8, smoothstep(0.3, 1.0, la) * smoothstep(0.05, 0.4, sa.z * gain));
    // (A tall top over a thin cover would stand as a sheer wall, seen edge-on as a bright
    // blade: only the vigorous storm clusters tower.)
    let top_c = mix(0.22, 0.95, smoothstep(0.55, 1.0, ca) * smoothstep(0.3, 0.7, cumu));
    // (One kind passes into the other: switched, the deck stood in plates with sheer edges.)
    var top = mix(top_l, top_c, smoothstep(-0.22, 0.22, cumu - layer));
    if (veil > dens) { top = mix(top, 0.95, smoothstep(0.0, 0.08, veil - dens)); }
    dens = max(dens, veil);
    return vec2f(clamp(dens, 0.0, 1.0), top);
}

// Small-scale cloud texture is read once per keyframe where the air came from (cloud_from),
// like the cover, and the two blended: blending the places instead would leave the texture
// standing still. This weight swaps keyframes over part of the interval only, so most of the
// time a single read is needed; when, varies over the planet (n, a planet-fixed direction),
// so the swap creeps across it instead of the whole sky changing at once halfway between
// keyframes, a jump every keyframe.
fn cloud_flow_mix(n: vec3f) -> f32 {
    if (ray_lag_set) { return ray_flow; }
    // (Before and after the swap, the same everywhere.)
    if (u.wclock.w <= 0.02) { return 0.0; }
    if (u.wclock.w >= 0.98) { return 1.0; }
    let c = 0.5 + 0.28 * clamp(snoise(n * 2.2 + u.seed.yzx) * 1.4, -1.0, 1.0);
    return smoothstep(c - 0.2, c + 0.2, u.wclock.w);
}

// Patch coordinates of a planet-fixed direction (xy) and how much of the patch to use
// there (z: 1 inside, fading to 0 at its edges).
fn patch_uv(d: vec3f) -> vec3f {
    let c = dot(d, u.patch_c.xyz);
    let l = d / max(c, 1e-4);
    let uv = vec2f(dot(l, u.patch_t1.xyz), dot(l, u.patch_t2.xyz)) / u.patch_c.w * 0.5 + 0.5;
    let edge = min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y));
    let w = smoothstep(0.0, 0.08, edge) * step(0.0, c) * u.patch_t2.w;
    return vec3f(clamp(uv, vec2f(0.0), vec2f(1.0)), w);
}

// Planet spin about its axis: world <-> planet-fixed directions.
fn spin(p: vec3f, a: f32) -> vec3f {
    let c = cos(a);
    let s = sin(a);
    return vec3f(c * p.x - s * p.z, p.y, s * p.x + c * p.z);
}

// Upper cloud deck of a giant, 0..1, in planet-fixed directions: ammonia-ice cirrus drawn
// out along the jets, gathered on some latitudes and absent from others. It floats above
// the painted bands and shades them, which is what gives a giant its depth.
fn gas_deck(n: vec3f) -> f32 {
    let cov = u.seed.w;
    if (cov <= 0.0) { return 0.0; }
    let bands = max(u.ring_normal.w, 1.0);
    let lat = asin(clamp(n.y, -1.0, 1.0));
    let s = u.seed.xyz + weather_drift(u.wclock.x) * 0.5;
    // Sheared by its own jets, offset from the bands below: the layers do not line up.
    let jet = cos(lat * bands * 1.1 + s.x);
    let q = spin(n, jet * 0.5);
    let w = fbm(vec3f(q.x * 3.0, q.y * 9.0, q.z * 3.0) + s, 4, 2.0, 0.5);
    let streak = fbm(vec3f(q.x * 7.0, q.y * 40.0, q.z * 7.0) + s.zxy + vec3f(w * 0.8), 5, 2.1, 0.5);
    let puffs = fbm(q * 22.0 + s.yzx + vec3f(w), 3, 2.2, 0.5);
    // Some latitudes are cloudy, others clear.
    let zonal = sin(lat * bands * 0.7 + w * 2.5 + s.y) * 0.5 + 0.5;
    let v = zonal * 0.55 + streak * 0.9 + puffs * 0.25 + w * 0.3;
    // Even a dense deck leaves gaps through which the bands show.
    let th = 1.25 - cov * 0.55;
    return smoothstep(th, th + 0.22, v + 0.35);
}

// Returns (near, far) distances, or (-1, -1) when the ray misses.
fn ray_sphere(ro: vec3f, rd: vec3f, r: f32) -> vec2f {
    let b = dot(ro, rd);
    let c = dot(ro, ro) - r * r;
    let h = b * b - c;
    if (h < 0.0) { return vec2f(-1.0, -1.0); }
    let s = sqrt(h);
    return vec2f(-b - s, -b + s);
}

// ---------------------------------------------------------------- weather
//
// Cloud cover organised the way a real atmosphere organises it, rather than noise spread
// evenly: a narrow equatorial band of storm clusters, clear subtropical belts (clearest over
// land, the deserts), trade-wind cumulus fields and stratocumulus decks over the oceans,
// frontal bands curling round the mid-latitude lows, cirrus drawn out by the jet stream,
// flat polar stratus. Returns (cover 0..1, cloud-top altitude 0..1) for the volume.


// Voronoi distances (F1, F2) to jittered cell centres.
// Centres stay in the middle half of their cell, so the 8 cells around p are enough.
fn vor(p: vec3f) -> vec2f {
    let cell = floor(p - 0.5);
    var f1 = 9.0;
    var f2 = 9.0;
    for (var k = 0; k < 8; k++) {
        let o = vec3f(f32(k & 1), f32((k >> 1) & 1), f32((k >> 2) & 1));
        let c = cell + o;
        let d = length(p - (c + 0.25 + 0.5 * cyc_hash(c)));
        if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) { f2 = d; }
    }
    return vec2f(f1, f2);
}

// Separate round puffs of varied size (cumulus fields), 0..1.
fn puffs(p: vec3f) -> f32 {
    // Warped lookup and lumpy outline: real cumulus are clumps, not discs.
    let wp = p + vec3f(snoise(p * 0.7), snoise(p * 0.7 + vec3f(4.1)), snoise(p * 0.7 + vec3f(8.3))) * 0.35;
    let v = vor(wp);
    let size = 0.2 + 0.3 * cyc_hash(floor(wp - 0.5) + vec3f(13.0)).x;
    let lump = snoise(p * 3.1) * 0.12 + snoise(p * 6.7) * 0.06;
    return 1.0 - smoothstep(size * 0.3, size, v.x + lump);
}

// Closed cells: filled cells with thin clear seams between them (stratocumulus), 0..1.
fn closed_cells(p: vec3f) -> f32 {
    let v = vor(p);
    return smoothstep(0.02, 0.16, v.y - v.x);
}

// Cloud cover as a share of the surface. The renderer measures the raw weather field over
// the whole sphere and passes the value above which exactly `coverage` of the surface lies
// (thermal.z), and how far above it the densest part of the cloud lies (thermal.w; 0 while
// not measured). Clouds are not cut out at that value: their optical thickness grows
// continuously from a faint frayed fringe at the edge through translucent veils to opaque
// cores, the way real cloud masses thin out at their margins.
// Returns (optical density 0..1, cloud-top altitude 0..1).
fn weather_eval(n0: vec3f, t: f32) -> vec2f {
    let raw = weather_raw(n0, t);
    // (The texture of the stateful atmosphere's clouds: sim_clouds places them.)
    if (sim_clouds_on()) { return raw.xy; }
    if (u.thermal.w <= 0.0) { return vec2f(clamp(raw.x, 0.0, 1.0), raw.y); }
    let q = u.thermal.z;
    let x = (raw.x - q) / u.thermal.w;
    // Faint wisps just outside the measured share, thin veil at its edge, opaque within.
    var dens = 0.08 * smoothstep(-0.6, 0.0, x) + 0.92 * smoothstep(-0.1, 2.2, x);
    // Mottling: thicker and thinner patches inside the masses (embedded convection, gaps,
    // overlapping layers), so a cloud body is never a uniform white sheet.
    let k = u.cloud.z / 2.2;
    let mq = spin(n0, -WEATHER_WIND * t) * k * 22.0 + u.seed.zyx + weather_drift(t) + vec3f(3.1);
    let mott = fbm(vec3f(mq.x, mq.y * 1.6, mq.z), 4, 2.1, 0.55);
    // (Not on overcast worlds: their deck is continuous, patterned by overcast_tint.)
    let over = smoothstep(0.95, 1.0, u.cloud.x);
    dens *= 1.0 - 0.5 * (1.0 - over) * smoothstep(-0.15, 0.55, mott) * smoothstep(0.05, 0.5, dens) * (1.0 - 0.4 * smoothstep(0.8, 1.0, dens));
    // Thin high cirrus over the rest: translucent fibres along the jets and anvil outflow.
    let c = clamp(u.cloud.x, 0.0, 1.0);
    let veil = raw.z * mix(0.12, 0.26, c);
    var top = raw.y;
    if (veil > dens) { top = mix(top, 0.95, smoothstep(0.0, 0.08, veil - dens)); }
    dens = max(dens, veil);
    return vec2f(dens, top);
}

// The weather field before calibration (only its ordering matters for the cover), plus the
// cloud-top altitude (y) and a thin cirrus veil (z, 0..1, outside the calibrated cover).
// `t`: weather time, days. The systems are carried round by the wind and evolve; land and sea
// (and the star, on locked worlds) stay where they are below them.
fn weather_raw(n0: vec3f, t: f32) -> vec3f {
    if (u.cloud.y <= 0.0) { return vec3f(0.0); }
    if (sim_clouds_on()) { return weather_texture(n0, t); }
    // Cyclones wind the whole field into spirals first.
    // Locked worlds: the permanent storm under the star winds the field first.
    let ts = tidal_storm(n0, t);
    let cy = cyclones(spin(ts.xyz, -WEATHER_WIND * t), t);
    let n = cy.xyz;
    let s0 = u.seed.xyz;
    let s = s0 + weather_drift(t);
    let k = u.cloud.z / 2.2;
    // Coverage organises the weather: more cover means larger, better organised systems.
    let c = clamp(u.cloud.x, 0.0, 1.0);
    // Each planet has its own weather style, so no two skies look alike: the scale of its
    // systems (x), how strongly its winds comb them into zonal streaks (y), and whether its
    // cloud is mostly stratiform sheets or cumuliform fields (z).
    let st = cyc_hash(s0 * 0.173 + vec3f(5.3, 1.1, 9.7));
    let grow = mix(1.2, 0.75, c) * mix(0.75, 1.35, st.x);

    // Rossby waves: the latitude itself meanders.
    let w = vec3f(snoise(n * 1.4 + s), snoise(n * 1.4 + s + vec3f(5.1)), snoise(n * 1.4 + s + vec3f(9.7)));
    let lat = asin(clamp(n.y, -1.0, 1.0)) + w.y * 0.1;
    let a = abs(lat);

    // Land or sea below (smoothed), for rocky worlds.
    let sea = textureSampleLevel(material_tex, lin, n0, 4.0).r;
    let land = 1.0 - sea;

    // Wind: easterly trades, westerlies, polar easterlies. Features are drawn out along it,
    // more where the wind is strong (the jets at mid-latitudes).
    let jet = smoothstep(0.5, 0.8, a) * (1.0 - smoothstep(1.0, 1.3, a));
    let stretch = 1.0 + (2.5 * jet + 0.8 * (1.0 - smoothstep(0.1, 0.5, a))) * mix(0.35, 1.8, st.y);
    // Two levels of eddies advect the lookup: systems curl and shed filaments instead of
    // keeping the round outlines of plain noise.
    let qw0 = n * k + w * 0.15;
    let e1 = vec3f(snoise(qw0 * 3.3 + s.yzx), snoise(qw0 * 3.3 + s.yzx + vec3f(3.7)), snoise(qw0 * 3.3 + s.yzx + vec3f(7.9)));
    let qw1 = qw0 + e1 * 0.05;
    let e2 = vec3f(snoise(qw1 * 9.0 + s.zxy), snoise(qw1 * 9.0 + s.zxy + vec3f(2.3)), snoise(qw1 * 9.0 + s.zxy + vec3f(6.1)));
    let qw = qw1 + e2 * 0.012;

    // --- Climatology (where each regime lives).
    let itcz_lat = 0.06 * snoise(vec3f(n.x * 2.0, 0.0, n.z * 2.0) + s);
    let itcz = exp(-pow2c((lat - itcz_lat) / 0.17));
    let subtropics = smoothstep(0.2, 0.38, a) * (1.0 - smoothstep(0.5, 0.68, a));
    let trades = smoothstep(0.05, 0.2, a) * (1.0 - smoothstep(0.4, 0.55, a));
    let storm_track = smoothstep(0.55, 0.78, a) * (1.0 - smoothstep(1.15, 1.35, a));
    let polar = smoothstep(1.15, 1.4, a);

    // Moisture: a broad, continuous field that every regime rides on, so cloud masses have
    // dense hearts and thinning margins instead of a uniform fill.
    let moist = fbm(vec3f(qw.x * 2.6, qw.y * 2.6 * (1.0 + jet), qw.z * 2.6) * grow + s + vec3f(4.4), 5, 2.0, 0.5) * 0.5 + 0.5;

    // --- Regimes.
    // Equatorial storm clusters: clumps of towering cumulonimbus, dense at the core.
    let clump_n = fbm(qw * 7.0 * grow + s.zxy, 4, 2.1, 0.5);
    let towers = itcz * smoothstep(-0.1 - 0.2 * c, 0.6 - 0.15 * c, clump_n) * mix(0.85, 1.0, land);

    // Trade cumulus: fields of small separate puffs, over the sea mostly. They read from
    // orbit as a fine grain, so they stay thin.
    var trade_cu = 0.0;
    if (trades > 0.01) {
        let popfield = smoothstep(-0.5, 0.4, snoise(qw * 4.0 + s.yzx));
        if (popfield > 0.0) {
            let pq = qw * grow;
            let pop = max(puffs(vec3f(pq.x * 70.0, pq.y * 70.0 * stretch, pq.z * 70.0) + s), puffs(pq * 30.0 + s.zxy) * 0.75);
            trade_cu = trades * pop * popfield * mix(0.6, 0.25, land) * mix(1.4, 0.6, st.z);
        }
    }

    // Stratocumulus decks: wide sheets of closed cells over cool subtropical oceans.
    let deck_area = smoothstep(0.0, 0.55, snoise(qw * 2.2 + s + vec3f(2.0)) + 0.15);
    let strato_w = smoothstep(0.3, 0.55, a) * (1.0 - smoothstep(0.85, 1.0, a)) * sea * deck_area * mix(0.4, 1.5, st.z);
    var strato = 0.0;
    if (strato_w > 0.01) {
        // Closed cells are small (tens of km): from orbit they read as a fine, soft texture.
        strato = strato_w * mix(0.45, 0.75, closed_cells(qw * 130.0 + s.zyx));
    }

    // Fronts: long bands along the ridges of a warped field, curling into commas round the
    // lows. Kept continuous: a sharp crest of dense cloud fading out on both flanks.
    let fq = vec3f(qw.x * 2.4, qw.y * 6.0, qw.z * 2.4) * grow + w * 0.9 + s.zxy;
    let ridge = 1.0 - abs(snoise(fq) + 0.1 * snoise(fq * 5.0));
    let band = pow(clamp(ridge, 0.0, 1.0), mix(3.0, 1.8, c));
    let along = smoothstep(-0.6, 0.5, snoise(fq * 0.45 + vec3f(7.7)));
    // Broad cloud shields ahead of the fronts: big masses that grow with the coverage.
    let shield = smoothstep(0.1 - 0.3 * c, 0.75 - 0.25 * c, fbm(qw * 3.0 * grow + s.yzx + w * 0.5, 5, 2.0, 0.5));
    let fronts = storm_track * max(band * mix(0.4, 1.0, along), shield * mix(0.6, 0.95, st.z));
    // Cold-air cumulus behind the fronts: open cells.
    let cold_w = storm_track * smoothstep(0.0, 0.5, snoise(fq * 0.7 + vec3f(4.0)));
    var cold_cu = 0.0;
    if (cold_w > 0.01) {
        cold_cu = cold_w * puffs(qw * 45.0 + s.yxz) * 0.45;
    }

    // Polar stratus: flat, pale, extensive.
    let pol = polar * smoothstep(-0.4, 0.5, fbm(qw * 3.0 + s, 3, 2.0, 0.5)) * 0.65;

    // Subtropical highs suppress clouds, deserts most of all.
    let suppress = 1.0 - subtropics * mix(0.55, 0.95, land);

    var cov = max(max(towers, fronts), max(max(trade_cu, strato), max(cold_cu, pol)));
    cov *= suppress * mix(0.5, 1.3, moist);
    // Clear regions: large areas of sinking air between the systems, fewer at high coverage
    // but never gone, so the planet does not vanish under a uniform white coat.
    let sink = smoothstep(0.0, 0.5, fbm(qw * 1.7 + s.yxz + vec3f(3.3), 4, 2.0, 0.5));
    cov *= 1.0 - sink * mix(0.9, 0.4, c);

    // Tidally locked worlds: convection piles clouds under the star, the night side clears.
    let sub_star = dot(n0, normalize(u.sun.xyz));
    cov += u.extra.x * (0.45 * smoothstep(0.3, 1.0, sub_star) * (clump_n * 0.5 + 0.5) - 0.8 * smoothstep(-0.1, -0.6, sub_star) * cov);
    // The storm under the star: its towering core and the spiral arms of its two gyres.
    cov += ts.w * (0.75 + 0.35 * moist);
    // Cyclones: dense spiral arms, clear eye.
    cov += max(cy.w, 0.0) * (0.5 + 0.35 * moist);
    cov *= 1.0 - max(-cy.w, 0.0);

    // Where no regime makes cloud, a broad smooth field orders the clear sky: at high
    // coverage the threshold falls into it and new cloud spreads as coherent masses.
    let bg = fbm(qw * 2.2 * grow + s.zyx + vec3f(1.7), 5, 2.0, 0.5);
    cov += (1.0 - smoothstep(0.0, 0.45, cov)) * (0.14 * bg + 0.06 * moist - 0.16);

    // Ragged margins: fine structure drawn out along the wind, strongest where the cover is
    // thin, so edges fray into streets, filaments and wisps; cores keep their mass.
    let fr = fbm(vec3f(qw.x * 40.0, qw.y * 40.0 * stretch, qw.z * 40.0) + s.yzx, 4, 2.2, 0.5);
    let fr2 = snoise(vec3f(qw.x * 130.0, qw.y * 130.0 * stretch * 1.5, qw.z * 130.0) + s.zxy);
    let margin = 1.0 - smoothstep(0.15, 0.7, cov);
    cov += (fr * 0.1 + fr2 * 0.015) * mix(0.35, 1.0, margin);

    // The climate below steers the clouds: humid air and the rising air of the lows make
    // them, dry sinking air in the highs clears them; by day warm moist land boils up into
    // fair-weather cumulus that dies away in the evening (the clouds follow the sun round).
    // Without the stateful atmosphere (sim.wgsl), the analytic climate steers the clouds:
    // humid air and the rising air of the lows make them, dry sinking air in the highs clears
    // them; by day warm moist land boils up into fair-weather cumulus. (With it, its clouds are
    // applied as the field is read: sim_clouds.)
    let sp = sun_planet(t);
    if (!sim_clouds_on()) {
        let temp_air = temp_at(n0, t, sp).x;
        let pr = pressure_at(n0, t, sp);
        let rh = humid_at(n0, t, temp_air, pr);
        cov *= mix(0.4, 1.3, smoothstep(0.3, 0.95, rh));
        cov += clamp((1008.0 - pr) / 25.0, 0.0, 1.0) * 0.25 - clamp((pr - 1020.0) / 20.0, 0.0, 1.0) * 0.2;
        let warm_air = smoothstep(u.clim2.x - 0.2, u.clim2.x + 0.6, temp_air);
        let afternoon = smoothstep(0.15, 0.7, dot(n0, sp)) * land * rh * warm_air * (1.0 - u.extra.x);
        if (afternoon > 0.02) {
            cov += afternoon * puffs(qw * 60.0 * grow + s.zyx + vec3f(1.3)) * 0.4;
        }
    }

    // Cirrus veil: fibres combed by the jets, anvils spreading from the storm clusters.
    let cq = vec3f(qw.x * 6.0, qw.y * 6.0 * (1.0 + 5.0 * jet), qw.z * 6.0) + w * 0.6;
    let fib = fbm(vec3f(cq.x * 4.0, cq.y * 9.0, cq.z * 4.0) + s.zyx, 3, 2.3, 0.6) * 0.5 + 0.5;
    let cir_area = smoothstep(0.45, 0.8, fbm(cq + s, 4, 2.2, 0.55) * 0.5 + 0.5);
    let anvil = itcz * smoothstep(-0.2, 0.5, clump_n);
    let veil = clamp(max(jet * cir_area, anvil * 0.8) * smoothstep(0.35, 0.85, fib) * 1.6, 0.0, 1.0);

    // Cloud-top altitude by regime: towers and fronts high, cumulus and decks low.
    var top = 0.35;
    top = mix(top, 1.0, smoothstep(0.1, 0.6, towers));
    top = mix(top, 0.8, smoothstep(0.1, 0.6, fronts));
    top = mix(top, 0.28, smoothstep(0.1, 0.5, strato + pol) * (1.0 - smoothstep(0.2, 0.6, fronts)));
    top = mix(top, 0.25, smoothstep(0.05, 0.3, trade_cu + cold_cu) * (1.0 - smoothstep(0.2, 0.6, fronts + towers)));
    top = mix(top, 0.9, max(cy.w, 0.0));
    // Deep convection under the star: the highest cloud tops of the planet.
    top = mix(top, 1.0, clamp(ts.w, 0.0, 1.0) * u.extra.x);
    return vec3f(cov, top, veil);
}

// With the stateful atmosphere, the simulation says where the clouds are and of which kind
// (sim_clouds); the baked field only gives them their texture: x, the masses, bands and
// frayed margins of layer cloud; y, fields of cumulus cells in clusters. Both spread over
// 0..1 evenly enough for the simulated amounts to be thresholds on them. Nothing here
// depends on latitude, land or sea: the simulation decides that.
fn weather_texture(n: vec3f, t: f32) -> vec3f {
    let s0 = u.seed.xyz;
    let s = s0 + weather_drift(t);
    let k = u.cloud.z / 2.2;
    let st = cyc_hash(s0 * 0.173 + vec3f(5.3, 1.1, 9.7));
    let grow = mix(0.75, 1.35, st.x);
    let w = vec3f(snoise(n * 1.4 + s), snoise(n * 1.4 + s + vec3f(5.1)), snoise(n * 1.4 + s + vec3f(9.7)));
    let a = abs(asin(clamp(n.y, -1.0, 1.0)) + w.y * 0.1);
    // Drawn out along the zonal winds, most along the jets.
    let jet = smoothstep(0.5, 0.8, a) * (1.0 - smoothstep(1.0, 1.3, a));
    let stretch = 1.0 + (2.5 * jet + 0.8 * (1.0 - smoothstep(0.1, 0.5, a))) * mix(0.35, 1.8, st.y);
    // Two levels of eddies advect the lookup: masses curl and shed filaments.
    let qw0 = n * k + w * 0.15;
    let e1 = vec3f(snoise(qw0 * 3.3 + s.yzx), snoise(qw0 * 3.3 + s.yzx + vec3f(3.7)), snoise(qw0 * 3.3 + s.yzx + vec3f(7.9)));
    let qw1 = qw0 + e1 * 0.05;
    let e2 = vec3f(snoise(qw1 * 9.0 + s.zxy), snoise(qw1 * 9.0 + s.zxy + vec3f(2.3)), snoise(qw1 * 9.0 + s.zxy + vec3f(6.1)));
    let qw = qw1 + e2 * 0.012;
    // Masses with dense hearts and thinning margins.
    let masses = fbm(vec3f(qw.x * 2.6, qw.y * 2.6 * (1.0 + jet), qw.z * 2.6) * grow + s + vec3f(4.4), 5, 2.0, 0.5);
    // Bands along the ridges of a warped field: fronts, cloud streets.
    let fq = vec3f(qw.x * 2.4, qw.y * 6.0, qw.z * 2.4) * grow + w * 0.9 + s.zxy;
    let ridge = 1.0 - abs(snoise(fq) + 0.1 * snoise(fq * 5.0));
    // Frayed margins drawn out along the wind.
    let fr = fbm(vec3f(qw.x * 40.0, qw.y * 40.0 * stretch, qw.z * 40.0) + s.yzx, 4, 2.2, 0.5);
    let fr2 = snoise(vec3f(qw.x * 130.0, qw.y * 130.0 * stretch * 1.5, qw.z * 130.0) + s.zxy);
    // (The fine grain mostly at the margins, as the cover reads it: inside the masses it
    // would hatch them with streaks.)
    let body = 0.36 + masses * 0.95 + (ridge - 0.6) * 0.3;
    let edge = 1.0 - smoothstep(0.15, 0.45, abs(body - 0.55));
    let layer = body + (fr * 0.1 + fr2 * 0.012) * mix(0.4, 1.0, edge);
    // Cumulus: cells of varied sizes, gathered in clusters. (No finer than the baked cube
    // resolves: smaller puffs, magnified, would show as hard flakes; the grain finer than
    // this is the render's own, cloud_tex in composite.wgsl.)
    // (Read nearly unwarped: the eddies that draw layer cloud into filaments would smear the
    // cells into blades.)
    let pq = (qw0 + e1 * 0.008) * grow;
    let clump = fbm(pq * 7.0 + s.zxy, 3, 2.1, 0.5);
    let cells = max(puffs(pq * 26.0 + s.zxy), puffs(pq * 13.0 + s.yxz) * 0.85);
    let cu = 0.42 + clump * 0.9 + (cells - 0.3) * 0.35 + fr * 0.1;
    return vec3f(clamp(layer, 0.0, 1.0), clamp(cu, 0.0, 1.0), 0.0);
}

fn cloud_density(n: vec3f, lod: f32) -> f32 {
    return weather(n, lod).x;
}

fn cyc_hash(p: vec3f) -> vec3f {
    var q = fract(p * vec3f(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

// Spiral storms. Returns the wound direction (xyz) and a density bias (w): positive in the
// spiral arms near the centre, negative in the eye.
// Tidally locked worlds never stop heating the same spot: under the star, convection piles a
// vast towering storm, fed by two giant gyres either side of the equator, a little west of
// it, turning in opposite senses (the Matsuno-Gill pattern of climate models of locked
// planets); their spiral bands wind into the core and slowly turn. The star is fixed above
// a locked world, so its direction is planet-fixed. Returns the wound direction (xyz) and
// a cover bias (w).
fn tidal_storm(n: vec3f, t: f32) -> vec4f {
    let amount = u.extra.x;
    if (amount <= 0.0) { return vec4f(n, 0.0); }
    let sun = normalize(u.sun.xyz);
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(sun.y) > 0.95) { up = vec3f(1.0, 0.0, 0.0); }
    let east = normalize(cross(up, sun));
    let north = cross(sun, east);
    var p = n;
    var bias = 0.0;
    for (var i = 0; i < 2; i++) {
        let side = select(-1.0, 1.0, i == 0);
        let lat = 0.5 * side;
        let lon = -0.55;
        let c = normalize(sun * cos(lat) * cos(lon) + east * cos(lat) * sin(lon) + north * sin(lat));
        let size = 0.42;
        let x = acos(clamp(dot(n, c), -1.0, 1.0)) / size;
        if (x > 2.6) { continue; }
        var cu = vec3f(0.0, 1.0, 0.0);
        if (abs(c.y) > 0.95) { cu = vec3f(1.0, 0.0, 0.0); }
        let e = normalize(cross(cu, c));
        let nn = cross(c, e);
        let lx = dot(p - c, e);
        let ly = dot(p - c, nn);
        // Winds faster towards the centre; no turn at the rim, so nothing jumps there.
        let turn = side * 4.0 * exp(-x * 0.8) * (1.0 - smoothstep(1.8, 2.6, x));
        let ct = cos(turn);
        let st = sin(turn);
        p = normalize(c + e * (ct * lx - st * ly) + nn * (st * lx + ct * ly) + c * dot(p - c, c));
        // Spiral bands, slowly turning as the simulation runs.
        let theta = atan2(ly, lx);
        let arm = sin(2.0 * theta + side * 4.5 * log(x + 0.1) - side * t * 1.2);
        let arms = (smoothstep(-0.1, 0.8, arm) - 0.5) * exp(-x * 0.7) * (1.0 - smoothstep(1.6, 2.5, x));
        bias += 0.3 * exp(-pow2c((x - 0.8) / 0.6)) + 0.55 * arms;
    }
    // The core: one mass of towering cumulonimbus right under the star.
    let ss = acos(clamp(dot(n, sun), -1.0, 1.0));
    bias += 0.95 * (1.0 - smoothstep(0.12, 0.5, ss));
    return vec4f(p, clamp(bias, -0.6, 1.2) * amount);
}

// ---------------------------------------------------------------- climate
//
// A simple general circulation driven by the climate settings and the star. Temperature:
// latitude (or the star, on locked worlds), the season (tilt of the axis, place on the
// orbit), the time of day, altitude, moving air masses. Pressure: the circulation cells
// (Hadley, Ferrel, polar; more of them on fast spinners, a single one on slow ones), heat
// lows and cold highs over the continents, travelling highs and lows, storms. Wind: from
// the pressure field, geostrophic away from the equator, down the slope near it. Humidity:
// the seas, rising and sinking air, heat. The clouds follow it (weather_raw).

// Spin of the planet (radians) at weather time t (days): the frame's, carried on by the day.
fn spin_at(t: f32) -> f32 {
    if (u.extra.x > 0.5) { return u.ring_color.w; }
    return u.ring_color.w + 6.2831853 * (t - u.wclock.x) * 24.0 / max(u.clim2.w, 0.05);
}

// Direction of the star, planet-fixed, at weather time t.
fn sun_planet(t: f32) -> vec3f {
    return spin(tilt_inv(normalize(u.sun.xyz)), -spin_at(t));
}

// Insolation averaged over a day, at sin(latitude) sl and sin(declination of the star) sd,
// in units of the full flux (1/pi at the equator on an equinox).
fn day_insolation(sl: f32, sd: f32) -> f32 {
    let cl = sqrt(max(1.0 - sl * sl, 0.0));
    let cd = sqrt(max(1.0 - sd * sd, 0.0));
    let h0 = acos(clamp(-sl * sd / max(cl * cd, 1e-4), -1.0, 1.0));
    return (h0 * sl * sd + cl * cd * sin(h0)) / PI;
}

// Saturation vapour, in units of its value at 0 °C (Clausius-Clapeyron, ~7 % per degree).
fn qsat(t: f32) -> f32 {
    return clamp(exp(0.065 * (slider_kelvin(t) - 273.15)), 0.004, 80.0);
}

// Kelvin from the scale of the climate settings (planetgen_core::kelvin).
fn slider_kelvin(t: f32) -> f32 {
    if (t < 0.0) { return 273.15 + 45.0 * t; }
    if (t < 1.0) { return 273.15 + 30.0 * t; }
    if (t < 2.0) { return 303.15 + 35.0 * (t - 1.0); }
    return 338.15 + 150.0 * (t - 2.0);
}

// Near-surface air temperature (x, in the settings' scale) and its seasonal departure (y).
fn temp_at(n: vec3f, t: f32, sp: vec3f) -> vec2f {
    let locked = u.extra.x;
    let t_lat = mix(u.clim.x, u.clim.y, pow(abs(n.y), 1.4));
    let t_tidal = mix(u.clim.y, u.clim.x, pow(clamp(dot(n, sp) * 0.5 + 0.5, 0.0, 1.0), 1.6));
    var temp = mix(t_lat, t_tidal, locked);
    let range = max(u.clim.x - u.clim.y, 0.2);
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 4.0).r;
    let qd = day_insolation(n.y, sp.y);
    // Seasons: continents swing far more than the seas.
    let season = (qd - day_insolation(n.y, 0.0)) / 0.318 * range * mix(0.3, 0.8, land) * (1.0 - locked);
    // Day and night, the land again far more than the sea.
    let diurnal = (max(dot(n, sp), 0.0) - qd) * range * mix(0.05, 0.3, land) * (1.0 - locked);
    let elev = max(textureSampleLevel(surface_tex, lin, n, 3.0).w, 0.0);
    let nn = spin(n, -WEATHER_WIND * t);
    let air = fbm(nn * 3.0 + u.seed.yzx + weather_drift(t) + vec3f(5.0), 3, 2.0, 0.5) * 0.12;
    temp += season + diurnal - u.clim.z * elev + air;
    return vec2f(temp, season);
}

// Snow lying on the land and ice on the sea as the stateful atmosphere has it now (0..1
// each): the snow line follows the seasons and the cold spells, down the slopes in winter,
// back up them in spring; the pack ice spreads over the polar seas in winter and breaks up
// in summer. d: planet-fixed direction; elev: the ground's height there (surface .w).
fn seasonal_cover(d: vec3f, elev: f32) -> vec2f {
    if (u.simu.x < 0.5 || u.clim2.z < 0.5 || u.extra.y > 0.5) { return vec2f(0.0); }
    let sa = textureSampleLevel(sim_a, lin, d, 0, 0.0);
    let sea = textureSampleLevel(sim_a, lin, d, 1, 0.0);
    // The air of the last days, without the warmth of the afternoon or the chill of the night
    // (snow does not come and go with them), colder up the ranges than the cell around them.
    // (Less `mild`: how much milder the air and the seas run than in the first version of the
    // atmosphere, which the snow lines and pack ice of the planets made then were drawn by.
    // They stay where those planets have them.)
    let mild = 0.06 * (1.0 - d.y * d.y) * (1.0 - u.extra.x);
    let ta = textureSampleLevel(sim_a, lin, d, 2, 0.0).x - mild
        - u.clim.z * max(elev - textureSampleLevel(surface_tex, lin, d, 3.0).w, 0.0);
    // Ragged edges: drifts, sheltered hollows, the snow lingering in some places longer.
    let g = snoise(d * 90.0 + u.seed.xyz) * 0.5 + snoise(d * 260.0 + u.seed.zxy) * 0.25;
    let snow = smoothstep(0.03, -0.07, ta + g * 0.05) * smoothstep(0.2, 0.5, sa.y + 0.25);
    // Sea water freezes a little below 0 (-0.04 on the settings' scale). The pack's edge is
    // ragged (tongues and bays a few hundred km across, broken into floes at its margin), and
    // the pack itself is cut by leads of open water.
    let gi = snoise(d * 11.0 + u.seed.yzx) * 0.6 + snoise(d * 35.0 + u.seed.xzy) * 0.3 + g * 0.2;
    var ice = smoothstep(-0.025, -0.075, sea.w - mild + gi * 0.05);
    let floes = snoise(d * 140.0 + u.seed.zyx) * 0.65 + snoise(d * 380.0) * 0.35;
    ice *= smoothstep(-0.75, -0.45, floes - (1.0 - ice) * 1.2);
    return vec2f(snow, ice);
}

// Day and night near the ground (settings' scale): warmer than the column by day, colder at
// night, the land far more than the sea.
fn diurnal_swing(n: vec3f, sp: vec3f) -> f32 {
    let range = max(u.clim.x - u.clim.y, 0.2);
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 4.0).r;
    return (max(dot(n, sp), 0.0) - day_insolation(n.y, sp.y)) * range * mix(0.05, 0.3, land) * (1.0 - u.extra.x);
}

// How much a storm centred at c (noise frame) can feed: warm sea under it.
fn cyclone_fuel(c: vec3f, t: f32) -> f32 {
    let g = spin(c, WEATHER_WIND * t);
    let sea = textureSampleLevel(material_tex, lin, g, 5.0).r;
    let tl = mix(u.clim.x, u.clim.y, pow(abs(g.y), 1.4));
    let warm = smoothstep(u.clim2.x + 0.2, u.clim2.x + 0.9, tl);
    return mix(0.3, 1.0, sea * warm * u.clim2.z);
}

// Depth of the storms' lows at n (noise frame), 0..1-ish (centres as in cyclones()).
fn cyclone_low(n: vec3f, t: f32) -> f32 {
    let amount = u.cloud_color.w;
    if (amount <= 0.0) { return 0.0; }
    let cov = clamp(u.cloud.x, 0.0, 1.0);
    let count = i32(ceil(amount * 5.0 + cov * 3.0));
    var low = 0.0;
    for (var i = 0; i < count; i++) {
        let h = cyc_hash(u.seed.xyz * 0.61 + vec3f(f32(i) * 4.7, 1.3, f32(i) * 2.9));
        let lat = mix(0.25, 0.75, h.x) * select(-1.0, 1.0, h.z > 0.5);
        let lon = h.y * 6.2831853;
        let c = vec3f(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
        var size = mix(0.07, 0.16, fract(h.x * 7.3 + h.y * 3.1)) * (0.8 + 0.9 * cov);
        if (i == 0) { size *= 1.0 + 0.8 * smoothstep(0.65, 1.0, cov); }
        let x = acos(clamp(dot(n, c), -1.0, 1.0)) / size;
        if (x > 3.0) { continue; }
        let life = 0.55 + 0.45 * cos(t * mix(0.5, 1.2, fract(h.x * 23.0)));
        low += min(amount * 1.5, 1.0) * life * cyclone_fuel(c, t) * exp(-x * x * 0.6);
    }
    return low;
}

// Sea-level pressure, hPa.
fn pressure_at(n: vec3f, t: f32, sp: vec3f) -> f32 {
    let lat = asin(clamp(n.y, -1.0, 1.0));
    let dec = asin(clamp(sp.y, -1.0, 1.0));
    let locked = u.extra.x;
    // Circulation cells: lows at the equator (the ITCZ, following the sun's latitude) and
    // the polar fronts, highs in the subtropics and at the poles.
    let cells = clamp(3.0 * sqrt(24.0 / max(u.clim2.w, 0.05)), 1.0, 5.0);
    var p = -cos(2.0 * cells * (lat - dec * 0.45)) * 8.0;
    // Locked worlds: a low under the star, a high on the night side.
    p = mix(p, -dot(n, sp) * 14.0, locked);
    // Summer continents heat into lows, winter ones chill into highs.
    // (Read from a coarse level: these systems span whole continents, without sharp edges.)
    let land = 1.0 - textureSampleLevel(material_tex, lin, n, 7.0).r;
    let qs = day_insolation(n.y, sp.y) - day_insolation(n.y, 0.0);
    p -= land * qs / 0.318 * 8.0 * (1.0 - locked);
    // Travelling highs and lows, strongest along the mid-latitude storm tracks.
    let nn = spin(n, -WEATHER_WIND * t);
    let k = max(u.cloud.z / 2.2, 0.3);
    let track = smoothstep(0.35, 0.8, abs(lat)) * (1.0 - smoothstep(1.2, 1.45, abs(lat)));
    p += fbm(nn * 2.0 * k + u.seed.zyx + weather_drift(t) + vec3f(11.0), 3, 2.0, 0.5) * mix(5.0, 16.0, track);
    p -= cyclone_low(nn, t) * 38.0;
    // The permanent storm under the star of a locked world.
    p -= locked * 18.0 * (1.0 - smoothstep(0.1, 0.6, acos(clamp(dot(n, sp), -1.0, 1.0))));
    return 1013.0 + p;
}

// Relative humidity near the ground, 0..1.
fn humid_at(n: vec3f, t: f32, temp: f32, press: f32) -> f32 {
    let sea_near = textureSampleLevel(material_tex, lin, n, 6.0).r;
    let sea = textureSampleLevel(material_tex, lin, n, 2.0).r;
    let nn = spin(n, -WEATHER_WIND * t);
    let m = fbm(nn * max(u.clim.w, 0.3) + u.seed.xzy + weather_drift(t) * 0.7 + vec3f(2.0), 4, 2.0, 0.5);
    var rh = 0.32 + 0.38 * sea_near + 0.12 * sea + 0.3 * m;
    // Rising air in the lows, sinking dry air in the highs.
    rh += clamp((1013.0 - press) / 20.0, -1.0, 1.0) * 0.22;
    // Heat dries the land out towards the boiling point.
    rh *= 1.0 - (1.0 - sea) * smoothstep(u.clim2.y - 0.8, u.clim2.y, temp);
    return clamp(rh * u.clim2.z, 0.0, 1.0);
}

// Wind near the ground, m/s, as a vector tangent to the sphere at n.
fn wind_at(n: vec3f, t: f32, sp: vec3f) -> vec3f {
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(n.y) > 0.995) { up = vec3f(1.0, 0.0, 0.0); }
    // East is the way the planet turns.
    let east = normalize(cross(n, up));
    let north = cross(east, n);
    let e = 0.015;
    let p0 = pressure_at(n, t, sp);
    let pe = pressure_at(normalize(n + east * e), t, sp);
    let pn = pressure_at(normalize(n + north * e), t, sp);
    let grad = (east * (pe - p0) + north * (pn - p0)) / e;
    // Coriolis: stronger on fast spinners, none at the equator.
    let omega = clamp(24.0 / max(u.clim2.w, 0.05), 0.02, 4.0);
    let sl = n.y;
    let f = select(-1.0, 1.0, sl >= 0.0) * max(abs(sl), 0.15) * omega;
    let geo = cross(n, grad) / f * 0.09 * smoothstep(0.03, 0.25, abs(sl) * min(omega, 1.0) + 0.02);
    var w = geo - grad * 0.05;
    // Locked worlds: a superrotating jet along the equator.
    w += u.extra.x * east * 18.0 * exp(-pow2c(asin(clamp(sl, -1.0, 1.0)) / 0.35));
    return w;
}

fn cyclones(n: vec3f, t: f32) -> vec4f {
    let amount = u.cloud_color.w;
    var p = n;
    var bias = 0.0;
    if (amount <= 0.0) { return vec4f(p, 0.0); }
    let cov = clamp(u.cloud.x, 0.0, 1.0);
    // More cover feeds more and bigger storms; past 0.65 the first one becomes a giant.
    let count = i32(ceil(amount * 5.0 + cov * 3.0));
    for (var i = 0; i < count; i++) {
        let h = cyc_hash(u.seed.xyz * 0.61 + vec3f(f32(i) * 4.7, 1.3, f32(i) * 2.9));
        // Mid latitudes, both hemispheres, away from the equator (no Coriolis there).
        let lat = mix(0.25, 0.75, h.x) * select(-1.0, 1.0, h.z > 0.5);
        let lon = h.y * 6.2831853;
        let c = vec3f(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon));
        var size = mix(0.07, 0.16, fract(h.x * 7.3 + h.y * 3.1)) * (0.8 + 0.9 * cov);
        if (i == 0) { size *= 1.0 + 0.8 * smoothstep(0.65, 1.0, cov); }
        let ang = acos(clamp(dot(n, c), -1.0, 1.0));
        let x = ang / size;
        if (x > 2.5) { continue; }
        let east = normalize(cross(vec3f(0.0, 1.0, 0.0), c));
        let north = cross(c, east);
        let lx = dot(p - c, east);
        let ly = dot(p - c, north);
        // Storms feed on warm seas: over land or cold water they stay weak.
        let fuel = cyclone_fuel(c, t);
        // Counter-clockwise in the north, clockwise in the south; winds faster near the eye.
        // Fades to no turn at all before the cut-off radius, or the clouds jump along a circle.
        let turn = sign(lat) * 5.0 * exp(-x * 0.9) * min(amount * 1.5, 1.0) * (1.0 - smoothstep(1.6, 2.4, x)) * fuel;
        let ct = cos(turn);
        let st = sin(turn);
        p = normalize(c + east * (ct * lx - st * ly) + north * (st * lx + ct * ly) + c * dot(p - c, c));
        // Storms live and die: each one fills up and deepens again over a few days, at its
        // own pace (all at full strength at time 0, as in still images).
        let life = 0.55 + 0.45 * cos(t * mix(0.5, 1.2, fract(h.x * 23.0)));
        let strength = min(amount * 1.5, 1.0) * life * fuel;
        // Spiral rain bands: logarithmic arms winding into the eye wall, clear lanes between.
        let theta = atan2(ly, lx);
        let arm = sin(2.0 * theta + sign(lat) * 5.0 * log(x + 0.08));
        let arms = (smoothstep(-0.1, 0.8, arm) - 0.55) * exp(-x * 0.9) * (1.0 - smoothstep(1.4, 2.3, x));
        bias += strength * (0.45 * exp(-pow2c((x - 0.6) / 0.5)) + 0.6 * arms - 1.2 * (1.0 - smoothstep(0.05, 0.13, x)));
    }
    return vec4f(p, clamp(bias, -1.0, 1.0));
}

fn pow2c(x: f32) -> f32 { return x * x; }

// Billowy noise: |simplex| summed over octaves, about 0..0.7 with puffy rounded cells.
fn billow(p: vec3f, octaves: i32) -> f32 {
    var amp = 0.5;
    var freq = 1.0;
    var sum = 0.0;
    var norm = 0.0;
    for (var i = 0; i < octaves; i++) {
        sum += amp * abs(snoise(p * freq + octave_shift(i)));
        norm += amp;
        amp *= 0.5;
        freq *= 2.1;
    }
    return sum / norm;
}

// Distance along the ray to the ring plane and the radius there; t < 0 when there is no hit.
fn ring_hit(ro: vec3f, rd: vec3f) -> vec2f {
    if (u.ring.w < 0.5) { return vec2f(-1.0, 0.0); }
    let n = u.ring_normal.xyz;
    let denom = dot(rd, n);
    if (abs(denom) < 1e-5) { return vec2f(-1.0, 0.0); }
    let t = -dot(ro, n) / denom;
    let r = length(ro + rd * t);
    if (t <= 0.0 || r < u.ring.x || r > u.ring.y) { return vec2f(-1.0, 0.0); }
    return vec2f(t, r);
}

// Ring opacity at a radius: many thin ringlets, a few gaps, soft edges.
fn ring_density(r: f32) -> f32 {
    let x = (r - u.ring.x) / (u.ring.y - u.ring.x);
    let fine = snoise(vec3f(x * 90.0, u.seed.x, 0.5)) * 0.5 + 0.5;
    let broad = snoise(vec3f(x * 9.0, u.seed.y, 2.5)) * 0.5 + 0.5;
    var d = mix(0.35, 1.0, broad) * mix(0.6, 1.0, fine);
    d *= 1.0 - 0.9 * (1.0 - smoothstep(0.0, 0.025, abs(x - 0.64)));
    d *= smoothstep(0.0, 0.06, x) * smoothstep(1.0, 0.9, x);
    return clamp(d, 0.0, 1.0) * u.ring.z;
}

// ---------------------------------------------------------------- the sun on the sea, from far up

// What the sun leaves on a sea seen from high up: not a disc, a broad sheen, brighter where the
// water lies calm and drawn out along the wind. `d`: planet-fixed direction; `fp`: size of a pixel
// there, radians.
fn sea_glint(n: vec3f, v: vec3f, l: vec3f, d: vec3f, fp: f32) -> f32 {
    let h = normalize(v + l);
    let ndh = max(dot(n, h), 0.0);
    if (ndh < 0.80) { return 0.0; }
    let fade = vec3f(smoothstep(2.0, 6.0, 0.10 / fp), smoothstep(2.0, 6.0, 0.022 / fp), smoothstep(2.0, 6.0, 0.005 / fp));
    let q = vec3f(d.x, d.y * 2.6, d.z);
    let bend = snoise(d * 7.0) * 0.5;
    let wind = 0.55 * snoise(q * 9.0 + bend) * fade.x + 0.35 * snoise(q * 41.0 + bend * 3.0) * fade.y + 0.25 * snoise(q * 190.0 + bend * 9.0) * fade.z;
    // Slope of the waves: 0.13 where it is calm, 0.27 in the wind.
    let s = mix(0.13, 0.27, smoothstep(-0.55, 0.55, wind));
    let c2 = ndh * ndh;
    let spread = exp(-(1.0 - c2) / (c2 * s * s)) / (PI * s * s * c2 * c2);
    let ndv = max(dot(n, v), 0.12);
    let f = 0.02 + 0.98 * pow(1.0 - max(dot(v, h), 0.0), 5.0);
    return spread * f / (4.0 * ndv) * max(dot(n, l), 0.0) * 1.3;
}
