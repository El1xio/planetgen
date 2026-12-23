// Where the air now over each cell was when the weather keyframes were baked: the clouds are
// read there (common.wgsl, weather()), so they travel along the simulated winds, curl into the
// lows and stretch along the jets, instead of turning with the planet as one block.
//
// Two phases, each reset (to "here") at every other keyframe and carried by the wind since:
// phase k % 2 holds the trajectories back to keyframe k. The clouds shown between keyframes
// k and k+1 blend keyframe k - 1 read through its phase (aged one to two keyframes) with
// keyframe k read through the other (aged zero to one), each fading in from its reset, so
// neither the reset nor the change of keyframe shows.
//
// Stored as the displacement from the cell to that place (xyz, radians), carried along
// semi-Lagrangian: the new displacement here is the old one at the point the wind comes from.

struct Step {
    t: f32,
    dt: f32,
    // Phase reset at this step (0: none, 1: phase 0, 2: phase 1, 3: both), and how long after its
    // keyframe the step ends (hours).
    reset: f32,
    since: f32,
    // (The sea's pace: sim.wgsl.)
    ocean: f32,
    reach: f32,
    pad1: f32,
    pad2: f32,
}

// Layers 0..5: phase 0, 6..11: phase 1.
@group(1) @binding(0) var lag_in: texture_2d_array<f32>;
@group(1) @binding(1) var wind_low: texture_2d_array<f32>;
@group(1) @binding(2) var wind_high: texture_2d_array<f32>;
@group(1) @binding(3) var lag_out: texture_storage_2d_array<rgba32float, write>;
@group(1) @binding(4) var lag_view: texture_storage_2d_array<rgba16float, write>;
@group(2) @binding(0) var<uniform> stp: Step;

// Trajectories longer than this are not followed further (radians): beyond two keyframes'
// travel something has gone wrong.
const LAG_MAX: f32 = 0.6;

fn carried(base: i32, n: vec3f, src: vec3f, reset: bool, since: f32, w: vec3f) -> vec3f {
    if (reset) {
        return normalize(n - w * since) - n;
    }
    let to = normalize(src + load_in(lag_in, base, src).xyz);
    var d = to - n;
    let l = length(d);
    if (l > LAG_MAX) { d *= LAG_MAX / l; }
    return d;
}

@compute @workgroup_size(8, 8, 1)
fn lag_main(@builtin(global_invocation_id) id: vec3u) {
    let n_cells = textureDimensions(lag_in).x;
    if (id.x >= n_cells || id.y >= n_cells) { return; }
    let n = cell_dir(id, n_cells);
    // Clouds ride the wind of mid-levels, as the simulation's own cloud water does.
    let w = (textureLoad(wind_low, vec2i(id.xy), i32(id.z), 0).xyz + textureLoad(wind_high, vec2i(id.xy), i32(id.z), 0).xyz) * 0.5;
    let src = normalize(n - w * stp.dt);
    let d0 = carried(0, n, src, abs(stp.reset - 1.0) < 0.5 || stp.reset > 2.5, stp.since, w);
    let d1 = carried(6, n, src, stp.reset > 1.5, stp.since, w);
    let c = vec2i(id.xy);
    let f = i32(id.z);
    textureStore(lag_out, c, f, vec4f(d0, 0.0));
    textureStore(lag_out, c, f + 6, vec4f(d1, 0.0));
    textureStore(lag_view, c, f, vec4f(d0, 0.0));
    textureStore(lag_view, c, f + 6, vec4f(d1, 0.0));
}
