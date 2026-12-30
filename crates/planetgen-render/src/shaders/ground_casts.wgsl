// Which plants a map of the shadows can show: only those are drawn in it. The others would go
// through all their triangles for nothing, hundreds of thousands of them from high up.

struct Args { index_count: u32, count: atomic<u32>, first: u32, base: i32, start: u32 }
struct Plant { at: vec4f, look: vec4f, tone: vec4f }
struct Cast {
    // Across the map and up it (the lines of its matrix), -1 to 1.
    x: vec4f,
    y: vec4f,
    // First plant of the list; its number; how far a plant reaches from its foot, in heights.
    first: u32,
    list: u32,
    reach: f32,
    // Whether the map shows this list at all.
    spare: u32,
}

@group(0) @binding(0) var<storage, read> plants: array<Plant>;
@group(0) @binding(1) var<storage, read> sown: array<vec4u>;
// The plants kept, list by list, by their number in it, and the draws made of them.
@group(0) @binding(2) var<storage, read_write> kept: array<u32>;
@group(0) @binding(3) var<storage, read_write> draws: array<Args, 554>;
@group(2) @binding(0) var<storage, read_write> groups: array<u32, 1662>;
@group(1) @binding(0) var<uniform> c: Cast;

// (Five words to a draw, read four by four.)
fn count_of(list: u32) -> u32 { let k = list * 5u + 1u; return sown[k / 4u][k % 4u]; }

// Groups of `choose` for two hundred lists, from the one it is given.
@compute @workgroup_size(200)
fn measure(@builtin(global_invocation_id) id: vec3u) {
    let list = c.list + id.x;
    if (list >= 554u) { return; }
    groups[list * 3u] = (count_of(list) + 63u) / 64u;
    groups[list * 3u + 1u] = 1u;
    groups[list * 3u + 2u] = 1u;
}

@compute @workgroup_size(64)
fn choose(@builtin(global_invocation_id) id: vec3u) {
    if (id.x >= count_of(c.list)) { return; }
    let at = plants[c.first + id.x].at;
    let p = vec2f(dot(c.x, vec4f(at.xyz, 1.0)), dot(c.y, vec4f(at.xyz, 1.0)));
    if (any(abs(p) > vec2f(1.001 + at.w * c.reach * length(c.x.xyz)))) { return; }
    kept[c.first + atomicAdd(&draws[c.list].count, 1u)] = id.x + c.first;
}
