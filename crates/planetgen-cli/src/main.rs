//! planetgen: render planets from JSON presets to PNG, without a window.
//!
//!     planetgen presets/terrestre.json -o out/terrestre.png
//!     planetgen presets/*.json --grid -o out/planches.png

use std::path::PathBuf;
use std::time::Instant;

use anyhow::Context;
use clap::Parser;
use planetgen_core::{Collection, Generator, Gpu, MapMaker, MapMode, Preset, Projection};
use planetgen_render::{Camera, Layer, Renderer, View};

#[derive(Parser)]
#[command(name = "planetgen", about = "Rend des planètes procédurales en PNG depuis des presets JSON")]
struct Args {
    /// Preset files (.json), planet codes (TER-1A2B3C4D) or `default`. CODE@LAT,LON,ALTITUDE or
    /// CODE@LAT,LON,ALTITUDE,HEADING flies over the ground there, by day: many views in one go.
    presets: Vec<String>,
    /// Also render N random planets (their codes are printed).
    #[arg(long, default_value_t = 0)]
    random: u32,
    /// Une planète par type, d'après planetes-par-type.json (la galerie de l'application) :
    /// `tous`, `habitables`, `inhabitables` ou `extremes`. Le fichier est créé s'il n'existe pas.
    #[arg(long, value_enum, num_args = 0..=1, default_missing_value = "tous")]
    par_type: Option<ByType>,
    /// Avec --par-type : écrit la liste (code, habitable, extrême, type, famille) au lieu des images.
    #[arg(long, requires = "par_type")]
    liste: bool,
    /// Avec --par-type : un autre fichier que celui à côté du programme.
    #[arg(long, requires = "par_type")]
    collection: Option<PathBuf>,
    /// Output PNG. With several presets and no --grid, one file per preset in this folder.
    #[arg(short, long, default_value = "out/planet.png")]
    out: PathBuf,
    /// Image size in pixels (square).
    #[arg(long, default_value_t = 1024)]
    size: u32,
    /// Texels per cube face for the generated fields.
    #[arg(long, default_value_t = 2048)]
    resolution: u32,
    /// Supersampling factor (renders larger, then downscales): smoother edges and detail.
    #[arg(long, default_value_t = 2)]
    ssaa: u32,
    /// Camera yaw and pitch in degrees, distance in planet radii.
    #[arg(long, default_value_t = -20.0, allow_negative_numbers = true)]
    yaw: f32,
    #[arg(long, default_value_t = 12.0, allow_negative_numbers = true)]
    pitch: f32,
    #[arg(long, default_value_t = 4.2)]
    distance: f32,
    /// Fly over the ground of a living world, this many metres above it (100 at least), at the
    /// point under the camera or at --lat/--lon.
    #[arg(long)]
    altitude: Option<f64>,
    #[arg(long, allow_negative_numbers = true)]
    lat: Option<f64>,
    #[arg(long, allow_negative_numbers = true)]
    lon: Option<f64>,
    /// With --altitude: where the camera looks, degrees clockwise from north, and up from
    /// straight down (by itself: towards the horizon near the ground).
    #[arg(long, allow_negative_numbers = true)]
    heading: Option<f64>,
    #[arg(long)]
    lean: Option<f64>,
    /// Spin of the planet about its axis, degrees.
    #[arg(long, default_value_t = 0.0)]
    rotation: f32,
    #[arg(long, default_value_t = 1.0)]
    exposure: f32,
    /// Override the preset's seed.
    #[arg(long)]
    seed: Option<u32>,
    /// Put all presets side by side in one image.
    #[arg(long)]
    grid: bool,
    /// Print the built-in default preset as JSON and exit.
    #[arg(long)]
    print_default: bool,
    /// Also write a world map of each planet into this folder (CODE-carte.png).
    #[arg(long)]
    map: Option<PathBuf>,
    /// Map width in pixels.
    #[arg(long, default_value_t = 4096)]
    map_width: u32,
    /// Map projection: mercator or equirect.
    #[arg(long, default_value = "mercator")]
    projection: String,
    /// Map view: satellite, relief or plates.
    #[arg(long, default_value = "satellite")]
    map_mode: String,
    /// Draw a 15-degree graticule on maps.
    #[arg(long)]
    graticule: bool,
    /// Print the planet's physical data.
    #[arg(long)]
    facts: bool,
    /// Local detail patch over the region in view, this many texels a side (0: none).
    #[arg(long, default_value_t = 4096)]
    detail: u32,
    /// Measure the view's frame time: render this many frames at --size (camera turning
    /// slowly, as in the app) and print the average, instead of writing images.
    #[arg(long, default_value_t = 0)]
    bench: u32,
    /// Render at the app's interactive quality (lighter ray marches, as while the view moves).
    #[arg(long)]
    interactive: bool,
    /// Simulate the relief (erosion, sediments, strata), 0 to 1: brings an older code or
    /// preset up to date. Without it, a planet keeps the look its code gives.
    #[arg(long, num_args = 0..=1, default_missing_value = "1.0")]
    hd: Option<f32>,
    /// Cut fractures and canyons into the relief (faults, grabens, rifts, ice ridges): brings an
    /// older code or preset up to date. Without it, a planet keeps the look its code gives.
    #[arg(long)]
    faults: bool,
    /// Override the preset's axial tilt, degrees (0..180).
    #[arg(long)]
    tilt: Option<f32>,
    /// Simulated time, hours: the planet has turned, its weather and volcanoes have moved on.
    #[arg(long, default_value_t = 0.0)]
    hours: f32,
    /// Animation clock, seconds (lightning flashes need it above 0).
    #[arg(long, default_value_t = 0.0)]
    anim: f32,
    /// With --bench: the simulation runs during the frames (as in the app's play mode).
    #[arg(long)]
    play: bool,
    /// Print statistics of the stateful atmosphere after rendering (diagnostics).
    #[arg(long)]
    sim_stats: bool,
    /// Render this many images of the same running simulation, --frame-step hours apart
    /// (written next to --out, -fNNN), printing how much each differs from the one before.
    #[arg(long, default_value_t = 0)]
    frames: u32,
    #[arg(long, default_value_t = 0.25)]
    frame_step: f32,
    /// With --frames: the camera turns with the ground, so only the weather moves.
    #[arg(long)]
    still_ground: bool,
    /// Hours the atmosphere runs before the image (diagnostics; default 72, at most 1000).
    #[arg(long)]
    sim_spinup: Option<f64>,
    /// Climate layer over the globe: vent, temperature, humidite, pression, nuages, pluie, courants.
    #[arg(long)]
    layer: Option<String>,
    /// Décrit un système stellaire (code SYS-XXXXXXXX, SYS2-… binaire, SYS3-… ternaire, ou
    /// fichier JSON) : étoiles, zones, corps.
    #[arg(long)]
    system: Option<String>,
    /// Avec --system : écrit le système en JSON au lieu du tableau.
    #[arg(long)]
    system_json: bool,
}

#[derive(Clone, Copy, PartialEq, Eq, clap::ValueEnum)]
enum ByType {
    Tous,
    Habitables,
    Inhabitables,
    Extremes,
}

/// The planets of the gallery asked for by --par-type.
fn by_type(which: ByType, file: Option<PathBuf>) -> anyhow::Result<Vec<planetgen_core::Specimen>> {
    let path = file.unwrap_or_else(Collection::default_path);
    let all = Collection::load(&path)?;
    if !path.exists() {
        all.save(&path)?;
        eprintln!("-> {}", path.display());
    }
    let asked = |s: &planetgen_core::Specimen| match which {
        ByType::Tous => true,
        ByType::Habitables => s.habitable,
        ByType::Inhabitables => !s.habitable,
        ByType::Extremes => s.is_extreme(),
    };
    Ok(all.planets.into_iter().filter(asked).collect())
}

fn main() -> anyhow::Result<()> {
    let args = Args::parse();
    let specimens = args.par_type.map(|w| by_type(w, args.collection.clone())).transpose()?.unwrap_or_default();
    if args.liste {
        for s in &specimens {
            let (living, extreme) = (if s.habitable { "habitable" } else { "-" }, if s.is_extreme() { "extrême" } else { "-" });
            println!("{:<13} {living:<10} {extreme:<8} {:<28} {}", s.code.split('.').next().unwrap_or_default(), s.name, s.family);
        }
        return Ok(());
    }
    if let Some(code) = &args.system {
        let sys = if code.ends_with(".json") {
            planetgen_core::StarSystem::from_json(&std::fs::read_to_string(code)?)?
        } else {
            planetgen_core::StarSystem::from_code(code)?
        };
        if args.system_json {
            println!("{}", sys.to_json());
        } else {
            print_system(&sys);
        }
        return Ok(());
    }
    if args.print_default {
        println!("{}", Preset::default().to_json());
        return Ok(());
    }

    if let Some(h) = args.sim_spinup {
        planetgen_render::set_atmosphere_spinup(h.clamp(1.0, 1000.0));
    }
    let gpu = Gpu::headless()?;
    eprintln!("GPU: {}", gpu.adapter_name());
    let generator = Generator::new(&gpu.device);
    let format = wgpu::TextureFormat::Rgba8UnormSrgb;
    let mut renderer = Renderer::new(&gpu.device, format);
    let maps = MapMaker::new(&gpu.device);
    let projection = if args.projection.starts_with("eq") { Projection::Equirectangular } else { Projection::Mercator };
    let map_mode = match args.map_mode.as_str() {
        "relief" => MapMode::Relief,
        "plates" | "plaques" => MapMode::Plates,
        _ => MapMode::Satellite,
    };

    let view = View {
        ground: None,
        camera: Camera {
            yaw: args.yaw.to_radians(),
            pitch: args.pitch.to_radians(),
            distance: args.distance,
            ..Default::default()
        },
        exposure: args.exposure,
        time: args.anim,
        rotation: args.rotation.to_radians(),
        interactive: args.interactive,
        sim_hours: args.hours.max(0.0),
        layer: match args.layer.as_deref() {
            Some("vent" | "wind") => Layer::Wind,
            Some("jet" | "vent-altitude") => Layer::WindHigh,
            Some("temperature" | "temp") => Layer::Temperature,
            Some("humidite" | "humidity") => Layer::Humidity,
            Some("pression" | "pressure") => Layer::Pressure,
            Some("nuages" | "clouds") => Layer::Clouds,
            Some("pluie" | "rain") => Layer::Rain,
            Some("courants" | "currents") => Layer::Currents,
            _ => Layer::Normal,
        },
        layer_opacity: 0.85,
        transparent: false,
        part: Default::default(),
        eclipse: Default::default(),
        star: None,
        companions: [None; 2],
        shine: None,
        sky_turn: 0.0,
    };

    let mut items = args.presets.clone();
    items.extend(specimens.into_iter().map(|s| s.code));
    let t0 = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_nanos() as u64).unwrap_or(1);
    for k in 0..args.random {
        let seed = (t0.wrapping_mul(6364136223846793005).wrapping_add(k as u64 * 1442695040888963407) >> 32) as u32;
        items.push(Preset::random(seed).code);
    }
    anyhow::ensure!(!items.is_empty(), "donne au moins un preset, un code planète ou --random N");

    let mut images = Vec::new();
    for item in &items {
        // A view of its own after the code: where, how high, facing where.
        let (path, spot) = match item.split_once('@') {
            Some((code, at)) if !item.ends_with(".json") => {
                let v = at.split(',').map(|x| x.trim().parse::<f64>()).collect::<Result<Vec<_>, _>>().with_context(|| format!("vue illisible : {item}"))?;
                anyhow::ensure!(v.len() == 3 || v.len() == 4, "vue attendue : CODE@LAT,LON,ALTITUDE[,CAP] ({item})");
                (code.to_string(), Some(v))
            }
            _ => (item.clone(), None),
        };
        let path = &path;
        let at = |k: usize| spot.as_ref().and_then(|v| v.get(k).copied());
        let (lat, lon, altitude, heading) = (at(0).or(args.lat), at(1).or(args.lon), at(2).or(args.altitude), at(3).or(args.heading));
        let mut preset = if path == "default" {
            Preset::default()
        } else if path.ends_with(".json") {
            let text = std::fs::read_to_string(path).with_context(|| format!("reading {path}"))?;
            Preset::from_json(&text).with_context(|| format!("parsing {path}"))?
        } else {
            Preset::from_code(path)?
        };
        if let Some(seed) = args.seed {
            preset.seed = seed;
        }
        if let Some(k) = args.hd {
            preset.terrain.simulation = k.clamp(0.0, 1.0);
        }
        if args.faults {
            preset = preset.faulted();
        }
        if let Some(t) = args.tilt {
            preset.rotation.tilt = t.clamp(0.0, 180.0);
        }

        // Pull the camera back so rings fit in the frame.
        let mut view = view;
        if args.grid {
            // Planches show bodies at their apparent size: giants big, moons small.
            let fill = (0.9 * (preset.size.max(0.1) / 2.0).powf(0.55)).clamp(0.25, 0.92);
            view.camera.distance = 1.0 / (0.2867 * fill);
        }
        if let (Some(_), Some(lon)) = (&spot, lon) {
            // There, the middle of the morning.
            let sun = preset.star.direction;
            let turned = preset.rotation.angle(view.sim_hours, planetgen_render::locked(&preset));
            view.rotation = lon.to_radians() as f32 - (sun[0].atan2(sun[2]) - 40f32.to_radians()) - turned;
        }
        if preset.rings.enabled {
            view.camera.distance = view.camera.distance.max(preset.rings.outer * 3.8);
        }

        let start = Instant::now();
        // City worlds always at their finest detail.
        let resolution = preset.generation_resolution(args.resolution);
        let detail = preset.detail_size(args.detail);
        let planet = generator.generate(&gpu.device, &gpu.queue, &preset, resolution);
        renderer.set_planet(&gpu.device, &planet);
        let surface = !preset.gas.enabled && !preset.stellar.enabled;
        let _patch = match planetgen_render::detail_patch(&preset, &view, 1.0, detail, resolution) {
            Some(spec) if surface && detail > 0 => {
                let pt = generator.generate_patch(&gpu.device, &gpu.queue, &preset, spec);
                renderer.set_patch(&gpu.device, Some(&pt));
                Some(pt)
            }
            _ => None,
        };
        if let Some(alt) = altitude {
            anyhow::ensure!(planetgen_render::can_land(&preset), "{} n'est pas un monde habitable : pas de vue au sol", preset.name);
            let mut cam = planetgen_render::GroundCam::from_orbit(&preset, &view);
            if lat.is_some() || lon.is_some() {
                let (la, lo) = (lat.unwrap_or(0.0).to_radians(), lon.unwrap_or(0.0).to_radians());
                cam.dir = [la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()];
            }
            cam.altitude = alt.max(planetgen_render::LOWEST);
            cam.heading = heading.map_or(cam.heading, f64::to_radians);
            cam.tilt = args.lean.map_or(planetgen_render::GroundCam::natural_tilt(cam.altitude), f64::to_radians);
            let t = Instant::now();
            renderer.update_ground(&gpu.device, &gpu.queue, &generator, &preset, &cam, detail.min(2048), u32::MAX, 0.0);
            view.ground = Some(cam);
            // A first frame finds the height of the ground under the camera.
            render_to_image(&gpu, &mut renderer, &preset, &view, 64)?;
            renderer.settle_ground(&gpu.device);
            let d = cam.dir;
            eprintln!("  sol : {:.0} m d'altitude, latitude {:.3}, longitude {:.3}, {} ms", renderer.ground_elevation(), d[1].asin().to_degrees(), d[0].atan2(d[2]).to_degrees(), t.elapsed().as_millis());
        }
        if args.facts {
            let f = planetgen_core::facts(&preset);
            eprintln!("  {} : R {:.0} km, {:.3} M⊕, {:.2} g/cm³, {:.2} g, T {:.0}/{:.0}/{:.0} K, P {:?}, plaques {:?}",
                f.category, f.radius_km, f.mass_earth(), f.density, f.gravity_g, f.temp_equator, f.temp_mean, f.temp_poles, f.pressure_bar, f.plates);
            if !preset.gas.enabled && !preset.stellar.enabled {
                let st = maps.stats(&gpu.device, &gpu.queue, &planet, &preset)?;
                eprintln!("  liquide {:.0} %, glace {:.0} %, terres {:.0} %, de {:.1} à {:.1} km",
                    st.liquid * 100.0, st.ice * 100.0, st.land * 100.0, st.lowest * f.km_per_height, st.highest * f.km_per_height);
            }
        }
        if let Some(dir) = &args.map {
            let t = Instant::now();
            let m = maps.render(&gpu.device, &gpu.queue, &planet, &preset, args.map_width, projection, map_mode, args.graticule)?;
            std::fs::create_dir_all(dir)?;
            let stem = if preset.code.is_empty() { "carte".to_string() } else { preset.code.clone() };
            let out = dir.join(format!("{stem}-carte.png"));
            image::RgbaImage::from_raw(m.width, m.height, m.rgba).context("map size")?.save(&out)?;
            eprintln!("  carte {}x{} en {} ms -> {}", m.width, m.height, t.elapsed().as_millis(), out.display());
        }
        if args.bench > 0 {
            bench(&gpu, &mut renderer, &preset, &view, args.size, args.bench, args.play)?;
            continue;
        }
        if args.frames > 0 {
            let dir = args.out.parent().map(PathBuf::from).unwrap_or_default();
            std::fs::create_dir_all(&dir)?;
            let stem = args.out.file_stem().map(|s| s.to_string_lossy().into_owned()).unwrap_or_default();
            let mut v = view.clone();
            let mut prev: Option<image::RgbaImage> = None;
            let spin0 = preset.rotation.angle(v.sim_hours, planetgen_render::locked(&preset));
            let rot0 = v.rotation;
            for f in 0..args.frames {
                if args.still_ground {
                    v.rotation = rot0 + spin0 - preset.rotation.angle(v.sim_hours, planetgen_render::locked(&preset));
                }
                let img = render_to_image(&gpu, &mut renderer, &preset, &v, args.size)?;
                let diff = prev.as_ref().map_or(0.0, |p| {
                    let s: u64 = p.as_raw().iter().zip(img.as_raw()).map(|(a, b)| a.abs_diff(*b) as u64).sum();
                    s as f64 / p.as_raw().len() as f64
                });
                eprintln!("  image {f:>3}  {:>8.2} h  ecart {diff:.3}", v.sim_hours);
                img.save(dir.join(format!("{stem}-f{f:03}.png")))?;
                prev = Some(img);
                v.sim_hours += args.frame_step;
            }
            continue;
        }
        let ss = args.ssaa.clamp(1, 4);
        let mut img = render_to_image(&gpu, &mut renderer, &preset, &view, args.size * ss)?;
        if ss > 1 {
            img = image::imageops::resize(&img, args.size, args.size, image::imageops::FilterType::Triangle);
        }
        eprintln!("{:<24} {:<14} {:>6} ms", preset.name, preset.code, start.elapsed().as_millis());
        if args.sim_stats {
            let cells = renderer.atmosphere_cells(&gpu.device, &gpu.queue)?;
            let names = ["T", "q", "c", "p", "vent", "jet", "conv", "cirr", "sol", "vig", "hr", "cour", "sst", "prof", "remo"];
            // Saturation vapour as sim.wgsl has it (qsat, slider_kelvin in common.wgsl).
            let qsat = |t: f32| {
                let k = if t < 0.0 { 273.15 + 45.0 * t } else if t < 1.0 { 273.15 + 30.0 * t } else if t < 2.0 { 303.15 + 35.0 * (t - 1.0) } else { 338.15 + 150.0 * (t - 2.0) };
                (0.065 * (k - 273.15)).exp().clamp(0.004, 80.0)
            };
            for (k, name) in names.iter().enumerate() {
                let v: Vec<f32> = cells
                    .iter()
                    .map(|c| match k {
                        4 => (c[4] * c[4] + c[5] * c[5] + c[6] * c[6]).sqrt(),
                        5 => (c[8] * c[8] + c[9] * c[9] + c[10] * c[10]).sqrt(),
                        6..=9 => c[k + 6],
                        10 => c[1] / qsat(c[0]),
                        11 => (c[16] * c[16] + c[17] * c[17] + c[18] * c[18]).sqrt(),
                        12 => c[19],
                        13 => (c[20] * c[20] + c[21] * c[21] + c[22] * c[22]).sqrt(),
                        14 => c[23],
                        _ => c[k],
                    })
                    .collect();
                let mut s = v.clone();
                s.sort_by(|a, b| a.total_cmp(b));
                let mean = v.iter().sum::<f32>() / v.len() as f32;
                let nan = v.iter().filter(|x| !x.is_finite()).count();
                // Grid-scale roughness: mean departure of a cell from its four neighbours (inside
                // the faces), against the field's spread; numerical noise shows up here.
                let n = (v.len() as f64 / 6.0).sqrt() as usize;
                let mut rough = 0.0f64;
                let mut cnt = 0usize;
                for f in 0..6 {
                    for y in 1..n - 1 {
                        for x in 1..n - 1 {
                            let at = |x: usize, y: usize| v[f * n * n + y * n + x] as f64;
                            rough += (at(x, y) - 0.25 * (at(x + 1, y) + at(x - 1, y) + at(x, y + 1) + at(x, y - 1))).abs();
                            cnt += 1;
                        }
                    }
                }
                let spread = (s[s.len() * 9 / 10] - s[s.len() / 10]).max(1e-6) as f64;
                eprintln!(
                    "  {name:>4}: min {:.4}  p10 {:.4}  moy {:.4}  p90 {:.4}  p99 {:.4}  max {:.4}  NaN {nan}  rugosite {:.5}",
                    s[0], s[s.len() / 10], mean, s[s.len() * 9 / 10], s[s.len() * 99 / 100], s[s.len() - 1], rough / cnt as f64 / spread
                );
            }
        }
        let mut stem = if preset.code.is_empty() { path.clone() } else { preset.code.clone() };
        if let (Some(_), Some(alt)) = (&spot, altitude) {
            stem = format!("{stem}-{alt:.0}m-{}", images.len());
        }
        images.push((stem, img));
    }

    if args.bench > 0 || args.frames > 0 {
        return Ok(());
    }
    if let Some(dir) = args.out.parent() {
        std::fs::create_dir_all(dir)?;
    }
    if args.grid || images.len() == 1 {
        let sheet = if images.len() == 1 { images.remove(0).1 } else { grid(&images, args.size) };
        sheet.save(&args.out)?;
        eprintln!("-> {}", args.out.display());
    } else {
        let dir = args.out.parent().map(PathBuf::from).unwrap_or_default();
        for (path, img) in images {
            let stem = PathBuf::from(&path).file_stem().map(|s| s.to_string_lossy().into_owned()).unwrap_or(path);
            let out = dir.join(format!("{stem}.png"));
            img.save(&out)?;
            eprintln!("-> {}", out.display());
        }
    }
    Ok(())
}

fn grid(images: &[(String, image::RgbaImage)], size: u32) -> image::RgbaImage {
    let cols = (images.len() as f32).sqrt().ceil() as u32;
    let rows = (images.len() as u32).div_ceil(cols);
    let mut sheet = image::RgbaImage::from_pixel(cols * size, rows * size, image::Rgba([0, 0, 0, 255]));
    for (k, (_, img)) in images.iter().enumerate() {
        let (c, r) = (k as u32 % cols, k as u32 / cols);
        image::imageops::overlay(&mut sheet, img, (c * size) as i64, (r * size) as i64);
    }
    sheet
}

/// Average GPU time of the view's frames: each frame is waited for, as a presented one is.
fn bench(gpu: &Gpu, renderer: &mut Renderer, preset: &Preset, view: &View, size: u32, frames: u32, play: bool) -> anyhow::Result<()> {
    let device = &gpu.device;
    let target = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("bench"),
        size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: wgpu::TextureFormat::Rgba8UnormSrgb,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT,
        view_formats: &[],
    });
    let target_view = target.create_view(&Default::default());
    let mut frame = |k: u32| -> anyhow::Result<()> {
        let mut v = *view;
        v.camera.yaw += k as f32 * 0.002;
        v.rotation += k as f32 * 0.001;
        if play {
            // Fast simulation (a day every 300 frames), to cross several weather keyframes.
            v.sim_hours += k as f32 * 24.0 / 300.0;
            v.time += k as f32 / 60.0;
        }
        let mut encoder = device.create_command_encoder(&Default::default());
        renderer.render(device, &gpu.queue, &mut encoder, &target_view, size, size, preset, &v);
        gpu.queue.submit([encoder.finish()]);
        device.poll(wgpu::PollType::wait_indefinitely())?;
        Ok(())
    };
    // Warm-up: pipelines, cloud calibration and baked fields.
    for k in 0..3 {
        frame(k)?;
    }
    let t = Instant::now();
    let mut worst = 0.0f64;
    for k in 0..frames {
        let f = Instant::now();
        frame(k + 3)?;
        worst = worst.max(f.elapsed().as_secs_f64() * 1000.0);
    }
    let ms = t.elapsed().as_secs_f64() * 1000.0 / frames as f64;
    eprintln!("  bench {size}x{size} : {ms:.2} ms/frame ({:.0} fps), pire {worst:.1} ms", 1000.0 / ms);
    Ok(())
}

fn render_to_image(gpu: &Gpu, renderer: &mut Renderer, preset: &Preset, view: &View, size: u32) -> anyhow::Result<image::RgbaImage> {
    let device = &gpu.device;
    let target = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("output"),
        size: wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: wgpu::TextureFormat::Rgba8UnormSrgb,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let target_view = target.create_view(&Default::default());

    let row = (size * 4).div_ceil(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT) * wgpu::COPY_BYTES_PER_ROW_ALIGNMENT;
    let readback = device.create_buffer(&wgpu::BufferDescriptor {
        label: Some("readback"),
        size: (row * size) as u64,
        usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
        mapped_at_creation: false,
    });

    let mut encoder = device.create_command_encoder(&Default::default());
    renderer.render(device, &gpu.queue, &mut encoder, &target_view, size, size, preset, view);
    encoder.copy_texture_to_buffer(
        target.as_image_copy(),
        wgpu::TexelCopyBufferInfo {
            buffer: &readback,
            layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(size) },
        },
        wgpu::Extent3d { width: size, height: size, depth_or_array_layers: 1 },
    );
    gpu.queue.submit([encoder.finish()]);

    let slice = readback.slice(..);
    slice.map_async(wgpu::MapMode::Read, |r| r.expect("map readback"));
    device.poll(wgpu::PollType::wait_indefinitely())?;
    let data = slice.get_mapped_range()?;
    let mut img = image::RgbaImage::new(size, size);
    for y in 0..size {
        let src = &data[(y * row) as usize..(y * row + size * 4) as usize];
        img.as_mut()[(y * size * 4) as usize..((y + 1) * size * 4) as usize].copy_from_slice(src);
    }
    drop(data);
    readback.unmap();
    Ok(img)
}

fn print_system(sys: &planetgen_core::StarSystem) {
    use planetgen_core::{EARTH_MASS_KG, Role, role_label};
    let st = sys.star_info(0).unwrap_or(&sys.star);
    println!("{}  {}  étoile {} ({}), {:.0} K, {:.2} M☉, {:.2} R☉, {:.3} L☉, âge {:.1} Ga, [Fe/H] {:+.2}",
        sys.code(), sys.name, sys.star_body().code, st.spectral, st.temperature, st.mass_sun, st.radius_sun, st.luminosity, sys.age_gyr, sys.metallicity);
    for b in sys.star_bodies().skip(1) {
        let Some(s) = sys.star_info(b.id) else { continue };
        let what = match b.parent {
            Some(0) => "en paire serrée avec l'étoile principale".to_string(),
            Some(h) => format!("en paire avec #{h}"),
            None => "compagne lointaine".to_string(),
        };
        println!("  #{:<2} {:<12} étoile {} ({}), {:.0} K, {:.2} M☉, {:.2} R☉, {:.3} L☉ ; {what}, à {:.3} UA, e{:.2} i{:.1}°, P {:.1} j",
            b.id, b.name, b.code, s.spectral, s.temperature, s.mass_sun, s.radius_sun, s.luminosity, b.orbit.a, b.orbit.e, b.orbit.i, b.info.period_days);
    }
    let (lo, hi) = sys.stable_range();
    if lo > 0.0 {
        println!("  orbites stables au-delà de {lo:.3} UA (autour des deux étoiles)");
    }
    if hi.is_finite() {
        println!("  orbites stables en deçà de {hi:.2} UA");
    }
    let st = &sys.star;
    println!("  zone habitable {:.3}–{:.3} UA (optimiste {:.3}–{:.3}), ligne des glaces {:.2} UA",
        st.hz_inner, st.hz_outer, st.hz_optimistic.0, st.hz_optimistic.1, st.frost_line);
    for b in sys.bodies.iter().filter(|b| b.role != Role::Star) {
        let i = &b.info;
        let indent = if b.role == Role::Moon { "      " } else { "  " };
        let dist = if b.role == Role::Moon { format!("{:>9.0} km", b.orbit.a * planetgen_core::AU_KM) } else { format!("{:>9.3} UA", b.orbit.a) };
        println!("{indent}#{:<2} {:<10} {:<13} {:<14} {dist} e{:.2} i{:>5.1}°  R {:>6.0} km  M {:>8.3} M⊕  P {:>9.1} j  S {:>8.3}  Teq {:>4.0} K  {}{}  axe {:>5.1}° jour {:>7.1} h  {}",
            b.id, b.name, role_label(sys, b), b.code.split('.').next().unwrap_or(""), b.orbit.e, b.orbit.i, i.radius_km, i.mass_kg / EARTH_MASS_KG,
            i.period_days, i.insolation, i.t_eq, i.zone.name(), match i.spin {
                planetgen_core::Spin::Synchronous { to } if Some(to) == b.parent || (to == 0 && b.parent.is_none()) => " [verrouillé]".to_string(),
                planetgen_core::Spin::Synchronous { to } => format!(" [synchrone avec #{to}]"),
                planetgen_core::Spin::Resonant { spin, orbits } => format!(" [résonance {spin}:{orbits}]"),
                planetgen_core::Spin::AirTides => " [marées atmosphériques]".to_string(),
                planetgen_core::Spin::Slowed => " [freiné]".to_string(),
                planetgen_core::Spin::Free => String::new(),
            },
            b.preset.rotation.tilt, b.preset.rotation.period, if b.preset.rings.enabled { "anneaux" } else { "" });
    }
    for belt in &sys.belts {
        println!("  {} ({:?}) {:.2}–{:.2} UA", belt.name, belt.kind, belt.inner, belt.outer);
    }
}
