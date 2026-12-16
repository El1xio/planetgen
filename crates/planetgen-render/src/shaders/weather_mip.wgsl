// One mip level of the baked weather cube from the level above: a bilinear read at the
// centre of each texel averages the 2x2 texels above it.

@group(0) @binding(0) var src: texture_2d_array<f32>;
@group(0) @binding(1) var smp: sampler;

struct MipOut {
    @builtin(position) pos: vec4f,
    @location(0) uv: vec2f,
    @location(1) @interpolate(flat) face: u32,
}

@vertex
fn vs_mip(@builtin(vertex_index) i: u32, @builtin(instance_index) face: u32) -> MipOut {
    let p = vec2f(f32((i << 1u) & 2u), f32(i & 2u));
    var out: MipOut;
    out.pos = vec4f(p * 2.0 - 1.0, 0.0, 1.0);
    out.uv = vec2f(p.x, 1.0 - p.y);
    out.face = face;
    return out;
}

@fragment
fn fs_mip(in: MipOut) -> @location(0) vec4f {
    return textureSampleLevel(src, smp, in.uv, i32(in.face), 0.0);
}
