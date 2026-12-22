// Worlds with a simulated relief (Terrain::simulation, see erode.wgsl). Appended to
// generate.wgsl and no_city.wgsl in a module of its own, so that planets without it keep running
// exactly the shaders they were made with.
//
// The simulation holds the valleys, ridges and plains down to its own cells; below them, the
// passes here go on with gullies that follow its slopes, as fine as the texels (or the detail
// patch) can hold. The ground is then coloured by what erosion did to it: bare strata on the
// slopes, dust and sediment where it settled, scree, dark crests.

// Change of height, drainage area (log2 cells), hollowness, height filled in (erode.wgsl).
@group(0) @binding(10) var sim_tex: texture_cube<f32>;
// Gradient of the eroded relief (per radian), its height.
@group(0) @binding(11) var slope_tex: texture_cube<f32>;

struct Sim {
    s: vec4f,
    g: vec4f,
}

// Smooth (cubic B-spline) read of the simulation: a bilinear one leaves its cells' creases in
// the shading.
fn sim_at(d: vec3f) -> Sim {
    let n = g.hd.y;
    let a = abs(d);
    var face = 0u;
    var ab: vec2f;
    if (a.x >= a.y && a.x >= a.z) {
        if (d.x > 0.0) { face = 0u; ab = vec2f(-d.z, -d.y) / a.x; } else { face = 1u; ab = vec2f(d.z, -d.y) / a.x; }
    } else if (a.y >= a.z) {
        if (d.y > 0.0) { face = 2u; ab = vec2f(d.x, d.z) / a.y; } else { face = 3u; ab = vec2f(d.x, -d.z) / a.y; }
    } else {
        if (d.z > 0.0) { face = 4u; ab = vec2f(d.x, -d.y) / a.z; } else { face = 5u; ab = vec2f(-d.x, -d.y) / a.z; }
    }
    let q = (ab * 0.5 + 0.5) * n - 0.5;
    let i = floor(q);
    let f = q - i;
    let w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0;
    let w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0;
    let w3 = f * f * f / 6.0;
    let w2 = 1.0 - w0 - w1 - w3;
    let g0 = w0 + w1;
    let g1 = w2 + w3;
    let p0 = (i - 0.5 + w1 / g0) / n;
    let p1 = (i + 1.5 + w3 / g1) / n;
    let d00 = face_dir(face, p0);
    let d10 = face_dir(face, vec2f(p1.x, p0.y));
    let d01 = face_dir(face, vec2f(p0.x, p1.y));
    let d11 = face_dir(face, p1);
    var o: Sim;
    o.s = (textureSampleLevel(sim_tex, river_samp, d00, 0.0) * g0.x + textureSampleLevel(sim_tex, river_samp, d10, 0.0) * g1.x) * g0.y
        + (textureSampleLevel(sim_tex, river_samp, d01, 0.0) * g0.x + textureSampleLevel(sim_tex, river_samp, d11, 0.0) * g1.x) * g1.y;
    o.g = (textureSampleLevel(slope_tex, river_samp, d00, 0.0) * g0.x + textureSampleLevel(slope_tex, river_samp, d10, 0.0) * g1.x) * g0.y
        + (textureSampleLevel(slope_tex, river_samp, d01, 0.0) * g0.x + textureSampleLevel(slope_tex, river_samp, d11, 0.0) * g1.x) * g1.y;
    return o;
}

// Tilt and folding of the crust's layers: added to the altitude, it says which layer lies at
// the surface. The simulation cuts hard and soft layers at their own pace, the colours follow
// the same layers.
fn strata_offset(d: vec3f) -> f32 {
    let s2 = g.v[5].xyz;
    let w = vec3f(snoise(d * 1.3 + s2), snoise(d * 1.3 + s2.yzx), snoise(d * 1.3 + s2.zxy)) * 0.3;
    return fbm((d + w) * 1.9 + s2.zxy, 4, 2.1, 0.5) * 0.16 + fbm_f((d + w * 0.3) * 13.0 + s2.yzx, octaves_for(13.0, max_freq(), 2.1, 4.0), 2.1, 0.5) * 0.02;
}

// Old crust kneaded by its own movements: bundles of ridges, drawn out and curled round one
// another, in some provinces; smooth plains between them. 0..1.
fn knead(d: vec3f) -> vec3f {
    var q = d * 2.2 + g.v[5].xzy;
    // Each pass is bent by the one before: strips stretch, fold back, wrap round.
    var a = 0.36;
    var f = 1.0;
    for (var i = 0; i < 4; i++) {
        let o = vec3f(f32(i) * 4.3, 1.7, f32(i) * 2.9);
        q += vec3f(snoise(q * f + o), snoise(q * f + o.yzx + vec3f(5.2)), snoise(q * f + o.zxy + vec3f(9.1))) * a;
        a *= 0.5;
        f *= 2.3;
    }
    return q;
}

fn folds(d: vec3f) -> f32 {
    let s2 = g.v[5].xyz;
    let where_n = fbm(d * 1.5 + s2.yxz + vec3f(3.1), 4, 2.1, 0.5);
    let where_k = smoothstep(-0.3, 0.12, where_n);
    if (where_k <= 0.0) { return 0.0; }
    let q = knead(d);
    let mf = max_freq();
    // Only the broad folds run on: finer ones drawn out the same way would look like hair, so
    // broken rock takes over from there.
    let oct = octaves_for(4.6 * 2.2 * 2.5, mf, 2.13, 3.0);
    var r = 0.0;
    var ra = 0.55;
    var rf = 4.6;
    for (var i = 0; i < 3; i++) {
        // Worn crests: rounded over a tenth of the fold.
        let v = snoise(q * rf + octave_shift(i));
        r += ra * mix(0.55, 1.0 - sqrt(v * v + 0.012), clamp(oct - f32(i), 0.0, 1.0));
        ra *= 0.5;
        rf *= 2.13;
    }
    r = r * r * 1.15;
    // Bundles thin out, stop and start again, between blocks of broken ground.
    let run = smoothstep(-0.45, 0.35, snoise(q * 1.7 + vec3f(8.0)) + 0.5 * snoise(d * 23.0 + s2));
    let blocks = eroded(d * 17.0 + s2.zyx + (q - d * 2.2) * 0.5, octaves_for(17.0, mf, 2.1, 7.0));
    let grit = eroded(d * 90.0 + s2.xzy + (q - d * 2.2) * 3.0, octaves_for(90.0, mf, 2.1, 8.0));
    return (mix(blocks * 0.75, r, run * 0.7) + (grit - 0.4) * 0.16 * (0.4 + r)) * where_k;
}

// The relief the simulation starts from.
fn height_hd(d: vec3f) -> f32 {
    let h = terrain_height(d);
    let e = h - g.v[3].x;
    let sea = g.hd.z > 0.5;
    if (sea && e <= 0.0) { return h; }
    // Coasts and river banks keep their shape.
    let k = select(1.0, smoothstep(0.004, 0.05, e), sea) * g.hd.x * (1.0 - 0.35 * min(g.v[5].w, 1.0));
    return h + folds(d) * 0.05 * k;
}

@group(0) @binding(12) var base_out: texture_storage_2d_array<rg32float, write>;

// Start of the simulation: relief, and the tilt of the layers under it.
@compute @workgroup_size(8, 8, 1)
fn base_hd(@builtin(global_invocation_id) id: vec3u) {
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let d = field_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
    textureStore(base_out, vec2i(id.xy), i32(id.z), vec4f(height_hd(d), strata_offset(d), 0.0, 0.0));
}

// First gullies below the simulation: about four of its cells apart.
fn gully_freq() -> f32 { return g.hd.y * 0.13; }

// Gullies running down the slope `g0` (unit tangent, uphill), branching finer and finer. Each
// generation is flatter than the one it cuts, as weathered ground is: the detail stays crisp
// at any zoom without turning to sandpaper. About -1..1.
fn gullies_hd(p: vec3f, n: vec3f, g0: vec3f, octaves: f32) -> f32 {
    var gr = g0 * 5.0;
    var h = 0.0;
    var amp = 1.0;
    var freq = 1.0;
    for (var i = 0; i < i32(ceil(octaves)); i++) {
        let fade = clamp(octaves - f32(i), 0.0, 1.0);
        let e = gullies(p * freq + octave_shift(i) * 5.1, n, gr);
        // Sharp crests between rounded beds.
        let c = e.x * (1.0 - 0.35 * e.x);
        h += c * amp * fade;
        gr += (e.yzw - n * dot(e.yzw, n)) * amp * freq * 0.5 * fade;
        amp *= 0.37;
        freq *= 2.15;
    }
    return h;
}

@compute @workgroup_size(8, 8, 1)
fn relief_hd(@builtin(global_invocation_id) id0: vec3u) {
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    let d = field_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
    let h0 = height_hd(d);
    let level = g.v[3].x;
    var h = h0;
    let sea = g.hd.z > 0.5;
    if (!sea || h0 > level) {
        let m = sim_at(d);
        h += m.s.x;
        let gl = length(m.g.xyz);
        let f = gully_freq();
        let oct = octaves_for(f, max_freq(), 2.15, 8.0);
        if (oct > 0.0 && gl > 0.05) {
            let steep = smoothstep(0.1, 1.2, gl) * (1.0 - 0.7 * smoothstep(0.0, 0.01, m.s.w));
            // Self-similar: the finer the gullies the shallower, their slopes a share of
            // the slope they run down.
            let e = gullies_hd(d * f, d, m.g.xyz / gl, oct);
            h += e * steep * min(gl, 8.0) * 0.14 / f;
        }
        // Coasts and rivers stay where they were.
        if (sea) { h = max(h, level + min(h0 - level, 0.0006)); }
    }
    textureStore(height_out, vec2i(id.xy), i32(id.z), vec4f(h, 0.0, 0.0, 1.0));
}

// Rock of the layer at depth k of the crust: one of the world's own tones.
fn stratum(k: f32) -> vec3f {
    let h = hash33(vec3f(k * 1.71 + g.v[5].x, k * 0.37 + 2.0, g.v[5].y));
    let a = mix(g.v[11].rgb, g.v[12].rgb, smoothstep(0.2, 0.8, h.x));
    let b = mix(g.v[9].rgb, g.v[30].rgb, h.y);
    return mix(a, b, smoothstep(0.35, 0.65, h.z)) * mix(0.62, 1.2, fract(h.x * 7.3 + h.y * 3.1));
}

// Noise combed along a direction t: fibres of length `len` across which it varies at f.
fn combed(d: vec3f, t: vec3f, f: f32, len: f32, salt: vec3f) -> f32 {
    var s = 0.0;
    for (var k = -2; k <= 2; k++) {
        s += snoise((d + t * f32(k) * len * 0.4) * f + salt);
    }
    return s * 0.36;
}

fn ground_hd(d: vec3f, base0: vec3f, nrm: vec3f) -> vec3f {
    let s2 = g.v[5].xyz;
    let mf = max_freq();
    let res = g.v[0].w;
    let m = sim_at(d);
    let gl = length(m.g.xyz);
    let down = select(vec3f(0.0), -m.g.xyz / gl, gl > 1e-4);
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let t1 = normalize(cross(up, d));
    let t2 = cross(d, t1);
    // Fine slope and hollowness, from the finished relief.
    let h = height_at(d);
    let r = 2.0 / res;
    let hx0 = height_at(normalize(d - t1 * r));
    let hx1 = height_at(normalize(d + t1 * r));
    let hy0 = height_at(normalize(d - t2 * r));
    let hy1 = height_at(normalize(d + t2 * r));
    let fs = length(vec2f(hx1 - hx0, hy1 - hy0)) / (2.0 * r);
    let fine_hollow = clamp(((hx0 + hx1 + hy0 + hy1) * 0.25 - h) / r * 0.35, -1.0, 1.0);
    let hollow = clamp(m.s.z * 60.0, -1.0, 1.0);

    let n1 = fbm_f(d * 60.0 + s2, octaves_for(60.0, mf, 2.1, 9.0), 2.1, 0.55);
    let n2 = fbm(d * 2.1 + s2.zxy, 5, 2.0, 0.5);
    let n3 = fbm_f(d * 9.0 + s2.yzx, octaves_for(9.0, mf, 2.1, 8.0), 2.1, 0.55);

    // Strata: tilted and folded layers, cut across by the slopes (thickness: erode.wgsl).
    let z = (h + strata_offset(d) + n1 * 0.002) / 0.02;
    let k = floor(z);
    let fz = fract(z);
    let layer = mix(stratum(k), stratum(k + 1.0), smoothstep(0.82, 0.98, fz)) * (0.9 + 0.2 * snoise(vec3f(z * 3.0, 1.7, s2.x)));

    // Bare rock on the slopes and wherever erosion cut deep; provinces show it more or less.
    let cut = smoothstep(0.004, 0.05, -m.s.x);
    let bare = clamp(smoothstep(0.5, 2.6, fs + n1 * 0.6) * 0.7 + cut * 0.6, 0.0, 1.0) * smoothstep(-0.35, 0.2, n2 + n3 * 0.5);
    // Dry worlds: one broad, even ground, its tone drifting from region to region, instead of
    // the patches the climate draws; living ones keep their biomes.
    let soil = mix(mix(g.v[9].rgb, g.v[30].rgb, smoothstep(-0.4, 0.4, n2)), g.v[11].rgb, smoothstep(-0.1, 0.5, n3 + n2 * 0.5) * 0.6);
    let base = mix(mix(soil * (0.95 + 0.12 * n1), base0, 0.3), base0, g.hd.w);

    // Dust and sediment on the flats and in the wide valley floors.
    let flat_k = 1.0 - smoothstep(0.25, 1.3, gl + n1 * 0.4);
    let river = smoothstep(6.5, 11.0, m.s.y + n1 * 1.5);
    // Plants hold the soil: forests and grassland keep their colour, on the slopes too.
    let green = g.hd.w * smoothstep(0.36, 0.55, hd_rain) * smoothstep(g.v[4].w, g.v[4].w + 0.25, hd_temp);
    let dust = max(flat_k * 0.75, river * (1.0 - smoothstep(1.0, 3.0, fs))) * (1.0 - 0.55 * g.hd.w) * (1.0 - green);
    let dust_col = mix(mix(g.v[8].rgb, g.v[30].rgb, 0.45), base, 0.35) * (1.0 + 0.1 * n3);

    // Streaks of scree and dust drawn down the slopes.
    let fibre = combed(d, down, min(260.0, mf), 0.012, s2) * 0.6 + combed(d, down, min(620.0, mf), 0.005, s2.zxy) * 0.4;

    // Three units of the crust, their contacts as ragged as the relief that cuts them: an old,
    // dark, strongly coloured one laid bare where erosion went deep, the common ground, and
    // pale beds left on top of it.
    // The crust's own grain: contacts drawn out and curled as its folds are.
    let nf = fbm_f(knead(d) * 1.9 + s2.zyx, octaves_for(1.9 * 5.5, mf, 2.2, 11.0), 2.2, 0.62);
    let unit = n2 * 0.13 + n3 * 0.03 + nf * 0.13 + m.s.x * 1.1 - m.s.z * 2.6 - fine_hollow * 0.02 + (fbm(d * 5.0 + s2.xzy, 4, 2.0, 0.5)) * 0.06;
    let old = 1.0 - smoothstep(-0.047, -0.041, unit);
    let pale = smoothstep(0.058, 0.066, unit);
    let lr = luma(g.v[12].rgb);
    let old_col = max(mix(vec3f(lr), mix(g.v[12].rgb, g.v[10].rgb, 0.35), 1.45), vec3f(0.0)) * 0.8 * (0.8 + 0.4 * fract(k * 0.618));
    let pale_col = mix(g.v[8].rgb, g.v[9].rgb, 0.3) * 1.12;

    let wild = mix(1.0, 0.3, g.hd.w) * (1.0 - green);
    var col = mix(base, layer, bare * 0.6 * (1.0 - 0.75 * green));
    col = mix(col, old_col, old * wild * 0.9);
    col = mix(col, pale_col, pale * wild * 0.6);
    col = mix(col, dust_col, dust * mix(0.8, 0.45, old));
    col *= 1.0 + 0.3 * fibre * (1.0 - flat_k * 0.5) + 0.1 * nf;
    // Crests worn pale, hollows in their own shade, steep faces dark.
    col *= 1.0 - 0.38 * hollow * (1.0 - river) - 0.32 * fine_hollow;
    col *= 1.0 - 0.2 * smoothstep(2.0, 7.0, fs);
    return max(col, vec3f(0.0));
}

@compute @workgroup_size(8, 8, 1)
fn materials_hd(@builtin(global_invocation_id) id0: vec3u) {
    let id = vec3u(id0.x, id0.y + u32(g.v[35].x), id0.z);
    let n = field_size();
    if (id.x >= n || id.y >= n) { return; }
    var m = materials_at(id, n);
    if (hd_land > 0.5) {
        let d = field_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
        let k = clamp(g.hd.x, 0.0, 1.0) * (1.0 - m.material.x) * (1.0 - hd_snow);
        var col = ground_hd(d, m.albedo.rgb, m.surface.xyz);
        // Fractures cut the whole crust: worn and dusted, but still there.
        let stain = min(g.v[20].rgb * 0.8, col * vec3f(0.78, 0.62, 0.5));
        col = mix(col, stain, hd_line.x * 0.75);
        col = mix(col, stain * 0.8, hd_line.y * 0.4);
        col = mix(col, g.v[13].rgb * 0.92, hd_line.z * 0.5);
        if (g.v[33].w > 0.0) { col = break_colours(col, hd_cut, g.v[12].rgb, g.v[13].rgb, 1.0); }
        m.albedo = vec4f(mix(m.albedo.rgb, col, k), m.albedo.a);
    }
    textureStore(surface_out, vec2i(id.xy), i32(id.z), m.surface);
    textureStore(albedo_out, vec2i(id.xy), i32(id.z), m.albedo);
    textureStore(material_out, vec2i(id.xy), i32(id.z), m.material);
}
