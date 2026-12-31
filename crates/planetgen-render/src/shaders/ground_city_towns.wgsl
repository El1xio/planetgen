// ---------------------------------------------------------------- the towns of glass, the towns to come
// Style 7: sheer towers over podiums and slabs of flats, signs, screens, lines of light. Style 8: pale shells
// over terraces planted with gardens. What the generator codes as a sign (matter 42, `signs` in atelier.py)
// may there be leaves, a pitch or a landing pad too (recettes_verre.py, recettes_utopie.py).

fn of_glass() -> bool { return city_style() == 7; }
fn to_come() -> bool { return city_style() == 8; }
// Style 9: blind towers of steel, a few hard lights.
fn of_steel() -> bool { return city_style() == 9; }

// Of the towns of glass: ice, pale ice, warm white, a warmer one, then blues where others have red, magenta, green and
// violet, white floodlight.
const PANE_HUES: array<vec3f, 9> = array<vec3f, 9>(vec3f(0.30, 0.62, 1.0), vec3f(0.30, 0.78, 1.0), vec3f(1.0, 0.76, 0.50), vec3f(1.0, 0.66, 0.36), vec3f(0.42, 0.70, 1.0), vec3f(0.40, 0.56, 1.0), vec3f(0.24, 0.72, 0.95), vec3f(0.30, 0.46, 1.0), vec3f(1.05, 1.25, 1.45));
// Of the towns to come: cyan, warm white, amber, orange, white floodlight, red, green, violet.
const SHELL_HUES: array<vec3f, 8> = array<vec3f, 8>(vec3f(0.06, 0.82, 0.95), vec3f(1.0, 0.80, 0.56), vec3f(1.0, 0.52, 0.10), vec3f(1.0, 0.27, 0.04), vec3f(1.15, 1.20, 1.25), vec3f(1.0, 0.05, 0.03), vec3f(0.14, 0.95, 0.42), vec3f(0.42, 0.24, 1.0));

fn town_hue(which: i32, own: vec2f) -> vec3f {
    if (to_come()) { return SHELL_HUES[which & 7]; }
    if (which >= 10) { return PANE_HUES[array<i32, 8>(0, 1, 3, 0, 6, 5, 8, 1)[(which + i32(own.x * 64.0)) & 7]]; }
    return PANE_HUES[min(which, 8)];
}

// ---- what they are made of

// (All of the one hue of their planet, a few shades of it; ports paler.)
fn panes_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let hue = panes_hue(G.rock.rgb);
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let k = fract(own.y * 19.3);
    let worn = 0.90 + 0.20 * fract(own.y * 5.3);
    // Tiles of the flats; cladding, now and then a dark one; metal of the frames.
    var tile = hue * mix(0.34, 0.48, k) * worn;
    var clad = hue * select(mix(0.32, 0.48, h), 0.13, h > 0.90) * worn;
    var frame = hue * select(mix(0.34, 0.52, k), 0.085, k > 0.80);
    if (of_port) { tile = vec3f(0.54, 0.55, 0.555); clad = vec3f(0.57, 0.58, 0.585); frame = vec3f(0.60, 0.61, 0.62); }
    let steel = hue * 0.34 * worn;
    var alb = clad;
    switch (id) {
        case 0: { alb = tile; }
        case 1: { alb = frame; }
        case 3: { alb = mix(frame, clad, step(0.6, h)); }
        case 4: { alb = select(panes_roof(own, G.rock.rgb), vec3f(0.400, 0.400, 0.395), of_port); }
        case 5: { alb = hue * 0.215; }
        case 6: { alb = mix(frame, vec3f(0.66, 0.67, 0.68), 0.6); }
        case 7: { alb = select(steel, hue * 0.088, h > 0.62); }
        case 8: { alb = hue * 0.30 * worn; }
        case 9: { alb = hue * 0.118; }
        default: {}
    }
    return Made(clad, vec3f(0.12, 0.125, 0.13), vec3f(0.42, 0.43, 0.44), alb, 0.0);
}

// Of the towns of steel: a grey, blue in the cold, that each house has a little lighter or darker, or another metal.
fn steel_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let c = city_stone(G.rock.rgb);
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let worn = fract(own.y * 5.3);
    var plate = mix(vec3f(0.056, 0.073, 0.094), c * vec3f(0.48, 0.55, 0.63), 0.22) * (0.62 + 0.60 * worn);
    if (h > 0.80) { plate *= vec3f(0.58, 0.58, 0.60); }
    if (h < 0.12) { plate *= 1.35; }
    let metal = steel_metal(own, tone.xy);
    plate = mix(plate, metal.rgb * (0.80 + 0.36 * worn), metal.w);
    let bare = vec3f(0.30, 0.315, 0.33);
    var alb = plate;
    switch (id) {
        case 0: { alb = plate * 0.94; }
        case 2: { alb = plate * 1.08; }
        case 3: { alb = mix(plate, vec3f(0.066, 0.080, 0.096), 0.45 * metal.w) * 0.90; }
        case 4: { alb = steel_roof(own, tone.xy); }
        case 5: { alb = mix(plate, vec3f(0.135, 0.140, 0.146), 0.6) * 0.85; }
        case 6: { alb = plate * 0.86; }
        case 7: { alb = vec3f(0.070, 0.077, 0.085); }
        case 8: { alb = mix(plate, bare * 0.5, 0.35); }
        case 9: { alb = vec3f(0.075, 0.082, 0.090); }
        default: {}
    }
    return Made(plate * 1.2, plate * 0.5, bare, alb, 0.0);
}

// What coated glass sends back: the hue of the planet, lighter or darker by houses, one in eight silvered. (`f0` of a mirror.)
fn pane_coat(own: vec2f) -> vec3f {
    let h = fract(own.x * 17.7 + own.y * 5.9);
    if (h > 0.875) { return panes_hue(G.rock.rgb) * 0.31; }
    return G.rock.rgb / max(dot(G.rock.rgb, vec3f(0.30, 0.55, 0.15)), 1e-3) * mix(0.12, 0.22, h);
}

// (Whether what is drawn is a starport, or its control tower: never of the dark houses.)
var<private> of_port: bool = false;
fn shells_made(id: i32, tone: vec3f, own: vec2f, quarter: f32) -> Made {
    let c = city_stone(G.rock.rgb);
    let h = fract(own.x * 7.7 + own.y * 3.1);
    let worn = 0.90 + 0.18 * fract(own.y * 5.3);
    // Cast stone, nearly white; greyer or sandier by districts, some houses of slate.
    var cast_ = c * mix(vec3f(0.97, 0.98, 1.0), vec3f(0.98, 0.91, 0.80), clamp(0.35 + 0.9 * (fract(tone.x * 5.0) - 0.5) + 0.4 * (h - 0.5), 0.0, 1.0)) * 0.92;
    if (h > 0.90 && !of_port) { cast_ = mix(c, vec3f(dot(c, vec3f(0.33))), 0.8) * vec3f(0.20, 0.215, 0.235); }
    cast_ *= worn;
    let slate = mix(G.beach.rgb, vec3f(0.085, 0.092, 0.100), 0.6);
    let steel = vec3f(0.185, 0.190, 0.195) * worn;
    var alb = cast_;
    switch (id) {
        case 0: { alb = cast_ * 0.94; }
        case 1: { alb = cast_ * vec3f(0.96, 0.98, 1.0); }
        case 3: { alb = mix(cast_, slate, 0.30); }
        case 4: { alb = shells_roof(own, tone.xy) * mix(vec3f(1.0), c / max(dot(c, vec3f(0.33)), 1e-3), 0.3); }
        case 5: { alb = mix(cast_, vec3f(0.36, 0.33, 0.28), 0.45) * 0.80; }
        case 6: { alb = cast_ * 1.03; }
        case 7: { alb = steel; }
        case 8: { alb = mix(slate, steel, 0.5); }
        case 9: { alb = slate * 1.15; }
        default: {}
    }
    return Made(cast_, slate, steel * 1.5, alb, 0.0);
}
// The stripe and the other paints of the shells, by houses.
fn shells_paint(own: vec2f) -> vec3f {
    let h = fract(own.x * 13.7);
    if (h < 0.62) { return mix(vec3f(0.62, 0.215, 0.028), G.trop.rgb, 0.35); }
    if (h < 0.80) { return vec3f(0.66, 0.36, 0.045); }
    if (h < 0.92) { return vec3f(0.045, 0.255, 0.265); }
    return vec3f(0.62, 0.61, 0.58);
}

// ---- their windows

// (On the new worlds a house has its own light: cold offices, warm flats, few of both.)
fn by_house(h: f32, own: vec2f) -> f32 {
    if (city_style() < 7) { return h; }
    let k = fract(own.y * 37.7 + own.x * 11.3);
    if (k < 0.36) { return h * 0.58; }
    if (k < 0.80) { return 0.40 + 0.595 * h; }
    return h;
}

fn town_window(h: f32) -> vec3f {
    if (to_come()) {
        if (h < 0.50) { return vec3f(1.0, 0.76, 0.46); }
        if (h < 0.82) { return vec3f(0.80, 0.94, 1.0); }
        return u.city2.rgb;
    }
    if (of_steel()) { return select(select(vec3f(0.84, 0.94, 1.0), vec3f(1.0, 0.82, 0.56), h > 0.45), vec3f(1.0, 0.50, 0.16), h > 0.86); }
    if (h < 0.34) { return vec3f(0.80, 0.92, 1.0); }
    if (h < 0.60) { return vec3f(1.0, 0.90, 0.74); }
    if (h < 0.95) { return vec3f(1.0, 0.70, 0.40); }
    return PANE_HUES[i32(h * 997.0) & 7] * 0.8;
}
// How many are lit, how strongly.
fn town_lights(id: i32, own: vec2f, high: f32) -> vec2f {
    let h = fract(own.y * 7.9 + own.x * 3.3);
    let low = mix(0.80, 1.05, smoothstep(DECK_AT + 60.0, DECK_AT - 60.0, high)) * mix(1.0, 1.35, smoothstep(250.0, 700.0, high));
    if (id == 5) { return vec2f(0.95, 0.14); }
    if (of_steel()) {
        // (There are so few that those there are, are lit; many a house shows none.)
        if (id == 4 || id == 8) { return vec2f(0.25, 0.14); }
        if (id == 9) { return vec2f(0.45, 0.26); }
        return vec2f(select(select(0.42, 0.75, h > 0.62), 0.05, h < 0.30), select(0.20, 0.13, id == 3));
    }
    if (id == 9) { return vec2f(0.75, 0.30); }
    if (id == 8) { return vec2f(0.20, 0.12); }
    if (to_come()) {
        let awake = select(select(0.17, 0.42, h > 0.76), 0.05, h < 0.28);
        if (id == 4) { return vec2f(0.30, 0.10); }
        // (Rows of tiny ones along the shells: all of them.)
        if (id == 6) { return vec2f(0.70, 0.26); }
        return vec2f(min(awake * low, 0.95), 0.13);
    }
    let awake = select(select(0.17, 0.44, h > 0.78), 0.035, h < 0.30);
    if (id == 4) { return vec2f(0.25, 0.10); }
    // (Flats: here one, there one. Offices: by floors.)
    return vec2f(min(awake * low * select(1.0, 0.85, id == 0), 0.95), select(0.115, 0.15, id == 0));
}

// ---- walls of glass from floor to floor (matter 43)

fn glass_wall(i: PlantOut, N: vec3f, v: vec3f, uv_x: vec2f, uv_y: vec2f, axes: Axes, dist: f32, own: vec2f, L: Light, night: f32) -> vec3f {
    // (Floors are level whatever the wall does.)
    let up_ = N.y > 0.70;
    let uv = vec2f(i.uv.x + floor(own.x * 97.0) * 1.5, select(i.model.y, i.uv.y, up_));
    let fu = max(length(vec2f(uv_x.x, uv_y.x)), 1e-4);
    let fv = max(length(vec2f(uv_x.y, uv_y.y)), 1e-4);
    let f = max(fu, fv);
    let side = select(1.5, 3.0, fract(own.y * 13.9) > 0.55);
    let cell = floor(uv / vec2f(side, 4.0));
    let q = uv - cell * vec2f(side, 4.0);
    let pane = grain3(vec3f(cell, own.x * 91.0));
    let near_ = smoothstep(1.4, 0.3, f);
    let n = normalize(N + (pane - 0.5) * 0.016 * near_);
    let nv = clamp(dot(n, v), 0.02, 1.0);
    let open = 0.30 + 0.70 * i.part.y / (1.0 - 0.45 * (1.0 - i.part.y));
    let coat = pane_coat(own);
    let fr = coat + (1.0 - coat) * pow(1.0 - nv, 5.0);
    // Behind the pane: rooms one hardly makes out by day, blinds here and there, the edge of each floor.
    let floor_ = smoothstep(0.95 + fv, 0.95 - fv, q.y);
    let blind = step(0.72, pane.z) * smoothstep(3.9 - 2.6 * pane.x, 4.0 - 2.6 * pane.x, q.y) * near_;
    var within = mix(vec3f(0.016, 0.021, 0.025), vec3f(0.15, 0.15, 0.145), 0.55 * blind) + vec3f(0.018) * floor_;
    if (!up_ && f < 0.34) {
        look_inside(uv, way_to(axes, N, v, 6.0), own, f);
        within = mix(within, behind.rgb * 0.17 * exp(-2.6 * far_in) + vec3f(0.018) * floor_, behind.a * (1.0 - floor_));
    }
    // (The coat itself is seen, too: not all that comes back is a mirror.)
    var c = (within + coat * 0.13) * around(n, L) * open;
    c += city_seen(reflect(-v, n), L, 0.06) * fr * open * mix(1.0, 0.86, floor_);
    let nl = dot(n, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5) {
        let s = i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N);
        c += L.sun * s * (glint_of(n, v, G.sun.xyz, 0.022 + 0.05 * smoothstep(0.1, 2.0, f), coat) * 0.8 + (within + coat * 0.13) / PI * nl);
    }
    // Mullions; every tenth floor or so a band of louvres.
    let line = min(min(q.x, side - q.x), min(q.y, 4.0 - q.y));
    let bars = smoothstep(0.05 + fu, 0.0, line) * smoothstep(0.7, 0.10, f);
    let plant = f32(!up_) * step(fract((cell.y + floor(own.y * 11.0)) / 22.0), 0.06);
    let metal = select(vec3f(0.30, 0.31, 0.32), vec3f(0.05, 0.053, 0.058), fract(own.x * 5.7) > 0.5) * around(N, L) * open;
    c = mix(c, metal + 0.5 * c, 0.75 * bars);
    c = mix(c, metal * (0.45 + 0.35 * mix(0.5, step(0.5, fract(q.y * 3.0)), smoothstep(0.5, 0.1, fv))), plant);
    if (night > 0.0 && !up_) {
        let eve = clamp(night / max(u.city.w * u.sun.w, 1e-4), 0.0, 1.0);
        let h = fract(own.y * 7.9 + own.x * 3.3);
        let share = select(select(0.20, 0.50, h > 0.76), 0.05, h < 0.28) * mix(1.0, 1.3, smoothstep(250.0, 700.0, i.model.y));
        // (By offices, some panes wide.)
        let room = grain3(vec3f(floor(cell.x / 4.0), cell.y, own.x * 57.0)).x;
        let seen_ = smoothstep(0.75, 0.95, q.y / max(0.95, 1e-3)) * smoothstep(4.0, 3.9 - fv, q.y);
        let glass = mix(0.72, seen_, smoothstep(2.5, 0.8, fv)) * (1.0 - 0.8 * bars) * (1.0 - plant);
        c += windows_lit(uv, glass, room, vec2f(floor(cell.x / 4.0), 3.0), own, fu, fv, min(share, 0.9), eve) * 0.13 * u.city.w * u.sun.w * (1.0 - 0.6 * fr);
    }
    return c;
}

// ---- all that shines

// A sheet of light that moves: folds, bars or discs, in the colours of the house. `f`: of a pixel.
fn moving_picture(c: vec2f, which: i32, own: vec2f, f: f32, fixed_: bool) -> vec3f {
    let t = u.cam.w;
    let mine = select(own, vec2f(0.37, 0.61), fixed_);
    let s = f32(which) * 3.7 + 11.0 * floor(mine.x * 8.0);
    let h = grain3(vec3f(f32(which), floor(mine * 61.0)));
    let a = town_hue(array<i32, 8>(0, 5, 1, 7, 3, 0, 6, 2)[i32(h.x * 7.99)], own);
    let b = town_hue(array<i32, 8>(7, 1, 2, 4, 5, 6, 0, 3)[i32(h.y * 7.99)], own);
    var col = vec3f(0.0);
    let e = 1.3 * f;
    let kind = (which + i32(mine.y * 16.0)) % 3;
    if (kind == 0) {
        var p = c * 0.55;
        p += 0.55 * vec2f(sin(p.y * 1.9 + s + t * 0.11), sin(p.x * 1.6 - s + t * 0.09));
        p += 0.35 * vec2f(sin(p.y * 3.1 - s * 2.0 - t * 0.07), sin(p.x * 3.7 + s));
        let v = sin(p.x * 2.2 + p.y * 1.3 + s) + 0.6 * sin(p.y * 2.9 - p.x * 1.1 + t * 0.15);
        let band = fract(v * 1.1 + t * 0.02);
        col = mix(a * 0.10, a * 0.50, smoothstep(0.30 - e, 0.30 + e, band));
        col = mix(col, mix(b, vec3f(0.85, 0.92, 1.0), 0.35) * 0.48, smoothstep(0.66 - e, 0.66 + e, band));
    } else if (kind == 1) {
        // A disc that rises over lines, and its glow.
        let o = c - vec2f(3.5 + 1.6 * sin(s), 3.5 + 0.9 * sin(t * 0.09 + s));
        let d = length(o);
        col = mix(b * 0.26, a * 0.08, clamp(c.y / 7.0, 0.0, 1.0)) + a * 0.22 * exp(-max(d - 1.6, 0.0) * 1.1);
        col = mix(col, mix(a, vec3f(1.0, 0.94, 0.86), 0.5) * 0.62, smoothstep(1.6 + e, 1.6 - e, d) * mix(1.0, smoothstep(0.35 - e, 0.35 + e, fract(o.y * 2.2 + t * 0.05)), step(o.y, 0.1)));
    } else {
        // Columns that come and go.
        let x = floor(c.x * 1.6);
        let g = grain3(vec3f(x, s, 2.0));
        let tall = 1.0 + 5.5 * (0.5 + 0.5 * sin(t * (0.15 + 0.3 * g.x) + 9.0 * g.y));
        let on = smoothstep(tall + e, tall - e, c.y) * smoothstep(0.08, 0.08 + 2.0 * e, fract(c.x * 1.6));
        col = mix(b * 0.05, mix(a, b, g.z) * (0.16 + 0.42 * c.y / tall), on);
    }
    // (Its points, close by.)
    let dots = c * 14.0 - floor(c * 14.0) - 0.5;
    return col * mix(1.0, 1.9 * smoothstep(0.52, 0.22, length(dots)), smoothstep(0.05, 0.015, f));
}

// A net of points of light laid over a whole wall: lines that cross in triangles, a picture going slowly
// over them. `c`: in sides of a triangle.
fn light_net(c: vec2f, which: i32, own: vec2f, f: f32, ball: bool) -> vec3f {
    let t = u.cam.w;
    let a = town_hue(10 + (which & 3), own);
    let g = 0.5 + 0.5 * sin(c.x * 0.13 + 1.7 * sin(c.y * 0.05 + t * 0.10) + t * 0.16 + own.x * 40.0);
    let w = 0.5 + 0.5 * sin(c.y * 0.19 - t * 0.35 + 1.3 * sin(c.x * 0.09));
    let img = mix(a, vec3f(0.85, 0.93, 1.0), 0.45 * w * w) * (0.05 + 0.95 * g * g);
    if (ball) {
        // (A lamp to each cell of it.)
        let q = fract(c) - 0.5;
        let r = max(0.20, 0.5 * f);
        return img * mix(0.30, 0.03 + 1.9 * smoothstep(r + f * 0.5, r * 0.5, length(q)) * min(1.0, 0.04 / (r * r)), smoothstep(1.1, 0.35, f)) * 0.8;
    }
    let p = vec3f(c.x * 1.1547, c.x * 0.57735 + c.y, c.y - c.x * 0.57735);
    let d = abs(p - round(p));
    let wide = 0.07;
    let l = clamp((vec3f(wide) - d) / max(f, 1e-3) + 0.5, vec3f(0.0), vec3f(1.0)) * min(vec3f(1.0), vec3f(2.0 * wide / max(f, 1e-3)));
    let lines = max(l.x, max(l.y, l.z));
    // (Where they cross, a lamp.)
    let knot = smoothstep(0.16 + f, 0.10, max(d.x, max(d.y, d.z)));
    let shown = smoothstep(0.9, 0.3, f);
    return img * mix(0.055, 0.006 + 0.55 * lines + 0.6 * knot, shown) * 0.55;
}

// Rows of letters: `ink` alight on the wall, or dark on a lit sheet.
fn town_letters(c: vec2f, which: i32, hue: vec3f, own: vec2f, f: f32, sheet: bool, fixed_: bool) -> vec3f {
    let tall = which >= 8;
    let h = grain3(vec3f(floor(c), f32(which) * 7.0 + floor(own.x * 61.0) * select(1.0, 0.0, fixed_)));
    let p = select(fract(c), fract(c).yx, tall);
    let shown = smoothstep(1.4, 0.45, f);
    let d = letter(p, h);
    let ink = clamp((0.055 - d) / f + 0.5, 0.0, 1.0);
    if (sheet) { return mix(hue * 0.42, hue * (0.62 - 0.57 * ink), shown); }
    return mix(hue * 0.30, (hue + 0.16) * ink * 1.15 + hue * (exp(-max(d - 0.05, 0.0) * 9.0) * 0.12 + 0.03), shown);
}

// A hall seen through its glass, two storeys high: a lit ceiling, a back wall, columns, people, plants. `c`: metres.
fn lit_hall(c: vec2f, which: i32, own: vec2f, f: f32) -> vec3f {
    let bay = floor(c.x / 6.0);
    let k = grain3(vec3f(bay, f32(which), floor(own.x * 61.0)));
    let warm = mix(vec3f(1.0, 0.74, 0.46), vec3f(0.80, 0.93, 1.0), step(0.62, fract(own.y * 9.1 + 0.13 * f32(which))));
    let y = clamp(c.y / 8.0, 0.0, 1.0);
    let shown = smoothstep(0.5, 0.12, f);
    var see_ = 0.20 + 0.50 * y * y;
    // (Lamps in the ceiling, panels on the wall.)
    see_ += 0.9 * step(0.90, y) * step(0.55, fract(c.x / 1.5)) * shown;
    see_ *= mix(1.0, mix(0.62, 1.12, step(0.5, fract(c.x / 3.0 + 0.5 * k.z))), shown * step(1.2, c.y));
    let pillar = smoothstep(0.42 + f, 0.42 - f, abs(c.x - (bay + 0.5) * 6.0));
    see_ *= 1.0 - 0.72 * pillar * shown;
    let slab = smoothstep(0.22 + f, 0.22 - f, abs(c.y - 4.1));
    see_ *= 1.0 - 0.8 * slab * step(k.y, 0.6) * shown;
    // Someone walks past, slowly.
    for (var j = 0; j < 2; j++) {
        let g = grain3(vec3f(bay, f32(j) + 5.0, own.y * 91.0));
        let x = (fract(g.x + u.cam.w * 0.02 * (g.y - 0.5)) + bay) * 6.0;
        let q = vec2f(c.x - x, c.y - select(0.0, 4.35, j == 1));
        let who = max(abs(q.x) - 0.20, q.y - 1.68 - 0.1 * g.z);
        see_ *= mix(1.0, 0.10, step(g.z, 0.7) * step(0.0, q.y) * smoothstep(f, -f, who) * shown);
    }
    var col = warm * see_;
    let leaf = noised(vec3f(c * 1.7, k.x * 60.0), 1024).x + 0.35 - 0.55 * abs(c.y - 1.3);
    col = mix(col, vec3f(0.03, 0.12, 0.03) * (0.4 + y), step(0.62, k.z) * smoothstep(0.0, 0.25, leaf) * shown);
    return col * 0.20;
}

// A disc, rings, a globe of meridians, a figure in lines: light standing free. `p`: 0 to 1.
fn hologram(p: vec2f, which: i32, own: vec2f, f: f32) -> vec3f {
    let t = u.cam.w;
    let q = p * 2.0 - 1.0;
    let r = length(q);
    let a = atan2(q.y, q.x);
    let e = max(f * 2.0, 0.010);
    let hue = town_hue(select(array<i32, 4>(0, 2, 0, 7)[which & 3], 0, own.x < 0.3), own);
    var on = 0.0;
    let line = array<f32, 3>(0.92, 0.70, 0.45);
    for (var k = 0; k < 3; k++) {
        let turn = fract(a / 6.2831853 * f32(3 + 2 * k) + t * 0.03 * f32(1 - 2 * (k & 1)) + own.y);
        on += smoothstep(e * 1.6, 0.0, abs(r - line[k])) * mix(0.35, 1.0, step(0.25 + 0.15 * f32(k), turn));
    }
    if ((which & 1) == 0) {
        // The globe: meridians that turn.
        let z = sqrt(max(0.40 * 0.40 - r * r, 0.0));
        if (z > 0.0) {
            let lon = atan2(q.x, z) + t * 0.15;
            let lat = asin(clamp(q.y / 0.40, -1.0, 1.0));
            on += 0.8 * (smoothstep(0.10, 0.02, abs(fract(lon * 1.9099) - 0.5)) + smoothstep(0.10, 0.02, abs(fract(lat * 1.9099) - 0.5)));
            on += 0.35 * step(0.02, noised(vec3f(lon * 1.6, lat * 2.0, 7.0 * own.x), 1024).x);
        }
    } else {
        // Bars all round, as those of a sound.
        let n = floor(a * 11.459);
        let g = grain3(vec3f(n, own.x * 31.0, 1.0)).x;
        let long = 0.48 + 0.18 * (0.5 + 0.5 * sin(t * 1.3 + 40.0 * g));
        on += step(0.47, r) * step(r, long) * step(0.35, fract(a * 11.459));
        on += smoothstep(e * 1.5, 0.0, abs(max(abs(q.x), abs(q.y)) - 0.26));
    }
    let scan = 0.85 + 0.15 * sin(p.y * 220.0 + t * 5.0) * smoothstep(0.02, 0.005, f);
    return hue * (0.020 * (1.0 - r * 0.6) + 0.62 * min(on, 1.6) * scan);
}

// Light on something plain and dull that has a place among the signs.
fn dull_lit(i: PlantOut, n: vec3f, N: vec3f, alb: vec3f, L: Light, night: f32, open: f32) -> vec3f {
    var c = alb * around(n, L) * open;
    let nl = dot(n, G.sun.xyz);
    if (nl > 0.0 && L.sun.r > 1e-5) { c += alb / PI * L.sun * nl * i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N); }
    return c + alb * mix(u.city.rgb, vec3f(1.0, 0.85, 0.66), 0.5) * night * 0.018;
}

// Whether a pixel falls between two leaves: fs_leafy (ground_city_tones.wgsl) heeds it.
var<private> cut_out: bool = false;

// The green of a lawn, `p` metres from the middle of its house. (The same in city_greens.wgsl, for its grass.)
fn lawn_green(p: vec2f) -> vec3f { return mix(vec3f(0.046, 0.078, 0.022), vec3f(0.092, 0.118, 0.036), 0.5 + 0.28 * sin(p.x * 0.17 + 1.9 * sin(p.y * 0.11)) + 0.22 * sin(p.y * 0.23 + 1.6 * sin(p.x * 0.07))); }

// Crowns, hedges and lawns.
fn leaves(i: PlantOut, N: vec3f, own: vec2f, fw: vec2f, L: Light, night: f32) -> vec3f {
    // (Leaves finer than their metres: 110 / 64.)
    let f = max(fw.x, fw.y) * 1.72;
    let place_ = floor(i.model.xz / 9.0);
    let h = grain3(vec3f(place_, own.x * 77.0));
    let p = vec3f(i.uv * 1.72, own.y * 40.0 + h.x * 9.0);
    let a = noised(p * vec3f(0.8, 0.8, 1.0), 1024) * smoothstep(3.0, 0.8, f);
    let b = noised(p * vec3f(3.1, 3.1, 1.0), 1024) * smoothstep(0.7, 0.18, f);
    let c = noised(p * vec3f(11.0, 11.0, 1.0), 4096) * smoothstep(0.18, 0.05, f);
    let lump = a.x * 0.9 + b.x * 0.7 + c.x * 0.5;
    // Cut out in leaves, more of them gone where it turns away: no outline is a straight line. (Not lawns.)
    if (N.y < 0.9 && f < 0.12) {
        let d = noised(p * vec3f(5.3, 5.3, 1.0) + 3.0, 1024).x + 0.6 * c.x + 0.5 * b.x;
        let turned_away = 1.0 - smoothstep(0.10, 0.62, abs(dot(N, normalize(G.eye.xyz - i.at))));
        if (d < mix(-0.95, -0.34 + 0.55 * turned_away, smoothstep(0.12, 0.04, f))) { cut_out = true; }
    }
    var green = mix(vec3f(0.040, 0.070, 0.022), vec3f(0.105, 0.125, 0.040), h.x);
    if (h.y > 0.86) { green = vec3f(0.150, 0.085, 0.028); }
    if (h.y > 0.96) { green = vec3f(0.230, 0.110, 0.120); }
    let kind = i32(floor(i.look.x / 10.0));
    // (The gardens have none but green ones: grown_of.)
    if (kind == 55 || kind == 63) { green = vec3f(0.050, 0.072, 0.023); }
    if (to_come()) { green = mix(green, lawn_green(i.model.xz), smoothstep(0.80, 0.90, N.y)); }
    // (Under the cold mist of the towns of steel it grows darker, and never lush.)
    if (of_steel()) { green = mix(green, vec3f(dot(green, vec3f(0.30, 0.55, 0.15))), 0.35) * vec3f(0.70, 0.76, 0.80); }
    let alb = max(green * (1.0 + 1.3 * lump), vec3f(0.006));
    let bump = vec3f(a.y + b.y + c.y, 0.0, a.z + b.z + c.z) * 0.45;
    let n = normalize(N - bump + vec3f(0.0, 0.10, 0.0));
    let open = clamp(0.62 + 0.9 * lump, 0.18, 1.1) * mix(0.70, 1.0, smoothstep(-0.6, 0.7, N.y));
    var col = dull_lit(i, n, N, alb, L, night, open);
    // (The sun through the leaves.)
    let through = max(-dot(n, G.sun.xyz), 0.0) * max(dot(normalize(i.at - G.eye.xyz), G.sun.xyz), 0.0);
    return col + alb * vec3f(1.3, 1.5, 0.5) * L.sun * through * 0.10 * i.look.w;
}

// A ground for some game: turf in mown bands or a red or blue floor, white lines. `p`: 0 to 1.
fn pitch(i: PlantOut, N: vec3f, own: vec2f, fw: vec2f, L: Light, night: f32) -> vec3f {
    let p = i.uv / BOARD;
    let f = max(max(fw.x, fw.y) / BOARD, 1e-4);
    let h = grain3(vec3f(own * 153.0, 1.0));
    var ground_ = mix(vec3f(0.052, 0.110, 0.030), vec3f(0.070, 0.135, 0.040), step(0.5, fract(p.x * 7.0)));
    if (h.x > 0.45) { ground_ = select(vec3f(0.055, 0.110, 0.065), vec3f(0.235, 0.060, 0.040), min(min(p.x, 1.0 - p.x), min(p.y, 1.0 - p.y)) < 0.13); }
    if (h.x > 0.75) { ground_ = select(vec3f(0.045, 0.110, 0.200), vec3f(0.060, 0.125, 0.085), min(min(p.x, 1.0 - p.x), min(p.y, 1.0 - p.y)) < 0.10); }
    let q = abs(p - 0.5);
    var d = abs(max(q.x, q.y) - 0.44);
    d = min(d, abs(q.x) + 10.0 * step(0.44, q.y));
    d = min(d, abs(length(p - 0.5) - 0.12));
    d = min(d, abs(max(abs(q.x - 0.44) - 0.10, q.y - 0.17)) + 10.0 * step(0.44, q.x));
    let w = 0.0045;
    let line = clamp((w - d) / f + 0.5, 0.0, 1.0) * min(1.0, 2.0 * w / f);
    let alb = mix(ground_, vec3f(0.62), line * 0.85) * (0.92 + 0.16 * noised(vec3f(p * 9.0, h.y * 30.0), 1024).x);
    // (Its floodlights.)
    return dull_lit(i, N, N, alb, L, night, 0.95) + alb * vec3f(0.85, 0.95, 1.0) * night * 0.055 * step(h.z, 0.6);
}

// Where one lands: rings and bars of paint on a dark floor, lamps let into it. `p`: 0 to 1.
fn landing_pad(i: PlantOut, N: vec3f, which: i32, own: vec2f, fw: vec2f, L: Light, night: f32) -> vec3f {
    let q = i.uv / BOARD * 2.0 - 1.0;
    let r = length(q);
    let a = atan2(q.y, q.x) / 6.2831853 + 0.5;
    let f = max(max(fw.x, fw.y) / BOARD * 2.0, 1e-4);
    let paint_ = select(vec3f(0.62, 0.25, 0.035), vec3f(0.60, 0.59, 0.56), fract(own.x * 9.3) > 0.6);
    var alb = mix(vec3f(0.150, 0.152, 0.155), vec3f(0.33, 0.32, 0.30), smoothstep(0.90 - f, 0.90 + f, r));
    let ring_ = smoothstep(0.045 + f, 0.045 - f, abs(r - 0.80));
    let inner = smoothstep(0.02 + f, 0.02 - f, abs(r - 0.52)) * step(0.22, fract(a * 6.0));
    // (Three petals of paint in the middle.)
    let arm = fract(a * 3.0) - 0.5;
    let petal = smoothstep(f, -f, max(abs(arm) * r * 2.0 - 0.13, abs(r - 0.27) - 0.12));
    alb = mix(alb, paint_, max(ring_, max(inner, petal)) * 0.9);
    alb *= 0.90 + 0.22 * noised(vec3f(i.uv * 6.0 / BOARD, own.y * 30.0), 1024).x;
    var c = dull_lit(i, N, N, alb, L, night, 0.95);
    let s = a * 24.0;
    let to = vec2f((fract(s) - 0.5) / 24.0 * 6.2831853 * r, r - 0.90);
    let size = max(0.014, f * 0.7);
    let run = 0.35 + 0.65 * step(0.75, fract(floor(s) / 24.0 * 3.0 - u.cam.w * 0.35));
    c += town_hue(select(0, 2, (which & 1) == 1), own) * exp(-dot(to, to) / (size * size)) * (0.014 * 0.014) / (size * size) * run * (0.10 * u.sun.w + 1.1 * night);
    return c;
}

// Sheets that drink the sun: one module to each unit of uv, six cells by ten under glass, in a frame of pale metal.
fn solar(i: PlantOut, N: vec3f, v: vec3f, own: vec2f, fw: vec2f, L: Light, night: f32) -> vec3f {
    let m = floor(i.uv);
    let q = i.uv - m;
    let h = grain3(vec3f(m, own.x * 83.0));
    let w = max(fw, vec2f(1e-4));
    // How much of a pixel each kind of line takes: never thinner than it is, only fainter.
    let edge = min(q, 1.0 - q);
    let rim = clamp((vec2f(0.028, 0.020) - edge) / w + 0.5, vec2f(0.0), vec2f(1.0)) * min(vec2f(1.0), vec2f(0.056, 0.040) / w);
    let frame = max(rim.x, rim.y);
    let c = q * vec2f(6.0, 10.0);
    let wc = w * vec2f(6.0, 10.0);
    let gap = abs(fract(c + 0.5) - 0.5);
    let wire = clamp((vec2f(0.045) - gap) / wc + 0.5, vec2f(0.0), vec2f(1.0)) * min(vec2f(1.0), vec2f(0.09) / wc);
    var alb = mix(vec3f(0.010, 0.018, 0.038), vec3f(0.014, 0.026, 0.055), h.x);
    alb = mix(alb, vec3f(0.115, 0.135, 0.165), 0.75 * max(wire.x, wire.y));
    alb = mix(alb, vec3f(0.46, 0.47, 0.48), frame);
    // No two are laid quite alike: each has a sky of its own.
    let n = normalize(N + (h - 0.5) * 0.030);
    let fr = (0.035 + 0.965 * pow(1.0 - clamp(dot(n, v), 0.02, 1.0), 5.0)) * (1.0 - frame);
    var col = dull_lit(i, N, N, alb, L, night, 0.95) + city_seen(reflect(-v, n), L, 0.08) * fr;
    if (dot(n, G.sun.xyz) > 0.0 && L.sun.r > 1e-5) {
        col += L.sun * i.look.w * tree_shade(i.at + N * 0.4 + G.sun.xyz * 0.3, N) * glint_of(n, v, G.sun.xyz, 0.05, vec3f(0.035)) * (1.0 - frame);
    }
    return col;
}

// What is painted whole on a board (a pitch, a pad, a hologram) goes from 0 to this over it.
const BOARD: f32 = 16.0;

// All of matter 42 in these towns. `fw`: how much of its uv a pixel covers.
fn town_shine(i: PlantOut, N: vec3f, v: vec3f, own: vec2f, fw: vec2f, dist: f32, L: Light, kind: i32, night: f32) -> vec3f {
    let code = i32(i.part.y * 85.0 + 0.5);
    let what = code / 17;
    let which = code % 17;
    let f = max(max(fw.x, fw.y), 1e-4);
    let fixed_ = kind == 20;
    let strong = 0.10 * u.sun.w + 0.62 * night;
    if (what == 0) {
        if (which == 14) { return solar(i, N, v, own, fw, L, night); }
        if (which == select(15, 16, to_come())) { return leaves(i, N, own, fw, L, night); }
        if (to_come() && which == 15) { return pitch(i, N, own, fw, L, night); }
        if (which == 16) {
            // A pool lit from its bottom, or a roof of glass over a hall.
            let t = u.cam.w * 0.5;
            let a = noised(vec3f(i.uv * 0.9 + t * 0.2, t * 0.4), 1024);
            let n = normalize(N + vec3f(a.y, 0.0, a.z) * 0.012 * smoothstep(1.2, 0.3, f));
            let nv = clamp(dot(n, v), 0.02, 1.0);
            let web = 0.75 + 0.8 * abs(a.x) * smoothstep(1.0, 0.3, f);
            return vec3f(0.020, 0.105, 0.125) * (around(N, L) + L.sun / PI * max(G.sun.y, 0.0) * i.look.w * 0.8) + city_seen(reflect(-v, n), L, 0.04) * (0.02 + 0.98 * pow(1.0 - nv, 5.0)) + vec3f(0.03, 0.44, 0.58) * web * night * 0.055;
        }
        let red = select(which == 9, which == 5, to_come());
        if (red) { return vec3f(1.0, 0.05, 0.03) * strong * (0.12 + 1.3 * smoothstep(0.55, 0.85, sin(u.cam.w * 2.0 + own.x * 40.0))); }
        // (Sheets of it laid on the decks of the steel towns: work light, not a signal.)
        return (town_hue(which, own) + 0.08) * strong * 0.95 * select(1.0, 0.30, of_steel() && N.y > 0.7);
    }
    if (what == 1 || what == 2) {
        // (On the towns of glass as on the racks: rose, blue, white, amber, ice, red, green, white.)
        let hue = town_hue(select(array<i32, 8>(5, 1, 2, 3, 0, 4, 6, 8)[which & 7], which & 7, to_come()), own);
        return town_letters(i.uv, which, hue, own, f, what == 2, fixed_) * strong;
    }
    if (what == 3) {
        if (of_steel()) {
            // (Pale, slow, nearly white.)
            let t = u.cam.w * 0.12;
            let a = noised(vec3f(i.uv * vec2f(0.35, 0.9), t + own.x * 40.0), 1024).x;
            let row = mix(1.0, 0.80 + 0.35 * step(0.5, fract(i.uv.y * 5.0)), smoothstep(0.25, 0.06, f));
            return mix(vec3f(0.72, 0.74, 1.0), vec3f(0.80, 0.93, 1.0), fract(own.y * 9.1)) * (0.80 + 0.45 * a) * row * strong;
        }
        if (which < 8) { return moving_picture(i.uv, which, own, f, fixed_) * strong; }
        if (to_come()) {
            if (which >= 12) { return landing_pad(i, N, which, own, fw, L, night); }
            // (Behind it, as far as one can tell, the sky.)
            let veil = city_seen(vec3f(-v.x, max(-v.y, 0.15), -v.z), L, 0.5) * 0.62;
            return veil + hologram(i.uv / BOARD, which, own, f / BOARD) * (0.13 * u.sun.w + 0.70 * night);
        }
        // (By day hardly more than the dark glass it hangs on.)
        let nv = clamp(dot(N, v), 0.02, 1.0);
        let glass_ = city_seen(reflect(-v, N), L, 0.12) * (pane_coat(own) + 0.8 * pow(1.0 - nv, 5.0)) + vec3f(0.012, 0.014, 0.016) * around(N, L);
        return glass_ + light_net(i.uv, which, own, f, which >= 12) * (0.010 * u.sun.w + 0.70 * night);
    }
    if (which < 8 && !to_come()) { 
        let sign_ = neon_sign(code, i.uv, fw, own, fixed_) * strong * 0.55;
        // (Shops keep some of their own colours, drawn towards the hue of the planet.)
        return mix(sign_, town_hue(which & 3, own) * dot(sign_, vec3f(0.4)), select(0.0, 0.45, of_glass()));
    }
    if (which < 8) { return lit_hall(i.uv, which, own, f) * vec3f(0.92, 1.0, 1.08) * (0.16 * u.sun.w + 0.85 * night); }
    if (!to_come()) { return lit_hall(i.uv, which, own, f) * (0.12 * u.sun.w + 0.80 * night); }
    // The core of a colossus: light that climbs behind its ribs, storey over storey.
    let t = u.cam.w;
    let up_ = noised(vec3f(i.uv.x * 0.09, i.uv.y * 0.030 - t * 0.22, own.x * 30.0), 1024).x + 0.5 * noised(vec3f(i.uv.x * 0.31, i.uv.y * 0.08 - t * 0.6, own.y * 30.0), 1024).x * smoothstep(6.0, 1.5, f);
    let bar = mix(0.62, step(0.32, fract(i.uv.y / 8.0)), smoothstep(4.0, 1.2, f));
    let hue = mix(town_hue(select(0, 2, (which & 1) == 1), own), vec3f(1.0, 0.97, 0.92), clamp(0.35 + 0.9 * up_, 0.0, 0.9));
    return hue * (0.10 + 0.75 * smoothstep(-0.35, 0.55, up_)) * bar * (0.10 * u.sun.w + 0.55 * night);
}

// Small lamps: warm, some of them white.
fn town_lamp(own: vec2f, night: f32) -> vec3f {
    return mix(vec3f(1.0, 0.66, 0.36), vec3f(0.86, 0.94, 1.0), step(0.55, fract(own.y * 9.7))) * (0.06 * u.sun.w + 0.42 * night);
}

// What signs and shop windows throw on the walls round them, low down.
fn town_glow(n: vec3f, alb: vec3f, open: f32, high: f32, own: vec2f, night: f32) -> vec3f {
    if (night <= 0.0) { return vec3f(0.0); }
    let a = town_hue(select(10, 0, to_come()), own);
    let b = select(vec3f(1.0, 0.74, 0.48), vec3f(1.0, 0.66, 0.34), to_come());
    let side = clamp(0.5 + 0.5 * n.x * cos(own.y * 6.28) + 0.5 * n.z * sin(own.y * 6.28), 0.0, 1.0);
    return alb * mix(b, a, side * 0.7 * (1.0 - 0.8 * max(n.y, 0.0))) * open * night * 0.013 * exp(-max(high - 60.0, 0.0) / 120.0);
}
