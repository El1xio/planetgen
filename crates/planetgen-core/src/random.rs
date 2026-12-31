//! Planet codes: one short code recreates exactly the same planet.
//!
//! A code is `ARCHETYPE-SEED`, for example `LAV-00BEEF12`. The archetype picks a base preset;
//! the 32-bit seed drives every variation (shape, sea level, colours, clouds, rings...) through a
//! deterministic integer RNG, so a code gives the same preset on every machine and every run.

use crate::preset::{Preset, Rgb};

/// The hand-made base archetypes: (code prefix, name, family, preset JSON).
const BUILTIN: [(&str, &str, &str, &str); 31] = [
    ("TER", "Terrestre", "Mondes classiques", include_str!("../../../presets/terrestre.json")),
    ("ATO", "Atoll", "Mondes classiques", include_str!("../../../presets/atoll.json")),
    ("EXO", "Exotique", "Mondes classiques", include_str!("../../../presets/exotique.json")),
    ("DES", "Désert", "Mondes classiques", include_str!("../../../presets/desert.json")),
    ("GLA", "Glace", "Mondes classiques", include_str!("../../../presets/glace.json")),
    ("LAV", "Lave", "Mondes extrêmes", include_str!("../../../presets/lave.json")),
    ("LUN", "Lune", "Lunes et petits corps", include_str!("../../../presets/lune.json")),
    ("MAR", "Marécage", "Mondes classiques", include_str!("../../../presets/marecage.json")),
    ("GAZ", "Géante gazeuse", "Géantes et naines brunes", include_str!("../../../presets/geante-gazeuse.json")),
    ("CHA", "Géante chaude", "Géantes et naines brunes", include_str!("../../../presets/geante-chaude.json")),
    ("OCE", "Océan", "Mondes classiques", include_str!("../../../presets/ocean.json")),
    ("JUN", "Jungle", "Mondes classiques", include_str!("../../../presets/jungle.json")),
    ("TOX", "Toxique", "Mondes extrêmes", include_str!("../../../presets/toxique.json")),
    ("ROU", "Rouille", "Mondes classiques", include_str!("../../../presets/rouille.json")),
    ("NEP", "Géante de glace", "Géantes et naines brunes", include_str!("../../../presets/geante-glace.json")),
    ("AST", "Astéroïde", "Lunes et petits corps", include_str!("../../../presets/asteroide.json")),
    ("EUR", "Lune glacée", "Lunes et petits corps", include_str!("../../../presets/lune-glacee.json")),
    ("SOU", "Lune soufrée", "Lunes et petits corps", include_str!("../../../presets/soufree.json")),
    ("BRU", "Brumeuse", "Mondes extrêmes", include_str!("../../../presets/brumeuse.json")),
    ("FOU", "Fournaise", "Mondes extrêmes", include_str!("../../../presets/fournaise.json")),
    ("PLU", "Naine glacée", "Lunes et petits corps", include_str!("../../../presets/naine-glacee.json")),
    ("JOV", "Jovienne", "Géantes et naines brunes", include_str!("../../../presets/jovienne.json")),
    ("TID", "Verrouillée", "Mondes extrêmes", include_str!("../../../presets/verrouillee.json")),
    ("CAL", "Calcinée", "Mondes extrêmes", include_str!("../../../presets/calcinee.json")),
    ("VEN", "Vénusienne", "Mondes extrêmes", include_str!("../../../presets/venusienne.json")),
    ("CAR", "Carbone", "Mondes extrêmes", include_str!("../../../presets/carbone.json")),
    ("CHT", "Chthonienne", "Mondes extrêmes", include_str!("../../../presets/chthonienne.json")),
    ("HYC", "Hycéenne", "Mondes classiques", include_str!("../../../presets/hyceenne.json")),
    ("STG", "Étoile G (jaune)", "Étoiles", include_str!("../../../presets/etoile-g.json")),
    ("ECU", "Écuménopolis continentale", "Mondes artificiels", include_str!("../../../presets/ecumenopolis-continentale.json")),
    ("ECT", "Écuménopolis totale", "Mondes artificiels", include_str!("../../../presets/ecumenopolis-totale.json")),
];

/// The catalogue: many more kinds of worlds, each a base archetype plus the few settings that
/// make it what it is (see catalogue.json).
const CATALOGUE: &str = include_str!("catalogue.json");

/// How many of them a bare seed draws from. Set for good: with one more, every bare seed would give
/// another planet. Types made since come at the end of the catalogue, and only by their prefix.
const DRAWN: usize = 184;

/// Every archetype, base ones first then the catalogue, in code order.
pub static ARCHETYPES: std::sync::LazyLock<Vec<Archetype>> = std::sync::LazyLock::new(|| {
    let mut out: Vec<Archetype> = BUILTIN
        .iter()
        .map(|&(prefix, name, family, json)| Archetype {
            prefix,
            name,
            family,
            kind: prefix,
            curated: false,
            of: None,
            json: json.to_string(),
        })
        .collect();
    let entries: Vec<serde_json::Value> = serde_json::from_str(CATALOGUE).expect("catalogue.json is valid JSON");
    for e in entries {
        let text = |k: &str| -> &'static str {
            let v = e.get(k).and_then(|v| v.as_str()).unwrap_or_else(|| panic!("catalogue entry without {k}: {e}"));
            Box::leak(v.to_string().into_boxed_str())
        };
        let (prefix, name, family, base) = (text("prefix"), text("name"), text("family"), text("base"));
        let parent = out
            .iter()
            .find(|a| a.prefix == base)
            .unwrap_or_else(|| panic!("catalogue: unknown base {base} for {prefix}"));
        let mut value: serde_json::Value = serde_json::from_str(&parent.json).expect("base preset is valid JSON");
        if let Some(patch) = e.get("patch") {
            merge(&mut value, patch);
        }
        if let Some(obj) = value.as_object_mut() {
            obj.insert("name".into(), serde_json::Value::String(name.to_string()));
        }
        let kind = parent.kind;
        let of = e.get("of").map(|_| text("of"));
        out.push(Archetype { prefix, name, family, kind, curated: true, of, json: value.to_string() });
    }
    out
});

/// Deep merge of JSON objects: `patch` wins, objects are merged key by key.
fn merge(base: &mut serde_json::Value, patch: &serde_json::Value) {
    match (base, patch) {
        (serde_json::Value::Object(b), serde_json::Value::Object(p)) => {
            for (k, v) in p {
                merge(b.entry(k.clone()).or_insert(serde_json::Value::Null), v);
            }
        }
        (b, p) => *b = p.clone(),
    }
}

#[derive(Clone, Debug)]
pub struct Archetype {
    pub prefix: &'static str,
    pub name: &'static str,
    /// Group shown in menus ("Mondes humides — continentaux", "Étoiles"...).
    pub family: &'static str,
    /// Base archetype whose behaviour it shares when generated (sizes, small-body rules...).
    pub kind: &'static str,
    /// Catalogue entries: their colours are their identity, random palettes leave them alone.
    pub curated: bool,
    /// The type under which the menu lists it, in a menu of its own at its side.
    pub of: Option<&'static str>,
    json: String,
}

impl Archetype {
    pub fn base(&self) -> Preset {
        Preset::from_json(&self.json).expect("built-in preset is valid")
    }

    pub fn by_prefix(prefix: &str) -> Option<&'static Archetype> {
        ARCHETYPES.iter().find(|a| a.prefix.eq_ignore_ascii_case(prefix))
    }
}

/// Formats a planet code.
pub fn planet_code(archetype: &Archetype, seed: u32) -> String {
    format!("{}-{:08X}", archetype.prefix, seed)
}

/// Parses `ARC-XXXXXXXX` (case-insensitive). A bare hex seed picks the archetype from the seed.
/// The settings part of an exact code (`.PAYLOAD`) is ignored here: see [`Preset::from_code`].
pub fn parse_code(code: &str) -> anyhow::Result<(&'static Archetype, u32)> {
    let code = code.trim();
    let code = code.split_once('.').map_or(code, |(c, _)| c);
    let (arch, hex) = match code.split_once('-') {
        Some((p, h)) => (
            Some(Archetype::by_prefix(p).ok_or_else(|| anyhow::anyhow!("archétype inconnu : {p}"))?),
            h,
        ),
        None => (None, code),
    };
    let seed = u32::from_str_radix(hex, 16).map_err(|_| anyhow::anyhow!("graine invalide : {hex}"))?;
    let arch = arch.unwrap_or_else(|| &ARCHETYPES[(Rng::new(seed, 0x0a5c).next_u32() as usize) % DRAWN]);
    Ok((arch, seed))
}

impl Preset {
    /// The planet for a code such as `TER-1A2B3C4D`, or an exact code `TER-1A2B3C4D.PAYLOAD`
    /// that also carries edited settings. Same code, same planet.
    pub fn from_code(code: &str) -> anyhow::Result<Preset> {
        let (arch, seed) = parse_code(code)?;
        let mut p = Preset::generate(arch, seed);
        if let Some((_, payload)) = code.trim().split_once('.') {
            p.apply_payload(payload)?;
        }
        Ok(p)
    }

    /// A variation of an archetype, fully determined by the seed.
    pub fn generate(arch: &Archetype, seed: u32) -> Preset {
        let mut p = arch.base();
        let mut r = Rng::new(seed, 0x9a7e);
        p.seed = seed;
        p.code = planet_code(arch, seed);
        p.name = format!("{} {}", arch.name, &p.code[p.code.find('-').map_or(0, |i| i + 1)..]);

        // Stars vary within their class and skip everything made for planets.
        if p.stellar.enabled {
            let st = &mut p.stellar;
            st.temperature *= r.range(0.9, 1.1);
            st.granulation *= r.range(0.7, 1.4);
            st.spots = (st.spots + r.range(-0.2, 0.3)).clamp(0.0, 1.0);
            st.corona *= r.range(0.7, 1.3);
            p.size *= r.range(0.85, 1.15);
            crate::physics::draw_physical(&mut p, arch.kind, arch.prefix, &mut Rng::new(seed, 0x9475));
            return p;
        }

        if p.gas.enabled {
            p.gas.bands = r.range(p.gas.bands * 0.6, p.gas.bands * 1.6);
            p.gas.turbulence = r.range(p.gas.turbulence * 0.5, p.gas.turbulence * 1.6);
            let shift = r.range(-0.06, 0.06);
            for c in p.gas.colors.iter_mut() {
                *c = jitter_color(*c, &mut r, shift, 0.15, 0.1);
            }
            let ring_chance = if arch.kind == "CHA" { 0.15 } else { 0.55 };
            if r.chance(ring_chance) {
                p.rings.enabled = true;
                p.rings.inner = r.range(1.25, 1.6);
                p.rings.outer = p.rings.inner + r.range(0.4, 1.1);
                p.rings.tilt = r.range(-35.0, 35.0);
                p.rings.opacity = r.range(0.5, 0.95);
                let ring_hue = r.range(-0.05, 0.05);
                p.rings.color = jitter_color(p.rings.color, &mut r, ring_hue, 0.2, 0.15);
            } else {
                p.rings.enabled = false;
            }
        } else {
            let t = &mut p.terrain;
            t.frequency *= r.range(0.75, 1.35);
            t.warp = (t.warp + r.range(-0.25, 0.3)).clamp(0.1, 1.2);
            t.ridged = (t.ridged + r.range(-0.25, 0.25)).clamp(0.0, 1.0);
            t.continents = (t.continents + r.range(-0.2, 0.2)).clamp(0.2, 1.0);
            // Only worlds with a sea get a different sea level.
            if p.liquid.level > -0.4 {
                p.liquid.level += r.range(-0.08, 0.08);
            }
            let hue = if arch.kind == "EXO" { r.range(0.0, 1.0) } else { r.range(-0.035, 0.035) };
            let pal = &mut p.palette;
            for c in [&mut pal.beach, &mut pal.lowland_dry, &mut pal.lowland_wet, &mut pal.highland, &mut pal.rock] {
                *c = jitter_color(*c, &mut r, hue, 0.12, 0.1);
            }
            let water_hue = r.range(-0.04, 0.04);
            p.liquid.shallow = jitter_color(p.liquid.shallow, &mut r, water_hue, 0.1, 0.08);
            p.liquid.deep = jitter_color(p.liquid.deep, &mut r, water_hue, 0.1, 0.08);
            p.climate.pole_temperature += r.range(-0.25, 0.25);
            if p.clouds.opacity > 0.0 {
                // Share of the surface under cloud. Fully overcast worlds stay overcast.
                // Proportional and leaning low: from 60 % to 115 % of the type's value, so a
                // dry type stays dry and a cloudy one rarely closes over.
                let j = r.range(-0.15, 0.15);
                if p.clouds.coverage < 0.99 {
                    p.clouds.coverage = (p.clouds.coverage * (0.875 + j * 1.83)).clamp(0.02, 0.85);
                }
                p.clouds.frequency *= r.range(0.8, 1.3);
            }
        }
        if p.atmosphere.enabled {
            p.atmosphere.density *= r.range(0.7, 1.4);
            p.atmosphere.haze *= r.range(0.7, 1.4);
        }
        // Further variety, from its own stream so the draws above stay where they were.
        diversify(&mut p, arch, &mut Rng::new(seed, 0xd1e5));
        if arch.prefix == "PRV" {
            // Ragged coasts from the noise alone (plates cut them straight here and there), a mild
            // clear sky, days and nights: what its shores need.
            p.terrain.tectonics = 0.0;
            p.climate.tidal = false;
            p.atmosphere.haze = p.atmosphere.haze.min(0.5);
            p.atmosphere.density = p.atmosphere.density.clamp(0.6, 1.1);
            p.liquid.level = p.liquid.level.clamp(-0.06, 0.06);
        }
        ocean_rule(&mut p, arch.curated, &mut Rng::new(seed, 0x0cea));
        if !p.gas.enabled {
            derive_biomes(&mut p, &mut Rng::new(seed, 0xb10e));
            // Small bodies have no climate belts to speak of.
            if matches!(arch.kind, "AST" | "LUN" | "EUR" | "SOU" | "PLU") {
                p.palette.biomes = 0.0;
            }
            if p.palette.biolum > 0.0 {
                let mut r = Rng::new(seed, 0xb1a5);
                p.palette.biolum *= r.range(0.7, 1.4);
                glow_palette(&mut p, &mut r);
            }
        }
        // City worlds: their plan, their palette and their lights, from a stream of their own.
        if matches!(arch.kind, "ECU" | "ECT") {
            urbanize(&mut p, arch, &mut Rng::new(seed, 0xc17e));
        }
        // Real size and density; the framing size follows the real radius.
        crate::physics::draw_physical(&mut p, arch.kind, arch.prefix, &mut Rng::new(seed, 0x9475));
        p.size = crate::preset::apparent_size(p.physical.radius_km);
        // Spin from a sequence of its own, so every other setting stays as it was.
        draw_rotation(&mut p, arch.kind, &mut Rng::new(seed, 0x5017));
        p
    }

    /// Draws new colours for one part of the planet, keeping everything else.
    /// The same `seed` gives the same colours.
    pub fn reroll_colors(&mut self, part: ColorPart, seed: u32) {
        let mut r = Rng::new(seed, 0xc010);
        match part {
            ColorPart::Surface => {
                if crate::physics::kind_of(self).0 == "EUR" || crate::physics::kind_of(self).0 == "PLU" {
                    icy_palette(self, &mut r);
                } else {
                    surface_palette(self, &mut r);
                    derive_biomes(self, &mut r);
                    if self.palette.biolum > 0.0 {
                        glow_palette(self, &mut r);
                    }
                }
            }
            ColorPart::Liquid => liquid_palette(self, &mut r),
            ColorPart::Atmosphere => atmosphere_palette(self, &mut r),
            ColorPart::Gas => gas_palette(self, &mut r),
            ColorPart::Rings => ring_palette(self, &mut r),
            ColorPart::Star => star_palette(self, &mut r),
            ColorPart::All => {
                if self.gas.enabled {
                    gas_palette(self, &mut r);
                } else {
                    surface_palette(self, &mut r);
                    derive_biomes(self, &mut r);
                    liquid_palette(self, &mut r);
                }
                atmosphere_palette(self, &mut r);
                ring_palette(self, &mut r);
            }
        }
    }
}

/// Parts of a planet whose colours can be drawn again.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ColorPart {
    Surface,
    Liquid,
    Atmosphere,
    Gas,
    Rings,
    Star,
    All,
}

fn diversify(p: &mut Preset, arch: &Archetype, r: &mut Rng) {
    // The star: most are sun-like, some red dwarfs, orange dwarfs or hot blue-white stars.
    let roll = r.unit();
    if roll < 0.15 {
        p.star.color = hsv(0.055, r.range(0.4, 0.55), 1.0);
    } else if roll < 0.27 {
        p.star.color = hsv(0.08, r.range(0.22, 0.32), 1.0);
    } else if roll < 0.37 {
        p.star.color = hsv(0.6, r.range(0.12, 0.22), 1.0);
    }
    p.star.direction[1] = r.range(-0.1, 0.65);

    // Apparent size, by kind of body.
    p.size = match arch.kind {
        "GAZ" | "JOV" => r.range(1.5, 2.2),
        "CHA" => r.range(1.4, 2.0),
        "NEP" => r.range(1.2, 1.6),
        "AST" => r.range(0.28, 0.45),
        "LUN" | "EUR" | "SOU" | "PLU" => r.range(0.45, 0.7),
        "CHT" => r.range(0.45, 0.7),
        "HYC" => r.range(1.2, 1.6),
        _ => r.range(0.8, 1.25),
    };

    if p.gas.enabled {
        // Giants are cloud all the way down: no separate cloud layer.
        p.clouds.coverage = 0.0;
        p.clouds.opacity = 0.0;
        let g = &mut p.gas;
        // Structure: from a few broad calm belts to dozens of thin, chaotic ones.
        // Log-uniform from 10 to 42: about 20 on average, as on the real giants.
        g.bands = (r.range(10f32.ln(), 42f32.ln())).exp();
        // Some giants have regular stripes, others broad zones next to thin belts.
        g.band_variance = r.range(0.1, 0.9);
        if g.glow > 0.0 {
            // Hot giants run from dull red to orange-hot interiors.
            g.glow_temperature = (g.glow_temperature * r.range(0.8, 1.35)).clamp(700.0, 2600.0);
        }
        g.turbulence = r.range(0.25, 1.5);
        // Fast spin flattens them, but only slightly: a strong flattening reads as a
        // misshapen planet rather than a fast spinner.
        g.oblateness = if r.chance(0.5) { 0.0 } else { r.range(0.005, 0.035) };
        // Layers above the bands: a deck of high cirrus and a top haze, each giant its own.
        g.layers = if r.chance(0.85) { r.range(0.15, 0.9) } else { 0.0 };
        g.haze_layer = r.range(0.05, 0.85);
        // Volumetric cloud shell: deep or shallow, airy or thick.
        g.thickness = r.range(0.008, 0.022);
        g.density = (r.range(0.55f32.ln(), 1.8f32.ln())).exp();
        g.storms = r.range(0.05, 1.0);
        // Styles: vivid jovian, muted saturnian, streaky neptunian.
        let style = r.unit();
        if arch.kind == "NEP" || style < 0.2 {
            g.contrast = r.range(0.45, 0.85);
            g.streaks = r.range(0.4, 1.0);
            g.storms = g.storms.min(0.5);
        } else if style < 0.5 {
            g.contrast = r.range(0.3, 0.6);
            g.hexagon = if r.chance(0.6) { r.range(0.6, 1.0) } else { 0.0 };
            g.oblateness = g.oblateness.max(r.range(0.02, 0.04));
        } else {
            g.contrast = r.range(0.8, 1.2);
            if r.chance(0.15) {
                g.streaks = r.range(0.2, 0.6);
            }
        }
        if arch.kind == "CHA" {
            g.contrast = g.contrast.max(0.7);
            g.hexagon = 0.0;
            // A thick haze would smother the glow of a hot giant.
            g.haze_layer = g.haze_layer.min(0.25);
        }
        if !arch.curated && r.chance(if arch.kind == "CHA" { 0.5 } else { 0.75 }) {
            gas_palette(p, r);
        }
        if !arch.curated && r.chance(0.3) {
            atmosphere_palette(p, r);
        }
        return;
    }

    let dry = p.liquid.level < -0.4;
    let lava = p.liquid.emission > 0.0;
    let t = &mut p.terrain;
    t.bump *= r.range(0.75, 1.35);
    t.displacement *= r.range(0.8, 1.3);
    if dry {
        t.craters = (t.craters + r.range(-0.2, 0.5)).clamp(0.0, 1.0);
    } else if r.chance(0.12) {
        t.craters = t.craters.max(r.range(0.05, 0.25));
    }
    if r.chance(if lava { 0.7 } else { 0.3 }) {
        t.volcanoes = t.volcanoes.max(r.range(0.15, 0.85));
    }
    if r.chance(if dry { 0.45 } else { 0.2 }) {
        t.canyons = t.canyons.max(r.range(0.2, 0.9));
    }
    t.ridged = (t.ridged + r.range(-0.15, 0.15)).clamp(0.0, 1.0);
    // Plate tectonics: active on worlds with seas (water lubricates the plates), weaker or
    // fossil on dry worlds, none on small bodies, which cool too fast.
    let small = matches!(arch.kind, "AST" | "LUN" | "EUR" | "SOU" | "PLU");
    let mut tr = Rng::new(p.seed, 0x7ec8);
    t.tectonics = if small || lava {
        0.0
    } else if dry {
        tr.range(0.35, 0.8)
    } else {
        tr.range(0.75, 1.0)
    };
    t.plates = tr.range(6.0, 20.0).round();

    // Small bodies: some moons are lumpy, asteroids always are.
    match arch.kind {
        "AST" => {
            t.shape = r.range(0.6, 1.3);
            t.craters = r.range(0.5, 1.0);
            t.frequency *= r.range(0.75, 1.1);
        }
        "LUN" | "PLU" if r.chance(0.2) => {
            t.shape = r.range(0.25, 0.6);
            t.displacement = r.range(0.08, 0.16);
            t.bump = r.range(1.2, 2.0);
        }
        _ => {}
    }
    // Fractures: icy bodies crack, molten crusts split into glowing plates.
    let icy = matches!(arch.kind, "EUR" | "PLU" | "GLA");
    if icy {
        t.fractures = (t.fractures + r.range(0.0, 0.6)).clamp(0.0, 1.0);
    } else if lava {
        if r.chance(0.5) {
            t.fractures = t.fractures.max(r.range(0.4, 1.0));
        }
    } else if dry && r.chance(0.15) {
        t.fractures = r.range(0.15, 0.5);
    }
    if arch.kind == "SOU" {
        t.volcanoes = r.range(0.6, 1.0);
    }
    if !arch.curated {
        p.palette.fracture = if lava {
        hsv(r.range(0.04, 0.11), r.range(0.8, 1.0), 1.0)
    } else {
        hsv(r.range(0.0, 0.09), r.range(0.35, 0.7), r.range(0.3, 0.55))
        };
    }

    let c = &mut p.climate;
    let climate = r.unit();
    if climate < 0.12 {
        // Ice age.
        c.pole_temperature -= r.range(0.4, 0.8);
        c.equator_temperature -= r.range(0.2, 0.5);
    } else if climate < 0.24 {
        // Hothouse: no ice caps.
        c.pole_temperature += r.range(0.4, 0.9);
    }
    c.moisture_frequency *= r.range(0.7, 1.5);

    // Worlds whose colours are their identity keep them.
    let fixed_look = arch.curated || matches!(arch.kind, "CAR" | "CHT" | "CAL" | "VEN" | "TOX" | "BRU" | "SOU");
    // Random land palettes more often than before, except on worlds whose look is their identity.
    // Icy bodies get palettes of their own: tholins, bluish ice or grey, never vegetation.
    let icy_body = matches!(arch.kind, "EUR" | "PLU");
    if icy_body {
        if !arch.curated && r.chance(0.65) {
            icy_palette(p, r);
        }
    } else if !lava && !fixed_look && (arch.kind == "EXO" || r.chance(0.45)) {
        surface_palette(p, r);
    }
    if !dry && !lava && r.chance(0.2) {
        liquid_palette(p, r);
    }
    if p.atmosphere.enabled && !fixed_look && r.chance(0.22) {
        atmosphere_palette(p, r);
    }
    // Tidal locking: always for the close-in types, now and then for others.
    if matches!(arch.kind, "TID" | "CAL" | "CHT") {
        // (The draws are kept: the rest of the planet follows from the same sequence.)
        let _ = r.range(0.85, 1.0);
        p.climate.tidal = true;
    } else if !lava && p.liquid.level > -0.4 && r.chance(0.07) {
        let _ = r.range(0.7, 1.0);
        p.climate.tidal = true;
        p.climate.boiling = p.climate.boiling.min(r.range(1.3, 1.9));
        p.climate.equator_temperature = p.climate.equator_temperature.max(r.range(1.8, 2.6));
        p.climate.pole_temperature = p.climate.pole_temperature.min(r.range(-1.6, -0.8));
    }
    // Now and then a thick hazy atmosphere hides most of the ground.
    if p.atmosphere.enabled && (arch.kind == "BRU" || r.chance(0.06)) {
        p.atmosphere.density = r.range(1.8, 3.2);
        p.atmosphere.haze = r.range(2.5, 4.0);
        p.atmosphere.height = r.range(0.07, 0.11);
        // Haze worlds of their own kind keep a haze the ground still shows through: a white
        // Mie haze that thick washes the planet out into a featureless pale ball.
        if arch.kind == "BRU" {
            p.atmosphere.density = p.atmosphere.density.min(2.2);
            p.atmosphere.haze = p.atmosphere.haze * 0.5;
        }
    }
    if p.clouds.opacity > 0.0 {
        p.clouds.cyclones = r.range(0.0, 1.0);
        // Volumetric cloud layer: shallow fair-weather cumulus to deep towering decks.
        p.clouds.thickness = r.range(0.005, 0.014);
        p.clouds.density = (r.range(0.5f32.ln(), 1.6f32.ln())).exp();
    }
    if !p.rings.enabled && r.chance(0.06) {
        p.rings.enabled = true;
        p.rings.inner = r.range(1.3, 1.7);
        p.rings.outer = p.rings.inner + r.range(0.3, 0.9);
        p.rings.tilt = r.range(-35.0, 35.0);
        p.rings.opacity = r.range(0.4, 0.85);
        ring_palette(p, r);
    }
}

/// Roof palettes of the cities: main tone, dark metal and glass, accent.
const CITY_ROOFS: [(&str, u32, u32, u32); 8] = [
    ("greige", 0xb8ab98, 0x4b4742, 0xa98a5c),
    ("terracotta", 0xa8705a, 0x4e2a1e, 0xd8a050),
    ("concrete", 0x9c978e, 0x474c55, 0xb8a27e),
    ("marble", 0xc9c6bf, 0x6b6f78, 0xd8c9a3),
    ("sandstone", 0xb49a76, 0x5a4a3c, 0xc98a5a),
    ("steel", 0x7d848c, 0x34393f, 0x9aa7b0),
    ("rust", 0x8a7563, 0x3b3430, 0xa0603a),
    ("jade", 0xa9b3ad, 0x3c4a4a, 0x6fa39a),
];
/// Night lights: the avenues' and hubs' warm light, the towers' cold light.
const CITY_LIGHTS: [(&str, u32, u32); 7] = [
    ("ember", 0xff8226, 0xffe2c0),
    ("mixed", 0xffa04a, 0x9cc0ff),
    ("sodium", 0xff9a3c, 0xffc888),
    ("led", 0xffe2b8, 0xb8d8ff),
    ("gold", 0xffb84a, 0xfff0c8),
    ("neon", 0xff5ab4, 0x4ae0ff),
    ("mercury", 0xd8ffb0, 0xa8ffe8),
];

fn city_roofs(p: &mut Preset, name: &str, r: &mut Rng) {
    let (_, a, b, c) = CITY_ROOFS.iter().copied().find(|x| x.0 == name).unwrap_or(CITY_ROOFS[0]);
    let hue = r.range(-0.02, 0.02);
    p.city.color = jitter_color(Rgb::hex(a), r, hue, 0.08, 0.06);
    p.city.color2 = jitter_color(Rgb::hex(b), r, hue, 0.08, 0.06);
    p.city.accent = jitter_color(Rgb::hex(c), r, hue, 0.1, 0.06);
}

fn city_lights(p: &mut Preset, name: &str, r: &mut Rng) {
    let (_, w, c) = CITY_LIGHTS.iter().copied().find(|x| x.0 == name).unwrap_or(CITY_LIGHTS[0]);
    let hue = r.range(-0.015, 0.015);
    p.city.light_warm = jitter_color(Rgb::hex(w), r, hue, 0.05, 0.0);
    p.city.light_cool = jitter_color(Rgb::hex(c), r, hue, 0.05, 0.0);
    // The ring cities' light: the warm light, a little paler.
    let [wr, wg, wb] = p.city.light_warm.0;
    p.city.light_monument = Rgb([wr * 0.7 + 0.3, wg * 0.7 + 0.26, wb * 0.7 + 0.08].map(|c| (c * 255.0).round() / 255.0));
}

fn weighted<'a>(r: &mut Rng, items: &[(&'a str, f32)]) -> &'a str {
    let total: f32 = items.iter().map(|x| x.1).sum();
    let mut t = r.unit() * total;
    for &(k, w) in items {
        if t < w {
            return k;
        }
        t -= w;
    }
    items[items.len() - 1].0
}

/// An ecumenopolis: plan, scale, density, parks, colours and lights. Catalogue entries keep
/// the plan and colours that make them what they are, and only vary within them.
fn urbanize(p: &mut Preset, arch: &Archetype, r: &mut Rng) {
    let total = arch.kind == "ECT";
    let c = &mut p.city;
    c.coverage = c.coverage.clamp(0.0, 1.0);
    if !arch.curated {
        // Seen from orbit, a world-city is a gravel of built mass, without streets.
        c.layout = 5;
        c.density = if total { r.range(0.6, 1.0) } else { r.range(0.4, 0.9) };
        c.greenery = r.range(0.05, 0.5);
        if !total {
            // Some continental cities have reclaimed their shallow seas.
            c.oceans = if r.chance(0.2) { r.range(0.15, 0.45) } else { 0.0 };
        }
    } else {
        c.density = (c.density + r.range(-0.1, 0.1)).clamp(0.0, 1.0);
        c.greenery = (c.greenery * r.range(0.8, 1.25)).clamp(0.0, 1.0);
    }
    c.scale = (c.scale * r.range(0.75, 1.4)).clamp(0.4, 3.0);
    // Megastructures: the mark of the capital worlds, rarer on continental ones.
    if !arch.curated {
        c.monuments = if total { r.range(0.65, 1.0) } else if r.chance(0.6) { r.range(0.15, 0.6) } else { 0.0 };
        // Their shape, and on some capital worlds a tiling of the whole sphere (drawn apart,
        // so that the rest of a world's code keeps what it gave before).
        let mut rs = r.fork(0x4e9a);
        let shape = weighted(&mut rs, &[("0", 4.5), ("1", 1.5), ("2", 1.5), ("3", 1.0), ("4", 1.5)]);
        c.mega_shape = shape.parse().unwrap_or(0);
        c.hex_grid = if rs.chance(if total { 0.3 } else { 0.1 }) { rs.range(3.0, 26.0) as u32 } else { 0 };
    }
    if !matches!(arch.prefix, "ECF" | "ECJ") {
        // Nothing left of nature: no parks, but in the town to come and in the garden town.
        c.greenery = 0.0;
    }
    c.lights = (c.lights * r.range(0.8, 1.3)).clamp(0.2, 3.0);
    if !arch.curated {
        let roofs = weighted(r, &[("greige", if total { 5.0 } else { 1.5 }), ("concrete", 3.0), ("marble", 1.5), ("sandstone", 1.5), ("steel", 2.0), ("rust", 0.8), ("jade", 0.7)]);
        city_roofs(p, roofs, r);
        let lights = weighted(r, &[("ember", if total { 14.0 } else { 1.5 }), ("mixed", 3.5), ("sodium", 2.5), ("led", 1.5), ("gold", 1.2), ("neon", 0.8), ("mercury", 0.5)]);
        city_lights(p, lights, r);
    }
    // Nothing natural shows through the city: no fresh craters, no erupting volcanoes, and the
    // glow on its night side is its own.
    p.terrain.volcanoes = 0.0;
    p.terrain.craters = 0.0;
    p.terrain.canyons = p.terrain.canyons.min(0.3);
    p.palette.biolum = 0.0;
    if p.atmosphere.enabled {
        // Haze of a crowded world.
        p.atmosphere.haze *= r.range(1.0, 1.5);
        if !arch.curated {
            // A thin bluish-white limb and a clear sky, or the city drowns in milk.
            let mut ra = r.fork(0x5c1e);
            p.clouds.color = Rgb::hex(0xf6f4f0);
            p.atmosphere.scattering = [ra.range(0.2, 0.25), ra.range(0.37, 0.42), 0.85];
        }
        p.atmosphere.haze = p.atmosphere.haze.min(if arch.prefix == "ECI" { 0.85 } else { 0.42 });
        p.atmosphere.density = p.atmosphere.density.clamp(0.38, if arch.prefix == "ECI" { 0.7 } else { 0.5 });
    }
    // Few clouds, thin and drawn out, over a world that makes its own weather.
    p.clouds.coverage = p.clouds.coverage.min(0.3);
    p.clouds.thickness = p.clouds.thickness.min(0.0065);
    p.clouds.density = p.clouds.density.min(0.8);
}

/// An sRGB colour from HSV, quantised to 8 bits like everything a preset stores.
fn hsv(h: f32, s: f32, v: f32) -> Rgb {
    Rgb(hsv_to_rgb(h.rem_euclid(1.0), s.clamp(0.0, 1.0), v.clamp(0.0, 1.0)).map(|c| (c * 255.0).round() / 255.0))
}

/// Hue interpolation along the short way round the colour wheel.
fn hue_mix(a: f32, b: f32, t: f32) -> f32 {
    let mut d = (b - a).rem_euclid(1.0);
    if d > 0.5 {
        d -= 1.0;
    }
    (a + d * t).rem_euclid(1.0)
}

/// Land colours that belong together: a vegetation (or crust) hue, earth tones for rock and
/// highlands, a pale beach, values ordered as on real worlds (wet darker than dry).
fn surface_palette(p: &mut Preset, r: &mut Rng) {
    surface_palette_forced(p, r, None, None);
}

/// `veg` and `soil` force the vegetation scheme and the soil type (values inside the ranges
/// of the random draw below); None draws them.
fn surface_palette_forced(p: &mut Preset, r: &mut Rng, veg_force: Option<f32>, soil_force: Option<f32>) {
    let pal = &mut p.palette;
    if p.liquid.emission > 0.0 {
        // Volcanic crust: almost black, faintly tinted.
        let h = r.unit();
        let s = r.range(0.05, 0.25);
        pal.beach = hsv(h, s, r.range(0.16, 0.22));
        pal.lowland_dry = hsv(h, s, r.range(0.2, 0.26));
        pal.lowland_wet = hsv(h, s, r.range(0.14, 0.2));
        pal.highland = hsv(h, s * 0.8, r.range(0.25, 0.32));
        pal.rock = hsv(h, s * 0.6, r.range(0.09, 0.14));
        pal.snow = hsv(h, s * 0.5, r.range(0.3, 0.38));
        return;
    }
    // No air, no life: airless bodies only get mineral colours.
    let dry = p.liquid.level < -0.4 || !p.atmosphere.enabled;
    // Mineral ground: ochre, red iron oxides, grey basalt, dark volcanic or pale salt and chalk.
    let soil = r.unit();
    let soil = soil_force.unwrap_or(soil);
    let (earth, earth_s, earth_v) = if soil < 0.45 {
        (r.range(0.06, 0.11), r.range(0.3, 0.55), r.range(0.45, 0.62))
    } else if soil < 0.65 {
        (r.range(0.0, 0.05), r.range(0.45, 0.7), r.range(0.38, 0.55))
    } else if soil < 0.8 {
        (r.range(0.05, 0.6), r.range(0.03, 0.12), r.range(0.35, 0.5))
    } else if soil < 0.92 {
        (r.range(0.0, 0.1), r.range(0.1, 0.3), r.range(0.2, 0.3))
    } else {
        (r.range(0.08, 0.14), r.range(0.08, 0.25), r.range(0.68, 0.82))
    };
    let scheme = r.unit();
    let scheme = veg_force.unwrap_or(scheme);
    // Vegetation (or ground) hue and its saturation and value.
    let (veg, sat, val) = if dry {
        // Deserts and barren worlds: mineral hues, sometimes strange ones.
        let h = if scheme < 0.7 || !p.atmosphere.enabled { earth + r.range(-0.03, 0.03) } else { r.unit() };
        (h, r.range(0.25, 0.6), r.range(0.3, 0.5))
    } else if scheme < 0.3 {
        (r.range(0.2, 0.38), r.range(0.45, 0.8), r.range(0.22, 0.42)) // green
    } else if scheme < 0.42 {
        (r.range(0.1, 0.18), r.range(0.45, 0.75), r.range(0.35, 0.5)) // savanna, ochre
    } else if scheme < 0.5 {
        (r.range(0.97, 1.07), r.range(0.55, 0.85), r.range(0.28, 0.45)) // red and orange flora
    } else if scheme < 0.57 {
        (r.range(0.45, 0.56), r.range(0.4, 0.75), r.range(0.22, 0.38)) // teal, blue-green
    } else if scheme < 0.65 {
        (r.range(0.72, 0.86), r.range(0.35, 0.7), r.range(0.22, 0.38)) // purple
    } else if scheme < 0.72 {
        (r.range(0.13, 0.17), r.range(0.6, 0.9), r.range(0.45, 0.6)) // golden
    } else if scheme < 0.77 {
        (r.unit(), r.range(0.2, 0.5), r.range(0.1, 0.18)) // near-black, light-hungry flora
    } else if scheme < 0.8 {
        (r.unit(), r.range(0.08, 0.25), r.range(0.62, 0.78)) // pale, silvery
    } else {
        (r.unit(), r.range(0.45, 0.85), r.range(0.22, 0.42)) // alien vegetation
    };
    let veg = veg.rem_euclid(1.0);
    pal.lowland_wet = hsv(veg, sat, val);
    pal.lowland_dry = hsv(hue_mix(veg, earth, r.range(0.3, 0.7)), sat * r.range(0.5, 0.8), (val + r.range(0.12, 0.25)).min(0.72));
    pal.highland = hsv(hue_mix(veg, earth, r.range(0.55, 0.9)), earth_s * r.range(0.6, 1.0), earth_v * r.range(0.8, 1.0));
    pal.rock = hsv(earth + r.range(-0.03, 0.03), earth_s * r.range(0.25, 0.6), earth_v * r.range(0.55, 0.75));
    pal.beach = hsv(earth + r.range(-0.02, 0.05), r.range(0.15, 0.4), r.range(0.68, 0.86));
    pal.snow = hsv(r.unit(), r.range(0.0, 0.07), r.range(0.92, 0.98));
    pal.fracture = hsv(earth + r.range(-0.04, 0.02), r.range(0.35, 0.7), r.range(0.28, 0.5));
}

/// Colours of the climate biomes (rain forest, hot desert, tundra), derived from the palette
/// so that they belong with it: a deeper, lusher version of the wet plains, sand from the
/// beach and the dry plains, a cold faded mix of highland and rock. Some worlds get a second
/// flora in their tropics. Turns the biomes and the regional variety on.
fn derive_biomes(p: &mut Preset, r: &mut Rng) {
    if p.liquid.emission > 0.0 {
        return;
    }
    let pal = &mut p.palette;
    let (hw, sw, vw) = rgb_to_hsv(pal.lowland_wet.0);
    let th = if r.chance(0.25) { hw + r.range(-0.15, 0.15) } else { hw + r.range(-0.03, 0.05) };
    pal.tropical = hsv(th, (sw * r.range(1.0, 1.25)).min(1.0), vw * r.range(0.65, 0.9));
    let (hb, sb, vb) = rgb_to_hsv(pal.beach.0);
    let (hd, _, vd) = rgb_to_hsv(pal.lowland_dry.0);
    let dh = if r.chance(0.2) { r.range(0.0, 0.05) } else { hue_mix(hb, hd, r.range(0.0, 0.4)) };
    pal.desert = hsv(dh, (sb * r.range(1.1, 1.6)).clamp(0.2, 0.65), (vb.max(vd) * r.range(0.82, 0.98)).min(0.85));
    let (hh, sh, vh) = rgb_to_hsv(pal.highland.0);
    let (_, _, vr) = rgb_to_hsv(pal.rock.0);
    pal.tundra = hsv(hue_mix(hh, hw, r.range(0.1, 0.4)), sh * r.range(0.4, 0.75), ((vh + vr) * 0.5 * r.range(1.0, 1.2)).min(0.7));
    pal.biomes = if p.atmosphere.enabled && p.liquid.level > -0.4 { r.range(0.75, 1.0) } else { r.range(0.3, 0.6) };
    pal.regional = r.range(0.3, 0.9);
}

/// Colours of a world's bioluminescence: the cold greens, cyans and blues of real glowing
/// life, sometimes violet or amber. The seas glow in a neighbouring hue.
fn glow_palette(p: &mut Preset, r: &mut Rng) {
    let hue = match r.unit() {
        x if x < 0.35 => r.range(0.28, 0.4),
        x if x < 0.7 => r.range(0.45, 0.55),
        x if x < 0.85 => r.range(0.56, 0.68),
        x if x < 0.93 => r.range(0.72, 0.82),
        _ => r.range(0.1, 0.16),
    };
    p.palette.biolum_land = hsv(hue, r.range(0.55, 0.85), 1.0);
    let sea = (hue + r.range(-0.08, 0.12)).rem_euclid(1.0);
    p.palette.biolum_sea = hsv(sea, r.range(0.6, 0.9), 1.0);
}

/// Ice shells and icy dwarfs: bright ice and frost, stained by reddish-brown tholins (organic
/// compounds made by sunlight in the ice), tan dust, or almost colourless grey ice.
fn icy_palette(p: &mut Preset, r: &mut Rng) {
    icy_palette_forced(p, r, None);
}

fn icy_palette_forced(p: &mut Preset, r: &mut Rng, force: Option<f32>) {
    let pal = &mut p.palette;
    let style = r.unit();
    let style = force.unwrap_or(style);
    let (h, st) = if style < 0.45 {
        (r.range(0.02, 0.09), r.range(0.35, 0.65)) // tholins, Pluto-like
    } else if style < 0.7 {
        (r.range(0.06, 0.12), r.range(0.12, 0.3)) // tan, Europa-like
    } else if style < 0.85 {
        (r.range(0.55, 0.62), r.range(0.05, 0.15)) // bluish ice, Enceladus-like
    } else {
        (r.unit(), r.range(0.0, 0.06)) // grey, Charon-like
    };
    pal.beach = hsv(r.range(0.52, 0.6), r.range(0.02, 0.1), r.range(0.86, 0.95));
    pal.snow = hsv(r.range(0.55, 0.6), r.range(0.0, 0.05), r.range(0.94, 0.99));
    pal.highland = hsv(h, st * 0.4, r.range(0.75, 0.88));
    pal.lowland_dry = hsv(h, st * 0.7, r.range(0.6, 0.78));
    pal.lowland_wet = hsv(h + r.range(-0.02, 0.02), st, r.range(0.4, 0.6));
    pal.rock = hsv(h, st * 0.8, r.range(0.25, 0.38));
    pal.fracture = hsv(r.range(0.02, 0.07), r.range(0.45, 0.7), r.range(0.38, 0.55));
}

fn liquid_palette(p: &mut Preset, r: &mut Rng) {
    let l = &mut p.liquid;
    if l.emission > 0.0 {
        let h = r.range(-0.03, 0.11);
        l.deep = hsv(h, r.range(0.85, 1.0), r.range(0.6, 0.85));
        l.shallow = hsv(h + r.range(0.04, 0.09), r.range(0.7, 0.9), 1.0);
        return;
    }
    // Mostly blue to teal water; sometimes green, amber or violet seas.
    let h = if r.chance(0.7) { r.range(0.47, 0.66) } else { r.unit() };
    l.deep = hsv(h, r.range(0.6, 0.92), r.range(0.16, 0.32));
    l.shallow = hsv(h - r.range(0.0, 0.06), r.range(0.4, 0.75), r.range(0.5, 0.78));
    ocean_rule(p, false, r);
}

/// Hue band of water-like seas (green through teal and blue to indigo). Hydrocarbon,
/// tar or sulphur seas outside it keep their own dark tones.
fn is_water_hue(h: f32, s: f32) -> bool {
    s > 0.25 && (0.3..=0.74).contains(&h)
}

/// Colour rule for the oceans of rocky worlds. Seen from orbit, open water is a deep but
/// clearly coloured blue (light scattered back from the first tens of metres), never
/// near-black; shelves and shoals are a lighter, more cyan version of the same water.
/// So: a floor and ceiling on the brightness of the deep colour, a shallow colour tied to
/// it (same water, shifted towards cyan, lighter, less saturated), and shelves wide enough
/// to show. Keeps the hue it is given, so curated and themed palettes stay themselves.
/// Exotic seas (any other hue) drawn at random get a slightly lower floor; the curated
/// dark seas (tar, hydrocarbons) are left as they are.
fn ocean_rule(p: &mut Preset, curated: bool, r: &mut Rng) {
    if p.gas.enabled || p.stellar.enabled || p.liquid.emission > 0.0 || p.liquid.level < -0.4 {
        return;
    }
    let l = &mut p.liquid;
    let (h, s, v) = rgb_to_hsv(l.deep.0);
    let water = is_water_hue(h, s);
    if !water && (curated || s < 0.25) {
        return;
    }
    // Deep water: HSV value 0.4-0.52 (sRGB ~#14406a to #1a5a85 for a blue sea),
    // saturation kept off the extremes so it neither goes grey nor neon.
    let v_deep = if water { v.max(r.range(0.4, 0.48)).min(0.52) } else { v.max(r.range(0.34, 0.44)).min(0.5) };
    let s_deep = s.clamp(0.55, 0.78);
    l.deep = hsv(h, s_deep, v_deep);
    // Shallows: the same water over light sand, so lighter and towards cyan (or towards
    // green for green seas). Tied to the deep hue, never more than a small shift away.
    let (hs, ss, vs) = rgb_to_hsv(l.shallow.0);
    let shift = if (hs - h).abs() < 0.1 { (hs - h).clamp(-0.07, 0.0) } else { -r.range(0.02, 0.06) };
    l.shallow = hsv(h + shift, ss.clamp(0.4, 0.7), vs.clamp(0.66, 0.86).max(v_deep + 0.22));
    l.depth_fade = l.depth_fade.max(0.06);
}

fn atmosphere_palette(p: &mut Preset, r: &mut Rng) {
    let a = &mut p.atmosphere;
    let h;
    if r.chance(0.55) {
        // Rayleigh-like: blue-heavy, as with nitrogen and oxygen.
        a.scattering = [r.range(0.12, 0.3), r.range(0.36, 0.52), 1.0];
        h = 0.6;
    } else {
        h = r.unit();
        let c = hsv_to_rgb(h, r.range(0.35, 0.75), 1.0);
        a.scattering = c;
    }
    p.clouds.color = hsv(h + r.range(-0.1, 0.1), r.range(0.0, 0.14), r.range(0.9, 1.0));
}

/// Gas giant bands: light zones, darker saturated belts, around one hue family.
fn gas_palette(p: &mut Preset, r: &mut Rng) {
    gas_palette_forced(p, r, [None; 3]);
}

/// `force`: family, belt scheme and mood, as values inside the ranges of the draws below.
fn gas_palette_forced(p: &mut Preset, r: &mut Rng, force: [Option<f32>; 3]) {
    let hot = p.gas.glow > 0.0;
    // Base hue family.
    let family = r.unit();
    let family = force[0].unwrap_or(family);
    let h = if hot {
        r.range(-0.02, 0.08)
    } else if family < 0.38 {
        r.range(0.02, 0.12) // jovian: creams, ochres, rust
    } else if family < 0.6 {
        r.range(0.48, 0.68) // ice giant: cyan to blue
    } else if family < 0.72 {
        r.range(0.7, 0.9) // violet, mauve
    } else {
        r.unit() // anything
    };
    // How the belts relate to the zones.
    let scheme = r.unit();
    let scheme = force[1].unwrap_or(scheme);
    let belt_h = if hot {
        h + r.range(-0.03, 0.03)
    } else if scheme < 0.5 {
        h + r.range(-0.06, 0.04) // monochrome, like Jupiter
    } else if scheme < 0.75 {
        h + r.range(0.07, 0.2) * if r.chance(0.5) { 1.0 } else { -1.0 } // analogous
    } else if scheme < 0.9 {
        h + 0.5 + r.range(-0.06, 0.06) // complementary
    } else {
        h + 0.33 * if r.chance(0.5) { 1.0 } else { -1.0 } // triadic
    };
    // Value and saturation moods: classic, pastel, deep.
    let mood = r.unit();
    let mood = force[2].unwrap_or(mood);
    let (zv, bv, zs, bs) = if hot {
        (r.range(0.6, 0.85), r.range(0.15, 0.35), r.range(0.6, 0.9), r.range(0.7, 0.95))
    } else if mood < 0.55 {
        (r.range(0.8, 0.95), r.range(0.4, 0.62), r.range(0.08, 0.32), r.range(0.45, 0.85))
    } else if mood < 0.8 {
        (r.range(0.88, 0.98), r.range(0.65, 0.82), r.range(0.05, 0.18), r.range(0.2, 0.4)) // pastel
    } else {
        (r.range(0.55, 0.75), r.range(0.22, 0.4), r.range(0.3, 0.55), r.range(0.55, 0.9)) // deep
    };
    p.gas.colors = [
        hsv(h + r.range(-0.03, 0.03), zs, zv),
        hsv(belt_h, bs, bv),
        hsv(h + r.range(-0.05, 0.05), zs * r.range(0.6, 1.4), zv * r.range(0.88, 0.98)),
        hsv(belt_h + r.range(-0.05, 0.03), bs * r.range(0.8, 1.1), bv * r.range(0.6, 0.85)),
    ];
    // Accents: a warm and a cool one most of the time, around the palette otherwise.
    let acc_h = if r.chance(0.5) { h + r.range(0.1, 0.25) } else { r.unit() };
    p.gas.accent = hsv(acc_h, r.range(0.35, 0.75), r.range(0.55, 0.9));
    p.gas.accent2 = hsv(acc_h + r.range(0.3, 0.6), r.range(0.25, 0.6), r.range(0.35, 0.7));
    // Upper deck: near-white, its two tints a little apart; the haze its own colour.
    let deck_h = if r.chance(0.65) { h + r.range(-0.05, 0.05) } else { h + 0.5 };
    if hot {
        p.gas.deck_color = hsv(r.range(0.0, 0.08), r.range(0.5, 0.8), r.range(0.45, 0.7));
        p.gas.deck_color2 = hsv(r.range(0.02, 0.1), r.range(0.6, 0.9), r.range(0.35, 0.6));
        p.gas.haze_color = hsv(r.range(0.0, 0.06), r.range(0.6, 0.9), r.range(0.4, 0.6));
    } else {
        p.gas.deck_color = hsv(deck_h, r.range(0.03, 0.25), r.range(0.88, 0.99));
        p.gas.deck_color2 = hsv(deck_h + r.range(-0.15, 0.15), r.range(0.08, 0.4), r.range(0.75, 0.95));
        let haze_h = if r.chance(0.6) { h + r.range(-0.08, 0.08) } else { r.unit() };
        p.gas.haze_color = hsv(haze_h, r.range(0.05, 0.4), r.range(0.75, 0.95));
    }
}

fn ring_palette(p: &mut Preset, r: &mut Rng) {
    let h = if r.chance(0.8) { r.range(0.05, 0.13) } else { r.unit() };
    p.rings.color = hsv(h, r.range(0.05, 0.35), r.range(0.6, 0.86));
}

/// Tilt of the axis, length of the day and orientation, by kind of body.
fn draw_rotation(p: &mut Preset, kind: &str, r: &mut Rng) {
    let log = |r: &mut Rng, lo: f32, hi: f32| r.range(lo.ln(), hi.ln()).exp();
    let rot = &mut p.rotation;
    rot.phase = r.range(0.0, 360.0);
    if p.stellar.enabled {
        // Stars turn in days to weeks (the Sun: about 25 days).
        rot.period = log(r, 100.0, 1200.0);
        rot.tilt = r.range(0.0, 30.0);
    } else if p.gas.enabled {
        // Giants spin fast; now and then one lies on its side, like Uranus.
        rot.period = r.range(9.0, 18.0);
        rot.tilt = if r.chance(0.1) { r.range(60.0, 100.0) } else { r.range(0.0, 30.0) };
    } else if kind == "AST" {
        // Small bodies tumble every which way, in a few hours.
        rot.period = log(r, 2.0, 20.0);
        rot.tilt = r.range(0.0, 180.0);
    } else if p.climate.tidal {
        // Locked: the axis stands upright; the day is the year (it does not turn to the star).
        rot.period = log(r, 48.0, 600.0);
        rot.tilt = 0.0;
    } else {
        let slow = matches!(kind, "LUN" | "EUR" | "SOU" | "PLU" | "CHT");
        rot.period = if slow || r.chance(0.1) { log(r, 80.0, 2000.0) } else { log(r, 8.0, 60.0) };
        let t = r.unit();
        rot.tilt = if t < 0.7 {
            r.range(0.0, 35.0)
        } else if t < 0.9 {
            r.range(35.0, 60.0)
        } else if t < 0.97 {
            r.range(60.0, 120.0)
        } else {
            // Retrograde, upside down (Venus: 177 degrees).
            r.range(160.0, 180.0)
        };
    }
    rot.season = r.range(0.0, 360.0);
}

fn star_palette(p: &mut Preset, r: &mut Rng) {
    // Along the black-body line: red, orange, yellow-white, blue-white.
    let t = r.unit();
    p.star.color = if t < 0.5 { hsv(0.05 + t * 0.12, 0.55 - t * 0.9, 1.0) } else { hsv(0.6, (t - 0.5) * 0.4, 1.0) };
}

impl Preset {
    /// A random planet of a random archetype for this seed.
    pub fn random(seed: u32) -> Preset {
        let code = format!("{seed:08X}");
        Preset::from_code(&code).expect("hex code parses")
    }
}

fn jitter_color(c: Rgb, r: &mut Rng, hue_shift: f32, sat: f32, val: f32) -> Rgb {
    let (h, s, v) = rgb_to_hsv(c.0);
    let h = (h + hue_shift + r.range(-0.01, 0.01)).rem_euclid(1.0);
    let s = (s * r.range(1.0 - sat, 1.0 + sat)).clamp(0.0, 1.0);
    let v = (v * r.range(1.0 - val, 1.0 + val)).clamp(0.0, 1.0);
    // Quantised to 8 bits, so a preset saved as JSON (#rrggbb) is bit-identical to its code.
    Rgb(hsv_to_rgb(h, s, v).map(|c| (c * 255.0).round() / 255.0))
}

fn rgb_to_hsv([r, g, b]: [f32; 3]) -> (f32, f32, f32) {
    let max = r.max(g).max(b);
    let min = r.min(g).min(b);
    let d = max - min;
    let h = if d == 0.0 {
        0.0
    } else if max == r {
        ((g - b) / d).rem_euclid(6.0) / 6.0
    } else if max == g {
        ((b - r) / d + 2.0) / 6.0
    } else {
        ((r - g) / d + 4.0) / 6.0
    };
    let s = if max == 0.0 { 0.0 } else { d / max };
    (h, s, max)
}

fn hsv_to_rgb(h: f32, s: f32, v: f32) -> [f32; 3] {
    let i = (h * 6.0).floor();
    let f = h * 6.0 - i;
    let (p, q, t) = (v * (1.0 - s), v * (1.0 - f * s), v * (1.0 - (1.0 - f) * s));
    match (i as i32).rem_euclid(6) {
        0 => [v, t, p],
        1 => [q, v, p],
        2 => [p, v, t],
        3 => [p, q, v],
        4 => [t, p, v],
        _ => [v, p, q],
    }
}

/// SplitMix64: tiny, integer-only, identical on every platform.
pub(crate) struct Rng(u64);

impl Rng {
    pub(crate) fn new(seed: u32, stream: u32) -> Self {
        Rng((seed as u64) << 32 | stream as u64)
    }
    fn next_u64(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        z ^ (z >> 31)
    }
    pub(crate) fn next_u32(&mut self) -> u32 {
        (self.next_u64() >> 32) as u32
    }
    /// Uniform in [0, 1), from 24 bits so the f32 is exact.
    /// An independent sequence derived from this one's state, without advancing it: a rare
    /// side draw then leaves every other draw where it was.
    pub(crate) fn fork(&self, salt: u64) -> Rng {
        Rng(self.0 ^ salt.wrapping_mul(0x9e37_79b9_7f4a_7c15))
    }

    pub(crate) fn unit(&mut self) -> f32 {
        (self.next_u64() >> 40) as f32 / (1u64 << 24) as f32
    }
    pub(crate) fn range(&mut self, lo: f32, hi: f32) -> f32 {
        lo + (hi - lo) * self.unit()
    }
    pub(crate) fn chance(&mut self, p: f32) -> bool {
        self.unit() < p
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn same_code_same_planet() {
        for code in ["TER-00000001", "LAV-00BEEF12", "GAZ-DEADBEEF", "exo-1234abcd"] {
            let a = Preset::from_code(code).unwrap().to_json();
            let b = Preset::from_code(code).unwrap().to_json();
            assert_eq!(a, b, "{code}");
        }
    }

    #[test]
    fn different_seeds_differ() {
        let a = Preset::from_code("TER-00000001").unwrap();
        let b = Preset::from_code("TER-00000002").unwrap();
        assert_ne!(a.to_json(), b.to_json());
    }

    #[test]
    fn code_round_trips_through_the_preset() {
        let p = Preset::from_code("ato-0000abcd").unwrap();
        assert_eq!(p.code, "ATO-0000ABCD");
        assert_eq!(Preset::from_code(&p.code).unwrap().to_json(), p.to_json());
        // And through JSON, which is what gets saved.
        let back = Preset::from_json(&p.to_json()).unwrap();
        assert_eq!(back.to_json(), p.to_json());
    }

    #[test]
    fn bare_seed_picks_a_stable_archetype() {
        let p = Preset::random(42);
        assert_eq!(p.to_json(), Preset::random(42).to_json());
        assert!(ARCHETYPES.iter().any(|a| p.code.starts_with(a.prefix)));
    }

    #[test]
    fn new_types_leave_bare_seeds_alone() {
        assert!(ARCHETYPES.len() >= DRAWN);
        assert!(ARCHETYPES[DRAWN..].iter().all(|a| matches!(a.prefix, "PRV" | "ECV" | "ECF" | "ECA" | "ACM" | "ACA" | "ACB" | "ACF" | "ECP")));
    }

    #[test]
    fn bad_codes_are_rejected() {
        assert!(Preset::from_code("XXX-00000001").is_err());
        assert!(Preset::from_code("TER-ZZZ").is_err());
    }

    #[test]
    fn every_style_applies_and_changes_the_planet() {
        for prefix in ["TER", "DES", "GLA", "EUR", "LUN", "SOU", "LAV", "VEN", "GAZ", "STG"] {
            let base = Preset::generate(Archetype::by_prefix(prefix).unwrap(), 5);
            for (_, list) in styles(&base) {
                for st in list {
                    let mut p = base.clone();
                    p.apply_style(st.id, 9);
                    assert_ne!(p.to_json(), base.to_json(), "{prefix}: style {} changed nothing", st.id);
                }
            }
        }
    }

    #[test]
    fn water_oceans_are_never_near_black() {
        for seed in 0..100 {
            for prefix in ["TER", "OCE", "JUN", "ATO", "VER"] {
                let Some(arch) = Archetype::by_prefix(prefix) else { continue };
                let p = Preset::generate(arch, seed);
                let (h, s, v) = rgb_to_hsv(p.liquid.deep.0);
                if p.liquid.level < -0.4 || !is_water_hue(h, s) {
                    continue;
                }
                assert!(v >= 0.39, "{}: deep {:?}", p.code, p.liquid.deep);
                assert!(rgb_to_hsv(p.liquid.shallow.0).2 >= v + 0.2, "{}", p.code);
            }
        }
    }

    #[test]
    fn gas_giants_never_have_clouds() {
        for seed in 0..200 {
            for prefix in ["GAZ", "CHA", "NEP"] {
                let p = Preset::generate(Archetype::by_prefix(prefix).unwrap(), seed);
                assert_eq!(p.clouds.opacity, 0.0, "{}", p.code);
            }
        }
    }

    #[test]
    fn rerolling_colours_is_repeatable_and_keeps_the_relief() {
        let base = Preset::from_code("TER-00000042").unwrap();
        let mut a = base.clone();
        let mut b = base.clone();
        a.reroll_colors(ColorPart::All, 7);
        b.reroll_colors(ColorPart::All, 7);
        assert_eq!(a.to_json(), b.to_json());
        assert_ne!(a.palette.lowland_wet, base.palette.lowland_wet);
        assert_eq!(a.terrain.frequency, base.terrain.frequency);
        assert_eq!(a.liquid.level, base.liquid.level);
    }

    #[test]
    fn ecumenopolises_are_built_over() {
        for code in ["ECU-00000001", "ECT-00000002", "ECC-00000003", "ECR-00000004"] {
            let p = Preset::from_code(code).unwrap();
            assert!(p.city.coverage > 0.99, "{code}");
            assert_eq!(p.palette.biolum, 0.0, "{code}");
        }
        let t = Preset::from_code("ECT-00000005").unwrap();
        assert_eq!(t.city.oceans, 1.0);
        assert_eq!(t.city.greenery, 0.0);
        assert!(["ECU", "ECC", "ECM", "ECG", "ECV", "ECA"].iter().all(|c| Preset::from_code(&format!("{c}-00000003")).unwrap().city.greenery == 0.0));
        assert!(["ECF", "ECJ"].iter().all(|c| Preset::from_code(&format!("{c}-00000003")).unwrap().city.greenery > 0.2));
        assert!(t.city.monuments > 0.5);
        assert!(Preset::from_code("ECM-00000001").unwrap().city.coverage < 0.5);
        // Other worlds have no city, and their codes are unchanged.
        assert_eq!(Preset::from_code("TER-00000001").unwrap().city.coverage, 0.0);
        // The plans vary from one seed to the next.
        assert_eq!(Preset::from_code("ECU-00000007").unwrap().city.layout, 5);
    }

    #[test]
    fn city_settings_travel_in_exact_codes() {
        let mut p = Preset::from_code("ECU-0000BEEF").unwrap();
        p.city.layout = 2;
        p.city.oceans = 0.4;
        p.city.light_warm = Rgb::hex(0x123456);
        p.city.mega_shape = 3;
        p.city.hex_grid = 17;
        p.city.hex_width = 2.5;
        p.city.coarse_pebbles = true;
        p.city.glass = 0.5;
        p.city.day_lights = 0.75;
        p.city.relief = 1.5;
        p.city.pits = 0.25;
        p.city.block_size = 0.5;
        let back = Preset::from_code(&p.exact_code()).unwrap();
        assert_eq!(back.city.layout, 2);
        assert_eq!(back.city.oceans, 0.4);
        assert_eq!(back.city.light_warm, Rgb::hex(0x123456));
        assert_eq!(back.city.mega_shape, 3);
        assert_eq!(back.city.hex_grid, 17);
        assert_eq!(back.city.hex_width, 2.5);
        assert!(back.city.coarse_pebbles);
        assert_eq!(back.city.glass, 0.5);
        assert_eq!(back.city.day_lights, 0.75);
        assert_eq!(back.city.relief, 1.5);
        assert_eq!(back.city.pits, 0.25);
        assert_eq!(back.city.block_size, 0.5);
    }

    #[test]
    fn every_archetype_parses() {
        for a in ARCHETYPES.iter() {
            let _ = a.base();
        }
    }
}


// ---------------------------------------------------------------- styles

/// What a body is, for the controls and colour styles it gets.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BodyClass {
    /// Rocky worlds with air and water: continents, oceans, life.
    Temperate,
    /// Dry rocky worlds: deserts, rust worlds.
    Arid,
    /// Frozen rocky worlds with air: glaciers, ice sheets.
    Glacial,
    /// Ice shells and icy dwarfs: Europa, Enceladus, Pluto.
    IcyBody,
    /// Airless rock: moons and asteroids.
    Airless,
    /// Sulphur volcanic moons: Io.
    SulfurMoon,
    /// Molten worlds: lava seas, calcined and chthonian planets.
    Molten,
    /// Worlds under a deck or a haze: Venus, Titan, toxic and carbon worlds.
    Shrouded,
    /// Gas and ice giants, hot Jupiters, brown dwarfs.
    Giant,
    Star,
}

pub fn body_class(p: &Preset) -> BodyClass {
    let (kind, _) = crate::physics::kind_of(p);
    if p.stellar.enabled {
        return BodyClass::Star;
    }
    if p.gas.enabled {
        return BodyClass::Giant;
    }
    if p.liquid.emission > 0.0 && kind != "SOU" {
        return BodyClass::Molten;
    }
    match kind {
        "EUR" | "PLU" => BodyClass::IcyBody,
        "LUN" | "AST" => BodyClass::Airless,
        "SOU" => BodyClass::SulfurMoon,
        "LAV" | "FOU" | "CAL" | "CHT" => BodyClass::Molten,
        "VEN" | "BRU" | "TOX" | "CAR" => BodyClass::Shrouded,
        "DES" | "ROU" => BodyClass::Arid,
        "GLA" => BodyClass::Glacial,
        _ if !p.atmosphere.enabled => BodyClass::Airless,
        _ if p.liquid.level < -0.4 => BodyClass::Arid,
        _ => BodyClass::Temperate,
    }
}

/// A colour style the user can pick: `id` for [`Preset::apply_style`], a French label.
#[derive(Clone, Copy, Debug)]
pub struct Style {
    pub id: &'static str,
    pub label: &'static str,
}

const fn st(id: &'static str, label: &'static str) -> Style {
    Style { id, label }
}

const VEGETATION: &[Style] = &[
    st("veg:green", "Verte"),
    st("veg:savanna", "Savane"),
    st("veg:red", "Rouge et orangée"),
    st("veg:teal", "Turquoise"),
    st("veg:purple", "Violette"),
    st("veg:gold", "Dorée"),
    st("veg:black", "Noire"),
    st("veg:pale", "Argentée"),
    st("veg:alien", "Étrange"),
];
const SOIL: &[Style] = &[
    st("soil:ochre", "Ocre"),
    st("soil:red", "Rouge ferreux"),
    st("soil:basalt", "Basalte gris"),
    st("soil:dark", "Volcanique sombre"),
    st("soil:salt", "Sel et craie"),
];
const OCEAN: &[Style] = &[
    st("sea:blue", "Bleu profond"),
    st("sea:turquoise", "Turquoise"),
    st("sea:green", "Vert algues"),
    st("sea:ink", "Encre sombre"),
    st("sea:violet", "Violet"),
    st("sea:amber", "Ambre"),
];
const SKY: &[Style] = &[
    st("sky:azure", "Azur"),
    st("sky:amber", "Ambré"),
    st("sky:green", "Verdâtre"),
    st("sky:violet", "Violacé"),
    st("sky:milky", "Laiteux"),
];
const ICE: &[Style] = &[
    st("ice:tholin", "Tholins (Pluton)"),
    st("ice:europa", "Brun clair (Europe)"),
    st("ice:enceladus", "Glace bleue (Encelade)"),
    st("ice:charon", "Gris (Charon)"),
];
const ROCK: &[Style] = &[
    st("rock:lunar", "Gris lunaire"),
    st("rock:basalt", "Basalte sombre"),
    st("rock:chondrite", "Brun chondritique"),
    st("rock:iron", "Rouge ferreux"),
    st("rock:bright", "Clair (anorthosite)"),
    st("rock:contrast", "Mers et hautes terres"),
];
const SULFUR: &[Style] = &[
    st("sulfur:io", "Jaune soufre (Io)"),
    st("sulfur:orange", "Orangé"),
    st("sulfur:frost", "Givre blanc"),
    st("sulfur:green", "Verdâtre"),
];
const LAVA: &[Style] = &[
    st("lava:dull", "Rouge sombre (froide)"),
    st("lava:orange", "Orange (basaltique)"),
    st("lava:white", "Jaune-blanc (très chaude)"),
];
const CRUST: &[Style] = &[
    st("crust:black", "Basalte noir"),
    st("crust:rust", "Brun rouillé"),
    st("crust:ash", "Gris cendré"),
    st("crust:obsidian", "Obsidienne violacée"),
];
const DECK: &[Style] = &[
    st("deck:venus", "Jaune soufré (Vénus)"),
    st("deck:titan", "Orangé (Titan)"),
    st("deck:toxic", "Vert toxique"),
    st("deck:soot", "Gris suie"),
    st("deck:white", "Blanc"),
];
const BANDS: &[Style] = &[
    st("gas:jovian", "Jovienne"),
    st("gas:saturn", "Saturnienne (pastel)"),
    st("gas:ice", "Glace bleue (Neptune)"),
    st("gas:violet", "Violette"),
    st("gas:deep", "Profonde et sombre"),
    st("gas:contrast", "Bandes contrastées"),
    st("gas:wild", "Teinte libre"),
];
const CITY: &[Style] = &[
    st("city:greige", "Pierre grège"),
    st("city:concrete", "Béton"),
    st("city:marble", "Marbre blanc"),
    st("city:sandstone", "Grès"),
    st("city:steel", "Acier sombre"),
    st("city:rust", "Rouille industrielle"),
    st("city:jade", "Jade"),
    st("city:terracotta", "Terre cuite"),
];
const LIGHTS: &[Style] = &[
    st("lights:mixed", "Sodium et LED"),
    st("lights:sodium", "Sodium"),
    st("lights:led", "Blanches"),
    st("lights:gold", "Dorées"),
    st("lights:neon", "Néons"),
    st("lights:mercury", "Vapeur de mercure"),
    st("lights:ember", "Braise"),
];
const STAR: &[Style] = &[
    st("star:O", "O (bleue)"),
    st("star:B", "B (bleu-blanc)"),
    st("star:A", "A (blanche)"),
    st("star:F", "F (blanc-jaune)"),
    st("star:G", "G (jaune)"),
    st("star:K", "K (orange)"),
    st("star:M", "M (rouge)"),
];

/// Colour styles offered for this kind of body, by group ("Végétation", "Océan"...).
pub fn styles(p: &Preset) -> Vec<(&'static str, &'static [Style])> {
    if p.city.coverage > 0.0 && !p.gas.enabled && !p.stellar.enabled && p.liquid.emission <= 0.0 {
        let mut v = vec![("Toits de la ville", CITY), ("Lumières", LIGHTS)];
        if p.city.coverage < 1.0 || p.city.oceans < 1.0 {
            v.extend([("Végétation", VEGETATION), ("Océans", OCEAN)]);
        }
        v.push(("Ciel", SKY));
        return v;
    }
    match body_class(p) {
        BodyClass::Temperate => vec![("Végétation", VEGETATION), ("Sols", SOIL), ("Océans", OCEAN), ("Ciel", SKY)],
        BodyClass::Arid => vec![("Sols", SOIL), ("Végétation rare", VEGETATION), ("Ciel", SKY)],
        BodyClass::Glacial => vec![("Sols", SOIL), ("Végétation rare", VEGETATION), ("Océans", OCEAN), ("Ciel", SKY)],
        BodyClass::IcyBody => vec![("Glace", ICE)],
        BodyClass::Airless => vec![("Roche", ROCK)],
        BodyClass::SulfurMoon => vec![("Soufre", SULFUR)],
        BodyClass::Molten => vec![("Lave", LAVA), ("Croûte", CRUST)],
        BodyClass::Shrouded => vec![("Couvert", DECK), ("Sols", SOIL)],
        BodyClass::Giant => vec![("Bandes", BANDS)],
        BodyClass::Star => vec![("Classe spectrale", STAR)],
    }
}

impl Preset {
    /// Applies a colour style (see [`styles`]). The seed varies the shades within the style.
    pub fn apply_style(&mut self, id: &str, seed: u32) {
        let mut r = Rng::new(seed, 0x57e1);
        let (group, name) = id.split_once(':').unwrap_or((id, ""));
        match group {
            "city" => city_roofs(self, name, &mut r),
            "lights" => city_lights(self, name, &mut r),
            "veg" => {
                let v = match name {
                    "green" => 0.15,
                    "savanna" => 0.36,
                    "red" => 0.46,
                    "teal" => 0.53,
                    "purple" => 0.61,
                    "gold" => 0.68,
                    "black" => 0.74,
                    "pale" => 0.785,
                    _ => 0.9,
                };
                // Keep the soil family: draw it the same way, then force the vegetation.
                surface_palette_forced(self, &mut r, Some(v), None);
                derive_biomes(self, &mut r);
            }
            "soil" => {
                let v = match name {
                    "ochre" => 0.2,
                    "red" => 0.55,
                    "basalt" => 0.72,
                    "dark" => 0.86,
                    _ => 0.96,
                };
                let wet = self.palette.lowland_wet;
                let trop = self.palette.tropical;
                surface_palette_forced(self, &mut r, None, Some(v));
                derive_biomes(self, &mut r);
                // Soils only: the vegetation stays as it was.
                self.palette.lowland_wet = wet;
                self.palette.tropical = trop;
            }
            "sea" => {
                let l = &mut self.liquid;
                let (h, s, v) = match name {
                    "blue" => (r.range(0.58, 0.64), r.range(0.65, 0.78), r.range(0.42, 0.5)),
                    "turquoise" => (r.range(0.47, 0.52), r.range(0.6, 0.75), r.range(0.45, 0.52)),
                    "green" => (r.range(0.3, 0.4), r.range(0.5, 0.7), r.range(0.35, 0.45)),
                    "ink" => (r.range(0.6, 0.68), r.range(0.5, 0.7), r.range(0.12, 0.2)),
                    "violet" => (r.range(0.75, 0.83), r.range(0.45, 0.7), r.range(0.35, 0.45)),
                    _ => (r.range(0.07, 0.11), r.range(0.6, 0.85), r.range(0.4, 0.5)),
                };
                l.deep = hsv(h, s, v);
                l.shallow = hsv(h - r.range(0.02, 0.06), s * 0.75, (v + 0.3).min(0.9));
            }
            "sky" => {
                let a = &mut self.atmosphere;
                let (sc, cloud) = match name {
                    "azure" => ([0.17, 0.41, 1.0], hsv(0.6, 0.02, 1.0)),
                    "amber" => ([1.0, 0.6, 0.25], hsv(0.09, 0.12, 0.98)),
                    "green" => ([0.45, 1.0, 0.5], hsv(0.3, 0.08, 0.98)),
                    "violet" => ([0.75, 0.4, 1.0], hsv(0.78, 0.08, 0.98)),
                    _ => ([1.0, 0.97, 0.92], hsv(0.1, 0.03, 1.0)),
                };
                a.scattering = sc;
                if name == "milky" {
                    a.haze = a.haze.max(1.8);
                }
                self.clouds.color = cloud;
            }
            "ice" => {
                let v = match name {
                    "tholin" => 0.2,
                    "europa" => 0.55,
                    "enceladus" => 0.77,
                    _ => 0.9,
                };
                icy_palette_forced(self, &mut r, Some(v));
            }
            "rock" => {
                let pal = &mut self.palette;
                let (h, sat, val, contrast) = match name {
                    "lunar" => (r.unit(), r.range(0.0, 0.05), r.range(0.5, 0.6), 0.2),
                    "basalt" => (r.range(0.55, 0.65), r.range(0.03, 0.1), r.range(0.25, 0.33), 0.15),
                    "chondrite" => (r.range(0.06, 0.1), r.range(0.2, 0.35), r.range(0.35, 0.45), 0.15),
                    "iron" => (r.range(0.01, 0.05), r.range(0.4, 0.6), r.range(0.35, 0.45), 0.2),
                    "bright" => (r.range(0.08, 0.12), r.range(0.03, 0.1), r.range(0.7, 0.8), 0.12),
                    _ => (r.range(0.05, 0.1), r.range(0.03, 0.12), r.range(0.45, 0.55), 0.45),
                };
                pal.highland = hsv(h, sat, (val * (1.0 + contrast)).min(0.92));
                pal.beach = hsv(h, sat * 0.8, (val * (1.0 + contrast * 0.6)).min(0.9));
                pal.lowland_dry = hsv(h, sat, val);
                pal.lowland_wet = hsv(h + r.range(-0.02, 0.02), sat * 1.2, val * (1.0 - contrast));
                pal.rock = hsv(h, sat, val * 0.55);
                pal.snow = hsv(h, sat * 0.5, (val * 1.4).min(0.95));
                pal.fracture = hsv(h, sat * 1.5, val * 0.6);
            }
            "sulfur" => {
                let pal = &mut self.palette;
                let (h, sat) = match name {
                    "io" => (r.range(0.13, 0.16), r.range(0.55, 0.7)),
                    "orange" => (r.range(0.06, 0.1), r.range(0.6, 0.8)),
                    "frost" => (r.range(0.13, 0.16), r.range(0.1, 0.2)),
                    _ => (r.range(0.18, 0.24), r.range(0.4, 0.6)),
                };
                pal.beach = hsv(h, sat * 0.4, 0.94);
                pal.lowland_dry = hsv(h, sat, 0.88);
                pal.lowland_wet = hsv(h - 0.03, sat * 1.1, 0.78);
                pal.highland = hsv(h - 0.05, sat * 0.9, 0.7);
                pal.rock = hsv(0.07, 0.6, 0.28);
                pal.snow = hsv(h, 0.08, 0.96);
                pal.fracture = hsv(r.range(0.0, 0.04), r.range(0.6, 0.8), r.range(0.5, 0.65));
            }
            "lava" => {
                self.liquid.lava_temperature = match name {
                    "dull" => r.range(1000.0, 1150.0),
                    "orange" => r.range(1350.0, 1550.0),
                    _ => r.range(1800.0, 2200.0),
                };
            }
            "crust" => {
                let pal = &mut self.palette;
                let (h, sat, val) = match name {
                    "black" => (r.range(0.55, 0.7), r.range(0.03, 0.1), r.range(0.13, 0.18)),
                    "rust" => (r.range(0.03, 0.07), r.range(0.4, 0.6), r.range(0.2, 0.26)),
                    "ash" => (r.range(0.05, 0.12), r.range(0.03, 0.08), r.range(0.3, 0.38)),
                    _ => (r.range(0.75, 0.82), r.range(0.15, 0.3), r.range(0.12, 0.16)),
                };
                pal.beach = hsv(h, sat, val * 1.1);
                pal.lowland_dry = hsv(h, sat, val * 1.3);
                pal.lowland_wet = hsv(h, sat, val);
                pal.highland = hsv(h, sat * 0.8, val * 1.6);
                pal.rock = hsv(h, sat * 0.7, val * 0.6);
                pal.snow = hsv(h, sat * 0.5, val * 2.0);
            }
            "deck" => {
                let (cloud, sc) = match name {
                    "venus" => ("#e8d39a", [1.0, 0.8, 0.4]),
                    "titan" => ("#e0a050", [1.0, 0.55, 0.18]),
                    "toxic" => ("#d8d080", [0.8, 0.85, 0.3]),
                    "soot" => ("#8a857e", [0.55, 0.5, 0.45]),
                    _ => ("#f2f2ee", [0.9, 0.92, 1.0]),
                };
                let v = u32::from_str_radix(&cloud[1..], 16).unwrap_or(0xffffff);
                let c = Rgb::hex(v);
                self.clouds.color = jitter_color(c, &mut r, 0.0, 0.1, 0.04);
                self.atmosphere.scattering = sc;
            }
            "gas" => {
                let force = match name {
                    "jovian" => [Some(0.2), Some(0.25), Some(0.3)],
                    "saturn" => [Some(0.2), Some(0.25), Some(0.7)],
                    "ice" => [Some(0.5), None, Some(0.3)],
                    "violet" => [Some(0.66), None, None],
                    "deep" => [None, None, Some(0.9)],
                    "contrast" => [None, Some(0.85), Some(0.3)],
                    _ => [Some(0.9), None, None],
                };
                gas_palette_forced(self, &mut r, force);
            }
            "star" => {
                let (lo, hi) = match name {
                    "O" => (30000.0, 42000.0),
                    "B" => (11000.0, 28000.0),
                    "A" => (7600.0, 9800.0),
                    "F" => (6100.0, 7400.0),
                    "G" => (5300.0, 5950.0),
                    "K" => (3800.0, 5100.0),
                    _ => (2500.0, 3600.0),
                };
                self.stellar.temperature = r.range(lo, hi);
            }
            _ => {}
        }
    }
}
