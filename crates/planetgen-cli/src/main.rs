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
    /// CODE@solN,ALTITUDE: the Nth fine place to land on (1.8 m: standing there).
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
    /// Fly over the ground of a living world, this many metres above it (1.8 at least: eye height), at the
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
    /// With CODE@LAT,LON,ALTITUDE: how far the sun is from noon there, degrees (90: about sunrise, -90: sunset)
    #[arg(long, default_value_t = 40.0, allow_hyphen_values = true)]
    sun: f32,
    /// Spin of the planet about its axis, degrees.
    #[arg(long, default_value_t = 0.0)]
    rotation: f32,
    #[arg(long, default_value_t = 1.0)]
    exposure: f32,
    /// Lumière ambiante, ambiance des villes la nuit, projecteurs des villes (1 : comme d'origine).
    #[arg(long, value_delimiter = ',', num_args = 1..=3)]
    lumieres: Vec<f32>,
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
    /// Render without the clouds (to see the ground, the snow and the ice under them).
    #[arg(long)]
    no_clouds: bool,
    /// Print statistics of the stateful atmosphere after rendering (diagnostics). With --frames:
    /// how the weather changes over the images' times, by latitude, instead of the images.
    #[arg(long)]
    sim_stats: bool,
    /// Render this many images of the same running simulation, --frame-step hours apart
    /// (written next to --out, -fNNN), printing how much each differs from the one before.
    #[arg(long, default_value_t = 0)]
    frames: u32,
    #[arg(long, default_value_t = 0.25)]
    frame_step: f32,
    /// With --frames, over the ground: metres to the right and ahead at each frame, then what the
    /// altitude is multiplied by, then degrees turned (a sixtieth of a second passes too, and the ground
    /// comes in as in the application). Prints how much the picture trembles.
    #[arg(long, value_delimiter = ',', num_args = 1..=4, allow_negative_numbers = true)]
    glide: Vec<f64>,
    /// With --frames, over the ground: the head turns, this many degrees each way in one second of
    /// 60 images, everything kept up as in the app (its height above the ground is printed).
    #[arg(long, default_value_t = 0.0)]
    swing: f64,
    /// With --frames: the camera turns with the ground, so only the weather moves.
    #[arg(long)]
    still_ground: bool,
    /// Hours the atmosphere runs before the image (diagnostics; default 72, at most 1000).
    #[arg(long)]
    sim_spinup: Option<f64>,
    /// Climate layer over the globe: vent, temperature, humidite, pression, nuages, pluie, courants, circulation (la grande boucle des océans).
    #[arg(long)]
    layer: Option<String>,
    /// Décrit un système stellaire (code SYS-XXXXXXXX, SYS2-… binaire, SYS3-… ternaire,
    /// SYSC-… deux soleils au centre, SYSN-… naine brune, ou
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
        lights: {
            let k = |i: usize| args.lumieres.get(i).copied().unwrap_or(1.0).max(0.0);
            planetgen_render::Lights { around: k(0), towns: k(1), beams: k(2) }
        },
        time: args.anim,
        rotation: args.rotation.to_radians(),
        interactive: args.interactive,
        sim_hours: args.hours.max(0.0) as f64,
        layer: match args.layer.as_deref() {
            Some("vent" | "wind") => Layer::Wind,
            Some("jet" | "vent-altitude") => Layer::WindHigh,
            Some("temperature" | "temp") => Layer::Temperature,
            Some("humidite" | "humidity") => Layer::Humidity,
            Some("pression" | "pressure") => Layer::Pressure,
            Some("nuages" | "clouds") => Layer::Clouds,
            Some("pluie" | "rain") => Layer::Rain,
            Some("courants" | "currents") => Layer::Currents,
            Some("circulation" | "overturning") => Layer::Overturning,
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
                // (`sol` in place of the latitude and longitude: found once the planet is there.)
                let (at, free) = match at.strip_prefix("sol") { Some(r) => (format!("nan,{}{}", r.split(',').next().unwrap_or("0").parse::<f64>().unwrap_or(0.0), r.find(',').map_or("", |k| &r[k..])), true), None => (at.to_string(), false) };
                let v = at.split(',').map(|x| x.trim().parse::<f64>()).collect::<Result<Vec<_>, _>>().with_context(|| format!("vue illisible : {item}"))?;
                anyhow::ensure!(free || v.iter().all(|x| x.is_finite()), "vue illisible : {item}");
                anyhow::ensure!(v.len() == 3 || v.len() == 4, "vue attendue : CODE@LAT,LON,ALTITUDE[,CAP] ({item})");
                (code.to_string(), Some(v))
            }
            _ => (item.clone(), None),
        };
        let path = &path;
        let at = |k: usize| spot.as_ref().and_then(|v| v.get(k).copied());
        let (mut lat, mut lon, altitude, mut heading) = (at(0).or(args.lat), at(1).or(args.lon), at(2).or(args.altitude), at(3).or(args.heading));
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

        if args.no_clouds {
            preset.clouds.opacity = 0.0;
        }

        // Pull the camera back so rings fit in the frame.
        let mut view = view;
        if args.grid {
            // Planches show bodies at their apparent size: giants big, moons small.
            let fill = (0.9 * (preset.size.max(0.1) / 2.0).powf(0.55)).clamp(0.25, 0.92);
            view.camera.distance = 1.0 / (0.2867 * fill);
        }
        // City worlds always at their finest detail.
        let resolution = preset.generation_resolution(args.resolution);
        let mut ready = None;
        let found = lat.is_some_and(f64::is_nan);
        if found {
            let planet = generator.generate(&gpu.device, &gpu.queue, &preset, resolution);
            let [la, lo, to] = maps.landing(&gpu.device, &gpu.queue, &planet, &preset, lon.unwrap_or(0.0) as u32, None)?.unwrap_or([0.3, 0.5, 0.0]);
            (lat, lon) = (Some(la.to_degrees()), Some(lo.to_degrees()));
            heading = heading.or(Some(to.to_degrees()));
            ready = Some(planet);
        }
        if let (Some(_), Some(lon)) = (&spot, lon) {
            // There, the middle of the morning, or the hour asked for.
            let sun = preset.star.direction;
            let turned = preset.rotation.angle(view.sim_hours, planetgen_render::locked(&preset));
            view.rotation = lon.to_radians() as f32 - (sun[0].atan2(sun[2]) - args.sun.to_radians()) - turned;
        }
        if preset.rings.enabled {
            view.camera.distance = view.camera.distance.max(preset.rings.outer * 3.8);
        }

        let start = Instant::now();
        let detail = preset.detail_size(args.detail);
        let planet = ready.unwrap_or_else(|| generator.generate(&gpu.device, &gpu.queue, &preset, resolution));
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
            cam.altitude = alt.max(planetgen_render::lowest(&preset));
            cam.heading = heading.map_or(cam.heading, f64::to_radians);
            cam.tilt = args.lean.map_or(planetgen_render::GroundCam::natural_tilt(cam.altitude), f64::to_radians);
            let t = Instant::now();
            renderer.update_ground(&gpu.device, &gpu.queue, &generator, &preset, &cam, detail.min(2048), u32::MAX, 0.0);
            view.ground = Some(cam);
            renderer.look_for_standing(found);
            // A first frame finds the height of the ground under the camera.
            render_to_image(&gpu, &mut renderer, &preset, &view, 64)?;
            renderer.settle_ground(&gpu.device);
            if let Some(to) = renderer.ground_standing().filter(|_| found) {
                // On dry and level ground, a little further.
                cam.dir = to;
                if at(3).or(args.heading).is_none() { cam.heading = renderer.ground_outlook(to).unwrap_or(cam.heading); }
                renderer.look_for_standing(false);
                renderer.update_ground(&gpu.device, &gpu.queue, &generator, &preset, &cam, detail.min(2048), u32::MAX, 0.0);
                view.ground = Some(cam);
                render_to_image(&gpu, &mut renderer, &preset, &view, 64)?;
                renderer.settle_ground(&gpu.device);
            }
            // (From high over a city it is the globe that is drawn: with its patch there, as in the application.)
            if preset.is_city_world() && cam.altitude > 20_000.0 && detail > 0 {
                let mut over = view.clone();
                (over.camera.yaw, over.camera.pitch, over.camera.distance) = cam.to_orbit(&preset, &view);
                if let Some(spec) = planetgen_render::detail_patch(&preset, &over, 1.0, detail, resolution) {
                    renderer.set_patch(&gpu.device, Some(&generator.generate_patch(&gpu.device, &gpu.queue, &preset, spec)));
                }
            }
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
            let mut evolution = Evolution::default();
            let mut tremble = Tremble::default();
            for f in 0..args.frames {
                if let (false, Some(cam)) = (args.glide.is_empty(), v.ground.as_mut()) {
                    let g = |k: usize, d: f64| args.glide.get(k).copied().unwrap_or(d);
                    cam.glide(&preset, g(0, 0.0), g(1, 0.0));
                    cam.altitude = (cam.altitude * g(2, 1.0)).max(planetgen_render::lowest(&preset));
                    cam.heading += g(3, 0.0).to_radians();
                    if args.lean.is_none() { cam.lean(0.0); }
                    let cam = *cam;
                    v.time += 1.0 / 60.0;
                    let t = Instant::now();
                    renderer.update_ground(&gpu.device, &gpu.queue, &generator, &preset, &cam, detail.min(2048), 48, 1.0 / 60.0);
                    let img = render_frames(&gpu, &mut renderer, &preset, &v, args.size, 1)?;
                    let ms = t.elapsed().as_secs_f64() * 1000.0;
                    eprintln!("  image {f:>3}  {:>7.0} m  {ms:>6.1} ms  {}", cam.altitude, tremble.next(&img));
                    img.save(dir.join(format!("{stem}-f{f:03}.png")))?;
                    continue;
                }
                if let (Some(cam), true) = (&view.ground, args.swing != 0.0) {
                    let mut cam = *cam;
                    cam.heading += args.swing.to_radians() * (f as f64 / 60.0 * std::f64::consts::TAU).sin();
                    renderer.update_ground(&gpu.device, &gpu.queue, &generator, &preset, &cam, detail.min(2048), 512, 1.0 / 60.0);
                    v.ground = Some(cam);
                    let img = render_frames(&gpu, &mut renderer, &preset, &v, args.size, 1)?;
                    eprintln!("  image {f:>3}  cap {:>7.2}  sol {:.3} m", cam.heading.to_degrees(), renderer.ground_elevation());
                    img.save(dir.join(format!("{stem}-f{f:03}.png")))?;
                    continue;
                }
                if args.still_ground {
                    v.rotation = rot0 + spin0 - preset.rotation.angle(v.sim_hours, planetgen_render::locked(&preset));
                }
                let img = render_to_image(&gpu, &mut renderer, &preset, &v, args.size)?;
                let diff = prev.as_ref().map_or(0.0, |p| {
                    let s: u64 = p.as_raw().iter().zip(img.as_raw()).map(|(a, b)| a.abs_diff(*b) as u64).sum();
                    s as f64 / p.as_raw().len() as f64
                });
                eprintln!("  image {f:>3}  {:>8.2} h  ecart {diff:.3}", v.sim_hours);
                if args.sim_stats {
                    evolution.add(renderer.atmosphere_cells(&gpu.device, &gpu.queue)?);
                } else {
                    img.save(dir.join(format!("{stem}-f{f:03}.png")))?;
                }
                prev = Some(img);
                v.sim_hours += args.frame_step as f64;
            }
            if args.sim_stats {
                evolution.print(args.frame_step, preset.rotation.period, planetgen_core::facts(&preset).radius_km);
            }
            continue;
        }
        let ss = args.ssaa.clamp(1, 4);
        let mut img = render_to_image(&gpu, &mut renderer, &preset, &view, args.size * ss)?;
        planetgen_core::memory_report(&gpu.device, item);
        if ss > 1 {
            img = image::imageops::resize(&img, args.size, args.size, image::imageops::FilterType::Triangle);
        }
        eprintln!("{:<24} {:<14} {:>6} ms", preset.name, preset.code, start.elapsed().as_millis());
        if args.sim_stats {
            let cells = renderer.atmosphere_cells(&gpu.device, &gpu.queue)?;
            if let Some(c) = renderer.overturning() {
                // Latitude and longitude (eastwards) of the places where the water sinks and rises.
                let at = |v: &[[f32; 3]]| v.iter().map(|d| format!("({:.0}, {:.0})", d[1].asin().to_degrees(), d[0].atan2(d[2]).to_degrees())).collect::<Vec<_>>().join(" ");
                let warm = |pick: fn(f32, f32) -> f32| c.fields[..cells.len()].iter().map(|f| f[3] * 30.0).fold(0.0, pick);
                println!("  grande boucle : force {:.2}, plongées {}, remontées {}, mer de {:+.1} à {:+.1} °C", c.strength, at(&c.sinks), at(&c.wells), warm(f32::min), warm(f32::max));
            }
            // Mean wind towards where the planet turns (its east) by bands of 10 degrees of
            // latitude, near the ground and aloft: against it in the trade winds, with it in the
            // westerlies. (The shorter the day, the narrower the bands.)
            let side = (cells.len() as f64 / 6.0).sqrt() as u32;
            for (name, at) in [("au sol", 4), ("en altitude", 8)] {
                let mut bands = [(0.0f32, 0.0f32); 9];
                for (k, c) in cells.iter().enumerate() {
                    let d = planetgen_core::cell_dir(k, side);
                    let b = &mut bands[((d[1].asin().to_degrees().abs() / 10.0) as usize).min(8)];
                    b.0 += (c[at + 2] * d[0] - c[at] * d[2]) / (d[0] * d[0] + d[2] * d[2]).sqrt();
                    b.1 += 1.0;
                }
                let line: Vec<String> = bands.iter().map(|b| format!("{:+.1}", b.0 / b.1 * 1000.0)).collect();
                println!("  vent vers l'est {name}, de l'équateur aux pôles (mrad/h, jour de {:.0} h) : {}", preset.rotation.period, line.join(" "));
            }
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

/// How much a sequence of pictures trembles: what changes otherwise than it did just before, tile by
/// tile. A steady flight changes little; what leaps, flickers or crawls stands out.
#[derive(Default)]
struct Tremble {
    last: Vec<image::RgbaImage>,
}

impl Tremble {
    fn next(&mut self, img: &image::RgbaImage) -> String {
        const TILE: u32 = 16;
        let mut said = String::new();
        if let [a, b] = &self.last[..] {
            let (w, h) = img.dimensions();
            let mut tiles: Vec<(f32, u32, u32)> = Vec::new();
            for y in 0..h / TILE {
                for x in 0..w / TILE {
                    let mut sum = 0.0;
                    for j in 0..TILE {
                        for i in 0..TILE {
                            let l = |p: &image::RgbaImage| { let c = p.get_pixel(x * TILE + i, y * TILE + j).0; 0.3 * c[0] as f32 + 0.55 * c[1] as f32 + 0.15 * c[2] as f32 };
                            sum += (l(img) - 2.0 * l(b) + l(a)).abs();
                        }
                    }
                    tiles.push((sum / (TILE * TILE) as f32, x * TILE, y * TILE));
                }
            }
            tiles.sort_by(|a, b| b.0.total_cmp(&a.0));
            let mean = tiles.iter().map(|t| t.0).sum::<f32>() / tiles.len() as f32;
            said = format!("tremble {mean:.2}, 1 % {:.2}, most {}", tiles[tiles.len() / 100].0, tiles[..4].iter().map(|t| format!("{:.0}@{},{}", t.0, t.1, t.2)).collect::<Vec<_>>().join(" "));
        }
        if self.last.len() == 2 {
            self.last.remove(0);
        }
        self.last.push(img.clone());
        said
    }
}

/// How the simulated weather changes over a run (--frames N --sim-stats): steadiness of the
/// winds, how much of the cloud pattern never moves, temperatures and pressures by latitude.
#[derive(Default)]
struct Evolution {
    frames: Vec<Vec<[f32; planetgen_render::ATMOSPHERE_FIELDS]>>,
}

impl Evolution {
    fn add(&mut self, cells: Vec<[f32; planetgen_render::ATMOSPHERE_FIELDS]>) {
        self.frames.push(cells);
    }

    fn print(&self, step: f32, period: f32, radius_km: f64) {
        let Some(first) = self.frames.first() else { return };
        let count = self.frames.len() as f32;
        let n = (first.len() / 6).isqrt();
        let ms = radius_km as f32 / 3.6;
        let celsius = |t: f32| if t < 0.0 { 45.0 * t } else if t < 1.0 { 30.0 * t } else if t < 2.0 { 30.0 + 35.0 * (t - 1.0) } else { 65.0 + 150.0 * (t - 2.0) };
        // About as the render shows them (sim_clouds in common.wgsl): cloud water, and humid air
        // away from the highs.
        let cloud = |c: &[f32]| {
            let humid = (((c[1] / (0.065 * celsius(c[0])).exp()) - 0.3) / 0.42).clamp(0.0, 1.0) * (0.6 - c[3] / 8.0 * 0.35).clamp(0.25, 0.95);
            (c[2] / 0.1).min(1.0).max((c[12] / 0.3).min(1.0)).max(humid)
        };
        let day = (period / step).round().max(1.0) as usize;
        let len = |v: &[f32]| (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt();
        println!("  {} états, un toutes les {step} h", self.frames.len());
        println!("  latitude      part  colon  T moy  jours  T min  T max | vent m/s constance | jet m/s constance | p ecart  p min  p max | nuages (couche, convectif) hum.  sol | fixe, 24 h");
        for land in [false, true] {
            for band in (0..6).rev() {
                let cells: Vec<usize> = (0..first.len())
                    .filter(|&i| {
                        // The faces' vertical axis: sides (+-b), top and bottom (their whole face).
                        let (f, x, y) = (i / (n * n), i % n, i / n % n);
                        let a = (x as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                        let b = (y as f32 + 0.5) / n as f32 * 2.0 - 1.0;
                        let s = if f == 2 || f == 3 { 1.0 } else { b.abs() } / (1.0 + a * a + b * b).sqrt();
                        (s.asin().to_degrees() / 15.0) as usize == band && (first[i][16..19] == [0.0; 3]) == land
                    })
                    .collect();
                if cells.is_empty() {
                    continue;
                }
                let k = cells.len() as f32;
                let mut o = [0.0f32; 17];
                (o[2], o[3], o[9], o[10]) = (1e9, -1e9, 1e9, -1e9);
                for &i in &cells {
                    let series = |g: &dyn Fn(&[f32]) -> f32| -> (f32, f32) {
                        let m = self.frames.iter().map(|f| g(&f[i])).sum::<f32>() / count;
                        (m, (self.frames.iter().map(|f| (g(&f[i]) - m).powi(2)).sum::<f32>() / count).sqrt())
                    };
                    let steady = |at: usize| -> (f32, f32) {
                        let m: [f32; 3] = std::array::from_fn(|j| self.frames.iter().map(|f| f[i][at + j]).sum::<f32>() / count);
                        let s = self.frames.iter().map(|f| len(&f[i][at..at + 3])).sum::<f32>() / count;
                        (s, len(&m) / s.max(1e-9))
                    };
                    let mut t = series(&|c| celsius(c[planetgen_render::GROUND_TEMPERATURE]));
                    // From one day to another, without the days and nights.
                    let days: Vec<f32> = self.frames.chunks_exact(day).map(|d| d.iter().map(|f| celsius(f[i][planetgen_render::GROUND_TEMPERATURE])).sum::<f32>() / day as f32).collect();
                    let m = days.iter().sum::<f32>() / days.len().max(1) as f32;
                    t.1 = (days.iter().map(|x| (x - m).powi(2)).sum::<f32>() / days.len().max(1) as f32).sqrt();
                    let p = series(&|c| c[3]);
                    let (w, j) = (steady(4), steady(8));
                    for f in &self.frames {
                        let (t, p) = (celsius(f[i][planetgen_render::GROUND_TEMPERATURE]), f[i][3]);
                        o[2] = o[2].min(t);
                        o[3] = o[3].max(t);
                        o[9] = o[9].min(p);
                        o[10] = o[10].max(p);
                    }
                    for (q, x) in [(0, t.0), (1, t.1), (4, w.0 * ms), (5, w.1), (6, j.0 * ms), (7, j.1), (8, p.1), (11, series(&cloud).0), (12, series(&|c| (c[2] / 0.1).min(1.0)).0), (13, series(&|c| (c[12] / 0.3).min(1.0)).0), (14, series(&|c| c[1] / (0.065 * celsius(c[0])).exp()).0), (15, series(&|c| c[14]).0), (16, series(&|c| celsius(c[0])).0)] {
                        o[q] += x / k;
                    }
                }
                // Share of the band's cloud pattern that never moves, and how alike it is a day later.
                let own: Vec<Vec<f32>> = self.frames.iter().map(|f| cells.iter().map(|&i| cloud(&f[i])).collect()).collect();
                let m = own.iter().flatten().sum::<f32>() / count / k;
                let var = (own.iter().flatten().map(|x| (x - m).powi(2)).sum::<f32>() / count / k).max(1e-9);
                let still = (0..cells.len()).map(|c| (own.iter().map(|f| f[c]).sum::<f32>() / count - m).powi(2)).sum::<f32>() / k / var;
                let later = own.iter().zip(own.iter().skip(day)).map(|(a, b)| a.iter().zip(b).map(|(a, b)| (a - m) * (b - m)).sum::<f32>() / k).sum::<f32>()
                    / (own.len().saturating_sub(day)).max(1) as f32 / var;
                println!(
                    "  {:>2}-{:<2} {:<6} {:>4.1}%  {:>5.1}  {:>5.1}  {:>5.2}  {:>5.1}  {:>5.1} | {:>8.1}  {:>8.2} | {:>7.1}  {:>8.2} | {:>7.2}  {:>5.1}  {:>5.1} | {:>5.2}  ({:.2}, {:.2})  {:.2}  {:.2} | {still:.2}  {later:.2}",
                    band * 15, band * 15 + 15, if land { "terre" } else { "mer" }, k / first.len() as f32 * 100.0,
                    o[16], o[0], o[1], o[2], o[3], o[4], o[5], o[6], o[7], o[8], o[9], o[10], o[11], o[12], o[13], o[14], o[15]
                );
            }
        }
        let mean_t = |f: &[[f32; planetgen_render::ATMOSPHERE_FIELDS]]| f.iter().map(|c| celsius(c[0])).sum::<f32>() / f.len() as f32;
        println!("  colonne d'air, moyenne : {:.2} °C au début, {:.2} à la fin", mean_t(first), mean_t(&self.frames[self.frames.len() - 1]));
        // The share of the cloud pattern that is always there: variance of its mean over time.
        let all: Vec<Vec<f32>> = self.frames.iter().map(|f| f.iter().map(|c| cloud(c)).collect()).collect();
        let cells = first.len() as f32;
        let mean = all.iter().flatten().sum::<f32>() / count / cells;
        let still = (0..first.len()).map(|i| (all.iter().map(|f| f[i]).sum::<f32>() / count - mean).powi(2)).sum::<f32>() / cells;
        let total = all.iter().flatten().map(|x| (x - mean).powi(2)).sum::<f32>() / count / cells;
        println!("  nuages : couverture {mean:.3}, part immobile du motif {:.2}", still / total.max(1e-9));
        for hours in [6.0f32, 12.0, 24.0, 48.0, 96.0] {
            let lag = (hours / step).round() as usize;
            if lag == 0 || lag >= all.len() {
                continue;
            }
            let pairs = (all.len() - lag) as f32;
            let c = (0..all.len() - lag).map(|k| all[k].iter().zip(&all[k + lag]).map(|(a, b)| (a - mean) * (b - mean)).sum::<f32>()).sum::<f32>() / pairs / cells;
            println!("    ressemblance après {hours:>3} h : {:.2}", c / total.max(1e-9));
        }
        let last = &self.frames[self.frames.len() - 1];
        let mut sea: Vec<f32> = last.iter().map(|c| len(&c[16..19]) * ms).filter(|&v| v > 0.0).collect();
        sea.sort_by(f32::total_cmp);
        if let Some(top) = sea.last() {
            println!("  courants : médiane {:.3} m/s, p90 {:.3}, p99 {:.3}, max {top:.3}", sea[sea.len() / 2], sea[sea.len() * 9 / 10], sea[sea.len() * 99 / 100]);
        }
    }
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
            v.sim_hours += k as f64 * 24.0 / 300.0;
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
    // (A view of the ground grows finer with each frame, up to a point.)
    render_frames(gpu, renderer, preset, view, size, 48)
}

/// The picture after at most `frames` frames.
fn render_frames(gpu: &Gpu, renderer: &mut Renderer, preset: &Preset, view: &View, size: u32, frames: u32) -> anyhow::Result<image::RgbaImage> {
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

    for _ in 0..frames {
        let mut encoder = device.create_command_encoder(&Default::default());
        renderer.render(device, &gpu.queue, &mut encoder, &target_view, size, size, preset, view);
        gpu.queue.submit([encoder.finish()]);
        device.poll(wgpu::PollType::wait_indefinitely())?;
        if size <= 64 || !renderer.settling() {
            break;
        }
    }
    let mut encoder = device.create_command_encoder(&Default::default());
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
    println!("{}  {}  {} {} ({}), {:.0} K, {:.2} M☉, {:.2} R☉, {} L☉, âge {:.1} Ga, [Fe/H] {:+.2}",
        sys.code(), sys.name, if sys.is_brown_dwarf() { "naine brune" } else { "étoile" }, sys.star_body().code, st.spectral, st.temperature, st.mass_sun, st.radius_sun,
        if st.luminosity < 0.001 { format!("{:.1e}", st.luminosity) } else { format!("{:.3}", st.luminosity) }, sys.age_gyr, sys.metallicity);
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
