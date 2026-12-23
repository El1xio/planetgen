//! `--screenshot FICHIER.png`: the whole window drawn off screen, to check the layouts without
//! opening anything on the desktop.

use anyhow::Context;
use eframe::{egui, egui_wgpu, wgpu};

use crate::{App, Args};

pub fn run(a: &Args) -> anyhow::Result<()> {
    let path = a.screenshot.clone().context("fichier de capture")?;
    let instance = wgpu::Instance::new(wgpu::InstanceDescriptor::new_without_display_handle_from_env());
    let adapter = pollster::block_on(instance.request_adapter(&wgpu::RequestAdapterOptions::default())).context("pas de carte graphique")?;
    let (device, queue) = pollster::block_on(adapter.request_device(&wgpu::DeviceDescriptor::default()))?;
    let format = wgpu::TextureFormat::Rgba8UnormSrgb;
    let mut renderer = egui_wgpu::Renderer::new(&device, format, egui_wgpu::RendererOptions::default());
    let ctx = egui::Context::default();
    let mut app = App::new(&ctx, a);
    let [w, h] = a.size.unwrap_or([1600.0, 950.0]);
    let ppp = a.scale.unwrap_or(1.0).clamp(0.5, 4.0);
    for frame in 0..60_000 {
        let mut input = egui::RawInput {
            screen_rect: Some(egui::Rect::from_min_size(egui::Pos2::ZERO, egui::vec2(w, h))),
            time: Some(frame as f64 / 30.0),
            ..Default::default()
        };
        if let Some(&pos) = a.clicks.get(frame / 12) {
            let button = |pressed| egui::Event::PointerButton { pos, button: egui::PointerButton::Primary, pressed, modifiers: Default::default() };
            match frame % 12 {
                3 => input.events.push(egui::Event::PointerMoved(pos)),
                6 => input.events.push(button(true)),
                7 => input.events.push(button(false)),
                _ => {}
            }
        }
        input.viewports.entry(egui::ViewportId::ROOT).or_default().native_pixels_per_point = Some(ppp);
        let out = ctx.run_ui(input, |ui| app.show(ui));
        for (id, deltas) in &out.textures_delta.set {
            for d in deltas {
                renderer.update_texture(&device, &queue, *id, d);
            }
        }
        if frame > 8 + a.clicks.len() * 12 && !app.busy() {
            let prims = ctx.tessellate(out.shapes, out.pixels_per_point);
            let size = [(w * ppp).round() as u32, (h * ppp).round() as u32];
            shoot(&device, &queue, &mut renderer, &prims, size, ppp, format)?.save(&path)?;
            return Ok(());
        }
        for id in &out.textures_delta.free {
            renderer.free_texture(id);
        }
        std::thread::sleep(std::time::Duration::from_millis(10));
    }
    anyhow::bail!("les dessins ne se sont pas terminés")
}

fn shoot(device: &wgpu::Device, queue: &wgpu::Queue, r: &mut egui_wgpu::Renderer, prims: &[egui::ClippedPrimitive], [w, h]: [u32; 2], ppp: f32, format: wgpu::TextureFormat) -> anyhow::Result<image::RgbaImage> {
    let size = wgpu::Extent3d { width: w, height: h, depth_or_array_layers: 1 };
    let target = device.create_texture(&wgpu::TextureDescriptor {
        label: None,
        size,
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format,
        usage: wgpu::TextureUsages::RENDER_ATTACHMENT | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let view = target.create_view(&Default::default());
    let screen = egui_wgpu::ScreenDescriptor { size_in_pixels: [w, h], pixels_per_point: ppp };
    let mut enc = device.create_command_encoder(&Default::default());
    let mut cmds = r.update_buffers(device, queue, &mut enc, prims, &screen);
    {
        let pass = enc.begin_render_pass(&wgpu::RenderPassDescriptor {
            color_attachments: &[Some(wgpu::RenderPassColorAttachment {
                view: &view,
                depth_slice: None,
                resolve_target: None,
                ops: wgpu::Operations { load: wgpu::LoadOp::Clear(wgpu::Color::BLACK), store: wgpu::StoreOp::Store },
            })],
            ..Default::default()
        });
        r.render(&mut pass.forget_lifetime(), prims, &screen);
    }
    let row = (w * 4).next_multiple_of(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT);
    let buffer = device.create_buffer(&wgpu::BufferDescriptor { label: None, size: (row * h) as u64, usage: wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::MAP_READ, mapped_at_creation: false });
    enc.copy_texture_to_buffer(
        target.as_image_copy(),
        wgpu::TexelCopyBufferInfo { buffer: &buffer, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(h) } },
        size,
    );
    cmds.push(enc.finish());
    queue.submit(cmds);
    let slice = buffer.slice(..);
    slice.map_async(wgpu::MapMode::Read, |r| r.expect("lecture de la capture"));
    device.poll(wgpu::PollType::wait_indefinitely())?;
    let data = slice.get_mapped_range()?;
    let mut img = image::RgbaImage::new(w, h);
    for y in 0..h {
        img.as_mut()[(y * w * 4) as usize..((y + 1) * w * 4) as usize].copy_from_slice(&data[(y * row) as usize..(y * row + w * 4) as usize]);
    }
    Ok(img)
}
