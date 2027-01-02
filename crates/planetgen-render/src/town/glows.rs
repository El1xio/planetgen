//! What shines near the camera in a city, as real sources: street lamps, shop windows, signs, neons. Taken from the meshes
//! and the plan, sorted into squares of the ground, and read by `lamps_on` (ground_city_tones.wgsl).
//! shortcut: nothing stands in their way (no shadows), and the windows high up light nothing but themselves; a shadow map
//! for the nearest few if that ever shows.

use glam::{DVec3, Vec2, Vec3, vec2, vec3};

use super::{DECK, SETTLED, plan::{Quarter, floored}};
use crate::flora_city::{ALTAR_LAMP, CITY_FORMS, CityMesh, Style, is_isle, is_plate, is_raised, is_small, natural};

/// Squares a side, how large they are, metres, and how many sources each knows: the same in ground_city_tones.wgsl.
const SIDE: usize = 48;
const CELL: f32 = 16.0;
const EACH: usize = 12;
const MOST: usize = 3072;
/// Further off only how much light falls on the streets is told, in wider squares.
const WIDE: usize = 192;
const WIDE_CELL: f32 = 32.0;
/// Where that begins in the buffer, and how large it all is.
pub const FAR_OFF: u64 = 16 + (SIDE * SIDE * EACH * 4 + MOST * 48) as u64;
pub const SIZE: u64 = FAR_OFF + 16 + (WIDE * WIDE * 4) as u64;
/// How far one of them reaches at most, metres.
const REACH: f32 = 44.0;
/// How many a building has at most: the strongest.
const OWN: usize = 24;
const LAMP: usize = 134;

/// One source of a building: where, as its mesh tells it (metres up), which way it faces, and its light straight ahead.
#[derive(Clone, Copy, Debug)]
pub struct Glow {
    at: Vec3,
    n: Vec3,
    /// Its part of warm light, then of the cold one of the planet.
    hue: Vec2,
}

const WARM: Vec3 = vec3(1.0, 0.78, 0.54);

/// The light of a sheet, warm and cold; none for what only looks lit.
fn shine(style: Style, lamp: bool, code: i32) -> Option<Vec2> {
    if lamp {
        return Some(vec2(0.40, 0.0));
    }
    if style.number() != 10 {
        // (Solar panels, hedges, pools and pitches are of that matter too.)
        return (!(14..=16).contains(&code) && style.number() != 2).then(|| if code / 17 == 4 { vec2(0.25, 0.05) } else { vec2(0.08, 0.22) });
    }
    match code {
        // (A window of a flat, a wall a neon lights.)
        5 | 7 | 11 | 12 | 14..=16 => None,
        68..=79 => Some(vec2(0.34, 0.0)),
        _ => Some(vec2(0.0, 0.40)),
    }
}

/// How wide and tall a mesh is drawn for.
fn size(kind: usize, style: Style) -> [f32; 2] {
    floored::sized(kind).filter(|_| is_raised(kind, style)).unwrap_or(natural(CITY_FORMS[kind]))
}

/// The sources of a building: its lit sheets, those near one another and facing the same way taken together.
pub fn of(m: &CityMesh, kind: usize, style: Style) -> Vec<Glow> {
    if is_plate(kind) || matches!(kind, 14 | 15) {
        return Vec::new();
    }
    let [wide, tall] = size(kind, style);
    let scale = vec3(wide, tall, wide);
    let mut met = std::collections::BTreeMap::<[i32; 5], (Vec3, Vec3, Vec2, f32)>::new();
    for t in m.i.chunks_exact(3) {
        let v = [0, 1, 2].map(|k| &m.v[t[k] as usize]);
        let part = v[0].part[0];
        // (The light of the whole blocks is baked into them, but that of their altars.)
        let lamp = part == if is_isle(kind) { ALTAR_LAMP } else { 41.0 };
        if !lamp && (is_isle(kind) || (part - 42.0).abs() > 0.1) {
            continue;
        }
        let Some(hue) = shine(style, lamp, (v[0].part[1] * 85.0).round() as i32) else { continue };
        let p = v.map(|v| Vec3::from(v.pos) * scale);
        let n = Vec3::from(v[0].normal).normalize_or_zero();
        let area = (p[1] - p[0]).cross(p[2] - p[0]).length() * 0.5;
        let at = (p[0] + p[1] + p[2]) / 3.0;
        let way = (0..3).max_by(|&a, &b| n[a].abs().total_cmp(&n[b].abs())).unwrap_or(0);
        let cell = (at / vec3(8.0, 12.0, 8.0)).floor();
        let one = met.entry([way as i32 * 2 + (n[way] > 0.0) as i32, lamp as i32, cell.x as i32, cell.y as i32, cell.z as i32]).or_default();
        one.0 += at * area;
        one.1 += n * area;
        one.2 += hue * area;
        one.3 += area;
    }
    if kind == LAMP {
        // (A strip up its front: thin, but made to light the street.)
        let (at, n, area) = met.values().fold((Vec3::ZERO, Vec3::ZERO, 0.0), |s, g| (s.0 + g.0, s.1 + g.1, s.2 + g.3));
        return if area > 0.0 { vec![Glow { at: at / area, n: n.normalize_or(Vec3::Z), hue: vec2(3.0, 3.0) }] } else { Vec::new() };
    }
    let mut all: Vec<Glow> = met.into_values().filter(|g| g.3 > 1e-4).map(|g| Glow { at: g.0 / g.3, n: g.1.normalize_or(Vec3::Y), hue: g.2 / std::f32::consts::PI }).collect();
    // (Near the floor first: that is where one walks.)
    let floor = if is_raised(kind, style) { 0.0 } else { DECK };
    let worth = |g: &Glow| g.hue.max_element() / (1.0 + ((g.at.y - floor - 6.0) / 25.0).powi(2));
    // (On the squares lamps are small and made to light the ground: far stronger than what one can bear to show of them.)
    if kind == 20 || is_small(kind) || is_isle(kind) {
        all.iter_mut().filter(|g| g.hue.max_element() < 1.0).for_each(|g| g.hue *= (g.hue.max_element() * 8.0).clamp(0.02, 1.2) / g.hue.max_element().max(1e-4));
    }
    all.retain(|g| worth(g) > 0.01);
    all.sort_by(|a, b| worth(b).total_cmp(&worth(a)));
    all.truncate(if kind == 20 { 3 * OWN } else { OWN });
    all
}

/// The same as the shader reads it: where (metres on the plane of the frame, and over the ground), how far it reaches; which way; light.
type Lit = [[f32; 4]; 3];

/// Those of the buildings of a quarter within reach of `dir`; `plane`: from a direction to the plane of the frame.
fn round(q: &Quarter, glows: &[Vec<Glow>], style: Style, cold: Vec3, dir: DVec3, radius: f64, plane: &dyn Fn(DVec3) -> Vec2, out: &mut Vec<Lit>) {
    let reach = SIDE as f32 * CELL * 0.5;
    for (s, lift, tall, kind, _) in q.sown(q.local(dir, radius), reach) {
        let kind = kind as usize;
        let Some(own) = glows.get(kind).filter(|g| !g.is_empty()) else { continue };
        let c = plane(q.dir(s.c, radius));
        let way = (plane(q.dir(s.c + s.way, radius)) - c).normalize_or(Vec2::X);
        let [wide, high] = size(kind, style);
        for g in own {
            let x = g.at * vec3(2.0 * s.half / wide, 1.0, 2.0 * s.half / wide);
            // (As `settled` and `built` have it.)
            let y = if !is_raised(kind, style) { x.y / high * tall + lift } else if x.y <= SETTLED { DECK + x.y } else { DECK + SETTLED + (x.y - SETTLED) / (high - SETTLED) * (tall - DECK - SETTLED) };
            let p = c + way * x.x + way.perp() * x.z;
            let n = way * g.n.x + way.perp() * g.n.z;
            let far = (g.hue.max_element() / 0.0008).sqrt().clamp(6.0, REACH);
            let hue = WARM * g.hue.x + cold * g.hue.y;
            out.push([[p.x, y, p.y, far], [n.x, g.n.y, n.y, f32::from(u8::from(kind == LAMP))], [hue.x, hue.y, hue.z, 0.0]]);
        }
    }
}

/// Sorted into the squares round `at` (of the plane of the frame): what the buffer holds.
fn sorted(mut all: Vec<Lit>, at: Vec2) -> Vec<u32> {
    // (Whole squares of the plane: the same sources for each wherever one stands.)
    let from = (at / CELL).floor() * CELL - SIDE as f32 * CELL * 0.5;
    let away = |l: &Lit| vec2(l[0][0], l[0][2]).distance(at);
    if all.len() > MOST {
        all.sort_by(|a, b| away(a).total_cmp(&away(b)));
        all.truncate(MOST);
    }
    let mut cells = vec![Vec::<(f32, u32)>::new(); SIDE * SIDE];
    for (k, l) in all.iter().enumerate() {
        let (p, far) = (vec2(l[0][0], l[0][2]) - from, l[0][3]);
        let [lo, hi] = [p - far, p + far].map(|v| (v / CELL).floor().clamp(Vec2::ZERO, Vec2::splat(SIDE as f32 - 1.0)).as_ivec2());
        for y in lo.y..=hi.y {
            for x in lo.x..=hi.x {
                let d = (p - (vec2(x as f32, y as f32) + 0.5) * CELL).abs() - CELL * 0.5;
                let d = d.max(Vec2::ZERO).length();
                if d < far {
                    let bright = l[2][0].max(l[2][1]).max(l[2][2]);
                    cells[y as usize * SIDE + x as usize].push((bright / (30.0 + d * d) * (1.0 - (d / far).powi(2)), k as u32 + 1));
                }
            }
        }
    }
    let mut out = vec![from.x.to_bits(), from.y.to_bits(), all.len() as u32, 0];
    for c in &mut cells {
        c.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.cmp(&b.1)));
        out.extend((0..EACH).map(|k| c.get(k).map_or(0, |l| l.1)));
    }
    out.extend_from_slice(bytemuck::cast_slice(&all));
    debug_assert!(out.len() as u64 * 4 <= FAR_OFF);
    out
}

/// What the buffer holds for a camera over `dir`.
pub fn near<'a>(quarters: impl Iterator<Item = &'a Quarter>, glows: &[Vec<Glow>], style: Style, cold: [f32; 3], dir: DVec3, radius: f64, plane: &dyn Fn(DVec3) -> Vec2) -> Vec<u32> {
    let mut all = Vec::new();
    quarters.for_each(|q| round(q, glows, style, cold.into(), dir, radius, plane, &mut all));
    sorted(all, plane(dir))
}

/// How much light falls on the streets round `dir`, warm and cold, square by square: sixteen bits each, over 4.
pub fn far<'a>(quarters: impl Iterator<Item = &'a Quarter>, glows: &[Vec<Glow>], style: Style, dir: DVec3, radius: f64, plane: &dyn Fn(DVec3) -> Vec2) -> Vec<u32> {
    let from = (plane(dir) / WIDE_CELL).floor() * WIDE_CELL - WIDE as f32 * WIDE_CELL * 0.5;
    // (What each building gives the streets: that of its sources that are no higher than a few storeys.)
    let gives: Vec<Vec2> = glows.iter().enumerate().map(|(kind, own)| {
        let floor = if is_raised(kind, style) || kind == LAMP { 0.0 } else { DECK };
        own.iter().filter(|g| (-4.0..20.0).contains(&(g.at.y - floor))).map(|g| g.hue * if g.n.y < -0.5 || kind == LAMP { 1.0 } else { 0.5 }).sum::<Vec2>() * std::f32::consts::PI
    }).collect();
    let mut sum = vec![Vec2::ZERO; WIDE * WIDE];
    for q in quarters {
        for (s, _, _, kind, _) in q.sown(q.local(dir, radius), WIDE as f32 * WIDE_CELL * 0.5) {
            let Some(&give) = gives.get(kind as usize).filter(|g| **g != Vec2::ZERO) else { continue };
            // (Shared among the four squares whose middles are nearest.)
            let p = (plane(q.dir(s.c, radius)) - from) / WIDE_CELL - 0.5;
            let (c, f) = (p.floor(), p - p.floor());
            for (o, w) in [(Vec2::ZERO, (1.0 - f.x) * (1.0 - f.y)), (Vec2::X, f.x * (1.0 - f.y)), (Vec2::Y, (1.0 - f.x) * f.y), (Vec2::ONE, f.x * f.y)] {
                let c = c + o;
                if c.cmpge(Vec2::ZERO).all() && c.cmplt(Vec2::splat(WIDE as f32)).all() {
                    sum[c.y as usize * WIDE + c.x as usize] += give * w;
                }
            }
        }
    }
    // (Some two thirds of such a square lie open.)
    let share = 1.0 / (WIDE_CELL * WIDE_CELL * 0.65);
    let bits = |v: f32| ((v * share / 4.0).clamp(0.0, 1.0) * 65535.0).round() as u32;
    [from.x.to_bits(), from.y.to_bits(), 0, 0].into_iter().chain(sum.iter().map(|v| bits(v.x) | bits(v.y) << 16)).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_whole_block_has_its_lit_altars() {
        let style = Style::Steel(crate::flora_city::Make::Floored);
        for kind in crate::flora_city::ISLES {
            let m = &crate::flora_city::meshes(CITY_FORMS[kind], style)[0];
            assert!(m.v.iter().any(|v| v.part[0] == 62.0), "{kind}: no gold");
            assert!(of(m, kind, style).len() >= 12, "{kind}: unlit");
        }
    }

    #[test]
    fn a_lamp_is_known_where_it_shines() {
        let lamp: Lit = [[100.0, 97.0, -60.0, REACH], [0.0, -1.0, 0.0, 0.0], [5.0; 4]];
        let out = sorted(vec![lamp], vec2(3.0, 5.0));
        assert!(out.len() as u64 * 4 <= FAR_OFF);
        let from = vec2(f32::from_bits(out[0]), f32::from_bits(out[1]));
        let knows = |p: Vec2| { let c = ((p - from) / CELL).floor().as_ivec2(); out[4 + (c.y as usize * SIDE + c.x as usize) * EACH] == 1 };
        assert!(knows(vec2(100.0, -60.0)) && knows(vec2(130.0, -60.0)) && !knows(vec2(200.0, -60.0)) && !knows(vec2(100.0, 60.0)));
    }

    #[test]
    fn street_lamps_shine_ahead_and_flats_light_no_street() {
        let style = Style::ALL[11];
        let m = &crate::flora_city::meshes(CITY_FORMS[LAMP], style)[0];
        let own = of(m, LAMP, style);
        assert_eq!(own.len(), 1);
        assert!((0.5..0.9).contains(&(own[0].at.y / size(LAMP, style)[1])) && own[0].n.z > 0.9);
        assert!(shine(style, false, 11).is_none());
    }
}
