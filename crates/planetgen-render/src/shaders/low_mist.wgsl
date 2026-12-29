// What hangs in the air near the ground of the worlds without cities: mist, vapours, dust, blown snow,
// and the light that comes through the leaves in it. First the march, at half the size of the picture
// (ground.rs, `mist`: appended to the shader of the ground, whose heights and shadows it reads), then,
// after the line of equal signs, how the picture takes it (finish.rs: appended to low_composite.wgsl).

@group(3) @binding(0) var seen_tex: texture_2d<f32>;

struct Haze {
    @builtin(position) pos: vec4f,
    // Its colour; how much of it there is, for each metre at the bottom.
    @location(0) @interpolate(flat) tone: vec4f,
    // How high it goes, metres; how torn, 0 to 1; how much in columns, 0 to 1; how much it keeps to the hollows.
    @location(1) @interpolate(flat) form: vec4f,
    // The light of the sun in it (w: how wooded the land is), then that from all round (w: by day).
    @location(2) @interpolate(flat) sun: vec4f,
    @location(3) @interpolate(flat) sky: vec4f,
    // The way to the sun, planet-fixed.
    @location(4) @interpolate(flat) way: vec3f,
}

// What the air of a world carries, from its climate where one stands and the kind of world it is.
fn haze_here(o0: Haze) -> Haze {
    var o = o0;
    let here = locate(G.eye.xyz);
    let soil = soil_at(here.xy, 400.0);
    let kind = i32(G.flora.x + 0.5);
    let warm = smoothstep(14.0, 24.0, soil.mat.w);
    let cold = smoothstep(-1.0, -9.0, soil.mat.w);
    let damp = clamp(soil.mat.z, 0.0, 1.0) * (1.0 - smoothstep(0.25, 0.7, soil.make.z) * f32(kind == 0));
    // (The make-up of the wet tropical worlds says something else: they are wooded.)
    let woods = select(clamp(soil.make.x, 0.0, 1.0), 0.7, kind >= 23 && kind <= 33);
    // (A thick air is that of the marshes and the wet lands.)
    let thick = smoothstep(1.1, 1.6, u.atm2.x * u.atm.w / 0.92);
    let low = 1.0 - smoothstep(0.06, 0.50, G.sun.y);
    var tone = vec3f(0.97, 0.985, 1.0);
    var much = mix(0.00008, 0.0009, low) * (0.35 + 0.9 * damp + 0.5 * woods);
    // Under the trees the air is never quite clean: it shows the light that falls through them.
    much += smoothstep(0.2, 0.7, woods) * mix(0.0011, 0.0016, low) * mix(1.0, 0.25, smoothstep(25.0, 150.0, G.eye.w));
    var form = vec4f(mix(mix(9.0, 22.0, woods), 22.0, low), 0.55, 0.0, 1.0);
    // Wet heat: a moist breath under the leaves, high.
    let moist = warm * smoothstep(0.35, 0.7, damp);
    much += moist * mix(0.00055, 0.0011, low);
    form.x = mix(form.x, 30.0, moist * 0.7);
    tone = mix(tone, vec3f(0.95, 1.0, 0.94), moist);
    // Marshes: low vapours, greenish, in rags.
    let marsh = thick * (1.0 - cold) * f32(kind != 32);
    much += marsh * mix(0.0012, 0.0026, low);
    form = mix(form, vec4f(7.0, 0.95, 0.0, 1.0), marsh);
    tone = mix(tone, vec3f(0.86, 0.98, 0.74), marsh * 0.8);
    // Hot springs and vents: steam that rises here and there.
    if (kind == 32 || kind == 27) {
        much = mix(0.0045, 0.0065, low);
        form = vec4f(34.0, 0.9, 1.0, 0.6);
        tone = vec3f(0.99, 0.985, 0.95);
    }
    // Blown snow and ice dust, close to the ground.
    let icy = smoothstep(0.3, 0.8, soil.mat.y);
    much = mix(much, mix(0.0024, 0.0042, low), icy);
    form = mix(form, vec4f(3.2, 1.0, 0.0, 0.15), icy);
    tone = mix(tone, vec3f(0.95, 0.975, 1.0), icy);
    // Dust of the deserts and the dry lands.
    let arid = f32(kind >= 34 && kind <= 45) * (1.0 - icy);
    let sand = G.beach.rgb / max(max(G.beach.r, G.beach.g), max(G.beach.b, 1e-3));
    much = mix(much, mix(0.00035, 0.0007, low) * select(0.6, 1.0, kind <= 36), arid);
    form = mix(form, vec4f(26.0, 0.8, 0.0, 0.25), arid);
    tone = mix(tone, mix(vec3f(1.0, 0.90, 0.74), sand, 0.4), arid);
    if (kind == 46) { much *= 0.35; }
    // (From high up one sees through less of it.)
    o.tone = vec4f(tone, much * mix(1.0, 0.24, smoothstep(30.0, 260.0, G.eye.w)));
    o.form = form;
    o.sun.w = smoothstep(0.25, 0.7, woods);
    return o;
}

@vertex
fn vs_mist(@builtin(vertex_index) i: u32) -> Haze {
    var o: Haze;
    o.pos = vec4f(vec2f(f32((i << 1u) & 2u), f32(i & 2u)) * 2.0 - 1.0, 0.0, 1.0);
    o = haze_here(o);
    let e = u.sun.w * u.sun_color.rgb;
    let mu = G.sun.y;
    let a = air_wild();
    let day = smoothstep(-0.10, 0.10, mu);
    let sun = e * sunlight(max(locate(G.eye.xyz).z, 0.0), mu, a);
    let hue = u.atm.xyz / max(max(u.atm.x, u.atm.y), max(u.atm.z, 1e-3));
    // From all round: the sky, the sunlit ground, and the light handed on from drop to drop.
    let around = e * mix(vec3f(0.72), hue, 0.24) * smoothstep(-0.20, 0.35, mu) * 0.062 + e * vec3f(0.0009, 0.0013, 0.0021);
    o.sun = vec4f(sun, o.sun.w);
    o.way = to_fixed(G.sun.xyz);
    o.sky = vec4f(around + second_sun(to_world(dir_at(vec2f(0.0)))) * 0.05, day);
    return o;
}

// The land without its folds: mist fills it up to there, level, and what stands higher comes out of it.
fn wide_land(q: vec2f, here: f32) -> f32 {
    let used = i32(G.trop.w);
    for (var k = 0; k < used; k++) {
        if (G.slots[k].c.w < 140.0) { continue; }
        let s = slot_at(k, q);
        if (s.w < 0.5) { continue; }
        let n = i32(textureDimensions(g_height).x);
        let t = (s.uv * 0.5 + 0.5) * f32(n) - 0.5;
        let i = vec2<i32>(floor(t));
        let f = fract(t);
        let hi = vec2<i32>(n - 1);
        let a = ground_at(clamp(i, vec2<i32>(0), hi), s.layer);
        let b = ground_at(clamp(i + vec2<i32>(1, 0), vec2<i32>(0), hi), s.layer);
        let c = ground_at(clamp(i + vec2<i32>(0, 1), vec2<i32>(0), hi), s.layer);
        let d = ground_at(clamp(i + vec2<i32>(1, 1), vec2<i32>(0), hi), s.layer);
        return max(mix(mix(a, b, f.x), mix(c, d, f.x), f.y) - G.rock.w, 0.0) * G.up.w;
    }
    return here;
}

// What the leaves let through to a point of the air: one look at the finest map that has it.
fn leaves_at(p: vec3f) -> f32 {
    for (var k = 0; k < 4; k++) {
        let h = G.shadow[k] * vec4f(p, 1.0);
        if (max(abs(h.x), abs(h.y)) < 0.97 && h.z > 0.0 && h.z < 1.0) {
            return textureSampleCompareLevel(shadow_tex, shadow_samp, vec2f(h.x, -h.y) * 0.5 + 0.5, k, h.z);
        }
    }
    return 1.0;
}

// And the hills.
fn hills_at(p: vec3f, hop: f32) -> f32 {
    var t = 60.0 * (0.7 + 0.6 * hop);
    var lit = 1.0;
    for (var i = 0; i < 6; i++) {
        let c = locate(p + G.sun.xyz * t);
        lit = min(lit, (c.z - macro_height(c.xy)) / (t * 0.05 + 6.0) + 0.5);
        t *= 2.3;
    }
    return clamp(lit, 0.0, 1.0);
}

fn drop_phase(mu: f32, g: f32) -> f32 {
    let g2 = g * g;
    return (1.0 - g2) / (12.566371 * pow(max(1.0 + g2 - 2.0 * g * mu, 1e-4), 1.5));
}

const MIST_STEPS: i32 = 24;

// Light it adds, and what it lets through.
@fragment
fn fs_mist(in: Haze) -> @location(0) vec4f {
    let clear = vec4f(0.0, 0.0, 0.0, 1.0);
    let id = vec2u(in.pos.xy);
    // (The same of the four as the distances it is brought back by: `shrink` in low_occlusion.wgsl.)
    let px = vec2i(id * 2u + (vec2u(id.x + id.y, id.y) & vec2u(1u)));
    let size = vec2f(textureDimensions(seen_tex));
    let d = textureLoad(seen_tex, min(px, vec2i(size) - 1), 0).a * 1000.0;
    let ndc = vec2f((f32(px.x) + 0.5) / size.x * 2.0 - 1.0, 1.0 - (f32(px.y) + 0.5) / size.y * 2.0);
    let rd = normalize(G.fore.xyz + G.right.xyz * ndc.x * G.right.w + cross(G.right.xyz, G.fore.xyz) * ndc.y * G.fore.w);
    let hop = fract(52.9829189 * fract(dot(floor(in.pos.xy), vec2f(0.06711056, 0.00583715))) + G.flora.w * 0.61803399);
    let ro = G.eye.xyz;
    let eye = locate(ro);
    let H = in.form.x;
    // From where the ray comes down into it, to where it ends or leaves it.
    var to = select(5000.0, min(d, 14000.0), d > 0.0);
    var from_ = 0.0;
    let low = macro_height(eye.xy);
    var top = max(low, wide_land(eye.xy, low)) + H * 7.0;
    if (d > 0.0 && d < 14000.0) { top = max(top, locate(ro + rd * d).z + H * 7.0); }
    if (rd.y > 1e-3) { to = min(to, max(top - eye.z, 0.0) / rd.y); }
    if (eye.z > top) { from_ = (eye.z - top) / max(-rd.y, 1e-4); }
    if (from_ >= to || in.tone.w <= 0.0) { return clear; }
    let nu = dot(rd, G.sun.xyz);
    let phase = 0.62 * drop_phase(nu, 0.76) + 0.38 * drop_phase(nu, 0.10);
    let shaded = in.sky.w > 0.0;
    var open = 1.0;
    if (shaded) { open = mix(0.12, 1.0, cloud_shade(locate(ro + rd * mix(from_, min(to, from_ + 3000.0), hop)).xy)); }
    let hilly = shaded && G.sun.y < 0.55;
    var hills = 1.0;
    var light = vec3f(0.0);
    var left = 1.0;
    var last = 0.0;
    let bend = mix(1.0, 2.2, smoothstep(60.0, 800.0, to - from_));
    for (var i = 0; i < MIST_STEPS; i++) {
        let s = (to - from_) * pow((f32(i) + 1.0) / f32(MIST_STEPS), bend);
        let dt = s - last;
        let t = from_ + last + dt * hop;
        last = s;
        let p = ro + rd * t;
        let at = locate(p);
        let land = macro_height(at.xy);
        let wide = wide_land(at.xy, land);
        // Over the ground, or over the level it lies at.
        let h = max(at.z - land, 0.0);
        let level = at.z - mix(land, max(wide, land - 60.0), in.form.w);
        var m = exp(-max(level, 0.35 * h) / H) * (1.0 + 2.2 * in.form.w * smoothstep(4.0, 60.0, wide - land));
        // (The open sea has little of it, in banks.)
        if (land <= 0.05) { m *= 0.30; }
        if (m < 0.004) { continue; }
        // Its rags, drawn out along the ground and carried by the wind.
        let P = G.base.xyz + to_fixed(p);
        let drift = cloud_drift();
        let a = textureSampleLevel(fluff, soft, (P + drift * 0.25) / 512.0, 0.0).r;
        let near_ = smoothstep(900.0, 200.0, t);
        var rags = a;
        if (near_ > 0.0) { rags = mix(a, a * 0.55 + 0.45 * textureSampleLevel(fluff, soft, (P + drift * 0.5) / 64.0, 0.0).r, near_); }
        m *= mix(1.0, smoothstep(0.36, 0.72, rags) * 2.1, in.form.y);
        if (in.form.z > 0.0) {
            // Columns that stand over their vents and lean with height.
            let foot = P - G.up.xyz * h + drift / 10.0 - vec3f(0.8, 0.1, 0.6) * h * 0.5;
            let c = textureSampleLevel(fluff, soft, foot / 256.0, 0.0).g;
            m *= mix(0.07, smoothstep(0.69 - 0.0016 * h, 0.86, c) * 5.0, in.form.z);
        }
        let ext = m * in.tone.w;
        if (ext * dt < 1e-5) { continue; }
        if (hilly && i % 4 == 0) { hills = hills_at(p, hop); }
        var leaves = 1.0;
        if (shaded) { leaves = leaves_at(p); }
        // (Under the trees the sky hardly comes in either.)
        let roof = mix(0.12, 1.0, leaves);
        // The gaps between leaves too small for the maps: shafts that go the way of the sun.
        if (shaded && leaves < 0.9 && in.sun.w > 0.0 && t < 200.0) {
            let across = P - in.way * dot(P, in.way);
            let gap = textureSampleLevel(fluff, soft, across / 32.0, 0.0).g;
            leaves = max(leaves, smoothstep(0.575, 0.69, gap) * 2.8 * in.sun.w * smoothstep(200.0, 60.0, t) * smoothstep(1.0, 14.0, t));
        }
        let lit = open * hills * leaves * f32(shaded);
        let gone = 1.0 - exp(-ext * dt);
        light += left * gone * (in.sun.rgb * phase * 1.25 * lit + in.sun.rgb * max(G.sun.y + 0.06, 0.0) * 0.060 * open * roof + in.sky.rgb * roof);
        left *= 1.0 - gone;
        if (left < 0.02) { break; }
    }
    // (Far off the air takes over.)
    return vec4f(light * in.tone.rgb, left);
}
// ================================================================
// The picture's side: brought back to its size by the distances.
@group(1) @binding(6) var mist_tex: texture_2d<f32>;

// d: distance of the pixel, kilometres.
fn mist_at(px: vec2i, d: f32) -> vec4f {
    if (low_u.place.z < 0.5) { return vec4f(0.0, 0.0, 0.0, 1.0); }
    let ndc = (vec2f(px) + 0.5 - low_u.jitter.xy) / u.screen.xy * 2.0 - 1.0;
    let t = u.screen.z * u.screen.y * 0.5;
    let z = select(1e9, d * 1000.0 / length(vec3f(ndc.x * t * u.screen.x / u.screen.y, ndc.y * t, 1.0)), d > 0.0);
    let hi = vec2i(textureDimensions(mist_tex)) - 1;
    let q = (vec2f(px) - 0.5) * 0.5;
    let f = fract(q);
    var sum = vec4f(0.0);
    var weight = 0.0;
    for (var k = 0; k < 4; k++) {
        let s = vec2i(k & 1, k >> 1u);
        let at = clamp(vec2i(floor(q)) + s, vec2i(0), hi);
        let zq = textureLoad(wild_deep, at, 0).r;
        let off = abs(zq - z) / min(zq, z);
        let b = mix(1.0 - f, f, vec2f(s));
        let w = (b.x * b.y + 0.02) * (exp(-min(off * off * 60.0, 60.0)) + 1e-4);
        sum += w * textureLoad(mist_tex, at, 0);
        weight += w;
    }
    return sum / weight;
}
