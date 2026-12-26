// The waves of the sea, from their spectrum (waves.rs): thousands of them at once, each at its own
// speed, summed by a Fourier transform into three tiles that repeat.

const N: u32 = 256u;
const TAU: f32 = 6.28318530718;

struct Sea {
    clock: vec4f,                // now, a little earlier (seconds); gravity; how rare the white caps are
    tiles: array<vec4f, 3>,      // side, metres; 1 / usual crowding of the crests
}

@group(0) @binding(0) var<uniform> S: Sea;
// By tile, line, column: the amplitude of the wave k, and the conjugate of that of -k.
@group(0) @binding(1) var<storage, read> spectrum: array<vec4f>;
@group(0) @binding(2) var<storage, read_write> field: array<vec4f>;
// Slope along the tile's axes, its square, white caps.
@group(0) @binding(3) var waves: texture_storage_2d_array<rgba16float, write>;

var<workgroup> even: array<vec4f, N>;
var<workgroup> odd: array<vec4f, N>;

fn mul(a: vec2f, b: vec2f) -> vec2f { return vec2f(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }

// The sum along a line of N, for two complex numbers at once. The result is back in `even`.
fn transform(c: u32) {
    for (var s = 0u; s < 8u; s++) {
        workgroupBarrier();
        let m = 1u << s;
        let a = (c >> (s + 1u)) * m + (c & (m - 1u));
        let b = a + N / 2u;
        let turn = 0.5 * TAU * f32(c & (2u * m - 1u)) / f32(m);
        let w = vec2f(cos(turn), sin(turn));
        if ((s & 1u) == 0u) {
            odd[c] = even[a] + vec4f(mul(w, even[b].xy), mul(w, even[b].zw));
        } else {
            even[c] = odd[a] + vec4f(mul(w, odd[b].xy), mul(w, odd[b].zw));
        }
    }
    workgroupBarrier();
}

@compute @workgroup_size(256)
fn rows(@builtin(local_invocation_index) x: u32, @builtin(workgroup_id) at: vec3u) {
    let i = (at.y * N + at.x) * N + x;
    let n = vec2f(vec2i(vec2u(x, at.x)) - select(vec2i(0), vec2i(i32(N)), vec2u(x, at.x) >= vec2u(N / 2u)));
    let k = n * TAU / S.tiles[at.y].x;
    let len = length(k);
    // (All of them come back after 512 s: the clock never grows large.)
    let w = round(sqrt(S.clock.z * len) * 512.0 / TAU) * TAU / 512.0;
    let a = spectrum[i];
    let now = vec2f(cos(w * S.clock.x), sin(w * S.clock.x));
    let old = vec2f(cos(w * S.clock.y), sin(w * S.clock.y));
    let h = mul(a.xy, vec2f(now.x, -now.y)) + mul(a.zw, now);
    let g = mul(a.xy, vec2f(old.x, -old.y)) + mul(a.zw, old);
    // Real fields two by two: the slopes; how crowded the water is, now and earlier.
    even[x] = vec4f(mul(vec2f(-k.y, k.x), h), len * (h + vec2f(-g.y, g.x)));
    transform(x);
    field[i] = even[x];
}

@compute @workgroup_size(256)
fn columns(@builtin(local_invocation_index) y: u32, @builtin(workgroup_id) at: vec3u) {
    let i = (at.y * N + y) * N + at.x;
    even[y] = field[i];
    transform(y);
    let v = even[y];
    // A crest too sharp breaks, and leaves its foam behind.
    let crowd = v.zw * S.tiles[at.y].y;
    let rare = S.clock.w;
    let cap = max(smoothstep(rare, rare + 1.0, crowd.x), 0.6 * smoothstep(rare, rare + 1.0, crowd.y));
    textureStore(waves, vec2u(at.x, y), at.y, vec4f(v.xy, dot(v.xy, v.xy), cap));
}
