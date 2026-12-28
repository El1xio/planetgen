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

// (As in ground_city_sow.wgsl.)
fn dice(s: u32) -> vec4f {
    var v = vec4u(s, s ^ 0x9E3779B9u, s * 1664525u, s + 77u) * 1664525u + 1013904223u;
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    v ^= v >> vec4u(16u);
    v.x += v.y * v.w; v.y += v.z * v.x; v.z += v.x * v.y; v.w += v.y * v.z;
    return vec4f(v >> vec4u(8u)) / 16777216.0;
}
fn tone_of(zone: vec2f, r: vec4f) -> vec3f {
    if (Q.rock.w > 1.5) { return vec3f(zone, r.y); }
    let c = mix(Q.rock.rgb, Q.beach.rgb, clamp(0.06 + 0.34 * zone.x * zone.x + 0.22 * r.x * r.x * r.x, 0.0, 1.0));
    return mix(c, Q.trop.rgb, 0.16 * zone.y * zone.y) * (0.84 + 0.30 * r.y);
}
fn dark() -> vec3f { return mix(Q.beach.rgb, vec3f(dot(Q.beach.rgb, vec3f(0.33))), 0.3); }

// A roof as `made_of` (ground_city_tones.wgsl) has it, less what dirt and shade take of it.
fn city_stone(c: vec3f) -> vec3f {
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let loud = (max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b))) / max(g, 1e-3);
    return mix(c, g * vec3f(1.06, 1.0, 0.90), smoothstep(0.35, 1.3, loud) * 0.75);
}
// (Of the yards: their decks, steel, pale plates, a share of ochre.)
fn yards_roof(own: vec2f, zone: vec2f) -> vec3f {
    let plate = yards_plate(vec3f(0.115, 0.104, 0.092), vec3f(0.262, 0.234, 0.198), own, zone);
    return mix(plate, yards_deck(own, zone), 0.38 + 0.25 * (fract(own.x * 21.3) - 0.5)) * 0.90 + vec3f(0.022, 0.010, 0.001);
}
// (Of the carried cities: their stained roofs, paving, the pale tops of parapets.)
fn carried_roof(own: vec2f) -> vec3f {
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let c = mix(vec3f(0.236, 0.236, 0.232), vec3f(0.268, 0.252, 0.222), h);
    return c * (0.80 + 0.36 * fract(own.x * 3.31));
}
fn roof_of(tone: vec3f, own: vec2f) -> vec3f {
    if (Q.rock.w > 0.5 && Q.rock.w < 1.5) { return carried_roof(own); }
    if (Q.rock.w > 1.5 && Q.rock.w < 2.5) { return racks_roof(own, tone.xy) * 0.95; }
    if (Q.rock.w > 8.5) { return steel_roof(own, tone.xy); }
    if (Q.rock.w > 7.5) {
        return planted(shells_roof(own, tone.xy) * 0.95, own);
    }
    if (Q.rock.w > 6.5) { return mix(panes_roof(own, tone.xy) * 0.92, Q.rock.rgb, 0.35); }
    if (Q.rock.w > 2.5) { return yards_roof(own, tone.xy); }
    let c = city_stone(tone);
    let g = dot(c, vec3f(0.30, 0.55, 0.15));
    let h = fract(own.x * 7.7 + own.y * 3.1);
    var stone = c * vec3f(1.10, 1.11, 1.12);
    if (h > 0.46) { stone = c * vec3f(1.04, 0.92, 0.74); }
    if (h > 0.58) { stone = mix(c, vec3f(g), 0.75) * vec3f(0.60, 0.67, 0.76); }
    if (h > 0.86) { stone = mix(c, vec3f(g), 0.80) * vec3f(0.27, 0.29, 0.325); }
    if (h < 0.02) { stone = c * vec3f(1.34, 1.34, 1.33); }
    stone *= 0.84 + 0.34 * fract(own.x * 3.31);
    let plate = mix(vec3f(g), c, 0.35) * vec3f(0.62, 0.68, 0.76);
    let roof = mix(mix(stone, c * 0.92, 0.35), plate * 0.86, step(0.45, fract(own.y * 12.7 + own.x)) * 0.80);
    return roof * select(1.0, 0.50, fract(own.x * 21.3) > 0.90) * 0.86;
}
// The mean of the roofs of a district.
fn roofs_of(zone: vec2f) -> vec3f {
    let tone = tone_of(zone, vec4f(0.63, 0.5, 0.0, 0.0));
    var sum = vec3f(0.0);
    for (var k = 0u; k < 24u; k++) { sum += roof_of(tone, dice(k * 7919u + 5u).xy); }
    return sum / 24.0;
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
    let kind = own_ >> 26u;
    let r = dice(own_ & 0xfffffu);
    var o: Out;
    o.pos = on_sheet(at + c * p.x + vec2f(-c.y, c.x) * p.y);
    o.p = p;
    // (Towers narrow towards their top.)
    o.half = half * select(1.0, 0.72, kind > 3u && kind != 20u && kind != 11u && kind != 12u && kind != 13u && (kind < 24u || kind > 35u));
    o.colour = roof_of(tone_of(zone, r), r.zw);
    if (kind == 20u) { o.colour = mix(o.colour, vec3f(0.30, 0.255, 0.20), 0.45) * 0.62; }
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
fn vs_stroke(@location(0) at: vec2f, @location(1) tone: vec2f) -> Line { return Line(on_sheet(at), tone, at, roofs_of(max(tone, vec2f(0.0)))); }

@fragment
fn fs_stroke(i: Line) -> Both {
    let floor_ = dark() * 0.10;
    if (i.tone.x < -1.5) {
        // An avenue: its edges fade out over a texel, and one thinner than that is but a shade.
        let half = (-2.0 - i.tone.x) * 1000.0;
        let cover = clamp((half - abs(i.tone.y)) / Q.a.w + 0.5, 0.0, 1.0) * min(2.0 * half / Q.a.w, 1.0);
        return Both(vec4f(floor_, cover), vec4f(0.0, 0.0, 0.0, cover));
    }
    if (i.tone.x < 0.0) { return Both(vec4f(floor_, 1.0), vec4f(0.0, 0.0, 0.0, 1.0)); }
    // (Its roofs cover three quarters of a district.)
    // (As uneven as they are: here a street, there a great roof.)
    let c = vec2i(floor(i.p / 118.0));
    let r = dice(u32(c.x + 4000) * 8191u + u32(c.y + 4000));
    let cover = 0.72 + 0.30 * (r.x - 0.5) - 0.45 * step(0.94, r.y) + 0.027;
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
