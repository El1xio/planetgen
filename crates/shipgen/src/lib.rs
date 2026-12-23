//! shipgen: spaceships seen from above. A ship is an army, a class and a seed; it is built as
//! a list of parts with heights (`design`), then lit into a sprite (`render`) or written as a
//! vector drawing (`svg`). Everything runs on the CPU and shares nothing with the planets.

mod design;
mod kit;
mod render;
mod rng;
mod svg;

pub use design::build;
pub use kit::{Design, Pose};
pub use render::{Image, Quality, render};
pub use svg::svg;

/// Version of the drawing rules, part of every ship code: a ship made by one version must
/// stay the same, so rules that change existing ships go under a new number.
pub const RULES: u32 = 2;

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Army {
    Union,
    Empire,
    Forges,
    Sylve,
    Essaim,
    Consortium,
}

impl Army {
    pub const ALL: [Army; 6] = [Army::Union, Army::Empire, Army::Forges, Army::Sylve, Army::Essaim, Army::Consortium];

    pub fn prefix(self) -> &'static str {
        ["UNI", "EMP", "FOR", "SYL", "ESS", "CON"][self as usize]
    }

    pub fn name(self) -> &'static str {
        ["Union terrienne", "Empire d'Ambre", "Forges de Krag", "Cours de Sylve", "Essaim Noctis", "Consortium Hélion"][self as usize]
    }

    pub fn motto(self) -> &'static str {
        [
            "Militaire et anguleux : nez en biseau, épaules blindées, nacelles sur les ailes.",
            "Dagues d'acier clair : terrasses, tranchées de machinerie, passerelle sur son cou.",
            "Récupérateurs : coques de travers, cabine déportée, bras, cages et rustines.",
            "Luxe et vitesse : fuselages d'une seule courbe, verre noir, ailes effilées.",
            "Lames : un petit cœur entre de longs crochets, lueurs entre les côtes.",
            "Industriel : cabine large, anneaux de propulsion, longs moteurs tubulaires.",
        ][self as usize]
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub enum Class {
    Fighter,
    Corvette,
    Frigate,
    Destroyer,
    Cruiser,
    Battleship,
    Dreadnought,
    Carrier,
    Freighter,
    Stealth,
}

impl Class {
    pub const ALL: [Class; 10] = [
        Class::Fighter,
        Class::Corvette,
        Class::Frigate,
        Class::Stealth,
        Class::Destroyer,
        Class::Cruiser,
        Class::Freighter,
        Class::Battleship,
        Class::Carrier,
        Class::Dreadnought,
    ];

    pub fn prefix(self) -> &'static str {
        ["CHA", "COR", "FRE", "DES", "CRO", "CUI", "SUP", "POR", "CAR", "FUR"][self as usize]
    }

    pub fn name(self) -> &'static str {
        ["Chasseur", "Corvette", "Frégate", "Destroyer", "Croiseur", "Cuirassé", "Vaisseau amiral", "Porte-vaisseaux", "Cargo", "Furtif"][self as usize]
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug, Hash)]
pub struct Spec {
    pub army: Army,
    pub class: Class,
    pub seed: u32,
}

impl Spec {
    /// `SHIP2-EMP-CUI-0000B99A`: the rules' version, the army, the class and the seed.
    pub fn code(&self) -> String {
        format!("SHIP{RULES}-{}-{}-{:08X}", self.army.prefix(), self.class.prefix(), self.seed)
    }

    pub fn parse(code: &str) -> Result<Spec, String> {
        let up = code.trim().to_uppercase();
        let v: Vec<&str> = up.split('-').collect();
        let [version, army, class, seed] = v[..] else {
            return Err("un code ressemble à SHIP2-EMP-CUI-0000B99A".into());
        };
        if version != format!("SHIP{RULES}") {
            return Err(format!("version « {version} » inconnue"));
        }
        let army = Army::ALL.into_iter().find(|a| a.prefix() == army).ok_or(format!("armée « {army} » inconnue"))?;
        let class = Class::ALL.into_iter().find(|c| c.prefix() == class).ok_or(format!("classe « {class} » inconnue"))?;
        let seed = u32::from_str_radix(seed, 16).map_err(|_| format!("graine « {seed} » illisible"))?;
        Ok(Spec { army, class, seed })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn codes_go_round() {
        for army in Army::ALL {
            for class in Class::ALL {
                let s = Spec { army, class, seed: 0xB99A };
                assert_eq!(Spec::parse(&s.code()), Ok(s));
            }
        }
        assert!(Spec::parse("SYS-STG-0000B99A").is_err());
        assert!(Spec::parse("SHIP1-EMP-CUI-0000B99A").is_err());
    }

    /// Every army and class draws something, twice the same.
    #[test]
    fn ships_are_repeatable() {
        let q = Quality { height: 160, over: 1 };
        for army in Army::ALL {
            for class in Class::ALL {
                for seed in 0..2 {
                    let s = Spec { army, class, seed };
                    let a = render(&build(s, &Pose::default()), &q);
                    let b = render(&build(s, &Pose::default()), &q);
                    assert!(a.rgba == b.rgba, "{}", s.code());
                    let solid = a.rgba.chunks(4).filter(|p| p[3] > 200).count();
                    assert!(solid * 25 > a.rgba.len() / 4, "{} est vide", s.code());
                }
            }
        }
    }
}
