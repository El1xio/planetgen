// The depth of the walls of the cities, out of the heights cast with their textures (city_looks.rs): the look
// slides into what is hollow and is stopped by what stands out, the sun as well; appliances sown over the
// bare stretches; rooms behind the panes. All of it on flat walls.

// Relief of each matter (0: a metre behind the face of the wall, 1: 0.9 m before it). Layers 11 and 12:
// the appliances of the walls, and those of the roofs, twice as high as told.
@group(1) @binding(13) var heights: texture_2d_array<f32>;

// How far the relief of each matter comes out and goes in, metres, in all the styles.
const OUT_TO: array<f32, 11> = array<f32, 11>(0.36, 0.70, 0.55, 0.46, 0.90, 0.02, 0.70, 0.0, 0.0, 0.90, 0.0);
const IN_TO: array<f32, 11> = array<f32, 11>(1.00, 0.60, 0.90, 1.00, 0.45, 0.03, 0.90, 0.0, 0.0, 1.00, 0.0);

// (The walls of the Monoliths are cut deeper than they were cast: `MATTER.z`.)
var<private> deeper: f32 = 1.0;
fn height_of(t: f32) -> f32 { return (t * 1.9 - 1.0) * deeper; }

// ---------------------------------------------------------------- the matter of the Monoliths

// How much of it: x: the skin of the steel seen from some steps to a hundred metres, y: its grain from close by, z: how much
// deeper what is cut in the walls is, w: how far the great plates lie in or out, and how deep their joints are.
const MATTER: vec4f = vec4f(0.30, 1.6, 1.0, 1.6);

// Its lines. x: 0: great plates, over the lines cast in the walls; 1: those lines alone, cut deeper where they are; 2: great plates
// in their stead (`plain_case`). y, z: how wide and how high a plate is, w: half the width of a joint. Metres.
const LINES: vec4f = vec4f(1.0, 9.0, 15.0, 0.035);
const PLATES_IN: f32 = 0.07;

// The lines of the tiles 0 to 3 (tools/ville/matieres/dessins_acier.py), from a corner to the other, metres; and where those of each begin.
const CAST_FROM: array<i32, 5> = array<i32, 5>(0, 3, 13, 20, 22);
const CAST_LINES: array<vec4f, 22> = array<vec4f, 22>(
    vec4f(2.4, 0.0, 2.4, 24.0), vec4f(21.2, 0.0, 21.2, 24.0), vec4f(16.8, 17.9, 21.2, 17.9),
    vec4f(10.7, 0.0, 10.7, 8.0), vec4f(29.3, 8.0, 29.3, 16.0), vec4f(5.3, 24.0, 5.3, 32.0), vec4f(26.0, 2.4, 26.0, 7.2), vec4f(26.0, 2.34, 30.4, 2.34),
    vec4f(30.4, 0.8, 30.4, 2.4), vec4f(22.0, 26.4, 22.0, 31.2), vec4f(17.8, 26.34, 22.0, 26.34), vec4f(17.8, 24.8, 17.8, 26.4), vec4f(25.2, 20.2, 30.8, 20.2),
    vec4f(4.0, 0.0, 4.0, 16.0), vec4f(18.0, 0.0, 18.0, 16.0), vec4f(22.0, 0.0, 22.0, 9.5), vec4f(18.0, 9.5, 22.0, 9.5), vec4f(9.0, 21.0, 15.0, 21.0),
    vec4f(9.0, 21.0, 9.0, 32.0), vec4f(29.4, 16.0, 29.4, 32.0),
    vec4f(12.0, 4.0, 12.0, 8.0), vec4f(12.0, 20.0, 12.0, 24.0));
// How far the nearest of them is; `p`: metres on the tile.
fn cast_line(id: i32, p: vec2f) -> f32 {
    let q = p - floor(p / TILE_SIDE[id]) * TILE_SIDE[id];
    var d = 9.0;
    for (var k = CAST_FROM[id]; k < CAST_FROM[id + 1]; k++) {
        let l = CAST_LINES[k];
        let e = max(max(l.xy - q, q - l.zw), vec2f(0.0));
        d = min(d, max(e.x, e.y));
    }
    return d;
}
// The case of a tile, without its lines: a bare one in the place of each that has any (of the tiles 1, 2 and 4).
fn plain_case(id: i32, pick: vec2f) -> vec2f {
    let k = i32(pick.x) + i32(pick.y) * select(4, 3, id == 4);
    if (id == 1 && (k == 1 || k == 3 || k == 7 || k == 12 || k == 14)) { return vec2f(0.0); }
    if (id == 2) { return vec2f(1.0, 0.0); }
    if (id == 4 && (k == 1 || k == 3 || k == 4 || k == 6 || k == 7)) { return vec2f(0.0); }
    return pick;
}

// How deep the wall is cut at `p`, metres, nought or below. Plates: columns cut at uneven heights, all of one tone, each up to
// 3 cm further in than the next. `soft_`: metres over which an edge turns. (`p`: on the wall, or on the tile for its own lines.)
fn joint_of(d: f32, soft_: f32) -> f32 {
    // (Thinner than a pixel, it is shallower instead.)
    return smoothstep(LINES.w + soft_, LINES.w, d) * select(1.0, min(1.0, 3.0 * LINES.w / soft_), LINES.x > 0.5);
}
fn plates_at(p: vec2f, own: vec2f, soft_: f32, id: i32) -> f32 {
    if (LINES.x == 1.0) { return -0.055 * joint_of(cast_line(id, p), soft_); }
    let side_ = LINES.yz;
    let col = floor(p.x / side_.x);
    let c = grain3(vec3f(col, own * 149.0));
    let y = p.y / side_.y + c.x;
    let row = floor(y);
    let h = grain3(vec3f(col, row, own.x * 83.0 + 5.0));
    let x = p.x - col * side_.x;
    let e = (y - row) * side_.y;
    // (Both plates of a joint must agree on it: each joint is told by the column, or the row, on its right or over it.)
    let of_x = grain3(vec3f(select(col, col + 1.0, x > 0.5 * side_.x), own * 61.0)).x;
    let of_y = grain3(vec3f(col, select(row, row + 1.0, e > 0.5 * side_.y), own.y * 47.0)).x;
    // (In the stead of the old lines all the upright ones are there: none that lies ends in the middle of nowhere.)
    let gap = max(joint_of(min(x, side_.x - x), soft_) * step(select(0.34, -1.0, LINES.x == 2.0), of_x), joint_of(min(e, side_.y - e), soft_) * step(0.34, of_y));
    return -(0.030 * h.x + 0.040 * gap);
}

// How u and v change along the wall, a metre, in the axes of the world: `uv_x`, `at_x`: from one pixel to the next.
struct Axes { u: vec3f, v: vec3f }
fn axes_of(N: vec3f, uv_x: vec2f, uv_y: vec2f, at_x: vec3f, at_y: vec3f) -> Axes {
    let px = cross(at_y, N);
    let py = cross(N, at_x);
    let det = dot(N, cross(at_x, at_y));
    let k = sign(det) / max(abs(det), 1e-12);
    return Axes((px * uv_x.x + py * uv_y.x) * k, (px * uv_x.y + py * uv_y.y) * k);
}
// Metres of u and v for each metre out of the wall, on the way to `d`.
fn way_to(x: Axes, N: vec3f, d: vec3f, most: f32) -> vec2f {
    let w = vec2f(dot(x.u, d), dot(x.v, d)) / max(dot(N, d), 0.05);
    return w * min(1.0, most / max(length(w), 1e-5));
}

// ---------------------------------------------------------------- the appliances

// What hangs in a cell of 4 m of a wall, or stands in one of 8 m of a roof: which of the sixteen (-1: nothing), and
// whether as in a mirror. `lot`: what is of one piece, and of one paint.
struct Hung { cell: vec2f, which: i32, mirror: bool, roof: bool, lot: vec2f }
fn cell_of(roof: bool) -> f32 { return select(4.0, 8.0, roof); }
fn tallest(roof: bool) -> f32 { return select(0.88, 1.80, roof); }

// (Faces too small for them are marked: `narrow` in flora_city.rs.)
// (Told to its nearest whole: carried across a face, 30 comes back as 29.99999 at one pixel in a few.)
fn wide_enough(part: f32) -> bool { return abs(part - round(part)) < 0.12; }

// (Nothing before a window: `share` of glass round there.)
fn bare_there(id: i32, cell: vec2f, own: vec2f) -> bool {
    let m = moved(id, (cell + 0.5) * 4.0, own);
    return textureSampleLevel(walls, soft, m.uv / TILE_SIDE[id], id, log2(2.6 * 1024.0 / TILE_SIDE[id])).a < 0.012;
}
fn hung_at(id: i32, cell: vec2f, own: vec2f, many: f32, roof: bool) -> Hung {
    var o = Hung(cell, -1, false, roof, cell);
    if (roof) {
        // (A roof in groups: a plant room's worth here, then nothing.)
        let g = grain3(vec3f(floor(cell / 3.0), own.x * 217.0));
        let h = grain3(vec3f(cell, own.y * 173.0));
        if (h.x < many * (0.35 + 1.3 * g.x)) { o.which = i32(h.y * 14.999); if (o.which == 14) { o.which = 15; } }
        o.mirror = h.z > 0.5;
        return o;
    }
    let c = grain3(vec3f(cell.x, own * 149.0));
    o.mirror = c.y > 0.5;
    // Pipes and ducts climb seven storeys at a time, one column in a few.
    let y = cell.y + floor(c.z * 7.0);
    let run = floor(y / 7.0);
    let g = grain3(vec3f(run, cell.x, own.x * 83.0 + 3.0));
    if (g.x < 0.75 * many) {
        for (var k = 0; k < 7; k++) {
            if (!bare_there(id, vec2f(cell.x, cell.y - (y - run * 7.0) + f32(k)), own)) { return o; }
        }
        o.lot = vec2f(cell.x, run + 0.5);
        let step_ = i32(y - run * 7.0);
        let h = grain3(vec3f(cell, own.y * 61.0)).x;
        o.which = select(select(select(select(0, 1, h > 0.50), 2, h > 0.78), 4, step_ == 0), 3, step_ == 6);
        return o;
    }
    let h = grain3(vec3f(cell, own.y * 191.0));
    if (h.x < many && bare_there(id, cell, own)) { o.which = 5 + i32(h.y * 10.999); }
    return o;
}
// Where the point `p` (metres on the wall) is on their tile.
fn on_hung(o: Hung, p: vec2f) -> vec2f {
    var q = clamp(p / cell_of(o.roof) - o.cell, vec2f(0.004), vec2f(0.996));
    if (o.mirror) { q.x = 1.0 - q.x; }
    return (vec2f(f32(o.which & 3), f32(o.which >> 2u)) + q) * 0.25;
}
fn hung_height(a: Hung, b: Hung, p: vec2f, lod: f32) -> f32 {
    let c = floor(p / cell_of(a.roof));
    let k = select(1.0, 2.0, a.roof);
    let layer = select(11, 12, a.roof);
    if (a.which >= 0 && all(c == a.cell)) { return k * height_of(textureSampleLevel(heights, soft, on_hung(a, p), layer, lod).r); }
    if (b.which >= 0 && all(c == b.cell)) { return k * height_of(textureSampleLevel(heights, soft, on_hung(b, p), layer, lod).r); }
    return 0.0;
}

// ---------------------------------------------------------------- ribs and ledges

// The order of a bare wall: ribs that climb it every 8 or 16 m, on the joints of its slabs, ledges every few storeys.
// How far they stand out; x, y: where in them the point is, metres from their middle; z: how wide they are.
struct Trim { every: vec2f, wide: vec2f, out_: vec2f }
fn trim_of(id: i32, own: vec2f) -> Trim {
    let h = grain3(vec3f(own * 337.0, f32(id)));
    var t = Trim(vec2f(0.0), vec2f(0.0), vec2f(0.0));
    if (id > 3) { return t; }
    // (Piers have ribs of their own; plates are laid like bricks: a rib would cross their windows.)
    if (id >= 2 && h.x < 0.62) { t.every.x = select(16.0, 8.0, h.y < 0.45); t.wide.x = 0.40 + 0.40 * h.z; t.out_.x = 0.55 + 0.55 * h.y; }
    if (fract(h.x * 7.3) < 0.80) { t.every.y = select(select(8.0, 16.0, h.z > 0.35), 24.0, h.z > 0.75 || id == 0); t.wide.y = 0.30 + 0.30 * h.x; t.out_.y = 0.50 + 0.60 * h.z; }
    return t;
}
fn trim_height(t: Trim, p: vec2f) -> f32 {
    let q = abs(p - round(p / max(t.every, vec2f(1.0))) * t.every);
    // (Planed edges: a slope of a hand's breadth.)
    let z = select(vec2f(0.0), min(t.out_, (t.wide - q) * 5.0), t.every > vec2f(0.0));
    return max(max(z.x, z.y), 0.0);
}

// ---------------------------------------------------------------- rooms behind the panes

// What is seen through the pane in front: the room as its own lamps light it (rgb), how much of it there is.
var<private> behind: vec4f = vec4f(0.0);
// How far in what is seen lies, 0 to 1: the day dies away on the way there.
var<private> far_in: f32 = 0.0;

// Rooms 4 m wide and a storey high. `uv`: metres on the wall, `way`: as for the relief, towards the eye.
fn look_inside(uv: vec2f, way: vec2f, own: vec2f, fp: f32) {
    let cell = floor(uv / 4.0);
    let h = grain3(vec3f(cell, own.x * 351.0 + 9.0));
    let g = grain3(vec3f(cell.yx, own.y * 227.0 + 5.0));
    let deep_ = 3.2 + 4.5 * h.x;
    let q = uv - cell * 4.0;
    let d = vec3f(-way, 1.0);
    let low = vec2f(0.06, 0.25);
    let high = vec2f(3.94, 3.35);
    let to = select(low - q, high - q, d.xy > vec2f(0.0)) / select(d.xy, vec2f(1e-4), abs(d.xy) < vec2f(1e-4));
    let tx = max(to.x, 0.0);
    let ty = max(to.y, 0.0);
    let t = min(min(tx, ty), deep_);
    let p = vec3f(q, 0.0) + d * t;
    let paint_ = mix(mix(vec3f(0.82, 0.76, 0.66), vec3f(0.62, 0.68, 0.72), step(0.55, h.y)), vec3f(0.66, 0.42, 0.28), step(0.86, h.y));
    var c = paint_ * (0.42 + 0.20 * p.y);
    let fine_ = smoothstep(0.10, 0.03, fp);
    if (t == ty) {
        // The ceiling and its lamps, or the floor.
        let lamp = step(abs(fract(p.x / 1.32) - 0.5), 0.26) * step(abs(fract(p.z / 1.6) - 0.5), 0.36);
        let top = d.y > 0.0;
        c = select(mix(vec3f(0.30, 0.24, 0.19), vec3f(0.26, 0.27, 0.29), step(0.5, g.x)) * 0.8, mix(vec3f(0.62), vec3f(2.6), lamp), top);
    } else if (t == deep_) {
        // At the back a door ajar, shelves, a picture.
        let k = floor(p.x / 1.0);
        let r = grain3(vec3f(k, cell.y, h.z * 97.0));
        let e = vec2f(fract(p.x / 1.0) - 0.5, p.y);
        if (r.x < 0.30) { c *= mix(1.0, 0.45 + 0.5 * step(0.30, fract(e.y * 2.6 + r.y)), fine_ * step(abs(e.x), 0.44) * step(e.y, 2.5)); }
        else if (r.x < 0.42) { c = mix(c, vec3f(0.12, 0.09, 0.07), step(abs(e.x), 0.38) * step(e.y, 2.3)); }
        else if (r.x < 0.60) { c = mix(c, r.yzx * 0.7, step(abs(e.x), 0.33) * step(abs(e.y - 1.9), 0.30)); }
    }
    // Tables, screens, plants, someone standing: flat, on two planes on the way in.
    for (var j = 0; j < 2; j++) {
        let z = deep_ * (0.30 + 0.32 * f32(j));
        if (t < z) { break; }
        let s = q + d.xy * z;
        let k = floor(s.x / 0.8 + 0.5 * f32(j));
        let r = grain3(vec3f(k + 31.0 * f32(j), cell.y, h.y * 191.0 + cell.x));
        let x = abs(fract(s.x / 0.8 + 0.5 * f32(j)) - 0.5) * 0.8;
        let tall = select(select(0.98, 1.45, r.x > 0.45), 1.95, r.x > 0.90);
        let wide = select(select(0.40, 0.24, r.x > 0.45), 0.20, r.x > 0.90);
        if (r.y < 0.62 && s.y < tall && x < wide) { c = mix(vec3f(0.07, 0.065, 0.06), r.zxy * 0.30, 0.4) * (0.7 + 0.5 * s.y); break; }
    }
    // Blinds, let down more or less, curtains drawn back.
    let down = 3.6 - 3.0 * g.y * g.y * step(g.z, 0.55);
    let slat = 0.80 + 0.35 * mix(0.5, fract(q.y * 11.0), smoothstep(0.045, 0.015, fp));
    c = mix(c, vec3f(0.60, 0.56, 0.50) * slat, step(down, q.y));
    let hem = min(q.x, 4.0 - q.x) - 0.30 - 0.25 * h.z;
    c = mix(c, paint_.zyx * (0.40 + 0.22 * sin(q.x * 38.0)), step(hem, 0.0) * step(0.5, g.x) * step(q.y, down));
    far_in = select(clamp(t / 7.7, 0.0, 1.0), 0.0, q.y > down);
    behind = vec4f(c, smoothstep(0.34, 0.14, fp));
}
