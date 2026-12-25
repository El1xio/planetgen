// The shape of the limestone coasts (Provençale), carved in the heights of a ground patch after
// noise.wgsl. The generator says where the land is and how high the massif could stand; here the
// rock only stands as steep as it can hold. Each point is lowered to what its neighbours can
// carry: walls over the water, ledges where a bed is soft, slopes of scrub above. A spit of land
// thirty metres wide cannot be a needle two hundred metres high.
@group(0) @binding(0) var src: texture_2d_array<f32>;
@group(0) @binding(1) var dst: texture_storage_2d_array<r32float, write>;
struct Carve {
    k: vec4f,       // texels a step, metres per texel, metres per unit of height, level of the sea
    center: vec4f,  // the patch (field_dir in generate.wgsl); tangent of its half-angle
    t1: vec4f,      // radius of the planet, metres
    t2: vec4f,      // 2: puddles of sea go first, 1: then hollows are filled, 0: the rock is carved
    seed: vec4f,
}
@group(0) @binding(2) var<uniform> c: Carve;

// A noise whose waves are `lam` metres long.
fn at(d: vec3f, lam: f32, s: vec3f) -> f32 { return snoise(d * (c.t1.w / lam) + s); }

@compute @workgroup_size(8, 8, 1)
fn main(@builtin(global_invocation_id) id: vec3u) {
    let n = vec2<i32>(textureDimensions(src).xy);
    let p = vec2<i32>(id.xy);
    if (any(p >= n)) { return; }
    let mid = textureLoad(src, p, 0, 0).r;
    let level = c.k.w;
    if (c.t2.w > 1.5) {
        // Sea with land all round it, less than a hundred metres away: no sea. The heads of the
        // creeks see out along them.
        var out = mid;
        if (mid <= level && c.k.y < 30.0) {
            var shut = true;
            let far = i32(100.0 / c.k.y);
            for (var i = 0; i < 32 && shut; i++) {
                let a = f32(i) * 0.19635;
                var met = false;
                for (var j = 1; j <= far; j++) {
                    let q = p + vec2<i32>(round(vec2f(cos(a), sin(a)) * f32(j)));
                    if (any(q < vec2<i32>(0)) || any(q >= n)) { break; }
                    if (textureLoad(src, q, 0, 0).r > level) { met = true; break; }
                }
                shut = met;
            }
            if (shut) { out = level + 2.0 / c.k.z; }
        }
        textureStore(dst, p, 0, vec4f(out, 0.0, 0.0, 1.0));
        return;
    }
    if (mid <= level) { textureStore(dst, p, 0, vec4f(mid, 0.0, 0.0, 1.0)); return; }
    let ab = ((vec2f(p) + 0.5) / vec2f(n) * 2.0 - 1.0) * c.center.w;
    let d = normalize(c.center.xyz + c.t1.xyz * ab.x + c.t2.xyz * ab.y);
    let s = c.seed.xyz;
    let texel = c.k.y;
    let tall = c.k.z;
    // Walls here, slopes one can walk down there.
    let bold = smoothstep(-0.30, 0.25, at(d, 820.0, s.zxy) + 0.35 * at(d, 260.0, s.yzx));
    // Buttresses and gullies: the rock holds better in one place than in the next.
    var hold = 1.0;
    hold += 0.42 * at(d, 95.0, s) * smoothstep(60.0, 20.0, texel);
    hold += 0.26 * at(d, 34.0, s.yxz) * smoothstep(16.0, 6.0, texel);
    hold = clamp(hold, 0.45, 1.4);
    let wall = mix(0.80, 2.5, bold) * hold;
    let brow = mix(22.0, 95.0, bold) * (1.0 + 0.45 * at(d, 480.0, s.xzy));
    let above = mix(0.42, 0.78, smoothstep(-0.4, 0.5, at(d, 640.0, s.zyx))) * mix(1.0, hold, 0.6);
    let step = i32(c.k.x);
    if (c.t2.w > 0.5) {
        // Behind a high rim the land goes down gently: a massif, not the wall of a crater.
        let fall = mix(1.2, 0.50, bold) * hold;
        var top = mid;
        for (var i = 0; i < 9; i++) {
            let o = vec2<i32>(i % 3, i / 3) - 1;
            let h = textureLoad(src, clamp(p + o * step, vec2<i32>(0), n - 1), 0, 0).r;
            top = max(top, h - fall * length(vec2f(o)) * f32(step) * texel / tall);
        }
        textureStore(dst, p, 0, vec4f(top, 0.0, 0.0, 1.0));
        return;
    }
    // The beds dip a little.
    let dip = 16.0 * at(d, 2400.0, s.yzx) + 3.5 * at(d, 210.0, s.zxy);
    // (Not from a long stride away: it would take the ledge for the whole slope.)
    let soft_seen = smoothstep(16.0, 8.0, f32(step) * texel);
    var best = mid;
    for (var i = 0; i < 9; i++) {
        let o = vec2<i32>(i % 3, i / 3) - 1;
        if (i == 4) { continue; }
        let q = clamp(p + o * step, vec2<i32>(0), n - 1);
        let h = max(textureLoad(src, q, 0, 0).r, level);
        if (h >= best) { continue; }
        let m = (h - level) * tall;
        // Soft and hard beds in turn, of unequal thickness.
        let y = (m + dip) / 23.0 + 0.18 * sin((m + dip) * 0.11);
        let b = floor(y);
        let r = fract(sin(b * 12.9898 + 4.1) * 43758.547);
        let soft = smoothstep(0.30, 0.22, y - b) * smoothstep(0.0, 0.05, y - b) * smoothstep(0.25, 0.6, r) * soft_seen;
        let slope = mix(mix(wall, min(wall, 0.55), soft * 0.7), above, smoothstep(brow * 0.75, brow * 1.25, m));
        let run = length(vec2f(o)) * f32(step) * texel;
        best = min(best, h + slope * run / tall);
    }
    textureStore(dst, p, 0, vec4f(best, 0.0, 0.0, 1.0));
}
