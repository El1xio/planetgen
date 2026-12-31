// The city drawn from straight above on the sheets of its map (town/map.rs): the roofs of a quarter,
// or its great lines alone, in the colours they have in full light.

struct Quarter {
    // From its plane to the sheet, (a . (1, x, z)) / (c . (1, x, z)); a.w: metres a texel.
    a: vec4f,
    b: vec4f,
    c: vec4f,
    // Its colours; rock.w: the style it is built in.
    rock: vec4f,
    beach: vec4f,
    trop: vec4f,
    // What the quarter is tinted (plan::tint); w: how much of it roofs cover.
    tint: vec4f,
}
@group(0) @binding(0) var<uniform> Q: Quarter;

struct Out {
    @builtin(position) pos: vec4f,
    @location(0) p: vec2f,
    @location(1) @interpolate(flat) half: f32,
    @location(2) @interpolate(flat) colour: vec3f,
    @location(3) @interpolate(flat) high: f32,
}
struct Both { @location(0) colour: vec4f, @location(1) high: vec4f }

fn on_sheet(p: vec2f) -> vec4f {
    let v = vec3f(1.0, p);
    return vec4f(dot(Q.a.xyz, v), dot(Q.b.xyz, v), 0.0, dot(Q.c.xyz, v));
}

const CORNER: array<vec2f, 6> = array<vec2f, 6>(vec2f(-1.0, -1.0), vec2f(1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, -1.0), vec2f(1.0, 1.0), vec2f(-1.0, 1.0));

fn height_code(tall: f32) -> f32 { return sqrt(clamp(tall / 2600.0, 0.0, 1.0)); }

@vertex
fn vs_roof(@builtin(vertex_index) k: u32, @location(0) at: vec2f, @location(1) size: u32, @location(2) own_: u32, @location(3) zone: vec2f, @location(4) tall: f32) -> Out {
    let half = f32(size & 0xffffu) * 0.05;
    let turn = f32(size >> 16u) * 6.2831853 / 65536.0;
    let c = vec2f(cos(turn), sin(turn));
    // (Wider by half a texel: its edge fades out over one.)
    let p = CORNER[k] * (half + 0.5 * Q.a.w);
    let kind = own_ >> 24u;
    let r = dice(own_ & 0x3ffffu);
    var o: Out;
    o.pos = on_sheet(at + c * p.x + vec2f(-c.y, c.x) * p.y);
    o.p = p;
    // (Towers narrow towards their top.)
    o.half = half * select(1.0, 0.72, kind > 3u && kind != 20u && kind != 11u && kind != 12u && kind != 13u && (kind < 24u || kind > 35u) && (kind < 50u || kind > 55u) && (kind < 60u || kind > 75u) && kind != 88u && (kind < 95u || kind > 98u) && (kind < 115u || kind > 118u));
    o.colour = traded(roof_of(tone_of(vec2f(fract(zone.x), zone.y), r), r.zw), i32(zone.x));
    if (kind == 20u) { o.colour = mix(o.colour, vec3f(0.30, 0.255, 0.20), 0.45) * 0.62; }
    o.colour *= Q.tint.rgb;
    o.high = height_code(tall);
    return o;
}

@fragment
fn fs_roof(i: Out) -> Both {
    let e = (vec2f(i.half) - abs(i.p)) / Q.a.w + 0.5;
    let cover = clamp(e.x, 0.0, 1.0) * clamp(e.y, 0.0, 1.0);
    return Both(vec4f(i.colour, cover), vec4f(i.high, 0.0, 0.0, cover));
}

struct Line { @builtin(position) pos: vec4f, @location(0) tone: vec2f, @location(1) p: vec2f, @location(2) @interpolate(flat) mean: vec3f }

@vertex
fn vs_stroke(@location(0) at: vec2f, @location(1) tone: vec2f) -> Line { let t = max(tone, vec2f(0.0)); return Line(on_sheet(at), tone, at, spread(roofs_of(vec2f(fract(t.x), t.y)), i32(t.x)) * Q.tint.rgb); }

@fragment
fn fs_stroke(i: Line) -> Both {
    let floor_ = between_houses();
    if (i.tone.x < -1.5) {
        // An avenue: its edges fade out over a texel, and one thinner than that is but a shade.
        let half = (-2.0 - i.tone.x) * 1000.0;
        let cover = clamp((half - abs(i.tone.y)) / Q.a.w + 0.5, 0.0, 1.0) * min(2.0 * half / Q.a.w, 1.0);
        return Both(vec4f(floor_, cover), vec4f(0.0, 0.0, 0.0, cover));
    }
    if (i.tone.x < 0.0) { return Both(vec4f(dark() * 0.10, 1.0), vec4f(0.0, 0.0, 0.0, 1.0)); }
    // (Its roofs cover some two thirds of a district.)
    // (As uneven as they are: here a street, there a great roof.)
    let c = vec2i(floor(i.p / 118.0));
    let r = dice(u32(c.x + 4000) * 8191u + u32(c.y + 4000));
    let cover = Q.tint.w + 0.30 * (r.x - 0.5) - 0.45 * step(0.94, r.y) + 0.027;
    return Both(vec4f(mix(floor_, i.mean, cover) * (0.90 + 0.20 * r.z), 1.0), vec4f(height_code(80.0) * cover, 0.0, 0.0, 1.0));
}

// ---------------------------------------------------------------- smaller and smaller

@group(0) @binding(1) var from_: texture_2d<f32>;
@group(0) @binding(2) var soft: sampler;

@vertex
fn vs_all(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
    return vec4f(vec2f(f32((i << 1u) & 2u), f32(i & 2u)) * 2.0 - 1.0, 0.0, 1.0);
}
@fragment
fn fs_shrink(@builtin(position) pos: vec4f) -> @location(0) vec4f {
    return textureSampleLevel(from_, soft, pos.xy * 2.0 / vec2f(textureDimensions(from_)), 0.0);
}
