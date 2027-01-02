#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]

//! planetgen: interactive planet generator; `planetgen rendu …` renders pictures instead (planetgen-cli).
//!
//! Left panel: presets and the main parameters, regenerated live. Centre: the planet,
//! drag to orbit, scroll to zoom, ZQSD to travel over the surface (Ctrl + scroll: its speed).

use std::path::{Path, PathBuf};

use eframe::egui;
use eframe::egui_wgpu;
use eframe::wgpu;
use planetgen_core::{
    ARCHETYPES, BodyClass, ColorPart, Generator, MapMaker, MapMode, MapStats, PatchJob, PatchSpec, PlanetTextures, Preset, Projection, Rgb,
    CITY_LAYOUTS, HEX_GRID_MAX, HEX_WIDTH_RANGE, MEGA_SHAPES, hex_grid_cells, apparent_size, body_class, facts, parse_code, styles,
};

mod crash;
mod headless;
mod edition;
mod envoi;
mod flight;
mod contemplation;
mod landing;
mod lights;
mod gallery;
mod info;
mod loading;
mod perch;
mod recherche;
mod sky;
mod system_view;
mod types;
mod variants;
use planetgen_render::{GROUND_BELOW, GroundCam, Layer, Legend, Programs, Renderer, View, axis_tilt, detail_patch, spin_angle};

/// Nearer than this (planet radii) the ground of a world is made ready: well before one gets there, so that
/// the way down never waits for it.
const PREPARE_BELOW: f32 = 12.0;
/// Turn of the camera on itself with the right button, radians per point.
const LOOK_SPEED: f32 = 0.002;
const OUTPUT_FORMAT: wgpu::TextureFormat = wgpu::TextureFormat::Rgba8UnormSrgb;
/// The same pictures as egui is to read them: it takes what it finds for colours as the screen has them, not for amounts of
/// light. (Read as `OUTPUT_FORMAT` they came out far too dark.)
const SHOWN_FORMAT: wgpu::TextureFormat = wgpu::TextureFormat::Rgba8Unorm;
fn shown(texture: &wgpu::Texture) -> wgpu::TextureView {
    texture.create_view(&wgpu::TextureViewDescriptor { format: Some(SHOWN_FORMAT), ..Default::default() })
}
/// Texels per cube face while a slider is being dragged.
const PREVIEW_RESOLUTION: u32 = 512;

/// Générateur de planètes. Sans option : la fenêtre, sur un système tiré au hasard. Les
/// autres options servent surtout aux captures (`--screenshot`). `planetgen rendu --help` : les rendus en PNG.
#[derive(clap::Parser, Clone)]
#[command(name = "planetgen", version, allow_negative_numbers = true)]
struct Args {
    /// Code du système montré.
    #[arg(long, value_parser = planetgen_core::StarSystem::from_code)]
    system: Option<planetgen_core::StarSystem>,
    /// Vue : planche, plan, planète seule (ou le corps de --select), système en 3D.
    #[arg(long, value_parser = ["relatif", "complet", "full", "planete", "planet", "systeme"])]
    mode: Option<String>,
    /// Numéro du corps choisi.
    #[arg(long)]
    select: Option<u32>,
    /// LxH, en points.
    #[arg(long, value_parser = |s: &str| list::<f32, 2>(s, 'x'))]
    size: Option<[f32; 2]>,
    /// Enregistre l'image une fois tout dessiné, sans fenêtre, puis quitte.
    #[arg(long)]
    screenshot: Option<PathBuf>,
    /// Pixels par point de la capture (1 par défaut).
    #[arg(long)]
    scale: Option<f32>,
    /// Images dessinées au moins avant la capture (pour voir une mise en page qui dérive).
    #[arg(long)]
    frames: Option<u32>,
    /// Distance de la caméra au centre, en rayons.
    #[arg(long)]
    distance: Option<f32>,
    /// BANDE:Z : une bande de la planche (0 tailles, 1 distances, 2 mondes) grossie en son centre.
    #[arg(long, value_parser = zoom)]
    zoom: Option<(usize, f32)>,
    /// La simulation tourne à tant de fois le temps réel (avec --screenshot).
    #[arg(long = "lecture", alias = "play")]
    play: Option<f32>,
    /// K, ou K:DEPUIS:P : la bande de la planche devant (0 à 2), prise en cours de passage (P de
    /// 0 à 1) depuis une autre.
    #[arg(long = "onglet", alias = "tab", value_parser = tab)]
    tab: Option<Tab>,
    /// Caméra tournée de cet angle (radians).
    #[arg(long = "cap", alias = "yaw")]
    yaw: Option<f32>,
    /// Caméra levée de cet angle (radians).
    #[arg(long = "hauteur", alias = "pitch")]
    pitch: Option<f32>,
    /// Calque affiché, par sa place dans le menu (0 : aucun).
    #[arg(long = "calque", alias = "layer", value_parser = layer)]
    layer: Option<Layer>,
    /// Vol à tant de mètres du sol (tous les mondes solides).
    #[arg(long)]
    altitude: Option<f64>,
    /// Code d'une planète, seule (avec --mode planete).
    #[arg(long, value_parser = Preset::from_code)]
    code: Option<Preset>,
    /// LAT,LON,ALT,CAP : vol à cet endroit (degrés, mètres).
    #[arg(long = "lieu", allow_hyphen_values = true, value_parser = |s: &str| list::<f64, 4>(s, ','))]
    place: Option<[f64; 4]>,
    /// Z:60,-:20 : une fois tout là, touches tenues ou molette tournée (+ haut, - bas, . rien)
    /// pendant tant d'images chacune, une image après chacune (FICHIER-01.png et suivants).
    #[arg(long = "gestes", allow_hyphen_values = true, value_delimiter = ',', value_parser = pair::<char, u32>)]
    moves: Vec<(char, u32)>,
    /// Le bouton de ce nom enfoncé, jusqu'au sol.
    #[arg(long = "se-poser")]
    land: bool,
    /// Ces mots cherchés dans la ville (touche X), puis le vol jusqu'au plus proche.
    #[arg(long = "chercher")]
    search: Option<String>,
    /// SECS:TOUTES : le mode contemplatif si longtemps, une image de temps en temps
    /// (FICHIER-01.png et suivants), le chemin de la caméra dans FICHIER.csv.
    #[arg(long = "contempler", value_parser = pair::<f32, f32>)]
    contemplate: Option<(f32, f32)>,
    /// L'horloge avancée jusqu'à la prochaine éclipse.
    #[arg(long)]
    eclipse: bool,
    /// L'horloge du système à ce jour.
    #[arg(long = "jour", alias = "day")]
    day: Option<f64>,
    /// X0,Y0,X1,Y1 : la souris enfoncée en un point, menée à l'autre, encore tenue à la capture.
    #[arg(long, allow_hyphen_values = true, value_parser = |s: &str| list::<f32, 4>(s, ','))]
    drag: Option<[f32; 4]>,
    /// Ce glissement avec le bouton droit.
    #[arg(long = "clic-droit")]
    right_drag: bool,
    /// Ce glissement avec Ctrl.
    #[arg(long = "ctrl")]
    ctrl_drag: bool,
    /// Un clic du milieu après ce glissement.
    #[arg(long = "recentrer")]
    recentre: bool,
    /// Ce glissement relâché avant la capture.
    #[arg(long)]
    drop: bool,
    /// ZD ou ZD:N : ces touches tenues 30 images, après N crans de Ctrl + molette au milieu de la
    /// fenêtre. Ou une touche par son nom : F2, Escape.
    #[arg(long = "touches", alias = "keys", value_parser = keys)]
    keys: Option<(String, f32)>,
    /// X,Y:X,Y : des clics l'un après l'autre (les menus restent ouverts pour la capture).
    #[arg(long = "clics", value_delimiter = ':', value_parser = |s: &str| list::<f32, 2>(s, ','))]
    clicks: Vec<[f32; 2]>,
    /// Ces clics aussi vite qu'un double ou un triple clic.
    #[arg(long = "rapides")]
    quick: bool,
    /// Dessine la planche des images de types (voir types.rs), puis quitte.
    #[arg(long = "icones")]
    icons: Option<PathBuf>,
    /// Tous les mondes sous la lumière de la Terre.
    #[arg(long = "lumiere-relative", alias = "relative-light")]
    relative_light: bool,
    /// La galerie d'une planète par type, ouverte.
    #[arg(long = "par-type")]
    gallery: bool,
    /// Le mode capture : rien par-dessus l'image.
    #[arg(long = "sans-interface")]
    bare: bool,
    /// L'écran de chargement, rendu à ce point (0 à 1), avec --screenshot.
    #[arg(long = "chargement")]
    loading: Option<f32>,
    /// A,B : la lumière réglée à la main (lights.rs), sa fenêtre ouverte.
    #[arg(long = "lumieres", value_parser = |s: &str| list(s, ',').map(|[around, towns]| planetgen_render::Lights { around, towns }))]
    lights: Option<planetgen_render::Lights>,
    /// Plante exprès, pour essayer les rapports (voir `crash::test`).
    #[arg(long)]
    test_crash: Option<String>,
}

/// `N` values between separators.
fn list<T: std::str::FromStr, const N: usize>(s: &str, by: char) -> Result<[T; N], String> {
    let v: Option<Vec<T>> = s.split(by).map(|x| x.trim().parse().ok()).collect();
    v.and_then(|v| v.try_into().ok()).ok_or_else(|| format!("il faut {N} valeurs séparées par « {by} »"))
}

/// `A:B`.
fn pair<A: std::str::FromStr, B: std::str::FromStr>(s: &str) -> Result<(A, B), String> {
    s.split_once(':').and_then(|(a, b)| Some((a.parse().ok()?, b.parse().ok()?))).ok_or_else(|| "il faut deux valeurs séparées par « : »".into())
}

/// A band of the plate.
fn band(s: &str) -> Result<usize, String> {
    s.parse().ok().filter(|k| *k < 3).ok_or_else(|| "les bandes vont de 0 à 2".into())
}

fn zoom(s: &str) -> Result<(usize, f32), String> {
    let (k, z) = pair::<String, f32>(s)?;
    Ok((band(&k)?, z))
}

/// The band in front; where it comes from and how far it is, if caught on the way.
type Tab = (usize, Option<(usize, f32)>);

fn tab(s: &str) -> Result<Tab, String> {
    match s.split_once(':') {
        Some((k, from)) => Ok((band(k)?, Some(zoom(from)?))),
        None => Ok((band(s)?, None)),
    }
}

fn layer(s: &str) -> Result<Layer, String> {
    s.parse().ok().and_then(|k: usize| Layer::ALL.get(k).copied()).ok_or_else(|| format!("les calques vont de 0 à {}", Layer::ALL.len() - 1))
}

fn keys(s: &str) -> Result<(String, f32), String> {
    if s.contains(':') { pair(s) } else { Ok((s.to_owned(), 0.0)) }
}

fn main() -> eframe::Result<()> {
    if std::env::args_os().nth(1).is_some_and(|a| a == "rendu") {
        // A program with a window has no console of its own: what is printed goes to the one it was called from.
        #[cfg(windows)]
        unsafe {
            windows_sys::Win32::System::Console::AttachConsole(windows_sys::Win32::System::Console::ATTACH_PARENT_PROCESS);
        }
        if let Err(e) = planetgen_cli::run(std::env::args_os().skip(1)) {
            eprintln!("Error: {e:?}");
            std::process::exit(1);
        }
        return Ok(());
    }
    let a = <Args as clap::Parser>::parse();
    if let Some(path) = &a.icons {
        if let Err(e) = headless::type_sheet(path) {
            eprintln!("planche impossible : {e:#}");
            std::process::exit(1);
        }
        return Ok(());
    }
    crash::init(a.screenshot.is_none());
    if let Some(kind) = a.test_crash.as_deref().filter(|_| a.screenshot.is_none()) {
        crash::test(kind);
        return Ok(());
    }
    if a.screenshot.is_some() {
        // Rendered off screen, no window: the image is written and the program ends.
        if let Err(e) = headless::run(&a) {
            eprintln!("capture impossible : {e:#}");
            std::process::exit(1);
        }
        return Ok(());
    }
    // The device egui would ask for, with the cache of compiled shaders besides.
    let mut wgpu_options = eframe::egui_wgpu::WgpuConfiguration::default();
    if let eframe::egui_wgpu::WgpuSetup::CreateNew(setup) = &mut wgpu_options.wgpu_setup {
        setup.instance_descriptor.flags = planetgen_core::unchecked(setup.instance_descriptor.flags);
        let usual = setup.device_descriptor.clone();
        setup.device_descriptor = std::sync::Arc::new(move |adapter| {
            let mut d = usual(adapter);
            d.required_features |= planetgen_core::pipelines::cache_features(adapter);
            // (The ground view reads a few textures more than the usual sixteen.)
            d.memory_hints = eframe::wgpu::MemoryHints::MemoryUsage;
            // (The buildings of a city in one buffer: more than the usual 256 MB. As in Gpu::headless.)
            d.required_limits.max_buffer_size = adapter.limits().max_buffer_size.clamp(256 << 20, 1 << 30);
            d.required_limits.max_sampled_textures_per_shader_stage = adapter.limits().max_sampled_textures_per_shader_stage.clamp(16, 32);
            d
        });
    }
    let options = eframe::NativeOptions {
        renderer: eframe::Renderer::Wgpu,
        wgpu_options,
        viewport: egui::ViewportBuilder::default()
            .with_title("planetgen")
            .with_icon(window_icon())
            .with_inner_size(a.size.unwrap_or([1500.0, 940.0])),
        ..Default::default()
    };
    let ended = eframe::run_native("planetgen", options, Box::new(|cc| Ok(Box::new(loading::Launch::new(cc)?))));
    match &ended {
        Ok(()) => {
            crash::event("Fermeture normale de la fenêtre");
            crash::end_session();
        }
        // Without a console, the window would just never show.
        Err(e) => crash::fatal(&format!("L'application n'a pas pu s'ouvrir ou s'est arrêtée : {e}")),
    }
    ended
}

/// The logo in the title bar and the taskbar, in its version for small sizes. Made with the
/// .ico by assets/logo/icone.py.
fn window_icon() -> egui::IconData {
    let icon = image::load_from_memory(include_bytes!("../assets/icone-fenetre.png")).expect("icon built in").to_rgba8();
    egui::IconData { width: icon.width(), height: icon.height(), rgba: icon.into_raw() }
}

struct Viewport {
    size: [u32; 2],
    _texture: wgpu::Texture,
    view: wgpu::TextureView,
    id: egui::TextureId,
}

struct App {
    generator: Generator,
    /// What every renderer here is made from.
    programs: Programs,
    renderer: Renderer,
    preset: Preset,
    view: View,
    /// The window of the light set by hand (lights.rs), and what the disk holds of it.
    lights_open: bool,
    /// What the key K changes for good (edition.rs).
    edition: edition::Edition,
    lights_kept: Option<planetgen_render::Lights>,
    /// What is looked for in a city (recherche.rs).
    search: recherche::Search,
    resolution: u32,
    /// Resolution the current fields were generated at: lower while a slider is dragged.
    generated_res: u32,
    dirty: bool,
    presets_dir: PathBuf,
    presets: Vec<types::Saved>,
    /// Small pictures of the planet types, for the menus.
    icons: types::Icons,
    /// One planet per type, and the types the user calls habitable.
    gallery: gallery::Gallery,
    viewport: Option<Viewport>,
    status: String,
    /// Text of the planet code field: the exact code of the planet as it is, unless the
    /// user is typing one.
    code_input: String,
    /// Play: the simulation runs (the planet turns, clouds move and change, volcanoes erupt,
    /// storms flash, stars flare).
    playing: bool,
    /// Simulation speed: simulated seconds per second of real time (×1: real time).
    sim_speed: f32,
    /// The orbit of the body in the editor, when it comes from the system: the length of its
    /// year (the seasons go round with it while playing) and how its distance to the star,
    /// hence its light, changes along it.
    year: Option<Year>,
    /// The generated fields, kept for the world map and the surface statistics.
    planet: Option<PlanetTextures>,
    maps: MapMaker,
    stats: Option<MapStats>,
    map: MapWindow,
    /// Local high-resolution patch over the region in view (0: off), and when the camera
    /// last moved: the patch is regenerated once it has been still for a moment.
    detail_size: u32,
    patch: Option<PatchSpec>,
    /// A patch being generated a band of rows per frame, so the view never freezes.
    patch_job: Option<PatchJob>,
    /// Rows of the patch generated per frame, adjusted to keep the frame rate up.
    patch_rows: u32,
    /// When the shown patch arrived (it fades in over the cube), while it fades.
    patch_fade_start: Option<f64>,
    last_move: f64,
    last_camera: [f32; 9],
    /// How much further than by itself the camera of the low flight leans (radians), and
    /// whether its ground is still on the way.
    lean: f64,
    /// Of that, what it still has to lose, having been told to count its altitude from elsewhere.
    lean_left: f64,
    /// The plate or the roof of a city one stands on, and how far the nearest thing to bump into is, metres.
    perch: Option<perch::Perch>,
    solid_away: Option<f64>,
    ground_busy: bool,
    /// The camera is turning back towards the planet's centre (middle button).
    recentring: bool,
    /// Speed of the travel with the keys (within `TRAVEL`), and until when the orbit view
    /// shows it.
    travel_speed: f64,
    travel_shown: f64,
    aspect: f32,
    /// What the viewport image was last rendered from: when nothing has changed (the UI
    /// repaints for a hover, a tooltip...), the image is kept instead of rendered again.
    last_render: Option<RenderKey>,
    /// Bumped whenever the renderer is given new planet fields or a new detail patch.
    scene_serial: u64,
    /// The star system (the default view) or the planet editor.
    mode: Mode,
    system: system_view::SystemUi,
    /// The system body being edited in the planet editor, if any.
    editing: Option<u32>,
    /// The user has changed the body at the centre, and its code before that. (The settings
    /// alone also move values out of their range back into it: that is no change of theirs.)
    edited: bool,
    opened: String,
    /// The system's code when the body was opened.
    home: String,
    /// The planet of no system that was in the editor before the system's bodies.
    alone: Option<Preset>,
    /// The planets replaced by another one in the editor, the latest last, to go back to: the
    /// body each was (none: a planet of its own), itself and its year.
    replaced: Vec<(Option<u32>, Preset, Option<Year>)>,
    /// The camera on its way to a body, and the double click a third one may still follow.
    flight: Option<flight::Flight>,
    /// The way down to the ground, and the places landed on so far.
    descent: Option<landing::Descent>,
    landings: u32,
    /// The camera goes about by itself (key C).
    contemplation: Option<contemplation::Contemplation>,
    /// Asked to land (the button), until the next frame has the GPU at hand.
    set_down: bool,
    chain: Option<Chain>,
    /// A word to the user in the top bar, for so many seconds more.
    notice: Option<(String, f32)>,
    /// The widest other body in the view (a moon's planet, a planet's moon), rendered in 3D
    /// with the same camera; and the edited body alone, to lay over what is behind it.
    neighbour: Option<Neighbour>,
    neighbour_view: Option<Viewport>,
    body_view: Option<Viewport>,
    /// A system body in the editor lives in its system: the system's day when the editor's
    /// clock (`View::sim_hours`) was at 0, so both run together.
    days0: f64,
    /// Its sky at the current moment: the star, worlds and moons, season, light, eclipses.
    sky: Option<sky::Sky>,
    /// The body's own season and the light's share of its mean value in use, so that
    /// applying it to the system writes the body back as it was, not the moment's sky.
    edit_season: f32,
    light_scale: f32,
    /// The light at the mean distance (the body's own value, or the user's), and the value
    /// last given to the preset from it: a different one there is the user's change.
    base_intensity: f32,
    set_intensity: f32,
    /// Names of the bodies in the sky; the system shown in a corner.
    sky_names: bool,
    sky_inset: bool,
    /// Lens effects around the star: spikes and ghosts.
    lens_flares: bool,
    /// The movement round the star is shown: the orbit, the dust going by, and the camera at
    /// rest in space while it plays, so the star goes round and the light with it.
    orbit_motion: bool,
    motion: Option<sky::Motion>,
    /// How the sky was turned at the last frame (none: do not follow from there), and the
    /// dust gone past.
    sky_yaw: Option<f64>,
    dust: glam::DVec3,
    /// The report of a previous session that ended badly, until the user closes the notice.
    crash_notice: Option<PathBuf>,
    /// The capture mode: the picture alone, without panels, names or lines, and until when
    /// the word on how to leave it shows.
    bare: bool,
    bare_hint: f64,
    /// The system, view and body last noted for the crash reports.
    noted: (String, Mode, Option<u32>),
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Mode {
    System,
    Planet,
}

/// Farthest the editor's camera goes: for a planet alone, in its radii; in a system, 5 000 AU
/// in km (the whole system is then a point).
const MAX_DISTANCE: f32 = 20_000.0;
const MAX_DISTANCE_KM: f64 = 7.5e11;
/// Texels per cube face of a neighbour's fields.
const NEIGHBOUR_RESOLUTION: u32 = 1024;
/// Below this height a city is drawn from its own map alone (`on_chart` in planet_city.wgsl), metres.
const CITY_MAPPED: f64 = 165_000.0;
/// Farthest the 3D renderer is asked for: the planet is then smaller than a pixel.
const MAX_RENDERED: f32 = 2000.0;
/// Slowest and fastest travel with the keys, times the pace that suits the altitude.
const TRAVEL: [f64; 2] = [0.05, 20.0];

/// A double click on a body, until it is too late for a third click. Counted in frames' time,
/// each taken for short: opening the body can hold one for longer than a click.
struct Chain {
    id: u32,
    at: egui::Pos2,
    left: f32,
}

/// Another body of the system, in 3D.
struct Neighbour {
    id: u32,
    key: String,
    renderer: Renderer,
}

/// A seed of its own for each launch: the system shown at start is a new one every time.
fn launch_seed() -> u32 {
    let t = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_nanos() as u64).unwrap_or(0);
    let x = t ^ (std::process::id() as u64).rotate_left(32);
    (x.wrapping_mul(0x9e37_79b9_7f4a_7c15) >> 32) as u32
}

#[derive(PartialEq)]
struct RenderKey {
    preset: String,
    relative: bool,
    view: [f32; 17],
    lights: planetgen_render::Lights,
    ground: Option<GroundCam>,
    interactive: bool,
    size: [u32; 2],
    scene: u64,
    star: Option<planetgen_render::StarView>,
    gaze: Option<[glam::Vec3; 3]>,
    /// The other stars, and the light of the second one.
    suns: ([Option<planetgen_render::StarView>; 2], Option<planetgen_render::Shine>),
    /// The neighbour drawn, and whether the body has its own layer.
    layers: (Option<u32>, bool),
}

/// The world map window: options, preview and export.
struct MapWindow {
    open: bool,
    projection: Projection,
    mode: MapMode,
    graticule: bool,
    export_width: u32,
    texture: Option<egui::TextureHandle>,
    dirty: bool,
    status: String,
}

impl App {
    /// The app on a GPU and an egui context (a window's, or an off-screen one), which has the
    /// fonts already. Takes seconds, more when the shaders are not in their cache: a window
    /// leaves it to a thread (loading.rs).
    fn create(ctx: &egui::Context, rs: &egui_wgpu::RenderState) -> anyhow::Result<Self> {
        let presets_dir = find_presets_dir();
        let presets = types::list_presets(&presets_dir);
        let preset = Preset::generate(&ARCHETYPES[0], 0x2c4d2c02).simulated().faulted();
        let code_input = preset.exact_code();
        let a = <Args as clap::Parser>::parse();
        let sys = a
            .system
            .unwrap_or_else(|| planetgen_core::StarSystem::random(launch_seed(), None).simulated().faulted());
        let systems_dir = presets_dir.parent().map_or_else(|| PathBuf::from("systemes"), |p| p.join("systemes"));
        // Every shader the first pictures need, all at once.
        let device = &rs.device;
        let mut worlds: Vec<&Preset> = sys.bodies.iter().map(|b| &b.preset).collect();
        worlds.push(&preset);
        let (generator, maps, programs) = std::thread::scope(|s| {
            let generator = s.spawn(|| {
                let g = Generator::new(device);
                g.ready(device, &rs.queue, &worlds);
                g
            });
            let maps = s.spawn(|| MapMaker::new(device));
            let programs = Programs::new(device, OUTPUT_FORMAT);
            (generator.join().expect("generator"), maps.join().expect("maps"), programs)
        });
        // The ones of the other worlds follow in the background.
        generator.prepare(device);
        let mut system = system_view::SystemUi::new(&rs.device, &programs, sys, systems_dir);
        system.selected = a.select;
        system.set_relative_light(a.relative_light);
        if let Some(d) = a.day {
            system.days = d;
        }
        if let Some((k, z)) = a.zoom {
            system.set_band_zoom(k, z);
        }
        if let Some((k, from)) = a.tab {
            system.set_tab(k, from);
        }
        let mut gallery = gallery::Gallery::new(presets_dir.parent().map(Path::to_path_buf).unwrap_or_default());
        gallery.open = a.gallery;
        let mode = match a.mode.as_deref() {
            Some("planete" | "planet") => Mode::Planet,
            Some("complet" | "full") => {
                system.mode = system_view::SysMode::Full;
                Mode::System
            }
            _ => Mode::System,
        };
        Ok(App {
            mode,
            system,
            editing: None,
            edited: false,
            opened: String::new(),
            home: String::new(),
            alone: None,
            replaced: Vec::new(),
            flight: None,
            descent: None,
            landings: 0,
            contemplation: None,
            set_down: false,
            chain: None,
            notice: None,
            neighbour: None,
            neighbour_view: None,
            body_view: None,
            days0: 0.0,
            sky: None,
            edit_season: 0.0,
            light_scale: 1.0,
            base_intensity: 0.0,
            set_intensity: f32::NAN,
            sky_names: true,
            sky_inset: true,
            lens_flares: true,
            orbit_motion: true,
            motion: None,
            sky_yaw: None,
            lean: 0.0,
            lean_left: 0.0,
            perch: None,
            solid_away: None,
            recentring: false,
            ground_busy: false,
            dust: glam::DVec3::ZERO,
            crash_notice: None,
            bare: a.bare,
            bare_hint: 0.0,
            noted: (String::new(), Mode::System, None),
            generator,
            renderer: Renderer::with(&rs.device, &programs),
            programs,
            preset,
            view: View { lights: a.lights.unwrap_or_else(|| if a.screenshot.is_none() { lights::load() } else { Default::default() }), ..View::default() },
            lights_open: a.lights.is_some(),
            edition: edition::Edition::new(a.screenshot.is_some()),
            lights_kept: None,
            search: Default::default(),
            resolution: 2048,
            generated_res: 0,
            dirty: true,
            presets_dir,
            presets,
            icons: types::Icons::new(ctx)?,
            gallery,
            viewport: None,
            status: String::new(),
            code_input,
            playing: false,
            sim_speed: 1.0,
            year: None,
            planet: None,
            detail_size: 4096,
            patch: None,
            patch_job: None,
            patch_rows: 64,
            patch_fade_start: None,
            last_move: 0.0,
            last_camera: [0.0; 9],
            travel_speed: 1.0,
            travel_shown: 0.0,
            aspect: 1.5,
            last_render: None,
            scene_serial: 0,
            maps,
            stats: None,
            map: MapWindow {
                open: false,
                projection: Projection::Mercator,
                mode: MapMode::Satellite,
                graticule: false,
                export_width: 8192,
                texture: None,
                dirty: true,
                status: String::new(),
            },
        })
    }

    /// The view panel (bottom of the right sidebar): playing the simulation, its speed and
    /// clock, and the climate layers with their legend.
    fn view_controls(&mut self, ui: &mut egui::Ui) {
        ui.add_space(4.0);
        ui.heading("Vue");
        // Narrower rails: the sidebar is narrower than the controls on the left.
        ui.spacing_mut().slider_width = 120.0;
        ui.horizontal(|ui| {
            // (Plain words: the app's fonts have no play or pause symbols.)
            let label = if self.playing { "Pause" } else { "Lecture" };
            if ui
                .add(egui::Button::new(label).min_size(egui::vec2(64.0, 0.0)))
                .on_hover_text("Lance ou arrête la simulation : rotation, nuages et orages, éruptions, éruptions stellaires (Espace)")
                .clicked()
            {
                self.playing = !self.playing;
            }
            ui.add(
                egui::Slider::new(&mut self.sim_speed, 0.25..=3_000_000.0)
                    .logarithmic(true)
                    .custom_formatter(|v, _| {
                        if v < 1.0 {
                            format!("×{v:.2}")
                        } else if v < 20.0 {
                            format!("×{v:.1}")
                        } else {
                            // Thousands grouped: ×10 000, ×1 000 000.
                            let n = v.round() as u64;
                            if n >= 1_000_000 {
                                format!("×{} {:03} {:03}", n / 1_000_000, n / 1000 % 1000, n % 1000)
                            } else if n >= 1000 {
                                format!("×{} {:03}", n / 1000, n % 1000)
                            } else {
                                format!("×{n}")
                            }
                        }
                    })
                    .custom_parser(|t| t.trim().trim_start_matches(['×', 'x']).replace([' ', '\u{a0}'], "").replace(',', ".").parse().ok()),
            )
            .on_hover_text(
                "Vitesse de la simulation. ×1 : temps réel. ×3 600 : une heure par seconde (une Terre tourne en 24 s). ×86 400 : un jour par seconde. ×3 000 000 : un mois par seconde, pour voir les lunes et les saisons tourner",
            );
        });
        // Display layers: the simulated climate drawn over the globe.
        let solid = !self.preset.gas.enabled && !self.preset.stellar.enabled;
        if !solid {
            self.view.layer = Layer::Normal;
        }
        ui.add_enabled_ui(solid, |ui| {
            ui.horizontal(|ui| {
                egui::ComboBox::from_label("Affichage")
                    .selected_text(self.view.layer.name())
                    .show_ui(ui, |ui| {
                        for l in Layer::ALL {
                            ui.selectable_value(&mut self.view.layer, l, l.name());
                        }
                    })
                    .response
                    .on_hover_text("Cartes du climat simulé sur le globe, en direct pendant la lecture");
                if self.view.layer != Layer::Normal {
                    ui.add(egui::Slider::new(&mut self.view.layer_opacity, 0.2..=1.0).show_value(false))
                        .on_hover_text("Opacité de la carte");
                }
            });
        });
        if let Some(lg) = self.view.layer.legend() {
            legend(ui, &lg);
        }
        if self.editing.is_some() {
            ui.checkbox(&mut self.orbit_motion, "Orbites et mouvement").on_hover_text("Les orbites à l'échelle réelle (celle d'une lune autour de sa planète, celles des mondes quand on s'éloigne), la poussière traversée et, pendant la lecture, une caméra immobile dans l'espace : l'étoile et la lumière font le tour de la planète au fil de l'année");
            if let Some(m) = self.motion.as_ref().filter(|_| self.orbit_motion) {
                // A moon's turn is short: a minute; a year, three.
                let turn = m.period * 86400.0 / if m.around.is_some() { 60.0 } else { 180.0 };
                let (km_s, around) = (m.km_s, m.around.clone().unwrap_or_else(|| "l'étoile".into()));
                ui.horizontal(|ui| {
                    if ui.button("Suivre l'orbite").on_hover_text("Lance la lecture à la vitesse où une année dure trois minutes, ou le tour d'une lune une minute").clicked() {
                        self.sim_speed = (turn as f32).clamp(1.0, 3_000_000.0);
                        self.playing = true;
                    }
                    ui.small(format!("{} km/s autour de {around}", info::num(km_s, 1))).on_hover_text("Vitesse sur l'orbite");
                });
            }
            ui.horizontal_wrapped(|ui| {
                ui.checkbox(&mut self.sky_names, "Repères et noms").on_hover_text("Un point et un nom sur l'étoile, les autres planètes et les lunes ; ceux hors du champ sont indiqués au bord de la vue");
                ui.checkbox(&mut self.sky_inset, "Système en médaillon").on_hover_text("Le système complet dans un coin de la vue, sur la même horloge");
            });
            ui.checkbox(&mut self.lens_flares, "Effets de flare").on_hover_text("Aigrettes de diffraction et reflets d'objectif quand l'étoile est dans le champ ; son éclat suit toujours sa luminosité et sa distance");
            if ui.button("Prochaine éclipse").on_hover_text("Avance l'horloge du système jusqu'à la prochaine ombre d'une lune sur la planète, ou de la planète sur une lune (dans les deux ans)").clicked() {
                self.jump_to_eclipse();
            }
        }
        let secs = (self.view.sim_hours.max(0.0) * 3600.0) as u64;
        ui.horizontal(|ui| {
            ui.small(format!(
                "Jour {}, {:02} h {:02} min {:02} s",
                secs / 86400 + 1,
                secs / 3600 % 24,
                secs / 60 % 60,
                secs % 60
            ))
            .on_hover_text("Temps simulé depuis le début");
            if self.editing.is_some() {
                ui.small(format!("· jour {} du système", info::num(self.days0 + self.view.sim_hours / 24.0, 1)))
                    .on_hover_text("L'horloge du système : orbites, lunes et saisons avancent avec la simulation");
            }
            if ui.small_button("Remettre à 0").on_hover_text("Revenir au temps 0 de la simulation").clicked() {
                self.view.sim_hours = 0.0;
                self.view.time = 0.0;
                self.sky_yaw = None;
            }
        });
        ui.add_space(4.0);
    }

    fn controls(&mut self, ui: &mut egui::Ui) {
        let before = self.preset.to_json();
        let gen_before = generation_key(&self.preset);
        let res_before = self.resolution;
        // Longer rails: finer steps per pixel, easier to aim.
        ui.spacing_mut().slider_width = 170.0;

        ui.heading("Planète");
        ui.horizontal(|ui| {
            let label = if self.map.open { "🗺 Fermer la carte" } else { "🗺 Carte du monde" };
            let enabled = !self.preset.gas.enabled && !self.preset.stellar.enabled;
            let b = ui.add_enabled(enabled, egui::Button::new(label));
            if b.on_hover_text("Planisphère de la planète (Mercator ou équirectangulaire), exportable en PNG")
                .on_disabled_hover_text("Pas de carte pour une géante ou une étoile : pas de surface")
                .clicked()
            {
                self.map.open = !self.map.open;
                self.map.dirty = true;
            }
        });
        // Real size, for every kind of body: kept for drawing planets to scale.
        {
            let p = &mut self.preset;
            let f = facts(p);
            let mut radius = f.radius_km as f32;
            let resp = ui.add(
                egui::Slider::new(&mut radius, 1.0..=2.0e8)
                    .logarithmic(true)
                    .text("Rayon (km)")
                    .custom_formatter(|v, _| info::thousands(v)),
            );
            if resp.changed() {
                p.physical.radius_km = radius;
                if p.physical.density <= 0.0 {
                    p.physical.density = f.density as f32;
                }
                if !p.stellar.enabled {
                    p.size = apparent_size(radius);
                }
            }
            resp.on_hover_text("Taille réelle du corps. La masse suit, à densité égale. Sert aux comparaisons à l'échelle.");
            let mut density = f.density as f32;
            if ui
                .add(egui::Slider::new(&mut density, 0.05..=1.0e15).logarithmic(true).text("Densité (g/cm³)"))
                .changed()
            {
                p.physical.density = density;
                if p.physical.radius_km <= 0.0 {
                    p.physical.radius_km = f.radius_km as f32;
                }
            }
        }
        ui.label("Code (recrée exactement la planète, réglages compris) :");
        // Buttons first, from the right; the field then takes exactly the room left. (A field
        // sized from the panel width made the panel grow a little every frame.)
        let row = egui::vec2(ui.available_width(), ui.spacing().interact_size.y);
        ui.allocate_ui_with_layout(row, egui::Layout::right_to_left(egui::Align::Center), |ui| {
            if ui.button("Copier").clicked() {
                ui.ctx().copy_text(self.preset.exact_code());
            }
            let load = ui.button("Charger").clicked();
            let edit = ui.add(
                egui::TextEdit::singleline(&mut self.code_input)
                    .desired_width(ui.available_width())
                    .font(egui::TextStyle::Monospace),
            );
            let enter = edit.lost_focus() && ui.input(|i| i.key_pressed(egui::Key::Enter));
            if load || enter {
                match Preset::from_code(&self.code_input) {
                    Ok(p) => self.replace_planet(p),
                    Err(e) => self.status = format!("Code invalide : {e}"),
                }
            }
        });
        if self.preset.code.is_empty() {
            ui.small("Preset fait main, sans code de type : enregistre-le pour le retrouver.");
        }
        ui.horizontal_wrapped(|ui| {
            if ui.button("Planète au hasard").clicked() {
                let p = Preset::random(fresh_seed(ui)).simulated().faulted();
                self.replace_planet(p);
            }
            // Same kind of planet, new seed: the type is read from the current planet's code.
            let current = parse_code(&self.preset.code).ok().map(|(a, _)| a);
            let label = match current {
                Some(a) => format!("🔄 Régénérer : {}", a.name),
                None => "🔄 Régénérer ce type".to_string(),
            };
            let button = ui.add_enabled(current.is_some(), egui::Button::new(label));
            let button = if current.is_some() {
                button.on_hover_text("Nouvelle planète du même type, avec une autre graine")
            } else {
                button.on_disabled_hover_text("Ce preset n'a pas de code de type : choisis-en un dans « Créer une planète par type… »")
            };
            if button.clicked() {
                if let Some(a) = current {
                    let p = Preset::generate(a, fresh_seed(ui)).simulated().faulted();
                    self.replace_planet(p);
                }
            }
            let can = self.replaced.last().is_some_and(|r| r.0 == self.editing);
            if ui.add_enabled(can, egui::Button::new("↶ Planète précédente")).on_hover_text("Reprend la planète d'avant le dernier tirage ou chargement, réglages compris").clicked() {
                self.previous_planet();
            }
            if let Some(a) = types::type_menu(ui, &self.icons) {
                let p = Preset::generate(a, fresh_seed(ui)).simulated().faulted();
                self.replace_planet(p);
            }
        });

        if ui
            .button("🎲 Relancer toutes les couleurs")
            .on_hover_text("Nouvelle palette harmonieuse pour toute la planète, relief et réglages inchangés")
            .clicked()
        {
            self.preset.reroll_colors(ColorPart::All, fresh_seed(ui));
        }
        if self.preset.can_simulate() {
            let mut on = self.preset.terrain.simulation > 0.0;
            if ui
                .checkbox(&mut on, "⛰ Relief simulé (HD)")
                .on_hover_text("Érosion calculée sur toute la planète : vallées, crêtes, sédiments, couches de roche. Les côtes et les fleuves ne bougent pas. Une ancienne planète garde son aspect tant que la case n'est pas cochée ; le code retient le choix.")
                .changed()
            {
                self.preset.terrain.simulation = if on { 1.0 } else { 0.0 };
            }
        }
        if self.preset.can_simulate() {
            ui.checkbox(&mut self.preset.terrain.faults, "⛏ Failles et canyons creusés")
                .on_hover_text("Les fractures et les canyons sont taillés dans le relief : fossés d'effondrement, escarpements, grands rifts, doubles crêtes des lunes glacées. Une ancienne planète garde son aspect tant que la case n'est pas cochée ; le code retient le choix.");
        }
        ui.add_space(4.0);
        let mut load_path = None;
        ui.horizontal_wrapped(|ui| {
            if ui.button("Enregistrer le preset").clicked() {
                self.status = save(&self.presets_dir, &self.preset);
                self.presets = types::list_presets(&self.presets_dir);
            }
            load_path = types::preset_menu(ui, &self.icons, &self.presets);
        });
        if let Some(p) = load_path {
            match load(&p) {
                Ok(preset) => {
                    self.keep_planet();
                    self.code_input = preset.exact_code();
                    self.preset = preset;
                    self.year = None;
                }
                Err(e) => self.status = format!("Erreur : {e}"),
            }
        }
        if !self.status.is_empty() {
            ui.small(&self.status);
        }
        ui.separator();

        let p = &mut self.preset;
        egui::ScrollArea::vertical().show(ui, |ui| {
            ui.horizontal(|ui| {
                ui.checkbox(&mut p.stellar.enabled, "Étoile");
                if !p.stellar.enabled {
                    ui.checkbox(&mut p.gas.enabled, "Géante gazeuse");
                }
            });
            let class = body_class(p);
            ui.small(format!("Catégorie : {}", class_name(class)));
            section(ui, "Rotation", |ui| {
                let solid = !p.gas.enabled && !p.stellar.enabled;
                if solid {
                    ui.checkbox(&mut p.climate.tidal, "Verrouillée par effet de marée")
                        .on_hover_text("Une face toujours tournée vers l'étoile : la planète ne tourne pas, son climat suit la distance au point sous l'étoile");
                }
                if solid && p.climate.tidal {
                    ui.small("Verrouillée : pas de rotation ni d'inclinaison par rapport à son étoile.");
                } else {
                    ui.add(egui::Slider::new(&mut p.rotation.tilt, 0.0..=180.0).text("Inclinaison de l'axe (°)"))
                        .on_hover_text("Obliquité : au-delà de 90°, l'axe pointe vers le sud et la rotation est rétrograde (Vénus, Uranus)");
                    ui.add(egui::Slider::new(&mut p.rotation.period, 1.0..=5000.0).logarithmic(true).text("Durée du jour (h)"))
                        .on_hover_text("Période de rotation sur l'axe (Terre : 24 h, Jupiter : 10 h, Soleil : environ 600 h)");
                    ui.add(egui::Slider::new(&mut p.rotation.phase, 0.0..=360.0).text("Orientation (°)"))
                        .on_hover_text("Longitude tournée vers l'étoile au temps 0");
                    if self.editing.is_some() {
                        ui.add_enabled(false, egui::Slider::new(&mut p.rotation.season, 0.0..=360.0).text("Saison (°)"))
                            .on_disabled_hover_text("Dans son système, la saison vient de la position sur l'orbite : elle avance avec l'horloge (Lecture)");
                    } else {
                        ui.add(egui::Slider::new(&mut p.rotation.season, 0.0..=360.0).text("Saison (°)"))
                            .on_hover_text("Position sur l'orbite : 0 = été de l'hémisphère nord (l'axe penche vers l'étoile), 90 et 270 = équinoxes, 180 = hiver nord");
                    }
                }
            });
            // Colour styles of this kind of body: each click draws new shades of that style.
            section(ui, "Styles de couleur", |ui| {
                for (group, list) in styles(p) {
                    ui.label(egui::RichText::new(group).strong());
                    ui.horizontal_wrapped(|ui| {
                        for st in list {
                            if ui.small_button(st.label).on_hover_text("Applique ce style (recliquer : autres nuances)").clicked() {
                                p.apply_style(st.id, fresh_seed(ui));
                            }
                        }
                    });
                }
            });
            if p.stellar.enabled {
                section(ui, "Étoile", |ui| {
                    ui.add(egui::Slider::new(&mut p.stellar.temperature, 2000.0..=40000.0).logarithmic(true).text("Température (K)"));
                    let cls = match p.stellar.temperature as u32 {
                        0..=3699 => "M",
                        3700..=5199 => "K",
                        5200..=5999 => "G",
                        6000..=7499 => "F",
                        7500..=9999 => "A",
                        10000..=29999 => "B",
                        _ => "O",
                    };
                    ui.small(format!("Classe spectrale : {cls}"));
                    slider(ui, &mut p.stellar.granulation, 0.0..=120.0, "Granulation");
                    slider(ui, &mut p.stellar.spots, 0.0..=1.0, "Taches");
                    slider(ui, &mut p.stellar.corona, 0.0..=3.0, "Couronne");
                    slider(ui, &mut p.stellar.brightness, 0.2..=3.0, "Luminosité");
                    slider(ui, &mut p.size, 0.1..=4.0, "Taille apparente");
                });
            } else if p.gas.enabled {
                section(ui, "Bandes", |ui| {
                    slider(ui, &mut p.gas.bands, 1.0..=48.0, "Nombre");
                    slider(ui, &mut p.gas.turbulence, 0.0..=2.0, "Turbulence");
                    slider(ui, &mut p.gas.band_variance, 0.0..=0.95, "Variance des bandes");
                    slider(ui, &mut p.gas.contrast, 0.0..=1.5, "Contraste");
                    slider(ui, &mut p.gas.oblateness, 0.0..=0.2, "Aplatissement");
                    reroll(ui, p, ColorPart::Gas);
                    for (k, c) in p.gas.colors.iter_mut().enumerate() {
                        color(ui, c, ["Zones claires", "Ceintures sombres", "Zones (2e teinte)", "Ceintures (2e teinte)"][k]);
                    }
                    color(ui, &mut p.gas.accent, "Accent chaud");
                    color(ui, &mut p.gas.accent2, "Accent froid");
                });
                section(ui, "Tempêtes et jets", |ui| {
                    slider(ui, &mut p.gas.storms, 0.0..=1.0, "Tempêtes");
                    slider(ui, &mut p.gas.storm_intensity, 0.0..=2.0, "Intensité des tempêtes");
                    slider(ui, &mut p.gas.streaks, 0.0..=1.0, "Cirrus");
                    slider(ui, &mut p.gas.hexagon, 0.0..=1.0, "Hexagone polaire");
                });
                section(ui, "Couches nuageuses", |ui| {
                    ui.checkbox(&mut p.gas.volumetric, "Nuages volumétriques");
                    if p.gas.volumetric {
                        slider(ui, &mut p.gas.thickness, 0.003..=0.05, "Épaisseur des nuages");
                        slider(ui, &mut p.gas.density, 0.1..=3.0, "Densité des nuages");
                    } else {
                        slider(ui, &mut p.gas.layers, 0.0..=1.0, "Couche de nuages hauts");
                    }
                    slider(ui, &mut p.gas.haze_layer, 0.0..=1.0, "Brume haute");
                    color(ui, &mut p.gas.deck_color, "Nuages hauts 1");
                    color(ui, &mut p.gas.deck_color2, "Nuages hauts 2");
                    color(ui, &mut p.gas.haze_color, "Brume haute");
                });
                section(ui, "Chaleur interne", |ui| {
                    slider(ui, &mut p.gas.glow, 0.0..=8.0, "Lueur thermique");
                    if p.gas.glow > 0.0 {
                        ui.add(egui::Slider::new(&mut p.gas.glow_temperature, 500.0..=3000.0).text("Température de la lueur (K)"));
                    }
                });
            } else {
                section(ui, "Relief", |ui| {
                    slider(ui, &mut p.terrain.frequency, 0.3..=6.0, "Fréquence");
                    ui.add(egui::Slider::new(&mut p.terrain.octaves, 1..=14).text("Octaves"));
                    slider(ui, &mut p.terrain.warp, 0.0..=1.5, "Torsion");
                    slider(ui, &mut p.terrain.ridged, 0.0..=1.0, "Crêtes");
                    slider(ui, &mut p.terrain.continents, 0.0..=1.0, "Continents");
                    slider(ui, &mut p.terrain.displacement, 0.0..=0.4, "Déplacement");
                    slider(ui, &mut p.terrain.bump, 0.0..=20.0, "Relief ombré");
                    slider(ui, &mut p.terrain.craters, 0.0..=1.0, "Cratères");
                    slider(ui, &mut p.terrain.canyons, 0.0..=1.0, "Canyons");
                    slider(ui, &mut p.terrain.erosion, 0.0..=1.0, "Érosion");
                    if p.terrain.simulation > 0.0 {
                        slider(ui, &mut p.terrain.simulation, 0.05..=1.0, "Force du relief simulé");
                    }
                    match class {
                        BodyClass::Temperate | BodyClass::Arid | BodyClass::Glacial | BodyClass::Shrouded => {
                            slider(ui, &mut p.terrain.volcanoes, 0.0..=1.0, "Volcans");
                            slider(ui, &mut p.terrain.tectonics, 0.0..=1.0, "Tectonique des plaques");
                            if p.terrain.tectonics > 0.0 {
                                slider(ui, &mut p.terrain.plates, 4.0..=24.0, "Nombre de plaques");
                                p.terrain.plates = p.terrain.plates.round();
                            }
                            if class == BodyClass::Glacial {
                                slider(ui, &mut p.terrain.fractures, 0.0..=1.0, "Crevasses");
                            }
                        }
                        BodyClass::IcyBody => {
                            slider(ui, &mut p.terrain.fractures, 0.0..=1.0, "Fractures (linéaments)");
                            slider(ui, &mut p.terrain.chaos, 0.0..=1.0, "Terrains chaotiques");
                            slider(ui, &mut p.terrain.volcanoes, 0.0..=1.0, "Cryovolcans");
                            slider(ui, &mut p.terrain.shape, 0.0..=1.5, "Forme irrégulière");
                        }
                        BodyClass::Airless => {
                            slider(ui, &mut p.terrain.volcanoes, 0.0..=1.0, "Volcans éteints");
                            slider(ui, &mut p.terrain.fractures, 0.0..=1.0, "Failles");
                            slider(ui, &mut p.terrain.shape, 0.0..=1.5, "Forme irrégulière");
                        }
                        BodyClass::SulfurMoon => {
                            slider(ui, &mut p.terrain.volcanoes, 0.0..=1.0, "Volcans actifs");
                            slider(ui, &mut p.terrain.fractures, 0.0..=1.0, "Failles");
                        }
                        BodyClass::Molten => {
                            slider(ui, &mut p.terrain.volcanoes, 0.0..=1.0, "Volcans en éruption");
                            slider(ui, &mut p.terrain.fractures, 0.0..=1.0, "Fissures de rift");
                        }
                        _ => {}
                    }
                });
                match class {
                    BodyClass::Molten => section(ui, "Lave", |ui| {
                        slider(ui, &mut p.liquid.level, -0.8..=0.6, "Niveau des mers de lave");
                        ui.add(egui::Slider::new(&mut p.liquid.lava_temperature, 800.0..=2500.0).text("Température de la lave (K)"))
                            .on_hover_text("Rouge sombre vers 1000 K, orange vers 1450 K, jaune-blanc au-delà de 1800 K");
                        slider(ui, &mut p.liquid.open_lava, 0.0..=1.0, "Lave à nu");
                        slider(ui, &mut p.liquid.emission, 0.0..=6.0, "Incandescence");
                        slider(ui, &mut p.liquid.roughness, 0.02..=1.0, "Rugosité");
                        color(ui, &mut p.liquid.shallow, "Lave à nu (de jour)");
                    }),
                    BodyClass::IcyBody | BodyClass::Airless | BodyClass::SulfurMoon => {}
                    _ => section(ui, "Océans et mers", |ui| {
                        slider(ui, &mut p.liquid.level, -0.8..=0.6, "Niveau de la mer");
                        color(ui, &mut p.liquid.shallow, "Hauts-fonds");
                        color(ui, &mut p.liquid.deep, "Eaux profondes");
                        slider(ui, &mut p.liquid.depth_fade, 0.005..=0.3, "Dégradé");
                        slider(ui, &mut p.liquid.roughness, 0.02..=1.0, "Rugosité");
                        reroll(ui, p, ColorPart::Liquid);
                    }),
                }
                let title = match class {
                    BodyClass::Temperate | BodyClass::Arid | BodyClass::Glacial => "Climat et biomes",
                    BodyClass::Shrouded => "Climat et sols",
                    _ => "Surface et températures",
                };
                section(ui, title, |ui| {
                    slider(ui, &mut p.climate.equator_temperature, -1.0..=3.0, "Temp. équateur");
                    slider(ui, &mut p.climate.pole_temperature, -2.0..=3.0, "Temp. pôles");
                    let life = matches!(class, BodyClass::Temperate | BodyClass::Arid | BodyClass::Glacial | BodyClass::Shrouded);
                    if life {
                        slider(ui, &mut p.climate.lapse_rate, 0.0..=6.0, "Refroid. altitude");
                        slider(ui, &mut p.climate.freezing, -2.0..=1.0, "Gel");
                        // Living worlds get their rain from the winds, not from a noise.
                        if !p.is_living() {
                            slider(ui, &mut p.climate.moisture_frequency, 0.5..=8.0, "Fréq. humidité");
                        }
                        slider(ui, &mut p.climate.boiling, 0.5..=9.0, "Ébullition");
                    } else if class == BodyClass::IcyBody {
                        slider(ui, &mut p.climate.freezing, -2.0..=1.0, "Seuil du givre");
                    }
                    reroll(ui, p, ColorPart::Surface);
                    let labels = palette_labels(class);
                    color(ui, &mut p.palette.beach, labels[0]);
                    color(ui, &mut p.palette.lowland_dry, labels[1]);
                    color(ui, &mut p.palette.lowland_wet, labels[2]);
                    color(ui, &mut p.palette.highland, labels[3]);
                    color(ui, &mut p.palette.rock, labels[4]);
                    color(ui, &mut p.palette.snow, labels[5]);
                    if class != BodyClass::Molten {
                        color(ui, &mut p.palette.fracture, labels[6]);
                    }
                    if life {
                        slider(ui, &mut p.palette.biomes, 0.0..=1.0, "Biomes climatiques");
                        color(ui, &mut p.palette.tropical, "Forêt tropicale");
                        color(ui, &mut p.palette.desert, "Désert chaud");
                        color(ui, &mut p.palette.tundra, "Toundra");
                        if !p.is_living() {
                            slider(ui, &mut p.palette.biome_detail, 0.0..=1.0, "Structure des biomes");
                        }
                    }
                    slider(ui, &mut p.palette.regional, 0.0..=1.0, "Variété régionale");
                    if life {
                        slider(ui, &mut p.palette.biolum, 0.0..=2.0, "Bioluminescence");
                        if p.palette.biolum > 0.0 {
                            color(ui, &mut p.palette.biolum_land, "Lueur sur les terres");
                            color(ui, &mut p.palette.biolum_sea, "Lueur dans les mers");
                        }
                    }
                });
            }
            // Cities, on any rocky world with air (an ecumenopolis, or megalopolises on an
            // ordinary planet).
            if !p.gas.enabled && !p.stellar.enabled && p.liquid.emission <= 0.0 && p.atmosphere.enabled {
                section(ui, "Ville", |ui| {
                    slider_pct(ui, &mut p.city.coverage, "Urbanisation des terres");
                    if p.city.coverage > 0.0 {
                        slider_pct(ui, &mut p.city.oceans, "Mers bâties");
                        egui::ComboBox::from_label("Plan des districts")
                            .selected_text(CITY_LAYOUTS[p.city.layout.min(5) as usize])
                            .show_ui(ui, |ui| {
                                for (i, name) in CITY_LAYOUTS.iter().enumerate() {
                                    ui.selectable_value(&mut p.city.layout, i as u32, *name);
                                }
                            });
                        if p.city.layout == 5 {
                            ui.checkbox(&mut p.city.coarse_pebbles, "Gros galets colorés")
                                .on_hover_text("Gravier de gros galets contrastés, chacun de sa couleur, au lieu du gravier fin et régulier. Même aspect de l'orbite au sol.");
                        }
                        slider(ui, &mut p.city.scale, 0.4..=3.0, "Taille des districts");
                        slider(ui, &mut p.city.density, 0.0..=1.0, "Densité des tours");
                        slider(ui, &mut p.city.greenery, 0.0..=1.0, "Parcs et ceintures vertes");
                        slider(ui, &mut p.city.glass, 0.0..=1.0, "Dômes de verre (taches pâles)");
                        slider(ui, &mut p.city.relief, 0.0..=3.0, "Relief des niveaux");
                        if p.city.relief > 0.0 {
                            slider(ui, &mut p.city.block_size, 0.2..=3.0, "Taille des blocs");
                        }
                        slider(ui, &mut p.city.lights, 0.0..=3.0, "Lumières la nuit");
                        slider(ui, &mut p.city.day_lights, 0.0..=3.0, "Néons allumés le jour");
                        slider(ui, &mut p.city.monuments, 0.0..=1.0, "Mégastructures");
                        if p.city.monuments > 0.0 || p.city.hex_grid > 0 {
                            slider(ui, &mut p.city.pits, 0.0..=1.0, "Profondeur des tranchées");
                        }
                        if p.city.monuments > 0.0 {
                            egui::ComboBox::from_label("Forme des mégastructures")
                                .selected_text(MEGA_SHAPES[p.city.mega_shape.min(4) as usize])
                                .show_ui(ui, |ui| {
                                    for (i, name) in MEGA_SHAPES.iter().enumerate() {
                                        ui.selectable_value(&mut p.city.mega_shape, i as u32, *name);
                                    }
                                });
                        }
                        ui.add(
                            egui::Slider::new(&mut p.city.hex_grid, 0..=HEX_GRID_MAX)
                                .custom_formatter(|v, _| {
                                    let n = v as u32;
                                    if n == 0 { "aucun".into() } else { format!("{} cellules", hex_grid_cells(n)) }
                                })
                                .text("Pavage hexagonal"),
                        )
                        .on_hover_text("Découpe toute la planète en hexagones murés d'or. Une sphère ne se pave pas d'hexagones seuls : douze pentagones s'y glissent, dont un à chaque pôle.");
                        if p.city.hex_grid > 0 {
                            slider(ui, &mut p.city.hex_width, HEX_WIDTH_RANGE, "Épaisseur des murs hexagonaux");
                        }
                        color(ui, &mut p.city.color, "Toits");
                        color(ui, &mut p.city.color2, "Métal et verre");
                        color(ui, &mut p.city.accent, "Toits (accent)");
                        color(ui, &mut p.city.light_warm, "Lumière des avenues");
                        color(ui, &mut p.city.light_cool, "Lumière des tours");
                        if p.city.monuments > 0.0 || p.city.hex_grid > 0 {
                            color(ui, &mut p.city.light_monument, "Lumière des mégastructures");
                        }
                    }
                });
            }
            // A gas giant is cloud all the way down: no separate cloud layer for it.
            if !p.gas.enabled && !p.stellar.enabled && p.atmosphere.enabled {
                section(ui, "Nuages", |ui| {
                    slider_pct(ui, &mut p.clouds.coverage, "Couverture (surface)");
                    slider(ui, &mut p.clouds.opacity, 0.0..=1.0, "Opacité");
                    slider(ui, &mut p.clouds.frequency, 0.5..=8.0, "Fréquence");
                    slider(ui, &mut p.clouds.cyclones, 0.0..=1.0, "Cyclones");
                    if class == BodyClass::Shrouded || p.clouds.coverage >= 0.95 {
                        slider(ui, &mut p.clouds.patterns, 0.0..=2.0, "Motifs du couvert")
                    }
                    ui.checkbox(&mut p.clouds.volumetric, "Nuages volumétriques");
                    if p.clouds.volumetric {
                        slider(ui, &mut p.clouds.thickness, 0.002..=0.03, "Épaisseur");
                        slider(ui, &mut p.clouds.density, 0.1..=3.0, "Densité");
                    }
                    color(ui, &mut p.clouds.color, "Couleur");
                });
            }
            section(ui, "Atmosphère", |ui| {
                ui.checkbox(&mut p.atmosphere.enabled, "Active");
                slider(ui, &mut p.atmosphere.density, 0.0..=4.0, "Densité");
                slider(ui, &mut p.atmosphere.height, 0.01..=0.2, "Épaisseur");
                slider(ui, &mut p.atmosphere.haze, 0.0..=4.0, "Brume");
                for (k, name) in ["Diffusion R", "Diffusion V", "Diffusion B"].iter().enumerate() {
                    slider(ui, &mut p.atmosphere.scattering[k], 0.0..=1.5, name);
                }
                reroll(ui, p, ColorPart::Atmosphere);
            });
            section(ui, "Anneaux", |ui| {
                ui.checkbox(&mut p.rings.enabled, "Actifs");
                slider(ui, &mut p.rings.inner, 1.05..=3.0, "Rayon intérieur");
                slider(ui, &mut p.rings.outer, 1.1..=4.0, "Rayon extérieur");
                slider(ui, &mut p.rings.opacity, 0.0..=1.0, "Opacité");
                slider(ui, &mut p.rings.tilt, -90.0..=90.0, "Inclinaison");
                color(ui, &mut p.rings.color, "Couleur");
                reroll(ui, p, ColorPart::Rings);
            });
            section(ui, "Étoile et vue", |ui| {
                // Under relative light the body keeps its own value, but it is not what is seen.
                ui.add_enabled_ui(!self.system.relative_light(), |ui| slider(ui, &mut p.star.intensity, 0.0..=40.0, "Intensité"))
                    .response
                    .on_disabled_hover_text("Sans effet tant que « Lumière relative » est active");
                color(ui, &mut p.star.color, "Couleur");
                reroll(ui, p, ColorPart::Star);
                for (k, name) in ["Direction X", "Direction Y", "Direction Z"].iter().enumerate() {
                    slider(ui, &mut p.star.direction[k], -1.0..=1.0, name);
                }
                slider(ui, &mut self.view.exposure, 0.1..=4.0, "Exposition");
                if p.is_city_world() {
                    ui.small("Monde-ville : toujours au détail maximal (4096 par face, 8192 au zoom).");
                }
                egui::ComboBox::from_label("Résolution par face")
                    .selected_text(self.resolution.to_string())
                    .show_ui(ui, |ui| {
                        for r in [256, 512, 1024, 2048, 4096] {
                            ui.selectable_value(&mut self.resolution, r, r.to_string());
                        }
                    });
                let label = |v: u32| if v == 0 { "désactivé".to_string() } else { format!("{v} px") };
                egui::ComboBox::from_label("Détail au zoom")
                    .selected_text(label(self.detail_size))
                    .show_ui(ui, |ui| {
                        for v in [0, 2048, 4096, 8192] {
                            ui.selectable_value(&mut self.detail_size, v, label(v));
                        }
                    })
                    .response
                    .on_hover_text("Quand on s'approche, la région visible est régénérée à part en haute résolution (jusqu'à 10-20× plus fin)");
            });
        });

        // Only regenerate when something the generator reads changed: atmosphere, rings,
        // clouds and the like are drawn by the renderer straight from the preset.
        if generation_key(&self.preset) != gen_before || self.resolution != res_before {
            self.dirty = true;
        }
        // The code follows every change, so it always recreates the planet as shown.
        if self.preset.to_json() != before {
            self.code_input = self.preset.exact_code();
        }
    }

    /// Rows of a patch to generate this frame: as many as keep the frame rate up.
    fn pace(&mut self, ctx: &egui::Context) -> u32 {
        let dt = ctx.input(|i| i.unstable_dt);
        self.patch_rows = if dt < 1.0 / 55.0 {
            // (Never a whole patch at once: that would be a frame of its own.)
            (self.patch_rows + self.patch_rows / 4).min(512)
        } else if dt > 1.0 / 45.0 {
            (self.patch_rows * 2 / 3).max(16)
        } else {
            self.patch_rows
        };
        self.patch_rows
    }

    /// The low flight over a living world: gets the ground under the camera ready.
    fn update_ground(&mut self, ctx: &egui::Context, rs: &egui_wgpu::RenderState) {
        self.ground_busy = false;
        if !planetgen_render::can_land(&self.preset) {
            self.view.ground = None;
        }
        let Some(cam) = self.view.ground else {
            self.renderer.release_ground();
            return;
        };
        // The orbit camera waits above the same place.
        let c = &mut self.view.camera;
        (c.yaw, c.pitch, c.distance) = cam.to_orbit(&self.preset, &View { camera: *c, ..self.view });
        // The patch of the view from orbit goes on where that is still what one sees. A city closer than
        // that is all on its map, and wants the room.
        if !self.patch_from_ground() {
            self.patch_job = None;
            if self.preset.is_city_world() && cam.altitude < CITY_MAPPED * 0.8 && self.patch.take().is_some() {
                self.renderer.set_patch(&rs.device, None);
            }
        }
        let at = [cam.dir[0] as f32, cam.dir[2] as f32, cam.altitude as f32, cam.heading as f32, cam.tilt as f32, 0.0, 0.0, 0.0, 0.0];
        if at != self.last_camera {
            self.last_camera = at;
            self.last_move = ctx.input(|i| i.time);
        }
        let rows = self.pace(ctx);
        let size = match self.preset.detail_size(self.detail_size) {
            0 => 1024,
            n => n.min(2048),
        };
        let dt = ctx.input(|i| i.stable_dt).min(0.1);
        self.ground_busy = self.renderer.update_ground(&rs.device, &rs.queue, &self.generator, &self.preset, &cam, size, rows, dt);
        if self.ground_busy {
            self.scene_serial += 1;
            ctx.request_repaint();
        }
    }

    /// Whether a low flight is still so high over a city that it needs the patch of the view from orbit.
    fn patch_from_ground(&self) -> bool {
        self.preset.is_city_world() && self.view.ground.is_some_and(|g| g.altitude > CITY_MAPPED)
    }

    /// Keeps the detail patch in step with the camera: once the view has been still for a
    /// moment, regenerates it if the region in view is no longer covered finely enough.
    fn update_patch(&mut self, ctx: &egui::Context, rs: &egui_wgpu::RenderState, dragging: bool) {
        let now = ctx.input(|i| i.time);
        // The planet's spin and tilt move it under the camera just as the camera does.
        let c = &self.view.camera;
        let cam = [c.yaw, c.pitch, c.distance, spin_angle(&self.preset, &self.view), axis_tilt(&self.preset), c.look[0], c.look[1], c.slide[0], c.slide[1]];
        // (Over the ground, `update_ground` has seen to that.)
        if self.view.ground.is_none() && cam != self.last_camera || dragging {
            self.last_camera = cam;
            self.last_move = now;
        }
        let surface = !self.preset.gas.enabled && !self.preset.stellar.enabled;
        let res = self.preset.generation_resolution(self.resolution);
        let detail = self.preset.detail_size(self.detail_size);
        let full = self.generated_res == res && !self.dirty;
        let want = if surface && detail > 0 {
            detail_patch(&self.preset, &self.view, self.aspect, detail, res)
        } else {
            None
        };
        // A new patch fades in over the cube rather than popping up.
        if let Some(t0) = self.patch_fade_start {
            let f = ((now - t0) / 0.6) as f32;
            let f = f.clamp(0.0, 1.0);
            self.renderer.set_patch_fade(f * f * (3.0 - 2.0 * f));
            self.scene_serial += 1;
            if f >= 1.0 {
                self.patch_fade_start = None;
            } else {
                ctx.request_repaint();
            }
        }
        let Some(want) = want else {
            self.patch_job = None;
            if self.patch.is_some() {
                self.patch = None;
                self.renderer.set_patch(&rs.device, None);
                self.scene_serial += 1;
            }
            return;
        };
        if !full {
            self.patch_job = None;
            return;
        }
        let still = now - self.last_move > 0.25 && !dragging && !self.playing;
        if still {
            let covered = self.patch.as_ref().is_some_and(|p| covers(p, &want));
            let underway = self.patch_job.as_ref().is_some_and(|j| covers(&j.spec, &want));
            if covered {
                self.patch_job = None;
            } else if !underway {
                self.patch_job = Some(self.generator.start_patch(&rs.device, &rs.queue, &self.preset, want));
            }
        } else if self.patch_job.is_none() {
            // Check again once the camera has settled.
            ctx.request_repaint_after(std::time::Duration::from_millis(300));
        }
        // A band of the patch under way each frame (it goes on while the camera moves), as
        // many rows as keep the frame rate up.
        if self.patch_job.is_some() {
            self.pace(ctx);
        }
        if let Some(job) = self.patch_job.as_mut() {
            if let Some(pt) = self.generator.advance_patch(&rs.device, &rs.queue, job, self.patch_rows) {
                if self.patch.is_none() {
                    self.patch_fade_start = Some(now);
                    self.renderer.set_patch_fade(0.0);
                }
                self.renderer.set_patch(&rs.device, Some(&pt));
                // (Its heights go with it: only what is drawn stays.)
                self.patch = Some(pt.spec);
                self.patch_job = None;
                self.scene_serial += 1;
            }
            ctx.request_repaint();
        }
    }

    fn map_window(&mut self, ctx: &egui::Context, rs: &egui_wgpu::RenderState) {
        if self.preset.gas.enabled || self.preset.stellar.enabled {
            self.map.open = false;
        }
        if !self.map.open {
            return;
        }
        let Some(planet) = self.planet.as_ref() else { return };
        let has_plates = self.preset.terrain.tectonics > 0.0;
        if !has_plates && self.map.mode == MapMode::Plates {
            self.map.mode = MapMode::Satellite;
        }
        if self.map.dirty || self.map.texture.is_none() {
            match self.maps.render(&rs.device, &rs.queue, planet, &self.preset, 2048, self.map.projection, self.map.mode, self.map.graticule) {
                Ok(img) => {
                    let image = egui::ColorImage::from_rgba_unmultiplied([img.width as usize, img.height as usize], &img.rgba);
                    self.map.texture = Some(ctx.load_texture("world-map", image, egui::TextureOptions::LINEAR));
                }
                Err(e) => self.map.status = format!("Erreur : {e}"),
            }
            self.map.dirty = false;
        }
        let mut open = self.map.open;
        let mut changed = false;
        let mut export = false;
        egui::Window::new("Carte du monde").open(&mut open).default_size([960.0, 640.0]).resizable(true).show(ctx, |ui| {
            ui.horizontal_wrapped(|ui| {
                let before = (self.map.projection, self.map.mode, self.map.graticule);
                egui::ComboBox::from_id_salt("map-proj")
                    .selected_text(match self.map.projection {
                        Projection::Mercator => "Mercator",
                        Projection::Equirectangular => "Équirectangulaire",
                    })
                    .show_ui(ui, |ui| {
                        ui.selectable_value(&mut self.map.projection, Projection::Mercator, "Mercator")
                            .on_hover_text("Carte du monde classique : formes justes, pôles agrandis (coupée à 82°)");
                        ui.selectable_value(&mut self.map.projection, Projection::Equirectangular, "Équirectangulaire")
                            .on_hover_text("2:1, pôles compris : le format des textures de planètes");
                    });
                egui::ComboBox::from_id_salt("map-mode")
                    .selected_text(match self.map.mode {
                        MapMode::Satellite => "Satellite",
                        MapMode::Relief => "Relief",
                        MapMode::Plates => "Plaques",
                    })
                    .show_ui(ui, |ui| {
                        ui.selectable_value(&mut self.map.mode, MapMode::Satellite, "Satellite");
                        ui.selectable_value(&mut self.map.mode, MapMode::Relief, "Relief")
                            .on_hover_text("Altitudes et profondeurs en teintes hypsométriques");
                        if has_plates {
                            ui.selectable_value(&mut self.map.mode, MapMode::Plates, "Plaques")
                                .on_hover_text("Plaques tectoniques. Frontières : rouge convergente, bleu divergente, jaune transformante");
                        }
                    });
                ui.checkbox(&mut self.map.graticule, "Grille 15°");
                changed = before != (self.map.projection, self.map.mode, self.map.graticule);
                ui.separator();
                egui::ComboBox::from_id_salt("map-width")
                    .selected_text(format!("{} px", self.map.export_width))
                    .show_ui(ui, |ui| {
                        for w in [2048, 4096, 8192, 16384] {
                            ui.selectable_value(&mut self.map.export_width, w, format!("{w} px"));
                        }
                    });
                export = ui.button("💾 Exporter en PNG").on_hover_text("Enregistre la carte dans le dossier « cartes »").clicked();
            });
            let km = info::km_per_pixel(&self.preset, self.map.export_width);
            ui.small(format!(
                "Export {} px : environ {} km par pixel à l'équateur. Détail utile jusqu'à {} px avec la résolution actuelle ({} par face).",
                self.map.export_width,
                info::num(km, 1),
                (self.generated_res * 4).min(16384),
                self.generated_res
            ));
            if !self.map.status.is_empty() {
                ui.small(&self.map.status);
            }
            if let Some(tex) = &self.map.texture {
                let size = tex.resolution_vec2();
                let w = ui.available_width();
                ui.add(egui::Image::new((tex.id(), egui::vec2(w, w * size.y / size.x))));
            }
        });
        self.map.open = open;
        if changed {
            self.map.dirty = true;
        }
        if export {
            self.map.status = self.export_map(rs);
        }
    }

    fn export_map(&self, rs: &egui_wgpu::RenderState) -> String {
        let Some(planet) = self.planet.as_ref() else { return "Pas encore de planète".into() };
        let start = std::time::Instant::now();
        let img = match self.maps.render(&rs.device, &rs.queue, planet, &self.preset, self.map.export_width, self.map.projection, self.map.mode, self.map.graticule) {
            Ok(i) => i,
            Err(e) => return format!("Erreur : {e}"),
        };
        let dir = self.presets_dir.parent().map(|d| d.join("cartes")).unwrap_or_else(|| PathBuf::from("cartes"));
        let base = if self.preset.code.is_empty() { self.preset.name.clone() } else { self.preset.code.clone() };
        let stem: String = base.chars().map(|c| if c.is_alphanumeric() || c == '-' { c } else { '_' }).collect();
        let proj = match self.map.projection {
            Projection::Mercator => "mercator",
            Projection::Equirectangular => "equirect",
        };
        let mode = match self.map.mode {
            MapMode::Satellite => "satellite",
            MapMode::Relief => "relief",
            MapMode::Plates => "plaques",
        };
        let path = dir.join(format!("{stem}-{proj}-{mode}-{}.png", img.width));
        let Some(buf) = image::RgbaImage::from_raw(img.width, img.height, img.rgba) else { return "Erreur : taille de carte".into() };
        match std::fs::create_dir_all(&dir).map_err(anyhow::Error::from).and_then(|_| buf.save(&path).map_err(anyhow::Error::from)) {
            Ok(()) => format!("Carte enregistrée ({:.1} s) : {}", start.elapsed().as_secs_f32(), path.display()),
            Err(e) => format!("Erreur : {e}"),
        }
    }

    /// Notes the planet in the editor, about to be replaced.
    fn keep_planet(&mut self) {
        self.replaced.push((self.editing, self.body_preset(), self.year));
    }

    /// Another planet in the editor, the present one kept to go back to.
    fn replace_planet(&mut self, p: Preset) {
        self.keep_planet();
        self.set_from_code(p);
    }

    /// Back to the planet before the last replacement.
    fn previous_planet(&mut self) {
        let Some((_, p, year)) = self.replaced.pop() else { return };
        self.set_from_code(p);
        self.year = year;
        // Its own light, not the moment's (see `body_preset`).
        self.light_scale = 1.0;
        self.base_intensity = self.preset.star.intensity;
        self.set_intensity = self.preset.star.intensity;
    }

    fn set_from_code(&mut self, p: Preset) {
        self.view.ground = None;
        self.flight = None;
        self.descent = None;
        self.view.camera.gaze = None;
        self.view.camera.recentre();
        self.view.camera.distance = framing_distance(&p);
        self.code_input = p.exact_code();
        self.status.clear();
        self.preset = p;
        // Another planet: no longer the system's body, with its orbit.
        self.year = None;
    }

    fn ensure_viewport(slot: &mut Option<Viewport>, rs: &egui_wgpu::RenderState, size: [u32; 2]) {
        if slot.as_ref().is_some_and(|v| v.size == size) {
            return;
        }
        let texture = rs.device.create_texture(&wgpu::TextureDescriptor {
            label: Some("viewport"),
            size: wgpu::Extent3d { width: size[0], height: size[1], depth_or_array_layers: 1 },
            mip_level_count: 1,
            sample_count: 1,
            dimension: wgpu::TextureDimension::D2,
            format: OUTPUT_FORMAT,
            usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::TEXTURE_BINDING,
            view_formats: &[SHOWN_FORMAT],
        });
        let view = texture.create_view(&Default::default());
        let mut egui_renderer = rs.renderer.write();
        let id = match slot.take() {
            Some(old) => {
                egui_renderer.update_egui_texture_from_wgpu_texture(&rs.device, &shown(&texture), wgpu::FilterMode::Linear, old.id);
                old.id
            }
            None => egui_renderer.register_native_texture(&rs.device, &shown(&texture), wgpu::FilterMode::Linear),
        };
        *slot = Some(Viewport { size, _texture: texture, view, id });
    }
}

impl App {
    /// Whether pictures are still being rendered (an off-screen capture waits for them).
    fn busy(&self) -> bool {
        if self.mode == Mode::System {
            self.system.thumbs.busy() || self.system.thumbs.wants_more()
        } else {
            let sky = self.editing.is_some() && (self.system.thumbs.busy() || self.system.thumbs.wants_more());
            self.dirty || self.set_down || self.search.busy() || self.descent.is_some() || self.ground_busy || self.patch_job.is_some() || self.patch_fade_start.is_some() || sky
        }
    }

    /// What a capture still waits for.
    fn waiting_for(&self) -> String {
        format!("{} : à générer {}, atterrissage demandé {}, en descente {}, sol en travaux {}, altitude {:?}", self.preset.code, self.dirty, self.set_down, self.descent.is_some(), self.ground_busy, self.view.ground.map(|g| g.altitude))
    }

    /// Notes what is on screen for the crash reports: `now` before heavy work, otherwise once
    /// a second or when another system or body is opened.
    fn note_state(&mut self, now: bool) {
        let at = (self.system.sys.code(), self.mode, self.editing);
        let moved = at != self.noted;
        if !(now || moved || crash::state_due()) {
            return;
        }
        let c = &self.view.camera;
        let view = match self.mode {
            Mode::Planet if self.editing.is_some() => "système en 3D",
            Mode::Planet => "planète seule",
            Mode::System if self.system.mode == system_view::SysMode::Full => "plan du système",
            Mode::System => "vue relative",
        };
        let fields = vec![
            ("Vue", view.to_owned()),
            ("Code du système", at.0.clone()),
            ("Jour du système", format!("{:.3}", self.system.days)),
            ("Corps choisi", format!("{:?}", self.system.selected)),
            ("Corps dans l'éditeur", format!("{:?}", self.editing)),
            ("Code de la planète de l'éditeur", self.body_preset().exact_code()),
            ("Résolution", format!("{} (générée : {}), détail {}", self.resolution, self.generated_res, self.detail_size)),
            ("Caméra", format!("cap {:.4}, hauteur {:.4}, distance {:.4}", c.yaw, c.pitch, c.distance)),
            ("Altitude", self.view.ground.map_or("en orbite".to_owned(), |g| format!("{:.0} m", g.altitude))),
            ("Lecture", format!("{}, vitesse {}, heures simulées {:.3}", self.playing, self.sim_speed, self.view.sim_hours)),
            ("Carte du monde ouverte", self.map.open.to_string()),
        ];
        crash::state(fields, now || moved);
        if moved {
            crash::event(&format!("{view}, système {}, corps {:?}", at.0, at.2));
            self.noted = at;
        }
    }

    /// Tells that the previous session ended badly, and where its report is.
    fn crash_notice(&mut self, ctx: &egui::Context) {
        let Some(path) = &self.crash_notice else { return };
        let mut open = true;
        let mut close = false;
        egui::Window::new("Session mal terminée")
            .open(&mut open)
            .collapsible(false)
            .resizable(false)
            .anchor(egui::Align2::CENTER_CENTER, egui::Vec2::ZERO)
            .show(ctx, |ui| {
                ui.label("La dernière session s'est arrêtée brutalement. Un rapport a été enregistré, avec les codes du système et de la planète qui étaient ouverts.");
                ui.horizontal(|ui| {
                    if ui.button("Ouvrir le dossier").clicked() {
                        crash::reveal(path);
                        close = true;
                    }
                    close |= ui.button("Fermer").clicked();
                });
            });
        if close || !open {
            self.crash_notice = None;
        }
    }

    /// Into the capture mode or out of it.
    fn set_bare(&mut self, ctx: &egui::Context, on: bool) {
        self.bare = on;
        self.bare_hint = ctx.input(|i| i.time) + 2.5;
        ctx.request_repaint();
    }

    /// The keys of the capture mode (F2, and Escape to leave), and for a moment how to leave it.
    fn bare_mode(&mut self, ctx: &egui::Context) {
        let plain = |key| ctx.input_mut(|i| !i.modifiers.any() && i.consume_key(egui::Modifiers::NONE, key));
        if !ctx.egui_wants_keyboard_input() && plain(egui::Key::C) || self.contemplation.is_some() && plain(egui::Key::Escape) {
            self.toggle_contemplation(ctx);
        }
        let toggle = ctx.input_mut(|i| i.consume_key(egui::Modifiers::NONE, egui::Key::F2));
        // Escape first lets go of what is being dragged.
        let leave = self.bare && ctx.input_mut(|i| !i.pointer.any_down() && i.consume_key(egui::Modifiers::NONE, egui::Key::Escape));
        if toggle || leave {
            self.set_bare(ctx, !self.bare);
        }
        self.system.bare = self.bare;
        let left = self.bare_hint - ctx.input(|i| i.time);
        if self.bare && left > 0.0 {
            let at = ctx.content_rect().center_bottom() - egui::vec2(0.0, 24.0);
            let fade = (left / 0.5).min(1.0) as f32;
            let painter = ctx.layer_painter(egui::LayerId::new(egui::Order::Tooltip, egui::Id::unique("bare_hint")));
            let text = if self.contemplation.is_some() { "Mode contemplatif : C, Échap ou la souris pour reprendre la main" } else { "Mode capture : F2 ou Échap pour retrouver l'interface" };
            for (shift, color) in [(1.0, egui::Color32::BLACK), (0.0, egui::Color32::WHITE)] {
                painter.text(at + egui::vec2(shift, shift), egui::Align2::CENTER_BOTTOM, text, egui::FontId::proportional(15.0), color.gamma_multiply(fade));
            }
            ctx.request_repaint();
        }
    }

    /// The settings on the left, the data sheet and the view panel on the right.
    fn side_panels(&mut self, ctx: &egui::Context, root: &mut egui::Ui) {
        egui::Panel::left("controls").resizable(true).default_size(320.0).show(root, |ui| {
            let acting = ctx.input(|i| i.pointer.any_down() || i.pointer.any_released() || i.events.iter().any(|e| matches!(e, egui::Event::Key { .. } | egui::Event::Text(_) | egui::Event::Paste(_))));
            let before = (self.editing.is_some() && !self.edited && acting).then(|| self.body_preset());
            let shown = before.as_ref().map(|_| self.preset.to_json());
            self.controls(ui);
            if let Some(before) = before.filter(|_| shown.is_some_and(|s| s != self.preset.to_json())) {
                self.opened = before.exact_code();
                self.edited = true;
            }
        });
        egui::Panel::right("infos").resizable(true).default_size(300.0).show(root, |ui| {
            // The view panel at the bottom, the planet's data sheet above it.
            egui::Panel::bottom("vue").resizable(false).show(ui, |ui| self.view_controls(ui));
            egui::ScrollArea::vertical().show(ui, |ui| info::panel(ui, &self.preset, self.stats.as_ref()));
        });
    }

    fn frame_ui(&mut self, root: &mut egui::Ui, rs: &egui_wgpu::RenderState) {
        let rs = rs.clone();
        let ctx = root.ctx().clone();
        self.note_state(false);
        self.bare_mode(&ctx);
        self.lights_window(&ctx);
        if !self.bare {
            self.crash_notice(&ctx);
            self.mode_bar(root);
        }
        let picked = if self.bare { None } else { self.gallery.window(&ctx, &self.icons, fresh_seed(root)) };
        if let Some(code) = picked {
            match Preset::from_code(&code) {
                Ok(p) => {
                    // A planet of its own: it does not take the place of a body of the system.
                    if self.leave_system() {
                        // The planet of its own that was there is the one replaced.
                        if let Some(alone) = self.alone.take() {
                            self.set_from_code(alone);
                        }
                        self.replace_planet(p);
                        self.dirty = true;
                        self.gallery.open = false;
                    }
                }
                Err(e) => self.status = format!("Erreur : {e}"),
            }
        }
        if self.mode == Mode::System {
            self.system_ui(root, &rs);
            // The edited body keeps to the system's clock while the system is shown.
            if self.editing.is_some() {
                self.days0 = self.system.days - self.view.sim_hours / 24.0;
            }
            return;
        }

        // Space plays and pauses, unless text is being typed. Taken before the widgets, so a
        // focused button does not also react to it.
        if !ctx.egui_wants_keyboard_input() && ctx.input_mut(|i| i.consume_key(egui::Modifiers::NONE, egui::Key::Space)) {
            self.playing = !self.playing;
        }

        if self.editing.is_some() {
            // Pictures of the bodies in the sky (and the medallion) keep coming.
            let s = &mut self.system;
            s.thumbs.update(&rs, &self.generator, &s.sys, std::time::Duration::from_millis(20));
            if s.thumbs.busy() || s.thumbs.wants_more() {
                ctx.request_repaint();
            }
        }
        self.search_key(&ctx);
        self.edition_key(&ctx);
        if !self.bare {
            self.side_panels(&ctx, root);
        } else if self.preset.gas.enabled || self.preset.stellar.enabled {
            // As the view panel does: no climate layers on these.
            self.view.layer = Layer::Normal;
        }

        // While something is dragged, regenerate at a preview resolution: a full one costs
        // ~80 ms and a gigabyte of textures at 2048, which made sliders lag and jump.
        // Full resolution comes back as soon as the drag ends.
        let dragging = ctx.dragged_id().is_some();
        // City worlds are always generated at their finest detail.
        let res = self.preset.generation_resolution(self.resolution);
        let target = if dragging { res.min(PREVIEW_RESOLUTION) } else { res };
        if self.dirty || (!dragging && self.generated_res != res) {
            // A drag generates every frame: the disk then follows once a second.
            self.note_state(!dragging);
            if !dragging {
                crash::event(&format!("Génération de la planète en {target}"));
            }
            if target >= 4096 || self.preset.is_city_world() && target > PREVIEW_RESOLUTION {
                // Fine fields take gigabytes: let the old ones go first rather than hold
                // both at once.
                self.renderer.release_fields();
                self.planet = None;
                self.patch = None;
                self.patch_job = None;
                let _ = rs.device.poll(eframe::wgpu::PollType::wait_indefinitely());
            }
            let planet = self.generator.generate(&rs.device, &rs.queue, &self.preset, target);
            self.renderer.set_planet(&rs.device, &planet);
            self.scene_serial += 1;
            self.generated_res = target;
            self.dirty = false;
            // Surface figures and the map follow the full-resolution fields only.
            let surface = !self.preset.gas.enabled && !self.preset.stellar.enabled;
            if !dragging {
                self.stats = if surface { self.maps.stats(&rs.device, &rs.queue, &planet, &self.preset).ok() } else { None };
                self.map.dirty = true;
            }
            self.planet = Some(planet);
            self.patch = None;
            self.patch_job = None;
        }
        if self.set_down && self.planet.is_some() && !self.dirty {
            self.set_down = false;
            self.land(&rs);
        }
        self.update_ground(&ctx, &rs);
        self.contemplate(&ctx);
        if self.view.ground.is_none() || self.patch_from_ground() {
            self.update_patch(&ctx, &rs, dragging);
        }
        if !self.bare {
            self.map_window(&ctx, &rs);
        }

        egui::CentralPanel::default().frame(egui::Frame::NONE.fill(egui::Color32::BLACK)).show(root, |ui| {
            let avail = ui.available_size();
            let ppp = ctx.pixels_per_point();
            let size = [((avail.x * ppp) as u32).max(16), ((avail.y * ppp) as u32).max(16)];
            Self::ensure_viewport(&mut self.viewport, &rs, size);
            self.aspect = size[0] as f32 / size[1].max(1) as f32;

            self.run_clocks(&ctx);
            self.update_sky();
            self.update_motion(ctx.input(|i| i.stable_dt).min(0.1));
            if let Some(f) = &mut self.flight {
                if f.step(ctx.input(|i| i.stable_dt), &mut self.view.camera) {
                    self.flight = None;
                    self.descent = None;
                }
                self.last_move = ctx.input(|i| i.time);
                ctx.request_repaint();
            }
            // While the view moves, lighter ray marches keep the frame rate up; the full
            // quality frame follows as soon as it has been still for a moment.
            let now = ctx.input(|i| i.time);
            let moving = self.playing || dragging || now - self.last_move < 0.15;
            self.view.interactive = moving;
            if moving && !self.playing {
                ctx.request_repaint_after(std::time::Duration::from_millis(160));
            }
            // The camera stays out of the other bodies, which stand at their true place.
            let frame = egui::Rect::from_min_size(ui.available_rect_before_wrap().min, avail);
            let low = self.view.ground.is_some();
            if let Some(s) = self.sky.as_ref().filter(|_| !low) {
                self.view.camera.distance = s.clear_distance(&self.view.camera, None);
            }
            // Low over the ground, the daylight hides the other worlds.
            let (beside, layered) = if low { (None, false) } else { self.update_neighbour(&rs, frame) };
            let seen_from = self.renderer.camera(&self.preset, &self.view);
            self.view.star = self.sky.as_ref().and_then(|s| s.star_view(&seen_from, self.preset.star.intensity, self.lens_flares));
            self.view.companions = self.sky.as_ref().map_or([None; 2], |s| s.companion_views(&seen_from, self.preset.star.intensity, self.lens_flares));
            self.view.shine = self.sky.as_ref().and_then(|s| s.shine(&self.system.sys));
            // The star's own glare stays true; the worlds may be shown under the Earth's light.
            let relative = self.system.relative_light();
            let mut shown = system_view::drawn(&self.preset, relative);
            if let Some(s) = self.sky.as_ref().filter(|_| self.system.sys.stars.len() > 1) {
                s.lit(shown.to_mut(), &self.system.sys);
            }
            let c = &self.view.camera;
            let key = RenderKey {
                preset: shown.to_json(),
                relative,
                view: [
                    c.yaw,
                    c.pitch,
                    c.distance,
                    c.look[0],
                    c.look[1],
                    c.slide[0],
                    c.slide[1],
                    c.fov_y,
                    self.view.rotation,
                    self.view.exposure,
                    self.view.sim_hours as f32,
                    self.view.time,
                    self.view.layer as u32 as f32,
                    self.view.layer_opacity,
                    self.view.eclipse.count as f32,
                    self.view.eclipse.bodies.iter().flatten().sum::<f32>(),
                    self.view.sky_turn,
                ],
                lights: self.view.lights,
                ground: self.view.ground,
                gaze: c.gaze,
                star: self.view.star,
                suns: (self.view.companions, self.view.shine.filter(|s| s.sun)),
                layers: (beside, layered),
                interactive: moving,
                size,
                scene: self.scene_serial,
            };
            // (A still view of the ground takes a few frames to be at its finest.)
            let settling = low && self.renderer.settling();
            if settling {
                ctx.request_repaint();
            }
            if settling || self.last_render.as_ref() != Some(&key) {
                use planetgen_render::Part;
                let mut view = self.view;
                view.camera.distance = view.camera.distance.min(MAX_RENDERED);
                if let Some([eye, _, _]) = &mut view.camera.gaze {
                    *eye = eye.clamp_length_max(MAX_RENDERED);
                }
                let draw = |renderer: &mut Renderer, vp: &Viewport, preset: &Preset, view: &View| {
                    let mut encoder = rs.device.create_command_encoder(&Default::default());
                    renderer.render(&rs.device, &rs.queue, &mut encoder, &vp.view, size[0], size[1], preset, view);
                    rs.queue.submit([encoder.finish()]);
                };
                let vp = self.viewport.as_ref().expect("viewport");
                if layered {
                    // Space, then the body on its own: what is behind it goes between.
                    Self::ensure_viewport(&mut self.body_view, &rs, size);
                    view.part = Part::Space;
                    draw(&mut self.renderer, vp, &shown, &view);
                    view.part = Part::Body;
                    draw(&mut self.renderer, self.body_view.as_ref().expect("viewport"), &shown, &view);
                } else {
                    draw(&mut self.renderer, vp, &shown, &view);
                }
                if let (Some(id), Some(n), Some(sky)) = (beside, self.neighbour.as_mut(), self.sky.as_ref()) {
                    // The neighbour under its own sky: its season and light, the shadows of
                    // the others (the edited body's among them), seen by the same camera.
                    let sys = &self.system.sys;
                    let theirs = sys.body(id).and_then(|b| Some((b.preset.clone(), sky::Sky::compute(sys, id, self.system.days, &b.preset)?)));
                    if let Some((mut preset, s)) = theirs {
                        if let Some(camera) = sky.camera_at(id, &s, &self.view.camera) {
                            preset.rotation.season = s.season;
                            preset.star.intensity *= s.light;
                            let mut preset = system_view::drawn(&preset, relative);
                            if sys.stars.len() > 1 {
                                s.lit(preset.to_mut(), sys);
                            }
                            Self::ensure_viewport(&mut self.neighbour_view, &rs, size);
                            let view = View { camera, transparent: true, eclipse: s.eclipse, star: None, companions: [None; 2], shine: s.shine(sys), layer: Layer::Normal, part: Part::Whole, rotation: 0.0, ..self.view };
                            draw(&mut n.renderer, self.neighbour_view.as_ref().expect("viewport"), &preset, &view);
                        }
                    }
                }
                self.last_render = Some(key);
            }
            self.edition_picked(&ctx, &rs.device);
            let vp = self.viewport.as_ref().expect("viewport");

            let response = ui.add(egui::Image::new((vp.id, avail)).sense(egui::Sense::click_and_drag()));
            let mut pointed = None;
            if let Some(sky) = self.sky.as_ref().filter(|_| !low) {
                let layers = sky::Layers {
                    neighbour: beside.zip(self.neighbour_view.as_ref().map(|v| v.id)),
                    body: self.body_view.as_ref().filter(|_| layered).map(|v| v.id),
                };
                sky.paint(ui.painter(), response.rect, &self.view.camera, &self.system.thumbs, layers, ppp);
                let lines = self.orbit_motion && !self.bare;
                if lines {
                    sky.paint_orbits(ui.painter(), response.rect, &self.view.camera, &self.system.sys, self.system.days);
                }
                if let Some(m) = self.motion.as_ref().filter(|_| lines) {
                    let rate = if self.playing { sky.dust_step(m, self.sim_speed as f64, self.view.camera.distance as f64, 0.0).0 } else { 0.0 };
                    sky.paint_motion(ui.painter(), response.rect, &self.view.camera, m, self.dust, rate);
                }
                let medallion = (self.sky_inset && !self.bare).then(|| {
                    let size = inset_size(response.rect) + egui::vec2(12.0, 40.0);
                    egui::Rect::from_min_size(response.rect.left_bottom() + egui::vec2(10.0, -10.0 - size.y), size)
                });
                let hovered = sky.paint_names(ui.painter(), response.rect, &self.view.camera, self.sky_names && !self.bare, response.hover_pos(), medallion);
                if let Some(b) = hovered.and_then(|id| self.system.sys.body(id)) {
                    let km = self.sky_distance_km(b.id);
                    ctx.set_cursor_icon(egui::CursorIcon::PointingHand);
                    if Some(b.id) != self.editing && !self.bare {
                        response.clone().on_hover_ui_at_pointer(|ui| {
                            ui.label(format!("{} · {}", b.name, system_view::km_text(km)));
                            ui.small("double-clic : centrer · triple-clic : y aller");
                        });
                    }
                }
                pointed = hovered;
            }
            if self.sky.is_some() && self.sky_inset && !self.bare {
                self.inset(&ctx, response.rect);
            }
            if !self.bare {
                self.search_panel(&ctx, &rs, response.rect);
            }
            self.edition_click(&ctx, &response);
            self.edition_window(&ctx, response.rect);
            self.key_hints(ui, response.rect);
            if let Some(g) = self.view.ground.filter(|_| !self.bare) {
                let tall = g.altitude + self.renderer.ground_elevation();
                let km = |m: f64| if m < 10.0 { format!("{m:.1} m").replace('.', ",") } else if m < 10_000.0 { format!("{:.0} m", m) } else { format!("{:.0} km", m / 1000.0) };
                let text = format!("{} au-dessus {} ({} d'altitude)\nZQSD : avancer à {} (Ctrl + molette : vitesse)\nglisser : se déplacer · clic droit : regarder autour · clic molette : recentrer", km(g.altitude), self.over(), km(tall), speed_text(self.low_pace(&g) * self.travel_speed));
                let at = response.rect.center_bottom() - egui::vec2(0.0, 12.0);
                let font = egui::FontId::proportional(13.0);
                ui.painter().text(at + egui::vec2(1.0, 1.0), egui::Align2::CENTER_BOTTOM, &text, font.clone(), egui::Color32::from_black_alpha(200));
                ui.painter().text(at, egui::Align2::CENTER_BOTTOM, &text, font, egui::Color32::from_white_alpha(220));
            }
            if self.sky.is_some() && !low {
                self.body_clicks(&ctx, &response, pointed);
            } else if response.double_clicked() && !self.edition.on {
                self.view.ground = None;
                self.view.camera.recentre();
                self.view.camera.distance = framing_distance(&self.preset);
            }
            let recentre = response.hovered() && ctx.input(|i| i.pointer.button_pressed(egui::PointerButton::Middle));
            // ZQSD travel over the surface, Ctrl + wheel sets how fast.
            let notch = if response.hovered() { ctx.input(|i| i.zoom_delta()) as f64 } else { 1.0 };
            if notch != 1.0 {
                self.travel_speed = (self.travel_speed * notch).clamp(TRAVEL[0], TRAVEL[1]);
                self.travel_shown = now + 1.5;
                ctx.request_repaint();
            }
            let travel = travel_keys(&ctx).map(|[right, ahead]| {
                ctx.request_repaint();
                let step = self.travel_speed * ctx.input(|i| i.stable_dt).min(0.1) as f64;
                [right * step, ahead * step]
            });
            if self.view.ground.is_none() && now < self.travel_shown && !self.bare {
                let text = format!("Vitesse ZQSD : × {:.2}", self.travel_speed);
                let at = response.rect.center_bottom() - egui::vec2(0.0, 12.0);
                let font = egui::FontId::proportional(13.0);
                ui.painter().text(at + egui::vec2(1.0, 1.0), egui::Align2::CENTER_BOTTOM, &text, font.clone(), egui::Color32::from_black_alpha(200));
                ui.painter().text(at, egui::Align2::CENTER_BOTTOM, &text, font, egui::Color32::from_white_alpha(220));
                ctx.request_repaint_after(std::time::Duration::from_millis(200));
            }
            // The user takes the camera back from the descent whenever they like.
            if travel.is_some() || recentre || response.dragged() || (response.hovered() && ctx.input(|i| i.smooth_scroll_delta.y) != 0.0) {
                self.descent = None;
            }
            if self.descend(&ctx, &rs) {
                return;
            }
            if let Some(g) = self.view.ground {
                self.ground_camera(&ctx, &response, g, travel, recentre);
            } else {
                self.orbit_camera(&ctx, &rs, &response, travel, recentre);
            }
        });
    }

    /// The clocks move on: the simulation's while it plays, and that of what always moves.
    fn run_clocks(&mut self, ctx: &egui::Context) {
        if self.playing {
            let hours = tick(&mut self.view, ctx.input(|i| i.stable_dt).min(0.1), self.sim_speed);
            if self.editing.is_none() {
                advance_year(&mut self.preset, self.year, hours);
            }
            ctx.request_repaint();
        }
        if !self.playing && (self.contemplation.is_some() || self.view.ground.is_some_and(|g| g.altitude < if self.preset.is_city_world() { 12_000.0 } else { 120.0 })) && ctx.input(|i| i.focused) {
            // Down there the wind, the waves and the traffic never stop, nor do the lamps on the
            // towers of a city blink any less, seen from higher up.
            self.view.time += ctx.input(|i| i.stable_dt).min(0.1);
            ctx.request_repaint();
        }
    }

    /// The camera low over the ground, moved by the mouse, the wheel and the keys (`travel`: to
    /// the right and ahead).
    fn ground_camera(&mut self, ctx: &egui::Context, response: &egui::Response, mut g: GroundCam, travel: Option<[f64; 2]>, recentre: bool) {
        let was = g;
        let pace = self.low_pace(&g);
        let d = response.drag_delta();
        if response.dragged_by(egui::PointerButton::Primary) {
            // The ground follows the pointer (at the middle of the view).
            let m = 2.0 * pace * (g.fov() * 0.5).tan() / response.rect.height().max(1.0) as f64 / g.tilt.cos().max(0.35);
            g.glide(&self.preset, -d.x as f64 * m, d.y as f64 * m);
        } else if response.dragged_by(egui::PointerButton::Secondary) {
            g.heading += d.x as f64 * 0.005;
            self.lean = (g.tilt - d.y as f64 * 0.005).clamp(0.0, std::f64::consts::PI) - g.natural_tilt();
            self.lean_left = 0.0;
            g.lean(self.lean);
        }
        if recentre {
            // As the camera stands by itself: the same way up as from orbit.
            let c = self.view.camera;
            let (yaw, pitch, distance) = g.to_orbit(&self.preset, &self.view);
            let above = View { camera: planetgen_render::Camera { yaw, pitch, distance, ..c }, ..self.view };
            g.heading = GroundCam::from_orbit(&self.preset, &above).heading;
            self.lean = 0.0;
            self.lean_left = 0.0;
            g.lean(0.0);
            ctx.request_repaint();
        }
        if let Some([right, ahead]) = travel {
            // The height above the ground each second: the same pace on screen at any altitude.
            g.glide(&self.preset, right * pace, ahead * pace);
        }
        let scroll = if response.hovered() { ctx.input(|i| i.smooth_scroll_delta.y) } else { 0.0 };
        // (Near a plate the wheel goes by the distance to it.)
        let factor = 1.0 + ((-scroll as f64 * 0.004).exp() - 1.0) * pace / g.altitude;
        let low = scroll == 0.0 || g.rise(&self.preset, &self.view, factor, &mut self.lean);
        if low {
            self.meet_solids(was, &mut g, ctx.input(|i| i.stable_dt).min(0.05) as f64, scroll > 0.0);
            self.view.ground = Some(g);
        } else {
            let c = &mut self.view.camera;
            (c.yaw, c.pitch, c.distance) = g.to_orbit(&self.preset, &View { camera: *c, ..self.view });
            self.view.ground = None;
        }
        if g != was || self.lean_left != 0.0 || scroll != 0.0 || response.dragged() {
            ctx.request_repaint();
        }
    }

    /// The camera round the planet, moved by the mouse, the wheel and the keys, down to where the
    /// low flight takes over.
    fn orbit_camera(&mut self, ctx: &egui::Context, rs: &egui_wgpu::RenderState, response: &egui::Response, travel: Option<[f64; 2]>, recentre: bool) {
        if self.flight.as_ref().is_some_and(|f| f.turned()) {
            // The user takes the camera back.
            let taken = response.drag_delta() != egui::Vec2::ZERO || travel.is_some() || (response.hovered() && ctx.input(|i| i.smooth_scroll_delta.y) != 0.0);
            if taken {
                self.flight = None;
                self.descent = None;
            }
        }
        if self.flight.is_some() {
            return;
        }
        // All but the giants and the stars let one down to their ground, made ready as one comes near.
        let lands = planetgen_render::can_land(&self.preset);
        let ready = lands && self.view.camera.distance < PREPARE_BELOW && self.renderer.prepare_ground(&rs.device, &rs.queue, &self.generator, &self.preset);
        let closest = if ready { GROUND_BELOW * 0.99 } else if lands { GROUND_BELOW } else { 1.15 };
        if lands && !ready && self.view.camera.distance < GROUND_BELOW * 1.02 {
            if !self.bare {
                let at = response.rect.center_bottom() - egui::vec2(0.0, 12.0);
                ctx.layer_painter(response.layer_id).text(at, egui::Align2::CENTER_BOTTOM, "Préparation du sol…", egui::FontId::proportional(13.0), egui::Color32::from_white_alpha(220));
            }
            ctx.request_repaint_after(std::time::Duration::from_millis(100));
        }
        let farthest = match self.editing.and_then(|id| self.system.sys.body(id)) {
            Some(b) => (MAX_DISTANCE_KM / b.info.radius_km.max(1.0)) as f32,
            None => MAX_DISTANCE,
        };
        let cam = &mut self.view.camera;
        if response.dragged_by(egui::PointerButton::Secondary) {
            // The camera turns on itself, where it stands.
            let d = response.drag_delta();
            cam.look[0] = (cam.look[0] + d.x * LOOK_SPEED + std::f32::consts::PI).rem_euclid(std::f32::consts::TAU) - std::f32::consts::PI;
            cam.look[1] = (cam.look[1] - d.y * LOOK_SPEED).clamp(-1.5, 1.5);
            self.recentring = false;
        }
        self.recentring |= recentre;
        if self.recentring {
            let k = (-10.0 * ctx.input(|i| i.stable_dt).min(0.1)).exp();
            self.recentring = !cam.ease_back(k, 0.0005);
            ctx.request_repaint();
        }
        if response.dragged_by(egui::PointerButton::Primary) {
            let d = response.drag_delta();
            if ctx.input(|i| i.modifiers.command) {
                // Ctrl: the camera slides sideways, the planet following the pointer.
                if let Some(at) = response.interact_pointer_pos().filter(|_| d != egui::Vec2::ZERO) {
                    let half = response.rect.height().max(1.0) * 0.5;
                    let from = (at - d - response.rect.center()) / half;
                    cam.slide_by([from.x, -from.y], [d.x / half, -d.y / half]);
                    self.recentring = false;
                }
            } else {
                cam.yaw -= d.x * 0.006;
                cam.pitch = (cam.pitch + d.y * 0.006).clamp(-1.5, 1.5);
            }
        }
        if let Some([right, ahead]) = travel {
            // As over the ground, but no faster than the eye follows once far out.
            let pace = (cam.distance as f64 - 1.0).min(0.8);
            let turn = |x: f64| (x * pace).clamp(-0.25, 0.25) as f32;
            cam.yaw += turn(right) / cam.pitch.cos().max(0.2);
            cam.pitch = (cam.pitch + turn(ahead)).clamp(-1.5, 1.5);
        }
        if response.hovered() {
            let scroll = ctx.input(|i| i.smooth_scroll_delta.y);
            if scroll != 0.0 {
                // Larger steps far out: there are up to nine powers of ten to cross.
                let step = 0.002 + 0.004 * ((cam.distance - 20.0) / 200.0).clamp(0.0, 1.0);
                // Close in, the steps follow the height rather than the distance.
                cam.distance = if lands && cam.distance < 1.5 {
                    1.0 + (cam.distance - 1.0) * (-scroll * 0.004).exp()
                } else {
                    cam.distance * (-scroll * step).exp()
                };
                cam.distance = cam.distance.clamp(closest, farthest);
                if let Some(s) = &self.sky {
                    cam.distance = s.clear_distance(cam, Some(scroll < 0.0));
                }
                // On the way down to the ground the view comes back to the planet, which the
                // low flight takes over looking straight down.
                if lands && scroll > 0.0 && cam.distance < 1.5 {
                    let k = (-scroll * 0.012).exp();
                    cam.ease_back(k, 0.02);
                }
                if ready && scroll > 0.0 && cam.distance < GROUND_BELOW && cam.centred() {
                    self.lean = 0.0;
                    self.view.ground = Some(GroundCam::from_orbit(&self.preset, &self.view));
                    ctx.request_repaint();
                }
            }
        }
    }
}

/// Simulated hours run at the chosen speed; the animation clock (waves, pulses, lightning
/// flicker) in real time. The hours gone by.
fn tick(view: &mut View, dt: f32, speed: f32) -> f32 {
    let hours = dt * speed / 3600.0;
    view.sim_hours += hours as f64;
    view.time += dt;
    hours
}

/// A body's year, from its orbit in the system (a moon's is its planet's).
#[derive(Clone, Copy, Debug)]
pub(crate) struct Year {
    /// Length, hours.
    hours: f32,
    /// Eccentricity of the orbit round the star.
    e: f32,
    /// The starlight at the mean distance (Preset::star.intensity as the system set it).
    intensity: f32,
}

impl Year {
    pub(crate) fn of(sys: &planetgen_core::StarSystem, id: u32) -> Option<Year> {
        let b = sys.body(id)?;
        if b.role == planetgen_core::Role::Star {
            return None;
        }
        // Round the star: a moon goes round with its planet.
        let around = b.parent.and_then(|h| sys.body(h)).unwrap_or(b);
        Some(Year {
            hours: (around.info.period_days * 24.0).max(1.0) as f32,
            e: around.orbit.e.clamp(0.0, 0.95) as f32,
            intensity: b.preset.star.intensity,
        })
    }
}

/// While the simulation plays, the year goes round: the season moves on along the orbit
/// (the slider with it), and on an eccentric orbit the light swells towards periapsis
/// and fades towards apoapsis. A body of no system keeps an Earth's year. The simulated
/// climate follows: the star's height over each latitude, hence its warmth, the
/// atmosphere, the seas, the snow and the ice, all move with the season.
fn advance_year(p: &mut Preset, year: Option<Year>, hours: f32) {
    if p.stellar.enabled || p.climate.tidal || hours <= 0.0 {
        return;
    }
    let length = year.map_or(365.25 * 24.0, |y| y.hours);
    p.rotation.season = (p.rotation.season + 360.0 * hours / length).rem_euclid(360.0);
    if let Some(y) = year.filter(|y| y.e > 0.0) {
        // Distance over the mean one (periapsis at season 0), and the light as the
        // system softens it (star_intensity: insolation^0.35).
        let r = 1.0 - y.e * p.rotation.season.to_radians().cos();
        p.star.intensity = y.intensity * (1.0f32 / (r * r)).powf(0.35);
    }
}


impl App {
    /// The tabs across the top: the system on a plate, in 3D (where its bodies are edited) and
    /// on a plan, and the planet of no system; once a body has been changed, applying it to the
    /// system or giving it up.
    fn mode_bar(&mut self, root: &mut egui::Ui) {
        egui::Panel::top("modes").show(root, |ui| {
            ui.horizontal(|ui| {
                use system_view::SysMode;
                let sys_mode = self.system.mode;
                let (flat, solo) = (self.mode == Mode::System, self.editing.is_none());
                let tab = |ui: &mut egui::Ui, on: bool, label: &str, tip: &str| ui.selectable_label(on, egui::RichText::new(label).size(15.0)).on_hover_text(tip).clicked();
                if tab(ui, flat && sys_mode == SysMode::Relative, "Vue relative", "Tailles, distances et mondes du système, en planches") {
                    self.mode = Mode::System;
                    self.system.mode = SysMode::Relative;
                }
                if tab(ui, !flat && !solo, "Système", "Tout le système en 3D, à l'échelle. Double-clic sur un astre : centrer la vue sur lui ; triple-clic : voler jusqu'à lui") {
                    self.enter_system();
                }
                if tab(ui, flat && sys_mode == SysMode::Full, "Plan du système", "Les orbites sur un plan, en échelle logarithmique ou vraie") {
                    self.mode = Mode::System;
                    self.system.mode = SysMode::Full;
                }
                if tab(ui, !flat && solo, "Planète seule", "Une planète hors de tout système") && (flat || !solo) {
                    if self.editing.is_none() {
                        self.mode = Mode::Planet;
                    } else if self.leave_system() {
                        if let Some(p) = self.alone.take() {
                            self.set_from_code(p);
                            self.dirty = true;
                        }
                    }
                }
                ui.separator();
                self.system.light_button(ui);
                ui.separator();
                ui.toggle_value(&mut self.gallery.open, "Une planète par type")
                    .on_hover_text("Une planète de chaque type, à ouvrir d'un clic, et la liste des types habitables, que tu choisis");
                let lands = !flat && self.planet.is_some() && !self.dirty && planetgen_render::can_land(&self.preset);
                let hint = if lands { "Descend jusqu'au sol, à hauteur d'homme, dans un bel endroit de cette planète (un autre à chaque clic). ZQSD pour marcher, clic droit pour regarder autour" } else { "Ni les géantes ni les étoiles n'ont de sol où se poser" };
                if ui.add_enabled(lands, egui::Button::new("Se poser")).on_hover_text(hint).on_disabled_hover_text(hint).clicked() {
                    self.set_down = true;
                }
                let hint = "La caméra se promène toute seule : elle regarde autour d'elle, marche, bondit de toit en toit, survole le paysage, puis change d'endroit (C). C, Échap ou la souris pour reprendre la main";
                if ui.add_enabled(!flat, egui::Button::new("Contempler")).on_hover_text(hint).on_disabled_hover_text("Ouvre d'abord une planète").clicked() {
                    self.toggle_contemplation(&ui.ctx().clone());
                }
                if ui.button("Mode capture").on_hover_text("Masque toute l'interface, les noms et les orbites, pour des captures d'écran propres (F2). F2 ou Échap pour revenir").clicked() {
                    self.set_bare(&ui.ctx().clone(), true);
                }
                ui.toggle_value(&mut self.lights_open, "Debug lumière")
                    .on_hover_text("Règle en direct la lumière ambiante de toutes les planètes, celles d'aujourd'hui et les prochaines (F3)");
                if !flat && !solo {
                    ui.separator();
                    if ui.button("Vue d'ensemble").on_hover_text("Recule jusqu'à voir tout le système, autour de son étoile").clicked() {
                        self.overview();
                    }
                }
                if let Some(id) = self.editing.filter(|_| self.touched()) {
                    ui.separator();
                    let name = self.system.sys.body(id).map(|b| b.name.clone()).unwrap_or_default();
                    ui.label(format!("Retouche de « {name} »"));
                    if ui.button("✔ Appliquer au système").on_hover_text("Remplace ce corps du système par la planète telle qu'elle est dans l'éditeur").clicked() {
                        let code = self.body_preset().exact_code();
                        match self.system.sys.set_code(id, &code) {
                            Ok(()) => {
                                self.system.status = format!("{name} mis à jour");
                                self.system.selected = Some(id);
                                self.system.changed();
                                self.reopen(id);
                            }
                            Err(e) => self.status = format!("Impossible d'appliquer : {e}"),
                        }
                    }
                    if ui.button("Abandonner").clicked() {
                        self.reopen(id);
                    }
                }
                if let Some((text, left)) = &mut self.notice {
                    ui.separator();
                    ui.colored_label(egui::Color32::from_rgb(240, 180, 90), text.as_str());
                    *left -= ui.input(|i| i.stable_dt).min(0.1);
                    if *left <= 0.0 {
                        self.notice = None;
                    }
                    ui.ctx().request_repaint_after(std::time::Duration::from_millis(100));
                }
            });
        });
    }

    fn system_ui(&mut self, root: &mut egui::Ui, rs: &egui_wgpu::RenderState) {
        let s = &mut self.system;
        s.thumbs.update(rs, &self.generator, &s.sys, std::time::Duration::from_millis(30));
        if s.thumbs.busy() || s.thumbs.wants_more() {
            root.ctx().request_repaint();
        }
        let mut action = None;
        if !self.bare {
            egui::Panel::left("sys_controls").resizable(true).default_size(340.0).size_range(260.0..=560.0).show(root, |ui| {
                let f = fresh_seed(ui);
                let held = self.touched();
                self.system.controls(ui, f, held);
            });
            egui::Panel::right("sys_info").resizable(true).default_size(320.0).size_range(240.0..=560.0).show(root, |ui| {
                let f = fresh_seed(ui);
                egui::ScrollArea::vertical().show(ui, |ui| {
                    if let Some(a) = self.system.info(ui, f) {
                        action = Some(a);
                    }
                });
            });
        }
        egui::CentralPanel::default().frame(egui::Frame::NONE.fill(egui::Color32::from_rgb(8, 11, 19))).show(root, |ui| {
            let view = ui.max_rect();
            if let Some(a) = self.system.central(ui) {
                action = Some(a);
            }
            self.key_hints(ui, view);
        });
        if let Some(system_view::Action::Edit(id)) = action {
            if self.editing == Some(id) && self.home == self.system.sys.code() {
                self.mode = Mode::Planet;
                self.fly();
            } else if !self.held() {
                self.open_body(id);
            }
        }
    }

    /// A body of the system into the editor, in its system: on the system's clock, under
    /// its star, among its moons and the other worlds.
    pub(crate) fn open_body(&mut self, id: u32) {
        let Some(b) = self.system.sys.body(id) else { return };
        if self.editing.is_none() {
            self.alone = Some(self.preset.clone());
        }
        self.preset = b.preset.clone();
        self.replaced.retain(|r| r.0.is_none());
        self.code_input = self.preset.exact_code();
        self.dirty = true;
        self.editing = Some(id);
        self.year = Year::of(&self.system.sys, id);
        self.mode = Mode::Planet;
        self.view.ground = None;
        self.flight = None;
        self.descent = None;
        self.recentring = false;
        self.view.camera.gaze = None;
        self.view.camera.recentre();
        self.view.camera.distance = framing_distance(&self.preset);
        self.status = format!("{} : après une retouche, « Appliquer au système » la garde", b.name);
        self.system.selected = Some(id);
        self.days0 = self.system.days - self.view.sim_hours / 24.0;
        self.edit_season = self.preset.rotation.season;
        self.light_scale = 1.0;
        self.base_intensity = self.preset.star.intensity;
        self.set_intensity = self.preset.star.intensity;
        self.sky = None;
        self.sky_yaw = None;
        self.edited = false;
        self.home = self.system.sys.code();
        self.update_sky();
    }

    /// The body as it is in the editor, without the moment's sky: its own season, and the
    /// light at its mean distance.
    pub(crate) fn body_preset(&self) -> Preset {
        let mut p = self.preset.clone();
        if self.editing.is_some() {
            p.rotation.season = self.edit_season;
            p.star.intensity = self.base_intensity;
        }
        p
    }

    /// Leaves the edited body: the editor stands alone again, the system keeps the day.
    fn close_body(&mut self) {
        self.view.ground = None;
        if self.editing.is_some() {
            self.preset = self.body_preset();
            self.code_input = self.preset.exact_code();
        }
        self.editing = None;
        self.replaced.retain(|r| r.0.is_none());
        self.edited = false;
        self.flight = None;
        self.descent = None;
        self.chain = None;
        self.view.camera.gaze = None;
        self.sky = None;
        self.light_scale = 1.0;
        self.view.eclipse = Default::default();
        self.view.star = None;
        self.view.companions = [None; 2];
        self.view.shine = None;
        self.view.sky_turn = 0.0;
        self.motion = None;
        self.sky_yaw = None;
    }

    /// Which other body to draw in 3D in this view (its fields generated when it changes), and
    /// whether the edited one must be laid over something behind it.
    fn update_neighbour(&mut self, rs: &egui_wgpu::RenderState, frame: egui::Rect) -> (Option<u32>, bool) {
        let Some(sky) = &self.sky else { return (None, false) };
        let cam = &self.view.camera;
        let p = &self.preset;
        let reach = if p.rings.enabled { p.rings.outer.max(1.1) } else { 1.0 + p.atmosphere.height.clamp(0.0, 1.0) + 0.02 };
        let layered = sky.layered(cam, frame, reach as f64);
        let Some(id) = sky.neighbour(cam, frame, self.neighbour.as_ref().map(|n| n.id)) else { return (None, layered) };
        let Some(b) = self.system.sys.body(id) else { return (None, layered) };
        let key = b.preset.to_json();
        if self.neighbour.as_ref().is_none_or(|n| n.id != id || n.key != key) {
            let planet = self.generator.generate(&rs.device, &rs.queue, &b.preset, NEIGHBOUR_RESOLUTION);
            let mut renderer = match self.neighbour.take() {
                Some(n) => n.renderer,
                None => Renderer::with(&rs.device, &self.programs),
            };
            renderer.set_planet(&rs.device, &planet);
            self.neighbour = Some(Neighbour { id, key, renderer });
            self.scene_serial += 1;
        }
        (Some(id), layered)
    }

    /// The movement round the star, after `update_sky`. The renderer keeps the star in one
    /// direction and the system turns about the planet: the starry background turns with it,
    /// and so does the camera while it plays, which leaves it at rest in space.
    fn update_motion(&mut self, dt: f32) {
        let (Some(id), Some(sky)) = (self.editing, &self.sky) else {
            self.motion = None;
            self.sky_yaw = None;
            self.view.sky_turn = 0.0;
            return;
        };
        self.motion = sky.motion(&self.system.sys, id, self.system.days);
        if self.playing && self.orbit_motion {
            if let Some(from) = self.sky_yaw {
                use std::f64::consts::{PI, TAU};
                let turn = (sky.yaw - from + PI).rem_euclid(TAU) - PI;
                self.view.camera.yaw = (self.view.camera.yaw - turn as f32).rem_euclid(std::f32::consts::TAU);
                if let Some(f) = &mut self.flight {
                    f.swing(-turn);
                }
            }
            if let Some(m) = &self.motion {
                self.dust += sky.dust_step(m, self.sim_speed as f64, self.view.camera.distance as f64, dt as f64).1;
            }
        }
        self.sky_yaw = Some(sky.yaw);
        self.view.sky_turn = sky.yaw.rem_euclid(std::f64::consts::TAU) as f32;
    }

    /// The edited body's sky at the editor's moment: its season and light follow its orbit,
    /// the other bodies stand where the system's clock puts them, their shadows fall.
    fn update_sky(&mut self) {
        let Some(id) = self.editing else {
            self.sky = None;
            self.view.eclipse = Default::default();
            return;
        };
        let days = self.days0 + self.view.sim_hours / 24.0;
        self.system.days = days;
        self.sky = sky::Sky::compute(&self.system.sys, id, days, &self.preset);
        match &self.sky {
            Some(s) => {
                self.preset.rotation.season = s.season;
                if self.preset.star.intensity != self.set_intensity {
                    // Changed in the editor (slider, code, style): that is the new light.
                    self.base_intensity = self.preset.star.intensity / self.light_scale.max(1e-6);
                }
                self.preset.star.intensity = self.base_intensity * s.light;
                self.set_intensity = self.preset.star.intensity;
                self.light_scale = s.light;
                self.view.eclipse = s.eclipse;
            }
            None => self.view.eclipse = Default::default(),
        }
    }

    /// Moves the system's clock on to the next eclipse.
    pub(crate) fn jump_to_eclipse(&mut self) {
        let Some(id) = self.editing else { return };
        let now = self.days0 + self.view.sim_hours / 24.0;
        match sky::Sky::next_eclipse(&self.system.sys, id, now, 730.0, &self.preset) {
            Some((day, what)) => {
                self.view.sim_hours = (day - self.days0) * 24.0;
                self.sky_yaw = None;
                self.status = format!("Jour {} : {what}", info::num(day, 2));
                self.update_sky();
            }
            None => self.status = "Pas d'éclipse dans les deux ans".into(),
        }
    }

    /// How far a body of the system is from the edited one now, km.
    fn sky_distance_km(&self, id: u32) -> f64 {
        let Some(me) = self.editing else { return 0.0 };
        let days = self.days0 + self.view.sim_hours / 24.0;
        let (a, b) = (self.system.sys.position(me, days), self.system.sys.position(id, days));
        let d = [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
        (d[0] * d[0] + d[1] * d[1] + d[2] * d[2]).sqrt() * planetgen_core::AU_KM
    }

    /// The whole system in the bottom-left corner of the view, on the editor's clock.
    fn inset(&mut self, ctx: &egui::Context, view: egui::Rect) {
        let size = inset_size(view);
        let mut action = None;
        egui::Area::new(egui::Id::unique("system_inset"))
            .order(egui::Order::Foreground)
            .pivot(egui::Align2::LEFT_BOTTOM)
            .fixed_pos(egui::pos2(view.left() + 10.0, view.bottom() - 10.0))
            .show(ctx, |ui| {
                egui::Frame::new()
                    .fill(egui::Color32::from_rgba_unmultiplied(8, 11, 19, 235))
                    .stroke(egui::Stroke::new(1.0, egui::Color32::from_rgb(60, 64, 78)))
                    .corner_radius(4.0)
                    .inner_margin(4.0)
                    .show(ui, |ui| {
                        ui.horizontal(|ui| {
                            ui.small(format!("Système · jour {}", info::num(self.system.days, 1)));
                            if ui.small_button("Agrandir").on_hover_text("Le plan du système en grand").clicked() {
                                self.mode = Mode::System;
                                self.system.mode = system_view::SysMode::Full;
                            }
                        });
                        action = self.system.inset(ui, size);
                    });
            });
        if let Some(system_view::Action::Edit(id)) = action {
            if self.centre_on(id) {
                self.fly();
            }
        }
    }

}

/// Size of the system's medallion in a view.
fn inset_size(view: egui::Rect) -> egui::Vec2 {
    egui::vec2((view.width() * 0.28).clamp(220.0, 380.0), (view.height() * 0.3).clamp(160.0, 280.0))
}

/// Whether a patch already shows the wanted region at least about as finely.
fn covers(have: &PatchSpec, want: &PatchSpec) -> bool {
    let dot = have.center.iter().zip(want.center.iter()).map(|(a, b)| a * b).sum::<f32>().clamp(-1.0, 1.0);
    let offset = dot.acos();
    let (h, w) = (have.half_tan.atan(), want.half_tan.atan());
    have.size == want.size && offset + w / 1.2 <= h && want.equivalent_resolution() < have.equivalent_resolution() * 1.6
}

pub(crate) fn fresh_seed(ui: &egui::Ui) -> u32 {
    let t = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_nanos() as u64).unwrap_or(0);
    let x = t ^ (ui.ctx().input(|i| i.time).to_bits());
    (x.wrapping_mul(0x9e37_79b9_7f4a_7c15) >> 32) as u32
}

/// Ctrl + Q closes an egui window by default: here it is going left (Q) while setting the speed (Ctrl + wheel).
/// Alt + F4 and the cross still close it.
fn no_quit_key(ctx: &egui::Context) {
    ctx.options_mut(|o| o.quit_shortcuts.clear());
}

/// Where the travel keys held lead, to the right and ahead of the view (length 1): Z and S
/// ahead and back, Q and D to the sides. None while a text is being typed.
fn travel_keys(ctx: &egui::Context) -> Option<[f64; 2]> {
    if ctx.text_edit_focused() {
        return None;
    }
    use egui::Key;
    let axis = |plus, minus| ctx.input(|i| i.key_down(plus) as i32 - i.key_down(minus) as i32) as f64;
    let (right, ahead) = (axis(Key::D, Key::Q), axis(Key::Z, Key::S));
    let n = right.hypot(ahead);
    (n > 0.0).then(|| [right / n, ahead / n])
}

/// A speed given in metres per second.
fn speed_text(v: f64) -> String {
    let kmh = v * 3.6;
    if kmh < 10_000.0 { format!("{kmh:.0} km/h") } else { format!("{:.0} km/s", v / 1000.0) }
}

/// Camera distance that shows a body at its apparent size (giants fill the view, moons less).
fn framing_distance(p: &Preset) -> f32 {
    let fill = (0.9 * (p.size.max(0.1) / 2.0).powf(0.55)).clamp(0.25, 0.92);
    // Half the frame at distance D spans D * tan(16°): put the limb at `fill` of it.
    let mut d = 1.0 / (0.2867 * fill);
    if p.rings.enabled {
        d = d.max(p.rings.outer * 3.8);
    }
    d.clamp(1.3, 20.0)
}

fn class_name(c: BodyClass) -> &'static str {
    match c {
        BodyClass::Temperate => "monde tempéré (terres, mers, vie)",
        BodyClass::Arid => "monde aride",
        BodyClass::Glacial => "monde glaciaire",
        BodyClass::IcyBody => "corps glacé (lune ou naine)",
        BodyClass::Airless => "corps rocheux sans air",
        BodyClass::SulfurMoon => "lune volcanique soufrée",
        BodyClass::Molten => "monde en fusion",
        BodyClass::Shrouded => "monde voilé (couvert ou brume)",
        BodyClass::Giant => "géante ou naine brune",
        BodyClass::Star => "étoile",
    }
}

/// Names of the seven ground colours, as they read on this kind of body.
fn palette_labels(c: BodyClass) -> [&'static str; 7] {
    match c {
        BodyClass::IcyBody => ["Glace claire", "Plaines glacées", "Taches de tholins", "Hauts plateaux", "Roche", "Givre", "Coulées des fractures"],
        BodyClass::Airless => ["Éjectas clairs", "Plaines", "Mers basaltiques", "Hautes terres", "Roche nue", "Poussière claire", "Failles"],
        BodyClass::SulfurMoon => ["Givre de SO₂", "Soufre", "Soufre sombre", "Plateaux", "Calderas", "Givre", "Coulées rouges"],
        BodyClass::Molten => ["Rivages", "Croûte claire", "Croûte sombre", "Hauteurs rouillées", "Basalte frais", "Cendres", "Dépôts"],
        _ => ["Plage", "Plaine sèche", "Plaine humide", "Hautes terres", "Roche", "Neige / glace", "Fractures / dépôts"],
    }
}

/// A button that draws new colours for one part of the planet.
fn reroll(ui: &mut egui::Ui, p: &mut Preset, part: ColorPart) {
    if ui.button("🎲 Nouvelles couleurs").on_hover_text("Tire une nouvelle palette harmonieuse pour cette partie").clicked() {
        p.reroll_colors(part, fresh_seed(ui));
    }
}

/// The colour scale of a display layer: a gradient bar with its range and unit.
fn legend(ui: &mut egui::Ui, lg: &Legend) {
    ui.small(egui::RichText::new(lg.title).strong());
    let (rect, _) = ui.allocate_exact_size(egui::vec2(ui.available_width().min(260.0), 12.0), egui::Sense::hover());
    let col = |c: u32| egui::Color32::from_rgb((c >> 16) as u8, (c >> 8) as u8, c as u8);
    let mut mesh = egui::Mesh::default();
    let n = lg.stops.len();
    for (i, &c) in lg.stops.iter().enumerate() {
        let x = rect.left() + rect.width() * i as f32 / (n - 1) as f32;
        mesh.colored_vertex(egui::pos2(x, rect.top()), col(c));
        mesh.colored_vertex(egui::pos2(x, rect.bottom()), col(c));
        if i > 0 {
            let k = (2 * i) as u32;
            mesh.add_triangle(k - 2, k - 1, k);
            mesh.add_triangle(k - 1, k + 1, k);
        }
    }
    ui.painter().add(egui::Shape::mesh(mesh));
    ui.horizontal(|ui| {
        if let Some([a, b]) = lg.ends {
            ui.small(format!("{a}  →  {b}"));
            return;
        }
        let v = |x: f32| if x.fract() == 0.0 { format!("{x:.0}") } else { format!("{x:.1}") };
        ui.small(format!("{} {}", v(lg.min), lg.unit));
        ui.add_space(8.0);
        ui.small(format!("{} {}", v((lg.min + lg.max) * 0.5), lg.unit));
        ui.add_space(8.0);
        ui.small(format!("{} {}", v(lg.max), lg.unit));
    });
    if !lg.note.is_empty() {
        ui.small(lg.note);
    }
}

fn section(ui: &mut egui::Ui, title: &str, body: impl FnOnce(&mut egui::Ui)) {
    egui::CollapsingHeader::new(title).default_open(true).show(ui, body);
}

/// A slider that keeps the grab offset: egui puts the value right under the pointer, so
/// grabbing the handle a little off its centre made the value jump. Grabbed on or near the
/// handle, the value now moves by as much as the pointer does; clicked elsewhere on the rail,
/// it still jumps there. The offset is applied as the slider writes the value, so what it
/// shows, and the value left on release, are both the corrected ones.
fn slider(ui: &mut egui::Ui, v: &mut f32, range: std::ops::RangeInclusive<f32>, label: &str) {
    slider_with(ui, v, range, label, false);
}

/// A 0..1 share shown as a percentage.
fn slider_pct(ui: &mut egui::Ui, v: &mut f32, label: &str) {
    slider_with(ui, v, 0.0..=1.0, label, true);
}

fn slider_with(ui: &mut egui::Ui, v: &mut f32, range: std::ops::RangeInclusive<f32>, label: &str, pct: bool) {
    let (lo, hi) = (*range.start(), *range.end());
    let (min, max) = (lo.min(hi), hi.max(lo));
    let key = egui::Id::unique(("planetgen_grab_offset", label));
    let ctx = ui.ctx().clone();
    let (down, released) = ctx.input(|i| (i.pointer.primary_down(), i.pointer.primary_released()));
    if !down && !released {
        ctx.data_mut(|d| d.remove::<f32>(key));
    }
    let start = *v;
    let percent = |x: f64, _: std::ops::RangeInclusive<usize>| format!("{:.0} %", x * 100.0);
    let parse = |t: &str| t.trim().trim_end_matches('%').trim().replace(',', ".").parse::<f64>().ok().map(|x| x / 100.0);
    let mut s = egui::Slider::from_get_set(lo as f64..=hi as f64, |set: Option<f64>| {
            // egui also writes the current value back every frame (clamping): not a move.
            if let Some(x) = set.filter(|x| (*x as f32) != *v) {
                let x = x as f32;
                let value = if down || released {
                    // First value written during this press: measure how far it jumped.
                    let offset = match ctx.data(|d| d.get_temp::<f32>(key)) {
                        Some(o) => o,
                        None => {
                            // Within about a handle's width: a grab, not a click on the rail.
                            let jump = x - start;
                            let o = if jump.abs() <= (max - min) * 0.06 { jump } else { 0.0 };
                            ctx.data_mut(|d| d.insert_temp(key, o));
                            o
                        }
                    };
                    x - offset
                } else {
                    x
                };
                *v = value.clamp(min, max);
            }
            *v as f64
        })
        .text(label);
    if pct {
        s = s.custom_formatter(percent).custom_parser(parse);
    }
    ui.add(s);
}

/// The part of a preset the generator reads; the rest only changes how it is drawn.
fn generation_key(p: &Preset) -> String {
    let mut v = serde_json::to_value(p).unwrap_or_default();
    if let Some(o) = v.as_object_mut() {
        for k in ["name", "code", "atmosphere", "rings", "clouds", "size", "physical", "rotation"] {
            o.remove(k);
        }
        if let Some(l) = o.get_mut("liquid").and_then(|l| l.as_object_mut()) {
            l.remove("lava_temperature");
        }
        if let Some(s) = o.get_mut("star").and_then(|s| s.as_object_mut()) {
            s.remove("color");
            s.remove("intensity");
        }
        if let Some(g) = o.get_mut("gas").and_then(|g| g.as_object_mut()) {
            for k in ["oblateness", "layers", "haze_layer", "deck_color", "deck_color2", "haze_color", "volumetric", "thickness", "density", "glow_temperature"] {
                g.remove(k);
            }
        }
    }
    v.to_string()
}

fn color(ui: &mut egui::Ui, c: &mut Rgb, label: &str) {
    ui.horizontal(|ui| {
        ui.color_edit_button_rgb(&mut c.0);
        ui.label(label);
    });
}

fn find_presets_dir() -> PathBuf {
    // Next to the executable when shipped as an .exe, else the repository's presets folder.
    let beside_exe = std::env::current_exe().ok().and_then(|e| e.parent().map(|d| d.join("presets")));
    let candidates = [
        beside_exe.clone(),
        Some(PathBuf::from("presets")),
        Some(PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../presets")),
    ];
    candidates
        .into_iter()
        .flatten()
        .find(|p| p.is_dir())
        .or(beside_exe)
        .unwrap_or_else(|| PathBuf::from("presets"))
}

fn load(path: &Path) -> anyhow::Result<Preset> {
    Preset::from_json(&std::fs::read_to_string(path)?)
}

fn save(dir: &Path, preset: &Preset) -> String {
    let base = if preset.code.is_empty() { preset.name.clone() } else { preset.code.clone() };
    let stem: String = base.to_lowercase().chars().map(|c| if c.is_alphanumeric() { c } else { '-' }).collect();
    let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs()).unwrap_or(0);
    let path = dir.join(format!("{stem}-{stamp}.json"));
    match std::fs::create_dir_all(dir).and_then(|_| std::fs::write(&path, preset.to_json())) {
        Ok(()) => format!("Enregistré : {}", path.display()),
        Err(e) => format!("Erreur : {e}"),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use clap::{CommandFactory, Parser};

    /// Left at a changing speed (Ctrl + wheel, Q held) used to close the window, without a word.
    #[test]
    fn going_left_with_ctrl_does_not_quit() {
        let closes = |ctx: &egui::Context| {
            let modifiers = egui::Modifiers::CTRL | egui::Modifiers::COMMAND;
            let key = egui::Event::Key { key: egui::Key::Q, physical_key: None, pressed: true, repeat: true, modifiers };
            let input = egui::RawInput { events: vec![egui::Event::ModifiersChanged(modifiers), key], ..Default::default() };
            ctx.run_ui(input, |_| {}).viewport_output.values().any(|v| v.commands.contains(&egui::ViewportCommand::Close))
        };
        let ctx = egui::Context::default();
        assert!(closes(&ctx), "egui no longer quits on Ctrl + Q: no_quit_key is of no use");
        no_quit_key(&ctx);
        assert!(!closes(&ctx));
    }

    /// Two years on, at real speed: a second of frames is still a second.
    #[test]
    fn the_clock_never_stalls() {
        let mut v = View { sim_hours: 17_000.0, ..Default::default() };
        for _ in 0..60 {
            tick(&mut v, 1.0 / 60.0, 1.0);
        }
        assert!(((v.sim_hours - 17_000.0) * 3600.0 - 1.0).abs() < 1e-3, "{}", v.sim_hours);
    }

    #[test]
    fn options_are_read_or_refused() {
        Args::command().debug_assert();
        let read = |line: &str| Args::try_parse_from(std::iter::once("app").chain(line.split(' ')));
        let a = read("--code TER-0000002A --mode planete --lieu -12.5,30,1.8,90 --gestes Z:60,-:20,.:5 --clics 1,2:3,4 --cap -0.95 --onglet 1:0:0.5 --touches ZD:3 --size 1600x1000 --lumieres 1,0.5 --eclipse").unwrap_or_else(|e| panic!("{e}"));
        assert_eq!(a.code.unwrap().code, "TER-0000002A");
        assert_eq!((a.place, a.yaw, a.size), (Some([-12.5, 30.0, 1.8, 90.0]), Some(-0.95), Some([1600.0, 1000.0])));
        assert_eq!((a.moves, a.clicks), (vec![('Z', 60), ('-', 20), ('.', 5)], vec![[1.0, 2.0], [3.0, 4.0]]));
        assert_eq!((a.tab, a.keys), (Some((1, Some((0, 0.5)))), Some(("ZD".into(), 3.0))));
        assert!(a.eclipse && !a.bare && a.lights.is_some_and(|l| l.towns == 0.5));
        for wrong in ["--code XYZ-1", "--system SYS-", "--mode planette", "--sceenshot a.png", "--size 1600", "--clics 1,2:3", "--calque 99", "--zoom 3:2", "--frames dix", "--select"] {
            assert!(read(wrong).is_err(), "{wrong}");
        }
    }
}
