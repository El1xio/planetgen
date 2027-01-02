//! The buildings of the city worlds: megablocks whose roofs are the ground seen from the air, towers,
//! landmarks, and what flies between them. Great masses split by a cleft, slabs slid over one another,
//! ribs that leave the walls, water and lanterns. They are modelled, unwrapped and lit in Blender by the
//! generator of tools/ville, which packs them in assets/ville-<style>-<family>.bin; here they are only read.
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
    // What gives the quarters each a face of its own (plan::Trade): blocks of the port, of industry, homes in steps,
    // gardens; then towers, homes piled up four blocks wide, and what stands alone.
    Pads,
    Hangars,
    Tanks,
    Slope1,
    Slope2,
    Park,
    Watch,
    Power,
    Stacks,
    Belfry,
    Hive,
    Palace,
    Arena,
    Park2,
    // More megablocks, for the styles that have them (`has_more`); more towers and masses, for all.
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
    // More homes in steps, for the first two.
    Slope3,
    Slope4,
    Slope5,
    Slope6,
    // Towers and masses again, for the styles that had the last ones first (`has_more`).
    Tower19,
    Tower20,
    Tower21,
    Tower22,
    Tower23,
    Tower24,
    Mass9,
    Mass10,
    // (Kept for the starports in the shape of a star: no style builds these yet.)
    Star1,
    Star2,
    Star3,
    Star4,
    Star5,
    Star6,
    Star7,
    Star8,
    // The slab at the feet of the towers of affairs (town/plan.rs: `slab`): its tiles, the walk along its edge; then
    // what is set on it: footbridges, podiums round the feet of towers, shops, monuments, small things.
    Slab1,
    Slab2,
    Slab3,
    Quay,
    Footbridge,
    Podium1,
    Podium2,
    Shops1,
    Shops2,
    Shops3,
    Monument1,
    Monument2,
    Monument3,
    Monument4,
    Bench,
    Kiosk,
    Station,
    // Between two floors of the slab: a wall, a stair, seats in steps.
    LevelWall,
    LevelStair,
    LevelSeats,
    // Of the town on a floor alone: whole blocks of 240 m, their houses, lanes, stairs and lower town in one mesh (tools/ville/ilots).
    Isle1,
    Isle2,
    Isle3,
    Isle4,
    Isle5,
    Isle6,
    Isle7,
    Isle8,
    Isle9,
    Isle10,
    Isle11,
    Isle12,
    // Of the same town: the golden statues of the goddess Malitia (tools/ville/sculta/malitia), one to a phase: dawn, day, night.
    Malitia1,
    Malitia2,
    Malitia3,
}

pub const CITY_KINDS: usize = 150;

pub const CITY_FORMS: [CityForm; CITY_KINDS] = {
    use CityForm::*;
    [
        Court, Terrace, Works, Vaults, Deco, Twin, Fin, Arch, Needle, Lantern, Strata, Shell, Assembly, Nave, Speeder, Barge, Mast, Bridge, Rail, Statue,
        Plaza, Cascade, Ledge, Steps, Block1, Block2, Block3, Block4, Block5, Block6, Block7, Block8, Block9, Block10, Block11, Block12, Tower1, Tower2, Tower3,
        Tower4, Tower5, Tower6, Tower7, Tower8, Tower9, Tower10, Mass1, Mass2, Mass3, Mass4,
        Pads, Hangars, Tanks, Slope1, Slope2, Park, Watch, Power, Stacks, Belfry, Hive, Palace, Arena, Park2,
        Block13, Block14, Block15, Block16, Block17, Block18, Block19, Block20, Block21, Block22, Block23, Block24,
        Tower11, Tower12, Tower13, Tower14, Tower15, Tower16, Tower17, Tower18, Mass5, Mass6, Mass7, Mass8, Starport, Plate1, Plate2, Plate3, Plate4, Plate5, Plate6,
        Slope3, Slope4, Slope5, Slope6, Tower19, Tower20, Tower21, Tower22, Tower23, Tower24, Mass9, Mass10,
        Star1, Star2, Star3, Star4, Star5, Star6, Star7, Star8,
        Slab1, Slab2, Slab3, Quay, Footbridge, Podium1, Podium2, Shops1, Shops2, Shops3, Monument1, Monument2, Monument3, Monument4, Bench, Kiosk, Station, LevelWall, LevelStair, LevelSeats,
        Isle1, Isle2, Isle3, Isle4, Isle5, Isle6, Isle7, Isle8, Isle9, Isle10, Isle11, Isle12,
        Malitia1, Malitia2, Malitia3,
    ]
};

impl CityForm {
    pub const ALL: [CityForm; CITY_KINDS] = CITY_FORMS;
}

/// (By number, as the plan and the lists have them; the same in ground_city_sow.wgsl.)
/// Whether it is a megablock of the crust, or a square.
pub fn is_block(kind: usize) -> bool {
    matches!(kind, 0..=3 | 20 | 24..=35 | 50..=55 | 63..=75 | 95..=98) || is_slab(kind) || is_isle(kind)
}
/// Whether it is one of the houses of the town on a floor: they stand on the floor, not down in the streets (`on_deck` in
/// ground_city.wgsl).
pub fn is_raised(kind: usize, style: Style) -> bool {
    style == Style::Steel(Make::Floored) && !is_small(kind) && !is_slab(kind) && !is_isle(kind)
}
/// Whether it is small: ships, bridges, what hangs on walls or stands on the squares or the slab, the plates that hover.
pub fn is_small(kind: usize) -> bool {
    matches!(kind, 14..=19 | 22 | 23) || is_plate(kind) || is_ware(kind)
}
/// Whether it is set on that floor: footbridges, podiums, shops, monuments (`is_ware` in ground_city_sow.wgsl).
pub fn is_ware(kind: usize) -> bool {
    matches!(kind, 119..=134) || is_statue(kind)
}
/// Whether it is a statue of Malitia, in the town on a floor.
pub const STATUES: std::ops::RangeInclusive<usize> = 147..=149;
pub fn is_statue(kind: usize) -> bool {
    STATUES.contains(&kind)
}
/// Whether it is a piece of the floor between the towers of affairs, level with the deck.
pub fn is_slab(kind: usize) -> bool {
    matches!(kind, 115..=118)
}
/// Whether it is a whole block of the town on a floor, with its own ground: that lies `DECK` over the bottom of its box.
pub const ISLES: std::ops::RangeInclusive<usize> = 135..=146;
pub fn is_isle(kind: usize) -> bool {
    ISLES.contains(&kind)
}
/// Whether it hovers beside a tower, for ships to set down on.
pub fn is_plate(kind: usize) -> bool {
    matches!(kind, 89..=94)
}
/// The old one whose place it takes.
pub fn cousin(kind: usize) -> usize {
    match kind {
        24..=35 => (kind - 24) / 3,
        36..=45 => [4, 4, 5, 5, 6, 6, 7, 9, 10, 21][kind - 36],
        54 | 95..=98 => 53,
        64..=75 => (kind - 64) / 3,
        76..=83 => [4, 4, 5, 6, 7, 9, 10, 21][kind - 76],
        99..=104 => [4, 5, 6, 7, 9, 21][kind - 99],
        _ => kind,
    }
}

/// The older one that stands for it in a style without it.
fn elder(kind: usize) -> CityForm {
    use CityForm::*;
    match kind {
        46..=49 | 84..=87 | 105 | 106 => Cascade,
        88 => Assembly,
        95..=98 => Terrace,
        107..=114 => Starport,
        115..=118 => Plaza,
        119..=134 | 147..=149 => Steps,
        135..=146 => Plaza,
        50..=63 => [Works, Works, Works, Terrace, Terrace, Terrace, Lantern, Cascade, Deco, Arch, Cascade, Assembly, Shell, Terrace][kind - 50],
        _ => CITY_FORMS[cousin(kind)],
    }
}

/// Whether a style builds a kind at all.
pub fn is_built(kind: usize, style: Style) -> bool {
    match kind {
        135..=149 => style == Style::Steel(Make::Floored),
        _ if style == Style::Steel(Make::Floored) => style.makes(kind) || is_small(kind) || kind == 118,
        24..=45 | 76..=87 if style.borrows() => style.makes(kind),
        64..=75 | 99..=106 => style.has_more(),
        107..=114 => false,
        115..=134 => style.has_slab(),
        _ => true,
    }
}

/// The one of its own blocks that a town of steel with houses of its own puts where the first has homes in steps.
fn stands_in(kind: usize, style: Style) -> CityForm {
    let n = match kind {
        53 | 54 => kind - 53,
        95..=98 => kind - 93,
        _ => return CITY_FORMS[kind],
    };
    let own: Vec<usize> = (0..=3).chain(24..=35).filter(|&k| style.borrows() && style.makes(k)).collect();
    if own.is_empty() { CITY_FORMS[kind] } else { CITY_FORMS[own[(5 * n + 2) % own.len()]] }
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
        CityForm::Slope1 | CityForm::Slope2 | CityForm::Slope3 | CityForm::Slope4 | CityForm::Slope5 | CityForm::Slope6 => [110.0, 90.0],
        CityForm::Park | CityForm::Park2 => [110.0, 95.0],
        CityForm::Watch => [90.0, 260.0],
        CityForm::Power => [150.0, 120.0],
        CityForm::Stacks => [60.0, 155.0],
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
        CityForm::Tower19 => natural(CityForm::Tower11),
        CityForm::Tower20 => natural(CityForm::Tower13),
        CityForm::Tower21 => natural(CityForm::Tower14),
        CityForm::Tower22 => natural(CityForm::Tower15),
        CityForm::Tower23 => natural(CityForm::Tower16),
        CityForm::Tower24 => natural(CityForm::Tower18),
        CityForm::Mass9 => natural(CityForm::Mass5),
        CityForm::Mass10 => natural(CityForm::Mass8),
        CityForm::Starport => [960.0, 300.0],
        CityForm::Star1 | CityForm::Star2 | CityForm::Star3 | CityForm::Star4 | CityForm::Star5 | CityForm::Star6 | CityForm::Star7 | CityForm::Star8 => natural(CityForm::Starport),
        CityForm::Slab1 | CityForm::Slab2 => [80.0, 90.0],
        // (The void is at z = 0.5 of a quay.)
        CityForm::Slab3 | CityForm::Quay => [40.0, 90.0],
        // (Along x, its deck six metres up.)
        CityForm::Footbridge => [100.0, 12.0],
        CityForm::Podium1 => [90.0, 10.0],
        CityForm::Podium2 => [200.0, 12.0],
        CityForm::Shops1 | CityForm::Shops2 => [72.0, 14.0],
        CityForm::Shops3 => [72.0, 18.0],
        CityForm::Monument1 => [90.0, 70.0],
        CityForm::Monument2 => [90.0, 60.0],
        CityForm::Monument3 => [90.0, 34.0],
        CityForm::Monument4 => [80.0, 45.0],
        CityForm::Bench => [36.0, 9.0],
        CityForm::Kiosk => [34.0, 9.0],
        CityForm::Station => [36.0, 10.0],
        // (Half as tall as this from floor to floor; the low one at z = 0.5.)
        CityForm::LevelWall | CityForm::LevelStair | CityForm::LevelSeats => [40.0, 4.8],
        // (Its quay, at z = -0.5, looks at the tower.)
        CityForm::Plate1 => [54.0, 20.0],
        CityForm::Plate2 => [84.0, 20.0],
        CityForm::Plate3 => [36.0, 14.0],
        CityForm::Plate4 => [58.0, 20.0],
        CityForm::Plate5 => [80.0, 20.0],
        CityForm::Plate6 => [34.0, 14.0],
        // (STATUES in sortes.py.)
        CityForm::Malitia1 => [11.7, 26.4],
        CityForm::Malitia2 => [15.9, 23.0],
        CityForm::Malitia3 => [7.6, 19.0],
        _ => [240.0, 240.0],
    }
}

/// How a world builds (tools/ville/styles.py); its number goes with its meshes (`pack`) and to the shaders (`number`).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Style {
    /// Masses split by a cleft, slabs slid over one another, ribs of bronze.
    Cleft,
    /// Raw concrete: masses held up on blades, wider upward, shafts apart, rooms thrown out.
    Carried,
    /// The racks: dwellings in trays between pylons, signs, wet floors.
    Racks,
    /// The yards: plates of steel set on edge, prows, gantries, stacks.
    Yards,
    /// The towns of glass: sheer towers on podiums, signs, screens, lines of light. (4 to 6: styles that were
    /// only drawn, tools/ville/styles.py.)
    Panes,
    /// The towns to come: pale shells over terraces planted with gardens, streets like gorges of light.
    Shells,
    /// The towns of steel: tall blind plated masses in a cold mist, few windows, few lights.
    Steel(Make),
}

/// Whose houses a town of steel has. All but the first have blocks and towers of their own, cut in one piece (tools/ville:
/// recettes_monolithes.py and so on), and take the rest from the first; their colours are those of their planet.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Make {
    Kept,
    Monoliths,
    Jointed,
    Bastions,
    Cliffs,
    /// The monoliths again, at their true size and many of them small, on one floor (town/plan/floored.rs).
    Floored,
}

impl Style {
    pub const ALL: [Style; 12] = [
        Style::Cleft, Style::Carried, Style::Racks, Style::Yards, Style::Panes, Style::Shells, Style::Steel(Make::Kept),
        Style::Steel(Make::Monoliths), Style::Steel(Make::Jointed), Style::Steel(Make::Bastions), Style::Steel(Make::Cliffs),
        Style::Steel(Make::Floored),
    ];

    /// To the shaders all the towns of steel are one, but for that on a floor.
    pub fn number(self) -> u32 {
        match self {
            Style::Cleft => 0,
            Style::Carried => 1,
            Style::Racks => 2,
            Style::Yards => 3,
            Style::Panes => 7,
            Style::Shells => 8,
            Style::Steel(Make::Floored) => 10,
            Style::Steel(_) => 9,
        }
    }
    /// In the packs each has its own.
    fn pack(self) -> u32 {
        if let Style::Steel(m) = self { 9 + m as u32 } else { self.number() }
    }

    /// That of a world, by its kind.
    pub fn of(p: &Preset) -> Style {
        match p.code.get(..3).unwrap_or("").to_ascii_uppercase().as_str() {
            "ECI" => Style::Yards,
            "ECM" => Style::Carried,
            "ECN" => Style::Racks,
            "ECV" => Style::Panes,
            "ECF" => Style::Shells,
            "ECA" => Style::Steel(Make::Kept),
            "ACM" => Style::Steel(Make::Monoliths),
            "ACA" => Style::Steel(Make::Jointed),
            "ACB" => Style::Steel(Make::Bastions),
            "ACF" => Style::Steel(Make::Cliffs),
            "ECP" => Style::Steel(Make::Floored),
            _ => Style::Cleft,
        }
    }

    /// Whether it has the megablocks 64 to 75 and the towers 99 to 106, besides what every style has.
    pub fn has_more(self) -> bool {
        matches!(self, Style::Panes | Style::Steel(Make::Kept))
    }

    /// Whether half of its quarters of affairs stand on a slab one walks on.
    pub fn has_slab(self) -> bool {
        matches!(self, Style::Steel(_))
    }

    /// Whether it is one of the towns of steel that have some houses of their own, and take the others from the first.
    pub fn borrows(self) -> bool {
        matches!(self, Style::Steel(m) if m != Make::Kept)
    }

    /// Whether its own packs have a kind.
    pub fn makes(self, kind: usize) -> bool {
        static MADE: [std::sync::OnceLock<[bool; CITY_KINDS]>; Style::ALL.len()] = [const { std::sync::OnceLock::new() }; Style::ALL.len()];
        let own = Style::ALL.iter().position(|s| *s == self).expect("a style");
        MADE[own].get_or_init(|| std::array::from_fn(|k| self.tried().iter().chain(self.packs()).any(|p| place(p, k as u32, 0, self).is_some())))[kind]
    }

    /// What its files are called, after "ville-".
    fn name(self) -> &'static str {
        match self {
            Style::Cleft => "faille",
            Style::Carried => "beton",
            Style::Racks => "neon",
            Style::Yards => "consortium",
            Style::Panes => "verre",
            Style::Shells => "utopie",
            Style::Steel(Make::Kept) => "acier",
            Style::Steel(Make::Monoliths) => "monolithes",
            Style::Steel(Make::Jointed) => "articulees",
            Style::Steel(Make::Bastions) => "bastions",
            Style::Steel(Make::Cliffs) => "falaises",
            Style::Steel(Make::Floored) => "plancher",
        }
    }

    /// To try buildings before the program has them: PLANETGEN_VILLE, a folder with packs of the same names (or one for a
    /// whole style, ville-<style>.bin, ville.bin for the first). What is in one goes before what the program has; the rest stays.
    fn tried(self) -> &'static [&'static [u8]] {
        static TRIED: std::sync::OnceLock<Vec<Vec<&'static [u8]>>> = std::sync::OnceLock::new();
        let tried = TRIED.get_or_init(|| {
            let Ok(dir) = std::env::var("PLANETGEN_VILLE") else { return Vec::new() };
            let read = |name: String| std::fs::read(format!("{dir}/{name}.bin")).ok().map(|b| &*b.leak());
            Style::ALL
                .iter()
                .map(|s| {
                    let whole = if *s == Style::Cleft { read("ville".into()) } else { None };
                    let families = FAMILIES.iter().filter_map(|f| read(format!("ville-{}-{f}", s.name())));
                    whole.into_iter().chain(read(format!("ville-{}", s.name()))).chain(families).chain(read(format!("ville-{}-ilots", s.name()))).collect()
                })
                .collect()
        });
        Style::ALL.iter().position(|s| *s == self).and_then(|k| tried.get(k)).map_or(&[], |t| t)
    }

    /// Its meshes, a file for each family.
    fn packs(self) -> &'static [&'static [u8]; 6] {
        macro_rules! of {
            ($style:literal) => {
                of!($style, "blocs", "tours", "quartiers", "gradins", "port", "petits")
            };
            ($style:literal, $($family:literal),*) => {
                &[$(include_bytes!(concat!("assets/ville-", $style, "-", $family, ".bin"))),*]
            };
        }
        match self {
            Style::Cleft => of!("faille"),
            Style::Carried => of!("beton"),
            Style::Racks => of!("neon"),
            Style::Yards => of!("consortium"),
            Style::Panes => of!("verre"),
            Style::Shells => of!("utopie"),
            Style::Steel(Make::Kept) => of!("acier"),
            Style::Steel(Make::Monoliths) => of!("monolithes"),
            Style::Steel(Make::Jointed) => of!("articulees"),
            Style::Steel(Make::Bastions) => of!("bastions"),
            Style::Steel(Make::Cliffs) => of!("falaises"),
            Style::Steel(Make::Floored) => of!("plancher"),
        }
    }
}

/// The files of a style, as in tools/ville/sortes.py: a new building changes only its own.
const FAMILIES: [&str; 6] = ["blocs", "tours", "quartiers", "gradins", "port", "petits"];

/// Bytes of a corner.
const CORNER: usize = 14;

fn packed(kind: u32, lod: u32, style: Style) -> Option<CityMesh> {
    if is_isle(kind as usize) {
        static ISLES: &[u8] = include_bytes!("assets/ville-plancher-ilots.bin");
        return style.tried().iter().copied().chain([ISLES]).find_map(|p| found(p, kind, lod, style));
    }
    style.tried().iter().chain(style.packs()).find_map(|p| found(p, kind, lod, style))
}

/// What the generator made: "VIL2", how many meshes, then each: kind, level + 256 x style, corners, indices, the least uv
/// and their span, then how long is what follows, squeezed (tools/ville/paquets.py says how). "VIL1", which trial packs may
/// be: the same but for the corners (14 bytes) and the indices (16 bits, or 32 where they do not reach) plain, up to a
/// multiple of 4.
fn found(pack: &[u8], kind: u32, lod: u32, style: Style) -> Option<CityMesh> {
    let int = |at: usize| u32::from_le_bytes(pack[at..at + 4].try_into().expect("four bytes"));
    let squeezed = pack.starts_with(b"VIL2");
    let (at, body, end) = place(pack, kind, lod, style)?;
    let (corners, indices) = (int(at + 8) as usize, int(at + 12) as usize);
    let wide = if corners < 65536 { 2 } else { 4 };
    let [u, v, long, tall] = [16, 20, 24, 28].map(|k| f32::from_bits(int(at + k)));
    let corner = |c: &[u8]| {
        let q = |k: usize| u16::from_le_bytes([c[k], c[k + 1]]) as f32;
        // (0 and 1 are exact in height: people walk on some of them.)
        let pos = [(q(0) - 32768.0) / 65536.0, (q(2) - 16384.0) / 40960.0, (q(4) - 32768.0) / 65536.0];
        let (x, y) = (c[10] as i8 as f32 / 127.0, c[11] as i8 as f32 / 127.0);
        let z = 1.0 - x.abs() - y.abs();
        let fold = (-z).max(0.0);
        let n = [x - fold.copysign(x), y - fold.copysign(y), z];
        let l = (n[0] * n[0] + n[1] * n[1] + n[2] * n[2]).sqrt();
        let mut part = [c[12] as f32, c[13] as f32 / 255.0];
        if is_isle(kind as usize) && c[12] != 42 {
            // (Two lights in one byte, nine steps each, squared: the sky, and the lamps of the block, told with its matter.)
            let (sky, lamps) = (c[13] / 27, c[13] / 3 % 9);
            part = [part[0] + lamps as f32 / 8.0 * 0.45, (sky as f32 / 8.0).powi(2)];
        }
        Vertex { pos, normal: n.map(|x| x / l), part, uv: [u + q(6) / 65535.0 * long, v + q(8) / 65535.0 * tall] }
    };
    if squeezed {
        let (v, i) = loosened(&pack[body..end], corners, indices);
        return Some(CityMesh { v: v.chunks_exact(CORNER).map(corner).collect(), i });
    }
    let v = pack[body..body + corners * CORNER].chunks_exact(CORNER).map(corner);
    let i = pack[body + corners * CORNER..end].chunks_exact(wide).map(|c| if wide == 2 { u16::from_le_bytes([c[0], c[1]]) as u32 } else { u32::from_le_bytes([c[0], c[1], c[2], c[3]]) });
    Some(CityMesh { v: v.collect(), i: i.collect() })
}

/// Where a mesh is in a pack: its head, its body, the end of it.
fn place(pack: &[u8], kind: u32, lod: u32, style: Style) -> Option<(usize, usize, usize)> {
    let int = |at: usize| u32::from_le_bytes(pack[at..at + 4].try_into().expect("four bytes"));
    let squeezed = pack.starts_with(b"VIL2");
    let mut at = 8;
    for _ in 0..if squeezed || pack.starts_with(b"VIL1") { int(4) } else { 0 } {
        let (corners, indices) = (int(at + 8) as usize, int(at + 12) as usize);
        let wide = if corners < 65536 { 2 } else { 4 };
        let (body, end, next) = if squeezed {
            let end = at + 36 + int(at + 32) as usize;
            (at + 36, end, end)
        } else {
            let long = corners * CORNER + indices * wide;
            (at + 32, at + 32 + long, at + 32 + long.next_multiple_of(4))
        };
        if int(at) != kind || int(at + 4) != lod | style.pack() << 8 {
            at = next;
            continue;
        }
        return Some((at, body, end));
    }
    None
}

/// The corners and the indices of a squeezed mesh, as they were (`desserrer` in tools/ville/paquets.py).
fn loosened(stream: &[u8], corners: usize, indices: usize) -> (Vec<u8>, Vec<u32>) {
    use std::io::Read;
    let long = corners * CORNER + indices * 3;
    let mut plain = Vec::with_capacity(long);
    flate2::read::ZlibDecoder::new(stream).read_to_end(&mut plain).expect("a pack of buildings");
    assert_eq!(plain.len(), long, "a pack of buildings");
    let (columns, steps) = plain.split_at(corners * CORNER);
    let mut v = vec![0; corners * CORNER];
    // Five numbers of sixteen bits, each told by how far it is from the corner before: low bytes, then high ones.
    for k in 0..5 {
        let (low, high) = (&columns[k * corners..][..corners], &columns[(k + 5) * corners..][..corners]);
        let mut x = 0u16;
        for ((c, &l), &h) in v.chunks_exact_mut(CORNER).zip(low).zip(high) {
            let z = u16::from_le_bytes([l, h]);
            x = x.wrapping_add((z >> 1) ^ (z & 1).wrapping_neg());
            c[2 * k..2 * k + 2].copy_from_slice(&x.to_le_bytes());
        }
    }
    for k in 10..CORNER {
        for (c, &b) in v.chunks_exact_mut(CORNER).zip(&columns[k * corners..][..corners]) {
            c[k] = b;
        }
    }
    // How far back from the first corner not yet seen; 0 is that one.
    let mut seen = 0u32;
    let i = (0..indices).map(|n| {
        let back = u32::from_le_bytes([steps[n], steps[n + indices], steps[n + 2 * indices], 0]);
        let i = seen - back;
        seen += (back == 0) as u32;
        i
    });
    let i: Vec<u32> = i.collect();
    // Back in the order of their bytes, as the generator leaves them: the lamps of the roofs go by the first of equals.
    let mut order: Vec<([u8; CORNER], u32)> = v.chunks_exact(CORNER).zip(0..).map(|(c, k)| (c.try_into().expect("a corner"), k)).collect();
    order.sort_unstable();
    let mut rank = vec![0; corners];
    for ((c, from), (k, to)) in order.iter().zip(v.chunks_exact_mut(CORNER).enumerate()) {
        rank[*from as usize] = k as u32;
        to.copy_from_slice(c);
    }
    (v, i.into_iter().map(|k| rank[k as usize]).collect())
}

/// Paints of the scenes in the streets of the town on a floor: the matter among those of the shops (`Of` in town/shops.rs) and its
/// tint, for a sign of light numbered from 17 on in its packs (PEINTS in rue.py, that cut them, in the same order).
const STREET_PAINTS: [(u8, u32); 51] = [
    (0, 0), (0, 1), (0, 2), (0, 8), (0, 9), (0, 23), (0, 22), (0, 18), (0, 19), (0, 6), (0, 5), (2, 1),
    (2, 2), (2, 8), (2, 9), (2, 23), (2, 5), (2, 0), (2, 11), (2, 22), (1, 8), (1, 9), (1, 2), (3, 0),
    (4, 0), (5, 5), (5, 2), (5, 23), (13, 0), (14, 0), (15, 0), (15, 18), (15, 11), (15, 11), (15, 10), (15, 7),
    // (At the third place the suspensors of the signs that hover.)
    (15, 3), (15, 6), (10, 10), (10, 0), (10, 1), (10, 2), (7, 29), (7, 25), (7, 27), (7, 5), (7, 6),
    // (The face of the signs at the corners of the great squares, then of those that hover; the globes of these, their projectors.)
    (17, 0), (17, 1), (10, 6), (10, 7),
];

/// The matter of the lamps of the altars, once read.
pub const ALTAR_LAMP: f32 = 54.0;

/// The meshes of a form: near, middle, far. Where a style has none, those of the old form it stands for,
/// then those of the first style.
pub fn meshes(kind: CityForm, style: Style) -> [CityMesh; 3] {
    let (elder, stand) = (elder(kind as usize), stands_in(kind as usize, style));
    // (What the other towns of steel have not, they take from the first of them.)
    let first = if style.borrows() { Style::Steel(Make::Kept) } else { style };
    let forms = [0, 1, 2].map(|lod| [(kind, style), (stand, style), (kind, first), (elder, style), (kind, Style::Cleft), (elder, Style::Cleft)].into_iter().find_map(|(kind, style)| packed(kind as u32, lod, style)).unwrap_or_else(|| panic!("no {kind:?} in the packs: tools/ville/generer.py tout")));
    let mut forms = if stands_alone(kind as usize) && style != Style::Steel(Make::Floored) { footed(forms, natural(kind)[1]) } else { forms };
    // (Nothing is sown on the ports nor on small things.)
    for m in forms.iter_mut().filter(|_| !is_small(kind as usize) && !is_isle(kind as usize) && kind != CityForm::Starport) {
        narrow(m, natural(kind));
    }
    if is_isle(kind as usize) {
        // (Of the altars in the walls of the whole blocks: the gold of the statue, the lamps. In half the light of the sky.)
        for v in forms.iter_mut().flat_map(|m| &mut m.v).filter(|v| v.part[0] == 42.0) {
            match (v.part[1] * 85.0).round() as i32 {
                17 => v.part = [62.0, 24.0],
                18 => v.part = [ALTAR_LAMP, 48.0],
                _ => {}
            }
        }
    }
    if style == Style::Steel(Make::Floored) && is_ware(kind as usize) {
        for v in forms.iter_mut().flat_map(|m| &mut m.v).filter(|v| v.part[0] == 42.0) {
            let code = (v.part[1] * 85.0).round() as usize;
            // (The first paint of a statue is its gold.)
            if let Some((of, tint)) = if is_statue(kind as usize) && code == 17 { Some(&(18, 0)) } else { code.checked_sub(17).and_then(|k| STREET_PAINTS.get(k)) } {
                // (Under the open sky: 48 of 63.)
                v.part = [44.0 + *of as f32, (48 + (tint << 18)) as f32];
            }
        }
    }
    forms
}

/// How many models of speeders there are; the first is `CityForm::Speeder`. Which one a car is: speeder_model in
/// ground_city.wgsl. From afar all are drawn as the first.
pub const MODELS: usize = 8;

/// The meshes, near and middle, of the models but the first (speeder2 and on in tools/ville/sortes.py).
pub fn speeders(style: Style) -> [[CityMesh; 2]; MODELS - 1] {
    let style = if style.borrows() { Style::Steel(Make::Kept) } else { style };
    std::array::from_fn(|k| [0, 1].map(|lod| packed(1000 + k as u32, lod, style).unwrap_or_else(|| panic!("no speeder{} of {style:?} in the packs", k + 2))))
}

/// Whether what goes down under it must be as wide as itself: towers and landmarks. (Blocks have only their
/// cornices over it; a starport has a hollow deck of its own.)
fn stands_alone(kind: usize) -> bool {
    !is_block(kind) && !is_small(kind) && !matches!(kind, 88 | 107..=114)
}

/// How far up over its foot the body of a tower is looked at to know how wide it is, metres: past the roofs round it.
const BODY: f32 = 100.0;

/// How far a set of points reaches in each of the ways round.
type Reach = [f32; 32];
fn way(k: usize) -> [f32; 2] {
    let a = k as f32 * std::f32::consts::TAU / 32.0;
    [a.cos(), a.sin()]
}
fn reach(points: &[[f32; 2]]) -> Reach {
    std::array::from_fn(|k| points.iter().map(|p| p[0] * way(k)[0] + p[1] * way(k)[1]).fold(f32::MIN, f32::max))
}

/// The points of its triangles between two heights, seen from above. (Only of those that rise over the foot.)
fn body(m: &CityMesh, high: f32) -> Vec<[f32; 2]> {
    let mut out = Vec::new();
    for t in m.i.chunks_exact(3).map(|t| [0, 1, 2].map(|k| m.v[t[k] as usize].pos)).filter(|t| t.iter().any(|p| p[1] > FOOT)) {
        for (a, b) in [(t[0], t[1]), (t[1], t[2]), (t[2], t[0])] {
            if a[1] <= high {
                out.push([a[0], a[2]]);
            }
            if (a[1] <= high) != (b[1] <= high) {
                let s = (high - a[1]) / (b[1] - a[1]);
                out.push([a[0] + (b[0] - a[0]) * s, a[2] + (b[2] - a[2]) * s]);
            }
        }
    }
    out
}
/// The points by which it goes down into the dark.
fn under(m: &CityMesh) -> Vec<[f32; 2]> {
    m.v.iter().filter(|v| v.pos[1] < -0.34).map(|v| [v.pos[0], v.pos[2]]).collect()
}
/// (What is no higher is of the foot.)
const FOOT: f32 = 1e-4;

/// The smallest convex outline round some points, counterclockwise, then of few sides: each that goes lets its
/// neighbours meet further out, so that it still holds them all.
fn round(mut p: Vec<[f32; 2]>, most: usize) -> Vec<[f32; 2]> {
    let turn = |a: [f32; 2], b: [f32; 2], c: [f32; 2]| (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    p.sort_by(|a, b| a[0].total_cmp(&b[0]).then(a[1].total_cmp(&b[1])));
    p.dedup();
    let half = |points: &mut dyn Iterator<Item = [f32; 2]>| {
        let mut h: Vec<[f32; 2]> = Vec::new();
        for q in points {
            while h.len() > 1 && turn(h[h.len() - 2], h[h.len() - 1], q) <= 1e-9 {
                h.pop();
            }
            h.push(q);
        }
        h.pop();
        h
    };
    let mut h = half(&mut p.iter().copied());
    h.extend(half(&mut p.iter().rev().copied()));
    while h.len() > 4 {
        let n = h.len();
        let cheapest = (0..n).filter_map(|k| {
            let [a, b, c, d] = [0, 1, 2, 3].map(|j| h[(k + j) % n]);
            let (u, v) = ([b[0] - a[0], b[1] - a[1]], [d[0] - c[0], d[1] - c[1]]);
            let over = u[0] * v[1] - u[1] * v[0];
            if over < 1e-9 {
                return None;
            }
            let s = ((c[0] - b[0]) * v[1] - (c[1] - b[1]) * v[0]) / over;
            let at = [b[0] + u[0] * s, b[1] + u[1] * s];
            Some((turn(b, at, c).abs(), k, at))
        }).min_by(|a, b| a.0.total_cmp(&b.0));
        let Some((more, k, at)) = cheapest else { break };
        if n <= most && more > 1e-4 {
            break;
        }
        h[(k + 1) % n] = at;
        h.remove((k + 2) % n);
    }
    h
}

/// Marks the faces too small for the appliances sown on walls and roofs (a quarter more in `part[0]`, `wide_enough`
/// in ground_city_relief.wgsl): a machine there would be cut off by the edge of a beam.
fn narrow(m: &mut CityMesh, [large, tall]: [f32; 2]) {
    fn root(of: &mut [u32], mut k: u32) -> u32 {
        while of[k as usize] != k {
            of[k as usize] = of[of[k as usize] as usize];
            k = of[k as usize];
        }
        k
    }
    // (A face: the triangles that share corners. A corner has one normal and one matter.)
    let mut of: Vec<u32> = (0..m.v.len() as u32).collect();
    for t in m.i.chunks_exact(3) {
        let a = root(&mut of, t[0]);
        for &k in &t[1..] {
            let b = root(&mut of, k);
            of[b as usize] = a;
        }
    }
    let at = |k: u32| { let p = m.v[k as usize].pos; glam::Vec3::new(p[0] * large, p[1] * tall, p[2] * large) };
    let mut faces = std::collections::HashMap::<u32, (f32, glam::Vec3, glam::Vec3)>::new();
    for t in m.i.chunks_exact(3) {
        let p = [at(t[0]), at(t[1]), at(t[2])];
        let f = faces.entry(root(&mut of, t[0])).or_insert((0.0, p[0], p[0]));
        f.0 += 0.5 * (p[1] - p[0]).cross(p[2] - p[0]).length();
        for q in p {
            (f.1, f.2) = (f.1.min(q), f.2.max(q));
        }
    }
    for k in 0..m.v.len() {
        let Some(f) = faces.get(&root(&mut of, k as u32)) else { continue };
        // Its mean width: 9 m for the cells of the roofs, 5 for those of the walls.
        let least = if m.v[k].normal[1] > 0.9 { 9.0 } else { 5.0 };
        if m.v[k].part[0] < 40.0 && f.0 < least * (f.2 - f.1).length() {
            m.v[k].part[0] += 0.25;
        }
    }
}

/// No tower hangs over the void: where what goes down under one is narrower than its body, a plinth as wide as
/// the body takes its place, all the way down, the same for its three meshes.
fn footed(mut forms: [CityMesh; 3], tall: f32) -> [CityMesh; 3] {
    let high = (BODY / tall).min(1.0);
    let under = forms.each_ref().map(under);
    let mut points: Vec<[f32; 2]> = forms.iter().flat_map(|m| body(m, high)).collect();
    let own = reach(&points);
    if under.iter().map(|u| reach(u)).all(|below| (0..32).all(|k| own[k] < below[k] + 0.012)) {
        return forms;
    }
    // (What was there and is wider on one side stays covered.)
    points.extend(under.iter().flatten());
    for (m, most) in forms.iter_mut().zip([20, 16, 12]) {
        plinth(m, &round(points.clone(), most), tall);
    }
    forms
}

/// Puts a plinth in the place of all that is under the foot.
fn plinth(m: &mut CityMesh, outline: &[[f32; 2]], tall: f32) {
    let open = |y: fn(f32) -> bool| {
        let some: Vec<f32> = m.v.iter().filter(|v| y(v.pos[1]) && v.normal[1].abs() < 0.5).map(|v| v.part[1]).collect();
        if some.is_empty() { 0.3 } else { some.iter().sum::<f32>() / some.len() as f32 }
    };
    let (low, up) = (open(|y| y < -0.34), open(|y| (-0.01..=FOOT).contains(&y)));
    m.i = m.i.chunks_exact(3).filter(|t| t.iter().any(|&k| m.v[k as usize].pos[1] > FOOT)).flatten().copied().collect();
    // (A little wider than the walls it carries, not to lie in their plane; within its box all the same.)
    let p: Vec<[f32; 2]> = outline.iter().map(|q| q.map(|x| (x * 1.004).clamp(-0.4999, 0.4999))).collect();
    let n = p.len();
    let side = |k: usize| {
        let (a, b) = (p[k % n], p[(k + 1) % n]);
        let (x, z) = (b[0] - a[0], b[1] - a[1]);
        let long = (x * x + z * z).sqrt().max(1e-6);
        ([z / long, -x / long], long)
    };
    // Its top, just over the foot: a ledge where it is wider than what stands on it.
    let top = 0.8 / tall;
    let first = m.v.len() as u32;
    m.v.extend(p.iter().map(|q| Vertex { pos: [q[0], top, q[1]], normal: [0.0, 1.0, 0.0], part: [34.0, up], uv: *q }));
    for k in 1..n as u32 - 1 {
        m.i.extend([first, first + k + 1, first + k]);
    }
    let mut along = 0.0;
    for k in 0..n {
        let (own, long) = side(k);
        // (Round where it turns little, sharp at its corners.)
        let bent = |other: [f32; 2]| {
            if own[0] * other[0] + own[1] * other[1] < 0.85 {
                return [own[0], 0.0, own[1]];
            }
            let (x, z) = (own[0] + other[0], own[1] + other[1]);
            let l = (x * x + z * z).sqrt();
            [x / l, 0.0, z / l]
        };
        let (from, to) = (bent(side(k + n - 1).0), bent(side(k + 1).0));
        let first = m.v.len() as u32;
        for (q, normal, u) in [(p[k], from, along), (p[(k + 1) % n], to, along + long)] {
            for (y, sky) in [(-0.35, low), (top, up)] {
                m.v.push(Vertex { pos: [q[0], y, q[1]], normal, part: [39.0, sky], uv: [u, y] });
            }
        }
        m.i.extend([first, first + 1, first + 3, first, first + 3, first + 2]);
        along += long;
    }
    // (The corners nothing uses any more.)
    let mut to = vec![u32::MAX; m.v.len()];
    let mut v = Vec::with_capacity(m.v.len());
    for i in &mut m.i {
        let k = *i as usize;
        if to[k] == u32::MAX {
            to[k] = v.len() as u32;
            v.push(m.v[k]);
        }
        *i = to[k];
    }
    m.v = v;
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
            // (Those of the first style, whose vaults are round.)
            0..=3 | 24..=35 => [24000, 2000, 220],
            50..=55 | 63..=75 | 95..=98 => [16000, 2000, 220],
            20 => [60000, 2000, 220],
            22 => [3000, 260, 44],
            56 => [26000, 3000, 300],
            4..=10 | 21 | 36..=45 | 57..=59 | 76..=83 | 99..=104 => [14000, 2000, 220],
            46..=49 | 60 | 84..=87 | 105 | 106 => [18000, 2400, 260],
            11..=13 | 61 | 62 => [26000, 3000, 300],
            88 => [120000, 24000, 2600],
            89 => [5000, 500, 60],
            90 => [7000, 1000, 110],
            91 => [3500, 420, 60],
            92 => [6000, 800, 120],
            93 => [6000, 700, 60],
            94 => [4000, 600, 100],
            115 | 116 => [3500, 500, 40],
            117 => [1200, 200, 30],
            118 => [2600, 320, 40],
            119 => [5000, 700, 70],
            120 => [9000, 1400, 140],
            122 => [14000, 2200, 420],
            121 | 123 | 124 => [14000, 2200, 220],
            125..=128 => [9000, 1200, 160],
            129 => [3500, 400, 40],
            130 | 131 => [4500, 600, 70],
            132..=134 => [3500, 1400, 140],
            147..=149 => [5000, 3000, 1300],
            // (A hundred houses each, and the thirteen statues of their altars.)
            135..=146 => [125_000, 13_000, 4_000],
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
        Style::ALL.into_iter().flat_map(|style| CITY_FORMS.into_iter().filter(move |&kind| packed(kind as u32, 0, style).is_some()).map(move |kind| (style, kind, meshes(kind, style))).chain(speeders(style).map(|[a, b]| { let [_, _, c] = meshes(CityForm::Speeder, style); (style, CityForm::Speeder, [a, b, c]) })))
    }

    #[test]
    fn sound() {
        for style in Style::ALL {
            // (GitHub frowns at files over 50 MB; and every version of each stays in the history.)
            for (family, pack) in FAMILIES.iter().zip(style.packs()) {
                assert!(pack.starts_with(b"VIL2") && pack.len() < 24 << 20, "{style:?} {family}: {} bytes", pack.len());
            }
        }
        for (style, kind, forms) in every() {
            // (People stand on these, at 1; what they bear is above.)
            let top = if matches!(kind, CityForm::Plaza | CityForm::Steps) || kind as usize >= CityForm::Slab1 as usize { 1.2 } else { 1.001 };
            // (These go to the very edge, or beyond: a floor meets the next one.)
            let edged = is_small(kind as usize) || is_slab(kind as usize) || kind == CityForm::Plaza;
            for (lod, m) in forms.iter().enumerate() {
                let what = format!("{style:?} {kind:?} {lod}");
                assert!(!m.i.is_empty() && m.i.len() % 3 == 0, "{what}: nothing");
                // (And the plinth some are given here.)
                // (Those of the other towns of steel are cut in one piece, plain near and less plain from afar: ACIERS in sortes.py.)
                let most = if style.borrows() { budget(kind)[lod].max([9000, 2600, 900][lod]) } else { budget(kind)[lod] };
                // (The houses of the town on a floor have their ground floors in them: plancher_pied.py.)
                let most = if is_raised(kind as usize, style) { most.max([22_000, 4_000, 1_400][lod]) } else if style == Style::Steel(Make::Floored) { most.max([11_000, 1_500, 100][lod]) } else { most };
                assert!(m.i.len() / 3 <= most + if stands_alone(kind as usize) { 60 } else { 0 }, "{what}: {} triangles", m.i.len() / 3);
                for v in &m.v {
                    assert!((len(v.normal) - 1.0).abs() < 1e-3, "{what}: normal {:?}", v.normal);
                    assert!(v.uv.iter().all(|x| x.is_finite() && x.abs() < 60.0), "{what}: uv {:?}", v.uv);
                    let painted = style == Style::Steel(Make::Floored) && (is_ware(kind as usize) || is_isle(kind as usize)) && v.part[0] >= 44.0;
                    assert!(painted || (30.0..=43.0).contains(&v.part[0]) && (0.0..=1.0).contains(&v.part[1]), "{what}: part {:?}", v.part);
                    // (The packing would have flattened what leaves the box.)
                    assert!(v.pos[0].abs() < 0.49998 || edged, "{what}: out of its box {:?}", v.pos);
                    assert!(v.pos[2].abs() < 0.49998 || edged, "{what}: out of its box {:?}", v.pos);
                    assert!((-0.351..=top).contains(&v.pos[1]), "{what}: too high or low {:?}", v.pos);
                }
                // (But for those no wider than the grid their corners are packed on.)
                // (Cut by sculta and mended, those of the other towns of steel have splinters some centimetres wide, which nobody sees.)
                let finest = if style.borrows() { 0.06 } else { 1e-3 };
                let wrong = triangles(kind, m).iter().filter(|(p, n)| { let f = cross(sub(p[1], p[0]), sub(p[2], p[0])); let long = (0..3).map(|k| len(sub(p[k], p[(k + 1) % 3]))).fold(0.0, f32::max); len(f) > long * (natural(kind)[0] * 6e-5).max(finest) && n.iter().any(|&n| dot(norm(f), n) < -0.02) }).count();
                assert!(wrong * 500 <= m.i.len() / 3, "{what}: {wrong} faces against their normals");
            }
        }
    }

    /// No tower hangs over the void: seen from above, what goes down under it holds all of its body, near and far.
    #[test]
    fn towers_stand_on_their_foot() {
        for (style, kind, forms) in every().filter(|f| stands_alone(f.1 as usize) && !is_raised(f.1 as usize, f.0)) {
            for (lod, m) in forms.iter().enumerate() {
                let own = reach(&body(m, (BODY / natural(kind)[1]).min(1.0)));
                let below = reach(&under(m));
                let over = (0..32).map(|k| own[k] - below[k]).fold(f32::MIN, f32::max);
                assert!(over < 0.02, "{style:?} {kind:?} {lod}: hangs over by {:.1} m", over * natural(kind)[0]);
            }
        }
    }

    /// No two faces in the same plane, facing the same way, over one another: they would flicker.
    #[test]
    fn no_flicker() {
        use std::collections::HashMap;
        let mut wrong = Vec::new();
        for (style, kind, forms) in every() {
            let m = &forms[0];
            let mut planes: HashMap<([i32; 3], i32), Vec<([V3; 3], f32)>> = HashMap::new();
            let (mut area, mut twice) = (0.0, 0.0);
            // (On a starport, by its size: three centimetres, and two of one matter do not show.)
            let vast = kind == CityForm::Starport;
            let fine = if is_isle(kind as usize) { 0.01 } else if vast { 0.03 } else { natural(kind)[0] * 1e-4 };
            // (Nor on a town's one floor, where a pavement folds over itself in a corner.)
            let alike = vast || style == Style::Steel(Make::Floored);
            let matter = |k: usize| if alike { m.v[m.i[k * 3] as usize].part[0].round() } else { 0.0 };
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
                    if list.iter().enumerate().any(|(j, (b, other))| j != i && (!alike || own != other) && inside(b)) {
                        twice += len(cross(sub(a[1], a[0]), sub(a[2], a[0])));
                    }
                }
            }
            // (The small scenes of its streets are measured at the size of the older things whose kinds they took.)
            let most = if style == Style::Steel(Make::Floored) && is_ware(kind as usize) { 0.004 } else { 0.002 };
            if twice >= area * most {
                wrong.push(format!("{style:?} {kind:?}: {:.2} %", 100.0 * twice / area));
            }
        }
        assert!(wrong.is_empty(), "faces over one another: {wrong:#?}");
    }
}
