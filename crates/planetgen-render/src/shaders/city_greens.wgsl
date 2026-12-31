// The plants of the towns to come, set out near the eye: the buildings say where each one grows (town/greens.rs), this
// writes them down as the plants of the other worlds are, for the same shaders to draw.

struct Args { index_count: u32, count: atomic<u32>, first: u32, base: i32, start: u32 }
struct Plant { at: vec4f, look: vec4f, tone: vec4f }
// Where: a share of the building; metres high. Which form, turned how, its dice, what green (0 to 1: leaves; 2: lawn).
struct Plot { at: vec4f, what: vec4f }
// Of a kind of building: its near list, its first plant there, its plots, its natural width.
struct Of { list: u32, first: u32, plots: u32, many: u32, wide: f32, spare_a: f32, spare_b: f32, spare_c: f32 }

struct Eye { at: vec4f }
@group(0) @binding(0) var<uniform> eye: Eye;
@group(0) @binding(1) var<storage, read> stands: array<Plant>;
@group(0) @binding(2) var<storage, read> counts: array<vec4u>;
@group(0) @binding(3) var<storage, read> plots: array<Plot>;
@group(0) @binding(4) var<storage, read> kinds: array<Of>;
// First, room, number of the kind of plant; how far it is seen, metres.
@group(0) @binding(5) var<storage, read> lists: array<vec4u>;
@group(0) @binding(6) var<storage, read_write> found: array<atomic<u32>>;
@group(0) @binding(7) var<storage, read_write> plants: array<Plant>;
@group(0) @binding(8) var<storage, read_write> args: array<Args>;

const NEAR: u32 = 96u;

// (As in ground_city_tones.wgsl: `leaves` takes its greens there by the same dice.)
fn grain3(p: vec3f) -> vec3f {
    var q = fract(p * vec3f(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yxz + 33.33);
    return fract((q.xxy + q.yxx) * q.zyx);
}

fn lawn_green(p: vec2f) -> vec3f { return mix(vec3f(0.046, 0.078, 0.022), vec3f(0.092, 0.118, 0.036), 0.5 + 0.28 * sin(p.x * 0.17 + 1.9 * sin(p.y * 0.11)) + 0.22 * sin(p.y * 0.23 + 1.6 * sin(p.x * 0.07))); }

fn count_of(list: u32) -> u32 { let k = list * 5u + 1u; return counts[k / 4u][k % 4u]; }

// The buildings one is near enough to: kind by kind, 64 at a time.
@compute @workgroup_size(64)
fn gather(@builtin(workgroup_id) g: vec3u, @builtin(local_invocation_index) k: u32) {
    let of_ = kinds[g.x];
    let n = count_of(of_.list);
    for (var j = k; j < n; j += 64u) {
        let b = stands[of_.first + j];
        let wide = b.at.w * min(b.look.z, 1.0);
        if (distance(b.at.xz, eye.at.xz) > 140.0 + 0.75 * wide) { continue; }
        let slot = atomicAdd(&found[0], 1u);
        if (slot < NEAR) {
            atomicStore(&found[2u + 2u * slot], of_.first + j);
            atomicStore(&found[3u + 2u * slot], g.x);
        }
    }
}

@compute @workgroup_size(64)
fn spread(@builtin(workgroup_id) g: vec3u, @builtin(local_invocation_index) k: u32) {
    if (g.x >= min(atomicLoad(&found[0]), NEAR)) { return; }
    let b = stands[atomicLoad(&found[2u + 2u * g.x])];
    let of_ = kinds[atomicLoad(&found[3u + 2u * g.x])];
    let size = b.at.w * vec3f(min(b.look.z, 1.0), min(1.0 / max(b.look.z, 1e-3), 1.0), min(b.look.z, 1.0));
    let c = cos(b.look.x);
    let s = sin(b.look.x);
    for (var j = k; j < of_.many; j += 64u) {
        let p = plots[of_.plots + j];
        let v = p.at.xyz * size;
        let at = b.at.xyz + vec3f(c * v.x - s * v.z, v.y, s * v.x + c * v.z);
        let form = u32(p.what.x);
        let far = distance(at, eye.at.xyz);
        let seen = f32(lists[form * 3u].w);
        if (far > seen) { continue; }
        // (Grown to their full size before the shapes they stand for draw in: `built` in ground_trees.wgsl.)
        let high = p.at.w * size.x / of_.wide * smoothstep(seen, seen * 0.83, far);
        let lod = select(select(2u, 1u, far < 11.0 * p.at.w), 0u, far < 4.0 * p.at.w || p.at.w < 0.8);
        let l = lists[form * 3u + lod];
        let n = atomicAdd(&args[form * 3u + lod].count, 1u);
        if (n >= l.y) { atomicSub(&args[form * 3u + lod].count, 1u); continue; }
        let h = grain3(vec3f(floor(v.xz / 9.0), b.look.y * 77.0));
        var tone = mix(vec3f(0.040, 0.070, 0.022), vec3f(0.105, 0.125, 0.040), h.x);
        if (h.y > 0.86) { tone = vec3f(0.150, 0.085, 0.028); }
        if (h.y > 0.96) { tone = vec3f(0.230, 0.110, 0.120); }
        if (p.what.w > 1.5) { tone = vec3f(0.066, 0.092, 0.030); }
        if (l.z >= 8u) { tone = lawn_green(v.xz); }
        plants[l.x + n] = Plant(vec4f(at, high), vec4f(fract((p.what.y + b.look.x) / 6.2831853) * 6.283 + f32(l.z) * 10.0, p.what.z, 0.0, min(b.look.w, 1.0)), vec4f(tone, 0.3));
    }
}
