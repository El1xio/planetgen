//! shipgen: spaceships seen from above. A ship is a model and a seed; the model is built by
//! hand out of parts with heights (`ships`, with the tools of `model`), the seed gives its
//! paint, name and number. It is then lit into a sprite of any scale (`render`) or written as
//! a vector drawing (`svg`). All on the CPU, sharing nothing with the planets.

mod kit;
mod model;
mod render;
mod rng;
mod ships;
mod svg;

pub use kit::{Design, Pose};
pub use render::{Image, View, render};
pub use svg::svg;

use kit::{Mat, Material, Tex};
use rng::Rng;

/// Version of the models, part of every ship code: a ship made by one version must stay the
/// same, so changes to existing ships go under a new number.
pub const RULES: u32 = 4;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Hull {
    Rapiere,
    Bastion,
    Buse,
    Percheron,
    Martinet,
    Meridien,
}

impl Hull {
    pub const ALL: [Hull; 6] = [Hull::Rapiere, Hull::Bastion, Hull::Buse, Hull::Percheron, Hull::Martinet, Hull::Meridien];

    pub fn prefix(self) -> &'static str {
        ["RAP", "BAS", "BUS", "PER", "MAR", "MER"][self as usize]
    }

    pub fn name(self) -> &'static str {
        ["Rapière", "Bastion", "Buse", "Percheron", "Martinet", "Méridien"][self as usize]
    }

    pub fn role(self) -> &'static str {
        ["Chasseur lourd", "Frégate d'escorte", "Chasseur embarqué", "Transport d'assaut", "Intercepteur", "Corvette d'exploration"][self as usize]
    }

    /// The yard whose manners it borrows.
    pub fn spirit(self) -> &'static str {
        ["Aegis", "Aegis", "Anvil", "Anvil", "Kruger", "RSI"][self as usize]
    }

    /// Length in metres, width of a seam.
    fn size(self) -> (f32, f32) {
        [(24.0, 0.014), (118.0, 0.06), (22.0, 0.014), (41.0, 0.022), (15.0, 0.01), (63.0, 0.032)][self as usize]
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub struct Spec {
    pub hull: Hull,
    pub seed: u32,
}

impl Spec {
    /// `SHIP4-RAP-0000B99A`: the version of the models, the model and the seed.
    pub fn code(&self) -> String {
        format!("SHIP{RULES}-{}-{:08X}", self.hull.prefix(), self.seed)
    }

    pub fn parse(code: &str) -> Result<Spec, String> {
        let up = code.trim().to_uppercase();
        let v: Vec<&str> = up.split('-').collect();
        if let Some(v) = v.first().filter(|v| v.starts_with("SHIP") && **v != format!("SHIP{RULES}")) {
            return Err(format!("les vaisseaux « {v} » ont été abandonnés avec leur version"));
        }
        let [_, hull, seed] = v[..] else {
            return Err("un code ressemble à SHIP4-RAP-0000B99A".into());
        };
        let hull = Hull::ALL.into_iter().find(|h| h.prefix() == hull).ok_or(format!("modèle « {hull} » inconnu"))?;
        let seed = u32::from_str_radix(seed, 16).map_err(|_| format!("graine « {seed} » illisible"))?;
        Ok(Spec { hull, seed })
    }
}

fn rgb(h: u32) -> [f32; 3] {
    [(h >> 16 & 255) as f32 / 255.0, (h >> 8 & 255) as f32 / 255.0, (h & 255) as f32 / 255.0]
}

/// Liveries of a yard: main paint, second, pale, trim, accent, lettering.
fn liveries(hull: Hull) -> &'static [[u32; 6]] {
    match hull.spirit() {
        "Aegis" => &[
            [0x6f7579, 0x4c5257, 0x90959a, 0x2c3034, 0xb5562f, 0xd6d8d8],
            [0x6a6d55, 0x4c5145, 0x85876d, 0x2d302b, 0xc98a3f, 0xe0ddd0],
            [0x3d4348, 0x2b3035, 0x666c71, 0x1c1f22, 0x9c2f2c, 0xc9ccce],
            [0x4d5b69, 0x353f4a, 0x7c8a97, 0x23282e, 0xc7a455, 0xe2e4e4],
        ],
        "Anvil" => &[
            [0x5d6b78, 0x47505a, 0x9b9c9a, 0x2b2f34, 0xb9bcbc, 0xd9dbdb],
            [0x7a7a68, 0x585a4e, 0xa3a08c, 0x31322d, 0x9c4a2c, 0xe2dfd0],
            [0x5f8398, 0x47606f, 0xb9c0c4, 0x2a3036, 0xd8dbdc, 0x1f262b],
            [0x55524c, 0x3d3b38, 0x8d8a82, 0x262523, 0xc08a35, 0xddd8ca],
        ],
        "Kruger" => &[
            [0xa9abad, 0x7f8386, 0xc4c6c7, 0x2c2f32, 0x8e2428, 0x26292c],
            [0xc9cac8, 0x8f9393, 0xdcdcda, 0x303336, 0xc79a2e, 0x2a2d30],
            [0x2f3438, 0x474d52, 0x6d7276, 0x1b1d20, 0xb08a4e, 0xc9cacb],
        ],
        _ => &[
            [0x8b9190, 0x5f6566, 0xb0b4b2, 0x33383a, 0xc4552e, 0xdcdedd],
            [0x9da3ab, 0x6a717a, 0xc3c7cc, 0x343a42, 0x3f6aa3, 0x23282e],
            [0x62676b, 0x474c50, 0x8b8f92, 0x26292c, 0x4f86a8, 0xd2d5d6],
        ],
    }
}

fn palette(spec: Spec) -> (Vec<Material>, [f32; 3]) {
    let mut r = Rng::new(spec.seed as u64 ^ (spec.hull as u64) << 40, "paint");
    let c = r.pick(liveries(spec.hull));
    // The first seeds show the first liveries, in order.
    let list = liveries(spec.hull);
    let c = list.get(spec.seed as usize).copied().unwrap_or(c);
    let polished = spec.hull == Hull::Martinet;
    let paint = |h: u32| Material { color: rgb(h), metal: if polished { 0.72 } else { 0.3 }, rough: if polished { 0.3 } else { 0.46 }, emit: 0.0, tex: Tex::Paint };
    let metal = |h: u32, rough: f32| Material { color: rgb(h), metal: 0.92, rough, emit: 0.0, tex: Tex::Metal };
    let plain = |h: u32, rough: f32| Material { color: rgb(h), metal: 0.0, rough, emit: 0.0, tex: Tex::Plain };
    let light = |h: u32, emit: f32| Material { color: rgb(h), metal: 0.0, rough: 1.0, emit, tex: Tex::Plain };
    let glow = 0x86b8ff;
    let mats = vec![
        paint(c[0]),
        paint(c[1]),
        paint(c[2]),
        paint(c[3]),
        Material { metal: 0.05, ..paint(c[4]) },
        Material { metal: 0.0, rough: 0.6, tex: Tex::Plain, ..paint(c[5]) },
        plain(0x15171a, 0.7),
        Material { color: rgb(0x4a4d50), metal: 0.6, rough: 0.5, emit: 0.0, tex: Tex::Mech },
        metal(0x55585c, 0.4),
        metal(0xb4b6b8, 0.3),
        metal(0x7a7672, 0.32),
        plain(0x25282c, 0.8),
        plain(0x4c5348, 0.8),
        light(0x6fd0ff, 0.9),
        light(0xdcebff, 2.2),
        light(0xffe6bf, 1.5),
        light(0xff3b30, 1.4),
        light(0x3bff7a, 1.2),
        Material { color: rgb(0x0b1014), metal: 0.5, rough: 0.12, emit: 0.0, tex: Tex::Plain },
    ];
    debug_assert_eq!(mats.len(), Mat::Lens as usize + 1);
    (mats, rgb(glow))
}

pub fn build(spec: Spec, pose: &Pose) -> Design {
    let (length, seam) = spec.hull.size();
    let (mats, glow) = palette(spec);
    let mut r = Rng::new(spec.seed as u64 ^ (spec.hull as u64) << 40, "name");
    let name = r.pick(&["Vigilante", "Valmy", "Surcouf", "Aurore", "Constance", "Tempête", "Suffren", "Orion", "Sirocco", "Némésis", "Boréal", "Cassard", "Ardente", "Sentinelle", "Achéron", "Mistral"]);
    let d = Design {
        spec,
        name: name.to_owned(),
        parts: Vec::new(),
        boxes: Vec::new(),
        plumes: Vec::new(),
        mats,
        glow,
        wear: pose.wear,
        length,
        seam,
        turrets: 0,
        guns: 0,
        missiles: 0,
        crew: 1,
    };
    // Panels and fittings belong to the model, not to the seed.
    let mut m = model::Model { d, pose: *pose, rng: Rng::new(spec.hull as u64, "model"), cap: f32::MAX, taken: Vec::new() };
    match spec.hull {
        Hull::Rapiere => ships::rapiere(&mut m),
        Hull::Bastion => ships::bastion(&mut m),
        Hull::Buse => ships::buse(&mut m),
        Hull::Percheron => ships::percheron(&mut m),
        Hull::Martinet => ships::martinet(&mut m),
        Hull::Meridien => ships::meridien(&mut m),
    }
    m.d
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn codes_go_round() {
        for hull in Hull::ALL {
            let s = Spec { hull, seed: 0xB99A };
            assert_eq!(Spec::parse(&s.code()), Ok(s));
        }
        assert!(Spec::parse("SYS-STG-0000B99A").is_err());
        assert!(Spec::parse("SHIP3-UNI-COR-0000B99A").is_err());
    }

    /// Each ship is drawn twice the same, and in one piece.
    #[test]
    fn ships_are_whole() {
        for hull in Hull::ALL {
            let d = build(Spec { hull, seed: 3 }, &Pose { thrust: 0.0, ..Pose::default() });
            let v = View::fit(&d, 700, 1);
            let i = render(&d, &v);
            assert!(i.rgba == render(&d, &v).rgba);
            let w = i.width as usize;
            let mut solid: Vec<bool> = i.rgba.chunks(4).map(|p| p[3] == 255).collect();
            let mut sizes = Vec::new();
            for k in 0..solid.len() {
                if !solid[k] {
                    continue;
                }
                let (mut todo, mut n) = (vec![k], 0);
                solid[k] = false;
                while let Some(k) = todo.pop() {
                    n += 1;
                    for d in [-1i64, 1, w as i64, -(w as i64), w as i64 + 1, w as i64 - 1, 1 - w as i64, -1 - w as i64] {
                        let q = k as i64 + d;
                        if q >= 0 && (q as usize) < solid.len() && solid[q as usize] {
                            solid[q as usize] = false;
                            todo.push(q as usize);
                        }
                    }
                }
                sizes.push(n);
            }
            sizes.sort();
            let main = sizes.pop().unwrap_or(0);
            let loose: usize = sizes.iter().sum();
            assert!(loose * 400 < main, "{} : {loose} points à côté de {main}", hull.name());
        }
    }

    /// A part of a ship is the same alone as in the whole picture.
    #[test]
    fn pieces_match_the_whole() {
        let d = build(Spec { hull: Hull::Buse, seed: 0 }, &Pose::default());
        let whole = View::whole(&d, 20.0, 1);
        let a = render(&d, &whole);
        let [w, h] = whole.size();
        let top = h / 3;
        let area = [whole.area[0], whole.area[1] + top as f32 / 20.0, whole.area[2], whole.area[1] + (top + 100) as f32 / 20.0];
        let b = render(&d, &View { area, ..whole });
        let from = (top * w * 4) as usize;
        let far = a.rgba[from..from + b.rgba.len()].iter().zip(&b.rgba).filter(|(a, b)| a.abs_diff(**b) > 12).count();
        assert!(far * 100 < b.rgba.len(), "{far} valeurs différentes sur {}", b.rgba.len());
    }
}
