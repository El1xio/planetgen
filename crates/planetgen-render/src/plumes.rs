//! What the works of the city worlds breathe out: the steam of the cooling towers, the smoke of the great
//! stacks, the flares of the refineries, wisps off the roofs of the workshops. Hung on the buildings as
//! the lamps are (beacons.rs): each mouth lets out puffs that the wind carries off, all of them told from the
//! clock alone (ground_city_plumes.wgsl). They let light through: drawn into the picture once the air of
//! the city lies on it (finish_city.rs), each with the air before it.

use crate::flora_city::{CITY_FORMS, CityForm, CityMesh, Make, Style, natural};
use crate::town::{FLYER, own_size};

pub const SHADER: &str = include_str!("shaders/ground_city_plumes.wgsl");

/// How far a plume may go from what it comes out of, metres: a building out of view may have its own in it.
/// (`trail` in ground_city_sow.wgsl.)
pub const TRAIL: f32 = 1100.0;

/// What comes out, and of how many puffs it is made. (`Way` in the shader, in the same order.)
#[derive(Clone, Copy, PartialEq, Debug)]
#[repr(u8)]
enum Breath {
    /// The steam of a cooling tower.
    Steam = 0,
    /// The smoke of a stack, or its steam: each its own.
    Smoke = 1,
    /// A wisp off a roof.
    Wisp = 2,
    Flame = 3,
    /// What rises over the flame.
    Soot = 4,
    /// Not smoke but light, of the signs that hover over the avenues (`shine` in the shader): the white cone of a projector
    /// and its pool on the street, by night; the small jet of a suspensor; the warm glow of a globe.
    Pool = 5,
    Jet = 6,
    Globe = 7,
}
impl Breath {
    fn puffs(self) -> u32 {
        [30, 36, 28, 18, 24, 1, 1, 1][self as usize]
    }
}

/// Where something comes out: metres from the middle of the building and over its foot, the radius there.
#[derive(Clone, Copy, Debug)]
struct Mouth {
    at: [f32; 3],
    wide: f32,
    what: Breath,
}

/// A mouth where the recipe has it, once the building is brought down from the size it is drawn at (wide, high, its foot:
/// `dessin` in tools/ville/sortes.py, `reduire` in atelier.py).
fn brought_down(mut o: Mouth, kind: CityForm, [large, high, foot]: [f32; 3]) -> Mouth {
    let [wide, tall] = natural(kind);
    let w = wide / large;
    o.at = [o.at[0] * w, foot + (o.at[1] - foot) * (tall - foot) / (high - foot), o.at[2] * w];
    o.wide *= w;
    o
}

fn is_flyer(kind: usize, style: Style) -> bool {
    style == Style::Steel(Make::Floored) && kind == FLYER as usize
}

/// The mouths of a building, from its recipe (tools/ville/recettes_<style>_quartiers.py: x, y, z, radius there).
fn mouths(kind: CityForm, style: Style, m: &CityMesh) -> Vec<Mouth> {
    use Breath::*;
    if is_flyer(kind as usize, style) {
        // (Where sculta/plancher/rue_volant.sculta has them.)
        let at = |x: f32, y: f32, wide: f32, what: Breath| Mouth { at: [x, y, 0.0], wide, what };
        let pair = |y: f32, x: f32, wide: f32, what: Breath| [at(-x, y, wide, what), at(x, y, wide, what)];
        return pair(0.0, 2.06, 0.10, Pool).into_iter().chain(pair(1.55, 2.46, 0.33, Globe)).chain((0..12).map(|k| at(-1.43 + 0.26 * k as f32, 0.28, 0.06, Jet))).collect();
    }
    // (The other towns of steel build workshops of their own, without a vent.)
    if style.borrows() && style.makes(kind as usize) {
        return Vec::new();
    }
    let some = |what: Breath, list: &[[f32; 4]]| -> Vec<Mouth> { list.iter().map(|&[x, y, z, wide]| Mouth { at: [x, z, -y], wide, what }).collect() };
    match kind as usize {
        // The power plants: their cooling towers, then their stacks.
        57 => {
            let (towers, stacks): (&[[f32; 4]], &[[f32; 4]]) = match style {
                Style::Cleft => (&[[-55.0, -48.0, 226.0, 34.4], [64.0, -62.0, 164.0, 26.3], [-74.0, 70.0, 126.0, 21.0]], &[]),
                Style::Yards => (&[[-62.0, -58.0, 174.0, 31.5], [-70.0, 48.0, 144.0, 24.8]], &[[18.0, 27.0, 229.6, 6.3], [34.0, 25.0, 206.0, 5.2]]),
                Style::Racks => (&[[-52.0, 42.0, 226.0, 36.7], [60.0, 56.0, 176.0, 31.0]], &[[-92.0, -43.0, 158.0, 3.6], [-72.0, -43.0, 140.0, 3.6]]),
                Style::Carried => (&[[58.0, 54.0, 214.0, 28.4], [-58.0, 62.0, 170.0, 24.2]], &[[94.0, -18.0, 206.0, 3.9]]),
                Style::Shells => (&[[-56.0, -50.0, 226.0, 30.0], [58.0, -62.0, 172.0, 22.7], [-72.0, 60.0, 138.0, 19.0]], &[]),
                Style::Panes => (&[[-60.0, -58.0, 227.0, 38.0], [-66.0, 47.0, 190.0, 31.9], [14.0, 72.0, 162.0, 25.8]], &[[4.0, 2.0, 206.0, 3.4]]),
                Style::Steel(_) => (&[[-64.0, -58.0, 192.0, 32.0], [-68.0, 54.0, 152.0, 25.8]], &[[100.0, -100.0, 223.0, 5.4]]),
            };
            [some(Steam, towers), some(Smoke, stacks)].concat().into_iter().map(|o| brought_down(o, kind, [240.0, 230.0, 46.0])).collect()
        }
        // The great stacks: the highest of the bundle (of the racks three: a floor lies over the fourth).
        58 => some(Smoke, match style {
            Style::Cleft => &[[-13.0, -6.0, 417.0, 8.6], [11.0, 11.0, 356.0, 7.8], [-13.0, 21.0, 301.0, 7.0], [15.0, -16.0, 258.0, 6.8]],
            Style::Yards => &[[2.0, 3.0, 419.5, 10.2], [-20.0, 9.0, 356.0, 8.4], [17.0, -16.0, 312.0, 8.8], [-10.0, -20.0, 268.0, 7.9]],
            Style::Racks => &[[-3.0, 3.0, 416.0, 6.4], [15.0, -8.0, 366.0, 5.6], [-18.0, -10.0, 318.0, 5.2]],
            Style::Carried => &[[-9.0, 6.0, 408.0, 6.8], [13.0, 13.0, 338.0, 5.9], [8.0, -11.0, 286.0, 6.0], [-14.0, -13.0, 232.0, 5.2]],
            Style::Shells => &[[0.0, 2.0, 416.5, 6.7], [-17.0, -8.0, 354.5, 5.9], [16.0, -11.0, 304.5, 5.6], [-11.0, 20.0, 266.5, 5.5]],
            Style::Panes => &[[0.0, 0.0, 417.0, 6.6], [-23.0, -11.0, 352.0, 5.8], [20.5, -16.0, 296.0, 5.4], [20.0, 18.0, 238.0, 5.2]],
            Style::Steel(_) => &[[0.0, 1.0, 411.0, 5.6], [15.5, 9.0, 366.0, 5.0], [-15.5, 10.0, 322.0, 5.0], [9.0, -16.0, 278.0, 4.8]],
        }).into_iter().map(|o| brought_down(o, kind, [110.0, 420.0, 46.0])).collect(),
        // The refineries: their flare.
        52 => {
            let [x, y, z] = match style {
                Style::Cleft => [47.0, 47.0, 77.0],
                Style::Yards => [49.4, 1.4, 74.0],
                Style::Racks => [8.0, 41.0, 74.0],
                Style::Carried => [47.4, -11.0, 76.4],
                Style::Shells => [44.0, 44.0, 74.0],
                Style::Panes => [44.0, -44.0, 76.0],
                Style::Steel(_) => [48.0, 6.5, 74.0],
            };
            [some(Soot, &[[x, y, z + 5.0, 1.6]]), some(Flame, &[[x, y, z, 1.3]])].concat()
        }
        // The workshops, and their cousins.
        2 | 30..=32 | 70..=72 => vent(m, natural(kind)).into_iter().collect(),
        _ => Vec::new(),
    }
}

/// Where a wisp leaves a workshop: off the highest piece of its roofs that is neither a rod nor a hall.
fn vent(m: &CityMesh, [wide, tall]: [f32; 2]) -> Option<Mouth> {
    let at = |k: u32| { let p = m.v[k as usize].pos; glam::vec3(p[0] * wide, p[1] * tall, p[2] * wide) };
    let faces = m.i.chunks_exact(3).filter(|t| m.v[t[0] as usize].normal[1] > 0.95).map(|t| {
        let [a, b, c] = [at(t[0]), at(t[1]), at(t[2])];
        ((a + b + c) / 3.0, (b - a).cross(c - a).length() * 0.5)
    });
    faces.filter(|f| (1.5..60.0).contains(&f.1)).max_by(|a, b| a.0.y.total_cmp(&b.0.y)).map(|(p, _)| Mouth { at: p.into(), wide: 2.0, what: Breath::Wisp })
}

/// A corner of a puff: the mouth, on the building (1 wide, 1 high); its radius over the width, what comes out, which
/// puff and of how many; which corner.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct Corner {
    pos: [f32; 3],
    what: [f32; 4],
    corner: [f32; 2],
}
pub const LAYOUT: wgpu::VertexBufferLayout = wgpu::VertexBufferLayout { array_stride: 36, step_mode: wgpu::VertexStepMode::Vertex, attributes: &wgpu::vertex_attr_array![0 => Float32x3, 1 => Float32x4, 2 => Float32x2] };

/// What the shader has to know of the picture.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Sight {
    /// The near plane, metres; how much of the view from orbit lies over the city; height of the eye over the deck, metres;
    /// how much of the land is built.
    pub a: [f32; 4],
}

/// All those of a style, one after the other.
#[derive(Default)]
pub struct Mouths {
    corners: Vec<Corner>,
    /// Kind, first corner, how many.
    parts: Vec<[u32; 3]>,
}

impl Mouths {
    /// Those of a kind, by its nearest mesh.
    pub fn add(&mut self, kind: usize, style: Style, m: &CityMesh) {
        let first = self.corners.len() as u32;
        let [wide, tall] = if is_flyer(kind, style) { own_size(FLYER) } else { natural(CITY_FORMS[kind]) };
        for o in mouths(CITY_FORMS[kind], style, m) {
            let pos = [o.at[0] / wide, o.at[1] / tall, o.at[2] / wide];
            let n = o.what.puffs();
            for k in 0..n {
                let what = [o.wide / wide, o.what as u8 as f32, k as f32, n as f32];
                self.corners.extend([[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]].map(|corner| Corner { pos, what, corner }));
            }
        }
        let count = self.corners.len() as u32 - first;
        if count > 0 {
            self.parts.push([kind as u32, first, count]);
        }
    }

    /// `lods`: lists to a kind.
    pub fn done(self, device: &wgpu::Device, lods: usize) -> Plumes {
        use wgpu::util::DeviceExt;
        // (The wisps and the flares are lost far off: only what is great goes up to the horizon.)
        let lists: Vec<(usize, [u32; 2])> = self.parts.iter().flat_map(|&[kind, first, count]| {
            let most = match kind { 57 | 58 => lods, 52 | 122 => 4, _ => 3 };
            (0..most).map(move |lod| (kind as usize * lods + lod, [first, count]))
        }).collect();
        let draws: Vec<u32> = lists.iter().flat_map(|&(_, [first, count])| [count, 0, first, 0]).collect();
        use wgpu::BufferUsages as U;
        let buffer = |label, contents: &[u8], usage| device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some(label), contents, usage });
        Plumes {
            corners: buffer("plumes", bytemuck::cast_slice(&self.corners), U::VERTEX),
            draws: buffer("plume draws", bytemuck::cast_slice(&draws), U::INDIRECT | U::COPY_DST),
            sight: buffer("plumes in sight", bytemuck::bytes_of(&Sight { a: [0.0; 4] }), U::UNIFORM | U::COPY_DST),
            lists: lists.into_iter().map(|l| l.0).collect(),
        }
    }
}

/// Those of a style, and their draws.
pub struct Plumes {
    corners: wgpu::Buffer,
    draws: wgpu::Buffer,
    pub sight: wgpu::Buffer,
    /// The lists of buildings that have some.
    lists: Vec<usize>,
}

impl Plumes {
    /// Takes the counts of the lists from the draws of the buildings (five words each), once they are sown.
    pub fn count(&self, encoder: &mut wgpu::CommandEncoder, args: &wgpu::Buffer) {
        for (k, &list) in self.lists.iter().enumerate() {
            encoder.copy_buffer_to_buffer(args, list as u64 * 20 + 4, &self.draws, k as u64 * 16 + 4, 4);
        }
    }

    /// `firsts`: the first instance of each list among `plants`.
    pub fn draw(&self, pass: &mut wgpu::RenderPass, plants: &wgpu::Buffer, firsts: &[u32]) {
        if self.lists.is_empty() {
            return;
        }
        pass.set_vertex_buffer(0, self.corners.slice(..));
        // (The furthest first.)
        for lod in (0..crate::town::LODS).rev() {
            for (k, &list) in self.lists.iter().enumerate().filter(|l| l.1 % crate::town::LODS == lod) {
                pass.set_vertex_buffer(1, plants.slice(firsts[list] as u64 * 48..));
                pass.draw_indirect(&self.draws, k as u64 * 16);
            }
        }
    }
}

/// The picture they are drawn over: their numbers, its depth, what its air lets through and the light of that air.
pub fn layout(device: &wgpu::Device) -> wgpu::BindGroupLayout {
    let entry = |binding, visibility, ty| wgpu::BindGroupLayoutEntry { binding, visibility, ty, count: None };
    let tex = |sample_type| wgpu::BindingType::Texture { sample_type, view_dimension: wgpu::TextureViewDimension::D2, multisampled: false };
    let at = wgpu::ShaderStages::FRAGMENT;
    let air = tex(wgpu::TextureSampleType::Float { filterable: true });
    device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor {
        label: Some("plumes"),
        entries: &[
            entry(0, wgpu::ShaderStages::VERTEX_FRAGMENT, wgpu::BindingType::Buffer { ty: wgpu::BufferBindingType::Uniform, has_dynamic_offset: false, min_binding_size: None }),
            entry(1, at, tex(wgpu::TextureSampleType::Depth)),
            entry(2, at, air),
            entry(3, at, air),
        ],
    })
}

/// Over what is there: their light, and what they hide of it. What the picture keeps beside its colours stays.
pub const OVER: wgpu::ColorTargetState = wgpu::ColorTargetState {
    format: wgpu::TextureFormat::Rgba16Float,
    blend: Some(wgpu::BlendState::PREMULTIPLIED_ALPHA_BLENDING),
    write_mask: wgpu::ColorWrites::COLOR,
};

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::meshes;

    /// In every style each mouth has its rim round it, where the recipe has put it: nothing smokes beside its stack.
    #[test]
    fn they_come_out_of_something() {
        let mut lost = Vec::new();
        for style in Style::ALL {
            for kind in [2, 30, 52, 57, 58].into_iter().filter(|&k| !(style.borrows() && (style.makes(k) || !crate::flora_city::is_built(k, style)))) {
                let form = CITY_FORMS[kind];
                let m = &meshes(form, style)[0];
                let [wide, tall] = natural(form);
                let all = mouths(form, style, m);
                assert!(!all.is_empty(), "{style:?} {form:?}: none");
                for o in all.iter().filter(|o| matches!(o.what, Breath::Steam | Breath::Smoke | Breath::Flame)) {
                    let near = m.v.iter().map(|v| [v.pos[0] * wide - o.at[0], v.pos[1] * tall - o.at[1], v.pos[2] * wide - o.at[2]]);
                    let rim = near.clone().filter(|p| p[1].abs() < 3.0 && (p[0].hypot(p[2]) - o.wide).abs() < 0.10 * o.wide + 1.3);
                    let over = near.filter(|p| p[1] > 4.0 && p[0].hypot(p[2]) < o.wide).count();
                    // (All round it, in four quarters.)
                    let mut round = [0; 4];
                    rim.for_each(|p| round[(p[0] > 0.0) as usize + 2 * (p[2] > 0.0) as usize] += 1);
                    if round.iter().filter(|&&n| n > 0).count() < 3 || (over > 0 && o.what != Breath::Flame) {
                        lost.push(format!("{style:?} {form:?} {o:?}: {round:?}, {over} over it"));
                    }
                }
            }
        }
        assert!(lost.is_empty(), "{}", lost.join("\n"));
    }
}
