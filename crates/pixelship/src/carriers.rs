//! Carriers of a kilometre and more. Whatever the layout, a deck is a way into the hull: the
//! craft land on it, go down the slope, through the gate, and are kept in the halls behind.

use std::f32::consts::PI;

use crate::colossus::{Marks, Runway, Yardman, slab};
use crate::mask::Pt;
use crate::paint::{Frame, Mat};
use crate::{Class, Spec, Sprite, Yard};

pub(crate) const LAYOUTS: [&str; 6] = ["Duo, deux ponts par côté", "Nef, un seul pont de proue", "Trident, un pont central et deux latéraux", "Pont plat, une piste sur toute la longueur", "Fer à cheval, trois ponts dans une rade", "Croix, deux grands ponts en travers"];

/// The bow of a hull astride the axis: right side, from the tip to its full width.
fn bow(yard: Yard, w: f32, end: f32, len: f32) -> Vec<Pt> {
    let p: &[Pt] = match yard {
        Yard::Cinabre => &[(0.7, 0.0), (0.92, 0.05), (1.0, 0.3), (1.0, 1.0)],
        Yard::Egide => &[(0.05, 0.0), (0.4, 0.22), (0.78, 0.6), (1.0, 1.0)],
        Yard::Orfroi => &[(0.01, 0.0), (0.1, 0.3), (0.46, 0.55), (0.42, 0.65), (0.9, 0.85), (1.0, 1.0)],
        Yard::Halden => &[(0.82, 0.1), (1.0, 0.14), (1.0, 0.48), (0.74, 0.53), (0.74, 0.64), (1.0, 0.72), (1.0, 1.0)],
        _ => &[(0.5, 0.05), (0.95, 0.2), (0.7, 0.5), (1.0, 0.8), (1.0, 1.0)],
    };
    p.iter().map(|q| (q.0 * w, end - len + q.1 * len)).collect()
}

/// The front of an arm between two abscissas, from the inner side to the outer.
fn prow(yard: Yard, a: f32, b: f32, y: f32, len: f32) -> Vec<Pt> {
    let d = b - a;
    let p: &[Pt] = match yard {
        Yard::Cinabre => &[(0.0, 0.5), (0.1, 0.62), (0.9, 0.62), (1.0, 0.5)],
        Yard::Egide => &[(0.0, 0.7), (0.12, 1.0), (0.5, 0.62), (1.0, 0.0)],
        Yard::Orfroi => &[(0.0, 0.2), (0.4, 0.5), (0.49, 1.2), (0.51, 1.2), (0.6, 0.5), (1.0, 0.2)],
        Yard::Halden => &[(0.0, 0.7), (0.5, 0.7), (0.5, 0.4), (1.0, 0.4)],
        _ => &[(0.0, 0.5), (0.4, 0.8), (1.0, 0.2)],
    };
    p.iter().map(|q| (a + q.0 * d, y - q.1 * len)).collect()
}

struct Plan {
    /// The great body: its right side when `even`, else a closed shape.
    hull: Vec<Pt>,
    even: bool,
    /// Bodies beside the axis, ahead of the hull or over it.
    arms: Vec<Vec<Pt>>,
    /// Decks; those off the axis have a twin.
    decks: Vec<Runway>,
    /// The raised core, right side, and the citadel: place, half sizes.
    core: Vec<Pt>,
    citadel: (f32, f32, f32, f32),
    /// Drives: from, to, on each side; the stern.
    drives: Vec<(f32, f32)>,
    stern: f32,
    /// Great guns: abscissa, from, to.
    guns: Vec<(f32, f32, f32)>,
}

pub(crate) fn draw(spec: &Spec, len: f32, major: u64, minor: u64) -> Sprite {
    let mut y = Yardman::new(spec, major, minor);
    let yard = spec.yard;
    let l = len * y.v(0.93, 1.07);
    let k = |p: &[Pt]| -> Vec<Pt> { p.iter().map(|q| (q.0 * l, q.1 * l)).collect() };
    let straight = |x: f32, at: f32| Frame { x: x * l, y: at * l, ang: 0.0 };
    // From its root in the hull, outwards.
    let slanted = |root: Pt, ang: f32, whole: f32| Frame { x: (root.0 + ang.sin() * whole) * l, y: (root.1 - ang.cos() * whole) * l, ang };
    let deck = |f: Frame, half: f32, len: f32, hall: f32| Runway { f, half: half * l, len: len * l, pad: 0.52, gate: 0.72, hall: hall * l };
    let plan = match spec.layout() {
        // Two wide decks on each side.
        0 => {
            let (ang, half) = (y.v(0.76, 0.94), y.v(0.036, 0.044));
            let (len, hall) = (0.18, y.v(0.09, 0.12));
            let decks: Vec<Runway> = [0.48, 0.785].iter().map(|r| deck(slanted((0.045, *r), ang, len + hall), half, len, hall)).collect();
            let mut hull = bow(yard, 0.075 * l, 0.2 * l, 0.2 * l);
            hull.extend(k(&[(0.12, 0.235), (0.2, 0.275), (0.232, 0.35), (0.232, 0.5), (0.205, 0.545), (0.232, 0.63), (0.236, 0.74), (0.205, 0.84), (0.18, 0.89), (0.18, 0.95), (0.15, 0.975), (0.0, 0.975)]));
            Plan {
                hull,
                even: true,
                arms: vec![],
                decks,
                core: k(&[(0.03, 0.13), (0.046, 0.15), (0.05, 0.36), (0.062, 0.4), (0.062, 0.72), (0.075, 0.78), (0.09, 0.86), (0.09, 0.93), (0.0, 0.93)]),
                citadel: (0.0, 0.55, 0.05, 0.085),
                drives: vec![(0.005, 0.145)],
                stern: 0.975,
                guns: vec![(0.03, 0.02, 0.16)],
            }
        }
        // One deck, as wide as the bow.
        1 => {
            let half = y.v(0.058, 0.07);
            let out = half + 0.018;
            let arm = {
                let mut p = prow(yard, out * l, (out + 0.085) * l, 0.05 * l, 0.07 * l);
                p.extend(k(&[(out + 0.095, 0.24), (out + 0.11, 0.42), (out, 0.42)]));
                p
            };
            Plan {
                hull: k(&[(out + 0.05, 0.03), (out + 0.075, 0.08), (0.17, 0.25), (0.205, 0.42), (0.215, 0.6), (0.19, 0.74), (0.2, 0.86), (0.185, 0.95), (0.15, 0.975), (0.0, 0.975)]),
                even: true,
                arms: vec![arm],
                decks: vec![deck(straight(0.0, 0.03), half, 0.33, 0.17)],
                core: k(&[(0.07, 0.53), (0.095, 0.55), (0.105, 0.62), (0.09, 0.7), (0.09, 0.8), (0.11, 0.86), (0.1, 0.93), (0.0, 0.93)]),
                citadel: (0.0, 0.66, 0.066, 0.09),
                drives: vec![(0.005, 0.15)],
                stern: 0.975,
                guns: vec![],
            }
        }
        // One ahead, one on each side.
        2 => {
            let (ang, half) = (y.v(0.88, 1.05), y.v(0.046, 0.056));
            let (len, hall) = (0.2, y.v(0.1, 0.13));
            Plan {
                hull: k(&[(0.05, 0.012), (0.066, 0.03), (0.075, 0.2), (0.11, 0.3), (0.13, 0.4), (0.21, 0.45), (0.275, 0.55), (0.272, 0.68), (0.225, 0.8), (0.19, 0.88), (0.19, 0.95), (0.16, 0.975), (0.0, 0.975)]),
                even: true,
                arms: vec![{
                    let mut p = prow(yard, 0.05 * l, 0.078 * l, 0.03 * l, 0.045 * l);
                    p.extend(k(&[(0.085, 0.2), (0.05, 0.2)]));
                    p
                }],
                decks: vec![deck(straight(0.0, 0.015), 0.038, 0.21, 0.09), deck(slanted((0.045, 0.72), ang, len + hall), half, len, hall)],
                core: k(&[(0.035, 0.3), (0.05, 0.33), (0.055, 0.5), (0.068, 0.55), (0.068, 0.74), (0.09, 0.82), (0.1, 0.88), (0.1, 0.93), (0.0, 0.93)]),
                citadel: (0.0, 0.47, 0.043, 0.09),
                drives: vec![(0.005, 0.155)],
                stern: 0.975,
                guns: vec![],
            }
        }
        // A flat top: one runway from end to end, everything else on its right.
        3 => {
            let half = y.v(0.066, 0.078);
            let mut r = deck(straight(-0.065, 0.012), half, 0.77, 0.11);
            (r.pad, r.gate) = (0.76, 0.87);
            let e = -0.065 - half;
            Plan {
                hull: k(&[(e - 0.008, 0.004), (0.026, 0.004), (0.075, 0.035), (0.11, 0.1), (0.12, 0.25), (0.175, 0.34), (0.2, 0.45), (0.2, 0.62), (0.165, 0.7), (0.19, 0.79), (0.19, 0.92), (0.15, 0.975), (-0.13, 0.975), (e - 0.045, 0.93), (e - 0.045, 0.62), (e - 0.018, 0.55), (e - 0.018, 0.32), (e - 0.045, 0.25), (e - 0.045, 0.06)]),
                even: false,
                arms: vec![],
                decks: vec![r],
                core: vec![],
                citadel: (0.112, 0.52, 0.055, 0.105),
                drives: vec![(-0.125, 0.145)],
                stern: 0.975,
                guns: vec![(0.075, 0.05, 0.24)],
            }
        }
        // Two arms around a harbour, a deck in each and one between them.
        4 => {
            let gap = y.v(0.075, 0.1);
            let out = gap + 0.135;
            let arm = {
                let mut p = prow(yard, gap * l, out * l, 0.05 * l, 0.06 * l);
                p.extend(k(&[(out + 0.012, 0.2), (out + 0.016, 0.44), (gap, 0.44)]));
                p
            };
            Plan {
                hull: k(&[(out + 0.014, 0.4), (out + 0.028, 0.5), (out + 0.02, 0.66), (0.215, 0.76), (0.21, 0.86), (0.2, 0.95), (0.165, 0.975), (0.0, 0.975)]),
                even: true,
                arms: vec![arm],
                decks: vec![deck(straight(0.0, 0.392), gap * 0.62, 0.17, 0.08), deck(straight(gap + 0.068, 0.045), 0.04, 0.24, 0.17)],
                core: k(&[(0.07, 0.63), (0.1, 0.65), (0.11, 0.74), (0.1, 0.8), (0.115, 0.87), (0.105, 0.93), (0.0, 0.93)]),
                citadel: (0.0, 0.74, 0.07, 0.08),
                drives: vec![(0.005, 0.16)],
                stern: 0.975,
                guns: vec![],
            }
        }
        // A long spindle crossed by two huge decks.
        _ => {
            let half = y.v(0.062, 0.076);
            let ang = y.v(1.3, 1.5);
            let (len, hall) = (0.175, 0.055);
            let mut hull = bow(yard, 0.062 * l, 0.3 * l, 0.3 * l);
            let (a, b) = (0.555 - half - 0.075, 0.555 + half + 0.03);
            hull.extend(k(&[(0.075, 0.34), (0.082, a - 0.03), (0.215, a), (0.245, a + 0.03), (0.25, b - 0.04), (0.225, b), (0.1, b + 0.03), (0.1, 0.79), (0.15, 0.85), (0.165, 0.89), (0.165, 0.95), (0.135, 0.975), (0.0, 0.975)]));
            Plan {
                hull,
                even: true,
                arms: vec![],
                decks: vec![deck(slanted((0.042, 0.56), ang, len + hall), half, len, hall)],
                core: k(&[(0.03, 0.22), (0.043, 0.25), (0.045, 0.42), (0.06, 0.45), (0.06, 0.68), (0.07, 0.8), (0.09, 0.87), (0.085, 0.93), (0.0, 0.93)]),
                citadel: (0.0, 0.55, 0.048, 0.09),
                drives: vec![(0.005, 0.13)],
                stern: 0.975,
                guns: vec![(0.0, -0.02, 0.21)],
            }
        }
    };
    build(y, plan, l)
}

fn build(mut y: Yardman, plan: Plan, l: f32) -> Sprite {
    let yard = y.spec.yard;
    let big = y.spec.class == Class::Porteur;
    let even = plan.even;
    let accent = if yard == Yard::Cinabre { Mat::Mark } else { Mat::Accent };
    let slope = if yard == Yard::Halden { 0.0 } else { 0.5 };
    let start = y.v(0.12, 0.2) * l;
    let marks = Marks {
        yard,
        bands: match yard {
            Yard::Ferraille => vec![],
            Yard::Cinabre => vec![(start, 0.012 * l, accent), (start + 0.02 * l, 0.012 * l, accent), (0.84 * l, 0.01 * l, accent)],
            _ => vec![(start, 0.035 * l, Mat::Second), (start + 0.04 * l, 0.005 * l, accent), (0.8 * l, 0.006 * l, accent), (0.813 * l, 0.2 * l, Mat::Second)],
        },
        slope,
        rim: (yard != Yard::Ferraille).then_some((26.0, 13.0)),
    };
    let line = Marks { bands: vec![], ..marks.clone() };
    // Drives first: the hull covers their roots.
    let w = 0.0235 * l;
    for (a, b) in &plan.drives {
        y.drives(a * l, b * l, plan.stern * l + w * 0.8, w, even);
    }
    y.mass(&plan.hull, even, false, 1900.0, 0.0, Some(marks.clone()));
    for a in &plan.arms {
        y.mass(a, false, true, 1700.0, 130.0, Some(marks.clone()));
    }
    // Decks: the pier that carries one, the way in, the craft, the hall over its end.
    let sides = |r: &Runway| if r.f.ang != 0.0 || r.f.x != 0.0 && even { vec![1.0f32, -1.0] } else { vec![1.0] };
    let mut number = 0;
    let mut decks = plan.decks.clone();
    decks.sort_by(|a, b| a.f.y.total_cmp(&b.f.y));
    let strip = crate::yards::palette(yard, y.spec.livery).strip;
    for r in &decks {
        let twin = sides(r).len() == 2;
        if r.f.ang != 0.0 {
            let side = r.half + 0.017 * l;
            let q: Vec<Pt> = [(-side, 60.0), (-side + 160.0, -0.009 * l), (side - 160.0, -0.009 * l), (side, 60.0), (side, r.len + r.hall), (-side, r.len + r.hall)].iter().map(|p| r.f.world(p.0, p.1)).collect();
            y.mass(&q, false, twin, 1500.0, 160.0, Some(line.clone()));
            // Batteries along its walls.
            let a = (side - r.half) * 0.5;
            for i in 0..4 {
                let b = r.len * (0.06 + 0.26 * i as f32);
                for s in [-1.0, 1.0] {
                    let o = r.f.world(s * (r.half + a), b);
                    let g = (a * 0.3).clamp(26.0, 60.0);
                    y.turret(o.0, o.1, g, r.f.ang + s * 0.3, twin);
                }
            }
        }
        y.runway(*r, twin);
        let lanes = (r.half * 2.0 / 380.0).floor().max(1.0);
        let lane = r.half * 2.0 / lanes;
        for s in sides(r) {
            number += 1;
            let f = Frame { x: r.f.x * s, y: r.f.y, ang: r.f.ang * s };
            let dot = (r.half * 0.035).clamp(9.0, 40.0);
            y.number(f, r.len * r.pad * 0.6, 0.0, number, dot, strip);
            // Two or three craft on each: one ready to leave, one rolling in, one waiting.
            let many = if big { 3 } else { 2 + (number % 2) as usize };
            let shift = y.minor.int(0, lanes as i32 - 1) as f32;
            for i in 0..many {
                let a = -r.half + lane * ((i as f32 * (lanes / many as f32).max(1.0).floor() + shift).rem_euclid(lanes) + 0.5);
                match i {
                    1 => {
                        let b = r.len * (r.pad * 0.35 + r.gate * 0.65);
                        y.craft(0, f.world(a, b), f.ang + PI, Some((f, r.len * r.gate)));
                    }
                    0 => y.craft(0, f.world(a, 90.0 + lane * 1.1), f.ang, None),
                    _ => {
                        let turn = y.minor.range(-0.06, 0.06);
                        y.craft(1, f.world(a, r.len * r.pad * 0.8), f.ang + turn, None);
                    }
                }
            }
        }
    }
    let mut n = 0;
    for r in &decks {
        let twin = sides(r).len() == 2;
        y.hall(*r, twin, 220.0);
        for s in sides(r) {
            n += 1;
            let f = Frame { x: r.f.x * s, y: r.f.y, ang: r.f.ang * s };
            y.number(f, r.len + r.hall * 0.45, 0.0, n, (r.half * 0.05).clamp(12.0, 60.0), [236, 232, 222]);
        }
    }
    // The core, the citadel on it, then everything that lives on the hull.
    let (cx, cy, ca, cb) = plan.citadel;
    let (cx, cy, ca, cb) = (cx * l, cy * l, ca * l, cb * l);
    if !plan.core.is_empty() {
        y.mass(&plan.core, true, false, 1500.0, 330.0, Some(line.clone()));
    }
    for (x, a, b) in &plan.guns {
        let w = 0.0075 * l;
        y.take(slab(x * l, (a + b) * 0.5 * l, w, (b - a) * 0.55 * l, 10.0));
        y.great_gun(x * l, a * l, b * l, w, even && *x != 0.0);
    }
    y.citadel(cx, cy, ca, cb, false);
    let size = if big { 620.0 } else { 520.0 };
    if !plan.core.is_empty() {
        y.districts(&plan.core, true, true, if big { 46 } else { 34 }, size * 0.62);
        let whole = crate::colossus::mirrored(&plan.core);
        y.take(whole);
    }
    for a in &plan.arms {
        y.districts(a, false, true, 16, size * 0.7);
        y.take(a.clone());
    }
    y.districts(&plan.hull, even, even, if big { 90 } else { 64 }, size);
    y.districts(&plan.hull, even, even, if big { 130 } else { 90 }, size * 0.42);
    y.assemble()
}
