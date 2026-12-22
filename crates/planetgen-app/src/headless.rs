//! `--screenshot FILE.png`: the whole app drawn off screen, without a window, once every
//! picture is rendered. For documentation and for checking the layouts.
//!
//!     planetgen-app --system SYS-STG-0000B99A --mode relatif --size 1600x1000 --screenshot plate.png

use std::sync::Arc;

use eframe::egui;
use eframe::egui_wgpu;
use eframe::wgpu;

use crate::{App, Args, GroundCam, LOWEST};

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
    let mut app = App::create(&ctx, &rs)?;
    // `--test-crash avis`: the notice of a bad end; `app`: a crash once everything is drawn.
    if a.test_crash.as_deref() == Some("avis") {
        app.crash_notice = Some("crash.txt".into());
    }
    // `--mode planete --select ID`: that body of the system opened in the planet editor.
    if let (Some(id), Some("planete" | "planet")) = (a.select, a.mode.as_deref()) {
        app.open_body(id);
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
    if let Some(m) = a.altitude {
        let mut g = GroundCam::from_orbit(&app.preset, &app.view);
        g.altitude = m.max(LOWEST);
        g.lean(0.0);
        app.view.ground = Some(g);
    }
    if let Some(v) = a.play {
        app.playing = true;
        app.sim_speed = v;
    }
    let [w, h] = a.size.unwrap_or([1600.0, 1000.0]);
    let ppp = a.scale.unwrap_or(1.0).clamp(0.5, 4.0);
    let min_frames = a.frames.unwrap_or(8).max(if a.drag.is_some() { 18 } else { 0 }).max(if a.keys.is_some() { 60 } else { 0 });
    let mut t = 0.0;
    for frame in 0..(4000 + min_frames) {
        let mut input = egui::RawInput {
            screen_rect: Some(egui::Rect::from_min_size(egui::Pos2::ZERO, egui::vec2(w, h))),
            time: Some(t),
            ..Default::default()
        };
        input.viewports.entry(egui::ViewportId::ROOT).or_default().native_pixels_per_point = Some(ppp);
        input.events = drag_events(a, frame);
        input.events.extend(key_events(a, frame, egui::pos2(w * 0.5, h * 0.5)));
        t += 1.0 / 30.0;
        let out = ctx.run_ui(input, |ui| app.frame_ui(ui, &rs));
        if std::env::var("PG_SYNC").is_ok() {
            let t0 = std::time::Instant::now();
            let _ = rs.device.poll(wgpu::PollType::wait_indefinitely());
            eprintln!("SYNC frame {frame} {:.1} ms", t0.elapsed().as_secs_f64() * 1000.0);
        }
        let done = frame > min_frames && !app.busy();
        let mut er = rs.renderer.write();
        for (id, deltas) in &out.textures_delta.set {
            for d in deltas {
                er.update_texture(&rs.device, &rs.queue, *id, d);
            }
        }
        if done {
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
    anyhow::bail!("les rendus ne se sont pas terminés")
}

/// Pointer events of `--drag` for a frame: move, press, glide over a few frames, maybe let go.
fn drag_events(a: &Args, frame: u32) -> Vec<egui::Event> {
    let Some([x0, y0, x1, y1]) = a.drag else { return Vec::new() };
    let at = |t: f32| egui::pos2(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t);
    let button = |pos, pressed| egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed, modifiers: Default::default() };
    match frame {
        2 => vec![egui::Event::PointerMoved(at(0.0))],
        3 => vec![button(at(0.0), true)],
        4..=12 => vec![egui::Event::PointerMoved(at((frame - 3) as f32 / 9.0))],
        13 if a.drop => vec![button(at(1.0), false)],
        _ => Vec::new(),
    }
}

/// Events of `--touches` for a frame: the notches of Ctrl + wheel, then the keys held.
fn key_events(a: &Args, frame: u32, at: egui::Pos2) -> Vec<egui::Event> {
    let Some((keys, notches)) = &a.keys else { return Vec::new() };
    let press = |pressed| {
        let key = move |k: char| egui::Key::from_name(&k.to_ascii_uppercase().to_string());
        let event = move |key| egui::Event::Key { key, physical_key: None, pressed, repeat: false, modifiers: Default::default() };
        keys.chars().filter_map(key).map(event).collect()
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
    let row = (w * 4).div_ceil(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT) * wgpu::COPY_BYTES_PER_ROW_ALIGNMENT;
    let readback = device.create_buffer(&wgpu::BufferDescriptor {
        label: Some("capture readback"),
        size: (row * h) as u64,
        usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ,
        mapped_at_creation: false,
    });
    enc.copy_texture_to_buffer(
        target.as_image_copy(),
        wgpu::TexelCopyBufferInfo { buffer: &readback, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(h) } },
        wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 },
    );
    cmds.push(enc.finish());
    rs.queue.submit(cmds);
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
