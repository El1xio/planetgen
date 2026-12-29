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

// Sizes, metres: side of a tile for what the matter is made of, and how high that stands; then
// for the lie of it.
var<private> FINE: array<f32, 7> = array<f32, 7>(2.0, 2.0, 4.0, 4.0, 2.0, 4.0, 8.0);
var<private> FINE_DEEP: array<f32, 7> = array<f32, 7>(0.070, 0.170, 0.26, 0.075, 0.090, 0.32, 0.42);
var<private> WIDE: array<f32, 7> = array<f32, 7>(16.0, 16.0, 32.0, 64.0, 16.0, 32.0, 64.0);
var<private> WIDE_DEEP: array<f32, 7> = array<f32, 7>(0.30, 0.20, 2.2, 0.50, 0.25, 1.1, 1.1);

// Where the point is, to a fraction of a millimetre: the lattice brought back every 1024 m.
const NEAR_PERIOD: f32 = 1024.0;
var<private> laid_at: vec3f;
fn lay_matter(rel: vec3f) { laid_at = G.base.xyz - floor(G.base.xyz / NEAR_PERIOD) * NEAR_PERIOD + to_fixed(rel); }

// Which way the ground is looked at to lay a tile on it: along one axis of the lattice, in patches
// where it leans as much to two of them: two tiles mixed all over make mush.
fn facings(n: vec3f) -> vec3f {
    let shift = noised(laid_at / 32.0, 32).yzw;
    let w = pow(abs(to_fixed(n)) * (1.0 + 0.10 * clamp(shift, vec3f(-1.5), vec3f(1.5))), vec3f(22.0));
    let k = w / max(w.x + w.y + w.z, 1e-20);
    return k * step(vec3f(0.06), k);
}

// How far its pieces may be turned.
fn turns(m: i32) -> f32 { return select(1.0, 0.06, m == SAND || m == SNOW); }

// The tile `m`, `side` metres across (a power of two), heights of `deep` metres; dx, dy: how far the
// next pixels are.
fn matter(m: i32, w: vec3f, side: f32, deep: f32, dx: vec3f, dy: vec3f) -> Matter {
    var c = vec2f(0.0);
    var g = vec3f(0.0);
    let q = laid_at / side;
    let ax = dx / side;
    let ay = dy / side;
    let n = i32(NEAR_PERIOD * 2.0 / side);
    let t = turns(m);
    if (w.x > 0.0) { let s = pieces(m, q.zy, ax.zy, ay.zy, n, t); c += s.rg * w.x; g += vec3f(0.0, s.a, s.b) * w.x; }
    if (w.y > 0.0) { let s = pieces(m, q.xz, ax.xz, ay.xz, n, t); c += s.rg * w.y; g += vec3f(s.b, 0.0, s.a) * w.y; }
    if (w.z > 0.0) { let s = pieces(m, q.xy, ax.xy, ay.xy, n, t); c += s.rg * w.z; g += vec3f(s.b, s.a, 0.0) * w.z; }
    let k = max(w.x + w.y + w.z, 1e-3);
    // Around the tile's own mean: from afar it says nothing.
    let mean = textureSampleLevel(looks, soft, vec2f(0.5), m, 10.0).rg;
    // (No steeper than a face can stand: the edge of a step would shine as a thread.)
    g *= 128.0 * deep / side / k;
    g /= sqrt(1.0 + dot(g, g) * select(0.22, 0.60, m == ROCK));
    return Matter(c.x / k / max(mean.x, 0.05), c.y / k - mean.y, g);
}

// A matter at the sizes it has: what it is made of (blades, crumbs, stones), which shows from a few
// steps away; and the lie of it, tussocks or blocks, from higher up. Between the two sizes nothing
// is drawn that is not there: grass from a hundred metres up is smooth.
// (The lie of turf, soil and dead leaves is one and the same: looked up once.)
var<private> lie: Matter;
var<private> lie_known: bool = false;

// How much of the fine tile there is to see. (Snow is smooth sooner.)
fn shows_from(m: i32, fp: f32) -> f32 {
    let s = FINE[m] * select(1.7, 0.45, m == SNOW);
    return smoothstep(s * 0.030, s * 0.006, fp);
}

fn matter2(m: i32, w: vec3f, dx: vec3f, dy: vec3f, fp: f32) -> Matter {
    // (Rock, sand and snow look like themselves from further away too.)
    let self_ = m == ROCK || m == SAND || m == SNOW;
    let side = FINE[m];
    let big = WIDE[m];
    var o = Matter(1.0, 0.0, vec3f(0.0));
    let far_ = smoothstep(big * 0.050, big * 0.012, fp);
    if (far_ > 0.0) {
        // (Scree lies over the spurs of the rock.)
        let as_ = select(select(PATCHES, m, self_), ROCK, m == SCREE);
        var b: Matter;
        if (as_ == PATCHES) {
            if (!lie_known) { lie = matter(PATCHES, w, 16.0, 0.0, dx, dy); lie_known = true; }
            b = lie;
        } else { b = matter(as_, w, big, WIDE_DEEP[m], dx, dy); }
        o = Matter(mix(1.0, select(0.45 + 0.55 * b.tone, b.tone, as_ != PATCHES), far_), b.high * far_ * select(0.6, select(1.0, 0.6, as_ == ROCK), self_), b.g * far_);
    }
    let show = shows_from(m, fp);
    if (show > 0.0) {
        let a = matter(m, w, side, FINE_DEEP[m], dx, dy);
        o = Matter(o.tone * mix(1.0, a.tone, show), o.high + a.high * show, o.g * mix(1.0, 0.8, show) + a.g * show);
    }
    return o;
}

// ---------------------------------------------------------------- depth

// Where the ground is seen from, and lit from (lattice, unit): none, and it is laid flat.
var<private> seen_from: vec3f = vec3f(0.0);
var<private> lit_from: vec3f = vec3f(0.0);
// How wet the ground is here: 0 dry, 1 soaked.
var<private> damp: f32 = 0.0;
// Whether the sun gets here at all: no need to look for it down each hollow, else.
var<private> sunlit: bool = true;
// How much of the depth to draw: less in the dark of the woods.
var<private> delve: f32 = 1.0;
fn look_along(v: vec3f, wet: f32) {
    seen_from = to_fixed(v);
    lit_from = to_fixed(G.sun.xyz);
    damp = wet;
}

// The height of a tile alone, of the piece that rules there (`pieces`): one read.
fn high_at(m: i32, uv: vec2f, lod: f32, n: i32, turn: f32) -> f32 {
    let q = uv * 2.0;
    let c = floor(q);
    let f = q - c;
    let low = f.x + f.y < 1.0;
    let w = select(vec3f(f.x + f.y - 1.0, 1.0 - f.y, 1.0 - f.x), vec3f(1.0 - f.x - f.y, f.x, f.y), low);
    var o = select(vec2<i32>(1, 1), vec2<i32>(0, 0), low);
    if (w.y > w.x && w.y >= w.z) { o = vec2<i32>(1, 0); } else if (w.z > w.x) { o = vec2<i32>(0, 1); }
    let i = vec2<i32>(c) + o;
    let h = hash_hex(i, n, u32(m));
    let a = (h.z - 0.5) * 6.2831853 * turn;
    let r = vec2f(cos(a), sin(a));
    let at = uv - vec2f(i) * 0.5;
    return textureSampleLevel(looks, soft, vec2f(r.x * at.x - r.y * at.y, r.y * at.x + r.x * at.y) + h.xy, m, lod).g;
}

struct Depth { m: i32, axis: i32, mean: f32, fine: f32, wide: f32, lod: f32, lod_wide: f32 }

// Height of the matter at a point of the lattice, metres over its mean.
fn depth_at(d: Depth, p: vec3f) -> f32 {
    let q = select(select(p.xy, p.xz, d.axis == 1), p.zy, d.axis == 0);
    var h = 0.0;
    let side = FINE[d.m];
    if (d.fine > 0.0) { h += (high_at(d.m, q / side, d.lod, i32(NEAR_PERIOD * 2.0 / side), turns(d.m)) - d.mean) * d.fine; }
    let big = WIDE[d.m];
    if (d.wide > 0.0) { h += (high_at(d.m, q / big, d.lod_wide, i32(NEAR_PERIOD * 2.0 / big), turns(d.m)) - d.mean) * d.wide; }
    return h;
}

// Down the line of sight into the matter `m`: moves `laid_at` to what is really seen there, the top
// of a stone or the bottom of a crack. Gives back how much of the sun gets there past what stands
// around.
fn sink(m: i32, w: vec3f, n: vec3f, cliff: f32, much: f32, fp: f32) -> f32 {
    if (dot(seen_from, seen_from) < 0.5) { return 1.0; }
    let side = FINE[m];
    let big = WIDE[m];
    let nn = to_fixed(n);
    let facing = dot(seen_from, nn);
    // (At a grazing angle what is displaced would only smear.)
    let c = max(facing, 0.22);
    var d: Depth;
    d.m = m;
    d.axis = select(select(2, 1, w.y >= w.x && w.y >= w.z), 0, w.x > w.y && w.x >= w.z);
    d.fine = FINE_DEEP[m] * shows_from(m, fp) * smoothstep(2.5, 7.0, FINE_DEEP[m] / fp);
    d.fine *= much * smoothstep(0.03, 0.28, facing);
    d.wide = 0.0;
    if (m == ROCK || m == SNOW) { d.wide = WIDE_DEEP[m] * mix(0.07, 0.9, cliff) * smoothstep(4.0, 12.0, WIDE_DEEP[m] / fp) * smoothstep(0.60, 0.25, fp) * much * smoothstep(0.03, 0.28, facing); }
    if (d.fine + d.wide <= 0.0) { return 1.0; }
    d.mean = textureSampleLevel(looks, soft, vec2f(0.5), m, 10.0).g;
    // (A little softer than what is drawn.)
    d.lod = max(log2(fp / side * 1024.0) + 1.0, 1.0);
    d.lod_wide = max(log2(fp / big * 1024.0) + 1.0, 1.0);
    let top = 0.50 * (d.fine + d.wide);
    let start = laid_at;
    let along = seen_from / c - nn;
    let jit = turned / 6.2831853;
    let steps = i32(mix(24.0, 10.0, c));
    let dh = 2.0 * top / f32(steps);
    var h = top - jit * dh;
    var over = h - depth_at(d, start + along * h);
    if (over > 0.0) {
        for (var i = 0; i < steps; i++) {
            let h1 = h - dh;
            let o1 = h1 - depth_at(d, start + along * h1);
            if (o1 <= 0.0) {
                // (Twice brought nearer, or what is thinner than a step would smear.)
                let m = mix(h, h1, over / max(over - o1, 1e-6));
                let om = m - depth_at(d, start + along * m);
                h = select(mix(m, h1, om / max(om - o1, 1e-6)), mix(h, m, over / max(over - om, 1e-6)), om <= 0.0);
                break;
            }
            h = h1;
            over = o1;
        }
    }
    laid_at = start + along * h;
    // The way to the sun.
    let cs = dot(lit_from, nn);
    if (cs < 0.02 || !sunlit) { return 1.0; }
    let to_sun = lit_from / max(cs, 0.14) - nn;
    let room = max(top - h, 0.0);
    let floor_ = depth_at(d, laid_at);
    var shut = 0.0;
    for (var i = 0; i < 5; i++) {
        let s = (f32(i) + 0.25 + jit) / 5.0;
        let t = room * s * s;
        let o = depth_at(d, laid_at + to_sun * t) - floor_ - t;
        shut = max(shut, o / (0.35 * t + 0.05 * top));
    }
    return 1.0 - 0.92 * smoothstep(0.05, 0.9, shut);
}

// ---------------------------------------------------------------- shine

// How rough each matter is, dry.
var<private> ROUGH: array<f32, 7> = array<f32, 7>(0.78, 0.92, 0.66, 0.84, 0.74, 0.70, 0.62);

// What a rough surface sends back of the sun (GGX), without its colour. `f0`: seen straight on.
fn sun_shine(n: vec3f, v: vec3f, l: vec3f, rough: f32, f0: f32) -> f32 {
    let nl = max(dot(n, l), 0.0);
    if (nl <= 0.0) { return 0.0; }
    let nv = max(dot(n, v), 0.12);
    let hv = normalize(v + l);
    let nh = max(dot(n, hv), 0.0);
    let a = rough * rough;
    let a2 = max(a * a, 2e-4);
    let q = nh * nh * (a2 - 1.0) + 1.0;
    let vis = 0.5 / max(nl * sqrt(nv * nv * (1.0 - a2) + a2) + nv * sqrt(nl * nl * (1.0 - a2) + a2), 1e-4);
    let f = f0 + (1.0 - f0) * pow(1.0 - max(dot(v, hv), 0.0), 5.0);
    return min(a2 / (PI * q * q) * vis * f * nl, mix(1.1, 0.035, smoothstep(0.05, 0.6, rough)));
}

// Its share of the sky (after Karis).
fn sky_share(nv: f32, rough: f32, f0: f32) -> f32 {
    let r = rough * vec4f(-1.0, -0.0275, -0.572, 0.022) + vec4f(1.0, 0.0425, 1.04, -0.04);
    let a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y;
    return max(f0 * (-1.04 * a + r.z) + 1.04 * a + r.w, 0.0);
}

// Flakes of snow that catch the sun, one here, one there: never smaller than a few pixels.
fn sparkle(n: vec3f, v: vec3f, fp: f32) -> f32 {
    let hv = to_fixed(normalize(v + G.sun.xyz));
    let nn = to_fixed(n);
    let l = max(log2(fp * 2.2 / 0.0078125), 0.0);
    let k = floor(l);
    var out = 0.0;
    for (var i = 0; i < 2; i++) {
        let size = 0.0078125 * exp2(k + f32(i));
        if (size > 0.2) { break; }
        let q = laid_at / size;
        let c = floor(q);
        let h = hash_u(vec3<i32>(c), i32(NEAR_PERIOD / size));
        let flake = normalize(nn + 0.75 * h);
        let at = length(q - c - 0.5 - 0.2 * h.yzx);
        out += select(1.0 - (l - k), l - k, i == 1) * smoothstep(0.9988, 0.9998, dot(flake, hv)) * smoothstep(0.42, 0.18, at);
    }
    return out * smoothstep(0.045, 0.02, fp);
}

struct Wall { tone: vec3f, g: vec3f, dark: f32, y: f32 }

// A face of a wall: the cell of a loose lattice, among the eight nearest. xyz: its numbers (0 to 1),
// w: how far from its edge.
fn pane(p: vec3f, size: f32) -> vec4f {
    let q = p / size;
    let c = floor(q - 0.5);
    let n = i32(NOISE_PERIOD / size);
    var f1 = 9.0;
    var f2 = 9.0;
    var id = vec3f(0.0);
    for (var k = 0; k < 8; k++) {
        let o = c + vec3f(f32(k & 1), f32((k >> 1u) & 1), f32(k >> 2u));
        let h = hash_u(vec3<i32>(o), n);
        let d = length(q - (o + 0.5 + h * 0.30));
        if (d < f1) { f2 = f1; f1 = d; id = h; } else if (d < f2) { f2 = d; }
    }
    return vec4f(id * 0.5 + 0.5, f2 - f1);
}

// A wall of rock, metres: great panes each turned its own way and slipped along the next, beds of
// all thicknesses that thin out and stop, shade under the ledges and debris on them, patina.
// `z`: height; g: slope.
fn wall_of(p: vec3f, z: f32, fp: f32) -> Wall {
    var o = Wall(vec3f(1.0), vec3f(0.0), 0.0, z);
    let s32 = shows(32.0 / fp);
    let s8 = shows(8.0 / fp);
    let n256 = wave_at(p + 17.0, 256.0);
    let n32 = wave_at(p + 3.0, 32.0);
    let n8 = wave_at(p + 9.0, 8.0);
    // (Edges that wander, or the panes would be cut with a ruler.)
    let bent = p + n32.yzw * 2.2 * s32 + n8.yzw * 0.7 * s8;
    let big = pane(bent - G.up.xyz * z * 0.80, 32.0);
    let mid = pane(bent + 31.0 - G.up.xyz * z * 0.65, 8.0);
    let k1 = shows(32.0 / fp);
    let k2 = s8;
    o.g += (big.xyz - 0.5) * 0.62 * k1 * smoothstep(0.0, 0.10, big.w) + (mid.xyz - 0.5) * 0.45 * k2 * smoothstep(0.0, 0.14, mid.w);
    o.tone *= 1.0 + 0.12 * (big.y - 0.5) * k1 + 0.12 * (mid.x - 0.5) * k2;
    // A cleft between two of them, in places.
    o.dark = k2 * smoothstep(0.05, 0.0, mid.w) * smoothstep(0.80, 0.98, mid.y) * 0.45;
    o.dark = max(o.dark, k1 * smoothstep(0.035, 0.0, big.w) * smoothstep(0.45, 0.85, big.z) * 0.65);
    // Beds: slipped from one pane to the next.
    let y0 = z + 14.0 * n256.x + 2.6 * n32.x * s32 + 0.7 * n8.x * s8 + 1.6 * (big.x - 0.5) * k1 + 0.4 * (mid.z - 0.5) * k2;
    o.y = y0 + 9.0 * noised(vec3f(y0 / 31.0, 0.5, 0.5), 4096).x + 2.2 * noised(vec3f(y0 / 8.0, 2.5, 0.5), 4096).x;
    var thick = 23.0;
    for (var i = 0; i < 3; i++) {
        let fi = f32(i);
        let k = shows(thick * 0.6 / fp);
        if (k <= 0.0) { break; }
        // (Never twice the same thickness.)
        let t = y0 / thick + 0.62 * noised(vec3f(y0 / thick * 0.43 + 7.0 * fi, 3.5, 1.5 + fi), 4096).x;
        let b = floor(t);
        let f = t - b;
        let r = fract(sin(b * 12.9898 + 4.1 * fi) * 43758.547);
        let r2 = fract(sin(b * 78.233 + 1.7 * fi) * 24634.634);
        // Each bed is hard over a stretch of the wall only.
        let hard = smoothstep(0.10, 0.75, r2 + 0.9 * wave_at(p + 61.0 * (r + fi), select(32.0, 128.0, i == 0)).x) * k;
        o.tone *= mix(vec3f(1.0), mix(vec3f(0.80, 0.77, 0.76), vec3f(1.20, 1.18, 1.12), r), k * select(0.45, 0.75, i == 0));
        // It stands out at its top, and shades what is under it; dust lies on it.
        o.g += G.up.xyz * hard * (0.75 * smoothstep(0.12, 0.0, f) - 0.50 * smoothstep(0.62, 0.92, f) * smoothstep(1.0, 0.95, f));
        o.dark = max(o.dark, hard * smoothstep(1.0, 0.97, f) * smoothstep(0.66, 0.96, f) * 0.85);
        o.tone *= 1.0 + 0.26 * hard * smoothstep(0.13, 0.02, f);
        thick *= 0.27;
    }
    // Patina: brown to black in broad patches, thinned where the rock broke lately.
    let old = smoothstep(-0.10, 0.45, n256.x + 0.7 * wave_at(p + 77.0, 64.0).x + 0.45 * n8.x * s8 + 0.25 * (mid.y - 0.5) * k2);
    o.tone *= mix(vec3f(1.05, 1.02, 0.98), vec3f(0.70, 0.62, 0.58), old * 0.75);
    return o;
}

// ---------------------------------------------------------------- the ground

// (`rough`, `wet`: how it shines; `lit`: the sun left by what stands around each hollow.)
struct Dressed { alb: vec3f, g: vec3f, open: f32, turf: f32, rough: f32, wet: f32, lit: f32 }

// The ground of colour `alb` at p, normal n: `cover` woods, grass, sand, bare rock; `cliff`: how much
// of it is a wall; `far_wood`: hidden by the canopy.
fn dressed(alb: vec3f, p: vec3f, n: vec3f, cover: vec4f, slope: f32, cliff: f32, snow: f32, dx: vec3f, dy: vec3f, fp: f32) -> Dressed {
    var w = facings(n);
    // Broad patches: no meadow is of one green, no slope of one stone.
    let wide = textureSampleGrad(looks, soft, vec2f(p.x + 0.37 * p.y, p.z - 0.41 * p.y) / 2048.0, PATCHES, (dx.xz + 0.4 * dx.yy) / 2048.0, (dy.xz + 0.4 * dy.yy) / 2048.0);
    let small = textureSampleGrad(looks, soft, vec2f(p.x - 0.31 * p.y, p.z + 0.43 * p.y) / 256.0, PATCHES, (dx.xz + 0.4 * dx.yy) / 256.0, (dy.xz + 0.4 * dy.yy) / 256.0);
    let on_w = smoothstep(40.0, 12.0, fp);
    let on_s = 0.6 * smoothstep(9.0, 2.5, fp);
    let patches = on_w * (wide.r - 0.5) + on_s * (small.r - 0.5);
    let hue = on_w * (wide.a - 0.5) + on_s * (small.a - 0.5);

    let stone = clamp(max(cliff, smoothstep(0.45, 0.9, cover.w + 0.5 * patches)), 0.0, 1.0);
    let loose = (1.0 - stone) * clamp(smoothstep(0.40, 0.66, slope + 0.4 * patches) * 0.95 + smoothstep(0.15, 0.5, cover.w + 0.6 * patches) * 0.75, 0.0, 1.0);
    let sand = (1.0 - stone) * cover.z;
    let leaves = (1.0 - stone) * smoothstep(0.25, 0.6, cover.x);
    let grass = (1.0 - stone) * (1.0 - leaves) * smoothstep(0.10, 0.45, cover.y + 0.7 * patches);
    var k = array<f32, 6>(grass, (1.0 - stone) * (0.30 + 0.5 * smoothstep(0.0, 0.3, -patches)) * (1.0 - 0.8 * sand), stone * 1.2, sand * 1.1, leaves * 0.9, loose);
    var lit = 1.0;
    // (The wind carves the snow in places, and lays it smooth in others.)
    let carved = mix(0.45, 1.35, smoothstep(-0.12, 0.16, on_w * (wide.a - 0.5) + 0.8 * on_s * (small.r - 0.5)));
    if (dot(seen_from, seen_from) > 0.5) {
        // Into the depth of what there is most of.
        var most = SOIL;
        for (var i = 0; i < 6; i++) { if (k[i] > k[most]) { most = i; } }
        if (snow > 0.55) { most = SNOW; }
        lit = sink(most, w, n, cliff, delve * select(1.0, carved, most == SNOW), fp);
    }
    var top = 0.0;
    var got: array<Matter, 6>;
    for (var i = 0; i < 6; i++) {
        if (k[i] < 0.04) { k[i] = 0.0; continue; }
        got[i] = matter2(i, w, dx, dy, fp);
        k[i] += got[i].high * select(0.9, 0.45, i == ROCK);
        top = max(top, k[i]);
    }
    var sum = 0.0;
    var col = vec3f(0.0);
    var g = vec3f(0.0);
    var high = 0.0;
    var rough = 0.0;
    for (var i = 0; i < 6; i++) {
        let s = max(k[i] - top + 0.22, 0.0) * step(1e-4, k[i]);
        if (s <= 0.0) { continue; }
        let m = got[i];
        var c = alb;
        let t = m.tone;
        switch i {
            // Green shoots below, bleached tips.
            case 0: { c = alb * mix(vec3f(0.74, 0.78, 0.62), vec3f(1.30, 1.20, 1.02), clamp(t * 0.62 - 0.10, 0.0, 1.0)) * (0.45 + 0.55 * t); }
            case 1: {
                let grey = dot(alb, vec3f(0.42, 0.42, 0.16));
                let earth = mix(alb, vec3f(grey) * vec3f(1.12, 0.95, 0.78), 0.40) * (0.08 + 0.92 * t);
                // Its stones are of the rock around.
                let stony = mix(mix(earth, vec3f(grey), 0.5), G.rock.rgb, 0.12) * (0.15 + 0.85 * t);
                c = mix(earth, stony, 0.75 * smoothstep(0.10, 0.20, m.high));
            }
            case 2: { c = alb * mix(vec3f(0.92, 0.96, 1.04), vec3f(1.06, 1.0, 0.92), clamp(t - 0.5, 0.0, 1.0)) * (0.20 + 0.80 * t); }
            case 4: { c = mix(alb, vec3f(0.115, 0.075, 0.042), 0.35) * mix(vec3f(0.75, 0.85, 0.75), vec3f(1.45, 1.15, 0.80), clamp(t * 0.7 - 0.2, 0.0, 1.0)) * t; }
            case 5: { c = mix(alb, G.rock.rgb, 0.45) * (0.25 + 0.75 * t); }
            default: { c = alb * t; }
        }
        col += c * s;
        g += m.g * s;
        high += m.high * s;
        rough += (ROUGH[i] + 0.12 * (0.5 - clamp(t * 0.5, 0.0, 1.0))) * s;
        sum += s;
    }
    col /= max(sum, 1e-4);
    g /= max(sum, 1e-4);
    high /= max(sum, 1e-4);
    rough = select(0.9, rough / max(sum, 1e-4), sum > 0.0);
    if (sum <= 0.0) { col = alb; }
    col *= 1.0 + 0.62 * patches * (1.0 - 0.4 * stone);
    col *= mix(vec3f(1.0), vec3f(1.22, 1.03, 0.74), clamp(hue * 1.1, -0.5, 0.6) * (1.0 - stone) * (1.0 - 0.7 * sand));
    // Water darkens what it soaks, fills the hollows and lies level there.
    var wet = 0.0;
    if (damp > 0.0) {
        let drinks = damp * (1.0 - 0.75 * grass) * (1.0 - snow);
        let level = drinks * 1.30 - 1.12 + 0.9 * patches - 0.55 * smoothstep(0.10, 0.45, slope) - 0.5 * stone;
        let soaked = drinks * smoothstep(0.30, -0.25, high - level * 0.5 - 0.10);
        wet = smoothstep(0.0, 0.05, level * 0.6 - high) * smoothstep(0.35, 0.12, slope) * smoothstep(0.5, 0.05, fp);
        col *= mix(vec3f(1.0), vec3f(0.50, 0.47, 0.44), max(soaked, wet));
        rough = mix(mix(rough, 0.42, soaked * 0.85), 0.05, wet);
        g *= 1.0 - 0.96 * wet;
        lit = mix(lit, 1.0, wet);
    }
    var o = Dressed(max(col, vec3f(0.0)), g, mix(clamp(1.0 + high * 1.6, 0.25, 1.10), 1.0, wet), grass * (1.0 - snow), rough, wet, lit);
    if (snow > 0.02) {
        let m = matter2(SNOW, w, dx, dy, fp);
        // It fills the hollows first.
        let on = smoothstep(0.0, 0.35, snow - 0.5 + (0.5 - high) * 0.5 * (1.0 - snow) + 0.30 * m.high) * step(0.02, snow);
        // (Where it covers all, `alb` is its colour already: that of the world, snow_tone.)
        let white = mix(vec3f(0.80, 0.84, 0.90), alb, smoothstep(0.45, 0.92, snow));
        o.alb = mix(o.alb, white * mix(vec3f(1.0), pow(vec3f(clamp(m.tone, 0.1, 1.4)), vec3f(1.15, 1.0, 0.80)), 0.80 * carved), max(on, snow * snow));
        o.g = mix(o.g, m.g * carved, max(on, snow * snow));
        o.open = mix(o.open, clamp(0.94 + 1.0 * m.high * carved, 0.5, 1.05), on);
        o.rough = mix(o.rough, ROUGH[SNOW], on);
        o.wet *= 1.0 - on;
    }
    return o;
}
