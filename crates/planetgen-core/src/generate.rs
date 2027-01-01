//! GPU generation of the planet's data fields on a cube-sphere.

use std::sync::{Arc, Mutex, OnceLock};

use crate::climate;
use crate::geology::{self, Geology};
use crate::preset::{ARID, BIOTAS, COLD, DESERT, GRASS, PROVENCE, Preset, TROPICAL, seed_offset};
use crate::random::{BodyClass, body_class};
use crate::rivers;
use crate::tectonics::{MAX_PLATES, pack, plates};
use crate::weather::{MAX_BANDS, MAX_STORMS, Weather, band_count};

const SHADER: &str = concat!(
    include_str!("shaders/noise.wgsl"),
    "\n",
    include_str!("shaders/generate.wgsl"),
    "\n",
    include_str!("shaders/faults.wgsl"),
    "\n",
    include_str!("shaders/city.wgsl"),
    "\n",
    include_str!("shaders/no_life.wgsl")
);

/// The passes of worlds with a simulated relief: a module of their own, so the others keep the
/// very shaders they were made with.
const SHADER_HD: &str = concat!(
    include_str!("shaders/noise.wgsl"),
    "\n",
    include_str!("shaders/generate.wgsl"),
    "\n",
    include_str!("shaders/faults.wgsl"),
    "\n",
    include_str!("shaders/no_city.wgsl"),
    "\n",
    include_str!("shaders/geology.wgsl"),
    "\n",
    include_str!("shaders/no_life.wgsl")
);

/// `source` for the one world with coasts of its own (calanques.wgsl). The others are never made
/// with that code around, even unused: it would change how their relief is rounded.
fn with_calanques(source: &str) -> String {
    let usual = "fn terrain_height(";
    assert!(source.contains(usual));
    source.replace(usual, "fn raw_height(") + "\n" + include_str!("shaders/calanques.wgsl")
}

macro_rules! living_source {
    ($($last:literal),+) => {
        concat!(
            include_str!("shaders/noise.wgsl"),
            "\n",
            include_str!("shaders/generate.wgsl"),
            "\n",
            include_str!("shaders/faults.wgsl"),
            "\n",
            include_str!("shaders/no_city.wgsl"),
            "\n",
            include_str!("shaders/geology.wgsl"),
            "\n",
            include_str!("shaders/biomes.wgsl"),
            "\n",
            include_str!("shaders/monobiomes.wgsl"),
            "\n",
            include_str!("shaders/oceanworlds.wgsl"),
            $("\n", include_str!($last)),+
        )
    };
}

/// The materials of the living worlds, simulated relief or not: a module of their own too.
const SHADER_LIVING: &str = living_source!("shaders/no_tropic.wgsl");
/// The same for the wet tropical worlds: apart, for they would double the time the driver takes.
/// Even alone they are long to compile: each is compiled for itself (`living_source`).
const SHADER_TROPIC: &str = living_source!("shaders/rounds.wgsl", "shaders/tropicworlds.wgsl");
/// And for the deserts.
const SHADER_DRY: &str = living_source!("shaders/rounds.wgsl", "shaders/drylands.wgsl", "shaders/dryworlds.wgsl");
/// And for the arid lands.
const SHADER_ARID: &str = living_source!("shaders/rounds.wgsl", "shaders/drylands.wgsl", "shaders/aridworlds.wgsl");
/// And for the grasslands.
const SHADER_GRASS: &str = living_source!("shaders/rounds.wgsl", "shaders/drylands.wgsl", "shaders/landforms.wgsl", "shaders/grassworlds.wgsl");
/// And for the cold lands.
const SHADER_COLD: &str = living_source!("shaders/rounds.wgsl", "shaders/drylands.wgsl", "shaders/landforms.wgsl", "shaders/coldworlds.wgsl");

/// Materials of the living worlds, by `variant`: compiled when the first one comes.
type Variants = [OnceLock<wgpu::ComputePipeline>; 1 + BIOTAS.len() + 1 - TROPICAL as usize];

/// Which of them a world of this `Preset::biota` has: 0 for all but the wet tropical ones, the
/// deserts, the arid lands and the grasslands.
fn variant(biota: u32) -> usize {
    if biota < TROPICAL { 0 } else { 1 + (biota - TROPICAL) as usize }
}

fn living_source(variant: usize) -> std::borrow::Cow<'static, str> {
    if variant == 0 {
        return SHADER_LIVING.into();
    }
    // The one world it is for, known to the compiler: it leaves the others out.
    let which = "fn biota() -> i32 { return i32(g.city[5].w + 0.5); }";
    let own = match TROPICAL + variant as u32 - 1 {
        COLD.. => SHADER_COLD,
        GRASS.. => SHADER_GRASS,
        ARID.. => SHADER_ARID,
        DESERT.. => SHADER_DRY,
        _ => SHADER_TROPIC,
    };
    debug_assert!(own.contains(which));
    let source = own.replace(which, &format!("fn biota() -> i32 {{ return {}; }}", TROPICAL as usize + variant - 1));
    let ash = "vd.y * select(0.8, 0.35, liquid_emission > 0.0)";
    debug_assert!(own.contains(ash));
    let mut source = source.replace(ash, "vd.y * 0.8 * ash_left");
    if TROPICAL + variant as u32 > COLD {
        // Snow leaves the ice bare where they say; ponds and marshes only where they want them.
        for (usual, own) in [
            ("snowc *= 1.0 - shed * mix(0.85, 0.35, sheet);", "snowc *= (1.0 - shed * mix(0.85, 0.35, sheet)) * (1.0 - own_ice);"),
            ("let marsh = (1.0 - smoothstep(0.002, 0.012, e))", "let marsh = own_bog * (1.0 - smoothstep(0.002, 0.012, e))"),
            ("let bog = smoothstep(1.0, -3.0, tc)", "let bog = own_bog * smoothstep(1.0, -3.0, tc)"),
        ] {
            assert!(source.contains(usual), "{usual}");
            source = source.replace(usual, own);
        }
    }
    source.into()
}

/// The data fields of a generated planet: 6-layer textures, one layer per cube face,
/// in the WebGPU cube map layout.
pub struct PlanetTextures {
    pub resolution: u32,
    /// Raw height (r32float).
    pub height: wgpu::Texture,
    /// Shading normal xyz + elevation above the liquid (rgba16float).
    pub surface: wgpu::Texture,
    /// Linear albedo rgb + liquid mask (rgba16float).
    pub albedo: wgpu::Texture,
    /// Liquid mask, emission (rgba16float).
    pub material: wgpu::Texture,
    pub surface_cube: wgpu::TextureView,
    pub albedo_cube: wgpu::TextureView,
    pub material_cube: wgpu::TextureView,
    /// Share of each cell below the sea level (6 faces of CONVEYOR_GRID a side), from the
    /// relief at a set size: the same whatever `resolution`. Empty on worlds without ground.
    pub seas: Arc<Vec<f32>>,
}

/// Where a local detail patch sits: a square on the tangent plane at `center`, `half_tan`
/// tangent units from its centre to its edges (tan of the half-angle), `size` texels a side.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct PatchSpec {
    pub center: [f32; 3],
    pub half_tan: f32,
    pub size: u32,
}

impl PatchSpec {
    /// The patch's axes on the tangent plane (same choice as the shaders).
    pub fn axes(&self) -> ([f32; 3], [f32; 3]) {
        let c = self.center;
        let up = if c[1].abs() > 0.99 { [1.0, 0.0, 0.0] } else { [0.0, 1.0, 0.0] };
        let cr = |a: [f32; 3], b: [f32; 3]| [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
        let t1 = cr(up, c);
        let l = (t1[0] * t1[0] + t1[1] * t1[1] + t1[2] * t1[2]).sqrt().max(1e-9);
        let t1 = [t1[0] / l, t1[1] / l, t1[2] / l];
        (t1, cr(c, t1))
    }

    /// Cube resolution with the same texel size as the patch.
    pub fn equivalent_resolution(&self) -> f32 {
        self.size as f32 / self.half_tan.max(1e-4)
    }
}

/// High-resolution fields for one region of the planet, in the patch layout of [`PatchSpec`].
pub struct PatchTextures {
    pub spec: PatchSpec,
    /// Raw height (r32float, one mip).
    pub height: wgpu::Texture,
    pub surface: wgpu::Texture,
    pub albedo: wgpu::Texture,
    pub material: wgpu::Texture,
    /// 2D array views (one layer, every mip), for sampling.
    pub surface_view: wgpu::TextureView,
    pub albedo_view: wgpu::TextureView,
    pub material_view: wgpu::TextureView,
}

#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct GenUniforms {
    v: [[f32; 4]; 36],
    /// Gas giants: band boundaries and storms (see weather.rs).
    bands: [[f32; 4]; MAX_BANDS / 4 + 1],
    storms: [[f32; 4]; MAX_STORMS * 2],
    /// Rocky worlds: tectonic plates (see tectonics.rs).
    plates: [[f32; 4]; MAX_PLATES * 3],
    /// Cities (see City in preset.rs and the cities section of generate.wgsl). The last one is
    /// not about cities: the flora of a living world (Preset::biota).
    city: [[f32; 4]; 6],
    /// Simulated relief: strength, texels per face of the simulation, 1 with a sea.
    hd: [f32; 4],
}

/// Whether the crust of a world is a shell of ice: what its fractures look like. A bare moon
/// cracked all over is one too, whatever it is called (rock moons are drawn at 0.5 at most).
fn ice_shell(p: &Preset) -> bool {
    match body_class(p) {
        BodyClass::IcyBody | BodyClass::Glacial => true,
        BodyClass::Airless => p.terrain.fractures > 0.5,
        _ => false,
    }
}

impl GenUniforms {
    fn new(p: &Preset, resolution: u32, patch: Option<&PatchSpec>) -> Self {
        let mut u = Self::cube(p, resolution);
        if let Some(sp) = patch {
            let (t1, t2) = sp.axes();
            let c = sp.center;
            let l = (c[0] * c[0] + c[1] * c[1] + c[2] * c[2]).sqrt().max(1e-9);
            u.v[0][3] = sp.equivalent_resolution();
            u.v[31][0] = 1.0;
            u.v[31][1] = sp.size as f32;
            u.v[32] = [c[0] / l, c[1] / l, c[2] / l, sp.half_tan];
            u.v[33] = [t1[0], t1[1], t1[2], u.v[33][3]];
            u.v[34] = [t2[0], t2[1], t2[2], u.v[34][3]];
        }
        u
    }

    fn cube(p: &Preset, resolution: u32) -> Self {
        let t = &p.terrain;
        let l = &p.liquid;
        let c = &p.climate;
        let pal = &p.palette;
        let s0 = seed_offset(p.seed, 0);
        let s1 = seed_offset(p.seed, 1);
        let rgb = |c: crate::Rgb| {
            let [r, g, b] = c.linear();
            [r, g, b, 1.0]
        };
        let weather = Weather::new(p);
        let plates = plates(p);
        let cy = &p.city;
        let urban = !p.gas.enabled && !p.stellar.enabled && l.emission <= 0.0 && cy.coverage > 0.0;
        let city = [
            [
                if urban { cy.coverage.clamp(0.0, 1.0) } else { 0.0 },
                cy.oceans.clamp(0.0, 1.0),
                cy.layout.min(5) as f32,
                cy.scale.clamp(0.25, 4.0),
            ],
            [cy.density.clamp(0.0, 1.0), cy.greenery.clamp(0.0, 1.0), cy.lights.max(0.0), cy.monuments.clamp(0.0, 1.0)],
            {
                let mut c = rgb(cy.color);
                c[3] = cy.mega_shape.min(4) as f32;
                c
            },
            {
                let mut c = rgb(cy.color2);
                c[3] = cy.hex_grid.min(crate::preset::HEX_GRID_MAX) as f32;
                c
            },
            {
                let mut c = rgb(cy.accent);
                c[3] = cy.hex_width.clamp(*crate::preset::HEX_WIDTH_RANGE.start(), *crate::preset::HEX_WIDTH_RANGE.end());
                c
            },
            [cy.relief.clamp(0.0, 3.0), cy.pits.clamp(0.0, 1.0), cy.block_size.clamp(0.2, 3.0), p.biota() as f32],
        ];
        GenUniforms {
            hd: [p.simulation(), geology::grid(resolution) as f32, if l.level > -0.4 { 1.0 } else { 0.0 }, if body_class(p) == BodyClass::Temperate { 1.0 } else { 0.0 }],
            city,
            bands: weather.bounds,
            storms: weather.storms,
            plates: pack(&plates),
            v: [
                [s0[0], s0[1], s0[2], resolution as f32],
                [t.frequency, t.octaves.clamp(1, 16) as f32, t.lacunarity, t.gain],
                [t.warp, t.ridged, t.continents, t.displacement],
                // The finer relief of a simulated world stands out more in its shading.
                [l.level, l.depth_fade.max(1e-4), c.moisture_frequency, t.bump * (1.0 + p.simulation())],
                [c.equator_temperature, c.pole_temperature, c.lapse_rate, c.freezing],
                [s1[0], s1[1], s1[2], t.craters],
                rgb(l.shallow),
                rgb(l.deep),
                rgb(pal.beach),
                rgb(pal.lowland_dry),
                rgb(pal.lowland_wet),
                rgb(pal.highland),
                rgb(pal.rock),
                rgb(pal.snow),
                [p.gas.bands, p.gas.turbulence, if p.gas.enabled { 1.0 } else { 0.0 }, t.volcanoes],
                rgb(p.gas.colors[0]),
                rgb(p.gas.colors[1]),
                rgb(p.gas.colors[2]),
                rgb(p.gas.colors[3]),
                [l.emission, p.gas.glow, t.canyons, t.shape],
                {
                    let [r, g, b] = pal.fracture.linear();
                    [r, g, b, t.fractures]
                },
                [p.gas.contrast, p.gas.storms, p.gas.hexagon, p.gas.streaks],
                rgb(p.gas.accent),
                {
                    let [r, g, b] = p.gas.accent2.linear();
                    [r, g, b, p.gas.band_variance]
                },
                {
                    let sd = p.star.direction;
                    let len = (sd[0] * sd[0] + sd[1] * sd[1] + sd[2] * sd[2]).sqrt().max(1e-6);
                    [sd[0] / len, sd[1] / len, sd[2] / len, if c.tidal { 1.0 } else { 0.0 }]
                },
                [c.boiling, if p.stellar.enabled { 1.0 } else { 0.0 }, p.stellar.granulation, p.stellar.spots],
                // w: a river network is bound (set at generation time).
                [p.gas.storm_intensity.max(0.0), weather.count as f32, band_count(p) as f32, 0.0],
                [
                    if plates.is_empty() { 0.0 } else { t.tectonics.clamp(0.0, 1.0) },
                    plates.len() as f32,
                    pal.biomes.clamp(0.0, 1.0),
                    pal.regional.clamp(0.0, 1.0),
                ],
                rgb(pal.tropical),
                // w: structure inside the biomes.
                {
                    let [r, g, b] = pal.tundra.linear();
                    [r, g, b, pal.biome_detail.clamp(0.0, 1.0)]
                },
                rgb(pal.desert),
                [0.0, 0.0, l.open_lava.clamp(0.0, 1.0), t.chaos.clamp(0.0, 1.0)],
                [0.0; 4],
                // xyz: patch axis; w: realistic faults, 1 in rock, 2 in an ice shell.
                [0.0, 0.0, 0.0, if !p.faults() {
                    0.0
                } else if ice_shell(p) {
                    2.0
                } else {
                    1.0
                }],
                // xyz: patch axis (patch mode); w: erosion.
                [0.0, 0.0, 0.0, t.erosion.clamp(0.0, 1.0)],
                // Bioluminescence: unused xyz, strength (molten worlds glow with heat instead).
                [0.0, if p.city.coarse_pebbles { 1.0 } else { 0.0 }, p.city.glass.clamp(0.0, 1.0), if l.emission > 0.0 || urban { 0.0 } else { pal.biolum.clamp(0.0, 4.0) }],
            ],
        }
    }
}

/// What was worked out for the last few planets, by key, the latest first: the worlds of a system
/// come back in turn (picture, lit face, closer picture, editor).
struct Recent<T>(Mutex<Vec<(String, T)>>, usize);

impl<T: Clone> Recent<T> {
    fn new(kept: usize) -> Self {
        Recent(Mutex::new(Vec::new()), kept)
    }

    /// The one of this key, worked out by `make` if it is not there (None is not kept).
    fn get(&self, key: String, make: impl FnOnce() -> Option<T>) -> Option<T> {
        let mut all = self.0.lock().unwrap_or_else(|e| e.into_inner());
        if let Some(i) = all.iter().position(|(k, _)| *k == key) {
            all[..=i].rotate_right(1);
            return Some(all[0].1.clone());
        }
        // Let the oldest go before the new one takes its place in memory.
        all.truncate(self.1 - 1);
        let made = make()?;
        all.insert(0, (key, made.clone()));
        Some(made)
    }
}

/// Compiled generation pipelines. Create once, call [`Generator::generate`] as often as needed.
pub struct Generator {
    relief: wgpu::ComputePipeline,
    /// The same with calanques: compiled when the first such world comes.
    relief_calanques: OnceLock<wgpu::ComputePipeline>,
    relief_bgl: wgpu::BindGroupLayout,
    linear: wgpu::Sampler,
    /// Stand-in river texture for planets without rivers and the coarse pre-pass.
    no_rivers: wgpu::TextureView,
    /// The relief of the last planets on the coarse grid, read back.
    heights: Recent<Arc<Vec<f32>>>,
    /// River networks: textures (rivers, lakes; None: none), some 60 MB each.
    rivers: Recent<Option<(wgpu::TextureView, wgpu::TextureView)>>,
    /// River networks worked out ahead (`ready`), each until its planet is generated.
    ahead: Mutex<std::collections::HashMap<String, Option<rivers::RiverMaps>>>,
    materials: wgpu::ComputePipeline,
    downsample: wgpu::ComputePipeline,
    uniforms: wgpu::Buffer,
    nearest: wgpu::Sampler,
    /// Worlds with a simulated relief: compiled when the first one comes.
    hd: Arc<OnceLock<Hd>>,
    /// Materials of the living worlds: compiled when the first one comes.
    living: Arc<Variants>,
    /// The same for the ground view (materials_ground).
    ground: Arc<OnceLock<GroundPipes>>,
    climate: Recent<wgpu::TextureView>,
    /// Where the seas lie (PlanetTextures::seas).
    seas: Recent<Arc<Vec<f32>>>,
    /// The simulation of the last such planet, its key and textures.
    simulated: Mutex<Option<(String, geology::SimTextures)>>,
}

/// Passes of the worlds with a simulated relief (geology.wgsl).
struct Hd {
    geology: Geology,
    /// The relief before erosion.
    base: wgpu::ComputePipeline,
    /// The same with calanques: compiled when the first such world comes.
    base_calanques: OnceLock<wgpu::ComputePipeline>,
    relief: wgpu::ComputePipeline,
    relief_calanques: OnceLock<wgpu::ComputePipeline>,
    materials: wgpu::ComputePipeline,
}

impl Hd {
    fn new(device: &wgpu::Device) -> Self {
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("planetgen geology"),
            source: wgpu::ShaderSource::Wgsl(SHADER_HD.into()),
        });
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty, count: None };
        let uniform = || wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None };
        let tex = |filterable, view_dimension| wgpu::BindingType::Texture {
            sample_type: wgpu::TextureSampleType::Float { filterable },
            view_dimension,
            multisampled: false,
        };
        let out = |format| wgpu::BindingType::StorageTexture {
            access: wgpu::StorageTextureAccess::WriteOnly,
            format,
            view_dimension: wgpu::TextureViewDimension::D2Array,
        };
        let cube = || tex(true, wgpu::TextureViewDimension::Cube);
        let filtering = || wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering);
        let pipeline = |name: &str, entries: &[wgpu::BindGroupLayoutEntry]| {
            let bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some(name), entries });
            let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
                label: Some(name),
                bind_group_layouts: &[Some(&bgl)],
                ..Default::default()
            });
            crate::pipelines::compute(device, name, SHADER_HD, &module, Some(&layout), name)
        };
        // Each takes seconds to compile the first time: all at once, on as many threads.
        std::thread::scope(|s| {
            let geology = s.spawn(|| Geology::new(device));
            let base = s.spawn(|| pipeline("base_hd", &[
                entry(0, uniform()),
                entry(7, cube()),
                entry(8, filtering()),
                entry(9, cube()),
                entry(12, out(wgpu::TextureFormat::Rg32Float)),
            ]));
            let relief = s.spawn(|| pipeline("relief_hd", &[
                entry(0, uniform()),
                entry(1, out(wgpu::TextureFormat::R32Float)),
                entry(7, cube()),
                entry(8, filtering()),
                entry(9, cube()),
                entry(10, cube()),
                entry(11, cube()),
            ]));
            let materials = pipeline("materials_hd", &[
                entry(0, uniform()),
                entry(2, tex(false, wgpu::TextureViewDimension::D2Array)),
                entry(3, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::NonFiltering)),
                entry(4, out(wgpu::TextureFormat::Rgba16Float)),
                entry(5, out(wgpu::TextureFormat::Rgba16Float)),
                entry(6, out(wgpu::TextureFormat::Rgba16Float)),
                entry(8, filtering()),
                entry(10, cube()),
                entry(11, cube()),
            ]);
            Hd {
                geology: geology.join().expect("erosion pipelines"),
                base: base.join().expect("base pipeline"),
                base_calanques: OnceLock::new(),
                relief_calanques: OnceLock::new(),
                relief: relief.join().expect("relief pipeline"),
                materials,
            }
        })
    }

    /// The relief before erosion, for a world of this `Preset::biota`.
    fn base(&self, device: &wgpu::Device, biota: u32) -> &wgpu::ComputePipeline {
        if biota != PROVENCE {
            return &self.base;
        }
        self.base_calanques.get_or_init(|| relief_calanques(device, "calanques", "base_hd", &with_calanques(SHADER_HD), &self.base.get_bind_group_layout(0)))
    }

    /// The relief after it, likewise.
    fn relief(&self, device: &wgpu::Device, biota: u32) -> &wgpu::ComputePipeline {
        if biota != PROVENCE {
            return &self.relief;
        }
        self.relief_calanques.get_or_init(|| relief_calanques(device, "calanques", "relief_hd", &with_calanques(SHADER_HD), &self.relief.get_bind_group_layout(0)))
    }
}

/// A relief pass of the world with calanques; `kind` tells its shader from others on disk.
fn relief_calanques(device: &wgpu::Device, kind: &str, entry_point: &str, source: &str, bgl: &wgpu::BindGroupLayout) -> wgpu::ComputePipeline {
    let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("planetgen calanques"), source: wgpu::ShaderSource::Wgsl(source.into()) });
    let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("calanques"), bind_group_layouts: &[Some(bgl)], ..Default::default() });
    crate::pipelines::compute(device, &format!("{kind}-{entry_point}"), source, &module, Some(&layout), entry_point)
}

impl Generator {
    pub fn new(device: &wgpu::Device) -> Self {
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("planetgen generate"),
            source: wgpu::ShaderSource::Wgsl(SHADER.into()),
        });
        // The materials pass reads r32float heights, which are not filterable: auto layout
        // would assume they are, so that layout is spelled out.
        let storage = |binding, format| wgpu::BindGroupLayoutEntry {
            binding,
            visibility: wgpu::ShaderStages::COMPUTE,
            ty: wgpu::BindingType::StorageTexture {
                access: wgpu::StorageTextureAccess::WriteOnly,
                format,
                view_dimension: wgpu::TextureViewDimension::D2Array,
            },
            count: None,
        };
        let materials_bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("materials"),
            entries: &[
                wgpu::BindGroupLayoutEntry {
                    binding: 0,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Uniform,
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 2,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Texture {
                        sample_type: wgpu::TextureSampleType::Float { filterable: false },
                        view_dimension: wgpu::TextureViewDimension::D2Array,
                        multisampled: false,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 3,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Sampler(wgpu::SamplerBindingType::NonFiltering),
                    count: None,
                },
                storage(4, wgpu::TextureFormat::Rgba16Float),
                storage(5, wgpu::TextureFormat::Rgba16Float),
                storage(6, wgpu::TextureFormat::Rgba16Float),
            ],
        });
        // The relief pass reads the river network: a filterable cube texture and its sampler.
        let relief_bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
            label: Some("relief"),
            entries: &[
                wgpu::BindGroupLayoutEntry {
                    binding: 0,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Buffer {
                        ty: wgpu::BufferBindingType::Uniform,
                        has_dynamic_offset: false,
                        min_binding_size: None,
                    },
                    count: None,
                },
                storage(1, wgpu::TextureFormat::R32Float),
                wgpu::BindGroupLayoutEntry {
                    binding: 7,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Texture {
                        sample_type: wgpu::TextureSampleType::Float { filterable: true },
                        view_dimension: wgpu::TextureViewDimension::Cube,
                        multisampled: false,
                    },
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 8,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering),
                    count: None,
                },
                wgpu::BindGroupLayoutEntry {
                    binding: 9,
                    visibility: wgpu::ShaderStages::COMPUTE,
                    ty: wgpu::BindingType::Texture {
                        sample_type: wgpu::TextureSampleType::Float { filterable: true },
                        view_dimension: wgpu::TextureViewDimension::Cube,
                        multisampled: false,
                    },
                    count: None,
                },
            ],
        });
        let relief_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("relief"),
            bind_group_layouts: &[Some(&relief_bgl)],
            ..Default::default()
        });
        let materials_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("materials"),
            bind_group_layouts: &[Some(&materials_bgl)],
            ..Default::default()
        });
        let uniforms = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("planetgen gen uniforms"),
            size: std::mem::size_of::<GenUniforms>() as u64,
            usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        let nearest = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("planetgen nearest"),
            ..Default::default()
        });
        let down = include_str!("shaders/downsample.wgsl");
        let down_module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("planetgen downsample"),
            source: wgpu::ShaderSource::Wgsl(down.into()),
        });
        let (relief, materials, downsample) = std::thread::scope(|s| {
            let relief = s.spawn(|| crate::pipelines::compute(device, "relief_main", SHADER, &module, Some(&relief_layout), "relief_main"));
            let materials = s.spawn(|| crate::pipelines::compute(device, "materials_main", SHADER, &module, Some(&materials_layout), "materials_main"));
            let downsample = crate::pipelines::compute(device, "downsample", down, &down_module, None, "main");
            (relief.join().expect("relief pipeline"), materials.join().expect("materials pipeline"), downsample)
        });
        let linear = device.create_sampler(&wgpu::SamplerDescriptor {
            label: Some("planetgen rivers"),
            mag_filter: wgpu::FilterMode::Linear,
            min_filter: wgpu::FilterMode::Linear,
            ..Default::default()
        });
        let no_rivers = river_texture(device, 1).create_view(&wgpu::TextureViewDescriptor {
            dimension: Some(wgpu::TextureViewDimension::Cube),
            ..Default::default()
        });
        Generator {
            downsample,
            relief,
            relief_calanques: OnceLock::new(),
            relief_bgl,
            linear,
            no_rivers,
            heights: Recent::new(2),
            rivers: Recent::new(4),
            ahead: Default::default(),
            materials,
            uniforms,
            nearest,
            hd: Arc::new(OnceLock::new()),
            living: Arc::new(std::array::from_fn(|_| OnceLock::new())),
            ground: Arc::new(OnceLock::new()),
            climate: Recent::new(16),
            seas: Recent::new(16),
            simulated: Mutex::new(None),
        }
    }

    /// Compiles the passes of the simulated worlds in the background, so that the first one
    /// does not have to wait for them (seconds, the first time on a machine).
    pub fn prepare(&self, device: &wgpu::Device) {
        let (hd, dev) = (self.hd.clone(), device.clone());
        std::thread::spawn(move || {
            hd.get_or_init(|| Hd::new(&dev));
        });
        let (living, dev) = (self.living.clone(), device.clone());
        std::thread::spawn(move || {
            // The first one serves all worlds but the wet tropical ones.
            for (v, pipeline) in living.iter().enumerate() {
                pipeline.get_or_init(|| living_pipeline(&dev, "materials_living", v));
            }
        });
    }

    /// Compiles now whatever `presets` need and works out their rivers, all at once: none of
    /// them then waits long in `generate`.
    pub fn ready(&self, device: &wgpu::Device, queue: &wgpu::Queue, presets: &[&Preset]) {
        let mut living: Vec<usize> = presets.iter().filter(|p| p.is_living()).map(|p| variant(p.biota())).collect();
        living.sort_unstable();
        living.dedup();
        std::thread::scope(|s| {
            if presets.iter().any(|p| p.simulation() > 0.0) {
                s.spawn(|| self.hd(device));
            }
            for v in living {
                s.spawn(move || self.living[v].get_or_init(|| living_pipeline(device, "materials_living", v)));
            }
            let mut asked = std::collections::HashSet::new();
            for p in presets.iter().filter(|p| rivers::has_rivers(p)) {
                let key = rivers::key(p);
                if !asked.insert(key.clone()) {
                    continue;
                }
                // The heights one after the other (they share their uniforms), then a thread each.
                if let Some(h) = self.coarse_heights(device, queue, p) {
                    s.spawn(move || {
                        let map = rivers::river_field(p, &h);
                        self.ahead.lock().unwrap_or_else(|e| e.into_inner()).insert(key, map);
                    });
                }
            }
        });
    }

    /// The relief pass of a world of this `Preset::biota`.
    fn relief(&self, device: &wgpu::Device, biota: u32) -> &wgpu::ComputePipeline {
        if biota != PROVENCE {
            return &self.relief;
        }
        self.relief_calanques.get_or_init(|| relief_calanques(device, "calanques", "relief_main", &with_calanques(SHADER), &self.relief_bgl))
    }

    fn hd(&self, device: &wgpu::Device) -> &Hd {
        self.hd.get_or_init(|| Hd::new(device))
    }

    /// The simulated relief of `preset` (None: it has none), cached: detail patches, colours
    /// and resolutions of the same relief reuse it.
    fn simulation(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset, grid: u32, rivers: (&wgpu::TextureView, &wgpu::TextureView), river_on: f32) -> Option<geology::SimTextures> {
        if preset.simulation() <= 0.0 {
            return None;
        }
        let key = geology::key(preset, grid);
        let mut cache = self.simulated.lock().unwrap_or_else(|e| e.into_inner());
        if let Some((k, s)) = cache.as_ref() {
            if *k == key {
                return Some(s.clone());
            }
        }
        // Let the old one go before the new one takes its place in memory.
        *cache = None;
        let hd = self.hd(device);
        let base = hd.base(device, preset.biota());
        // The relief before erosion, on each of the simulation's grids.
        let relief = |view: &wgpu::TextureView, n: u32| {
            let mut u = GenUniforms::new(preset, n, None);
            u.v[26][3] = river_on;
            queue.write_buffer(&self.uniforms, 0, bytemuck::bytes_of(&u));
            let bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: Some("relief to erode"),
                layout: &base.get_bind_group_layout(0),
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: self.uniforms.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 7, resource: wgpu::BindingResource::TextureView(rivers.0) },
                    wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                    wgpu::BindGroupEntry { binding: 9, resource: wgpu::BindingResource::TextureView(rivers.1) },
                    wgpu::BindGroupEntry { binding: 12, resource: wgpu::BindingResource::TextureView(view) },
                ],
            });
            let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("relief to erode") });
            {
                let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("relief to erode"), timestamp_writes: None });
                pass.set_pipeline(base);
                pass.set_bind_group(0, &bg, &[]);
                pass.dispatch_workgroups(n.div_ceil(8), n.div_ceil(8), 6);
            }
            queue.submit([enc.finish()]);
        };
        let s = hd.geology.run(device, queue, preset, grid, relief);
        *cache = Some((key, s.clone()));
        Some(s)
    }

    /// The climate of `preset` (None: not a living world), cached like its rivers.
    fn climate(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> Option<wgpu::TextureView> {
        if !preset.is_living() {
            return None;
        }
        self.climate_of_ground(device, queue, preset)
    }

    /// The same for the ground view, which a few more worlds have.
    fn climate_of_ground(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> Option<wgpu::TextureView> {
        if !preset.has_living_ground() {
            return None;
        }
        self.climate.get(climate::key(preset), || {
            let heights = self.coarse_heights(device, queue, preset)?;
            Some(upload_cube(device, queue, &climate::climate_field(preset, &heights), climate::RES))
        })
    }

    /// Where the seas of `preset` lie, cached like its rivers (see PlanetTextures::seas).
    fn seas(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> Arc<Vec<f32>> {
        if preset.gas.enabled || preset.stellar.enabled {
            return Default::default();
        }
        let key = format!("{} {}", rivers::key(preset), preset.liquid.level);
        let make = || {
            let height = self.coarse_heights(device, queue, preset)?;
            let (n, m) = (rivers::COARSE as usize, crate::conveyor::CONVEYOR_GRID as usize);
            let r = n / m;
            let mut v = vec![0.0f32; 6 * m * m];
            for (i, &h) in height.iter().enumerate() {
                if h < preset.liquid.level {
                    let (f, j, i) = (i / (n * n), i / n % n, i % n);
                    v[(f * m + j / r) * m + i / r] += 1.0 / (r * r) as f32;
                }
            }
            Some(Arc::new(v))
        };
        self.seas.get(key, make).unwrap_or_default()
    }

    fn relief_bindings(&self, device: &wgpu::Device, height: &wgpu::TextureView, rivers: (&wgpu::TextureView, &wgpu::TextureView)) -> wgpu::BindGroup {
        device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("relief"),
            layout: &self.relief_bgl,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: self.uniforms.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(height) },
                wgpu::BindGroupEntry { binding: 7, resource: wgpu::BindingResource::TextureView(rivers.0) },
                wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                wgpu::BindGroupEntry { binding: 9, resource: wgpu::BindingResource::TextureView(rivers.1) },
            ],
        })
    }

    /// Generates all fields at `resolution` texels per cube face and submits the work.
    pub fn generate(
        &self,
        device: &wgpu::Device,
        queue: &wgpu::Queue,
        preset: &Preset,
        resolution: u32,
    ) -> PlanetTextures {
        let resolution = resolution.clamp(16, 8192);
        let (rv, on) = self.river_network(device, queue, preset);
        let mut u = GenUniforms::new(preset, resolution, None);
        u.v[26][3] = if on { 1.0 } else { 0.0 };
        let sim = self.simulation(device, queue, preset, geology::grid(resolution), (&rv.0, &rv.1), u.v[26][3]);
        let air = self.climate(device, queue, preset);
        let f = self.build(device, queue, u, resolution, 6, (&rv.0, &rv.1), sim.as_ref(), air.as_ref());
        let cube = |t: &wgpu::Texture| {
            t.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::Cube),
                ..Default::default()
            })
        };
        PlanetTextures {
            seas: self.seas(device, queue, preset),
            resolution,
            surface_cube: cube(&f.surface),
            albedo_cube: cube(&f.albedo),
            material_cube: cube(&f.material),
            height: f.height,
            surface: f.surface,
            albedo: f.albedo,
            material: f.material,
        }
    }

    /// Generates the fields of one region at high resolution: the same planet (same
    /// heights and colours where both exist), with every detail the finer texels can hold.
    pub fn generate_patch(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset, spec: PatchSpec) -> PatchTextures {
        let mut job = self.start_patch(device, queue, preset, spec);
        loop {
            if let Some(p) = self.advance_patch(device, queue, &mut job, u32::MAX) {
                return p;
            }
        }
    }

    /// Starts generating a patch a band of rows at a time (see advance_patch), so that an
    /// interactive view keeps drawing frames meanwhile.
    pub fn start_patch(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset, spec: PatchSpec) -> PatchJob {
        self.patch_job(device, queue, preset, spec, false)
    }

    /// Starts a patch for the ground view of a living world: in `surface` what the ground is
    /// made of (woods, grass, sand, rock), in `material` water, snow, water balance and
    /// temperature (materials_ground in biomes.wgsl).
    pub fn start_ground_patch(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset, spec: PatchSpec) -> PatchJob {
        self.patch_job(device, queue, preset, spec, true)
    }

    fn ground_shared(&self) -> GroundShared {
        GroundShared { pipes: self.ground.clone(), hd: self.hd.clone(), relief_bgl: self.relief_bgl.clone(), materials: self.materials.clone() }
    }

    /// The work that compiles what `start_ground_patch` needs for `preset`, for a thread of its
    /// own: seconds, the first time on a machine.
    pub fn ground_preparation(&self, device: &wgpu::Device, preset: &Preset) -> impl FnOnce() + Send + 'static {
        let (shared, device, biota, simulated, bare) = (self.ground_shared(), device.clone(), preset.biota(), preset.simulation() > 0.0, preset.has_bare_ground());
        move || {
            if bare { shared.bare_passes(&device, simulated) } else { shared.passes(&device, biota, simulated) };
        }
    }

    fn patch_job(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset, spec: PatchSpec, ground: bool) -> PatchJob {
        let spec = PatchSpec { size: spec.size.clamp(64, 8192), half_tan: spec.half_tan.clamp(1e-4, 4.0), ..spec };
        let (rv, on) = self.river_network(device, queue, preset);
        let mut u = GenUniforms::new(preset, spec.size, Some(&spec));
        u.v[26][3] = if on { 1.0 } else { 0.0 };
        // The grid of the planet around it, whatever the patch's own size.
        u.hd[1] = geology::RESOLUTION as f32;
        let bare = ground && preset.has_bare_ground();
        if bare {
            // (Free in all its passes but that one, `bare_make`.)
            u.v[8][3] = f32::from(u8::from(body_class(preset) == BodyClass::Arid && preset.atmosphere.enabled));
        }
        let sim = self.simulation(device, queue, preset, geology::RESOLUTION, (&rv.0, &rv.1), u.v[26][3]);
        let air = if ground { self.climate_of_ground(device, queue, preset) } else { self.climate(device, queue, preset) };
        let mut job = self.begin(device, u, spec.size, 1, (&rv.0, &rv.1), sim.as_ref(), air.as_ref());
        if ground && air.is_some() || bare {
            let shared = self.ground_shared();
            (job.materials, job.relief) = if bare { shared.bare_passes(device, sim.is_some()) } else { shared.passes(device, preset.biota(), sim.is_some()) };
            let pipes = shared.pipes(device);
            // Thirty metres on the Earth, in texels; hardly four where the rock itself is modelled.
            let rocky = preset.biota() == PROVENCE;
            let texel = 2.0 * spec.half_tan / spec.size as f32;
            let sigma = if rocky { (6.0e-7 / texel).max(1.3) } else { 4.4e-6 / texel };
            if rocky {
                job.smooth = carving(device, queue, &pipes.carve, &job.fields.height, preset, &spec, &u);
            }
            if sigma > 0.5 {
                job.smooth.extend(smoothing(device, queue, &pipes.smooth, &job.fields.height, sigma).map(|bg| (pipes.smooth.clone(), bg)));
            }
        }
        PatchJob { spec, job }
    }

    /// Generates up to `rows` more rows of the patch (the cheap relief eight times as many),
    /// and submits them. Returns the patch once it is complete.
    pub fn advance_patch(&self, device: &wgpu::Device, queue: &wgpu::Queue, job: &mut PatchJob, rows: u32) -> Option<PatchTextures> {
        if !self.advance(device, queue, &mut job.job, rows) {
            return None;
        }
        let f = &job.job.fields;
        let arr = |t: &wgpu::Texture| {
            t.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::D2Array),
                ..Default::default()
            })
        };
        Some(PatchTextures {
            spec: job.spec,
            height: f.height.clone(),
            surface_view: arr(&f.surface),
            albedo_view: arr(&f.albedo),
            material_view: arr(&f.material),
            surface: f.surface.clone(),
            albedo: f.albedo.clone(),
            material: f.material.clone(),
        })
    }

    /// The river network of `preset` (cached: patches of the same planet reuse it): river and
    /// lake textures, and whether there is one.
    fn river_network(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> ((wgpu::TextureView, wgpu::TextureView), bool) {
        let none = (self.no_rivers.clone(), self.no_rivers.clone());
        if !rivers::has_rivers(preset) {
            return (none, false);
        }
        let key = rivers::key(preset);
        let make = || {
            let ahead = self.ahead.lock().unwrap_or_else(|e| e.into_inner()).remove(&key);
            let maps = ahead.unwrap_or_else(|| self.coarse_heights(device, queue, preset).and_then(|h| rivers::river_field(preset, &h)));
            Some(maps.map(|m| (upload_cube(device, queue, &m.rivers, rivers::FINE), upload_cube(device, queue, &m.lakes, rivers::LAKE_RES))))
        };
        match self.rivers.get(key.clone(), make).flatten() {
            Some(v) => (v, true),
            None => (none, false),
        }
    }

    /// The relief without rivers on the coarse drainage grid, read back to the CPU.
    fn coarse_heights(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> Option<Arc<Vec<f32>>> {
        self.heights.get(rivers::key(preset), || self.read_heights(device, queue, preset).map(Arc::new))
    }

    fn read_heights(&self, device: &wgpu::Device, queue: &wgpu::Queue, preset: &Preset) -> Option<Vec<f32>> {
        let n = rivers::COARSE;
        queue.write_buffer(&self.uniforms, 0, bytemuck::bytes_of(&GenUniforms::new(preset, n, None)));
        let height = device.create_texture(&wgpu::TextureDescriptor {
            label: Some("coarse height"),
            size: wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 6 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: wgpu::TextureFormat::R32Float,
            usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
            view_formats: &[],
        });
        let view = height.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() });
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("coarse relief"),
            layout: &self.relief_bgl,
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: self.uniforms.as_entire_binding() },
                wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&view) },
                wgpu::BindGroupEntry { binding: 7, resource: wgpu::BindingResource::TextureView(&self.no_rivers) },
                wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                wgpu::BindGroupEntry { binding: 9, resource: wgpu::BindingResource::TextureView(&self.no_rivers) },
            ],
        });
        let bytes = (n * n * 4 * 6) as u64;
        let buf = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("coarse height readback"),
            size: bytes,
            usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
            mapped_at_creation: false,
        });
        let mut enc = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("coarse relief") });
        {
            let mut pass = enc.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("coarse relief"), timestamp_writes: None });
            pass.set_pipeline(self.relief(device, preset.biota()));
            pass.set_bind_group(0, &bg, &[]);
            pass.dispatch_workgroups(n.div_ceil(8), n.div_ceil(8), 6);
        }
        enc.copy_texture_to_buffer(
            wgpu::TexelCopyTextureInfo { texture: &height, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
            wgpu::TexelCopyBufferInfo { buffer: &buf, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(n * 4), rows_per_image: Some(n) } },
            wgpu::Extent3d { width: n, height: n, depth_or_array_layers: 6 },
        );
        crate::turns::submit(queue, enc.finish());
        let slice = buf.slice(..);
        let (tx, rx) = std::sync::mpsc::channel();
        slice.map_async(wgpu::MapMode::Read, move |r| {
            let _ = tx.send(r);
        });
        let _ = device.poll(wgpu::PollType::wait_indefinitely());
        rx.recv().ok()?.ok()?;
        let out = bytemuck::cast_slice::<u8, f32>(&slice.get_mapped_range().ok()?[..]).to_vec();
        buf.unmap();
        Some(out)
    }

    /// Runs the relief, materials and mip passes over `layers` square layers of `size` texels.
    fn build(&self, device: &wgpu::Device, queue: &wgpu::Queue, uniforms: GenUniforms, size: u32, layers: u32, rivers: (&wgpu::TextureView, &wgpu::TextureView), sim: Option<&geology::SimTextures>, air: Option<&wgpu::TextureView>) -> Fields {
        let mut job = self.begin(device, uniforms, size, layers, rivers, sim, air);
        while !self.advance(device, queue, &mut job, u32::MAX) {}
        job.fields
    }

    /// Allocates the fields of a generation and its bindings; nothing is computed yet.
    fn begin(&self, device: &wgpu::Device, uniforms: GenUniforms, size: u32, layers: u32, rivers: (&wgpu::TextureView, &wgpu::TextureView), sim: Option<&geology::SimTextures>, air: Option<&wgpu::TextureView>) -> Job {
        let mips = size.ilog2() + 1;
        let field = |label: &str, format: wgpu::TextureFormat, mip_level_count: u32| {
            device.create_texture(&wgpu::TextureDescriptor {
                label: Some(label),
                size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: layers },
                mip_level_count,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format,
                usage: wgpu::TextureUsages::STORAGE_BINDING
                    | wgpu::TextureUsages::TEXTURE_BINDING
                    | wgpu::TextureUsages::COPY_SRC,
                view_formats: &[],
            })
        };
        let height = field("planet height", wgpu::TextureFormat::R32Float, 1);
        let surface = field("planet surface", wgpu::TextureFormat::Rgba16Float, mips);
        let albedo = field("planet albedo", wgpu::TextureFormat::Rgba16Float, mips);
        let material = field("planet material", wgpu::TextureFormat::Rgba16Float, mips);

        // Array views of one mip level, for the compute passes.
        let level = |t: &wgpu::Texture, mip: u32| {
            t.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::D2Array),
                base_mip_level: mip,
                mip_level_count: Some(1),
                ..Default::default()
            })
        };
        let view = |v| wgpu::BindingResource::TextureView(v);
        let (h, su, al, ma) = (level(&height, 0), level(&surface, 0), level(&albedo, 0), level(&material, 0));
        let mut mat_entries = vec![
            wgpu::BindGroupEntry { binding: 0, resource: self.uniforms.as_entire_binding() },
            wgpu::BindGroupEntry { binding: 2, resource: view(&h) },
            wgpu::BindGroupEntry { binding: 3, resource: wgpu::BindingResource::Sampler(&self.nearest) },
            wgpu::BindGroupEntry { binding: 4, resource: view(&su) },
            wgpu::BindGroupEntry { binding: 5, resource: view(&al) },
            wgpu::BindGroupEntry { binding: 6, resource: view(&ma) },
        ];
        let (relief, mut materials, relief_bg);
        if let Some(sim) = sim {
            let hd = self.hd(device);
            (relief, materials) = (hd.relief(device, uniforms.city[5][3] as u32).clone(), hd.materials.clone());
            relief_bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: Some("relief hd"),
                layout: &relief.get_bind_group_layout(0),
                entries: &[
                    wgpu::BindGroupEntry { binding: 0, resource: self.uniforms.as_entire_binding() },
                    wgpu::BindGroupEntry { binding: 1, resource: view(&h) },
                    wgpu::BindGroupEntry { binding: 7, resource: view(rivers.0) },
                    wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                    wgpu::BindGroupEntry { binding: 9, resource: view(rivers.1) },
                    wgpu::BindGroupEntry { binding: 10, resource: view(&sim.sim) },
                    wgpu::BindGroupEntry { binding: 11, resource: view(&sim.slope) },
                ],
            });
            mat_entries.extend([
                wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                wgpu::BindGroupEntry { binding: 10, resource: view(&sim.sim) },
                wgpu::BindGroupEntry { binding: 11, resource: view(&sim.slope) },
            ]);
        } else {
            (relief, materials) = (self.relief(device, uniforms.city[5][3] as u32).clone(), self.materials.clone());
            relief_bg = self.relief_bindings(device, &h, rivers);
        }
        if let Some(air) = air {
            let v = variant(uniforms.city[5][3] as u32);
            materials = self.living[v].get_or_init(|| living_pipeline(device, "materials_living", v)).clone();
            mat_entries.truncate(6);
            // Without a simulated relief its texture reads as nothing.
            let (s, g) = sim.map_or((&self.no_rivers, &self.no_rivers), |s| (&s.sim, &s.slope));
            mat_entries.extend([
                wgpu::BindGroupEntry { binding: 7, resource: view(rivers.0) },
                wgpu::BindGroupEntry { binding: 8, resource: wgpu::BindingResource::Sampler(&self.linear) },
                wgpu::BindGroupEntry { binding: 9, resource: view(rivers.1) },
                wgpu::BindGroupEntry { binding: 10, resource: view(s) },
                wgpu::BindGroupEntry { binding: 11, resource: view(g) },
                wgpu::BindGroupEntry { binding: 13, resource: view(air) },
            ]);
        }
        let materials_bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("materials"),
            layout: &materials.get_bind_group_layout(0),
            entries: &mat_entries,
        });

        Job {
            uniforms,
            size,
            layers,
            relief,
            materials,
            relief_bg,
            materials_bg,
            relief_done: 0,
            materials_done: 0,
            smooth: Vec::new(),
            fields: Fields { height, surface, albedo, material },
        }
    }

    /// Computes the next band of a generation, up to `rows` rows of materials (eight times
    /// as many of the cheap relief), and submits it; with u32::MAX, all that is left at once.
    /// Returns true once the fields are complete, mip chains included.
    fn advance(&self, device: &wgpu::Device, queue: &wgpu::Queue, job: &mut Job, rows: u32) -> bool {
        let size = job.size;
        let layers = job.layers;
        let groups = size.div_ceil(8);
        // Bands of whole workgroups.
        let band = |done: u32, r: u32| (r.max(8) / 8 * 8).min(size - done);
        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("generate") });
        // The uniforms of this generation, with the band's first row: rewritten for each band,
        // since other generations may have used the buffer in between.
        let uniforms = job.uniforms;
        let write = |row: u32| {
            let mut u = uniforms;
            u.v[35][0] = row as f32;
            queue.write_buffer(&self.uniforms, 0, bytemuck::bytes_of(&u));
        };
        let smooth = |encoder: &mut wgpu::CommandEncoder, job: &mut Job| {
            for (pipeline, bg) in job.smooth.drain(..) {
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("smooth"), timestamp_writes: None });
                pass.set_pipeline(&pipeline);
                pass.set_bind_group(0, &bg, &[]);
                pass.dispatch_workgroups(groups, groups, 1);
            }
        };
        if rows >= size && job.relief_done == 0 && job.materials_done == 0 {
            // All at once, in one submission.
            write(0);
            {
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("relief"), timestamp_writes: None });
                pass.set_pipeline(&job.relief);
                pass.set_bind_group(0, &job.relief_bg, &[]);
                pass.dispatch_workgroups(groups, groups, layers);
            }
            smooth(&mut encoder, job);
            {
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("materials"), timestamp_writes: None });
                pass.set_pipeline(&job.materials);
                pass.set_bind_group(0, &job.materials_bg, &[]);
                pass.dispatch_workgroups(groups, groups, layers);
            }
            job.relief_done = size;
            job.materials_done = size;
        } else if job.relief_done < size {
            let n = band(job.relief_done, rows.saturating_mul(8));
            write(job.relief_done);
            {
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("relief"), timestamp_writes: None });
                pass.set_pipeline(&job.relief);
                pass.set_bind_group(0, &job.relief_bg, &[]);
                pass.dispatch_workgroups(groups, n.div_ceil(8), layers);
            }
            job.relief_done += n;
            queue.submit([encoder.finish()]);
            return false;
        } else {
            let n = band(job.materials_done, rows);
            write(job.materials_done);
            smooth(&mut encoder, job);
            {
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("materials"), timestamp_writes: None });
                pass.set_pipeline(&job.materials);
                pass.set_bind_group(0, &job.materials_bg, &[]);
                pass.dispatch_workgroups(groups, n.div_ceil(8), layers);
            }
            job.materials_done += n;
            if job.materials_done < size {
                queue.submit([encoder.finish()]);
                return false;
            }
        }
        let mips = size.ilog2() + 1;
        let level = |t: &wgpu::Texture, mip: u32| {
            t.create_view(&wgpu::TextureViewDescriptor {
                dimension: Some(wgpu::TextureViewDimension::D2Array),
                base_mip_level: mip,
                mip_level_count: Some(1),
                ..Default::default()
            })
        };
        let f = &job.fields;
        // Mip chains, so that distant views are filtered instead of sparkling.
        for tex in [&f.surface, &f.albedo, &f.material] {
            for mip in 1..mips {
                let sz = (size >> mip).max(1);
                let bg = device.create_bind_group(&wgpu::BindGroupDescriptor {
                    label: Some("downsample"),
                    layout: &self.downsample.get_bind_group_layout(0),
                    entries: &[
                        wgpu::BindGroupEntry { binding: 0, resource: wgpu::BindingResource::TextureView(&level(tex, mip - 1)) },
                        wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&level(tex, mip)) },
                    ],
                });
                let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("downsample"), timestamp_writes: None });
                pass.set_pipeline(&self.downsample);
                pass.set_bind_group(0, &bg, &[]);
                let gs = sz.div_ceil(8);
                pass.dispatch_workgroups(gs, gs, layers);
            }
        }
        queue.submit([encoder.finish()]);
        true
    }
}

/// A generation under way (see Generator::begin and advance).
struct Job {
    uniforms: GenUniforms,
    size: u32,
    layers: u32,
    relief: wgpu::ComputePipeline,
    materials: wgpu::ComputePipeline,
    relief_bg: wgpu::BindGroup,
    materials_bg: wgpu::BindGroup,
    relief_done: u32,
    materials_done: u32,
    /// Smooths the relief before the materials read it (ground view).
    smooth: Vec<(wgpu::ComputePipeline, wgpu::BindGroup)>,
    fields: Fields,
}

/// A detail patch being generated a band of rows at a time.
pub struct PatchJob {
    pub spec: PatchSpec,
    job: Job,
}

struct Fields {
    height: wgpu::Texture,
    surface: wgpu::Texture,
    albedo: wgpu::Texture,
    material: wgpu::Texture,
}

/// A cube texture holding rgba f16 data (6 layers of size x size).
fn upload_cube(device: &wgpu::Device, queue: &wgpu::Queue, data: &[u16], size: u32) -> wgpu::TextureView {
    let tex = river_texture(device, size);
    queue.write_texture(
        wgpu::TexelCopyTextureInfo { texture: &tex, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
        bytemuck::cast_slice(data),
        wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(size * 8), rows_per_image: Some(size) },
        wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 6 },
    );
    tex.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::Cube), ..Default::default() })
}

/// The passes of the ground view's patches: those of the living worlds, reading the coarse
/// fields in full precision (exact.wgsl).
struct GroundPipes {
    relief: wgpu::ComputePipeline,
    /// Both reliefs with calanques, without a simulation and with.
    calanques: [OnceLock<wgpu::ComputePipeline>; 2],
    relief_hd: wgpu::ComputePipeline,
    materials: Variants,
    /// The worlds without a living ground: smooth relief, simulated one.
    bare: [OnceLock<wgpu::ComputePipeline>; 2],
    smooth: wgpu::ComputePipeline,
    carve: wgpu::ComputePipeline,
}

/// What the passes of the ground view are made from, shared between threads.
struct GroundShared {
    pipes: Arc<OnceLock<GroundPipes>>,
    hd: Arc<OnceLock<Hd>>,
    relief_bgl: wgpu::BindGroupLayout,
    /// The usual materials pass, whose bindings the one of the bare worlds has.
    materials: wgpu::ComputePipeline,
}

impl GroundShared {
    /// Materials and relief for a world without a living ground.
    fn bare_passes(&self, device: &wgpu::Device, simulated: bool) -> (wgpu::ComputePipeline, wgpu::ComputePipeline) {
        let pipes = self.pipes(device);
        let make = || {
            let (entry_point, source, like) = if simulated { ("materials_hd", SHADER_HD, &self.hd(device).materials) } else { ("materials_main", SHADER, &self.materials) };
            let source = bare(source);
            let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("planetgen bare ground"), source: wgpu::ShaderSource::Wgsl(source.as_str().into()) });
            let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("bare ground"), bind_group_layouts: &[Some(&like.get_bind_group_layout(0))], ..Default::default() });
            crate::pipelines::compute(device, &format!("ground-bare-{entry_point}"), &source, &module, Some(&layout), entry_point)
        };
        (pipes.bare[simulated as usize].get_or_init(make).clone(), if simulated { &pipes.relief_hd } else { &pipes.relief }.clone())
    }

    fn hd(&self, device: &wgpu::Device) -> &Hd {
        self.hd.get_or_init(|| Hd::new(device))
    }

    fn pipes(&self, device: &wgpu::Device) -> &GroundPipes {
        self.pipes.get_or_init(|| {
            let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("relief"), bind_group_layouts: &[Some(&self.relief_bgl)], ..Default::default() });
            GroundPipes::new(device, &layout, self.hd(device))
        })
    }

    /// Materials and relief for a world of this `Preset::biota`.
    fn passes(&self, device: &wgpu::Device, biota: u32, simulated: bool) -> (wgpu::ComputePipeline, wgpu::ComputePipeline) {
        let pipes = self.pipes(device);
        let v = variant(biota);
        let materials = pipes.materials[v].get_or_init(|| living_pipeline(device, "materials_ground", v)).clone();
        if biota != PROVENCE {
            return (materials, if simulated { &pipes.relief_hd } else { &pipes.relief }.clone());
        }
        // (The layout of the pass it takes the place of, whose bindings are made.)
        let make = || {
            let (entry_point, source, bgl) = if simulated { ("relief_hd", SHADER_HD, self.hd(device).relief.get_bind_group_layout(0)) } else { ("relief_main", SHADER, self.relief_bgl.clone()) };
            relief_calanques(device, "ground-calanques", entry_point, &exact(&with_calanques(source)), &bgl)
        };
        (materials, pipes.calanques[simulated as usize].get_or_init(make).clone())
    }
}

/// The materials of a world without a living ground, as its ground view reads them: the colours it has
/// from orbit, and in place of the normal what the ground is made of; the slope that normal stands for
/// goes with the material (the dunes seen from orbit are in it, and not in the heights).
fn bare(source: &str) -> String {
    let source = source.replace("\r\n", "\n");
    let (surface, material) = ("i32(id.z), m.surface);", "i32(id.z), m.material);");
    debug_assert!(source.contains(surface) && source.contains(material));
    exact(&source.replace(surface, "i32(id.z), bare_make(id, n, m.surface.xyz));").replace(material, "i32(id.z), vec4f(m.material.xy, bare_slope(id, n, m.surface.xyz)));")) + BARE
}

/// Steep ground is rock; where there is air, the wind heaps sand on some of the plains.
const BARE: &str = "
fn bare_make(id: vec3u, n: u32, normal: vec3f) -> vec4f {
    let d = field_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
    let steep = smoothstep(0.02, 0.10, 1.0 - dot(normal, d));
    let sand = g.v[8].w * smoothstep(0.05, 0.35, fbm(d * 23.0 + g.v[5].zxy, 5, 2.1, 0.55)) * (1.0 - steep);
    return vec4f(0.0, 0.0, sand, mix(0.30, 1.0, steep));
}
// Along the axes the normal was worked out on.
fn bare_slope(id: vec3u, n: u32, normal: vec3f) -> vec2f {
    let d = field_dir(id.z, (vec2f(id.xy) + 0.5) / f32(n));
    let t1 = normalize(cross(select(vec3f(0.0, 1.0, 0.0), vec3f(1.0, 0.0, 0.0), abs(d.y) > 0.99), d));
    return -vec2f(dot(normal, t1), dot(normal, cross(d, t1))) / max(dot(normal, d), 0.05);
}
";

fn exact(source: &str) -> String {
    let source = source.replace("fn height_at(", "fn height_nearest(").replace("height_at(", "height_between(");
    // What else would show from close up.
    let swap = |s: String, from: &str, to: &str| {
        debug_assert!(s.contains(from), "{from}");
        s.replace(from, to)
    };
    // The gullies stop dead at the bounds of their cells: straight scratches. They fade out before.
    let source = swap(source, "let w = exp(-dot(d, d) * 2.0);", "let edge = max(1.0 - d * d / 0.5625, vec3f(0.0)); let w = exp(-dot(d, d) * 2.0) * edge.x * edge.y * edge.z;");
    // Single precision lays the relief in steps of some ten metres: slopes are measured wider.
    let source = swap(source, "let eps = 2.0 / res;", "let eps = max(2.0 / res, GROUND_STEP);");
    let source = swap(source, "var nrm = normalize(cross(dx, dy));", "var nrm = ground_normal(d, t1, t2, eps);");
    ["river_tex", "lake_tex", "sim_tex", "slope_tex", "climate_tex"].iter().fold(source, |s, t| {
        s.replace(&format!("textureSampleLevel({t},"), &format!("exact_cube({t},"))
    }) + include_str!("shaders/exact.wgsl")
}

impl GroundPipes {
    fn new(device: &wgpu::Device, relief: &wgpu::PipelineLayout, hd: &Hd) -> Self {
        let make = |text: &str, layout: &wgpu::PipelineLayout, name: &str| {
            let source = exact(text);
            let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("planetgen ground"), source: wgpu::ShaderSource::Wgsl(source.as_str().into()) });
            crate::pipelines::compute(device, &format!("ground-{name}"), &source, &module, Some(layout), name)
        };
        let hd_layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
            label: Some("relief hd"),
            bind_group_layouts: &[Some(&hd.relief.get_bind_group_layout(0))],
            ..Default::default()
        });
        std::thread::scope(|s| {
            let a = s.spawn(|| make(SHADER, relief, "relief_main"));
            let b = s.spawn(|| make(SHADER_HD, &hd_layout, "relief_hd"));
            let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty, count: None };
            let bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
                label: Some("smooth"),
                entries: &[
                    entry(0, wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable: false }, view_dimension: wgpu::TextureViewDimension::D2Array, multisampled: false }),
                    entry(1, wgpu::BindingType::StorageTexture { access: wgpu::StorageTextureAccess::WriteOnly, format: wgpu::TextureFormat::R32Float, view_dimension: wgpu::TextureViewDimension::D2Array }),
                    entry(2, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }),
                ],
            });
            let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("smooth"), bind_group_layouts: &[Some(&bgl)], ..Default::default() });
            let [smooth, carve] = [("smooth", include_str!("shaders/smooth.wgsl")), ("carve", concat!(include_str!("shaders/noise.wgsl"), "\n", include_str!("shaders/carve.wgsl")))].map(|(label, source)| {
                let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some(label), source: wgpu::ShaderSource::Wgsl(source.into()) });
                device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
                    label: Some(label),
                    layout: Some(&layout),
                    module: &module,
                    entry_point: Some("main"),
                    compilation_options: Default::default(),
                    cache: None,
                })
            });
            GroundPipes { smooth, carve, relief: a.join().expect("relief"), calanques: Default::default(), relief_hd: b.join().expect("relief hd"), materials: std::array::from_fn(|_| OnceLock::new()), bare: Default::default() }
        })
    }
}

/// The two passes that smooth `height` in place, by way of another texture.
fn smoothing(device: &wgpu::Device, queue: &wgpu::Queue, pipeline: &wgpu::ComputePipeline, height: &wgpu::Texture, sigma: f32) -> [wgpu::BindGroup; 2] {
    let v = back_and_forth(device, queue, pipeline, height, &[[sigma, 0.0, 0.0, 0.0], [sigma, 1.0, 0.0, 0.0]]);
    v.try_into().expect("two passes")
}

/// The passes that carve the coasts of `height` (carve.wgsl): wide steps first, then finer ones.
fn carving(device: &wgpu::Device, queue: &wgpu::Queue, pipeline: &wgpu::ComputePipeline, height: &wgpu::Texture, preset: &Preset, spec: &PatchSpec, u: &GenUniforms) -> Vec<(wgpu::ComputePipeline, wgpu::BindGroup)> {
    let facts = crate::facts(preset);
    let radius = 1000.0 * if preset.physical.radius_km > 0.0 { preset.physical.radius_km } else { 6371.0 * preset.size.max(0.1) };
    let texel = 2.0 * spec.half_tan / spec.size as f32 * radius;
    let mut passes: Vec<[[f32; 4]; 5]> = Vec::new();
    let steps = [64, 32, 16, 8, 4, 2, 1].into_iter().filter(|&s| s == 1 || s as f32 * texel <= 200.0);
    for (step, fill) in [(1, 2.0)].into_iter().chain(steps.clone().map(|s| (s, 1.0))).chain(steps.map(|s| (s, 0.0))) {
        let with = |v: [f32; 4], w: f32| [v[0], v[1], v[2], w];
        let one = [[step as f32, texel, facts.km_per_height * 1000.0, preset.liquid.level], u.v[32], with(u.v[33], radius), with(u.v[34], fill), u.v[5]];
        passes.extend(std::iter::repeat_n(one, if fill > 1.5 { 1 } else if step == 1 && fill < 0.5 { 8 } else { 4 }));
    }
    // (An even number of them: they end where they began.)
    if passes.len() % 2 == 1 {
        passes.extend(passes.last().copied());
    }
    back_and_forth(device, queue, pipeline, height, &passes).into_iter().map(|bg| (pipeline.clone(), bg)).collect()
}

/// Passes over `height`, each from what the one before left (an even number of them), with what
/// each is told.
fn back_and_forth<T: bytemuck::Pod>(device: &wgpu::Device, queue: &wgpu::Queue, pipeline: &wgpu::ComputePipeline, height: &wgpu::Texture, passes: &[T]) -> Vec<wgpu::BindGroup> {
    debug_assert!(passes.len() % 2 == 0);
    let other = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("smoothed height"),
        size: height.size(),
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: wgpu::TextureFormat::R32Float,
        usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::TEXTURE_BINDING,
        view_formats: &[],
    });
    let view = |t: &wgpu::Texture| t.create_view(&wgpu::TextureViewDescriptor { dimension: Some(wgpu::TextureViewDimension::D2Array), ..Default::default() });
    let views = [view(height), view(&other)];
    let bind = |(i, how): (usize, &T)| {
        let k = device.create_buffer(&wgpu::BufferDescriptor { label: Some("smooth"), size: std::mem::size_of::<T>() as u64, usage: wgpu::BufferUsages::UNIFORM | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false });
        queue.write_buffer(&k, 0, bytemuck::bytes_of(how));
        device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("smooth"),
            layout: &pipeline.get_bind_group_layout(0),
            entries: &[
                wgpu::BindGroupEntry { binding: 0, resource: wgpu::BindingResource::TextureView(&views[i % 2]) },
                wgpu::BindGroupEntry { binding: 1, resource: wgpu::BindingResource::TextureView(&views[1 - i % 2]) },
                wgpu::BindGroupEntry { binding: 2, resource: k.as_entire_binding() },
            ],
        })
    };
    passes.iter().enumerate().map(bind).collect()
}

/// The materials pass of the living worlds (biomes.wgsl).
fn living_pipeline(device: &wgpu::Device, entry_point: &str, variant: usize) -> wgpu::ComputePipeline {
    let source = living_source(variant);
    let source = if entry_point == "materials_ground" { exact(&source) } else { source.into_owned() };
    let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
        label: Some("planetgen living"),
        source: wgpu::ShaderSource::Wgsl(source.as_str().into()),
    });
    let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty, count: None };
    let tex = |filterable, view_dimension| wgpu::BindingType::Texture { sample_type: wgpu::TextureSampleType::Float { filterable }, view_dimension, multisampled: false };
    let cube = || tex(true, wgpu::TextureViewDimension::Cube);
    let out = || wgpu::BindingType::StorageTexture {
        access: wgpu::StorageTextureAccess::WriteOnly,
        format: wgpu::TextureFormat::Rgba16Float,
        view_dimension: wgpu::TextureViewDimension::D2Array,
    };
    let bgl = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
        label: Some("materials living"),
        entries: &[
            entry(0, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }),
            entry(2, tex(false, wgpu::TextureViewDimension::D2Array)),
            entry(3, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::NonFiltering)),
            entry(4, out()),
            entry(5, out()),
            entry(6, out()),
            entry(7, cube()),
            entry(8, wgpu::BindingType::Sampler(wgpu::SamplerBindingType::Filtering)),
            entry(9, cube()),
            entry(10, cube()),
            entry(11, cube()),
            entry(13, cube()),
        ],
    });
    let layout = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor {
        label: Some("materials living"),
        bind_group_layouts: &[Some(&bgl)],
        ..Default::default()
    });
    crate::pipelines::with_cache(device, &format!("{entry_point}-{variant}"), &source, |cache| {
        device.create_compute_pipeline(&wgpu::ComputePipelineDescriptor {
            label: Some("materials living"),
            layout: Some(&layout),
            module: &module,
            entry_point: Some(entry_point),
            compilation_options: Default::default(),
            cache,
        })
    })
}

/// A 6-layer rgba16float texture for the river network.
fn river_texture(device: &wgpu::Device, size: u32) -> wgpu::Texture {
    device.create_texture(&wgpu::TextureDescriptor {
        label: Some("planet rivers"),
        size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 6 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: wgpu::TextureFormat::Rgba16Float,
        usage: wgpu::TextureUsages::TEXTURE_BINDING | wgpu::TextureUsages::COPY_DST,
        view_formats: &[],
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Without a GPU, and at once: a mistake shows here long before the pipelines are compiled.
    #[test]
    fn living_shader_is_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for v in [0, variant(TROPICAL), variant(DESERT - 1), variant(DESERT), variant(ARID - 1), variant(ARID), variant(GRASS - 1), variant(GRASS), variant(COLD - 1), variant(COLD), variant(BIOTAS.len() as u32)] {
            let text = living_source(v);
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }

    #[test]
    fn bare_shaders_are_valid() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [bare(SHADER), bare(SHADER_HD)] {
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }

    /// The code of the calanques stays out of every shader but its own, which are valid.
    #[test]
    fn calanques_are_apart() {
        use wgpu::naga::{front::wgsl, valid};
        for text in [SHADER, SHADER_HD, SHADER_LIVING, SHADER_TROPIC, SHADER_DRY, SHADER_ARID, SHADER_GRASS, SHADER_COLD] {
            assert!(!text.contains("fn calanques(") && !text.contains("fn raw_height("));
        }
        for text in [with_calanques(SHADER), with_calanques(SHADER_HD), exact(&with_calanques(SHADER)), exact(&with_calanques(SHADER_HD))] {
            let m = wgsl::parse_str(&text).unwrap_or_else(|e| panic!("{}", e.emit_to_string(&text)));
            if let Err(e) = valid::Validator::new(valid::ValidationFlags::all(), valid::Capabilities::all()).validate(&m) {
                panic!("{}", e.emit_to_string(&text));
            }
        }
    }

    /// Mip 0 of a patch texture, read back.
    fn read(gpu: &crate::Gpu, t: &wgpu::Texture, size: u32) -> Vec<u8> {
        let row = size * 8;
        let buf = gpu.device.create_buffer(&wgpu::BufferDescriptor {
            label: None,
            size: (row * size) as u64,
            usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
            mapped_at_creation: false,
        });
        let mut enc = gpu.device.create_command_encoder(&Default::default());
        enc.copy_texture_to_buffer(
            wgpu::TexelCopyTextureInfo { texture: t, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
            wgpu::TexelCopyBufferInfo { buffer: &buf, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(size) } },
            wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 1 },
        );
        gpu.queue.submit([enc.finish()]);
        let slice = buf.slice(..);
        slice.map_async(wgpu::MapMode::Read, |_| {});
        let _ = gpu.device.poll(wgpu::PollType::wait_indefinitely());
        slice.get_mapped_range().unwrap().to_vec()
    }

    #[test]
    fn patches_in_bands_match_patches_at_once() {
        let Ok(gpu) = crate::Gpu::headless() else { return };
        // Les adaptateurs logiciels (WARP des runners CI) plantent ou sont bien trop lents
        // sur ce shader : le test n'a de sens que sur un vrai GPU.
        if matches!(gpu.adapter.get_info().device_type, wgpu::DeviceType::Cpu | wgpu::DeviceType::Other) {
            return;
        }
        let g = Generator::new(&gpu.device);
        for p in [Preset::from_code("ECT-00000005").unwrap(), Preset::from_code("DES-00000005").unwrap().simulated()] {
        let spec = PatchSpec { center: [0.3, 0.5, 0.81], half_tan: 0.05, size: 256 };
        let whole = g.generate_patch(&gpu.device, &gpu.queue, &p, spec);
        let mut job = g.start_patch(&gpu.device, &gpu.queue, &p, spec);
        let banded = loop {
            if let Some(t) = g.advance_patch(&gpu.device, &gpu.queue, &mut job, 24) {
                break t;
            }
        };
        for (a, b) in [(&whole.surface, &banded.surface), (&whole.albedo, &banded.albedo), (&whole.material, &banded.material)] {
            assert!(read(&gpu, a, 256) == read(&gpu, b, 256), "{}", p.code);
        }
        }
    }
}
