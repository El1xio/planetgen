//! The signs of the racks, told how large they are: a shader sees one point of them, and must know how many letters
//! a word may have there, and which ads a screen can hold (`letter_at` and `ad_at` in ground_city_neon.wgsl).

use glam::Vec3;

use crate::flora_city::CityMesh;

/// Measures of a sign to the unit of uv, as the shader has them.
const UNIT: f32 = 64.0;
/// From how long on ads go by along a screen instead of taking turns. (Under 1.5 x 1.5, see `ad_at`.)
const BAND: f32 = 2.2;

/// Gives the letters and the screens of a mesh their uv; `size`: metres of its unit, across and up.
pub fn lettered(m: &mut CityMesh, [large, tall]: [f32; 2]) {
    let code_of = |m: &CityMesh, v: u32| {
        let part = m.v[v as usize].part;
        (part[0] == 42.0).then(|| (part[1] * 85.0).round() as i32).filter(|c| (1..=3).contains(&(c / 17)))
    };
    let faces: Vec<[u32; 3]> = m.i.chunks_exact(3).map(|t| [t[0], t[1], t[2]]).filter(|t| code_of(m, t[0]).is_some()).collect();
    // Which corners go together: those of one sign share theirs.
    let mut first: std::collections::HashMap<u32, u32> = faces.iter().flatten().map(|&v| (v, v)).collect();
    fn root(first: &std::collections::HashMap<u32, u32>, mut v: u32) -> u32 {
        while first[&v] != v {
            v = first[&v];
        }
        v
    }
    for t in &faces {
        for v in &t[1..] {
            let (a, b) = (root(&first, t[0]), root(&first, *v));
            first.insert(a.max(b), a.min(b));
        }
    }
    let mut all: std::collections::BTreeMap<u32, Vec<[u32; 3]>> = Default::default();
    for t in faces {
        all.entry(root(&first, t[0])).or_default().push(t);
    }
    for faces in all.values() {
        let uv = |v: u32| m.v[v as usize].uv;
        let corners = || faces.iter().flatten().copied();
        let low = [0, 1].map(|k| corners().map(|v| uv(v)[k]).fold(f32::MAX, f32::min));
        let high = [0, 1].map(|k| corners().map(|v| uv(v)[k]).fold(f32::MIN, f32::max));
        let wide = [high[0] - low[0], high[1] - low[1]];
        // Metres to the unit of uv, both ways, from its largest face.
        let measured = faces.iter().filter_map(|t| {
            let p = t.map(|v| Vec3::from(m.v[v as usize].pos) * Vec3::new(large, tall, large));
            let ([a, b, c], [d, e]) = (t.map(uv), [p[1] - p[0], p[2] - p[0]]);
            let ([x, y], [z, w]) = ([b[0] - a[0], b[1] - a[1]], [c[0] - a[0], c[1] - a[1]]);
            let area = x * w - y * z;
            (area.abs() > 1e-9).then(|| (d.cross(e).length(), ((d * w - e * y) / area).length(), ((e * x - d * z) / area).length()))
        });
        let Some((_, across, up)) = measured.max_by(|a, b| a.0.total_cmp(&b.0)) else { continue };
        let code = code_of(m, faces[0][0]).expect("a sign");
        let (what, which) = (code / 17, code % 17);
        let long = across * wide[0] / (up * wide[1]).max(1e-6);
        // Where it begins, how far it goes, the number it bears.
        let (from, to, which) = if what == 3 {
            let stands = long < 1.0;
            let ratio = if stands { 1.0 / long.max(1e-3) } else { long };
            let (along, over, band) = if ratio >= BAND { ([0.0, ratio / 1.5], [0.0, 1.0], 4) } else {
                let around = |x: f32| [0.5 - 0.5 * x, x];
                (around((ratio / 1.5).max(1.0)), around((1.5 / ratio).max(1.0)), 0)
            };
            let [x, y] = if stands { [over, along] } else { [along, over] };
            ([x[0], y[0]], [x[1], y[1]], which % 4 + band + 8 * stands as i32)
        } else {
            let n = wide.map(|w| (w * UNIT).round().max(1.0));
            let k = (which >= 8) as usize;
            let mut from = [0.0; 2];
            from[k] = UNIT * n[k];
            (from, n, which)
        };
        let mut seen: Vec<u32> = corners().collect();
        seen.sort_unstable();
        seen.dedup();
        for v in seen {
            let v = &mut m.v[v as usize];
            v.uv = [0, 1].map(|k| (from[k] + (v.uv[k] - low[k]) / wide[k].max(1e-9) * to[k]) / UNIT);
            v.part[1] = (what * 17 + which) as f32 / 85.0;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora::Vertex;

    /// A board 6 m by 4 (or by 40) and a sign of three letters one over the other.
    #[test]
    fn measured() {
        let board = |code: i32, w: f32, h: f32, uv: [f32; 2]| {
            let v = [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]].map(|[x, y]| Vertex { pos: [x * w / 10.0, y * h / 100.0, 0.0], normal: [0.0, 0.0, 1.0], part: [42.0, code as f32 / 85.0], uv: [x * uv[0] / 64.0, y * uv[1] / 64.0] });
            let mut m = CityMesh { v: v.to_vec(), i: vec![0, 1, 2, 0, 2, 3] };
            lettered(&mut m, [10.0, 100.0]);
            let end = m.v[2].uv.map(|x| (x * 64.0 * 1000.0).round() / 1000.0);
            ((m.v[0].part[1] * 85.0).round() as i32, m.v[0].uv.map(|x| x * 64.0), end)
        };
        assert_eq!(board(3 * 17 + 1, 6.0, 4.0, [7.0, 4.0]), (3 * 17 + 1, [0.0, 0.0], [1.0, 1.0]));
        let (code, _, end) = board(3 * 17 + 1, 4.0, 40.0, [1.0, 7.0]);
        assert_eq!((code, end), (3 * 17 + 1 + 4 + 8, [1.0, 6.667]));
        assert_eq!(board(17 + 9, 1.0, 3.0, [1.0, 3.0]), (17 + 9, [0.0, 192.0], [1.0, 195.0]));
    }

    /// No screen at rest reaches the seam where the next ad waits.
    #[test]
    fn all_signs() {
        use crate::flora_city::{CITY_FORMS, Style, is_built, meshes, natural};
        let (mut letters, mut screens) = (0, 0);
        for kind in CITY_FORMS.into_iter().filter(|k| is_built(*k as usize, Style::Racks)) {
            for mut m in meshes(kind, Style::Racks) {
                lettered(&mut m, natural(kind));
                for v in m.v.iter().filter(|v| v.part[0] == 42.0) {
                    let code = (v.part[1] * 85.0).round() as i32;
                    let uv = v.uv.map(|x| x * UNIT);
                    if code / 17 == 3 {
                        screens += 1;
                        assert!((code % 17) & 4 != 0 || uv.iter().all(|x| (-0.249..1.249).contains(x)), "{kind:?}: {uv:?}");
                    } else if matches!(code / 17, 1 | 2) {
                        letters += 1;
                        assert!(uv.iter().all(|x| x.is_finite()), "{kind:?}");
                    }
                }
            }
        }
        println!("{} signs, {} screens", letters / 4, screens / 4);
        assert!(letters > 1000 && screens > 100);
    }
}
