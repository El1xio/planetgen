//! The same parts as a vector drawing: outlines, soft shading and cast shadows, without the
//! machinery and weathering of the sprite.

use std::fmt::Write;

use crate::kit::{Design, Op, Shape};

fn hex(c: [f32; 3], k: f32) -> String {
    let b = |v: f32| (v * k * 255.0).clamp(0.0, 255.0) as u8;
    format!("#{:02x}{:02x}{:02x}", b(c[0]), b(c[1]), b(c[2]))
}

pub fn svg(d: &Design) -> String {
    let [x0, y0, x1, y1] = d.bounds();
    let (w, h) = (x1 - x0, y1 - y0);
    let mut s = String::new();
    let _ = write!(s, "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"{x0:.2} {y0:.2} {w:.2} {h:.2}\" width=\"{:.0}\" height=\"1600\">\n<title>{}</title>\n<defs>\n", 1600.0 * w / h, d.spec.code());
    for (k, m) in d.mats.iter().enumerate() {
        let _ = write!(s, "<linearGradient id=\"m{k}\" y2=\".6\"><stop offset=\"0\" stop-color=\"{}\"/><stop offset=\"1\" stop-color=\"{}\"/></linearGradient>\n", hex(m.color, 1.08), hex(m.color, 0.72));
    }
    let glow = hex(d.glow, 1.0);
    let _ = write!(s, "<linearGradient id=\"plume\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#fff\"/><stop offset=\".15\" stop-color=\"{glow}\"/><stop offset=\"1\" stop-color=\"{glow}\" stop-opacity=\"0\"/></linearGradient>\n</defs>\n");
    for p in d.plumes.iter().filter(|p| p.len > 0.0) {
        let _ = write!(s, "<path fill=\"url(#plume)\" opacity=\".7\" d=\"M{:.2} {:.2}L{:.2} {:.2}L{:.2} {:.2}Z\"/>\n", p.x - p.r, p.y, p.x + p.r, p.y, p.x, p.y + p.len);
    }
    for p in d.parts.iter().filter(|p| !matches!(p.shape, Shape::Dots(..))) {
        let mut path = String::new();
        for (i, q) in p.outline().iter().enumerate() {
            let _ = write!(path, "{}{:.2} {:.2}", if i == 0 { 'M' } else { 'L' }, q[0], q[1]);
        }
        path.push('Z');
        // A plate stops short of its outline: the gap is drawn over its edge.
        let inset = if let Shape::Poly(_, i) = p.shape { i.max(0.0) * 2.0 } else { 0.0 };
        let clear = if p.op == Op::Glass { " fill-opacity=\".55\"" } else { "" };
        let edge = match p.op {
            Op::Paint => String::new(),
            _ => format!(" stroke=\"#0b0d10\" stroke-opacity=\".6\" stroke-width=\"{:.3}\"", inset.max(d.seam * 0.6)),
        };
        if p.op == Op::Add && p.z1 > p.z0 {
            let o = ((p.z1 - p.z0) * 0.5).min(d.length * 0.008);
            let _ = write!(s, "<path opacity=\".35\" transform=\"translate({o:.2} {o:.2})\" d=\"{path}\"/>\n");
        }
        let _ = write!(s, "<path fill=\"url(#m{})\"{clear}{edge} d=\"{path}\"/>\n", p.mat as usize);
    }
    s.push_str("</svg>\n");
    s
}
