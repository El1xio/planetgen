//! `--screenshot FILE.png`: the whole app drawn off screen, without a window, once every
//! picture is rendered. For documentation and for checking the layouts.
//!
//!     planetgen-app --system SYS-STG-0000B99A --mode relatif --size 1600x1000 --screenshot plate.png

use std::sync::Arc;

use eframe::egui;
use eframe::egui_wgpu;
use eframe::wgpu;

use planetgen_core::{ARCHETYPES, Generator};
use planetgen_render::Renderer;

use crate::types::{COLUMNS, TILE};
use crate::{Args, GroundCam, system_view};

/// Frames between two clicks of `--clics`.
const CLICK: u32 = 12;

pub fn run(a: &Args) -> anyhow::Result<()> {
    let path = a.screenshot.clone().expect("screenshot path");
    let gpu = planetgen_core::Gpu::headless()?;
    gpu.device.on_uncaptured_error(Arc::new(|e| eprintln!("WGPU {e}")));
    // Named in the reports; its end with the capture is no loss to report.
    crate::crash::closing();
    crate::crash::watch_gpu(&gpu.adapter, &gpu.device);
    let format = wgpu::TextureFormat::Rgba8UnormSrgb;
    let renderer = egui_wgpu::Renderer::new(&gpu.device, format, egui_wgpu::RendererOptions::default());
    let rs = egui_wgpu::RenderState {
        adapter: gpu.adapter.clone(),
        available_adapters: vec![gpu.adapter.clone()],
        instance: gpu.instance.clone(),
        device: gpu.device.clone(),
        queue: gpu.queue.clone(),
        target_format: format,
        renderer: Arc::new(egui::mutex::RwLock::new(renderer)),
    };
    let ctx = egui::Context::default();
    // Loaded as in a window, the loading screen drawn meanwhile.
    let t0 = std::time::Instant::now();
    let mut launch = crate::loading::Launch::start(&ctx, &rs)?;
    let (mut frames, mut slowest) = (0, 0.0f32);
    while !launch.listen() {
        let f = std::time::Instant::now();
        loading_frame(a, &rs, &ctx, |ui| launch.frame(ui, &rs))?;
        slowest = slowest.max(f.elapsed().as_secs_f32());
        frames += 1;
        std::thread::sleep(std::time::Duration::from_millis(10));
    }
    let mut app = launch.into_app()?;
    eprintln!("chargé en {:.2} s ({frames} images de l'écran de chargement, la plus lente {:.0} ms)", t0.elapsed().as_secs_f32(), slowest * 1000.0);
    if let Some(p) = a.loading {
        loading_frame(a, &rs, &ctx, |ui| crate::loading::draw(ui, p, 6.0))?.save(&path)?;
        return Ok(());
    }
    // `--test-crash avis`: the notice of a bad end; `app`: a crash once everything is drawn.
    if a.test_crash.as_deref() == Some("avis") {
        app.crash_notice = Some("crash.txt".into());
    }
    if let Some(p) = a.code.as_deref().and_then(|c| planetgen_core::Preset::from_code(c).ok()) {
        app.set_from_code(p);
        app.dirty = true;
    }
    // `--mode planete --select ID`: that body of the system opened in the planet editor.
    if let (Some(id), Some("planete" | "planet")) = (a.select, a.mode.as_deref()) {
        app.open_body(id);
    }
    // `--mode systeme`: the whole system in 3D, round its star.
    if a.mode.as_deref() == Some("systeme") {
        app.enter_system();
    }
    if let Some(d) = a.distance {
        app.view.camera.distance = d.max(1.01);
    }
    if a.eclipse {
        app.jump_to_eclipse();
        eprintln!("{}", app.status);
    }
    if std::env::var("PG_SKY").is_ok() {
        if let Some(b) = app.editing.and_then(|id| app.system.sys.body(id)) {
            eprintln!("corps intact à l'application : {}", b.preset.exact_code() == app.body_preset().exact_code());
        }
        for b in app.sky.iter().flat_map(|s| s.bodies.iter()) {
            let d = b.pos.normalize();
            eprintln!("{} {}: cap {:.3}, hauteur {:.3}, à {:.0} rayons, rayon {:.3}", b.id, b.name, d.x.atan2(d.z), d.y.asin(), b.pos.length(), b.radius);
        }
    }
    if let Some(y) = a.yaw {
        app.view.camera.yaw = y;
    }
    if let Some(p) = a.pitch {
        app.view.camera.pitch = p;
    }
    if let Some(l) = a.layer.and_then(|k| planetgen_render::Layer::ALL.get(k)) {
        app.view.layer = *l;
    }
    if let Some(m) = a.altitude {
        let mut g = GroundCam::from_orbit(&app.preset, &app.view);
        g.altitude = m.max(planetgen_render::lowest(&app.preset));
        g.lean(0.0);
        app.view.ground = Some(g);
    }
    if let Some([lat, lon, m, heading]) = a.place {
        let (la, lo) = (lat.to_radians(), lon.to_radians());
        let mut g = GroundCam { dir: [la.cos() * lo.sin(), la.sin(), la.cos() * lo.cos()], altitude: m, heading: heading.to_radians(), tilt: 0.0 };
        g.lean(0.0);
        app.view.ground = Some(g);
    }
    if let Some(v) = a.play {
        app.playing = true;
        app.sim_speed = v;
    }
    let [w, h] = a.size.unwrap_or([1600.0, 1000.0]);
    let ppp = a.scale.unwrap_or(1.0).clamp(0.5, 4.0);
    let min_frames = a.frames.unwrap_or(8).max(if a.recentre { 60 } else if a.drag.is_some() { 18 } else { 0 }).max(if a.keys.is_some() { 60 } else { 0 }).max(a.clicks.len() as u32 * CLICK + 12);
    let mut t = 0.0;
    let mut walk: Option<(f64, u32, String)> = None;
    let mut acts: Option<u32> = None;
    for frame in 0..(4000 + min_frames + a.contemplate.map_or(0, |c| c.0 as u32 * 60)) {
        let mut input = egui::RawInput {
            screen_rect: Some(egui::Rect::from_min_size(egui::Pos2::ZERO, egui::vec2(w, h))),
            time: Some(t),
            ..Default::default()
        };
        input.viewports.entry(egui::ViewportId::ROOT).or_default().native_pixels_per_point = Some(ppp);
        input.events = drag_events(a, frame);
        if a.ctrl_drag {
            input.events.push(egui::Event::ModifiersChanged(egui::Modifiers::COMMAND | egui::Modifiers::CTRL));
        }
        input.events.extend(click_events(a, frame));
        input.events.extend(key_events(a, frame, egui::pos2(w * 0.5, h * 0.5)));
        if acts.is_none() && !a.moves.is_empty() && frame > 20 && !app.busy() {
            acts = Some(0);
        }
        let act = acts.and_then(|n| act_at(a, n));
        if let (Some(n), Some((k, first, _))) = (acts, act) {
            input.events.extend(move_events(k, first, act_at(a, n + 1).is_none_or(|x| x.1), egui::pos2(w * 0.5, h * 0.5)));
        }
        t += if a.contemplate.is_some() { 1.0 / 60.0 } else { 1.0 / 30.0 };
        if a.contemplate.is_some() && walk.is_none() && frame > 20 && !app.busy() {
            app.toggle_contemplation(&ctx);
            walk = Some((t, 0, "t,x,y,z,oeil,altitude,cap,inclinaison,distance\n".into()));
        }
        app.set_down |= a.land && frame == 6;
        if app.descent.is_some() {
            // (The shaders of the ground are compiled in real time, whatever the frames say.)
            std::thread::sleep(std::time::Duration::from_millis(12));
            // (A screen holds the pictures back; here they would pile up, seconds ahead of the GPU.)
            let _ = rs.device.poll(wgpu::PollType::wait_indefinitely());
        }
        let out = ctx.run_ui(input, |ui| app.frame_ui(ui, &rs));
        if std::env::var("PG_SYNC").is_ok() {
            let t0 = std::time::Instant::now();
            let _ = rs.device.poll(wgpu::PollType::wait_indefinitely());
            eprintln!("SYNC frame {frame} {:.1} ms", t0.elapsed().as_secs_f64() * 1000.0);
        }
        let mut done = frame > min_frames && !app.busy() && a.contemplate.is_none() && (a.moves.is_empty() || acts.is_some() && act.is_none());
        let mut shoot = None;
        if let (Some(n), Some((k, _, ended))) = (acts.as_mut(), act) {
            if *n % 6 == 0 || ended.is_some() {
                eprintln!("{n:4} {k} : {}", app.plate_state());
            }
            shoot = ended.map(|i| path.with_file_name(format!("{}-{:02}.png", path.file_stem().unwrap_or_default().to_string_lossy(), i + 1)));
            *n += 1;
        }
        if let (Some((secs, every)), Some((t0, n, way))) = (a.contemplate, walk.as_mut()) {
            let past = t - *t0;
            if let Some(g) = &app.view.ground {
                let eye = app.renderer.ground_elevation() + g.altitude;
                way.push_str(&format!("{past:.3},{:.9},{:.9},{:.9},{eye:.3},{:.3},{:.4},{:.4},0\n", g.dir[0], g.dir[1], g.dir[2], g.altitude, g.heading, g.tilt));
            } else {
                let c = &app.view.camera;
                way.push_str(&format!("{past:.3},0,0,0,0,0,{:.4},{:.4},{:.5}\n", c.yaw, c.pitch, c.distance));
            }
            if past >= *n as f64 * every as f64 {
                *n += 1;
                shoot = Some(path.with_file_name(format!("{}-{:02}.png", path.file_stem().unwrap_or_default().to_string_lossy(), *n)));
                eprintln!("{past:.1} s : {}", app.contemplating());
            }
            if past > secs as f64 {
                std::fs::write(path.with_extension("csv"), &*way)?;
                done = true;
            }
        }
        let mut er = rs.renderer.write();
        for (id, deltas) in &out.textures_delta.set {
            for d in deltas {
                er.update_texture(&rs.device, &rs.queue, *id, d);
            }
        }
        if let Some(to) = &shoot {
            let prims = ctx.tessellate(out.shapes.clone(), out.pixels_per_point);
            let img = paint(&rs, &mut er, &prims, [(w * ppp).round() as u32, (h * ppp).round() as u32], ppp)?;
            img.save(to)?;
        }
        if done {
            planetgen_core::memory_report(&rs.device, "tout dessiné");
            assert!(a.test_crash.as_deref() != Some("app"), "essai de crash, tout dessiné");
            let prims = ctx.tessellate(out.shapes, out.pixels_per_point);
            let size = [(w * ppp).round() as u32, (h * ppp).round() as u32];
            let img = paint(&rs, &mut er, &prims, size, ppp)?;
            if let Some(dir) = path.parent() {
                std::fs::create_dir_all(dir)?;
            }
            img.save(&path)?;
            eprintln!(
                "-> {} ({} images, {:.2} h simulées, saison {:.1}°, lumière {:.2}, année {:?})",
                path.display(),
                frame + 1,
                app.view.sim_hours,
                app.preset.rotation.season,
                app.preset.star.intensity,
                app.year
            );
            if a.keys.is_some() {
                let c = &app.view.camera;
                eprintln!("cap {:.5}, hauteur {:.5}, distance {:.4}, vitesse {:.3}, sol {:?}", c.yaw, c.pitch, c.distance, app.travel_speed, app.view.ground);
            }
            return Ok(());
        }
        for id in &out.textures_delta.free {
            er.free_texture(id);
        }
    }
    anyhow::bail!("les rendus ne se sont pas terminés ({})", app.waiting_for())
}

/// What `--gestes` does at its nth frame: that, whether it begins, and its number if it ends there.
fn act_at(a: &Args, mut n: u32) -> Option<(char, bool, Option<usize>)> {
    for (i, (k, long)) in a.moves.iter().enumerate() {
        if n < *long {
            return Some((*k, n == 0, (n + 1 == *long).then_some(i)));
        }
        n -= long;
    }
    None
}

/// Its events for a frame: the key pressed at the first one and let go at the last, a notch of the wheel at each.
fn move_events(k: char, first: bool, last: bool, at: egui::Pos2) -> Vec<egui::Event> {
    let wheel = |y: f32| vec![egui::Event::PointerMoved(at), egui::Event::MouseWheel { unit: egui::MouseWheelUnit::Point, delta: egui::vec2(0.0, y), phase: egui::TouchPhase::Move, source: egui::MouseWheelSource::Unknown, modifiers: Default::default() }];
    match k {
        '+' => wheel(-12.0),
        '-' => wheel(12.0),
        _ => {
            let Some(key) = egui::Key::from_name(&k.to_ascii_uppercase().to_string()).filter(|_| k.is_alphabetic()) else { return Vec::new() };
            let press = |pressed| egui::Event::Key { key, physical_key: None, pressed, repeat: false, modifiers: Default::default() };
            [first.then(|| press(true)), last.then(|| press(false))].into_iter().flatten().collect()
        }
    }
}

/// A frame of the loading screen.
fn loading_frame(a: &Args, rs: &egui_wgpu::RenderState, ctx: &egui::Context, ui: impl FnMut(&mut egui::Ui)) -> anyhow::Result<image::RgbaImage> {
    let [w, h] = a.size.unwrap_or([1600.0, 1000.0]);
    let input = egui::RawInput { screen_rect: Some(egui::Rect::from_min_size(egui::Pos2::ZERO, egui::vec2(w, h))), ..Default::default() };
    let out = ctx.run_ui(input, ui);
    let mut er = rs.renderer.write();
    for (id, deltas) in &out.textures_delta.set {
        for d in deltas {
            er.update_texture(&rs.device, &rs.queue, *id, d);
        }
    }
    let prims = ctx.tessellate(out.shapes, out.pixels_per_point);
    let img = paint(rs, &mut er, &prims, [w as u32, h as u32], out.pixels_per_point)?;
    for id in &out.textures_delta.free {
        er.free_texture(id);
    }
    Ok(img)
}

/// Pointer events of `--drag` for a frame: move, press, glide over a few frames, maybe let go.
fn drag_events(a: &Args, frame: u32) -> Vec<egui::Event> {
    let Some([x0, y0, x1, y1]) = a.drag else { return Vec::new() };
    let at = |t: f32| egui::pos2(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t);
    let which = if a.right_drag { egui::PointerButton::Secondary } else { egui::PointerButton::Primary };
    let press = |pos, button, pressed| egui::Event::PointerButton { pos, button, pressed, modifiers: Default::default() };
    let button = |pos, pressed| press(pos, which, pressed);
    match frame {
        2 => vec![egui::Event::PointerMoved(at(0.0))],
        3 => vec![button(at(0.0), true)],
        4..=12 => vec![egui::Event::PointerMoved(at((frame - 3) as f32 / 9.0))],
        13 if a.drop || a.recentre => vec![button(at(1.0), false)],
        15 | 16 if a.recentre => vec![press(at(1.0), egui::PointerButton::Middle, frame == 15)],
        _ => Vec::new(),
    }
}

/// Pointer events of `--clics` for a frame: there, pressed, let go.
fn click_events(a: &Args, frame: u32) -> Vec<egui::Event> {
    if a.quick {
        // As fast as a double or a triple click, once the pictures have had time to settle.
        let Some(f) = frame.checked_sub(CLICK) else { return Vec::new() };
        let Some(&[x, y]) = a.clicks.get((f / 5) as usize) else { return Vec::new() };
        let pos = egui::pos2(x, y);
        let button = |pressed| egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed, modifiers: Default::default() };
        return match f % 5 {
            0 => vec![egui::Event::PointerMoved(pos)],
            2 => vec![button(true)],
            3 => vec![button(false)],
            _ => Vec::new(),
        };
    }
    let Some(&[x, y]) = a.clicks.get((frame / CLICK) as usize) else { return Vec::new() };
    let pos = egui::pos2(x, y);
    let button = |pressed| egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed, modifiers: Default::default() };
    match frame % CLICK {
        3 => vec![egui::Event::PointerMoved(pos)],
        6 => vec![button(true)],
        7 => vec![button(false)],
        _ => Vec::new(),
    }
}

/// Events of `--touches` for a frame: the notches of Ctrl + wheel, then the keys held.
fn key_events(a: &Args, frame: u32, at: egui::Pos2) -> Vec<egui::Event> {
    let Some((keys, notches)) = &a.keys else { return Vec::new() };
    let press = |pressed| {
        let key = move |k: char| egui::Key::from_name(&k.to_ascii_uppercase().to_string());
        let event = move |key| egui::Event::Key { key, physical_key: None, pressed, repeat: false, modifiers: Default::default() };
        // A key by its name (F2, Escape), or else a letter each.
        match egui::Key::from_name(keys) {
            Some(k) => vec![event(k)],
            None => keys.chars().filter_map(key).map(event).collect(),
        }
    };
    match frame {
        2 => vec![egui::Event::PointerMoved(at)],
        4 if *notches != 0.0 => vec![egui::Event::MouseWheel {
            unit: egui::MouseWheelUnit::Line,
            delta: egui::vec2(0.0, *notches),
            phase: egui::TouchPhase::Move,
            source: egui::MouseWheelSource::Unknown,
            modifiers: egui::Modifiers::COMMAND | egui::Modifiers::CTRL,
        }],
        20 => press(true),
        50 => press(false),
        _ => Vec::new(),
    }
}

fn paint(
    rs: &egui_wgpu::RenderState,
    er: &mut egui_wgpu::Renderer,
    prims: &[egui::ClippedPrimitive],
    [w, h]: [u32; 2],
    ppp: f32,
) -> anyhow::Result<image::RgbaImage> {
    let device = &rs.device;
    let target = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("capture"),
        size: wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: rs.target_format,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let view = target.create_view(&Default::default());
    let sd = egui_wgpu::ScreenDescriptor { size_in_pixels: [w, h], pixels_per_point: ppp };
    let mut enc = device.create_command_encoder(&Default::default());
    let mut cmds = er.update_buffers(device, &rs.queue, &mut enc, prims, &sd);
    {
        let pass = enc.begin_render_pass(&wgpu::RenderPassDescriptor {
            label: Some("capture"),
            color_attachments: &[Some(wgpu::RenderPassColorAttachment {
                view: &view,
                depth_slice: None,
                resolve_target: None,
                ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::BLACK), store: wgpu::StoreOp::Store },
            })],
            ..Default::default()
        });
        let mut pass = pass.forget_lifetime();
        er.render(&mut pass, prims, &sd);
    }
    cmds.push(enc.finish());
    rs.queue.submit(cmds);
    read(device, &rs.queue, &target)
}

/// The pixels of a texture.
fn read(device: &wgpu::Device, queue: &wgpu::Queue, texture: &wgpu::Texture) -> anyhow::Result<image::RgbaImage> {
    let (w, h) = (texture.width(), texture.height());
    let mut enc = device.create_command_encoder(&Default::default());
    let row = (w * 4).div_ceil(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT) * wgpu::COPY_BYTES_PER_ROW_ALIGNMENT;
    let readback = device.create_buffer(&wgpu::BufferDescriptor {
        label: Some("capture readback"),
        size: (row * h) as u64,
        usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
        mapped_at_creation: false,
    });
    enc.copy_texture_to_buffer(
        texture.as_image_copy(),
        wgpu::TexelCopyBufferInfo { buffer: &readback, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(h) } },
        wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 },
    );
    queue.submit([enc.finish()]);
    let slice = readback.slice(..);
    slice.map_async(wgpu::MapMode::Read, |r| r.expect("map capture"));
    device.poll(wgpu::PollType::wait_indefinitely())?;
    let data = slice.get_mapped_range()?;
    let mut img = image::RgbaImage::new(w, h);
    for y in 0..h {
        let src = &data[(y * row) as usize..(y * row + w * 4) as usize];
        img.as_mut()[(y * w * 4) as usize..((y + 1) * w * 4) as usize].copy_from_slice(src);
    }
    drop(data);
    readback.unmap();
    Ok(img)
}

/// `--icones FILE.png`: the picture of every type, side by side on a transparent ground, and
/// their code prefixes in order in FILE.txt.
pub fn type_sheet(path: &std::path::Path) -> anyhow::Result<()> {
    /// Rendered this many times larger, then reduced: smooth edges.
    const OVER: u32 = 4;
    let gpu = planetgen_core::Gpu::headless()?;
    let generator = Generator::new(&gpu.device);
    let mut renderer = Renderer::new(&gpu.device, wgpu::TextureFormat::Rgba8UnormSrgb);
    let side = TILE * OVER;
    let target = gpu.device.create_texture(&wgpu::TextureDescriptor {
        label: Some("type"),
        size: wgpu::Extent3d { width: side, height: side, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: wgpu::TextureFormat::Rgba8UnormSrgb,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let target_view = target.create_view(&Default::default());
    let mut sheet = image::RgbaImage::new(COLUMNS * TILE, (ARCHETYPES.len() as u32).div_ceil(COLUMNS) * TILE);
    for (k, a) in ARCHETYPES.iter().enumerate() {
        let mut own = a.base().simulated().faulted();
        // The flora of these worlds is known by their code, which a model has not.
        if planetgen_core::BIOTAS.contains(&a.prefix) {
            own.code = format!("{}-00000000", a.prefix);
        }
        let p = &*system_view::drawn(&own, true);
        let planet = generator.generate(&gpu.device, &gpu.queue, p, 512);
        renderer.set_planet(&gpu.device, &planet);
        let view = system_view::portrait(p);
        let mut enc = gpu.device.create_command_encoder(&Default::default());
        renderer.render(&gpu.device, &gpu.queue, &mut enc, &target_view, side, side, p, &view);
        gpu.queue.submit([enc.finish()]);
        let img = read(&gpu.device, &gpu.queue, &target)?;
        let small = image::imageops::resize(&img, TILE, TILE, image::imageops::FilterType::Triangle);
        let k = k as u32;
        image::imageops::replace(&mut sheet, &small, (k % COLUMNS * TILE) as i64, (k / COLUMNS * TILE) as i64);
        eprintln!("{} {}", a.prefix, a.name);
    }
    sheet.save(path)?;
    let order: Vec<&str> = ARCHETYPES.iter().map(|a| a.prefix).collect();
    std::fs::write(path.with_extension("txt"), order.join("\n") + "\n")?;
    Ok(())
}
