//! The same parts as a vector drawing: outlines, soft shading and cast shadows, without the
//! plating and weathering of the sprite.

use std::fmt::Write;

use crate::design::{Design, Op};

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
        let _ = write!(s, "<linearGradient id=\"m{k}\"><stop offset=\"0\" stop-color=\"{}\"/><stop offset=\".55\" stop-color=\"{}\"/><stop offset=\"1\" stop-color=\"{}\"/></linearGradient>\n", hex(m.color, 1.12), hex(m.color, 0.95), hex(m.color, 0.68));
    }
    let glow = hex(d.glow, 1.0);
    let _ = write!(s, "<linearGradient id=\"plume\" x2=\"0\" y2=\"1\"><stop offset=\"0\" stop-color=\"#fff\"/><stop offset=\".2\" stop-color=\"{glow}\"/><stop offset=\"1\" stop-color=\"{glow}\" stop-opacity=\"0\"/></linearGradient>\n</defs>\n");
    for p in d.plumes.iter().filter(|p| p.len > 0.0) {
        let _ = write!(s, "<path fill=\"url(#plume)\" opacity=\".8\" d=\"M{:.2} {:.2}L{:.2} {:.2}L{:.2} {:.2}Z\"/>\n", p.x - p.r, p.y, p.x + p.r, p.y, p.x, p.y + p.len);
    }
    for p in &d.parts {
        let mut path = String::new();
        for (i, q) in p.outline().iter().enumerate() {
            let _ = write!(path, "{}{:.2} {:.2}", if i == 0 { 'M' } else { 'L' }, q[0], q[1]);
        }
        path.push('Z');
        let rise = (p.z1 - p.z0).max(0.0) * 0.6;
        if p.op == Op::Add && p.z0 > 0.0 && rise > 0.0 {
            let _ = write!(s, "<path opacity=\".32\" transform=\"translate({rise:.2} {rise:.2})\" d=\"{path}\"/>\n");
        }
        let edge = if p.op == Op::Paint { String::new() } else { format!(" stroke=\"#000\" stroke-opacity=\".45\" stroke-width=\"{:.3}\"", d.length * 0.0007) };
        let _ = write!(s, "<path fill=\"url(#m{})\"{edge} d=\"{path}\"/>\n", p.mat as usize);
    }
    s.push_str("</svg>\n");
    s
}
