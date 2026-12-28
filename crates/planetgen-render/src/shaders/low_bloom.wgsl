// What spreads of the brightest lights of a city, in the lens and in the eye: the picture shrunk
// again and again, then put back together (finish_city.rs).

@group(0) @binding(0) var source: texture_2d<f32>;
@group(0) @binding(1) var over: texture_2d<f32>;
@group(0) @binding(2) var smooth_: sampler;
@group(0) @binding(3) var out_: texture_storage_2d<rgba16float, write>;

fn level(c: vec3f) -> f32 { return 1.0 / (1.0 + max(c.r, max(c.g, c.b))); }

fn at(uv: vec2f) -> vec3f { return textureSampleLevel(source, smooth_, uv, 0.0).rgb; }

// Thirteen reads, after J. Jimenez: nothing flickers from one size to the next.
fn smaller(id: vec2u, first: bool) -> vec3f {
    let size = vec2f(textureDimensions(source));
    let uv = (vec2f(id) + 0.5) / vec2f(textureDimensions(out_));
    let t = 1.0 / size;
    let a = at(uv + t * vec2f(-2.0, -2.0)); let b = at(uv + t * vec2f(0.0, -2.0)); let c = at(uv + t * vec2f(2.0, -2.0));
    let d = at(uv + t * vec2f(-2.0, 0.0)); let e = at(uv); let f = at(uv + t * vec2f(2.0, 0.0));
    let g = at(uv + t * vec2f(-2.0, 2.0)); let h = at(uv + t * vec2f(0.0, 2.0)); let i = at(uv + t * vec2f(2.0, 2.0));
    let j = at(uv + t * vec2f(-1.0, -1.0)); let k = at(uv + t * vec2f(1.0, -1.0)); let l = at(uv + t * vec2f(-1.0, 1.0)); let m = at(uv + t * vec2f(1.0, 1.0));
    let g0 = (j + k + l + m) * 0.25;
    let g1 = (a + b + d + e) * 0.25;
    let g2 = (b + c + e + f) * 0.25;
    let g3 = (d + e + g + h) * 0.25;
    let g4 = (e + f + h + i) * 0.25;
    if (!first) { return g0 * 0.5 + (g1 + g2 + g3 + g4) * 0.125; }
    // (A lone spark counts for little.)
    let w = vec4f(level(g1), level(g2), level(g3), level(g4)) * 0.125;
    let w0 = level(g0) * 0.5;
    return (g0 * w0 + g1 * w.x + g2 * w.y + g3 * w.z + g4 * w.w) / (w0 + dot(w, vec4f(1.0)));
}

@compute @workgroup_size(8, 8)
fn first(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_))) { return; }
    textureStore(out_, id.xy, vec4f(smaller(id.xy, true), 1.0));
}
@compute @workgroup_size(8, 8)
fn down(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_))) { return; }
    textureStore(out_, id.xy, vec4f(smaller(id.xy, false), 1.0));
}

// `source`: the smaller one, already put together; `over`: this size's own.
@compute @workgroup_size(8, 8)
fn up(@builtin(global_invocation_id) id: vec3u) {
    if (any(id.xy >= textureDimensions(out_))) { return; }
    let uv = (vec2f(id.xy) + 0.5) / vec2f(textureDimensions(out_));
    let t = 1.0 / vec2f(textureDimensions(source));
    var s = at(uv) * 4.0;
    s += (at(uv + t * vec2f(1.0, 0.0)) + at(uv - t * vec2f(1.0, 0.0)) + at(uv + t * vec2f(0.0, 1.0)) + at(uv - t * vec2f(0.0, 1.0))) * 2.0;
    s += at(uv + t) + at(uv - t) + at(uv + t * vec2f(1.0, -1.0)) + at(uv + t * vec2f(-1.0, 1.0));
    textureStore(out_, id.xy, vec4f(mix(textureLoad(over, id.xy, 0).rgb, s / 16.0, 0.62), 1.0));
}
