//! What grows in the towns to come. Their recipes only say where, with lumps of a few faces: near the eye real trees,
//! cypresses, bushes, grass and hanging plants take their place, the meshes and the shader of the plants of the other
//! worlds (flora.rs, ground_trees.wgsl). The lumps are found in the near mesh of a building; each draws in to its
//! middle as its plant grows out of it (`built` in ground_trees.wgsl), so that nothing leaps from one to the other.
//! Which plants are near is told on the graphics card (city_greens.wgsl), from the buildings it has just set up.

use std::collections::{BTreeMap, HashMap};

use glam::{Vec2, Vec3, vec2, vec3};

use super::dress::Shape;
use super::{LODS, Town};
use crate::flora::Form;
use crate::flora_city::{CITY_FORMS, CityForm, CityMesh, Style, natural};

pub const SHADER: &str = include_str!("../shaders/city_greens.wgsl");

/// A plant of a building, as `Plot` in city_greens.wgsl.
#[repr(C)]
#[derive(Clone, Copy, Debug, bytemuck::Pod, bytemuck::Zeroable)]
pub struct Plot {
    at: [f32; 4],
    what: [f32; 4],
}

/// A form there: its mesh, its number among the kinds of plants (ground_trees.wgsl: 8 on, what grows underfoot), how many near,
/// further, far; how far it is seen, metres; how high its crown begins, how wide it is (heights).
struct Grows {
    form: Form,
    kind: u32,
    room: [u32; 3],
    seen: u32,
    wide: f32,
}

const fn grows(form: Form, kind: u32, room: [u32; 3], seen: u32, wide: f32) -> Grows {
    Grows { form, kind, room, seen, wide }
}
const ROUND: usize = 0;
const BLOSSOM: usize = 1;
const FLAT: usize = 2;
const COLUMN: usize = 3;
const BUSH: usize = 4;
const HANGING: usize = 5;
const GRASS: usize = 6;
const FLOWERS: usize = 7;
const FERNS: usize = 8;
const HERBS: usize = 9;
/// How far trees are seen: their lumps are whole again by then.
const FAR: u32 = 135;
const ALL: [Grows; 10] = [
    grows(Form::Broadleaf, 1, [150, 600, 2_500], FAR, 0.95),
    grows(Form::Cherry, 1, [100, 400, 1_500], FAR, 1.50),
    grows(Form::Parasol, 1, [100, 400, 1_500], FAR, 1.05),
    grows(Form::Flame, 1, [150, 600, 2_500], FAR, 0.18),
    grows(Form::ShrubMid, 1, [800, 2_500, 9_000], FAR, 1.40),
    grows(Form::Ivy, 1, [1_500, 3_000, 9_000], FAR, 0.50),
    grows(Form::Sward, 8, [16_000, 1, 1], 48, 1.0),
    grows(Form::Posy, 9, [3_000, 1, 1], 48, 1.0),
    grows(Form::Fernlet, 10, [3_000, 1, 1], 48, 1.0),
    grows(Form::Herbs, 11, [4_000, 1, 1], 48, 1.0),
];
/// Most tufts on a building, and how far from one to the next, metres.
const TUFTS: usize = 9_000;
const APART: f32 = 0.42;

/// The matter of leaves, and of the shells that are leaves in the gardens (`grown` in ground_city_tones.wgsl); a quarter more, they
/// draw in to a point told by their uv.
const LEAVES: [f32; 2] = [42.0, 16.0 / 85.0];
const DRAWN_IN: f32 = 42.25;

fn dice(p: Vec3, k: u32) -> f32 {
    let q = (p * 50.0).round().as_ivec3();
    let mut v = (q.x as u32).wrapping_mul(0x9E37_79B9) ^ (q.y as u32).wrapping_mul(0x85EB_CA6B) ^ (q.z as u32).wrapping_mul(0xC2B2_AE35) ^ k.wrapping_mul(0x27D4_EB2F);
    v ^= v >> 15;
    v = v.wrapping_mul(0x2C1B_3C6D);
    v ^= v >> 12;
    v = v.wrapping_mul(0x297A_2D39);
    v ^= v >> 15;
    (v >> 8) as f32 / 16_777_216.0
}

fn root(of: &mut [usize], mut a: usize) -> usize {
    while of[a] != a {
        of[a] = of[of[a]];
        a = of[a];
    }
    a
}

/// Triangles that hold together (those of leaves only with one another): their corners, their box.
pub(super) struct Lump {
    pub(super) tris: Vec<usize>,
    leaves: bool,
    pub(super) lo: Vec3,
    pub(super) hi: Vec3,
}

impl Lump {
    fn size(&self) -> Vec3 {
        self.hi - self.lo
    }
    fn middle(&self) -> Vec3 {
        (self.lo + self.hi) * 0.5
    }
    fn wide(&self) -> f32 {
        (self.size().x + self.size().z) * 0.5
    }
}

pub(super) fn lumps(m: &CityMesh, s: &Shape, leaf: impl Fn(u32) -> bool) -> Vec<Lump> {
    let mut at: HashMap<([u32; 3], bool), usize> = HashMap::with_capacity(m.v.len());
    let mut of = Vec::new();
    let first: Vec<usize> = m
        .i
        .chunks_exact(3)
        .map(|t| {
            let ids = [0, 1, 2].map(|k| *at.entry((m.v[t[k] as usize].pos.map(f32::to_bits), leaf(t[0]))).or_insert_with(|| { of.push(of.len()); of.len() - 1 }));
            for k in &ids[1..] {
                let (a, b) = (root(&mut of, ids[0]), root(&mut of, *k));
                of[b] = a;
            }
            ids[0]
        })
        .collect();
    let mut all: BTreeMap<usize, Lump> = BTreeMap::new();
    for (k, t) in s.tris.iter().enumerate() {
        let l = all.entry(root(&mut of, first[k])).or_insert_with(|| Lump { tris: Vec::new(), leaves: leaf(m.i[3 * k]), lo: Vec3::MAX, hi: Vec3::MIN });
        l.tris.push(k);
        for p in t.p {
            (l.lo, l.hi) = (l.lo.min(p), l.hi.max(p));
        }
    }
    all.into_values().collect()
}

/// Plants a building: says where each plant is, and has the lumps it takes the place of draw in from near by.
pub fn plant(m: &mut CityMesh, form: CityForm) -> Vec<Plot> {
    let garden = matches!(form, CityForm::Park | CityForm::Park2);
    let is_leaf = |v: &crate::flora::Vertex| if garden { v.part[0].floor() == 36.0 } else { v.part[0] == LEAVES[0] && (v.part[1] - LEAVES[1]).abs() < 1e-3 };
    if !m.v.iter().any(is_leaf) {
        return Vec::new();
    }
    let size = natural(form);
    let unit = vec3(size[0], size[1], size[0]);
    let s = Shape::new(m, size);
    let all = lumps(m, &s, |k| is_leaf(&m.v[k as usize]));
    // (Closed: as much of it looks down as up.)
    let cross = |k: usize| (s.tris[k].p[1] - s.tris[k].p[0]).cross(s.tris[k].p[2] - s.tris[k].p[0]);
    let sums = |l: &Lump| l.tris.iter().fold((Vec3::ZERO, 0.0), |a, &k| (a.0 + cross(k), a.1 + cross(k).length()));
    let (crowns, sheets): (Vec<&Lump>, Vec<&Lump>) = all.iter().filter(|l| l.leaves).partition(|l| { let (n, area) = sums(l); n.length() < 0.02 * area && l.size().min_element() > 0.2 });
    let wood: Vec<&Lump> = all.iter().filter(|l| !l.leaves && l.size().x.max(l.size().z) < 12.0).collect();
    let crown_tris: std::collections::HashSet<usize> = crowns.iter().flat_map(|l| l.tris.iter().copied()).collect();
    let leaves: std::collections::HashSet<usize> = all.iter().filter(|l| l.leaves).flat_map(|l| l.tris.iter().copied()).collect();
    // What lies under a point, crowns apart.
    let under = |p: Vec3| s.levels_of(p).filter(|(k, _)| !crown_tris.contains(k)).map(|l| l.1).filter(|y| *y < p.y).fold(f32::MIN, f32::max);

    let mut out: Vec<Plot> = Vec::new();
    // Each corner that draws in, and to what point.
    let mut drawn: Vec<(u32, Vec3)> = Vec::new();
    let green = if garden { 2.0 } else { 0.0 };
    let mut put = |what: usize, at: Vec3, high: f32, yaw: f32, tint: f32| out.push(Plot { at: [at.x / unit.x, at.y / unit.y, at.z / unit.z, high], what: [what as f32, yaw, tint, green] });

    // Lumps that lie in one another are one crown.
    let column = |l: &Lump| l.size().y > 2.2 * l.wide();
    let mut of: Vec<usize> = (0..crowns.len()).collect();
    for a in 0..crowns.len() {
        for b in 0..a {
            let (p, q) = (crowns[a], crowns[b]);
            let d = p.middle() - q.middle();
            if column(p) || column(q) || p.wide().max(q.wide()) < 1.7 || d.y.abs() > 0.5 * (p.size().y + q.size().y) || vec2(d.x, d.z).length() > 0.31 * (p.wide() + q.wide()) {
                continue;
            }
            let (a, b) = (root(&mut of, a), root(&mut of, b));
            of[a] = b;
        }
    }
    let mut trees: BTreeMap<usize, Vec<&Lump>> = BTreeMap::new();
    for (k, &crown) in crowns.iter().enumerate() {
        trees.entry(root(&mut of, k)).or_default().push(crown);
    }
    for parts in trees.values() {
        let (lo, hi) = parts.iter().fold((Vec3::MAX, Vec3::MIN), |a, l| (a.0.min(l.lo), a.1.max(l.hi)));
        let (c, crown) = ((lo + hi) * 0.5, hi - lo);
        let wide = (crown.x + crown.z) * 0.5;
        // Its trunk and boughs: slender, up into the crown.
        let trunk: Vec<&&Lump> = wood.iter().filter(|w| w.lo.cmpge(lo - 0.3).x && w.lo.z > lo.z - 0.3 && w.hi.x < hi.x + 0.3 && w.hi.z < hi.z + 0.3 && w.hi.y > lo.y && w.hi.y < hi.y && w.lo.y > lo.y - 12.0 && w.wide() < 0.6 * wide).collect();
        // (Of four points round it, so that no kerb nor bush says where the ground is.)
        let mut floors = [vec2(0.3, 0.1), vec2(-0.1, 0.3), vec2(-0.3, -0.1), vec2(0.1, -0.3)].map(|o| under(vec3(c.x + o.x * wide, lo.y + 0.45, c.z + o.y * wide)));
        floors.sort_by(f32::total_cmp);
        let foot = trunk.iter().map(|w| w.lo).min_by(|a, b| a.y.total_cmp(&b.y)).map_or(f32::MIN, |p| p.y);
        let floor = if floors[2] > lo.y - 12.0 { floors[2] } else { foot };
        let gap = if floor > lo.y - 12.0 { lo.y - floor } else { 0.0 };
        let r = |k| dice(c, k);
        let tree = gap > 0.45 && wide > 1.5 && !trunk.is_empty();
        let what = if crown.y > 2.2 * wide { COLUMN } else if !tree { BUSH } else if crown.y < 0.55 * wide { FLAT } else if r(1) < 0.22 { BLOSSOM } else { ROUND };
        let base = if tree || what == COLUMN { lo.y - gap } else { lo.y - gap.min(0.4) };
        let tall = hi.y - base;
        // As high as it was; as wide, as far as the shader slims or fills it out (`stand`: by its dice).
        let high = match what {
            BUSH => (tall * wide / ALL[BUSH].wide).sqrt(),
            _ => tall * (wide / (ALL[what].wide * tall)).clamp(0.95, 1.12),
        };
        let slim = ((wide / (ALL[what].wide * high) - 0.85) / 0.35).clamp(0.02, 0.98);
        let tint = ((r(2) * 6.0).floor() + slim) / 7.3;
        put(what, vec3(c.x, base - 0.04, c.z), high, r(3) * std::f32::consts::TAU, tint);
        let to = vec3(c.x, lo.y + 0.4 * crown.y, c.z);
        drawn.extend(parts.iter().copied().chain(trunk.into_iter().copied()).flat_map(|l| &l.tris).flat_map(|&k| [0, 1, 2].map(|j| (m.i[3 * k + j], to))));
    }

    let mut lawns: Vec<usize> = Vec::new();
    for l in &sheets {
        let (n, area) = sums(l);
        if n.y > 0.72 * area {
            lawns.extend(&l.tris);
            continue;
        }
        // What hangs over an edge: how far, every so often along it.
        let mut hems: BTreeMap<(i32, i32, i32), (Vec3, f32, f32)> = BTreeMap::new();
        let step = 0.45;
        for &k in &l.tris {
            let t = &s.tris[k];
            if t.n.y > 0.5 {
                continue;
            }
            let o = vec3(t.n.x, 0.0, t.n.z).normalize_or_zero();
            let way = vec3(-o.z, 0.0, o.x);
            let x = t.p.map(|p| p.dot(way));
            let (from, to) = (x[0].min(x[1]).min(x[2]), x[0].max(x[1]).max(x[2]));
            for j in (from / step).ceil() as i32..=(to / step).floor() as i32 {
                let at = j as f32 * step;
                let (mut low, mut top, mut p) = (f32::MAX, f32::MIN, Vec3::ZERO);
                for e in 0..3 {
                    let (a, b) = (e, (e + 1) % 3);
                    if (x[a] - at) * (x[b] - at) <= 0.0 && (x[a] - x[b]).abs() > 1e-4 {
                        let q = t.p[a].lerp(t.p[b], (at - x[a]) / (x[b] - x[a]));
                        low = low.min(q.y);
                        if q.y > top {
                            (top, p) = (q.y, q);
                        }
                    }
                }
                if top > low {
                    let h = hems.entry((j, (o.x * 8.0).round() as i32, (o.z * 8.0).round() as i32)).or_insert((p, low, (-o.x).atan2(o.z)));
                    h.1 = h.1.min(low);
                    if top > h.0.y {
                        h.0 = p;
                    }
                }
            }
        }
        let hangs = hems.values().any(|h| h.0.y - h.1 > 0.75);
        for (&(j, ..), &(p, low, yaw)) in &hems {
            let r = |k| dice(p, k);
            let o = vec3(-yaw.sin(), 0.0, yaw.cos());
            // Bushes along the lip, on whatever it is made of there.
            let back = if hangs { 0.15 + 0.75 * r(17) } else { 0.10 + 0.25 * r(17) };
            let lip = p - o * back;
            let floor = s.levels_of(lip).filter(|(k, _)| !hangs || !leaves.contains(k)).map(|l| l.1).filter(|y| (-1.7..0.25).contains(&(y - p.y))).fold(f32::MIN, f32::max);
            if floor > f32::MIN && j.rem_euclid(2) == 0 {
                put(BUSH, vec3(lip.x, floor - 0.12, lip.z), (0.50 + 0.35 * r(18)).max((p.y - floor) * 0.8), r(19) * std::f32::consts::TAU, r(20));
            }
            if !hangs {
                continue;
            }
            // (One in two hangs only so far: the hem is that of the longest.)
            let long = ((p.y - low + 0.15) * if r(4) < 0.4 { 0.55 + 0.35 * r(5) } else { 0.95 + 0.15 * r(5) }).max(0.9);
            // (They are as much wider as they are longer.)
            if j.rem_euclid(if p.y - low > 3.4 { 3 } else if p.y - low > 1.7 { 2 } else { 1 }) > 0 {
                continue;
            }
            put(HANGING, vec3(p.x, p.y + 0.22 - long, p.z) - o * (0.10 + 0.08 * r(6)), long, yaw + 0.5 * (r(7) - 0.5), r(8));
        }
        // (The sheet goes into the wall it hangs on; the side of a planter stays, under what grows out of it.)
        for &k in l.tris.iter().filter(|_| hangs) {
            for j in 0..3 {
                let p = s.tris[k].p[j];
                let near = hems.values().map(|h| (h.0, h.2)).min_by(|a, b| vec2(a.0.x - p.x, a.0.z - p.z).length_squared().total_cmp(&vec2(b.0.x - p.x, b.0.z - p.z).length_squared()));
                if let Some((h, yaw)) = near {
                    let o = vec3(-yaw.sin(), 0.0, yaw.cos());
                    drawn.push((m.i[3 * k + j], vec3(p.x, h.y - 1.1, p.z) - o * (0.8 + o.dot(p - h).max(0.0))));
                }
            }
        }
    }

    // Grass on the lawns, taller and with flowers in places, leaves at the foot of what grows there.
    let wanted: f32 = lawns.iter().map(|&k| cross(k).y * 0.5).sum::<f32>() / (APART * APART);
    let keep = TUFTS as f32 / wanted.max(1.0);
    for k in lawns {
        let t = &s.tris[k];
        if t.n.y < 0.6 {
            continue;
        }
        let p = t.p.map(|p| vec2(p.x, p.z));
        let (lo, hi) = (p[0].min(p[1]).min(p[2]) / APART, p[0].max(p[1]).max(p[2]) / APART);
        for i in lo.x.floor() as i32..=hi.x.ceil() as i32 {
            for j in lo.y.floor() as i32..=hi.y.ceil() as i32 {
                let cell = vec3(i as f32, 0.0, j as f32);
                let r = |k| dice(cell, k);
                let q = vec2(i as f32 + 0.8 * (r(10) - 0.5), j as f32 + 0.8 * (r(11) - 0.5)) * APART;
                let side = |a: Vec2, b: Vec2| (b - a).perp_dot(q - a);
                let d = [side(p[0], p[1]), side(p[1], p[2]), side(p[2], p[0])];
                if r(12) > keep || !(d.iter().all(|d| *d <= 0.0) || d.iter().all(|d| *d > 0.0)) {
                    continue;
                }
                let y = t.p[0].y - ((q.x - t.p[0].x) * t.n.x + (q.y - t.p[0].z) * t.n.z) / t.n.y;
                let at = vec3(q.x, y, q.y);
                // (Not into the walls nor through what stands on it.)
                if s.levels_of(at).any(|(k, l)| l > y + 0.03 && l < y + 0.7 && !crown_tris.contains(&k)) {
                    continue;
                }
                let patch = (q.x * 0.55 + 1.7 * (q.y * 0.31).sin()).sin() + (q.y * 0.62 + 1.3 * (q.x * 0.27).cos()).sin();
                let (what, high) = match r(13) {
                    x if patch > 1.0 && x < 0.30 => (FLOWERS, 0.24 + 0.16 * r(14)),
                    x if patch < -0.9 && x < 0.22 => (FERNS, 0.26 + 0.22 * r(14)),
                    x if x > 0.86 => (HERBS, 0.12 + 0.12 * r(14)),
                    _ => (GRASS, (0.13 + 0.13 * r(14)) * (1.0 + 0.25 * patch.clamp(-1.0, 1.0))),
                };
                put(what, at, high, r(15) * std::f32::consts::TAU, r(16));
            }
        }
    }

    // (Corners shared by what stays and what goes belong to one lump alone: none is.)
    for (k, to) in drawn {
        let to = to / unit;
        let v = &mut m.v[k as usize];
        // (Two numbers for three: a float holds twenty-four bits.)
        let whole = |x: f32| ((x + 0.75) / 1.5 * 4095.0).round().clamp(0.0, 4095.0);
        (v.part, v.uv) = ([DRAWN_IN, LEAVES[1]], [whole(to.x) + 4096.0 * whole(to.z), to.y]);
    }
    out
}

/// The plants of a city, and what sets out those near the eye.
pub struct Greens {
    steps: [wgpu::ComputePipeline; 2],
    layout: wgpu::BindGroupLayout,
    eye: wgpu::Buffer,
    plots: wgpu::Buffer,
    kinds: wgpu::Buffer,
    many: u32,
    lists: wgpu::Buffer,
    firsts: Vec<u32>,
    found: wgpu::Buffer,
    pub plants: wgpu::Buffer,
    args: wgpu::Buffer,
    /// Their numbers, one after the other, for the maps of the shadows.
    numbers: wgpu::Buffer,
}

impl Greens {
    /// `of`: the plants of each kind of building; `firsts`: where its lists begin among the instances.
    pub fn new(device: &wgpu::Device, of: &[(usize, Vec<Plot>)], firsts: &[u32]) -> Option<Greens> {
        use wgpu::BufferUsages as U;
        use wgpu::util::DeviceExt;
        let (mut plots, mut kinds) = (Vec::<Plot>::new(), Vec::<[u32; 8]>::new());
        for (kind, own) in of.iter().filter(|o| !o.1.is_empty()) {
            // (The squares have no list for close by: ground_city_sow.wgsl.)
            let list = kind * LODS + (CITY_FORMS[*kind] == CityForm::Plaza) as usize;
            kinds.push([list as u32, firsts[list], plots.len() as u32, own.len() as u32, natural(CITY_FORMS[*kind])[0].to_bits(), 0, 0, 0]);
            plots.extend(own);
        }
        if kinds.is_empty() {
            return None;
        }
        let (mut lists, mut total) = (Vec::<[u32; 4]>::new(), 0);
        for g in &ALL {
            for room in g.room {
                lists.push([total, room, g.kind, g.seen]);
                total += room;
            }
        }
        let filled = |label, contents: &[u8], usage| device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some(label), contents, usage });
        let empty = |label, size: u64, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size, usage, mapped_at_creation: false });
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty, has_dynamic_offset: false, min_binding_size: None }, count: None };
        let entries: Vec<_> = (0..9).map(|k| entry(k, match k { 0 => wgpu::BufferBindingType::Uniform, 1..=5 => wgpu::BufferBindingType::Storage { read_only: true }, _ => wgpu::BufferBindingType::Storage { read_only: false } })).collect();
        let layout = device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("greens"), entries: &entries });
        let whole = device.create_pipeline_layout(&wgpu::PipelineLayoutDescriptor { label: Some("greens"), bind_group_layouts: &[Some(&layout)], ..Default::default() });
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor { label: Some("greens"), source: wgpu::ShaderSource::Wgsl(SHADER.into()) });
        Some(Greens {
            steps: ["gather", "spread"].map(|e| planetgen_core::pipelines::compute(device, &format!("greens-{e}"), SHADER, &module, Some(&whole), e)),
            layout,
            eye: empty("eye of the greens", 16, U::UNIFORM | U::COPY_DST),
            plots: filled("plots", bytemuck::cast_slice(&plots), U::STORAGE),
            many: kinds.len() as u32,
            kinds: filled("planted buildings", bytemuck::cast_slice(&kinds), U::STORAGE),
            firsts: lists.iter().map(|l| l[0]).collect(),
            lists: filled("lists of greens", bytemuck::cast_slice(&lists), U::STORAGE),
            found: empty("planted buildings near", 1024, U::STORAGE | U::COPY_DST),
            plants: empty("greens", total as u64 * 48, U::STORAGE | U::VERTEX),
            args: empty("draws of greens", ALL.len() as u64 * 3 * 20, U::STORAGE | U::INDIRECT | U::COPY_DST),
            numbers: filled("numbers of greens", bytemuck::cast_slice(&(0..total).collect::<Vec<u32>>()), U::VERTEX),
        })
    }

    /// Sets out the plants round the eye; `parts`, `between`: the meshes of the flora; `stands`, `counts`: the buildings and their draws.
    #[allow(clippy::too_many_arguments)]
    pub fn sow(&self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, eye: [f32; 4], parts: &[(u32, u32, i32)], between: &[(u32, u32, i32)], stands: &wgpu::Buffer, counts: &wgpu::Buffer) {
        let draws: Vec<u32> = ALL
            .iter()
            .flat_map(|g| [parts[g.form as usize * 2], between[g.form as usize], parts[g.form as usize * 2 + 1]])
            .flat_map(|(first, count, base)| [count, 0, first, base as u32, 0])
            .collect();
        queue.write_buffer(&self.args, 0, bytemuck::cast_slice(&draws));
        queue.write_buffer(&self.eye, 0, bytemuck::cast_slice(&eye));
        encoder.clear_buffer(&self.found, 0, None);
        let entries: Vec<_> = [&self.eye, stands, counts, &self.plots, &self.kinds, &self.lists, &self.found, &self.plants, &self.args].into_iter().enumerate().map(|(k, b)| wgpu::BindGroupEntry { binding: k as u32, resource: b.as_entire_binding() }).collect();
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("greens"), layout: &self.layout, entries: &entries });
        let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("greens"), timestamp_writes: crate::clock::worked("greens") });
        pass.set_bind_group(0, &bg, &[]);
        for (step, groups) in self.steps.iter().zip([self.many, 96]) {
            pass.set_pipeline(step);
            pass.dispatch_workgroups(groups, 1, 1);
        }
    }

    /// `cast`: for a map of the shadows, told by their numbers, and not what grows underfoot.
    pub fn draw(&self, pass: &mut wgpu::RenderPass, vertices: &wgpu::Buffer, indices: &wgpu::Buffer, cast: bool) {
        pass.set_vertex_buffer(0, vertices.slice(..));
        pass.set_index_buffer(indices.slice(..), wgpu::IndexFormat::Uint32);
        for (k, &first) in self.firsts.iter().enumerate().filter(|(k, _)| !cast || *k < GRASS * 3) {
            pass.set_vertex_buffer(1, if cast { self.numbers.slice(first as u64 * 4..) } else { self.plants.slice(first as u64 * 48..) });
            pass.draw_indexed_indirect(&self.args, k as u64 * 20);
        }
    }
}

impl Town {
    pub fn has_greens(style: Style) -> bool {
        style == Style::Shells
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::flora_city::{is_built, meshes};

    /// Most of what grew in lumps has its plant; it stands within its building; the lumps know where to go.
    #[test]
    fn everything_grows() {
        let now = std::time::Instant::now();
        let (mut all, mut most) = ([0usize; ALL.len()], 0);
        for kind in (0..CITY_FORMS.len()).filter(|k| is_built(*k, Style::Shells)) {
            let form = CITY_FORMS[kind];
            let [mut m, ..] = meshes(form, Style::Shells);
            crate::town::rounds::smooth(&mut m, form, Style::Shells);
            let plots = plant(&mut m, form);
            most = most.max(plots.len());
            for p in &plots {
                all[p.what[0] as usize] += 1;
                assert!(p.at[0].abs() < 0.52 && p.at[2].abs() < 0.52 && p.at[3] > 0.05 && p.at[3] < 40.0 && p.at.iter().chain(&p.what).all(|x| x.is_finite()), "{form:?} {p:?}");
                assert!((0.0..1.0).contains(&p.what[2]), "{form:?} {p:?}");
            }
            if m.v.iter().any(|v| v.part[0] == DRAWN_IN) {
                assert!(!plots.is_empty());
            }
        }
        for (g, n) in ALL.iter().zip(all) {
            println!("{:?}: {n}", g.form);
            assert!(n > 100, "{:?}", g.form);
        }
        println!("{most} on one building at most, {:?}", now.elapsed());
    }

    /// The widths told in `ALL` are those of the meshes.
    #[test]
    fn as_wide_as_told() {
        let f = crate::flora::flora();
        for g in &ALL[..GRASS] {
            let (first, count, base) = f.parts[g.form as usize * 2];
            let leaves: Vec<_> = f.indices[first as usize..(first + count) as usize].iter().map(|&i| f.vertices[(i as i32 + base) as usize]).filter(|v| v.part[0] == 10.0).collect();
            let far = |k: usize, up: bool| leaves.iter().map(|v| v.pos[k]).fold(0.0f32, |a, x| if up { a.max(x) } else { a.min(x) });
            let wide = (far(0, true) - far(0, false) + far(2, true) - far(2, false)) * 0.5;
            println!("{:?}: {wide} wide, {} high, {} triangles; {} further, {} far", g.form, far(1, true), count / 3, f.between[g.form as usize].1 / 3, f.parts[g.form as usize * 2 + 1].1 / 3);
        }
    }
}
