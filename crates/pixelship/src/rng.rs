//! Small deterministic generator: the same seed gives the same ship on every machine.

#[derive(Clone)]
pub struct Rng(u64);

impl Rng {
    pub fn new(seed: u64) -> Self {
        let mut r = Rng(seed ^ 0x9E37_79B9_7F4A_7C15);
        r.next();
        r
    }

    pub fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        mix(self.0)
    }

    pub fn f(&mut self) -> f32 {
        (self.next() >> 40) as f32 / (1u64 << 24) as f32
    }

    pub fn range(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.f()
    }

    /// From `a` to `b` included.
    pub fn int(&mut self, a: i32, b: i32) -> i32 {
        if b <= a { a } else { a + (self.next() % (b - a + 1) as u64) as i32 }
    }

    pub fn chance(&mut self, p: f32) -> bool {
        self.f() < p
    }

    pub fn pick<T: Copy>(&mut self, v: &[T]) -> T {
        v[(self.next() % v.len() as u64) as usize]
    }
}

fn mix(mut z: u64) -> u64 {
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// A value in 0..1 of a pixel.
pub fn hash(x: i32, y: i32, k: u32) -> f32 {
    let z = mix((x as u32 as u64) | ((y as u32 as u64) << 32) ^ ((k as u64) << 17).wrapping_mul(0x9E37_79B9));
    (z >> 40) as f32 / (1u64 << 24) as f32
}

/// Smooth noise in 0..1, `s` pixels per cell.
pub fn noise(x: f32, y: f32, s: f32, k: u32) -> f32 {
    let (x, y) = (x / s, y / s);
    let (ix, iy) = (x.floor(), y.floor());
    let ease = |t: f32| t * t * (3.0 - 2.0 * t);
    let (fx, fy) = (ease(x - ix), ease(y - iy));
    let (ix, iy) = (ix as i32, iy as i32);
    let a = hash(ix, iy, k) * (1.0 - fx) + hash(ix + 1, iy, k) * fx;
    let b = hash(ix, iy + 1, k) * (1.0 - fx) + hash(ix + 1, iy + 1, k) * fx;
    a * (1.0 - fy) + b * fy
}
