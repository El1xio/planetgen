//! Planet presets: everything needed to regenerate a planet, serialisable as JSON.

use serde::{Deserialize, Deserializer, Serialize, Serializer};

/// An sRGB colour, written as `"#rrggbb"` in presets.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Rgb(pub [f32; 3]);

impl Rgb {
    pub const fn hex(v: u32) -> Self {
        Rgb([
            ((v >> 16) & 0xff) as f32 / 255.0,
            ((v >> 8) & 0xff) as f32 / 255.0,
            (v & 0xff) as f32 / 255.0,
        ])
    }

    /// Linear-light value, for shaders.
    pub fn linear(self) -> [f32; 3] {
        self.0.map(|c| {
            if c <= 0.04045 {
                c / 12.92
            } else {
                ((c + 0.055) / 1.055).powf(2.4)
            }
        })
    }

    pub fn to_hex(self) -> String {
        let [r, g, b] = self.0.map(|c| (c.clamp(0.0, 1.0) * 255.0).round() as u8);
        format!("#{r:02x}{g:02x}{b:02x}")
    }
}

impl Serialize for Rgb {
    fn serialize<S: Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        s.serialize_str(&self.to_hex())
    }
}

impl<'de> Deserialize<'de> for Rgb {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        let s = String::deserialize(d)?;
        let h = s.trim_start_matches('#');
        if h.len() != 6 {
            return Err(serde::de::Error::custom(format!("expected #rrggbb, got {s}")));
        }
        let v = u32::from_str_radix(h, 16).map_err(serde::de::Error::custom)?;
        Ok(Rgb::hex(v))
    }
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Preset {
    /// Preset format version, for future migrations.
    pub format: String,
    pub name: String,
    /// Planet code (`ARC-XXXXXXXX`) this preset was generated from, empty if hand-made.
    pub code: String,
    pub seed: u32,
    pub terrain: Terrain,
    pub liquid: Liquid,
    pub palette: Palette,
    pub climate: Climate,
    pub atmosphere: Atmosphere,
    pub clouds: Clouds,
    /// Gas giant mode: replaces relief, liquid and biomes with zonal bands.
    pub gas: Gas,
    pub rings: Rings,
    pub star: Star,
    /// Apparent size against an Earth-like world (1): giants are larger, moons smaller.
    /// Used to frame planches and the first view; the body itself is always rendered at radius 1.
    pub size: f32,
    /// The body is a star: self-luminous, coloured by its temperature.
    pub stellar: Stellar,
    /// Physical size and bulk density, for scale and the planet's data sheet.
    pub physical: Physical,
    /// Spin: tilt of the axis, length of the day, orientation at time 0.
    pub rotation: Rotation,
    /// Cities: from a few megalopolises to an ecumenopolis, a world that is one city.
    pub city: City,
}

/// Urbanisation. An ecumenopolis is a world built over: its continents (continental
/// ecumenopolis) or the whole of it, seas included (total ecumenopolis).
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct City {
    /// Share of the land built over: 0 none, 1 every continent is one city.
    pub coverage: f32,
    /// The seas built over too: 0 the city stops at the shore, 1 the whole planet is city
    /// (a few reservoirs and the canals left). In between, the shallow seas go first.
    pub oceans: f32,
    /// Plan of the districts: 0 mixed, 1 concentric rings, 2 hexagons, 3 grid, 4 organic,
    /// 5 megablocks (one continuous fabric, now and then a district of another plan).
    pub layout: u32,
    /// Size of the districts (1 normal, larger fewer and bigger districts).
    pub scale: f32,
    /// How tall and dense the built mass is: 0 low sprawl, 1 towers everywhere.
    pub density: f32,
    /// Parks, green belts and gardens: 0 none, 1 many.
    pub greenery: f32,
    /// Strength of the lights on the night side.
    pub lights: f32,
    /// Neons left on by day: their strength on the day side, as a share of the night's
    /// (0 off by day, 1 as bright as at night).
    pub day_lights: f32,
    /// Light of the avenues and hubs (sodium), and of the towers (white, cold).
    pub light_warm: Rgb,
    pub light_cool: Rgb,
    /// Roofs: the main tone, the dark metal and glass, the accent.
    pub color: Rgb,
    pub color2: Rgb,
    pub accent: Rgb,
    /// Great works built into the city: clefts that split whole provinces and meet in stars, ring
    /// cities, their links: 0 none, 1 many.
    pub monuments: f32,
    /// Shape of the megastructure nodes: 0 circles, 1 triangles, 2 squares, 3 hexagons,
    /// 4 a mix of all four.
    pub mega_shape: u32,
    /// A tiling of the whole sphere into hexagons (and the 12 pentagons a sphere needs),
    /// walled in gold: the subdivision of the icosahedron, 0 none. n gives 10 n² + 2 cells.
    pub hex_grid: u32,
    /// Thickness of the tiling's walls (1 normal).
    pub hex_width: f32,
    /// Big patches of contrasted colours over the fabric, instead of its fine, even tone.
    pub coarse_pebbles: bool,
    /// Glass and metal domes: pale blue-white splashes scattered over the city by day,
    /// white lights by night. 0 none, 1 many.
    pub glass: f32,
    /// Levels of the built mass seen from afar: blocks stacked storey on storey, their walls
    /// catching or losing the light, low courts dark and high roofs pale. 0 flat, 1 normal.
    pub relief: f32,
    /// Depth of the clefts, ring avenues and walls of the tiling, dug into the city: 0 none,
    /// 1 deepest.
    pub pits: f32,
    /// Size of the blocks of the levels (1 normal, smaller finer).
    pub block_size: f32,
    /// Their light at night.
    pub light_monument: Rgb,
}

impl Default for City {
    fn default() -> Self {
        City {
            coverage: 0.0,
            oceans: 0.0,
            layout: 0,
            scale: 1.0,
            density: 0.6,
            greenery: 0.25,
            lights: 1.0,
            day_lights: 0.0,
            light_warm: Rgb::hex(0xffa04a),
            light_cool: Rgb::hex(0x9cc0ff),
            color: Rgb::hex(0x9c978e),
            color2: Rgb::hex(0x474c55),
            accent: Rgb::hex(0xb8a27e),
            monuments: 0.0,
            mega_shape: 0,
            hex_grid: 0,
            hex_width: 1.0,
            coarse_pebbles: false,
            glass: 0.0,
            relief: 1.0,
            pits: 0.7,
            block_size: 1.0,
            light_monument: Rgb::hex(0xffc860),
        }
    }
}

/// City worlds are always generated at least that fine: fields per cube face, and the side of the
/// local detail patch when zoomed in. (Twice as much of each took six more gigabytes, and showed
/// nothing more: closer, their streets are on a map of their own.)
pub const CITY_RESOLUTION: u32 = 2560;
pub const CITY_DETAIL: u32 = 4096;

/// Names of the district plans, by `City::layout`.
/// Names of the megastructure node shapes, by `City::mega_shape`.
pub const MEGA_SHAPES: [&str; 5] = ["Cercles", "Triangles", "Carrés", "Hexagones", "Mélange"];

/// Most subdivisions of the hexagonal tiling (10 n² + 2 cells).
pub const HEX_GRID_MAX: u32 = 60;

/// Range of `City::hex_width`.
pub const HEX_WIDTH_RANGE: std::ops::RangeInclusive<f32> = 0.2..=5.0;

/// Number of cells of the hexagonal tiling of subdivision `n` (12 of them pentagons).
pub fn hex_grid_cells(n: u32) -> u32 {
    if n == 0 { 0 } else { 10 * n * n + 2 }
}

pub const CITY_LAYOUTS: [&str; 6] = ["Mixte", "Anneaux concentriques", "Hexagones", "Damier", "Organique", "Mégablocs (tissu continu)"];

/// How the body turns on its axis. A tidally locked world (climate.tidal) keeps one face
/// to its star: it does not turn relative to it, whatever the period says.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Rotation {
    /// Obliquity: tilt of the spin axis, degrees (0..180; past 90 the spin is retrograde).
    pub tilt: f32,
    /// Length of the day (sidereal rotation period), hours.
    pub period: f32,
    /// Longitude facing the star at time 0, degrees.
    pub phase: f32,
    /// Where the planet is on its orbit, degrees: the axis leans towards the star at 0
    /// (northern summer solstice), away from it at 180 (northern winter), sideways at 90
    /// and 270 (equinoxes).
    pub season: f32,
}

impl Default for Rotation {
    fn default() -> Self {
        Rotation { tilt: 0.0, period: 24.0, phase: 0.0, season: 0.0 }
    }
}

impl Rotation {
    /// Spin angle (radians) after `hours` of simulated time. A locked world does not turn:
    /// its hot face, generated towards the star, stays there.
    pub fn angle(&self, hours: f64, locked: bool) -> f32 {
        if locked {
            return 0.0;
        }
        let phase = self.phase.to_radians();
        // Past 90 degrees of tilt the axis points south, so the same spin is seen backwards
        // (as on Venus and Uranus): nothing to flip here.
        let turns = (hours / self.period.max(0.05) as f64).fract() as f32;
        (phase + turns * std::f32::consts::TAU).rem_euclid(std::f32::consts::TAU)
    }
}

/// Tidal locking was a 0..1 strength in older presets: read numbers as well as switches.
fn bool_or_number<'de, D: Deserializer<'de>>(d: D) -> Result<bool, D::Error> {
    #[derive(Deserialize)]
    #[serde(untagged)]
    enum B {
        Bool(bool),
        Num(f64),
    }
    Ok(match B::deserialize(d)? {
        B::Bool(b) => b,
        B::Num(x) => x > 0.5,
    })
}

/// Real dimensions of the body. Zero means unknown: estimated from the kind of body.
#[derive(Clone, Debug, Serialize, Deserialize, Default)]
#[serde(default)]
pub struct Physical {
    /// Mean radius, kilometres.
    pub radius_km: f32,
    /// Bulk density, g/cm³.
    pub density: f32,
}

/// Apparent size used for framing (Earth 1), from a real radius: compressed so that giants
/// and asteroids both stay on screen.
pub fn apparent_size(radius_km: f32) -> f32 {
    (radius_km.max(1.0) / 6371.0).powf(0.33).clamp(0.25, 2.4)
}

/// Relief: domain-warped fBm + ridged noise over a continent mask.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Terrain {
    pub frequency: f32,
    pub octaves: u32,
    pub lacunarity: f32,
    pub gain: f32,
    /// Domain warping strength (twisted coastlines).
    pub warp: f32,
    /// 0 = rounded fBm hills, 1 = sharp ridged mountains.
    pub ridged: f32,
    /// Weight of the low-frequency continent layer.
    pub continents: f32,
    /// Geometric displacement, as a fraction of the radius.
    pub displacement: f32,
    /// Extra relief used only for shading normals.
    pub bump: f32,
    /// Per-pixel micro relief: frequency (features around the planet) and strength.
    pub detail_frequency: f32,
    pub detail_strength: f32,
    /// Impact craters: 0 none, 1 a moon-like saturated surface.
    pub craters: f32,
    /// Shield volcanoes with summit calderas: 0 none, 1 many.
    pub volcanoes: f32,
    /// Rift canyons cut into the crust: 0 none, 1 deep and many.
    pub canyons: f32,
    /// Erosion of the mountains by running water: 0 raw fractal ranges, 1 deeply carved
    /// into branching gullies and spurs.
    pub erosion: f32,
    /// Relief simulated on the GPU (water gathering, cutting valleys, leaving sediment) and
    /// ground coloured by its geology: 0 off, 1 full. Off for every code and preset made
    /// before it existed, which keep their exact look until it is turned on.
    pub simulation: f32,
    /// Departure from a sphere: 0 round, 1 a potato-shaped asteroid.
    pub shape: f32,
    /// Long crisscrossing fractures (icy moons) or glowing fissures (molten worlds): 0..1.
    pub fractures: f32,
    /// Fractures and canyons cut into the relief (faults, grabens, rift canyons, ice ridges)
    /// instead of drawn as lines. Off for every code and preset made before it existed, which
    /// keep their exact look until it is turned on.
    pub faults: bool,
    /// Plate tectonics: 0 none (noise continents), 1 continents, ranges, trenches, ridges and
    /// island arcs placed by moving plates.
    pub tectonics: f32,
    /// Number of tectonic plates (4..24).
    pub plates: f32,
    /// Fractured ice: how much of the shell is broken into chaos terrain (0..1).
    pub chaos: f32,
}

/// The liquid surface: water, lava, methane...
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Liquid {
    /// Sea level, in raw height units (heights are roughly in -0.6..0.6).
    pub level: f32,
    pub shallow: Rgb,
    pub deep: Rgb,
    /// Depth over which shallow fades to deep.
    pub depth_fade: f32,
    pub roughness: f32,
    /// Self-illumination (0 for water, > 0 for lava).
    pub emission: f32,
    /// Strength of the small waves that break up the sun glint.
    pub waves: f32,
    /// Molten worlds: temperature of the freshest lava, kelvin (sets the glow colours).
    pub lava_temperature: f32,
    /// Molten worlds: how much of the lava lies open rather than under crust (0..1).
    pub open_lava: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Palette {
    pub beach: Rgb,
    pub lowland_dry: Rgb,
    pub lowland_wet: Rgb,
    pub highland: Rgb,
    pub rock: Rgb,
    pub snow: Rgb,
    /// Fractures, and the halos of volcanic deposits.
    pub fracture: Rgb,
    /// Biomes by temperature and rainfall: hot and wet, hot and dry, cold.
    pub tropical: Rgb,
    pub desert: Rgb,
    pub tundra: Rgb,
    /// Weight of those three biomes (0: only the dry/wet plains, as older presets).
    pub biomes: f32,
    /// Large regional variations of the ground colours (soils, provinces): 0..1.
    pub regional: f32,
    /// Structure inside the biomes (forest canopy and clearings, dune fields, salt pans,
    /// savanna groves, tundra ponds, marshes): 0 flat colours, 1 fully textured.
    pub biome_detail: f32,
    /// Bioluminescence of life (fungal mats, mycelium, plankton blooms), seen on the night
    /// side: 0 none, 2 very bright.
    pub biolum: f32,
    /// Colour of the light from life on land, and from the plankton in the seas.
    pub biolum_land: Rgb,
    pub biolum_sea: Rgb,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Climate {
    pub equator_temperature: f32,
    pub pole_temperature: f32,
    /// Cooling with altitude.
    pub lapse_rate: f32,
    /// Below this temperature, liquid freezes and land gets snow.
    pub freezing: f32,
    pub moisture_frequency: f32,
    /// Tidal locking: one face always towards the star (climate by distance to the
    /// substellar point, no turning). Off: a spinning world (climate by latitude).
    #[serde(deserialize_with = "bool_or_number")]
    pub tidal: bool,
    /// Above this temperature seas boil away (salt flats) and land dries out.
    pub boiling: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Atmosphere {
    pub enabled: bool,
    /// Relative Rayleigh scattering per channel (Earth: blue-heavy).
    pub scattering: [f32; 3],
    pub density: f32,
    /// Thickness, as a fraction of the radius.
    pub height: f32,
    /// Haze (Mie scattering).
    pub haze: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Clouds {
    /// Share of the surface under cloud, 0..1 (Earth: about 0.67).
    pub coverage: f32,
    pub opacity: f32,
    pub frequency: f32,
    pub color: Rgb,
    /// Altitude, as a fraction of the radius.
    pub height: f32,
    /// Spiral storms (cyclones) in the cloud layer: 0 none, 1 several.
    pub cyclones: f32,
    /// Raymarched volumetric clouds instead of a flat layer.
    pub volumetric: bool,
    /// Depth of the cloud layer, as a fraction of the radius (exaggerated for legibility).
    pub thickness: f32,
    /// Optical density: low gives wispy translucent clouds, high thick sculpted ones.
    pub density: f32,
    /// Overcast worlds: contrast of the patterns in the cloud deck (streaks, chevrons), 0..2.
    pub patterns: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Gas {
    pub enabled: bool,
    /// Four colours cycled across the bands.
    pub colors: [Rgb; 4],
    /// Number of bands from pole to pole.
    pub bands: f32,
    /// How much the bands are torn by turbulence.
    pub turbulence: f32,
    /// Thermal glow, for hot giants.
    pub glow: f32,
    /// Flattening at the poles from fast rotation (Saturn ~0.1, Jupiter ~0.065).
    pub oblateness: f32,
    /// Contrast between zones and belts: 1 Jupiter-like, lower for muted, hazy giants.
    pub contrast: f32,
    /// Number and size of storms: 0 a calm giant, 1 many ovals and a great spot.
    pub storms: f32,
    /// Strength of the storms: how hard they swirl the bands and how much their ovals stand
    /// out. 0 faint ghosts, 1 normal, 2 violent.
    pub storm_intensity: f32,
    /// Hexagonal jet around the north pole, as on Saturn: 0 none, 1 marked.
    pub hexagon: f32,
    /// Bright high-altitude cirrus streaks, as on Neptune: 0 none, 1 many.
    pub streaks: f32,
    /// Upper cloud deck floating above the bands (casts shadows on them): 0 none, 1 dense.
    pub layers: f32,
    /// Translucent top haze, thicker towards the limb: 0 none, 1 thick.
    pub haze_layer: f32,
    /// Colour of the upper deck.
    pub deck_color: Rgb,
    /// Second tint of the upper deck: the deck drifts between the two.
    pub deck_color2: Rgb,
    /// Colour of the top haze.
    pub haze_color: Rgb,
    /// Accent colours: some bands, tinted swirls and the darker ovals take them.
    pub accent: Rgb,
    pub accent2: Rgb,
    /// Unevenness of the band widths: 0 regular stripes, 1 broad zones next to thin belts.
    pub band_variance: f32,
    /// Temperature of the glowing interior, kelvin (hot giants, brown dwarfs): sets the glow colour.
    pub glow_temperature: f32,
    /// Raymarched volumetric clouds instead of the painted bands and flat layers.
    pub volumetric: bool,
    /// Depth of the cloud shell, as a fraction of the radius (exaggerated for legibility).
    pub thickness: f32,
    /// Optical density of the clouds: low is soft and translucent, high is thick and sculpted.
    pub density: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Rings {
    pub enabled: bool,
    /// Inner and outer radius, in planet radii.
    pub inner: f32,
    pub outer: f32,
    pub color: Rgb,
    pub opacity: f32,
    /// Tilt of the ring plane, degrees.
    pub tilt: f32,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Star {
    /// Direction from the planet towards the star.
    pub direction: [f32; 3],
    pub color: Rgb,
    pub intensity: f32,
}

impl Default for Preset {
    fn default() -> Self {
        Preset {
            format: "planet/0".into(),
            name: "Terrestre".into(),
            code: String::new(),
            seed: 1,
            terrain: Terrain::default(),
            liquid: Liquid::default(),
            palette: Palette::default(),
            climate: Climate::default(),
            atmosphere: Atmosphere::default(),
            clouds: Clouds::default(),
            gas: Gas::default(),
            rings: Rings::default(),
            star: Star::default(),
            size: 1.0,
            stellar: Stellar::default(),
            physical: Physical::default(),
            rotation: Rotation::default(),
            city: City::default(),
        }
    }
}

impl Default for Terrain {
    fn default() -> Self {
        Terrain {
            frequency: 1.6,
            octaves: 12,
            lacunarity: 2.05,
            gain: 0.5,
            warp: 0.45,
            ridged: 0.35,
            continents: 0.7,
            displacement: 0.008,
            bump: 7.0,
            // Starts above what the 2048 height field holds (~330): it only adds finer relief.
            detail_frequency: 350.0,
            detail_strength: 0.00015,
            craters: 0.0,
            volcanoes: 0.0,
            canyons: 0.0,
            erosion: 0.7,
            simulation: 0.0,
            shape: 0.0,
            fractures: 0.0,
            faults: false,
            tectonics: 0.0,
            plates: 12.0,
            chaos: 0.5,
        }
    }
}

impl Default for Liquid {
    fn default() -> Self {
        Liquid {
            level: 0.02,
            shallow: Rgb::hex(0x2f8fb8),
            deep: Rgb::hex(0x0b2a5a),
            depth_fade: 0.12,
            roughness: 0.16,
            emission: 0.0,
            waves: 0.0001,
            lava_temperature: 1450.0,
            open_lava: 0.5,
        }
    }
}

impl Default for Palette {
    fn default() -> Self {
        Palette {
            beach: Rgb::hex(0xc8b58a),
            lowland_dry: Rgb::hex(0xa48a5c),
            lowland_wet: Rgb::hex(0x3d6b2e),
            highland: Rgb::hex(0x6e6152),
            rock: Rgb::hex(0x5b534b),
            snow: Rgb::hex(0xf2f4f7),
            fracture: Rgb::hex(0x7a3e2a),
            tropical: Rgb::hex(0x2a5a22),
            desert: Rgb::hex(0xcfa66c),
            tundra: Rgb::hex(0x77735c),
            biomes: 0.0,
            regional: 0.0,
            biome_detail: 0.8,
            biolum: 0.0,
            biolum_land: Rgb::hex(0x52ff9a),
            biolum_sea: Rgb::hex(0x2ab8ff),
        }
    }
}

impl Default for Climate {
    fn default() -> Self {
        Climate {
            equator_temperature: 1.0,
            pole_temperature: -0.35,
            lapse_rate: 2.2,
            freezing: 0.0,
            moisture_frequency: 2.5,
            tidal: false,
            boiling: 9.0,
        }
    }
}

impl Default for Atmosphere {
    fn default() -> Self {
        Atmosphere {
            enabled: true,
            scattering: [0.17, 0.41, 1.0],
            density: 1.0,
            height: 0.06,
            haze: 0.6,
        }
    }
}

impl Default for Clouds {
    fn default() -> Self {
        Clouds {
            coverage: 0.4,
            opacity: 0.8,
            frequency: 2.2,
            color: Rgb::hex(0xffffff),
            height: 0.012,
            cyclones: 0.4,
            volumetric: true,
            thickness: 0.008,
            density: 1.0,
            patterns: 1.0,
        }
    }
}

impl Default for Gas {
    fn default() -> Self {
        Gas {
            enabled: false,
            colors: [Rgb::hex(0xd9c3a0), Rgb::hex(0xa8754b), Rgb::hex(0xeee2cc), Rgb::hex(0x8a5a3c)],
            bands: 20.0,
            turbulence: 0.6,
            glow: 0.0,
            oblateness: 0.0,
            contrast: 1.0,
            storms: 0.5,
            storm_intensity: 1.0,
            hexagon: 0.0,
            streaks: 0.0,
            layers: 0.5,
            haze_layer: 0.4,
            deck_color: Rgb::hex(0xf2ebde),
            deck_color2: Rgb::hex(0xe2d2b8),
            haze_color: Rgb::hex(0xe8dccb),
            accent: Rgb::hex(0xc98a5a),
            accent2: Rgb::hex(0x6e7f98),
            band_variance: 0.5,
            glow_temperature: 1500.0,
            volumetric: true,
            thickness: 0.014,
            density: 1.0,
        }
    }
}

impl Default for Rings {
    fn default() -> Self {
        Rings {
            enabled: false,
            inner: 1.35,
            outer: 2.3,
            color: Rgb::hex(0xd8c8a8),
            opacity: 0.85,
            tilt: 18.0,
        }
    }
}

/// A star as a body: photosphere, spots, corona.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(default)]
pub struct Stellar {
    pub enabled: bool,
    /// Surface temperature, kelvin: sets the colour (black body).
    pub temperature: f32,
    /// Size of the convection cells: high for small granules, low for the huge cells of giants.
    pub granulation: f32,
    /// Starspots: 0 none, 1 many.
    pub spots: f32,
    /// Corona and glow around the disc.
    pub corona: f32,
    /// Surface brightness.
    pub brightness: f32,
}

impl Default for Stellar {
    fn default() -> Self {
        Stellar { enabled: false, temperature: 5800.0, granulation: 60.0, spots: 0.3, corona: 1.0, brightness: 1.1 }
    }
}

impl Stellar {
    /// Linear RGB of a black body at `temperature`, normalised so its brightest channel is 1
    /// (Tanner Helland's fit of the Planckian locus, then sRGB to linear).
    pub fn color(&self) -> [f32; 3] {
        blackbody(self.temperature)
    }
}

/// Linear RGB of a black body, brightest channel 1, slightly saturated so temperatures read
/// apart (same fit as `blackbody` in the render shaders).
pub fn blackbody(temperature: f32) -> [f32; 3] {
    {
        let t = (temperature.clamp(500.0, 40000.0)) / 100.0;
        let r = if t <= 66.0 { 255.0 } else { 329.698_73 * (t - 60.0).powf(-0.133_204_76) };
        let g = if t <= 66.0 { 99.470_8 * t.ln() - 161.119_57 } else { 288.122_16 * (t - 60.0).powf(-0.075_514_85) };
        let b = if t >= 66.0 { 255.0 } else if t <= 19.0 { 0.0 } else { 138.517_73 * (t - 10.0).ln() - 305.044_8 };
        let c = [r, g, b].map(|v| (v / 255.0).clamp(0.0, 1.0));
        let lin = Rgb(c).linear();
        // A little extra saturation so the classes read apart (O blue... M red).
        let sat = lin.map(|v| v.powf(1.5));
        let m = sat[0].max(sat[1]).max(sat[2]).max(1e-6);
        sat.map(|v| v / m)
    }
}

impl Default for Star {
    fn default() -> Self {
        Star {
            direction: [0.75, 0.4, 0.75],
            color: Rgb::hex(0xfff4e6),
            intensity: 10.0,
        }
    }
}

impl Preset {
    /// A world with cities on it (they glow on its night side and want every texel).
    pub fn is_city_world(&self) -> bool {
        self.city.coverage > 0.0 && !self.gas.enabled && !self.stellar.enabled && self.liquid.emission <= 0.0
    }

    /// Resolution per cube face to generate at: the one asked for, the finest for city worlds.
    pub fn generation_resolution(&self, asked: u32) -> u32 {
        if self.is_city_world() { asked.max(CITY_RESOLUTION) } else { asked }
    }

    /// Whether the relief of this kind of world can be simulated: solid ground, not a city.
    pub fn can_simulate(&self) -> bool {
        !self.gas.enabled && !self.stellar.enabled && !self.is_city_world()
    }

    /// Strength of the simulated relief (0 where there is none).
    pub fn simulation(&self) -> f32 {
        if self.can_simulate() { self.terrain.simulation.clamp(0.0, 1.0) } else { 0.0 }
    }

    /// The same world with its relief simulated, where it can be. Its code grows by that one
    /// setting: the short code still gives the world as it was.
    pub fn simulated(mut self) -> Self {
        if self.can_simulate() {
            self.terrain.simulation = 1.0;
        }
        self
    }

    /// A living world: air, liquid water and no city over it. Its ground is coloured by its
    /// climate (climate.rs, biomes.wgsl), whatever version made its code.
    pub fn is_living(&self) -> bool {
        let c = &self.climate;
        let warmest = c.equator_temperature - c.freezing;
        // Hand-made presets have no code to say what they are: a sky redder than blue is that of
        // a toxic or sooty air.
        let clear = !self.code.is_empty() || self.atmosphere.scattering[2] >= self.atmosphere.scattering[0];
        // A desert is no temperate world, nor is one of ice, but a few kinds of them live.
        let class = crate::random::body_class(self);
        let of_the_cold = self.atmosphere.enabled && self.flora_of_its_own() >= COLD;
        let own_ice = class == crate::random::BodyClass::Glacial && of_the_cold;
        (class == crate::random::BodyClass::Temperate || class == crate::random::BodyClass::Arid && self.atmosphere.enabled && self.flora_of_its_own() >= DESERT || own_ice)
            && !self.is_city_world()
            && self.liquid.emission <= 0.0
            && (if of_the_cold { -0.6 } else { 0.35 }..3.0).contains(&warmest)
            && clear
    }

    /// Whether one can walk on its ground (biomes and all). A dry world said to be better than the
    /// Earth has the look of a desert from orbit, which it keeps; close by it lives like the others.
    pub fn has_living_ground(&self) -> bool {
        self.is_living() || self.code.to_ascii_uppercase().starts_with("SHS-") && self.atmosphere.enabled && !self.is_city_world() && !self.gas.enabled && self.liquid.emission <= 0.0
    }

    /// Solid ground without a climate of its own: moons, deserts, ices, lava. One walks on it as the
    /// view from orbit has it, without plants.
    pub fn has_bare_ground(&self) -> bool {
        !self.gas.enabled && !self.stellar.enabled && !self.is_city_world() && !self.has_living_ground()
    }

    /// The flora of the worlds that belong to a single one (monobiomes.wgsl, flora.rs), 0 for
    /// the others. Read from the code's prefix: no setting to store, so that every code and
    /// file made before has it too.
    pub fn biota(&self) -> u32 {
        if !self.is_living() {
            return 0;
        }
        self.flora_of_its_own()
    }

    /// `biota`, going by the code alone.
    fn flora_of_its_own(&self) -> u32 {
        let prefix = self.code.split('-').next().unwrap_or("");
        BIOTAS.iter().position(|b| b.eq_ignore_ascii_case(prefix)).map_or(0, |i| i as u32 + 1)
    }

    /// Whether its fractures and canyons are cut into the relief.
    pub fn faults(&self) -> bool {
        self.terrain.faults && self.can_simulate()
    }

    /// The same world with its fractures and canyons cut into the relief, where it can have
    /// some. As for the simulated relief, the short code still gives the world as it was.
    pub fn faulted(mut self) -> Self {
        if self.can_simulate() {
            self.terrain.faults = true;
        }
        self
    }

    /// Side of the detail patch: the one asked for (0: none), the finest for city worlds.
    pub fn detail_size(&self, asked: u32) -> u32 {
        if self.is_city_world() && asked > 0 { asked.max(CITY_DETAIL) } else { asked }
    }

    pub fn from_json(s: &str) -> anyhow::Result<Self> {
        Ok(serde_json::from_str(s)?)
    }

    pub fn to_json(&self) -> String {
        serde_json::to_string_pretty(self).expect("preset serialises")
    }
}

/// Code prefixes of the worlds with a flora of their own, in the order of `Preset::biota`
/// (from 1; the shaders know them by this number: only ever add at the end).
pub const BIOTAS: [&str; 66] = [
    "RET", "FOR", "LAC", "TIE", "MYC", "SAK", "MOU", "MAI", "CRT", "MEG", "PET", // continental
    "CAS", "CRA", "MRC", "BRM", "VAR", "ALG", "COL", "FLA", "BAR", "REC", "ARC", // oceanic
    "TAT", "MAN", "TEP", "CEN", "FON", "AER", "NEN", "OBS", "ORA", "GEO", "BIO", // tropical
    "DUN", "OAS", "OUT", // deserts
    "MES", "DBR", "MED", "BAD", "SUC", "STR", "AME", "PRI", "COR", // arid lands
    "PRV", // arid too
    "STE", "PRA", "VEL", "SEM", "TRE", // grasslands
    "GRE", "TUR", "CLC", "MOS", "HAR", "DOL", "SUP",
    "PIC", "CRV", "TRA", "BOR", "NEI", "HTE", "FDU", "FJO", // cold lands
];

/// First `Preset::biota` of the wet tropical worlds, whose shaders are apart (tropicworlds.wgsl).
pub const TROPICAL: u32 = 23;

/// First `Preset::biota` of the living deserts, with shaders of their own too (dryworlds.wgsl).
pub const DESERT: u32 = 34;

/// `Preset::biota` of the world with calanques, seen down to eye height.
pub const PROVENCE: u32 = 46;

/// First `Preset::biota` of the arid lands, with theirs (aridworlds.wgsl).
pub const ARID: u32 = 37;

/// First `Preset::biota` of the grasslands, with theirs (grassworlds.wgsl).
pub const GRASS: u32 = 47;

/// First `Preset::biota` of the cold lands, with theirs (coldworlds.wgsl).
pub const COLD: u32 = 59;

/// Derives a stable 3D offset in noise space from the seed and a salt, so that
/// each layer gets its own independent random stream.
pub fn seed_offset(seed: u32, salt: u32) -> [f32; 3] {
    let mut x = (seed as u64) << 32 | salt as u64;
    let mut next = || {
        x = x.wrapping_add(0x9e37_79b9_7f4a_7c15);
        let mut z = x;
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
        z ^= z >> 31;
        // Keep offsets small: large coordinates lose float precision on the GPU.
        (z >> 40) as f32 / (1u64 << 24) as f32 * 97.0
    };
    [next(), next(), next()]
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preset_round_trips_through_json() {
        let p = Preset::default();
        let back = Preset::from_json(&p.to_json()).unwrap();
        assert_eq!(back.palette.snow, p.palette.snow);
        assert_eq!(back.seed, p.seed);
    }

    #[test]
    fn worlds_of_one_flora_are_known_by_their_code() {
        for (i, b) in BIOTAS.iter().enumerate() {
            let p = Preset::from_code(&format!("{b}-0000002A")).unwrap();
            assert_eq!(p.biota(), i as u32 + 1, "{b}");
            // From a file too, and the code itself has not grown.
            assert_eq!(Preset::from_json(&p.to_json()).unwrap().biota(), p.biota());
            assert_eq!(p.exact_code(), p.code);
        }
        for other in ["TER-0000002A", "OCE-0000002A", "JUN-0000002A", "DES-0000002A", "LUN-0000002A"] {
            assert_eq!(Preset::from_code(other).unwrap().biota(), 0, "{other}");
        }
        assert_eq!(Preset::default().biota(), 0);
    }

    #[test]
    fn missing_fields_take_defaults() {
        let p = Preset::from_json(r##"{ "seed": 7, "liquid": { "level": 0.3 } }"##).unwrap();
        assert_eq!(p.seed, 7);
        assert_eq!(p.liquid.level, 0.3);
        assert_eq!(p.liquid.roughness, Liquid::default().roughness);
    }

    #[test]
    fn seed_offsets_are_deterministic_and_distinct() {
        assert_eq!(seed_offset(42, 0), seed_offset(42, 0));
        assert_ne!(seed_offset(42, 0), seed_offset(42, 1));
        assert_ne!(seed_offset(42, 0), seed_offset(43, 0));
        assert!(seed_offset(42, 0).iter().all(|v| (0.0..97.0).contains(v)));
    }
}
