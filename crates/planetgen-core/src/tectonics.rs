//! Tectonic plates, drawn on the CPU from the seed and sent to the relief shader.
//!
//! Plates are cells of a weighted Voronoi diagram on the sphere (a power diagram: a large
//! weight makes a large plate, so big oceanic plates sit next to small ones). Each plate has:
//! - a crust bias: continental (high, light crust) or oceanic (low, dense crust), with a
//!   gradient across the plate so that most plates carry both a continent and an ocean
//!   (passive margins, as with the Atlantic coasts);
//! - a rotation about an axis through the centre of the planet (Euler pole), which gives the
//!   velocity of every point of the plate.
//!
//! The shader finds the plate of each point and its nearest neighbour, compares their
//! velocities across the boundary, and raises ranges where they converge (collisions,
//! cordilleras over subducting oceans, island arcs), opens trenches, mid-ocean ridges and
//! rift valleys where they part, and cuts fault valleys where they slide past each other.

use crate::preset::Preset;
use crate::random::Rng;

pub const MAX_PLATES: usize = 24;

#[derive(Clone, Copy, Debug)]
pub struct Plate {
    /// Seed point of the cell (unit vector).
    pub center: [f32; 3],
    /// Power-diagram weight: larger plates have larger weights.
    pub weight: f32,
    /// Angular velocity (axis times speed).
    pub spin: [f32; 3],
    /// Crust bias: > 0 continental, < 0 oceanic.
    pub crust: f32,
    /// Crust gradient across the plate (tangent vector at the centre).
    pub tilt: [f32; 3],
    /// Fraction of the planet's surface the plate covers.
    pub area: f32,
}

impl Plate {
    pub fn continental(&self) -> bool {
        self.crust > 0.0
    }
}

fn norm(v: [f32; 3]) -> [f32; 3] {
    let l = (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).sqrt().max(1e-9);
    [v[0] / l, v[1] / l, v[2] / l]
}

fn dot(a: [f32; 3], b: [f32; 3]) -> f32 {
    a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
}

fn cross(a: [f32; 3], b: [f32; 3]) -> [f32; 3] {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

fn random_dir(r: &mut Rng) -> [f32; 3] {
    let z = r.range(-1.0, 1.0);
    let phi = r.range(0.0, std::f32::consts::TAU);
    let s = (1.0 - z * z).max(0.0).sqrt();
    [s * phi.cos(), z, s * phi.sin()]
}

/// Share of the surface that ends up as land, from the sea level: about Earth's for a level
/// near 0, a few islands for ocean worlds, mostly land for dry ones.
pub fn land_target(p: &Preset) -> f32 {
    let level = p.liquid.level;
    if level < -0.4 {
        // No sea: continents and basins are highlands and lowlands.
        0.45
    } else {
        (0.3 - level * 1.2).clamp(0.03, 0.75)
    }
}

/// The plates of a planet. Empty when it has no tectonics.
pub fn plates(p: &Preset) -> Vec<Plate> {
    if p.terrain.tectonics <= 0.0 || p.gas.enabled || p.stellar.enabled {
        return Vec::new();
    }
    let n = (p.terrain.plates.round() as usize).clamp(4, MAX_PLATES);
    let mut r = Rng::new(p.seed, 0x7ec7);
    let mut out: Vec<Plate> = (0..n)
        .map(|_| {
            let center = random_dir(&mut r);
            // Skewed sizes: a few large plates, many medium and small ones.
            let u = r.unit();
            let weight = 0.32 * u * u - 0.03;
            let axis = random_dir(&mut r);
            let speed = r.range(0.35, 1.3);
            // Tilt: a tangent vector at the centre.
            let t = random_dir(&mut r);
            let t = norm({
                let d = dot(t, center);
                [t[0] - center[0] * d, t[1] - center[1] * d, t[2] - center[2] * d]
            });
            let g = r.range(0.0, 0.55);
            Plate {
                center,
                weight,
                spin: [axis[0] * speed, axis[1] * speed, axis[2] * speed],
                crust: 0.0,
                tilt: [t[0] * g, t[1] * g, t[2] * g],
                area: 0.0,
            }
        })
        .collect();

    // Areas, measured on an even spread of points (Fibonacci sphere).
    const SAMPLES: usize = 4096;
    let golden = std::f32::consts::PI * (3.0 - 5f32.sqrt());
    for k in 0..SAMPLES {
        let y = 1.0 - 2.0 * (k as f32 + 0.5) / SAMPLES as f32;
        let s = (1.0 - y * y).sqrt();
        let a = golden * k as f32;
        let d = [s * a.cos(), y, s * a.sin()];
        let i = owner(&out, d);
        out[i].area += 1.0 / SAMPLES as f32;
    }

    // Continental plates, in random order, until they cover a little more than the land wanted
    // (oceanic patches inside them, the margins and the crust noise take some of it back).
    let target = land_target(p) * 1.15;
    let mut order: Vec<usize> = (0..n).collect();
    for i in (1..n).rev() {
        let j = (r.next_u32() as usize) % (i + 1);
        order.swap(i, j);
    }
    let mut covered = 0.0;
    for &i in &order {
        if covered < target {
            out[i].crust = r.range(0.16, 0.3);
            covered += out[i].area;
        } else {
            out[i].crust = -r.range(0.18, 0.3);
        }
    }
    out
}

/// Index of the plate a direction belongs to.
pub fn owner(plates: &[Plate], d: [f32; 3]) -> usize {
    let mut best = f32::MIN;
    let mut bi = 0;
    for (i, pl) in plates.iter().enumerate() {
        let s = dot(d, pl.center) + pl.weight;
        if s > best {
            best = s;
            bi = i;
        }
    }
    bi
}

/// Velocity of a plate at a point of its surface.
pub fn velocity(pl: &Plate, d: [f32; 3]) -> [f32; 3] {
    cross(pl.spin, d)
}

/// Shader packing: three vec4 per plate.
pub fn pack(plates: &[Plate]) -> [[f32; 4]; MAX_PLATES * 3] {
    let mut out = [[0.0; 4]; MAX_PLATES * 3];
    for (i, pl) in plates.iter().enumerate().take(MAX_PLATES) {
        out[i * 3] = [pl.center[0], pl.center[1], pl.center[2], pl.weight];
        out[i * 3 + 1] = [pl.spin[0], pl.spin[1], pl.spin[2], pl.crust];
        out[i * 3 + 2] = [pl.tilt[0], pl.tilt[1], pl.tilt[2], 0.0];
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn plates_cover_the_planet_and_some_are_continental() {
        let mut p = Preset::default();
        p.terrain.tectonics = 1.0;
        p.terrain.plates = 14.0;
        p.liquid.level = 0.0;
        for seed in 0..50 {
            p.seed = seed;
            let pl = plates(&p);
            assert_eq!(pl.len(), 14);
            let total: f32 = pl.iter().map(|x| x.area).sum();
            assert!((total - 1.0).abs() < 1e-3);
            let land: f32 = pl.iter().filter(|x| x.continental()).map(|x| x.area).sum();
            assert!(land > 0.2 && land < 0.8, "seed {seed}: {land}");
        }
    }

    #[test]
    fn no_tectonics_no_plates() {
        assert!(plates(&Preset::default()).is_empty());
    }
}
