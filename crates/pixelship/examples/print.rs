//! Fingerprints of one ship per yard, class and layout: compare them before and after a change
//! to be sure that a version of the rules still draws the same ships.
use pixelship::*;

fn main() {
    let rules: u8 = std::env::args().nth(1).map_or(RULES as u8, |a| a.parse().unwrap());
    for yard in Yard::ALL {
        for class in Class::ALL {
            for seed in 0..5 {
                let code = format!("PIX{rules}-{}-{}-{seed:08X}-0{}-{}", yard.prefix(), class.prefix(), seed % 3, seed % 4);
                let Ok(s) = Spec::parse(&code) else { continue };
                let d = s.draw();
                let h = d.rgba.iter().fold(0xcbf2_9ce4_8422_2325u64, |h, b| (h ^ *b as u64).wrapping_mul(0x0100_0000_01b3));
                println!("{code} {}x{} {h:016x}", d.w, d.h);
            }
        }
    }
}
