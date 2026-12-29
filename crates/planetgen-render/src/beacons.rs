//! The red lamps on the towers of the city worlds, so that nothing flies into them: one that flashes on
//! each summit, steady ones lower down. They are placed on the meshes by themselves (`lamps`): a new
//! building has its own without a word. The plates that hover beside the towers flash at their corners
//! and under their keel. Drawn on the instances of the towers, which the GPU has counted
//! (ground_city_sow.wgsl): the counts are copied into draws of their own.

use glam::Vec3;

use crate::flora_city::{CITY_FORMS, CityForm, CityMesh, is_block, is_plate, is_small, natural};

pub const SHADER: &str = include_str!("shaders/ground_city_beacons.wgsl");

/// What is lower than this has none, metres: the crust of a city is a hundred high.
const LOWEST: f32 = 230.0;
/// Most lamps on a building.
const MOST: usize = 5;

/// A corner of the disc of a lamp: where on the building (1 wide, 1 high), which corner, whether it flashes.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Corner {
    pos: [f32; 3],
    corner: [f32; 3],
}

pub const LAYOUT: wgpu::VertexBufferLayout = wgpu::VertexBufferLayout { array_stride: 24, step_mode: wgpu::VertexStepMode::Vertex, attributes: &wgpu::vertex_attr_array![0 => Float32x3, 1 => Float32x3] };

/// Where the lamps of a building go: its highest point, then the highest ones well away from those
/// already lit. Those about as high as the first flash with it; they come first.
fn lamps(kind: CityForm, m: &CityMesh) -> Vec<(Vec3, bool)> {
    if is_plate(kind as usize) {
        return round(m);
    }
    let [wide, tall] = natural(kind);
    if is_block(kind as usize) || is_small(kind as usize) || tall < LOWEST {
        return Vec::new();
    }
    let mut points: Vec<Vec3> = m.v.iter().map(|v| Vec3::from(v.pos)).filter(|p| p.y > 0.40).collect();
    points.sort_by(|a, b| b.y.total_cmp(&a.y));
    let apart = (0.36 * wide).max(24.0) / wide;
    let Some(top) = points.first().map(|p| p.y) else { return Vec::new() };
    let mut out: Vec<(Vec3, bool)> = Vec::new();
    for p in points {
        if out.len() == MOST {
            break;
        }
        if out.iter().all(|(q, _)| (p.x - q.x).hypot(p.z - q.z) > apart) {
            out.push((p, p.y > top * 0.93));
        }
    }
    out
}

/// Those of a plate, all of which flash together: at its four corners, on the edge, and at its lowest point, for who
/// comes from below.
fn round(m: &CityMesh) -> Vec<(Vec3, bool)> {
    let points = || m.v.iter().map(|v| Vec3::from(v.pos));
    let corner = |x: f32, z: f32| points().max_by(|a, b| (a.x * x + a.z * z + a.y * 0.02).total_cmp(&(b.x * x + b.z * z + b.y * 0.02)));
    let low = points().map(|p| p.y).fold(f32::MAX, f32::min);
    let keel = points().filter(|p| p.y < low + 0.02).min_by(|a, b| a.x.hypot(a.z).total_cmp(&b.x.hypot(b.z)));
    // (A little under it: a lamp stands half a metre over its place.)
    let keel = keel.map(|p| p - Vec3::Y * 0.06);
    [corner(1.0, 0.8), corner(-0.8, 1.0), corner(-1.0, -0.8), corner(0.8, -1.0), keel].into_iter().flatten().map(|p| (p, true)).collect()
}

/// Those of a style, and their draws.
pub struct Beacons {
    corners: wgpu::Buffer,
    /// By kind: the first corner, how many, how many of those that flash.
    parts: Vec<[u32; 3]>,
    draws: wgpu::Buffer,
}

/// The lamps of the buildings, one after the other.
#[derive(Default)]
pub struct Lamps {
    corners: Vec<Corner>,
    parts: Vec<[u32; 3]>,
}

impl Lamps {
    /// Those of a kind, by its nearest mesh.
    pub fn add(&mut self, kind: usize, m: &CityMesh) {
        let lamps = lamps(CITY_FORMS[kind], m);
        let flashing = lamps.iter().filter(|l| l.1).count() as u32;
        self.parts.resize(CITY_FORMS.len(), [0; 3]);
        self.parts[kind] = [self.corners.len() as u32, lamps.len() as u32 * 6, flashing * 6];
        for (p, flashes) in lamps {
            self.corners.extend([[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]].map(|[x, y]| Corner { pos: p.into(), corner: [x, y, flashes as u32 as f32] }));
        }
    }

    /// `lods`: lists to a kind.
    pub fn done(self, device: &wgpu::Device, lods: usize) -> Beacons {
        use wgpu::util::DeviceExt;
        Beacons {
            corners: device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("tower lamps"), contents: bytemuck::cast_slice(&self.corners), usage: wgpu::BufferUsages::VERTEX }),
            draws: device.create_buffer(&wgpu::BufferDescriptor { label: Some("tower lamp draws"), size: (self.parts.len() * lods * 16) as u64, usage: wgpu::BufferUsages::INDIRECT | wgpu::BufferUsages::COPY_DST, mapped_at_creation: false }),
            parts: self.parts,
        }
    }
}

impl Beacons {
    /// The lists that have some: the first corner, how many.
    fn lists(&self) -> impl Iterator<Item = (usize, [u32; 2])> {
        let lods = self.draws.size() as usize / 16 / self.parts.len();
// (From afar, only those that flash.)
        self.parts.iter().enumerate().filter(|(_, p)| p[1] > 0).flat_map(move |(kind, &[first, all, flashing])| (0..lods).map(move |lod| (kind * lods + lod, [first, if lod < 2 { all } else { flashing }])))
    }

    /// Takes the counts of the lists from the draws of the buildings (five words each), once they are sown.
    pub fn count(&self, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, args: &wgpu::Buffer) {
        let mut draws = vec![0u32; self.draws.size() as usize / 4];
        for (list, [first, count]) in self.lists() {
            draws[list * 4] = count;
            draws[list * 4 + 2] = first;
        }
        queue.write_buffer(&self.draws, 0, bytemuck::cast_slice(&draws));
        for (list, _) in self.lists() {
            encoder.copy_buffer_to_buffer(args, list as u64 * 20 + 4, &self.draws, list as u64 * 16 + 4, 4);
        }
    }

    /// `firsts`: the first instance of each list among `plants`.
    pub fn draw(&self, pass: &mut wgpu::RenderPass, plants: &wgpu::Buffer, firsts: &[u32]) {
        pass.set_vertex_buffer(0, self.corners.slice(..));
        for (list, _) in self.lists() {
            pass.set_vertex_buffer(1, plants.slice(firsts[list] as u64 * 48..));
            pass.draw_indirect(&self.draws, list as u64 * 16);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{Style, meshes};

    /// Every tower of every style has a flash at its very top, the great ones too, and no block has any.
    #[test]
    fn all_towers_are_lit() {
        for style in Style::ALL {
            for kind in CITY_FORMS {
                let m = &meshes(kind, style)[0];
                let l = lamps(kind, m);
                let what = format!("{style:?} {kind:?}");
                if is_plate(kind as usize) {
                    assert!(l.len() == MOST && l.iter().all(|l| l.1), "{what}: {l:?}");
                    assert!(l[..4].iter().all(|(p, _)| p.x.abs().max(p.z.abs()) > 0.2 && p.y > 0.2), "{what}: {l:?}");
                    continue;
                }
                if is_block(kind as usize) || is_small(kind as usize) || natural(kind)[1] < LOWEST {
                    assert!(l.is_empty(), "{what}");
                    continue;
                }
                let top = m.v.iter().map(|v| v.pos[1]).fold(0.0, f32::max);
                assert!(!l.is_empty() && l.len() <= MOST && l[0].1 && l[0].0.y == top, "{what}: {l:?}");
                // (Drawn alone far off: those that flash come first.)
                assert!(l.windows(2).all(|w| w[0].1 || !w[1].1), "{what}");
            }
        }
    }
}
