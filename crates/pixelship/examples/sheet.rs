//! cargo run --release -p pixelship --example sheet -- OUT.png SCALE CODE|YARD|YARD-CLASS ...
//! A yard alone shows its whole range, a yard and a class eight proposals.
use pixelship::*;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let k: i32 = a[1].parse().unwrap();
    let mut rows: Vec<Vec<Sprite>> = Vec::new();
    for q in &a[2..] {
        let v: Vec<&str> = q.split('-').collect();
        let specs: Vec<Spec> = if let Ok(s) = Spec::parse(q) {
            vec![s]
        } else {
            let y = Yard::ALL.into_iter().find(|y| y.prefix() == v[0]).unwrap();
            match v.get(1).and_then(|c| Class::ALL.into_iter().find(|d| d.prefix() == *c)) {
                Some(c) => (0..v.get(2).map_or(8, |n| n.parse().unwrap())).map(|i| Spec::new(y, c, i)).collect(),
                None => Class::ALL.into_iter().map(|c| Spec::new(y, c, 0)).collect(),
            }
        };
        rows.push(
            specs
                .iter()
                .map(|s| {
                    let d = s.draw();
                    if d.craft > 0 {
                        println!("{} : {} chasseurs visibles, {} x {}", s.code(), d.craft, d.w, d.h);
                    }
                    d.lit(0.6, 0).0
                })
                .collect(),
        );
    }
    let w = rows.iter().map(|r| r.iter().map(|s| s.w + 8).sum::<i32>()).max().unwrap() + 8;
    let h = rows.iter().map(|r| r.iter().map(|s| s.h).max().unwrap() + 10).sum::<i32>() + 10;
    let mut sheet = Sprite::sheet(w, h, [9, 11, 17, 255]);
    let mut y = 10;
    for r in &rows {
        let rh = r.iter().map(|s| s.h).max().unwrap();
        let mut x = 8;
        for s in r {
            s.over(&mut sheet, x, y + (rh - s.h) / 2);
            x += s.w + 8;
        }
        y += rh + 10;
    }
    let s = sheet.enlarged(k);
    image::save_buffer(&a[0], &s.rgba, s.w as u32, s.h as u32, image::ColorType::Rgba8).unwrap();
    println!("{} x {}", s.w, s.h);
}
