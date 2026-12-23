//! cargo run --release -p pixelship --example giant -- OUT CODE HALVINGS [X,Y ...]
//! A giant reduced to OUT.png, and windows of 1400 pixels at full size, by shares of its sheet.
use pixelship::*;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let t = std::time::Instant::now();
    let s = Spec::parse(&a[1]).unwrap().draw();
    println!("{} x {} en {:.1} s, {} chasseurs", s.w, s.h, t.elapsed().as_secs_f32(), s.craft);
    for (n, p) in a[3..].iter().enumerate() {
        let (x, y) = p.split_once(',').unwrap();
        let (x, y): (f32, f32) = (x.parse().unwrap(), y.parse().unwrap());
        let mut o = Sprite::sheet(1400, 1400, [9, 11, 17, 255]);
        let (x0, y0) = ((x * s.w as f32) as usize, (y * s.h as f32) as usize);
        for j in 0..1400.min(s.h as usize - y0) {
            for i in 0..1400.min(s.w as usize - x0) {
                let q = ((y0 + j) * s.w as usize + x0 + i) * 4;
                if s.rgba[q + 3] > 0 {
                    o.rgba[(j * 1400 + i) * 4..][..4].copy_from_slice(&s.rgba[q..q + 4]);
                }
            }
        }
        image::save_buffer(format!("{}-{n}.png", a[0]), &o.rgba, 1400, 1400, image::ColorType::Rgba8).unwrap();
    }
    let mut s = s;
    for _ in 0..a[2].parse().unwrap() {
        s = s.halved();
    }
    let mut o = Sprite::sheet(s.w, s.h, [9, 11, 17, 255]);
    s.over(&mut o, 0, 0);
    image::save_buffer(format!("{}.png", a[0]), &o.rgba, o.w as u32, o.h as u32, image::ColorType::Rgba8).unwrap();
}
