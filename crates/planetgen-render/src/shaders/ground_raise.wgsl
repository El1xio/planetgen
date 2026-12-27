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
    more: vec4f,   // altitude 0 above that level (units of height), layer, how much of the ridges, strength
}

@group(0) @binding(0) var<uniform> K: Raise;
@group(0) @binding(1) var raw_tex: texture_2d_array<f32>;
@group(0) @binding(2) var ground_tex: texture_2d_array<f32>;   // the patch's material: water in red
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

// Furrows running down a slope, each cell of the lattice with its own: height -1..1, gradient.
// `side`: along the contour.
fn furrows(p: vec3f, lam: f32, side: vec3f) -> vec4f {
    let q = p / lam;
    let n = i32(FAR_PERIOD / lam);
    let c = vec3<i32>(floor(q));
    var sum = 0.0;
    var slope = 0.0;
    var all_ = 0.0;
    for (var k = 0; k < 27; k++) {
        let o = c + vec3<i32>(k % 3, (k / 3) % 3, k / 9) - 1;
        let v = q - (vec3f(o) + 0.5 + 0.3 * hash_u(o + vec3<i32>(17, 5, 31), n));
        // (Nothing left of a cell where it is no longer looked at: else, a step in the ground.)
        let near = max(1.0 - dot(v, v) / 1.44, 0.0);
        let w = near * near * near;
        let a = dot(v, side) * 7.5;
        sum += w * cos(a);
        slope -= w * sin(a) * 7.5;
        all_ += w;
    }
    return vec4f(sum, side * slope / lam) / max(all_, 1e-4);
}

// The country around: mean altitude (and that of the closest part), how much it varies (metres),
// its broad slope, the share of it under lakes. All from the whole planet: the same for every patch.
struct Around { mean: f32, close: f32, spread: f32, slope: vec3f, lakes: f32 }

// Water that is no sea, `h` being the altitude there.
fn lake_at(d: vec3f, lod: f32, h: f32) -> f32 {
    return textureSampleLevel(whole_ground, smp, d, lod).r * smoothstep(20.0, 80.0, h * K.t2.w);
}

fn around_at(d: vec3f) -> Around {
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
    var g = vec3f(0.0);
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
        if (k < 8) { close += h; g += e * h * 0.25 / 16000.0; }
    }
    m /= 17.0;
    return Around(m * K.t2.w, close / 9.0 * K.t2.w, sqrt(max(m2 / 17.0 - m * m, 0.0)) * K.t2.w, g * K.t2.w, lakes / 17.0);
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
    let raw = textureLoad(raw_tex, id.xy, 0, 0).r;
    let layer = i32(K.more.y);
    let R = K.c.w;
    let uv = (vec2f(id.xy) + 0.5) / f32(size);
    let t = (uv * 2.0 - 1.0) * K.t1.w;
    // Altitude, metres.
    let alt = (raw - K.base.w - K.more.x) * K.t2.w;
    if (alt <= 0.0 || K.more.z <= 0.0) { textureStore(out_tex, id.xy, layer, vec4f(raw, 0.0, 0.0, 0.0)); return; }

    // From the centre of the patch, without losing the metres in the radius.
    let v = K.t1.xyz * t.x + K.t2.xyz * t.y;
    let s = dot(v, v);
    let L = sqrt(1.0 + s);
    let d = normalize(K.c.xyz + v);
    let p = K.base.xyz + (v - K.c.xyz * (s / (1.0 + L))) * (R / L);
    let texel = 2.0 * K.t1.w * R / f32(size);

    let near = around_at(d);
    // High ground stands higher (the same in `unraised`, ground.wgsl). By the lie of the land, not
    // each point of it: a cliff grows no taller, a river keeps its bed.
    var gain = 2600.0 * smoothstep(500.0, 4500.0, min(near.close, alt + 400.0)) * smoothstep(40.0, 900.0, alt);
    // Mountains: what goes up and down, and what stands high.
    var rugged = clamp(smoothstep(50.0, 300.0, near.spread) * smoothstep(250.0, 1000.0, near.mean + near.spread) + 0.6 * smoothstep(1300.0, 2800.0, near.close), 0.0, 1.0);
    // Lands full of lakes lie flat, but for true mountains. (The finest patches alone know the small
    // lakes: ground raised between them there would not be the ground of the wider patches.)
    rugged *= 1.0 - smoothstep(0.02, 0.10, near.lakes) * smoothstep(1200.0, 600.0, near.spread);
    let dry = 1.0 - smoothstep(0.02, 0.22, water_near(uv, texel));
    // Less on the floor of the great valleys than on what stands over them. (Nothing here goes by
    // the height of the point itself, or each ledge would turn into a wall.)
    let over = mix(0.3, 1.0, smoothstep(-0.9, 0.4, (near.close - near.mean) / max(near.spread, 30.0)));
    let k = K.more.z * rugged * dry * over * smoothstep(60.0, 600.0, alt);
    if (k > 0.001) {
        var h = 0.0;
        var g = near.slope;
        var broad = g;
        // Ridges: each size gathers on the crests of the one before.
        var lam = 8192.0;
        var amp = 1500.0 * (0.85 + 0.9 * waves(p + vec3f(9311.0), 32768.0).x);
        var w = 1.0;
        for (var i = 0; i < 3; i++) {
            let show = smoothstep(2.5, 6.0, lam / texel);
            if (show <= 0.0) { break; }
            let n = waves(p + vec3f(f32(i) * 5471.0), lam);
            let a = sqrt(n.x * n.x + 0.0009);
            let r = max(1.0 - 2.1 * a, 0.0);
            let f = r * r;
            h += show * amp * w * f;
            g += show * amp * w * 2.0 * r * (-2.1 * n.x / a) * n.yzw;
            w *= clamp(0.15 + 1.5 * f, 0.0, 1.0);
            if (i == 1) { broad = g; }
            lam *= 0.5;
            amp *= 0.46;
        }
        // Gullies down their sides, and gullies down the sides of those (what is smaller than
        // those is the business of fine_relief).
        lam = 2048.0;
        var cut = 0.085;
        for (var i = 0; i < 6; i++) {
            let show = smoothstep(3.0, 7.0, lam / texel);
            if (show <= 0.0) { break; }
            // (They follow a slope much wider than they are: along one that turns at each step they
            // would break up into trenches.)
            var way = select(g, broad, i == 0);
            way -= d * dot(way, d);
            let steep = length(way);
            if (steep > 1e-4) {
                let f = furrows(p, lam, cross(d, way / steep));
                // (Ground already steep is worn no deeper.)
                let deep = show * lam * cut * steep / (steep + 0.30) / (1.0 + 0.8 * steep * steep);
                h += deep * f.x;
                g += 0.3 * deep * f.yzw;
            }
            lam *= 0.5;
            cut *= 0.8;
        }
        gain += k * h;
    }
    // Never down to the sea.
    gain = max(gain, -0.5 * alt);
    textureStore(out_tex, id.xy, layer, vec4f(raw, gain / K.t2.w, 0.0, 0.0));
}
