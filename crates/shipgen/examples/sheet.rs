//! Pictures of the ships, to judge the models:
//!     cargo run --release -p shipgen --example sheet -- OUT.png [SEED] [HEIGHT]
//!     cargo run --release -p shipgen --example sheet -- OUT.png CODE SCALE [X0,Y0,X1,Y1] [AIM]
//! The first draws the six models side by side; the second one ship at SCALE pixels a metre,
//! or a part of it (metres from its middle).
use shipgen::*;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let ground = image::Rgba([10, 13, 20, 255]);
    let t = std::time::Instant::now();
    let on = |i: Image| {
        let i = image::RgbaImage::from_raw(i.width, i.height, i.rgba).unwrap();
        let mut g = image::RgbaImage::from_pixel(i.width(), i.height(), ground);
        image::imageops::overlay(&mut g, &i, 0, 0);
        g
    };
    let sheet = if let Some(spec) = a.get(1).and_then(|c| Spec::parse(c).ok()) {
        let aim = a.get(4).and_then(|s| s.parse().ok()).unwrap_or(0.0);
        let d = build(spec, &Pose { aim, ..Pose::default() });
        let mut v = View::whole(&d, a.get(2).and_then(|s| s.parse().ok()).unwrap_or(50.0), 2);
        if let Some(p) = a.get(3).map(|s| s.split(',').filter_map(|n| n.parse().ok()).collect::<Vec<f32>>()).filter(|p| p.len() == 4) {
            v.area = [p[0], p[1], p[2], p[3]];
        }
        std::fs::write(std::path::Path::new(&a[0]).with_extension("svg"), svg(&d)).unwrap();
        eprintln!("{} pièces", d.parts.len());
        on(render(&d, &v))
    } else {
        let seed = a.get(1).and_then(|s| s.parse().ok()).unwrap_or(0);
        let height = a.get(2).and_then(|s| s.parse().ok()).unwrap_or(1100);
        let all: Vec<_> = Hull::ALL.into_iter().map(|hull| build(Spec { hull, seed }, &Pose::default())).map(|d| on(render(&d, &View::fit(&d, height, 2)))).collect();
        let mut s = image::RgbaImage::from_pixel(all.iter().map(|i| i.width()).sum(), height, ground);
        let mut x = 0;
        for i in &all {
            image::imageops::overlay(&mut s, i, x, 0);
            x += i.width() as i64;
        }
        s
    };
    eprintln!("{:?}", t.elapsed());
    sheet.save(&a[0]).unwrap();
}
