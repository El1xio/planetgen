// What the mountains gain near the ground, worked out once for each patch of the ground view.
// Appended to ground_noise.wgsl.
//
// The look from orbit stands the relief three to four times taller than it is (Terrain::
// displacement). Coming down, heights get their real size back, over ranges hundreds of
// kilometres wide: without anything between the folds of the generator, tens of kilometres
// apart, and the metres of fine_relief, a range six kilometres high looks like a plain. Here
// the high ground is raised, and rugged ground gets the ridges, spurs and gullies of its size.
//
// It is kept beside the generated height, never mixed with it, and fades out on the way up: the
// maps and the look from orbit know nothing of it. Plains, shores, lakes and rivers stay put.

struct Raise {
    c: vec4f,      // centre of the patch (planet-fixed direction); planet radius, metres
    t1: vec4f,     // its axes; half-size (tangent)
    t2: vec4f,     // metres per unit of height
    base: vec4f,   // the centre on the noise lattice, metres; raw height of the sea
    more: vec4f,   // altitude 0 above that level (units of height), layer, how much of the ridges, 1 on a world of cities
}

@group(0) @binding(0) var<uniform> K: Raise;
@group(0) @binding(1) var raw_tex: texture_2d_array<f32>;
@group(0) @binding(2) var ground_tex: texture_2d_array<f32>;   // the patch's material: water in red
@group(0) @binding(21) var surface_in: texture_2d_array<f32>;  // the patch's altitude in w, as seen from orbit
@group(0) @binding(3) var whole_tex: texture_cube<f32>;        // the planet: altitude in w
@group(0) @binding(4) var smp: sampler;
@group(0) @binding(5) var out_tex: texture_storage_2d_array<rg32float, write>;
@group(0) @binding(6) var whole_ground: texture_cube<f32>;     // the planet's material: water in red

// The lattice repeats every so many metres (LATTICE in ground.rs).
const FAR_PERIOD: f32 = 524288.0;

fn waves(p: vec3f, lam: f32) -> vec4f {
    let n = noised(p / lam, i32(FAR_PERIOD / lam));
    return vec4f(n.x, n.yzw / lam);
}

// ---------------------------------------------------------------- what the water cuts

// Water cuts the mountains size after size: great valleys, then ravines down their sides, then
// gullies down those of the ravines. Each size is worked out on a grid of its own, as fine as it
// asks and a little wider than the next one, and runs down the ground as the wider sizes left it,
// seen a little blurred: the way down turns gently round a spur, and the valleys fan out there.
// Where it leaps from one side of a crest to the other they die out, or the ground would tear.
struct Step {
    half: f32,     // half-size of this grid, tangent
    lam: f32,      // the size being cut, metres
    prev: f32,     // half-size of the grid before
    texel: f32,    // metres per texel of the patch itself
}
@group(0) @binding(7) var<uniform> S: Step;
// What the mountains add and the lie of the land under them, metres; how much is left to cut.
@group(0) @binding(8) var grid_tex: texture_2d<f32>;
@group(0) @binding(9) var grid_out: texture_storage_2d<rgba32float, write>;
@group(0) @binding(11) var lie_tex: texture_2d<f32>;   // mean altitude of the country around, of its closest part, how much it varies, lakes
@group(0) @binding(10) var way_tex: texture_2d<f32>;   // the way up, over the grid before, blurred

// Radians a cell: valleys are 1.05 cells apart.
const TURN: f32 = 6.0;

struct Spot { d: vec3f, p: vec3f }

// The point at `t` of the patch: its direction, and where it lies on the lattice (from the centre
// of the patch, without losing the metres in the radius).
fn spot_at(t: vec2f) -> Spot {
    let v = K.t1.xyz * t.x + K.t2.xyz * t.y;
    let s = dot(v, v);
    let L = sqrt(1.0 + s);
    return Spot(normalize(K.c.xyz + v), K.base.xyz + (v - K.c.xyz * (s / (1.0 + L))) * (K.c.w / L));
}

fn texel_of(t: vec2f, half: f32) -> vec2f { return (t / half * 0.5 + 0.5) * f32(textureDimensions(grid_tex).x) - 0.5; }

fn way_at(t: vec2f, half: f32) -> vec2f {
    let q = texel_of(t, half);
    let i = vec2<i32>(floor(q));
    let f = q - floor(q);
    let hi = vec2<i32>(textureDimensions(grid_tex)) - 1;
    let a = textureLoad(way_tex, clamp(i, vec2<i32>(0), hi), 0).xy;
    let b = textureLoad(way_tex, clamp(i + vec2<i32>(1, 0), vec2<i32>(0), hi), 0).xy;
    let c = textureLoad(way_tex, clamp(i + vec2<i32>(0, 1), vec2<i32>(0), hi), 0).xy;
    let d = textureLoad(way_tex, clamp(i + vec2<i32>(1, 1), vec2<i32>(0), hi), 0).xy;
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

fn spline(f: f32) -> vec4f {
    let g = 1.0 - f;
    return vec4f(g * g * g, 4.0 - 6.0 * f * f + 3.0 * f * f * f, 4.0 - 6.0 * g * g + 3.0 * g * g * g, f * f * f) / 6.0;
}

fn grid_smooth(t: vec2f, half: f32) -> vec4f {
    let q = texel_of(t, half);
    let i = vec2<i32>(floor(q)) - 1;
    let wx = spline(fract(q.x));
    let wy = spline(fract(q.y));
    let hi = vec2<i32>(textureDimensions(grid_tex)) - 1;
    var out = vec4f(0.0);
    for (var y = 0; y < 4; y++) {
        for (var x = 0; x < 4; x++) { out += wx[x] * wy[y] * textureLoad(grid_tex, clamp(i + vec2<i32>(x, y), vec2<i32>(0), hi), 0); }
    }
    return out;
}

// The same, over the lie of the land.
fn lie_smooth(t: vec2f, half: f32) -> vec4f {
    let q = (t / half * 0.5 + 0.5) * f32(textureDimensions(lie_tex).x) - 0.5;
    let i = vec2<i32>(floor(q)) - 1;
    let wx = spline(fract(q.x));
    let wy = spline(fract(q.y));
    let hi = vec2<i32>(textureDimensions(lie_tex)) - 1;
    var out = vec4f(0.0);
    for (var y = 0; y < 4; y++) {
        for (var x = 0; x < 4; x++) { out += wx[x] * wy[y] * textureLoad(lie_tex, clamp(i + vec2<i32>(x, y), vec2<i32>(0), hi), 0); }
    }
    return out;
}

// The ridges the water starts from. (Bent, or they would run in arcs.)
fn ridges(p: vec3f) -> f32 {
    let bent = p + 1800.0 * vec3f(waves(p + vec3f(1201.0), 8192.0).x, waves(p + vec3f(3407.0), 8192.0).x, waves(p + vec3f(7703.0), 8192.0).x);
    let great = waves(bent, 16384.0).x;
    let small = waves(bent + vec3f(5471.0), 8192.0).x;
    let r = max(1.0 - 1.35 * sqrt(great * great + 0.0006), 0.0);
    let r2 = 1.0 - 1.5 * sqrt(small * small + 0.0008);
    return 3900.0 * (0.85 + 0.9 * waves(p + vec3f(9311.0), 32768.0).x) * r * (0.55 + 0.6 * r2);
}

// The broad lie of the land, on a grid of a texel or two of the whole planet: read any closer, it
// would come in steps (the sampler knows but 256 places between two texels).
@compute @workgroup_size(8, 8, 1)
fn lie(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(grid_out);
    if (any(id.xy >= size)) { return; }
    let at = spot_at(((vec2f(id.xy) + 0.5) / vec2f(size) * 2.0 - 1.0) * S.half);
    textureStore(grid_out, id.xy, around_at(at.d));
}

// The ground before any water.
@compute @workgroup_size(8, 8, 1)
fn stand(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(grid_out);
    if (any(id.xy >= size)) { return; }
    let t = ((vec2f(id.xy) + 0.5) / vec2f(size) * 2.0 - 1.0) * S.half;
    textureStore(grid_out, id.xy, vec4f(ridges(spot_at(t).p), lie_smooth(t, S.prev).y, 1.0, 0.0));
}

// The way up for valleys of S.lam: the slope of the ground over a sixth of their size. Along x
// first (blurred height, its slope along x), then along y.
fn texel_wide() -> f32 { return 2.0 * S.half * K.c.w / f32(textureDimensions(grid_tex).x); }

@compute @workgroup_size(8, 8, 1)
fn soften_x(@builtin(global_invocation_id) id: vec3u) {
    let hi = vec2<i32>(textureDimensions(grid_out)) - 1;
    let c = vec2<i32>(id.xy);
    if (any(c > hi)) { return; }
    let wide = 0.156 * S.lam / texel_wide();
    let reach = min(i32(ceil(2.5 * wide)), 12);
    let mid = dot(textureLoad(grid_tex, c, 0).xy, vec2f(1.0));
    var sum = vec3f(0.0);
    for (var k = -reach; k <= reach; k++) {
        let x = f32(k) / wide;
        let w = exp(-0.5 * x * x);
        let h = dot(textureLoad(grid_tex, clamp(c + vec2<i32>(k, 0), vec2<i32>(0), hi), 0).xy, vec2f(1.0)) - mid;
        sum += vec3f(w * h, w * x * h, w);
    }
    textureStore(grid_out, c, vec4f(mid + sum.x / sum.z, sum.y / sum.z / (wide * texel_wide()), 0.0, 0.0));
}

@compute @workgroup_size(8, 8, 1)
fn soften_y(@builtin(global_invocation_id) id: vec3u) {
    let hi = vec2<i32>(textureDimensions(grid_out)) - 1;
    let c = vec2<i32>(id.xy);
    if (any(c > hi)) { return; }
    let wide = 0.156 * S.lam / texel_wide();
    let reach = min(i32(ceil(2.5 * wide)), 12);
    let mid = textureLoad(grid_tex, c, 0).x;
    var sum = vec3f(0.0);
    for (var k = -reach; k <= reach; k++) {
        let y = f32(k) / wide;
        let w = exp(-0.5 * y * y);
        let h = textureLoad(grid_tex, clamp(c + vec2<i32>(0, k), vec2<i32>(0), hi), 0).xy;
        sum += vec3f(w * h.y, w * y * (h.x - mid), w);
    }
    textureStore(grid_out, c, vec4f(sum.x / sum.z, sum.y / sum.z / (wide * texel_wide()), 0.0, 0.0));
}

// One size of valleys: from their beds to the spurs between them, in a straight line but for the
// last metres. Each cell lays its own waves, down its own slope; what is kept of them together is
// where one stands between a spur and a stream: so streams meet, part and die out.
@compute @workgroup_size(8, 8, 1)
fn cut(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(grid_out);
    if (any(id.xy >= size)) { return; }
    let t = ((vec2f(id.xy) + 0.5) / vec2f(size) * 2.0 - 1.0) * S.half;
    let at = spot_at(t);
    let was = grid_smooth(t, S.prev);
    let lam = S.lam;
    let q = at.p / lam;
    let n = i32(FAR_PERIOD / lam);
    let c = vec3<i32>(floor(q));
    var x = 0.0;
    var y = 0.0;
    var all_ = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = c + vec3<i32>(k % 3, (k / 3) % 3, k / 9) - 1;
        let v = q - (vec3f(o) + 0.5 + 0.4 * hash_u(o + vec3<i32>(17, 5, 31), n));
        // (Nothing left of a cell where it is no longer looked at: else, a step in the ground.)
        let near = 1.0 - dot(v, v) / 1.44;
        if (near <= 0.0) { continue; }
        // Its slope is asked between here and its centre.
        let to = t - vec2f(dot(v, K.t1.xyz), dot(v, K.t2.xyz)) * (0.2 * lam / K.c.w);
        let on = way_at(to, S.prev);
        let steep = length(on);
        let w = near * near * near;
        let way = (K.t1.xyz * on.x + K.t2.xyz * on.y) / max(steep, 1e-5);
        let a = dot(v, cross(at.d, way)) * TURN;
        x += w * steep / (steep + 0.05) * cos(a);
        y += w * steep / (steep + 0.05) * sin(a);
        all_ += w;
    }
    let l = max(sqrt(x * x + y * y), 1e-6);
    let sure = smoothstep(0.15, 0.60, l / max(all_, 1e-4));
    let f = asin(0.985 * x / l) / 1.3974;
    // Their sides lean by so much.
    let steep = length(way_at(t, S.prev));
    let lean = 1.0 * steep / (steep + 0.28) * smoothstep(0.02, 0.16, steep);
    // (Where the water has worked for good, these are but the last of its marks.)
    let last = mix(1.0, select(0.55, 1.3, lam > 300.0), was.w);
    let deep = last * smoothstep(3.0, 7.0, lam / S.texel) * sure * was.z * lean * lam * 0.2618;
    textureStore(grid_out, id.xy, vec4f(was.x + deep * f, was.y, was.z * (1.0 - 0.7 * f * f * sure), was.w));
}

// Beds of rock: the hard ones hold in walls, over the gentler ground of the soft ones. What they
// add at altitude z (in beds), -1..0.
fn beds_of_rock(z: f32) -> f32 {
    let b = floor(z);
    let r = fract(sin(b * 12.9898 + 4.1) * 43758.547);
    return -sin(3.14159265 * pow(z - b, 1.8)) * smoothstep(0.25, 0.9, r);
}

// The ledges show where a patch is fine enough to hold them.
fn show_tiers(texel: f32) -> f32 { return smoothstep(26.0, 13.0, texel); }

// The country around: mean altitude (and that of the closest part), how much it varies (metres),
// the share of it under lakes. All from the whole planet: the same for every patch.

// Water that is no sea, `h` being the altitude there.
fn lake_at(d: vec3f, lod: f32, h: f32) -> f32 {
    return textureSampleLevel(whole_ground, smp, d, lod).r * smoothstep(20.0, 80.0, h * K.t2.w);
}

fn around_at(d: vec3f) -> vec4f {
    let R = K.c.w;
    let texel = R * 1.5708 / f32(textureDimensions(whole_tex).x);
    let lod = max(log2(9000.0 / texel), 0.0);
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let e1 = normalize(cross(up, d));
    let e2 = cross(d, e1);
    var m = textureSampleLevel(whole_tex, smp, d, lod).w;
    var m2 = m * m;
    var close = m;
    var lakes = lake_at(d, lod, m);
    for (var k = 0; k < 16; k++) {
        let a = f32(k) * 0.7853982 + select(0.0, 0.3927, k > 7);
        let r = select(16000.0, 38000.0, k > 7);
        let e = e1 * cos(a) + e2 * sin(a);
        let to = normalize(d + e * (r / R));
        let h = textureSampleLevel(whole_tex, smp, to, lod).w;
        lakes += lake_at(to, lod, h);
        m += h;
        m2 += h * h;
        if (k < 8) { close += h; }
    }
    m /= 17.0;
    return vec4f(m * K.t2.w, close / 9.0 * K.t2.w, sqrt(max(m2 / 17.0 - m * m, 0.0)) * K.t2.w, lakes / 17.0);
}

fn water_near(uv: vec2f, texel: f32) -> f32 {
    let near = textureSampleLevel(ground_tex, smp, uv, 0, max(log2(250.0 / texel), 0.0)).r;
    let far = textureSampleLevel(ground_tex, smp, uv, 0, max(log2(1000.0 / texel), 0.0)).r;
    let wide = textureSampleLevel(ground_tex, smp, uv, 0, max(log2(3000.0 / texel), 0.0)).r;
    return max(near, 1.5 * max(far, wide));
}

@compute @workgroup_size(8, 8, 1)
fn raise(@builtin(global_invocation_id) id: vec3u) {
    let size = textureDimensions(raw_tex).x;
    if (id.x >= size || id.y >= size) { return; }
    var raw = textureLoad(raw_tex, id.xy, 0, 0).r;
    let layer = i32(K.more.y);
    // A sea the city is built over (generate.wgsl) is land here too, not its bottom.
    let built = textureLoad(surface_in, id.xy, 0, 0).w;
    if (K.more.w > 0.5 && K.more.x == 0.0 && raw < K.base.w && built > 0.0) { raw = K.base.w + built; }
    let R = K.c.w;
    let uv = (vec2f(id.xy) + 0.5) / f32(size);
    let t = (uv * 2.0 - 1.0) * K.t1.w;
    // Altitude, metres.
    let alt = (raw - K.base.w - K.more.x) * K.t2.w;
    if (alt <= 0.0 || K.more.z <= 0.0) { textureStore(out_tex, id.xy, layer, vec4f(raw, 0.0, 0.0, 0.0)); return; }

    let here = spot_at(t);
    let d = here.d;
    let p = here.p;
    let texel = 2.0 * K.t1.w * R / f32(size);

    if (S.lam > 0.0) {
        // The waters were worked out here (ground_streams.wgsl): all it gains is known.
        let g = grid_smooth(t, S.half);
        var more = g.x;
        var bed = vec4f(0.0);
        if (arrayLength(&beds) > 1u) { bed = beds[id.y * size + id.x]; }
        let off = bed.x - 0.5 * bed.y;
        var tier = g.w * show_tiers(texel) * smoothstep(-0.05, 0.30, waves(p + vec3f(8111.0), 2048.0).x) * select(1.0, smoothstep(20.0, 90.0, off), bed.y > 0.0);
        if (tier > 0.0) {
            let e = 60.0 / R;
            let a = grid_smooth(t + vec2f(e, 0.0), S.half) - grid_smooth(t - vec2f(e, 0.0), S.half);
            let b = grid_smooth(t + vec2f(0.0, e), S.half) - grid_smooth(t - vec2f(0.0, e), S.half);
            tier *= smoothstep(0.45, 0.85, length(vec2f(a.x + a.y, b.x + b.y)) / 120.0);
        }
        if (tier > 0.0) {
            let z = (alt + more + 260.0 * waves(p + vec3f(607.0), 4096.0).x + 24.0 * waves(p + vec3f(211.0), 256.0).x) / 110.0;
            more += tier * 20.0 * beds_of_rock(z);
        }
        if (bed.y > 0.0 && texel < 60.0) {
            // The stream lies level from bank to bank, at the bottom of what it cut.
            let bank = bed.z + smoothstep(0.0, 4.0, off) * 1.2 + max(off, 0.0) * (0.10 + 0.012 * max(off, 0.0));
            let h = min(alt + more, bank);
            more = mix(h, bank, smoothstep(12.0, 1.0, off)) - alt;
        }
        more = max(more, 5.0 - alt);
        textureStore(out_tex, id.xy, layer, vec4f(raw, more / K.t2.w, 0.0, 0.0));
        return;
    }

    let near = lie_smooth(t, S.prev);
    let mean = near.x;
    let close = near.y;
    let spread = near.z;
    // High ground stands higher (the same in `unraised`, ground.wgsl). By the lie of the land, not
    // each point of it: a cliff grows no taller, a river keeps its bed.
    var gain = 2600.0 * smoothstep(500.0, 4500.0, min(close, alt + 400.0)) * smoothstep(40.0, 900.0, alt);
    // Mountains: what goes up and down, and what stands high.
    var rugged = clamp(smoothstep(50.0, 300.0, spread) * smoothstep(250.0, 1000.0, mean + spread) + 0.6 * smoothstep(1300.0, 2800.0, close), 0.0, 1.0);
    // Lands full of lakes lie flat, but for true mountains. (The finest patches alone know the small
    // lakes: ground raised between them there would not be the ground of the wider patches.)
    rugged *= 1.0 - smoothstep(0.02, 0.10, near.w) * smoothstep(1200.0, 600.0, spread);
    let dry = 1.0 - smoothstep(0.02, 0.22, water_near(uv, texel));
    // Less on the floor of the great valleys than on what stands over them. (Nothing here goes by
    // the height of the point itself, or each ledge would turn into a wall.)
    let over = mix(0.3, 1.0, smoothstep(-0.9, 0.4, (close - mean) / max(spread, 30.0)));
    let k = K.more.z * rugged * dry * over * smoothstep(60.0, 600.0, alt);
    if (k > 0.001) {
        var h = grid_smooth(t, S.half).x;
        var tier = show_tiers(texel) * smoothstep(-0.05, 0.30, waves(p + vec3f(8111.0), 2048.0).x);
        if (tier > 0.0) {
            // (On the steep sides of the valleys alone.)
            let e = 60.0 / R;
            let a = grid_smooth(t + vec2f(e, 0.0), S.half) - grid_smooth(t - vec2f(e, 0.0), S.half);
            let b = grid_smooth(t + vec2f(0.0, e), S.half) - grid_smooth(t - vec2f(0.0, e), S.half);
            tier *= smoothstep(0.45, 0.85, length(vec2f(a.x + a.y, b.x + b.y)) / 120.0);
        }
        if (tier > 0.0) {
            let z = (alt + gain + k * h + 260.0 * waves(p + vec3f(607.0), 4096.0).x + 24.0 * waves(p + vec3f(211.0), 256.0).x) / 110.0;
            h += tier * 20.0 * beds_of_rock(z);
        }
        gain += k * h;
    }
    // Never down to the sea.
    gain = max(gain, -0.5 * alt);
    textureStore(out_tex, id.xy, layer, vec4f(raw, gain / K.t2.w, 0.0, 0.0));
}
