//! Contact sheets, to judge the drawing rules:
//!     cargo run --release -p shipgen --example sheet -- OUT.png [SEED] [AIM]
//!     cargo run --release -p shipgen --example sheet -- OUT.png CODE [AIM] [HEIGHT]
use shipgen::*;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let code = a.get(1).and_then(|c| Spec::parse(c).ok());
    let aim = a.get(2).and_then(|s| s.parse().ok()).unwrap_or(0.0);
    let pose = Pose { aim, ..Pose::default() };
    let one = |spec: Spec, height: u32| {
        let i = render(&build(spec, &pose), &Quality { height, over: 2 });
        image::RgbaImage::from_raw(i.width, i.height, i.rgba).unwrap()
    };
    let ground = image::Rgba([14, 19, 32, 255]);
    let t = std::time::Instant::now();
    let mut sheet;
    if let Some(spec) = code {
        let img = one(spec, a.get(3).and_then(|s| s.parse().ok()).unwrap_or(1600));
        sheet = image::RgbaImage::from_pixel(img.width(), img.height(), ground);
        image::imageops::overlay(&mut sheet, &img, 0, 0);
        std::fs::write(std::path::Path::new(&a[0]).with_extension("svg"), svg(&build(spec, &pose))).unwrap();
    } else {
        let seed = a.get(1).and_then(|s| s.parse().ok()).unwrap_or(1);
        const H: u32 = 620;
        sheet = image::RgbaImage::from_pixel(4200, H * 6, ground);
        for (j, army) in Army::ALL.into_iter().enumerate() {
            let mut x = 8;
            for class in Class::ALL {
                let img = one(Spec { army, class, seed }, H - 16);
                image::imageops::overlay(&mut sheet, &img, x, j as i64 * H as i64 + 8);
                x += img.width() as i64 + 12;
            }
        }
    }
    eprintln!("{:?}", t.elapsed());
    sheet.save(&a[0]).unwrap();
}
