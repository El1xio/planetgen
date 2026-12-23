use shipgen::*;
fn main() {
    for hull in Hull::ALL {
        let t = std::time::Instant::now();
        let d = build(Spec { hull, seed: 0 }, &Pose::default());
        let a = t.elapsed();
        let t = std::time::Instant::now();
        let v = View::fit(&d, 1900, 2);
        let _ = render(&d, &v);
        let b = t.elapsed();
        let t = std::time::Instant::now();
        let _ = render(&d, &View { area: [-4.0, -3.0, 4.0, 3.0], scale: 180.0, over: 2 });
        println!("{} build {a:?} ensemble {b:?} zoom {:?} pièces {}", hull.name(), t.elapsed(), d.parts.len());
    }
}
