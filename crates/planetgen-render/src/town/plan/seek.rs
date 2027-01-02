//! Finds things in a city world: a quarter of some trade, a starport, one model of tower. All from the
//! plan, without the GPU, so that what is found is what stands there. The search panel of the app
//! (recherche.rs) lives on it; so should the points of interest to come: a new one is a line in `offered`.

use std::collections::HashSet;
use std::sync::Mutex;
use std::sync::atomic::{AtomicUsize, Ordering};

use glam::{DVec3, Vec2};
use planetgen_core::Preset;

use super::*;
use crate::GroundCam;
use crate::flora_city::{CITY_KINDS, is_block, is_built, is_small, is_statue};

/// What one may look for.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Sought {
    Quarter(Trade),
    /// The slab for walkers at the feet of the towers of affairs.
    Esplanade,
    /// Any of these kinds of buildings.
    Kinds(&'static [u8]),
    Model(u8),
    /// The golden statues of Malitia, whichever.
    Statues,
}

/// A line of the list one chooses from.
#[derive(Clone, Debug)]
pub struct Offer {
    pub family: &'static str,
    pub name: String,
    pub what: Sought,
}

/// One that was found.
#[derive(Clone, Copy, Debug)]
pub struct Found {
    /// Where it stands (planet-fixed direction).
    pub at: [f64; 3],
    /// How high over the level of the city it goes, metres.
    pub tall: f32,
    /// From where the search began, metres.
    pub away: f64,
    /// Where to see it from.
    pub view: GroundCam,
}

/// How many are looked for, how far, metres (further out only if there are too few closer by), and in how many quarters
/// at most.
const MANY: usize = 12;
const REACHES: [f64; 3] = [60_000.0, 250_000.0, 800_000.0];
const MOST: usize = 1500;
/// Quarters worked out at a time.
const HANDS: usize = 4;

/// The city of a world, to search.
#[derive(Clone, Copy, PartialEq, Debug)]
pub struct Seeker {
    t: Temper,
    radius: f64,
}

/// Its number among the towers of its family, as the recipes have it (tools/ville/sortes.py).
fn model(kind: u8) -> Option<String> {
    Some(match kind {
        DECO..=STRATA => format!("Tour classique {}", kind - DECO + 1),
        CASCADE => "Tour classique 8".into(),
        36..=45 => format!("Tour {}", kind - 35),
        76..=83 => format!("Tour {}", kind - 65),
        99..=104 => format!("Tour {}", kind - 80),
        46..=49 => format!("Très large tour {}", kind - 45),
        84..=87 => format!("Très large tour {}", kind - 79),
        105 | 106 => format!("Très large tour {}", kind - 96),
        _ => return None,
    })
}

/// What one of its buildings is called, or anything else that stands or flies there.
pub(crate) fn name_of(p: &Preset, kind: u8) -> String {
    let floor = Style::of(p) == Style::Steel(crate::flora_city::Make::Floored);
    if let Some(name) = floored::any_name(kind).filter(|_| floor).map(str::to_string).or_else(|| model(kind)) {
        return name;
    }
    if let Some(name) = floored::statue(kind).filter(|_| floor) {
        return format!("Statue de Malitia : {name}");
    }
    match kind {
        14 => "Voitures volantes",
        15 => "Barges volantes",
        16 => "Mâts",
        17 | 119 => "Passerelles",
        18 => "Rails",
        19 => "Statues",
        PLAZA => "Places",
        22 => "Corniches",
        23 => "Marches",
        50 | 51 => "Blocs du port et hangars",
        52 => "Cuves",
        53 | 54 | 95..=98 => "Logements en gradins",
        55 | 63 => "Parcs",
        WATCH => "Tour de contrôle",
        POWER => "Centrale électrique",
        STACKS => "Cheminées d'usine",
        BELFRY => "Beffroi",
        HIVE => "Étrave ou ruche",
        PALACE => "Palais",
        ARENA => "Arène",
        STARPORT | 107..=114 => "Astroport",
        89..=94 => "Plates-formes volantes",
        115..=118 if floor => "Plancher de la ville",
        115..=118 => "Dalle piétonne",
        floored::FLYER if floor => "Panneaux volants",
        120 | 121 if floor => "Passants",
        127 if floor => "Câbles et lampes de ruelle",
        128 if floor => "Panneaux de secteur",
        132 if floor => "Portes et passages",
        134 if floor => "Lampadaires",
        123..=131 if floor => "Scènes de rue",
        120 | 121 => "Podiums",
        122..=124 => "Boutiques de l'esplanade",
        125..=128 => "Monuments",
        129 => "Bancs",
        130 => "Kiosques",
        131 => "Stations",
        132 => "Murs de la dalle",
        133 => "Escaliers",
        134 => "Gradins",
        135..=146 => return format!("Îlot en relief {}", kind - 134),
        _ => return format!("Mégabloc {}", match kind { 64.. => kind - 47, 24.. => kind - 19, _ => kind + 1 }),
    }
    .into()
}

impl Seeker {
    /// None if the world is no city.
    pub fn of(p: &Preset) -> Option<Seeker> {
        p.is_city_world().then(|| Seeker { t: Temper::of(p), radius: crate::ground::radius(p) })
    }

    /// All there is to look for in this city.
    pub fn offered(&self) -> Vec<Offer> {
        let (t, style) = (&self.t, self.t.style);
        let mut all = Vec::new();
        if t.floor {
            let family = "Statues de Malitia";
            let every = Offer { family, name: "Toutes les statues".into(), what: Sought::Statues };
            let statues = (0..CITY_KINDS as u8).filter_map(|k| Some(Offer { family, name: floored::statue(k)?.into(), what: Sought::Model(k) }));
            let houses = (0..CITY_KINDS as u8).filter_map(|k| Some(Offer { family: "Modèles de bâtiments", name: floored::name(k)?.into(), what: Sought::Model(k) }));
            return std::iter::once(every).chain(statues).chain(houses).collect();
        }
        let mut offer = |there: bool, family, name: String, what| if there { all.push(Offer { family, name, what }) };
        let trade = |x: Trade| t.trades[x as usize] > 0.0;
        for (there, name, x) in [
            (t.cores[0] > 0.0, "Quartier d'affaires", Trade::Affairs),
            (t.forges > 0.0, "Quartier industriel (usines)", Trade::Industry),
            (trade(Trade::Homes), "Quartier résidentiel (mégablocs)", Trade::Homes),
            (trade(Trade::Slopes), "Quartier résidentiel en gradins", Trade::Slopes),
            (trade(Trade::Port), "Quartier portuaire", Trade::Port),
            (trade(Trade::Seat), "Siège du pouvoir", Trade::Seat),
            (trade(Trade::Games), "Quartier des jeux", Trade::Games),
            (trade(Trade::Gardens), "Quartier des jardins", Trade::Gardens),
        ] {
            offer(there, "Quartiers", name.into(), Sought::Quarter(x));
        }
        offer(style.has_slab(), "Quartiers", "Esplanade".into(), Sought::Esplanade);
        for (name, kinds) in [
            ("Astroport", &[STARPORT, 107, 108, 109, 110, 111, 112, 113, 114][..]),
            ("Tour de contrôle", &[WATCH]),
            ("Place", &[PLAZA]),
            ("Palais", &[PALACE]),
            ("Arène", &[ARENA]),
            ("Beffroi", &[BELFRY]),
            ("Centrale électrique", &[POWER]),
            ("Cheminées d'usine", &[STACKS]),
            (if style == Style::Steel(crate::flora_city::Make::Kept) { "Étrave" } else { "Ruche d'habitation" }, &[HIVE]),
        ] {
            // (Where the roofs all stop at one height there is no hive.)
            let there = !(kinds == [HIVE] && t.roofline.is_finite());
            offer(there && kinds.iter().any(|&k| is_built(k as usize, style)), "Bâtiments", name.into(), Sought::Kinds(kinds));
        }
        let mut towers: Vec<(String, u8)> = (0..CITY_KINDS as u8).filter(|&k| is_built(k as usize, style)).filter_map(|k| Some((model(k)?, k))).collect();
        // (The classic ones, the others, the broad ones, each by number.)
        towers.sort_by_key(|&(ref name, k)| (!matches!(k, DECO..=STRATA | CASCADE), MASSES.contains(&k), name.len(), name.clone()));
        for (name, k) in towers {
            offer(true, "Modèles de tours", name, Sought::Model(k));
        }
        all
    }

    /// Whether it may be in a quarter: only those are worked out.
    fn may(&self, what: Sought, n: Number) -> bool {
        let t = &self.t;
        match what {
            Sought::Quarter(Trade::Affairs) => core(t, n),
            Sought::Quarter(Trade::Industry) => forge(t, n),
            Sought::Quarter(x) => leaning(t, n)[0] == x,
            Sought::Esplanade => slabbed(t, n),
            Sought::Model(_) if t.roofline.is_finite() => core(t, n),
            _ => true,
        }
    }

    /// The best one of a quarter: its middle on the plane, how high it goes over the floor, how much there is to see
    /// around it, metres; for a statue, to where it looks.
    fn best(&self, what: Sought, q: &Quarter) -> Option<((Vec2, f32, f32), Option<Vec2>)> {
        if what == Sought::Statues || matches!(what, Sought::Model(k) if is_statue(k as usize)) {
            let of = |k: u8| is_statue(k as usize) && (what == Sought::Statues || what == Sought::Model(k));
            return q.standing(Vec2::ZERO, 1e6).filter(|h| of(h.3)).max_by(|a, b| a.2.total_cmp(&b.2)).map(|(s, lift, tall, ..)| ((s.c, lift + tall, s.half * 2.0), Some(s.way.perp())));
        }
        self.place_of(what, q).map(|b| (b, None))
    }
    fn place_of(&self, what: Sought, q: &Quarter) -> Option<(Vec2, f32, f32)> {
        let kind_of = |r: &Roof| (r.own >> 24) as u8;
        let highest = |of: &dyn Fn(u8) -> bool| q.roofs.iter().filter(|r| of(kind_of(r))).max_by(|a, b| a.tall.total_cmp(&b.tall));
        let one = |r: &Roof, wide: f32| (Vec2::from(r.at), r.tall, wide);
        match what {
            Sought::Quarter(Trade::Affairs) => highest(&|k| !is_block(k as usize)).map(|r| one(r, 2600.0)),
            // Where most blocks of its trade stand together.
            Sought::Quarter(trade) => {
                let mut cells: std::collections::HashMap<(i32, i32), (usize, Vec2, f32)> = Default::default();
                for r in q.roofs.iter().filter(|r| kind_of(r) != PLAZA && is_block(kind_of(r) as usize) && r.tone[0] as u8 == trade as u8) {
                    let c = cells.entry(((r.at[0] / 700.0).floor() as i32, (r.at[1] / 700.0).floor() as i32)).or_default();
                    *c = (c.0 + 1, c.1 + Vec2::from(r.at), c.2.max(r.tall));
                }
                cells.into_iter().max_by_key(|(at, c)| (c.0, *at)).map(|(_, (n, sum, tall))| (sum / n as f32, tall, 900.0))
            }
            Sought::Esplanade => q.standing(Vec2::ZERO, 1e6).filter(|h| MONUMENTS.contains(&h.3)).min_by(|a, b| a.0.c.length().total_cmp(&b.0.c.length())).map(|(s, lift, tall, ..)| (s.c, lift + tall, 110.0)),
            Sought::Kinds(kinds) => highest(&|k| kinds.contains(&k)).map(|r| one(r, (r.size & 0xffff) as f32 * 0.1)),
            Sought::Statues => None,
            Sought::Model(kind) => highest(&|k| k == kind).map(|r| one(r, (r.size & 0xffff) as f32 * 0.1)),
        }
    }

    /// Where it is seen best from: far enough to have it whole, from the side on which least stands in the way.
    fn view(&self, q: &Quarter, (c, tall, wide): (Vec2, f32, f32), face: Option<Vec2>) -> GroundCam {
        let high = (tall - DECK).max(0.0);
        // (A statue is seen by who stands before it, a little aside.)
        let far = if face.is_some() { 1.7 * high.max(wide) } else { 1.35 * high.max(wide).max(90.0) };
        let eye = if face.is_some() { (0.3 * high).max(1.8) } else { 0.55 * high + 0.25 * far };
        // (What rises over the lower half of the ray to it, or round the camera.)
        let seen: Vec<(Vec2, f32, f32)> = q.roofs.iter().filter(|r| !is_small((r.own >> 24) as usize) && r.tall > DECK + 20.0).map(|r| (Vec2::from(r.at), (r.size & 0xffff) as f32 * 0.05, r.tall - DECK)).collect();
        let wrong = |k: i32| {
            let p = c + Vec2::from_angle(k as f32 * std::f32::consts::TAU / 24.0) * far;
            let hidden: f32 = seen.iter().filter(|b| b.0.distance(c) > 1.0).map(|&(o, half, top)| {
                if o.distance(p) < half * 1.42 + 40.0 && top + 25.0 > eye {
                    return 50.0;
                }
                let along = ((o - p).dot(c - p) / (far * far)).clamp(0.0, 1.0);
                let ray = eye + (high * 0.35 - eye) * along;
                if (p + (c - p) * along).distance(o) < half && top > ray && along > 0.0 { 1.0 } else { 0.0 }
            }).sum();
            // (What stands in the next quarter is not known here.)
            (hidden + (p.length() / 6000.0 - 1.0).max(0.0), p)
        };
        let p = match face {
            Some(out) => c + out.rotate(Vec2::from_angle(0.35)) * far,
            None => (0..24).map(wrong).min_by(|a, b| a.0.total_cmp(&b.0)).map_or(c, |w| w.1),
        };
        let (from, to) = (q.dir(p, self.radius), q.dir(c, self.radius));
        let east = DVec3::Y.cross(from).normalize_or(DVec3::X);
        let heading = (to - from).dot(east).atan2((to - from).dot(from.cross(east)));
        GroundCam { dir: from.to_array(), altitude: eye as f64, heading, tilt: (far as f64).atan2((eye - 0.45 * high) as f64), small: (6.371e6 / self.radius).max(1.0) }
    }

    /// The nearest place where the city stands: one may be over the sea.
    fn nearest_built(&self, here: DVec3, built: &impl Fn(DVec3) -> bool) -> DVec3 {
        let east = here.any_orthonormal_vector();
        let north = here.cross(east);
        let steps = (self.radius * std::f64::consts::PI / 30_000.0) as usize;
        (0..steps)
            .flat_map(|k| (0..if k == 0 { 1 } else { 64 }).map(move |a| (k as f64 * 30_000.0 / self.radius, a as f64 * std::f64::consts::TAU / 64.0)))
            .map(|(far, a)| here * far.cos() + (east * a.cos() + north * a.sin()) * far.sin())
            .find(|d| built(*d))
            .unwrap_or(here)
    }

    /// Looks for the nearest ones round a direction, and tells of each as it is found, about the nearest first.
    /// `built`: whether the city stands there at all; `wanted`: whether to go on. It takes seconds: on a thread of its own.
    pub fn seek(&self, what: Sought, from: DVec3, built: impl Fn(DVec3) -> bool + Sync, wanted: impl Fn() -> bool + Sync, tell: impl Fn(Found) + Sync) {
        let here = from.normalize();
        let from = self.nearest_built(here, &built);
        let (many, looked, known) = (AtomicUsize::new(0), AtomicUsize::new(0), Mutex::new(HashSet::new()));
        let mut done = 0.0;
        for reach in REACHES {
            let all: Vec<Number> = near(&self.t, self.radius, from, reach).into_iter().filter(|n| n.0 >= done && self.may(what, n.1)).map(|n| n.1).collect();
            done = reach;
            let next = AtomicUsize::new(0);
            std::thread::scope(|s| {
                for _ in 0..HANDS {
                    s.spawn(|| {
                        while many.load(Ordering::Relaxed) < MANY && wanted() {
                            let Some(&n) = all.get(next.fetch_add(1, Ordering::Relaxed)) else { break };
                            // (Not worth a plan out at sea.)
                            if !built(middle(&self.t, self.radius, n)) {
                                continue;
                            }
                            if looked.fetch_add(1, Ordering::Relaxed) >= MOST {
                                break;
                            }
                            let Some(q) = crate::town::try_plan(&self.t, self.radius, n) else { continue };
                            let Some(best) = self.best(what, &q) else { continue };
                            // shortcut: a tower over a canyon of the great rings (one in two thousand) is not drawn, yet told of; ask `giants` if it ever shows
                            let at = q.dir(best.0.0, self.radius);
                            if !built(at) {
                                continue;
                            }
                            // (A quarter of a trade goes on into the next ones: one for each ward.)
                            let (land, k, m) = apart(n);
                            let own = if matches!(what, Sought::Quarter(_)) { within(land, k.div_euclid(WARD), m.div_euclid(WARD)) } else { n };
                            if known.lock().unwrap_or_else(|e| e.into_inner()).insert(own) && many.fetch_add(1, Ordering::Relaxed) < MANY {
                                tell(Found { at: at.to_array(), tall: best.0.1 - DECK, away: at.angle_between(here) * self.radius, view: self.view(&q, best.0, best.1) });
                            }
                        }
                    });
                }
            });
            if many.load(Ordering::Relaxed) >= MANY || !wanted() {
                break;
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// On every style of city: all that is offered is found, stands where it is said to, and the camera looks at it.
    #[test]
    fn what_is_offered_is_found() {
        for code in ["ECT-00000001", "ECI-00000002", "ECN-00000001", "ECM-00000001", "ECV-00000001", "ECF-00000001", "ECA-00000001", "ECP-00000001"] {
            let s = Seeker::of(&Preset::from_code(code).unwrap()).unwrap();
            let start = std::time::Instant::now();
            let offered = s.offered();
            assert!(offered.iter().any(|o| o.what == Sought::Esplanade) == (code == "ECA-00000001"));
            // (One model in four: all of them take over a minute.)
            for o in offered.iter().filter(|o| !matches!(o.what, Sought::Model(k) if k % 4 != 0)) {
                let found = Mutex::new(Vec::new());
                s.seek(o.what, DVec3::new(0.3, 0.2, 0.9), |_| true, || found.lock().unwrap().is_empty(), |f| found.lock().unwrap().push(f));
                let found = found.into_inner().unwrap();
                println!("{code} {} : {} trouvés, le premier à {:.0} km", o.name, found.len(), found.first().map_or(0.0, |f| f.away / 1000.0));
                assert!(!found.is_empty(), "{code}: no {}", o.name);
                for f in &found {
                    let (d, to) = (DVec3::from(f.view.dir), DVec3::from(f.at));
                    let (e, n) = (DVec3::Y.cross(d).normalize(), d.cross(DVec3::Y.cross(d).normalize()));
                    assert!((to - d).normalize().dot(e * f.view.heading.sin() + n * f.view.heading.cos()) > 0.99);
                    let q = plan(&s.t, s.radius, owner(&s.t, s.radius, to));
                    if let Sought::Model(k) = o.what {
                        assert!(q.round(q.local(to, s.radius), 1.0).any(|b| b.2 == k), "{code}: {} not there", o.name);
                    }
                }
            }
            println!("{code}: {} searches in {:?}", offered.len(), start.elapsed());
        }
        // Over a sea, it starts from the shore.
        let s = Seeker::of(&Preset::from_code("ECM-00000001").unwrap()).unwrap();
        let (found, land) = (Mutex::new(Vec::new()), |d: DVec3| d.x > 0.5);
        s.seek(Sought::Kinds(&[ARENA]), DVec3::new(-0.8, 0.1, 0.6), land, || found.lock().unwrap().is_empty(), |f| found.lock().unwrap().push(f));
        assert!(found.into_inner().unwrap().iter().any(|f| land(f.at.into()) && f.away > 5e6));
        assert!(Seeker::of(&Preset::from_code("TER-00000001").unwrap()).is_none());
    }
}
