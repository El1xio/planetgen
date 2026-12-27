// The buildings from the street and from the air (parts 20 and on of flora.rs): glass, stone, floors
// and windows, some of them lit at night.

fn grid_line(x: f32, half_: f32, fp: f32) -> f32 {
    // Share of a pixel covered by lines at each whole x of half-width `half_` (in units of x).
    let d = abs(fract(x - 0.5) - 0.5);
    return mix(clamp((half_ - d) / max(fp, 1e-4) + 0.5, 0.0, 1.0), min(2.0 * half_, 1.0), smoothstep(0.35, 0.9, fp));
}

fn city_leaf(tint: f32) -> vec3f { return mix(G.wood.rgb, G.dry.rgb, 0.15 + 0.4 * fract(tint * 3.1)) * 0.85; }

fn house(i: PlantOut) -> vec4f {
    let rel = i.at - G.eye.xyz;
    let dist = length(rel);
    let v = -rel / dist;
    let fp = dist * u.screen.z;
    let kind = i32(floor(i.look.x / 10.0));
    let yaw = i.look.x - f32(kind) * 10.0;
    let part = i.part.x;
    let tint = i.look.y;
    let own = i.tone.w;
    var n = normalize(i.normal);
    let c = cos(yaw);
    let s = sin(yaw);
    let mn = vec3f(c * n.x + s * n.z, n.y, -s * n.x + c * n.z);
    let L = light_at(vec3f(0.0, 1.0, 0.0));
    let night = city_night();
    let y = i.model.y;
    let glare = abs(dot(v, n));
    let foot = fp / max(glare, 0.18);
    var alb = i.tone.rgb;
    var gloss = 0.0;
    var glow = vec3f(0.0);
    let shade = i.look.w * tree_shade(i.at + n * 0.4 + G.sun.xyz * 0.3, n);
    // Down in the street there is little sky.
    let sky_ = mix(0.45, 1.0, smoothstep(0.0, 70.0, y));
    if (part < 20.5) {
        let round_ = kind == 2 || kind == 7;
        // Along the wall, metres.
        let u_ = select(select(i.model.x, i.model.z, abs(mn.x) > abs(mn.z)), atan2(mn.z, mn.x) * length(i.model.xz), round_);
        let style = fract(tint * 7.3 + own * 3.1);
        let storey = select(3.9, 3.2, style > 0.62);
        let bay = select(select(1.5, 3.0, style > 0.35), 2.6, style > 0.62);
        // (The storeys begin above the shops.)
        let shop = smoothstep(4.62, 4.52, y);
        let up_y = y - 4.55;
        let floor_ = select(floor(up_y / storey), -1.0, up_y < 0.0);
        let win = select(floor(u_ / bay), floor(u_ / (bay * 2.0)) + 0.5, up_y < 0.0);
        let fy = foot / storey;
        let fx = foot / bay;
        var glass = 1.0;
        if (style <= 0.62) {
            // Curtain of glass: thin mullions, the edge of each floor.
            glass = (1.0 - grid_line(up_y / storey, 0.11, fy)) * (1.0 - grid_line(u_ / bay, 0.035, fx));
        } else {
            // Windows in a wall.
            glass = (1.0 - grid_line(up_y / storey, 0.27, fy)) * (1.0 - grid_line(u_ / bay, 0.24, fx));
        }
        // Shop fronts along the street.
        glass = mix(glass, 1.0 - grid_line(u_ / (bay * 2.0), 0.05, fx * 0.5), shop) * smoothstep(0.42, 0.50, y);
        let wall = i.tone.rgb * (0.86 + 0.28 * lot_tone(vec2<i32>(i32(floor_), 7))) * (1.0 - 0.25 * smoothstep(12.0, 0.0, y));
        let h = lot_tone(vec2<i32>(i32(win * 2.0), i32(floor_) + i32(tint * 8191.0)));
        let near_ = smoothstep(0.8, 0.3, max(fx, fy));
        // Behind the panes: blinds half drawn, dim rooms.
        let room = mix(vec3f(0.035, 0.042, 0.050), mix(vec3f(0.12, 0.115, 0.105), i.tone.rgb * 0.3, own), step(0.72, h) * near_ * 0.7);
        alb = mix(wall, room, glass);
        // The panes stand back in the wall: shade under the lintel, light on the sill, a frame.
        let in_y = fract(up_y / storey);
        let in_x = abs(fract(u_ / bay) - 0.5);
        if (style > 0.62 && y > 4.6) {
            let deep = near_ * glass;
            alb *= 1.0 - 0.75 * deep * smoothstep(0.60, 0.71, in_y);
            let sill = smoothstep(0.215, 0.235, in_y) * smoothstep(0.275, 0.262, in_y) * step(in_x, 0.30) * near_;
            alb = mix(alb, wall * 1.35, sill);
            let frame = max(smoothstep(0.225, 0.245, in_x) * step(in_x, 0.262), smoothstep(0.012, 0.004, in_x)) * step(0.27, in_y) * step(in_y, 0.73) * smoothstep(0.10, 0.03, fp);
            alb = mix(alb, vec3f(0.42, 0.41, 0.39), frame * 0.7);
            glass *= 1.0 - frame;
        }
        // Stone and concrete have a grain, and streaks below the sills.
        let dirt = noised(vec3f(u_ * 0.6, y * 0.12, tint * 57.0), 1024).x * smoothstep(1.5, 0.4, fp) + 0.6 * noised(i.model * 2.3 + tint * 11.0, 1024).x * smoothstep(0.30, 0.08, fp);
        alb *= 1.0 + 0.32 * dirt * (1.0 - glass);
        gloss = glass * select(0.80, 1.0, style <= 0.62);
        // (No two panes hang quite true.)
        let k = (h - 0.5) * 0.022 * near_;
        n = normalize(n + vec3f(-s, 0.0, c) * k + vec3f(0.0, k * 0.7, 0.0));
        if (night > 0.0) {
            let busy = mix(0.22, 0.55, own);
            let on = mix(busy, step(1.0 - busy, fract(h * 17.31)), near_);
            let warm = mix(u.city.rgb, u.city2.rgb, step(0.45, fract(h * 5.77 + tint)));
            let dim = mix(0.5, 0.35 + 0.65 * fract(h * 41.7), near_);
            // (Lit from the ceiling.)
            glow += warm * on * dim * mix(1.0, 0.45 + 0.85 * select(fract(up_y / storey), y / 4.6, up_y < 0.0), near_) * glass * night * 0.020 * (1.0 + 1.6 * shop);
            // Lines of light up the corners of some, where the world leaves its neons on.
            let line = grid_line(u_ / 14.0, 0.012, foot / 14.0) * step(0.72, own) * smoothstep(0.0, 0.2, u.city2.w);
            glow += mix(u.city.rgb, u.city2.rgb, step(0.5, tint)) * line * night * 0.16;
        }
    } else if (part < 21.5) {
        // Roofs: gravel and felt, some of them gardens.
        let g = noised(i.model * 0.35 + tint * 31.0, 1024).x;
        alb = mix(vec3f(0.17, 0.168, 0.165), i.tone.rgb, 0.35) * (0.95 + 0.14 * g * smoothstep(3.0, 0.8, fp) + 0.20 * noised(i.model * 2.1 + tint * 17.0, 1024).x * smoothstep(0.4, 0.1, fp));
        if (fract(own * 9.1 + tint) < G.lot_a.w * 0.6 && kind != 7) { alb = city_leaf(tint) * (0.9 + 0.6 * g); }
    } else if (part < 22.5) {
        // Lamps and beacons.
        alb = vec3f(0.6);
        glow = select(u.city.rgb, vec3f(1.0, 0.06, 0.03) * (0.4 + 0.6 * step(0.5, fract(u.cam.w * 0.45 + tint))), kind != 5) * night * 0.45;
    } else if (part < 23.5) {
        // Cars.
        let k = fract(own * 7.7 + tint * 3.3);
        alb = mix(mix(vec3f(0.60), vec3f(0.035), step(0.30, k)), mix(vec3f(0.30, 0.30, 0.32), mix(vec3f(0.35, 0.03, 0.03), vec3f(0.03, 0.08, 0.25), step(0.88, k)), step(0.76, k)), step(0.55, k));
        gloss = 0.35;
    } else if (part < 24.5) {
        alb = vec3f(0.02);
        gloss = 0.9;
    } else if (part > 25.5) {
        alb = vec3f(0.022);
    } else {
        // Metal: posts, masts.
        alb = mix(vec3f(0.12, 0.125, 0.13), i.tone.rgb, 0.3);
        gloss = 0.15;
    }
    if (kind == 6 && night > 0.0) {
        // Head lamps before, red ones behind.
        let front = smoothstep(0.50, 0.75, mn.x) * smoothstep(0.42, 0.50, y) * smoothstep(0.80, 0.72, y);
        let back = smoothstep(0.50, 0.75, -mn.x) * smoothstep(0.60, 0.68, y) * smoothstep(0.92, 0.86, y);
        glow += (vec3f(1.0, 0.93, 0.80) * front * 0.8 + vec3f(0.9, 0.03, 0.02) * back * 0.35) * night * step(0.25, abs(i.model.z));
    }
    let snow = smoothstep(0.55, 0.9, n.y) * step(20.5, part) * step(part, 21.5) * seasonal_cover(dir_at(locate(i.at).xy), 0.0).x;
    alb = mix(alb, vec3f(0.74, 0.77, 0.82), snow * 0.9);
    let ndl = max(dot(n, G.sun.xyz), 0.0);
    var col = alb / PI * L.sun * ndl * shade + alb * around(n, L) * sky_ * (0.55 + 0.45 * i.part.y);
    if (gloss > 0.0) {
        let r = reflect(-v, n);
        let f = 0.045 + 0.955 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
        // What it shows: the sky, or the houses across the street.
        sky_from = dir_at(vec2f(0.0)) * 0.0;
        let above = smoothstep(-0.04, 0.10, r.y + 0.0022 * (y - 60.0));
        let town = (L.sun * max(G.sun.y, 0.0) / PI * 0.45 + L.sky) * mix(G.rock.rgb, G.beach.rgb, 0.5) * 0.55 + mix(u.city.rgb, u.city2.rgb, 0.4) * night * 0.0035;
        // (The panes are coated: they send back more than bare glass.)
        col += mix(town, sea_sky(vec3f(r.x, max(r.y, 0.0), r.z), L), above) * min(f + 0.24, 1.0) * gloss * sky_;
        let hv = normalize(v + G.sun.xyz);
        col += L.sun * shade * gloss * pow(max(dot(n, hv), 0.0), 900.0) * 6.0 * f;
    }
    return vec4f(col + glow, max(dist * 1e-3, 1e-6));
}

fn lot_tone(c: vec2<i32>) -> f32 { return hash_hex(c, 65536, 91u).x; }
