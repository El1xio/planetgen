// The plan of a city worked out pixel by pixel, for the look from orbit further out than its map goes:
// the quarters, avenues, rings and boulevards of town/plan.rs, from the same dice. What one sees from
// space is what stands there. Whatever changes here has to change there.

// ---------------------------------------------------------------- dice (splitmix64, low word first)

fn mul64(a: vec2u, b: vec2u) -> vec2u {
    let al = a.x & 0xffffu;
    let ah = a.x >> 16u;
    let bl = b.x & 0xffffu;
    let bh = b.x >> 16u;
    let p0 = al * bl;
    let p1 = al * bh;
    let p2 = ah * bl;
    let mid = (p0 >> 16u) + (p1 & 0xffffu) + (p2 & 0xffffu);
    return vec2u((p0 & 0xffffu) | (mid << 16u), ah * bh + (p1 >> 16u) + (p2 >> 16u) + (mid >> 16u) + a.x * b.y + a.y * b.x);
}

var<private> roll: vec2u;
fn next64() -> vec2u {
    let lo = roll.x + 0x7F4A7C15u;
    roll = vec2u(lo, roll.y + 0x9E3779B9u + select(0u, 1u, lo < roll.x));
    var z = roll;
    z ^= vec2u((z.x >> 30u) | (z.y << 2u), z.y >> 30u);
    z = mul64(z, vec2u(0x1CE4E5B9u, 0xBF58476Du));
    z ^= vec2u((z.x >> 27u) | (z.y << 5u), z.y >> 27u);
    z = mul64(z, vec2u(0x133111EBu, 0x94D049BBu));
    return z ^ vec2u((z.x >> 31u) | (z.y << 1u), z.y >> 31u);
}
fn unit() -> f32 { return f32(next64().y >> 8u) / 16777216.0; }
fn between(a: f32, b: f32) -> f32 { return a + (b - a) * unit(); }
fn deal(n: vec3<i32>, salt: u32) {
    roll = chart.dice.xy ^ mul64(vec2u(salt, 0u), vec2u(0x876A9A47u, 0x9E6C63D0u)) ^ vec2u(u32(n.z) & 0xffffffu, (u32(n.x) << 28u) ^ (u32(n.y) & 0xffffffu));
    _ = next64();
}

// (`throw` in plan.rs.)
fn thrown(n: vec3<i32>, salt: u32) -> vec2f {
    let s = mul64(vec2u(salt, 0u), vec2u(0x9E3779B9u, 0u));
    var z = chart.dice.xy ^ vec2u(u32(n.z) & 0xffffffu, (u32(n.x) << 28u) ^ (u32(n.y) & 0xffffffu)) ^ vec2u(s.x << 24u, (s.x >> 8u) | (s.y << 24u));
    z ^= vec2u((z.x >> 30u) | (z.y << 2u), z.y >> 30u);
    z = mul64(z, vec2u(0x1CE4E5B9u, 0xBF58476Du));
    z ^= vec2u((z.x >> 27u) | (z.y << 5u), z.y >> 27u);
    z = mul64(z, vec2u(0x133111EBu, 0x94D049BBu));
    z ^= vec2u((z.x >> 31u) | (z.y << 1u), z.y >> 31u);
    return vec2f(vec2u(z.y >> 8u, z.x >> 8u)) / 16777216.0;
}

// ---------------------------------------------------------------- the quarters

// The axes of a face of the cube, as `faces` in plan.rs.
fn plan_face(f: i32) -> mat3x3f {
    switch (f) {
        case 0: { return mat3x3f(vec3f(1.0, 0.0, 0.0), vec3f(0.0, 1.0, 0.0), vec3f(0.0, 0.0, 1.0)); }
        case 1: { return mat3x3f(vec3f(-1.0, 0.0, 0.0), vec3f(0.0, 0.0, 1.0), vec3f(0.0, 1.0, 0.0)); }
        case 2: { return mat3x3f(vec3f(0.0, 1.0, 0.0), vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0)); }
        case 3: { return mat3x3f(vec3f(0.0, -1.0, 0.0), vec3f(1.0, 0.0, 0.0), vec3f(0.0, 0.0, 1.0)); }
        case 4: { return mat3x3f(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), vec3f(0.0, 1.0, 0.0)); }
        default: { return mat3x3f(vec3f(0.0, 0.0, -1.0), vec3f(0.0, 1.0, 0.0), vec3f(1.0, 0.0, 0.0)); }
    }
}

// The point a district (level 0) or a province (1) lies round.
fn plan_site(level: i32, n: vec3<i32>) -> vec3f {
    let r = thrown(n, 12u + u32(level)) * 0.60 - 0.30;
    let cell = 1.57079633 / select(chart.plan.x, chart.plan.w, level == 1);
    let u_ = tan(-0.78539816 + (f32(n.y) + 0.5 + r.x) * cell);
    let v_ = tan(-0.78539816 + (f32(n.z) + 0.5 + r.y) * cell);
    return normalize(plan_face(n.x) * vec3f(1.0, u_, v_));
}

// The province whose point is nearest.
fn plan_province(d: vec3f) -> vec3<i32> {
    let cell = 1.57079633 / chart.plan.w;
    var best = 1e9;
    var own = vec3<i32>(0);
    for (var f = 0; f < 6; f++) {
        let w = d * plan_face(f);
        if (w.x < 0.5) { continue; }
        let place = (atan(w.yz / w.x) + 0.78539816) / cell;
        if (any(place < vec2f(-1.5)) || any(place > vec2f(chart.plan.w + 1.5))) { continue; }
        let c = vec2<i32>(floor(place));
        for (var k = 0; k < 25; k++) {
            let ij = c + vec2<i32>(k % 5 - 2, k / 5 - 2);
            let off = vec2f(ij) + 0.5 - place;
            if (dot(off, off) > 2.6 || any(ij < vec2<i32>(0)) || any(ij >= vec2<i32>(i32(chart.plan.w)))) { continue; }
            let n = vec3<i32>(f, ij);
            let to = plan_site(1, n) - d;
            let r = dot(to, to);
            if (r < best) { best = r; own = n; }
        }
    }
    return own;
}

// The districts round a direction: from it to each, the number of the nearest and which one it is.
var<private> round_to: array<vec3f, 20>;
struct Round { n: vec3<i32>, own: i32, many: i32 }
fn plan_round(d: vec3f) -> Round {
    let cell = 1.57079633 / chart.plan.x;
    var o: Round;
    var best = 1e9;
    for (var f = 0; f < 6; f++) {
        let w = d * plan_face(f);
        if (w.x < 0.5) { continue; }
        let place = (atan(w.yz / w.x) + 0.78539816) / cell;
        if (any(place < vec2f(-2.0)) || any(place > vec2f(chart.plan.x + 2.0))) { continue; }
        let c = vec2<i32>(floor(place));
        for (var k = 0; k < 25; k++) {
            let ij = c + vec2<i32>(k % 5 - 2, k / 5 - 2);
            let off = vec2f(ij) + 0.5 - place;
            if (dot(off, off) > 4.4 || o.many >= 20 || any(ij < vec2<i32>(0)) || any(ij >= vec2<i32>(i32(chart.plan.x)))) { continue; }
            let n = vec3<i32>(f, ij);
            // (From the pixel: the difference of two directions would be off by a street.)
            let to = plan_site(0, n) - d;
            round_to[o.many] = to;
            let r = dot(to, to);
            if (r < best) { best = r; o.own = o.many; o.n = n; }
            o.many++;
        }
    }
    return o;
}

// (`within` in plan.rs.)
fn plan_within(n: vec3<i32>, k: i32, m: i32) -> vec3<i32> { return vec3<i32>(n.x, (n.y << 8u) | (k + 128), (n.z << 8u) | (m + 128)); }
fn plan_group(k: i32) -> i32 { return k >> 2u; }
fn plan_line(n: vec3<i32>, k: i32, step_: f32) -> f32 {
    return (f32(k) + 0.36 * (thrown(plan_within(n, k, 0), 33u).x - 0.5)) * step_;
}
fn plan_row(n: vec3<i32>, k: i32, m: i32, step_: f32) -> f32 {
    let off = thrown(plan_within(n, plan_group(k), 0), 34u).x * 4.0;
    return (f32(m) + off + 0.36 * (thrown(plan_within(n, plan_group(k), m), 35u).x - 0.5)) * step_;
}
fn plan_half(k: i32) -> f32 { return select(55.0, plan_brink(190.0), (k & 3) == 0); }
// (In the city on a floor the houses go up to the void: plan::BRINKS.)
fn plan_brink(half: f32) -> f32 { return select(half, select(65.0, 150.0, half > 300.0), chart.rock.w > 9.5); }

struct Lies {
    at: vec3f,          // the middle of the quarter
    x: vec3f,           // the way its sides run
    n: vec3<i32>,       // its number, that of its ward, of its district, of its province
    ward: vec3<i32>,
    district: vec3<i32>,
    province: vec3<i32>,
    spans: vec4f,       // how far its ground goes from its middle: before and after along x, then along z
    avenue: f32,        // how much of a pixel what parts it from the others covers
}

// The quarter a direction lies in. `fp`: metres a pixel.
fn plan_lies(d: vec3f, fp: f32) -> Lies {
    var o: Lies;
    let all = plan_round(d);
    let own = round_to[all.own];
    o.district = all.n;
    let at = normalize(own + d);
    o.province = plan_province(at);
    for (var k = 0; k < all.many; k++) {
        if (k == all.own) { continue; }
        let to = round_to[k];
        let away = (dot(to, to) - dot(own, own)) / (2.0 * length(to - own)) * chart.more.z;
        if (away > 490.0 + fp) { continue; }
        // (Whose province it is takes long to find out: only where the wider avenue would show.)
        if (plan_cover(away, 480.0, fp) <= o.avenue) { continue; }
        // (From very far many are near, and what parts two provinces is no wider than the others to the eye.)
        var half = 290.0;
        if (fp < 20000.0) { half = select(230.0, 480.0, any(plan_province(normalize(to + d)) != o.province)); }
        o.avenue = max(o.avenue, plan_cover(away, plan_brink(half), fp));
    }
    // Its lines, its rows.
    let own_ = vec3f(thrown(o.district, 31u), thrown(o.district, 32u).x);
    let e = normalize(cross(select(vec3f(0.0, 1.0, 0.0), vec3f(1.0, 0.0, 0.0), abs(at.y) > 0.9), at));
    let turn = own_.x * 6.28318531;
    let x = e * cos(turn) + cross(e, at) * sin(turn);
    let z = cross(x, at);
    let step_ = 10500.0 + 3500.0 * own_.yz;
    let rel = (d - at) * chart.more.z / dot(d, at);
    let p = vec2f(dot(rel, x), dot(rel, z));
    var k = i32(floor(p.x / step_.x)) - 1;
    var x0 = plan_line(o.district, k, step_.x);
    var x1 = plan_line(o.district, k + 1, step_.x);
    for (var i = 0; i < 3 && x1 <= p.x; i++) { k++; x0 = x1; x1 = plan_line(o.district, k + 1, step_.x); }
    var m = i32(floor(p.y / step_.y - thrown(plan_within(o.district, plan_group(k), 0), 34u).x * 4.0)) - 1;
    var y0 = plan_row(o.district, k, m, step_.y);
    var y1 = plan_row(o.district, k, m + 1, step_.y);
    for (var i = 0; i < 3 && y1 <= p.y; i++) { m++; y0 = y1; y1 = plan_row(o.district, k, m + 1, step_.y); }
    var open = 1.0 - o.avenue;
    open *= 1.0 - plan_cover(p.x - x0, plan_half(k), fp);
    open *= 1.0 - plan_cover(x1 - p.x, plan_half(k + 1), fp);
    open *= 1.0 - plan_cover(p.y - y0, plan_half(m), fp);
    open *= 1.0 - plan_cover(y1 - p.y, plan_half(m + 1), fp);
    o.avenue = 1.0 - open;
    o.n = plan_within(o.district, k, m);
    o.ward = plan_within(o.district, plan_group(k), plan_group(m));
    o.at = normalize(at + (x * (x0 + x1) * 0.5 + z * (y0 + y1) * 0.5) / chart.more.z);
    o.x = x;
    o.spans = 0.5 * vec4f(vec2f(x1 - x0), vec2f(y1 - y0)) - vec4f(plan_half(k), plan_half(k + 1), plan_half(m), plan_half(m + 1));
    return o;
}

// The share of a pixel an avenue covers, its middle `x` metres away.
fn plan_cover(x: f32, half: f32, fp: f32) -> f32 {
    let a = abs(x);
    return clamp((min(a + fp * 0.5, half) - max(a - fp * 0.5, -half)) / fp, 0.0, 1.0);
}

fn plan_wide() -> f32 {
    let t = unit() * 2.72;
    if (t < 1.0) { return 22.0; }
    if (t < 2.0) { return 29.0; }
    return select(50.0, 40.0, t < 2.5);
}

// Whether an avenue is one with the boulevard it would run along (`MERGED`, `ASKEW` in plan.rs), in the city on a floor.
fn plan_merged(at: f32, half: f32, span: vec2f) -> bool {
    return chart.rock.w > 9.5 && (at + half + 130.0 > span.y || at - half - 130.0 < -span.x);
}

// What crosses a quarter at a point: the avenues (x), and the number of the lot between them (y).
// Then whether it is one of the middle, that a centre of affairs takes (plan::Maker::central).
struct Lines { cover: f32, piece: u32, central: bool }
fn plan_lines(q: Lies, d: vec3f, fp: f32) -> Lines {
    deal(q.n, 2u);
    // Its axes along its sides; one in five was there before them, at a slant.
    let e = normalize(q.x - q.at * dot(q.x, q.at));
    let turn = max(unit() - 0.8, 0.0) * 7.0;
    let x = e * cos(turn) + cross(e, q.at) * sin(turn);
    let z = cross(x, q.at);
    let rel = (d - q.at) * chart.more.z / dot(d, q.at);
    let p = vec2f(dot(rel, x), dot(rel, z));
    let kind = unit();
    let hub = vec2f(between(-1800.0, 1800.0), between(-1800.0, 1800.0));
    var open = 1.0;
    if (kind < chart.plan.y) {
        // Rings, and spokes that double further out.
        let to = p - hub;
        let far = length(to);
        var third = 0.0;
        var sixth = 0.0;
        var ring = 0u;
        var beyond = 1e9;
        var many = 0;
        var r = between(620.0, 760.0);
        while (r < 15000.0) {
            let t = unit() * 2.4;
            let half = select(select(38.0, 28.0, t < 2.0), 20.0, t < 1.0);
            open *= 1.0 - plan_cover(far - r, half, fp);
            if (r < far) { ring++; } else { beyond = min(beyond, r); }
            if (many <= 2) { third = r; }
            if (many <= 5) { sixth = r; }
            many++;
            r += between(720.0, 1900.0);
        }
        let n = 6.0 + f32(next64().x & 3u);
        let first = unit() * 6.283;
        let step_ = 6.28318531 / (n * 4.0);
        let a = fract((atan2(to.y, to.x) - first) / 6.28318531) * n * 4.0;
        let k = i32(round(a)) % i32(n * 4.0);
        let from_ = select(select(sixth, third, k % 4 == 2), 0.0, k % 4 == 0);
        if (far > max(from_, 300.0)) { open *= 1.0 - plan_cover(far * sin((a - round(a)) * step_), 24.0, fp); }
        // (The spokes that reach it part the ring it lies in.)
        let apart = select(select(4.0, 2.0, ring > 2u), 1.0, ring > 5u);
        return Lines(1.0 - open, 100u * ring + u32(floor(a / apart)), beyond < 2700.0);
    }
    let comb = kind < chart.plan.y + chart.plan.z;
    var wide = 0.0;
    if (comb) { wide = between(1500.0, 2100.0); }
    var before = vec3u(0u);
    var middle = vec2f(1e6);
    for (var f = 0; f < select(2, 3, comb); f++) {
        let way = f32(f) * select(1.57079633, 1.04719755, comb);
        let along = p.x * cos(way) + p.y * sin(way);
        var at = 0.0;
        var last = -1e6;
        var next = 1e6;
        if (comb) { at = -10.0 * wide + select(0.0, 0.5 * wide, f == 1); } else { at = -16184.0 + between(0.0, 1500.0); }
        while (at < 16184.0) {
            var half = 0.0;
            if (comb) { half = between(24.0, 34.0); } else { half = plan_wide(); }
            if (comb || turn >= 0.05 || !plan_merged(at, half, select(q.spans.xy, q.spans.zw, f == 1))) {
                open *= 1.0 - plan_cover(along - at, half, fp);
                if (at < along) { before[f]++; last = at; } else { next = min(next, at); }
            }
            if (comb) { at += wide; } else { at += between(1050.0, 2900.0); }
        }
        if (f == 0) { middle.x = (last + next) * 0.5; }
        if (f == 1) { middle.y = ((last + next) * 0.5 - middle.x * cos(way)) / sin(way); }
    }
    if (!comb) {
        // Here and there one at a slant.
        if (unit() < 0.55) {
            let t = unit() * 4.7;
            var way = 2.68;
            if (t < 3.7) { way = 2.03; }
            if (t < 2.7) { way = 1.11; }
            if (t < 1.7) { way = 0.785; }
            if (t < 1.0) { way = 0.46; }
            let at = between(-3500.0, 3500.0);
            let along = p.x * cos(way) + p.y * sin(way);
            open *= 1.0 - plan_cover(along - at, 34.0, fp);
            if (at < along) { before.z++; }
        }
    }
    return Lines(1.0 - open, 10000u + (before.x * 64u + before.y) * 64u + before.z, length(middle) < 2300.0);
}

// What the roofs of a quarter are tinted (plan::tint).
fn plan_own(n: vec3<i32>, level: u32) -> vec2f {
    return thrown(n, 20u + level) - vec2f(0.0, 0.5);
}
// (What a pixel holds many of has but their mean: 0.5 light, no hue.)
fn plan_calm(own: vec2f, wide: f32, fp: f32) -> vec2f { return mix(own, vec2f(0.5, 0.0), smoothstep(0.35, 1.1, fp / wide)); }
// What a province shares with those around it, light and hue, -1 to 1 (plan::realm): whole lands of a kind.
fn plan_realm(n: vec3<i32>) -> vec2f {
    let d = plan_site(1, n);
    let s = vec4f(vec4u(chart.dice.x & 0xffffu, chart.dice.x >> 16u, chart.dice.y & 0xffffu, chart.dice.y >> 16u)) * (6.28318531 / 65536.0);
    return 0.5 * vec2f(
        sin(dot(d, vec3f(3.5, 2.5, -3.0)) + s.x) + sin(dot(d, vec3f(-2.9, 5.3, 3.7)) + s.y),
        sin(dot(d, vec3f(2.4, -3.3, 3.1)) + s.z) + sin(dot(d, vec3f(5.1, 2.2, -4.4)) + s.w));
}
fn plan_tint(q: Lies, fp: f32) -> vec3f {
    let a = plan_calm(plan_own(q.n, 0u), 12000.0, fp);
    let w = plan_calm(plan_own(q.ward, 1u), 48000.0, fp);
    let b = plan_calm(plan_own(q.district, 2u), 150000.0, fp);
    let c = plan_own(q.province, 3u);
    let realm = plan_realm(q.province);
    let light = (0.87 + 0.26 * a.x) * (0.84 + 0.32 * w.x) * (0.94 + 0.12 * b.x) * (0.92 + 0.16 * c.x + 0.24 * realm.x);
    var warm = 0.10 * a.y + 0.14 * w.y + 0.06 * b.y + 0.14 * c.y + 0.24 * realm.y;
    if (chart.rock.w > 6.5 && chart.rock.w < 7.5) { warm *= 0.2; }
    return light * vec3f(1.0 + warm, 1.0, 1.0 - warm);
}

// The trade of a throw (plan::thrown), and those of a quarter: its own, then two others (plan::leaning).
fn plan_thrown(x: f32) -> i32 {
    for (var k = 0; k < 8; k++) { if (x < chart.trades[k / 4][k % 4]) { return k; } }
    return 8;
}
// (Whether it is of a land of works, three quarters by two: plan::forge.)
fn plan_forge(q: Lies) -> bool {
    let a = thrown(q.ward, 45u);
    if (a.x >= chart.trades[2].z) { return false; }
    let size = select(vec2<i32>(2, 3), vec2<i32>(3, 2), a.y < 0.5);
    let at = (q.n.yz & vec2<i32>(3)) - vec2<i32>(thrown(q.ward, 46u) * vec2f(5 - size));
    return all(at >= vec2<i32>(0)) && all(at < size);
}
// (Whether it has a centre of affairs in its middle: plan::core.)
fn plan_core(q: Lies) -> bool {
    let a = thrown(q.ward, 43u);
    if (a.x >= chart.trades[2].x) { return false; }
    let own = 1 + vec2<i32>(thrown(q.ward, 44u) >= vec2f(0.5));
    let at = q.n.yz & vec2<i32>(3);
    return at.y == own.y && (at.x == own.x || (a.y < chart.trades[2].y && at.x == 3 - own.x)) && !plan_forge(q);
}
fn plan_leaning(q: Lies) -> vec3<i32> {
    let a = thrown(q.n, 41u);
    let b = thrown(q.n, 42u);
    var own = a.y;
    if (a.x < 0.45) { own = thrown(q.ward, 40u).x; }
    if (plan_forge(q)) { return vec3<i32>(3, 3, plan_thrown(b.y)); }
    return vec3<i32>(plan_thrown(own), plan_thrown(b.x), plan_thrown(b.y));
}

// The roofs of the whole city, of every trade as often as it comes.
fn plan_mean() -> vec3f {
    var sum = vec3f(0.0);
    var from_ = 0.0;
    for (var k = 0; k < 9; k++) {
        var to = 1.0;
        if (k < 8) { to = chart.trades[k / 4][k % 4]; }
        sum += (to - from_) * spread(chart.mean.rgb, k);
        from_ = to;
    }
    return sum;
}

struct Afar { colour: vec3f, street: f32 }

// The city from further out than its map goes, as far as one likes: `fp`, metres a pixel.
fn plan_afar(d: vec3f, fp: f32) -> Afar {
    let q = plan_lies(d, fp);
    let floor_ = between_houses();
    var street = 0.0;
    let lean = plan_leaning(q);
    var roofs = 0.60 * spread(chart.mean.rgb, lean.x) + 0.24 * spread(chart.mean.rgb, lean.y) + 0.16 * spread(chart.mean.rgb, lean.z);
    let core = plan_core(q);
    if (core) { roofs = mix(roofs, spread(chart.mean.rgb, 1), 0.13); }
    // (A land of works is wide enough to be told from further out.)
    let calm = select(vec2f(4000.0, 13000.0), vec2f(9000.0, 26000.0), lean.x == 3);
    if (fp > calm.x) { roofs = mix(roofs, plan_mean(), smoothstep(calm.x, calm.y, fp)); }
    // (Its avenues and its lots, for as long as a pixel can tell.)
    let fine = 1.0 - smoothstep(900.0, 1600.0, fp);
    if (fine > 0.0) {
        let l = plan_lines(q, d, fp);
        street = l.cover * fine;
        if (fp < 1400.0) {
            deal(q.n, 1000u + l.piece);
            let one = unit();
            var trade = select(select(lean.z, lean.y, one < 0.84), lean.x, one < 0.60);
            if (core && l.central) { trade = 1; }
            let zone = vec2f(unit(), unit());
            roofs = mix(roofs, spread(roofs_of(zone), trade), fine * (1.0 - smoothstep(250.0, 1400.0, fp)));
        }
    }
    street = max(mix(0.055, street, fine), q.avenue);
    return Afar(mix(mix(floor_, roofs, chart.mean.w) * plan_tint(q, fp), floor_, street), street);
}
