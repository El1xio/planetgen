// What the ground is made of, from the tiles of looks.rs: turf, soil, rock, sand, dead leaves,
// scree and snow, each where the fields say, the higher grain of one showing through the other
// where they meet. Colours stay those of the world: a tile only says where it is lighter, where
// darker, and which way it leans.

const TURF: i32 = 0;
const SOIL: i32 = 1;
const ROCK: i32 = 2;
const SAND: i32 = 3;
const LITTER: i32 = 4;
const SCREE: i32 = 5;
const SNOW: i32 = 6;
const PATCHES: i32 = 8;

struct Matter { tone: f32, high: f32, g: vec3f }

// Which way the ground is looked at to lay a tile on it: along each axis of the lattice.
fn facings(n: vec3f) -> vec3f {
    let w = pow(abs(to_fixed(n)), vec3f(6.0));
    let k = w / (w.x + w.y + w.z);
    return k * step(vec3f(0.06), k);
}

// The tile `m`, `side` metres across, heights of `deep` metres, at the lattice point p; dx, dy: how
// far the next pixels are on it.
fn matter(m: i32, p: vec3f, w: vec3f, side: f32, deep: f32, dx: vec3f, dy: vec3f) -> Matter {
    var c = vec2f(0.0);
    var g = vec3f(0.0);
    let q = p / side;
    let ax = dx / side;
    let ay = dy / side;
    if (w.x > 0.0) { let s = textureSampleGrad(looks, soft, q.zy, m, ax.zy, ay.zy); c += s.rg * w.x; g += vec3f(0.0, s.a - 0.5, s.b - 0.5) * w.x; }
    if (w.y > 0.0) { let s = textureSampleGrad(looks, soft, q.xz, m, ax.xz, ay.xz); c += s.rg * w.y; g += vec3f(s.b - 0.5, 0.0, s.a - 0.5) * w.y; }
    if (w.z > 0.0) { let s = textureSampleGrad(looks, soft, q.xy, m, ax.xy, ay.xy); c += s.rg * w.z; g += vec3f(s.b - 0.5, s.a - 0.5, 0.0) * w.z; }
    let k = max(w.x + w.y + w.z, 1e-3);
    // Around the tile's own mean: from afar it says nothing.
    let mean = textureSampleLevel(looks, soft, vec2f(0.5), m, 10.0).rg;
    return Matter(c.x / k / max(mean.x, 0.05), c.y / k - mean.y, g / k * 128.0 * deep / side);
}

// Twice, at two sizes: no eye finds the seam of the small one under the drawing of the large.
fn matter2(m: i32, p: vec3f, w: vec3f, side: f32, deep: f32, wide: f32, dx: vec3f, dy: vec3f, fp: f32) -> Matter {
    var b: Matter;
    if (m == TURF || m == LITTER || m == SOIL) {
        // (Blades fifty metres long would be no grass: hummocks, and where it grows thick.)
        b = matter(PATCHES, p + 37.7, w, side * wide, 0.0, dx, dy);
        b = Matter(0.30 + 0.70 * b.tone, b.high * 0.7, vec3f(0.0));
    } else { b = matter(m, p + 37.7, w, side * wide, deep * wide * 0.55, dx, dy); }
    // (Nor, from far above, that of the large one.)
    let far_ = smoothstep(side * wide * 0.055, side * wide * 0.014, fp);
    b = Matter(mix(1.0, b.tone, far_), b.high * far_, b.g * far_);
    let show = smoothstep(side * 0.12, side * 0.04, fp);
    if (show <= 0.0) { return b; }
    let a = matter(m, p, w, side, deep, dx, dy);
    return Matter(mix(b.tone, a.tone * mix(1.0, b.tone, 0.55), show), mix(b.high, a.high + 0.4 * b.high, show), b.g * mix(1.0, 0.7, show) + a.g * show);
}

struct Dressed { alb: vec3f, g: vec3f, open: f32, turf: f32 }

// The ground of colour `alb` at p, normal n: `cover` woods, grass, sand, bare rock; `cliff`: how much
// of it is a wall; `far_wood`: hidden by the canopy.
fn dressed(alb: vec3f, p: vec3f, n: vec3f, cover: vec4f, slope: f32, cliff: f32, snow: f32, dx: vec3f, dy: vec3f, fp: f32) -> Dressed {
    let w = facings(n);
    // Broad patches: no meadow is of one green, no slope of one stone.
    let wide = textureSampleGrad(looks, soft, vec2f(p.x + 0.37 * p.y, p.z - 0.41 * p.y) / 2048.0, PATCHES, (dx.xz + 0.4 * dx.yy) / 2048.0, (dy.xz + 0.4 * dy.yy) / 2048.0);
    let small = textureSampleGrad(looks, soft, vec2f(p.x - 0.31 * p.y, p.z + 0.43 * p.y) / 256.0, PATCHES, (dx.xz + 0.4 * dx.yy) / 256.0, (dy.xz + 0.4 * dy.yy) / 256.0);
    let on_w = smoothstep(40.0, 12.0, fp);
    let on_s = 0.6 * smoothstep(9.0, 2.5, fp);
    let patches = on_w * (wide.r - 0.5) + on_s * (small.r - 0.5);
    let hue = on_w * (wide.a - 0.5) + on_s * (small.a - 0.5);

    let stone = clamp(max(cliff, smoothstep(0.45, 0.9, cover.w + 0.5 * patches)), 0.0, 1.0);
    let loose = (1.0 - stone) * clamp(smoothstep(0.42, 0.80, slope + 0.4 * patches) * 0.8 + smoothstep(0.15, 0.5, cover.w + 0.6 * patches) * 0.75, 0.0, 1.0);
    let sand = (1.0 - stone) * cover.z;
    let leaves = (1.0 - stone) * smoothstep(0.25, 0.6, cover.x);
    let grass = (1.0 - stone) * (1.0 - leaves) * smoothstep(0.10, 0.45, cover.y + 0.7 * patches);
    var k = array<f32, 6>(grass, (1.0 - stone) * (0.30 + 0.5 * smoothstep(0.0, 0.3, -patches)) * (1.0 - 0.8 * sand), stone * 1.2, sand * 1.1, leaves * 0.9, loose);
    var top = 0.0;
    var got: array<Matter, 6>;
    let side = array<f32, 6>(16.0, 16.0, 32.0, 16.0, 16.0, 16.0);
    let deep = array<f32, 6>(0.42, 0.34, 1.9, 0.18, 0.20, 0.75);
    let more = array<f32, 6>(32.0, 32.0, 8.0, 16.0, 32.0, 8.0);
    for (var i = 0; i < 6; i++) {
        if (k[i] < 0.04) { k[i] = 0.0; continue; }
        got[i] = matter2(i, p, w, side[i], deep[i], more[i], dx, dy, fp);
        k[i] += got[i].high * 0.9;
        top = max(top, k[i]);
    }
    var sum = 0.0;
    var col = vec3f(0.0);
    var g = vec3f(0.0);
    var high = 0.0;
    for (var i = 0; i < 6; i++) {
        let s = max(k[i] - top + 0.22, 0.0) * step(1e-4, k[i]);
        if (s <= 0.0) { continue; }
        let m = got[i];
        var c = alb;
        let t = m.tone;
        switch i {
            // Green shoots below, bleached tips.
            case 0: { c = alb * mix(vec3f(0.68, 0.72, 0.54), vec3f(1.38, 1.24, 1.05), clamp(t * 0.62 - 0.10, 0.0, 1.0)) * (0.35 + 0.65 * t); }
            case 1: { c = mix(alb, vec3f(dot(alb, vec3f(0.42, 0.42, 0.16))) * vec3f(1.12, 0.95, 0.78), 0.40) * (0.15 + 0.85 * t); }
            case 2: { c = alb * mix(vec3f(0.92, 0.96, 1.04), vec3f(1.06, 1.0, 0.92), clamp(t - 0.5, 0.0, 1.0)) * (0.05 + 0.95 * t); }
            case 4: { c = mix(alb, vec3f(0.115, 0.075, 0.042), 0.35) * mix(vec3f(0.75, 0.85, 0.75), vec3f(1.45, 1.15, 0.80), clamp(t * 0.7 - 0.2, 0.0, 1.0)) * t; }
            case 5: { c = mix(alb, G.rock.rgb, 0.45) * (0.10 + 0.90 * t); }
            default: { c = alb * t; }
        }
        col += c * s;
        g += m.g * s;
        high += m.high * s;
        sum += s;
    }
    col /= max(sum, 1e-4);
    g /= max(sum, 1e-4);
    high /= max(sum, 1e-4);
    if (sum <= 0.0) { col = alb; }
    col *= 1.0 + 0.62 * patches * (1.0 - 0.4 * stone);
    col *= mix(vec3f(1.0), vec3f(1.22, 1.03, 0.74), clamp(hue * 1.1, -0.5, 0.6) * (1.0 - stone) * (1.0 - 0.7 * sand));
    var o = Dressed(max(col, vec3f(0.0)), g, clamp(1.0 + high * 0.75, 0.45, 1.12), grass * (1.0 - snow));
    if (snow > 0.02) {
        let m = matter2(SNOW, p, w, 32.0, 0.55, 8.0, dx, dy, fp);
        // It fills the hollows first.
        let on = smoothstep(0.0, 0.35, snow - 0.5 + (0.5 - high) * 0.5 * (1.0 - snow) + 0.30 * m.high) * step(0.02, snow);
        // (Where it covers all, `alb` is its colour already: that of the world, snow_tone.)
        let white = mix(vec3f(0.80, 0.84, 0.90), alb, smoothstep(0.45, 0.92, snow));
        o.alb = mix(o.alb, white * mix(1.0, m.tone, 0.45), max(on, snow * snow));
        o.g = mix(o.g, m.g, max(on, snow * snow));
        o.open = mix(o.open, 1.0, on);
    }
    return o;
}
