//! The buildings of the city worlds: megablocks whose roofs are the ground seen from the air, towers,
//! landmarks, and what flies between them. Great masses split by a cleft, slabs slid over one another,
//! ribs that leave the walls, water and lanterns. They are modelled, unwrapped and lit in Blender by the
//! generator of tools/ville, which packs them in assets/ville.bin; here they are only read.
//! The city of a world is built in one style: each has a file of its own, and takes from the first what
//! it does not build itself.
//!
//! `Vertex::part` holds the matter (30 on: a layer of the city's textures; 41 a lamp, 42 an engine, 43
//! water, which have none) and the open share of the sky; `Vertex::uv` is a true unwrap: metres / wide,
//! or metres / tall for the heights of walls (matters 30-33 and 39). Normals are those of the building
//! at its natural size.

use planetgen_core::Preset;

use crate::flora::Vertex;

/// A mesh by itself.
#[derive(Default)]
pub struct CityMesh {
    pub v: Vec<Vertex>,
    pub i: Vec<u32>,
}

/// What a city is built of; its number is the kind of its instances.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u32)]
pub enum CityForm {
    Court,
    Terrace,
    Works,
    Vaults,
    Deco,
    Twin,
    Fin,
    Arch,
    Needle,
    Lantern,
    Strata,
    Shell,
    Assembly,
    Nave,
    Speeder,
    Barge,
    Mast,
    Bridge,
    Rail,
    Statue,
    Plaza,
    Cascade,
    Ledge,
    Steps,
    // More megablocks, three to stand for each of the first four; more towers, for one or another of the
    // old ones (`cousin`); towers as wide as three or four blocks.
    Block1,
    Block2,
    Block3,
    Block4,
    Block5,
    Block6,
    Block7,
    Block8,
    Block9,
    Block10,
    Block11,
    Block12,
    Tower1,
    Tower2,
    Tower3,
    Tower4,
    Tower5,
    Tower6,
    Tower7,
    Tower8,
    Tower9,
    Tower10,
    Mass1,
    Mass2,
    Mass3,
    Mass4,
    // What gives the quarters each a face of its own (plan::Trade): blocks of the port, of industry, of the old town,
    // gardens; then towers, homes piled up four blocks wide, and what stands alone.
    Pads,
    Hangars,
    Tanks,
    Old1,
    Old2,
    Park,
    Watch,
    Power,
    Stacks,
    Belfry,
    Hive,
    Palace,
    Arena,
    Park2,
    // More megablocks, towers and masses, for the styles that have them (`has_more`).
    Block13,
    Block14,
    Block15,
    Block16,
    Block17,
    Block18,
    Block19,
    Block20,
    Block21,
    Block22,
    Block23,
    Block24,
    Tower11,
    Tower12,
    Tower13,
    Tower14,
    Tower15,
    Tower16,
    Tower17,
    Tower18,
    Mass5,
    Mass6,
    Mass7,
    Mass8,
    // A whole deck of the city, its ships out of sight below: every style has its own.
    Starport,
    // Plates that hover beside the great towers: of concrete, two of metal together, a small one of steel;
    // then a round one, a long rectangle, a small round one.
    Plate1,
    Plate2,
    Plate3,
    Plate4,
    Plate5,
    Plate6,
}

pub const CITY_KINDS: usize = 95;

pub const CITY_FORMS: [CityForm; CITY_KINDS] = {
    use CityForm::*;
    [
        Court, Terrace, Works, Vaults, Deco, Twin, Fin, Arch, Needle, Lantern, Strata, Shell, Assembly, Nave, Speeder, Barge, Mast, Bridge, Rail, Statue,
        Plaza, Cascade, Ledge, Steps, Block1, Block2, Block3, Block4, Block5, Block6, Block7, Block8, Block9, Block10, Block11, Block12, Tower1, Tower2, Tower3,
        Tower4, Tower5, Tower6, Tower7, Tower8, Tower9, Tower10, Mass1, Mass2, Mass3, Mass4,
        Pads, Hangars, Tanks, Old1, Old2, Park, Watch, Power, Stacks, Belfry, Hive, Palace, Arena, Park2,
        Block13, Block14, Block15, Block16, Block17, Block18, Block19, Block20, Block21, Block22, Block23, Block24,
        Tower11, Tower12, Tower13, Tower14, Tower15, Tower16, Tower17, Tower18, Mass5, Mass6, Mass7, Mass8, Starport, Plate1, Plate2, Plate3, Plate4, Plate5, Plate6,
    ]
};

impl CityForm {
    pub const ALL: [CityForm; CITY_KINDS] = CITY_FORMS;
}

/// (By number, as the plan and the lists have them; the same in ground_city_sow.wgsl.)
/// Whether it is a megablock of the crust, or a square.
pub fn is_block(kind: usize) -> bool {
    matches!(kind, 0..=3 | 20 | 24..=35 | 50..=55 | 63..=75)
}
/// Whether it is small: ships, bridges, what hangs on walls or stands on the squares, the plates that hover.
pub fn is_small(kind: usize) -> bool {
    matches!(kind, 14..=19 | 22 | 23) || is_plate(kind)
}
/// Whether it hovers beside a tower, for ships to set down on.
pub fn is_plate(kind: usize) -> bool {
    matches!(kind, 89..=94)
}
/// Whether it is as wide as several blocks.
pub fn is_mass(kind: usize) -> bool {
    matches!(kind, 46..=49 | 84..=87)
}
/// The old one whose place it takes.
pub fn cousin(kind: usize) -> usize {
    match kind {
        24..=35 => (kind - 24) / 3,
        36..=45 => [4, 4, 5, 5, 6, 6, 7, 9, 10, 21][kind - 36],
        64..=75 => (kind - 64) / 3,
        76..=83 => [4, 4, 5, 6, 7, 9, 10, 21][kind - 76],
        _ => kind,
    }
}

/// The older one that stands for it in a style without it.
fn elder(kind: usize) -> CityForm {
    use CityForm::*;
    match kind {
        46..=49 | 84..=87 => Cascade,
        88 => Assembly,
        50..=63 => [Works, Works, Works, Terrace, Terrace, Terrace, Lantern, Cascade, Deco, Arch, Cascade, Assembly, Shell, Terrace][kind - 50],
        _ => CITY_FORMS[cousin(kind)],
    }
}

/// Whether a style builds a kind at all.
pub fn is_built(kind: usize, style: Style) -> bool {
    kind < 64 || kind >= 88 || style.has_more()
}

/// How wide and tall each stands, metres (tools/ville/sortes.py).
pub fn natural(kind: CityForm) -> [f32; 2] {
    match kind {
        CityForm::Court => [110.0, 90.0],
        CityForm::Terrace => [110.0, 100.0],
        CityForm::Works => [110.0, 85.0],
        CityForm::Vaults => [110.0, 95.0],
        CityForm::Deco => [170.0, 900.0],
        CityForm::Twin => [150.0, 700.0],
        CityForm::Fin => [110.0, 800.0],
        CityForm::Arch => [90.0, 450.0],
        CityForm::Needle => [40.0, 900.0],
        CityForm::Lantern => [120.0, 550.0],
        CityForm::Strata => [200.0, 320.0],
        CityForm::Shell => [420.0, 75.0],
        CityForm::Assembly => [900.0, 260.0],
        CityForm::Nave => [700.0, 420.0],
        CityForm::Speeder => [7.0, 2.0],
        CityForm::Barge => [45.0, 10.0],
        CityForm::Mast => [1.2, 14.0],
        CityForm::Bridge => [40.0, 9.0],
        CityForm::Rail => [8.0, 1.3],
        CityForm::Statue => [5.0, 16.0],
        CityForm::Plaza => [110.0, 90.0],
        CityForm::Cascade => [220.0, 300.0],
        // (Its back, at z = -0.5, goes against a wall.)
        CityForm::Ledge => [46.0, 12.0],
        // (Up toward -z: its foot at z = 0.2, its head, at 1, at z = -0.2.)
        CityForm::Steps => [40.0, 4.0],
        CityForm::Block1 | CityForm::Block2 | CityForm::Block3 => natural(CityForm::Court),
        CityForm::Block4 | CityForm::Block5 | CityForm::Block6 => natural(CityForm::Terrace),
        CityForm::Block7 | CityForm::Block8 | CityForm::Block9 => natural(CityForm::Works),
        CityForm::Block10 | CityForm::Block11 | CityForm::Block12 => natural(CityForm::Vaults),
        CityForm::Tower1 => [160.0, 860.0],
        CityForm::Tower2 => [190.0, 720.0],
        CityForm::Tower3 => [160.0, 760.0],
        CityForm::Tower4 => [140.0, 600.0],
        CityForm::Tower5 => [120.0, 900.0],
        CityForm::Tower6 => [100.0, 700.0],
        CityForm::Tower7 => [110.0, 480.0],
        CityForm::Tower8 => [130.0, 520.0],
        CityForm::Tower9 => [180.0, 360.0],
        CityForm::Tower10 => [200.0, 320.0],
        CityForm::Mass1 => [260.0, 620.0],
        CityForm::Mass2 => [300.0, 460.0],
        CityForm::Mass3 => [280.0, 820.0],
        CityForm::Mass4 => [240.0, 1000.0],
        CityForm::Pads => [110.0, 70.0],
        CityForm::Hangars | CityForm::Tanks => [110.0, 80.0],
        CityForm::Old1 => [110.0, 75.0],
        CityForm::Old2 => [110.0, 65.0],
        CityForm::Park | CityForm::Park2 => [110.0, 95.0],
        CityForm::Watch => [90.0, 260.0],
        CityForm::Power => [240.0, 230.0],
        CityForm::Stacks => [110.0, 420.0],
        CityForm::Belfry => [80.0, 380.0],
        CityForm::Hive => [240.0, 290.0],
        CityForm::Palace => [360.0, 190.0],
        CityForm::Arena => [320.0, 95.0],
        CityForm::Block13 | CityForm::Block14 | CityForm::Block15 => natural(CityForm::Court),
        CityForm::Block16 | CityForm::Block17 | CityForm::Block18 => natural(CityForm::Terrace),
        CityForm::Block19 | CityForm::Block20 | CityForm::Block21 => natural(CityForm::Works),
        CityForm::Block22 | CityForm::Block23 | CityForm::Block24 => natural(CityForm::Vaults),
        CityForm::Tower11 => [170.0, 940.0],
        CityForm::Tower12 => [210.0, 640.0],
        CityForm::Tower13 => [180.0, 700.0],
        CityForm::Tower14 => [130.0, 980.0],
        CityForm::Tower15 => [140.0, 420.0],
        CityForm::Tower16 => [150.0, 480.0],
        CityForm::Tower17 => [220.0, 300.0],
        CityForm::Tower18 => [240.0, 360.0],
        CityForm::Mass5 => [260.0, 700.0],
        CityForm::Mass6 => [320.0, 380.0],
        CityForm::Mass7 => [280.0, 900.0],
        CityForm::Mass8 => [300.0, 540.0],
        CityForm::Starport => [960.0, 300.0],
        // (Its quay, at z = -0.5, looks at the tower.)
        CityForm::Plate1 => [54.0, 20.0],
        CityForm::Plate2 => [84.0, 20.0],
        CityForm::Plate3 => [36.0, 14.0],
        CityForm::Plate4 => [58.0, 20.0],
        CityForm::Plate5 => [80.0, 20.0],
        CityForm::Plate6 => [34.0, 14.0],
    }
}

/// How a world builds (tools/ville/styles.py); its number goes with its meshes and to the shaders.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
#[repr(u32)]
pub enum Style {
    /// Masses split by a cleft, slabs slid over one another, ribs of bronze.
    Cleft = 0,
    /// Raw concrete: masses held up on blades, wider upward, shafts apart, rooms thrown out.
    Carried = 1,
    /// The racks: dwellings in trays between pylons, signs, wet floors.
    Racks = 2,
    /// The yards: plates of steel set on edge, prows, gantries, stacks.
    Yards = 3,
    /// The towns of glass: sheer towers on podiums, signs, screens, lines of light. (4 to 6: styles that were
    /// only drawn, tools/ville/styles.py.)
    Panes = 7,
    /// The towns to come: pale shells over terraces planted with gardens, streets like gorges of light.
    Shells = 8,
    /// The towns of steel: tall blind plated masses in a cold mist, few windows, few lights.
    Steel = 9,
}

impl Style {
    pub const ALL: [Style; 7] = [Style::Cleft, Style::Carried, Style::Racks, Style::Yards, Style::Panes, Style::Shells, Style::Steel];

    /// That of a world, by its kind.
    pub fn of(p: &Preset) -> Style {
        match p.code.get(..3).unwrap_or("").to_ascii_uppercase().as_str() {
            "ECI" => Style::Yards,
            "ECM" => Style::Carried,
            "ECN" => Style::Racks,
            "ECV" => Style::Panes,
            "ECF" => Style::Shells,
            "ECA" => Style::Steel,
            _ => Style::Cleft,
        }
    }

    /// Whether it has the kinds from 64 on, besides those every style has.
    pub fn has_more(self) -> bool {
        matches!(self, Style::Panes | Style::Steel)
    }

    /// Its meshes.
    fn pack(self) -> &'static [u8] {
        // (To try a building before the program has it: PLANETGEN_VILLE, a folder with packs of the same names.)
        static TRIED: std::sync::OnceLock<Vec<(u32, &'static [u8])>> = std::sync::OnceLock::new();
        let tried = TRIED.get_or_init(|| {
            let Ok(dir) = std::env::var("PLANETGEN_VILLE") else { return Vec::new() };
            Style::ALL.iter().zip(["ville", "ville-beton", "ville-neon", "ville-consortium", "ville-verre", "ville-utopie", "ville-acier"]).filter_map(|(s, n)| std::fs::read(format!("{dir}/{n}.bin")).ok().map(|b| (*s as u32, &*b.leak()))).collect()
        });
        if let Some(t) = tried.iter().find(|t| t.0 == self as u32) {
            return t.1;
        }
        match self {
            Style::Cleft => include_bytes!("assets/ville.bin"),
            Style::Carried => include_bytes!("assets/ville-beton.bin"),
            Style::Racks => include_bytes!("assets/ville-neon.bin"),
            Style::Yards => include_bytes!("assets/ville-consortium.bin"),
            Style::Panes => include_bytes!("assets/ville-verre.bin"),
            Style::Shells => include_bytes!("assets/ville-utopie.bin"),
            Style::Steel => include_bytes!("assets/ville-acier.bin"),
        }
    }
}

/// What the generator made: "VIL1", how many meshes, then each: kind, level + 256 x style, corners,
/// indices, the least uv and their span, the corners (14 bytes), the indices (16 bits), up to a multiple
/// of 4.
const CORNER: usize = 14;

fn packed(kind: CityForm, lod: u32, style: Style) -> Option<CityMesh> {
    let pack = style.pack();
    let int = |at: usize| u32::from_le_bytes(pack[at..at + 4].try_into().expect("four bytes"));
    let mut at = 8;
    for _ in 0..if pack.starts_with(b"VIL1") { int(4) } else { 0 } {
        let (corners, indices) = (int(at + 8) as usize, int(at + 12) as usize);
        let body = at + 32;
        // (Sixteen bits an index, or thirty-two where they do not reach.)
        let wide = if corners < 65536 { 2 } else { 4 };
        let end = body + corners * CORNER + indices * wide;
        if int(at) != kind as u32 || int(at + 4) != lod | (style as u32) << 8 {
            at = body + (end - body).next_multiple_of(4);
            continue;
        }
        let [u, v, long, tall] = [16, 20, 24, 28].map(|k| f32::from_bits(int(at + k)));
        let v = pack[body..body + corners * CORNER].chunks_exact(CORNER).map(|c| {
            let q = |k: usize| u16::from_le_bytes([c[k], c[k + 1]]) as f32;
            // (0 and 1 are exact in height: people walk on some of them.)
            let pos = [(q(0) - 32768.0) / 65536.0, (q(2) - 16384.0) / 40960.0, (q(4) - 32768.0) / 65536.0];
            let (x, y) = (c[10] as i8 as f32 / 127.0, c[11] as i8 as f32 / 127.0);
            let z = 1.0 - x.abs() - y.abs();
            let fold = (-z).max(0.0);
            let n = [x - fold.copysign(x), y - fold.copysign(y), z];
            let l = (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]).sqrt();
            Vertex { pos, normal: n.map(|x| x / l), part: [c[12] as f32, c[13] as f32 / 255.0], uv: [u + q(6) / 65535.0 * long, v + q(8) / 65535.0 * tall] }
        });
        let i = pack[body + corners * CORNER..end].chunks_exact(wide).map(|c| if wide == 2 { u16::from_le_bytes([c[0], c[1]]) as u32 } else { u32::from_le_bytes([c[0], c[1], c[2], c[3]]) });
        return Some(CityMesh { v: v.collect(), i: i.collect() });
    }
    None
}

/// The meshes of a form: near, middle, far. Where a style has none, those of the old form it stands for,
/// then those of the first style.
pub fn meshes(kind: CityForm, style: Style) -> [CityMesh; 3] {
    let elder = elder(kind as usize);
    [0, 1, 2].map(|lod| [(kind, style), (elder, style), (kind, Style::Cleft), (elder, Style::Cleft)].into_iter().find_map(|(kind, style)| packed(kind, lod, style)).unwrap_or_else(|| panic!("no {kind:?} in ville.bin: tools/ville/generer.py tout")))
}

/// All of them; nothing for those it does not build.
pub fn all(style: Style) -> impl Iterator<Item = Option<[CityMesh; 3]>> {
    CITY_FORMS.into_iter().map(move |kind| is_built(kind as usize, style).then(|| meshes(kind, style)))
}

#[cfg(test)]
mod tests {
    use super::*;
    type V3 = [f32; 3];

    fn sub(a: V3, b: V3) -> V3 {
        [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
    }
    fn dot(a: V3, b: V3) -> f32 {
        a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    }
    fn cross(a: V3, b: V3) -> V3 {
        [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    }
    fn len(a: V3) -> f32 {
        dot(a, a).sqrt()
    }
    fn norm(a: V3) -> V3 {
        a.map(|x| x / len(a).max(1e-9))
    }

    /// Most triangles of its three meshes.
    fn budget(kind: CityForm) -> [usize; 3] {
        match kind as u32 {
            0..=3 | 24..=35 | 50..=55 | 63..=75 => [16000, 2000, 220],
            20 => [19000, 2000, 220],
            22 => [3000, 260, 44],
            56 => [26000, 3000, 300],
            4..=10 | 21 | 36..=45 | 57..=59 | 76..=83 => [14000, 2000, 220],
            46..=49 | 60 | 84..=87 => [18000, 2400, 260],
            11..=13 | 61 | 62 => [26000, 3000, 300],
            88 => [120000, 24000, 2600],
            89 => [5000, 500, 60],
            90 => [7000, 1000, 110],
            91 => [3500, 420, 60],
            92 => [6000, 800, 120],
            93 => [6000, 700, 60],
            94 => [4000, 600, 100],
            _ => [1600, 230, 24],
        }
    }

    /// The corners of its triangles in metres, with their normals.
    fn triangles(kind: CityForm, m: &CityMesh) -> Vec<([V3; 3], [V3; 3])> {
        let [w, t] = natural(kind);
        let at = |i: u32| { let p = m.v[i as usize].pos; [p[0] * w, p[1] * t, p[2] * w] };
        m.i.chunks(3).map(|c| ([at(c[0]), at(c[1]), at(c[2])], [0, 1, 2].map(|k| m.v[c[k] as usize].normal))).collect()
    }

    /// What each style builds itself.
    fn every() -> impl Iterator<Item = (Style, CityForm, [CityMesh; 3])> {
        Style::ALL.into_iter().flat_map(|style| CITY_FORMS.into_iter().filter(move |&kind| packed(kind, 0, style).is_some()).map(move |kind| (style, kind, meshes(kind, style))))
    }

    #[test]
    fn sound() {
        for style in Style::ALL {
            assert!(style.pack().len() < 44 << 20, "{style:?}: {} bytes", style.pack().len());
        }
        for (style, kind, forms) in every() {
            // (People stand on these, at 1; what they bear is above.)
            let top = if matches!(kind, CityForm::Plaza | CityForm::Steps) { 1.2 } else { 1.001 };
            for (lod, m) in forms.iter().enumerate() {
                let what = format!("{style:?} {kind:?} {lod}");
                assert!(!m.i.is_empty() && m.i.len() % 3 == 0, "{what}: nothing");
                assert!(m.i.len() / 3 <= budget(kind)[lod], "{what}: {} triangles", m.i.len() / 3);
                for v in &m.v {
                    assert!((len(v.normal) - 1.0).abs() < 1e-3, "{what}: normal {:?}", v.normal);
                    assert!(v.uv.iter().all(|x| x.is_finite() && x.abs() < 60.0), "{what}: uv {:?}", v.uv);
                    assert!((30.0..=43.0).contains(&v.part[0]) && (0.0..=1.0).contains(&v.part[1]), "{what}: part {:?}", v.part);
                    // (The packing would have flattened what leaves the box.)
                    assert!(v.pos[0].abs() < 0.49998 || is_small(kind as usize) || kind == CityForm::Plaza, "{what}: out of its box {:?}", v.pos);
                    assert!(v.pos[2].abs() < 0.49998 || is_small(kind as usize) || kind == CityForm::Plaza, "{what}: out of its box {:?}", v.pos);
                    assert!((-0.351..=top).contains(&v.pos[1]), "{what}: too high or low {:?}", v.pos);
                }
                // (But for those no wider than the grid their corners are packed on.)
                let wrong = triangles(kind, m).iter().filter(|(p, n)| { let f = cross(sub(p[1], p[0]), sub(p[2], p[0])); let long = (0..3).map(|k| len(sub(p[k], p[(k + 1) % 3]))).fold(0.0, f32::max); len(f) > long * (natural(kind)[0] * 6e-5).max(1e-3) && n.iter().any(|&n| dot(norm(f), n) < -0.02) }).count();
                assert!(wrong * 500 <= m.i.len() / 3, "{what}: {wrong} faces against their normals");
            }
        }
    }

    /// No two faces in the same plane, facing the same way, over one another: they would flicker.
    #[test]
    fn no_flicker() {
        use std::collections::HashMap;
        for (style, kind, forms) in every() {
            let m = &forms[0];
            let mut planes: HashMap<([i32; 3], i32), Vec<([V3; 3], f32)>> = HashMap::new();
            let (mut area, mut twice) = (0.0, 0.0);
            // (On a starport, by its size: three centimetres, and two of one matter do not show.)
            let vast = kind == CityForm::Starport;
            let fine = if vast { 0.03 } else { natural(kind)[0] * 1e-4 };
            let matter = |k: usize| if vast { m.v[m.i[k * 3] as usize].part[0] } else { 0.0 };
            for (k, (p, _)) in triangles(kind, m).into_iter().enumerate().filter(|(_, (p, _))| p.iter().any(|p| p[1] > 0.01)) {
                let f = cross(sub(p[1], p[0]), sub(p[2], p[0]));
                area += len(f);
                planes.entry((norm(f).map(|x| (x * 200.0).round() as i32), (dot(norm(f), p[0]) / fine).round() as i32)).or_default().push((p, matter(k)));
            }
            for ((n, _), list) in &planes {
                let n = norm(n.map(|x| x as f32));
                for (i, (a, own)) in list.iter().enumerate() {
                    let c = [0, 1, 2].map(|k| (a[0][k] + a[1][k] + a[2][k]) / 3.0);
                    let inside = |t: &[V3; 3]| (0..3).all(|k| dot(cross(sub(t[(k + 1) % 3], t[k]), sub(c, t[k])), n) > 1e-5);
                    if list.iter().enumerate().any(|(j, (b, other))| j != i && (!vast || own != other) && inside(b)) {
                        twice += len(cross(sub(a[1], a[0]), sub(a[2], a[0])));
                    }
                }
            }
            assert!(twice < area * 0.002, "{style:?} {kind:?}: {:.2} % of its faces over one another", 100.0 * twice / area);
        }
    }
}
