//! What the ground view of the city worlds has of its own: the meshes of the buildings and the
//! ships (flora_city.rs), the textures of their walls and roofs (city_looks.rs), the lists their
//! instances go to, and the quarters of the city round the camera (town/plan.rs). The meshes and the
//! textures are made when a city is first flown over: no other world needs them.

pub mod decks;
mod dress;
mod fronts;
pub mod glows;
mod signs;
pub mod map;
mod plan;
pub mod greens;
mod rounds;
mod shops;
pub mod roofs;
mod terraces;
pub mod walls;

use std::collections::HashMap;
use std::sync::mpsc;

use glam::{DVec2, DVec3, Vec2};
use planetgen_core::Preset;

use crate::beacons::{Beacons, Lamps};
use crate::plumes::{Mouths, Plumes};
use crate::city_looks::CityLooks;
use crate::flora::Vertex;
use crate::flora_city::{self, CITY_FORMS, CITY_KINDS, CityForm, CityMesh, Style, is_block, is_small};
pub use plan::{DECK, seek};
pub(crate) use plan::floored::{FLYER, own_size};
use plan::{BATCHES, Batch, Number, Quarter, SITES, Temper};

/// How far down the buildings go under their foot, metres (as in ground_city.wgsl).
pub const ABYSS: f64 = 4000.0;

/// Meshes a form is drawn with: near with all that is only seen from close by (dress.rs and the like), near, middle, far,
/// and far again up to the horizon (without shadow from the finest maps).
pub const LODS: usize = 5;
pub const LISTS: usize = SPEEDERS + 2 * (flora_city::MODELS - 1);
/// After those of the kinds, the other models of the speeders: near and middle of each (the same in ground_city_sow.wgsl).
pub const SPEEDERS: usize = CITY_KINDS * LODS;
const SPEEDER: usize = flora_city::CityForm::Speeder as usize;
const ROOM_SPEEDERS: [u32; 2] = [500, 4_000];

/// What a list holds: its kind, and which mesh of it.
pub fn list_of(list: usize) -> (usize, usize) {
    if list < SPEEDERS { (list / LODS, list % LODS) } else { (SPEEDER, 1 + (list - SPEEDERS) % 2) }
}

/// Room for each kind: close by, near, middle, far, horizon.
fn room(kind: usize) -> [u32; LODS] {
    let [near, middle, far, horizon] = match kind {
        // (Four look alike in the place of one, unevenly: together they hold more than all there are.)
        0..=3 | 24..=35 | 64..=75 => [500, 3_500, 42_000, 90_000],
        20 => [1_000, 8_000, 60_000, 60_000],
        36..=45 | 76..=83 | 99..=104 => [300, 2_000, 10_000, 20_000],
        46..=49 | 60 | 84..=87 | 105 | 106 => [200, 1_000, 4_000, 8_000],
        50..=55 | 63 | 95..=98 => [500, 3_500, 26_000, 50_000],
        56..=59 => [200, 1_000, 4_000, 8_000],
        61 | 62 => [100, 400, 2_000, 4_000],
        88 => [40, 100, 400, 800],
        135..=146 => [40, 200, 800, 3_000],
        147..=149 => [200, 800, 3_000, 1],
        89..=94 => [100, 600, 3_000, 1],
        4..=10 | 21 => [500, 4_000, 20_000, 40_000],
        11..=13 => [100, 400, 2_000, 4_000],
        115 | 116 => [300, 2_500, 14_000, 20_000],
        117 | 118 => [500, 4_000, 20_000, 30_000],
        119..=128 => [200, 1_000, 6_000, 1],
        129..=131 => [400, 2_500, 12_000, 1],
        132..=134 => [600, 5_000, 24_000, 1],
        14 => [3_000, 20_000, 200_000, 1],
        15 => [500, 4_000, 20_000, 1],
        22 => [3_000, 30_000, 60_000, 1],
        23 => [100, 400, 2_000, 1],
        _ => [6_000, 24_000, 40_000, 1],
    };
    [if is_small(kind) || kind == CityForm::Plaza as usize { 1 } else { 90 }, near, middle, far, horizon]
}

/// Room for those that pass from one mesh to the next: each is then drawn with both, one dissolving into
/// the other. (Nothing passes from close by to near: by then what is only seen from close by is gone.)
fn passing(kind: usize) -> [u32; LODS] {
    let [near, middle, far, horizon] = match kind {
        0..=3 | 24..=35 | 50..=55 | 63..=75 | 95..=98 => [150, 1_100, 11_000, 11_000],
        20 => [300, 2_500, 10_000, 10_000],
        36..=49 | 56..=62 | 76..=87 | 99..=106 => [100, 500, 2_500, 2_500],
        88 => [40, 60, 200, 200],
        135..=146 => [40, 100, 300, 300],
        147..=149 => [60, 200, 200, 0],
        89..=94 => [40, 200, 200, 0],
        115..=118 => [150, 1_000, 5_000, 5_000],
        119..=131 => [60, 400, 400, 0],
        132..=134 => [100, 800, 800, 0],
        4..=13 | 21 => [150, 1_000, 5_000, 5_000],
        _ => [0; 4],
    };
    [0, near, middle, far, horizon]
}

/// A megablock kilometres away: a box as high as most of its roofs, and the masses that stand out of
/// them, of the matter most of it is made of. There are a hundred thousand up to the horizon.
fn outline(m: &CityMesh) -> CityMesh {
    const N: usize = 24;
    // Heights of its roofs from above; the matter and the light of roofs and walls, by area.
    let mut high = [[0.0f32; N]; N];
    let mut matters = [[0.0f32; 16]; 2];
    let mut light = [[0.0f32; 2]; 3];
    for c in m.i.chunks_exact(3) {
        let v = [0, 1, 2].map(|k| m.v[c[k] as usize]);
        let p = v.map(|v| glam::Vec3::from(v.pos));
        let n = (p[1] - p[0]).cross(p[2] - p[0]);
        let roof = v[0].normal[1] > 0.5;
        let area = n.length();
        if v[0].part[0] < 40.5 && p.iter().any(|p| p.y > 0.1) {
            matters[roof as usize][(v[0].part[0] as usize).saturating_sub(30).min(15)] += area;
        }
        for v in v {
            let k = if roof { 2 } else if v.pos[1] > 0.0 { 1 } else { 0 };
            light[k][0] += v.part[1] * area;
            light[k][1] += area;
        }
        for a in 0..=20 {
            for b in 0..=20 - a {
                let q = p[0] + (p[1] - p[0]) * (a as f32 / 20.0) + (p[2] - p[0]) * (b as f32 / 20.0);
                let at = |x: f32| (((x + 0.5) * N as f32) as usize).min(N - 1);
                let h = &mut high[at(q.z)][at(q.x)];
                *h = h.max(q.y);
            }
        }
    }
    let most = |w: &[f32; 16]| 30.0 + (0..16).max_by(|&a, &b| w[a].total_cmp(&w[b])).unwrap_or(0) as f32;
    let (wall, roof) = (most(&matters[0]), most(&matters[1]));
    let open = light.map(|l| if l[1] > 0.0 { l[0] / l[1] } else { 0.7 });
    // Four by four cells: the base, then the highest cells.
    let mut cells: Vec<(f32, usize)> = (0..16).map(|c| {
        let k = N / 4;
        let sum: f32 = (0..k * k).map(|i| high[c / 4 * k + i / k][c % 4 * k + i % k]).sum();
        (sum / (k * k) as f32, c)
    }).collect();
    cells.sort_by(|a, b| a.0.total_cmp(&b.0));
    let base = cells[5].0;
    let mut out = CityMesh::default();
    let mut block = |x0: f32, x1: f32, z0: f32, z1: f32, low: f32, top: f32| {
        let mut quad = |p: [[f32; 3]; 4], normal: [f32; 3], matter: f32, open: [f32; 2], uv: [[f32; 2]; 4]| {
            let first = out.v.len() as u32;
            for k in 0..4 {
                out.v.push(Vertex { pos: p[k], normal, part: [matter, open[(k > 1) as usize]], uv: uv[k] });
            }
            out.i.extend([0, 1, 2, 0, 2, 3].map(|k| k + first));
        };
        for (a, b, n) in [([x1, z0], [x0, z0], [0.0, 0.0, -1.0]), ([x0, z1], [x1, z1], [0.0, 0.0, 1.0]), ([x0, z0], [x0, z1], [-1.0, 0.0, 0.0]), ([x1, z1], [x1, z0], [1.0, 0.0, 0.0])] {
            let long = (a[0] - b[0]).abs() + (a[1] - b[1]).abs();
            quad([[a[0], low, a[1]], [b[0], low, b[1]], [b[0], top, b[1]], [a[0], top, a[1]]], n, wall, [if low < 0.0 { open[0] } else { open[1] }, open[1]], [[0.0, low], [long, low], [long, top], [0.0, top]]);
        }
        quad([[x0, top, z1], [x1, top, z1], [x1, top, z0], [x0, top, z0]], [0.0, 1.0, 0.0], roof, [open[2]; 2], [[x0, z1], [x1, z1], [x1, z0], [x0, z0]]);
    };
    block(-0.5, 0.5, -0.5, 0.5, -0.35, base);
    for &(h, c) in cells.iter().rev().take(4).filter(|c| c.0 > base + 0.04) {
        let (x, z) = ((c % 4) as f32 * 0.25 - 0.5, (c / 4) as f32 * 0.25 - 0.5);
        block(x + 0.01, x + 0.24, z + 0.01, z + 0.24, base - 0.01, h);
    }
    out
}

pub struct Town {
    pub style: Style,
    pub vertices: wgpu::Buffer,
    pub indices: wgpu::Buffer,
    pub looks: CityLooks,
    /// The heights of its buildings, for who goes from roof to roof.
    pub tops: std::sync::Arc<roofs::Tops>,
    /// The decks of the plates that hover.
    pub decks: std::sync::Arc<decks::Decks>,
    /// What its buildings fill, for who bumps into them.
    pub solids: std::sync::Arc<walls::Solids>,
    /// The lamps on its towers.
    pub beacons: Beacons,
    /// What its works breathe out.
    pub plumes: Plumes,
    /// What shines on them, as sources of light: by kind.
    pub glows: Vec<Vec<glows::Glow>>,
    /// What grows on them, near by.
    pub greens: Option<greens::Greens>,
    /// First index, count and base vertex, by kind x LODS + mesh.
    parts: Vec<(u32, u32, i32)>,
    /// First instance and room of each list: kind x LODS + lod.
    pub firsts: Vec<u32>,
    pub rooms: Vec<[u32; 4]>,
    /// The same of those that pass from a mesh to the next, after all the others.
    pub fades: Vec<[u32; 4]>,
}

/// The first metres of a house on the floor have doors in them, which are as high as a door whatever its lot made of the rest:
/// they are told in metres, a hundred to the unit under -1, and the rest from there up (`built` in ground_trees.wgsl).
const SETTLED: f32 = 9.0;
fn settled(q: &Vertex, tall: f32) -> Vertex {
    let up = q.pos[1] * tall;
    let y = if q.pos[1] < 0.0 { q.pos[1] } else if up < SETTLED { -1.0 - up / 100.0 } else { (up - SETTLED) / (tall - SETTLED) };
    Vertex { pos: [q.pos[0], y, q.pos[2]], ..*q }
}

/// Cuts the triangles that go past those first metres there: drawn in one piece, a wall that leans would leave its windows,
/// which are all over them, when its lot draws it higher or lower.
fn notched(m: &mut CityMesh, tall: f32) {
    let cut = SETTLED / tall;
    for t in 0..m.i.len() / 3 {
        let c = [0, 1, 2].map(|k| m.i[3 * t + k]);
        let v = c.map(|c| m.v[c as usize]);
        let low = v.map(|v| v.pos[1] <= cut);
        // (What the shops have before them is told by numbers that have no middle.)
        if v[0].part[0] > 43.5 || low[0] == low[1] && low[1] == low[2] {
            continue;
        }
        // The corner that is alone on its side, then the two others.
        let k = (0..3).find(|&k| low[k] != low[(k + 1) % 3] && low[k] != low[(k + 2) % 3]).expect("one alone");
        let [a, b, d] = [k, (k + 1) % 3, (k + 2) % 3];
        let mut at = |q: usize| {
            let (p, q) = (v[a], v[q]);
            let s = (cut - p.pos[1]) / (q.pos[1] - p.pos[1]);
            let mix = |x: f32, y: f32| x + (y - x) * s;
            m.v.push(Vertex {
                pos: [mix(p.pos[0], q.pos[0]), cut, mix(p.pos[2], q.pos[2])],
                normal: std::array::from_fn(|k| mix(p.normal[k], q.normal[k])),
                part: [p.part[0], mix(p.part[1], q.part[1])],
                uv: std::array::from_fn(|k| mix(p.uv[k], q.uv[k])),
            });
            m.v.len() as u32 - 1
        };
        let (e, f) = (at(b), at(d));
        m.i[3 * t..3 * t + 3].copy_from_slice(&[c[a], e, f]);
        m.i.extend([e, c[b], c[d], e, c[d], f]);
    }
}

impl Town {
    /// `most`: instances the buffer they share with the plants has room for.
    pub fn new(device: &wgpu::Device, queue: &wgpu::Queue, style: Style, most: u32) -> Town {
        let (mut lamps, mut mouths) = (Lamps::default(), Mouths::default());
        use wgpu::util::DeviceExt;
        let (mut v, mut i, mut parts) = (Vec::<Vertex>::new(), Vec::<u32>::new(), Vec::new());
        let mut all: Vec<_> = flora_city::all(style).collect();
        // (No mesh for those it does not build: the plan has none of them.)
        let none = CityMesh::default();
        let tops = std::sync::Arc::new(roofs::Tops::new(all.iter().map(|forms| forms.as_ref().map_or(&none, |f| &f[0])), style));
        let decks = std::sync::Arc::new(decks::Decks::new(|k| all[k].as_ref().map(|f| &f[0]), style));
        for (kind, forms) in all.iter().enumerate().filter_map(|(k, f)| f.as_ref().map(|f| (k, f))) {
            lamps.add(kind, &forms[0]);
            if !flora_city::is_raised(kind, style) && !flora_city::is_isle(kind) {
                mouths.add(kind, style, &forms[0]);
            }
        }
        // (Those above look for flat roofs and tips, and the lamps for the first of equal corners: only then are the rounds made
        // round. One bumps into those; then come handrails and ladders, and what stands before the shops.)
        let hands = std::thread::available_parallelism().map_or(8, |n| n.get());
        let rough = std::sync::Mutex::new(all.iter_mut().zip(CITY_FORMS));
        std::thread::scope(|s| {
            for _ in 0..hands {
                s.spawn(|| loop {
                    let Some((forms, form)) = rough.lock().expect("a building").next() else { break };
                    if let Some(f) = forms.as_mut().filter(|_| rounds::takes(form) && !flora_city::is_isle(form as usize) && !flora_city::is_raised(form as usize, style)) {
                        rounds::smooth(&mut f[0], form, style);
                    }
                });
            }
        });
        let solids = std::sync::Arc::new(walls::Solids::new(all.iter().map(|forms| forms.as_ref().map_or(&none, |f| &f[0])), style));
        // (What these add goes to the end of the triangles, which `near` leaves out: `added` of them.)
        let mut added = vec![0; all.len()];
        let bare = std::sync::Mutex::new(all.iter_mut().zip(CITY_FORMS).zip(&mut added));
        let plots = std::sync::Mutex::new(Vec::new());
        std::thread::scope(|s| {
            for _ in 0..hands {
                s.spawn(|| loop {
                    let Some(((forms, form), added)) = bare.lock().expect("a building").next() else { break };
                    if let Some(f) = forms {
                        if Town::has_greens(style) {
                            let own = greens::plant(&mut f[0], form);
                            plots.lock().expect("plots").push((form as usize, own));
                        }
                        let mut from = f[0].i.len();
                        // (The houses of the town on a floor have windows and doors of their own, at their own size.)
                        if flora_city::is_isle(form as usize) {
                            continue;
                        }
                        if dress::takes(form) && !flora_city::is_raised(form as usize, style) {
                            dress::dress(&mut f[0], form, style);
                            let dressed = f[0].i.len();
                            terraces::fit(&mut f[0], form, style);
                            fronts::fit(&mut f[0], form, style, dressed);
                        }
                        *added = f[0].i.len() - from;
                        shops::fit(f, form, style);
                        // (Nothing is added to what `fit` may take triangles from: the wares.)
                        from = from.min(f[0].i.len());
                        f[0].i[from..].rotate_left(*added);
                    }
                });
            }
        });
        if style == Style::Racks {
            for (forms, form) in all.iter_mut().zip(CITY_FORMS) {
                forms.iter_mut().flatten().for_each(|m| signs::lettered(m, flora_city::natural(form)));
            }
        }
        let glows = all.iter().enumerate().map(|(kind, f)| f.as_ref().map_or(Vec::new(), |f| glows::of(&f[0], kind, style))).collect();
        for (kind, forms) in all.into_iter().enumerate() {
            let Some(mut forms) = forms else {
                parts.extend([(0, 0, 0); LODS]);
                continue;
            };
            // (Towers and ships keep the same mesh up to the horizon.)
            // (A tile of the slab is a box already.)
            let mut far = (is_block(kind) && !flora_city::is_slab(kind)).then(|| outline(&forms[2]));
            let on_floor = plan::floored::sized(kind).filter(|_| flora_city::is_raised(kind, style));
            if let Some([_, tall]) = on_floor {
                forms.iter_mut().chain(&mut far).for_each(|m| notched(m, tall));
            }
            parts.push((i.len() as u32, forms[0].i.len() as u32, v.len() as i32));
            for (lod, m) in forms.iter().chain(&far).enumerate() {
                parts.push((i.len() as u32, (m.i.len() - if lod == 0 { added[kind] } else { 0 }) as u32, v.len() as i32));
                match on_floor {
                    Some([_, tall]) => v.extend(m.v.iter().map(|q| settled(q, tall))),
                    None => v.extend(&m.v),
                }
                i.extend(&m.i);
            }
            if far.is_none() {
                parts.push(parts[parts.len() - 1]);
            }
        }
        for m in flora_city::speeders(style).iter().flatten() {
            parts.push((i.len() as u32, m.i.len() as u32, v.len() as i32));
            v.extend(&m.v);
            i.extend(&m.i);
        }
        let room = |kind: usize| if flora_city::is_built(kind, style) { room(kind) } else { [1; LODS] };
        let passing = |kind: usize| if flora_city::is_built(kind, style) { passing(kind) } else { [0; LODS] };
        let more = || (1..flora_city::MODELS).flat_map(|_| ROOM_SPEEDERS);
        // (Where the GPU has less room, as in the window, the long lists of what is far give it up: what a short one has no
        // room for is close by, and would blink.)
        const KEPT: u32 = 600;
        let rooms = || (0..CITY_KINDS).flat_map(|k| room(k).into_iter().chain(passing(k))).chain(more());
        let wanted: u64 = rooms().map(|n| n as u64).sum();
        let kept: u64 = rooms().map(|n| n.min(KEPT) as u64).sum();
        let (spare, rest) = ((most as u64).saturating_sub(kept), (wanted - kept).max(1));
        let fit = |n: u32| n.min(KEPT) + (n.saturating_sub(KEPT) as u64 * spare.min(rest) / rest) as u32;
        let (mut firsts, mut rooms, mut total) = (Vec::new(), Vec::new(), 0);
        for n in (0..CITY_KINDS).flat_map(room).chain(more()).map(fit) {
            firsts.push(total);
            rooms.push([total, n, 0, 0]);
            total += n;
        }
        let fades = (0..CITY_KINDS).flat_map(passing).chain(more().map(|_| 0)).map(fit).map(|n| { total += n; [total - n, n, 0, 0] }).collect();
        assert!(total <= most, "{total} buildings in the room of {most}");
        let buffer = |label, contents: &[u8], usage| device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some(label), contents, usage });
        Town {
            style,
            vertices: buffer("city vertices", bytemuck::cast_slice(&v), wgpu::BufferUsages::VERTEX),
            indices: buffer("city indices", bytemuck::cast_slice(&i), wgpu::BufferUsages::INDEX),
            looks: CityLooks::new(device, queue, style),
            tops,
            decks,
            solids,
            beacons: lamps.done(device, LODS),
            plumes: mouths.done(device, LODS),
            glows,
            greens: greens::Greens::new(device, &plots.into_inner().expect("plots"), &firsts),
            parts,
            firsts,
            rooms,
            fades,
        }
    }

    /// The draws of the lists, nothing in them yet. `lean`: for the wider maps of the shadows, what
    /// is near drawn with fewer triangles.
    pub fn draws(&self, lean: bool) -> Vec<u32> {
        (0..LISTS)
            .flat_map(|k| {
                let lod = list_of(k).1;
                let (first, count, base) = self.parts[k - lod + lod.max(2 * lean as usize)];
                [count, 0, first, base as u32, 0]
            })
            .collect()
    }
}

// ---------------------------------------------------------------- the quarters round the camera

/// Quarters there is room for, and how far they are kept, metres from their middle.
const SLOTS: usize = 72;
const KEPT: f64 = 62_000.0;
/// Quarters worked out at a time.
const HANDS: usize = 3;
/// Squares told to the shader that looks for one to land on.
const SPOTS: usize = 64;
/// Buildings whose ground is asked for at a time: the last spots but one.
pub const ASKED: usize = 16;
/// Above this height the look from orbit has taken over (finish_city::from_orbit), metres.
pub const TOP: f64 = 29_500.0;
/// How far the crust is drawn building by building; further off its map is all there is, metres.
const CRUST: f32 = 34_000.0;

/// As `Plan` in ground_city_sow.wgsl.
#[repr(C)]
#[derive(Clone, Copy, bytemuck::Pod, bytemuck::Zeroable)]
struct PlanU {
    /// From the plane of a quarter to the tangent plane, (a . (1, x, z)) / (c . (1, x, z)); w of the
    /// first: the angle of its axis.
    quarters: [[[f32; 4]; 3]; SLOTS],
    /// Where the height is taken under the eye (tangent plane), and how much over it one must be.
    foot: [f32; 4],
    /// How many squares follow; how far the crust goes, metres; how much sooner than usual the meshes
    /// grow coarse (tests: PGLOD).
    count: [f32; 4],
    /// Squares: where to stand (tangent plane), and how much is wrong with them, metres.
    spots: [[f32; 4]; SPOTS],
    /// Where those that pass from one mesh to the next go (Town::fades).
    fades: [[u32; 4]; LISTS],
    /// Its great rings and axes (plan::giants).
    giants: [[f32; 4]; plan::GIANTS],
}

struct Held {
    slot: usize,
    quarter: Quarter,
    roofs: map::Roofs,
    /// What its roofs are tinted.
    tint: [f32; 3],
}

/// The camera as `see` needs it: all in the frame of the anchor.
pub struct Look {
    pub anchor: DVec3,
    /// The frame's axes, planet-fixed.
    pub t1: DVec3,
    pub t2: DVec3,
    /// The direction under the camera, planet-fixed, and its place in the frame.
    pub dir: DVec3,
    pub eye: DVec3,
    pub right: DVec3,
    pub up: DVec3,
    pub fore: DVec3,
    /// Tangents of the half-angles.
    pub open: DVec2,
    pub sun: DVec3,
    pub altitude: f64,
    pub elevation: f64,
    /// The camera goes by roofs it was told of (Ground::stand_on): nothing to clear.
    pub told: bool,
    /// The plate whose ground is asked for: the direction of its middle, its dice.
    pub plate: Option<(DVec3, u32)>,
    /// The buildings whose ground is asked for: the same, and whether they hang over it.
    pub walls: Vec<(DVec3, u32, bool)>,
    /// The buildings stop the camera (Ground::bump): none draws aside for it.
    pub solid: bool,
}

impl Look {
    /// The view's axes, given planet-fixed, in the frame.
    pub fn framed(mut self) -> Look {
        let local = |v: DVec3| DVec3::new(v.dot(self.t1), v.dot(self.anchor), v.dot(self.t2));
        (self.right, self.up, self.fore) = (local(self.right), local(self.up), local(self.fore));
        self
    }
}

pub struct Streets {
    temper: Temper,
    radius: f64,
    held: HashMap<Number, Held>,
    giants: [[f32; 4]; plan::GIANTS],
    free: Vec<usize>,
    asked: Vec<Number>,
    /// Quarters whose plan failed: left empty rather than asked for again and again.
    failed: Vec<Number>,
    done: mpsc::Receiver<(Number, Option<Quarter>)>,
    tell: mpsc::Sender<(Number, Option<Quarter>)>,
    sites: wgpu::Buffer,
    batches: wgpu::Buffer,
    seen: wgpu::Buffer,
    plan: wgpu::Buffer,
    /// The draws of those that pass from one mesh to the next.
    pub fades: wgpu::Buffer,
    pub bg: wgpu::BindGroup,
    pub map: map::Map,
    /// How often the quarters held have changed; for which of them, which frame and where the lights were last told: one by one
    /// near by, then their sum further off.
    changes: u32,
    told: [std::cell::Cell<Option<(u32, DVec3, DVec3)>>; 2],
    /// The hue of its cold lamps.
    cold: [f32; 3],
}

/// The plan of a quarter; none if it failed (a panic is reported all the same).
fn try_plan(t: &Temper, radius: f64, n: Number) -> Option<Quarter> {
    std::panic::catch_unwind(|| plan::plan(t, radius, n)).ok()
}

impl Streets {
    pub fn layout(device: &wgpu::Device) -> wgpu::BindGroupLayout {
        let entry = |binding, ty| wgpu::BindGroupLayoutEntry { binding, visibility: wgpu::ShaderStages::COMPUTE, ty: wgpu::BindingType::Buffer { ty, has_dynamic_offset: false, min_binding_size: None }, count: None };
        let read = wgpu::BufferBindingType::Storage { read_only: true };
        device.create_bind_group_layout(&wgpu::BindGroupLayoutDescriptor { label: Some("streets"), entries: &[entry(0, read), entry(1, read), entry(2, read), entry(3, wgpu::BufferBindingType::Uniform), entry(4, wgpu::BufferBindingType::Storage { read_only: false })] })
    }

    pub fn new(device: &wgpu::Device, layout: &wgpu::BindGroupLayout, p: &Preset, radius: f64) -> Streets {
        use wgpu::BufferUsages as U;
        let buffer = |label, size: usize, usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some(label), size: size as u64, usage: usage | U::COPY_DST, mapped_at_creation: false });
        let sites = buffer("city sites", SLOTS * SITES * 16, U::STORAGE);
        let batches = buffer("city batches", SLOTS * BATCHES * size_of::<Batch>(), U::STORAGE);
        let seen = buffer("city batches in view", 65_536 * 4, U::STORAGE);
        let plan = buffer("city plan", size_of::<PlanU>(), U::UNIFORM);
        let fades = buffer("city draws in passing", LISTS * 20, U::STORAGE | U::INDIRECT);
        let entries: Vec<_> = [&sites, &batches, &seen, &plan, &fades].into_iter().enumerate().map(|(k, b)| wgpu::BindGroupEntry { binding: k as u32, resource: b.as_entire_binding() }).collect();
        let bg = device.create_bind_group(&wgpu::BindGroupDescriptor { label: Some("streets"), layout, entries: &entries });
        let (tell, done) = mpsc::channel();
        Streets { temper: Temper::of(p), radius, held: HashMap::new(), giants: plan::giants(&Temper::of(p)), free: (0..SLOTS).rev().collect(), asked: Vec::new(), failed: Vec::new(), done, tell, sites, batches, seen, plan, fades, bg, map: map::Map::new(device, p, radius), changes: 0, told: Default::default(), cold: p.city.light_cool.linear() }
    }

    /// Whether these are the streets of that world.
    pub fn serves(&self, p: &Preset, radius: f64) -> bool {
        self.temper == Temper::of(p) && self.radius == radius
    }

    fn keep(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, n: Number, mut quarter: Quarter) {
        self.asked.retain(|a| *a != n);
        if self.held.contains_key(&n) {
            return;
        }
        // (Full: the furthest from it goes.)
        if self.free.is_empty() {
            let far = self.held.iter().min_by(|a, b| a.1.quarter.at.dot(quarter.at).total_cmp(&b.1.quarter.at.dot(quarter.at))).map(|(n, _)| *n);
            self.free.extend(far.and_then(|n| self.held.remove(&n)).map(|h| h.slot));
        }
        let Some(slot) = self.free.pop() else { return };
        // (Its batches count from its own first site.)
        let batches: Vec<Batch> = quarter.batches.iter().map(|b| { let mut b = *b; if b.what[2] == 0 { b.what[0] += (slot * SITES) as u32; } b }).collect();
        queue.write_buffer(&self.sites, (slot * SITES * 16) as u64, bytemuck::cast_slice(&quarter.sites));
        queue.write_buffer(&self.batches, (slot * BATCHES * size_of::<Batch>()) as u64, bytemuck::cast_slice(&batches));
        use wgpu::util::DeviceExt;
        let roofs = std::mem::take(&mut quarter.roofs);
        let roofs = map::Roofs { count: roofs.len() as u32, buffer: device.create_buffer_init(&wgpu::util::BufferInitDescriptor { label: Some("city roofs"), contents: bytemuck::cast_slice(&roofs), usage: wgpu::BufferUsages::VERTEX }) };
        let tint = self.map.tint(plan::tint(&self.temper, self.radius, n));
        self.changes += 1;
        self.held.insert(n, Held { slot, quarter, roofs, tint });
    }

    /// Keeps the quarters round a point; `now`: all of them at once. True while there is work left.
    pub fn update(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, dir: DVec3, now: bool) -> bool {
        let sketching = self.map.update(queue, &self.temper, self.radius, dir, now);
        let mut wanted: Vec<Number> = plan::near(&self.temper, self.radius, dir, KEPT).into_iter().map(|n| n.1).collect();
        wanted.truncate(SLOTS - 6);
        // (One at a time: a quarter is most of a megabyte.)
        if let Ok((n, q)) = self.done.try_recv() {
            self.asked.retain(|a| *a != n);
            match q {
                Some(q) if wanted.contains(&n) => self.keep(device, queue, n, q),
                Some(_) => {}
                None => self.failed.push(n),
            }
        }
        let gone: Vec<Number> = self.held.iter().filter(|(_, h)| h.quarter.at.distance(dir) * self.radius > KEPT * 1.12).map(|(n, _)| *n).collect();
        for n in gone {
            self.free.extend(self.held.remove(&n).map(|h| h.slot));
        }
        let missing: Vec<Number> = wanted.into_iter().filter(|n| !self.held.contains_key(n) && !self.failed.contains(n)).collect();
        if now {
            let next = std::sync::atomic::AtomicUsize::new(0);
            let (missing, t, r) = (&missing, &self.temper, self.radius);
            let made: Vec<(Number, Option<Quarter>)> = std::thread::scope(|s| {
                let hands: Vec<_> = (0..6).map(|_| s.spawn(|| {
                    let mut made = Vec::new();
                    while let Some(&n) = missing.get(next.fetch_add(1, std::sync::atomic::Ordering::Relaxed)) {
                        made.push((n, try_plan(t, r, n)));
                    }
                    made
                })).collect();
                hands.into_iter().flat_map(|h| h.join().expect("quarter")).collect()
            });
            for (n, q) in made {
                match q {
                    Some(q) => self.keep(device, queue, n, q),
                    None => self.failed.push(n),
                }
            }
            return false;
        }
        for &n in missing.iter().filter(|n| !self.asked.contains(n)).take(HANDS.saturating_sub(self.asked.len())).collect::<Vec<_>>() {
            self.asked.push(n);
            let (t, r, tell) = (self.temper, self.radius, self.tell.clone());
            std::thread::spawn(move || {
                let _ = tell.send((n, try_plan(&t, r, n)));
            });
        }
        !missing.is_empty() || sketching
    }

    /// Keeps the map of the city around in step.
    pub fn chart(&mut self, device: &wgpu::Device, queue: &wgpu::Queue, encoder: &mut wgpu::CommandEncoder, p: &Preset, dir: DVec3) {
        let held: Vec<_> = self.held.iter().map(|(n, h)| (*n, h.quarter.at, h.quarter.x, h.quarter.z, &h.roofs)).collect();
        self.map.draw(device, queue, encoder, p, self.radius, dir, &held);
    }

    /// The quarter a direction lies in.
    fn at(&self, dir: DVec3) -> Option<&Quarter> {
        self.held.get(&plan::owner(&self.temper, self.radius, dir.normalize())).map(|h| &h.quarter)
    }

    /// Where the finest view is from the square at a direction: planet-fixed point to look at, not far
    /// off straight out of its gate.
    pub fn outlook(&self, dir: DVec3) -> Option<DVec3> {
        let q = self.at(dir)?;
        let p = q.local(dir, self.radius);
        q.places.iter().filter(|l| l.s.away(p) < 3.0).map(|l| {
            let out = [l.s.way, l.s.way.perp(), -l.s.way, -l.s.way.perp()].into_iter().max_by(|a, b| a.dot(l.stand - l.s.c).total_cmp(&b.dot(l.stand - l.s.c))).unwrap_or(l.s.way);
            let to = (l.view - l.stand).normalize_or(out);
            let turn = out.angle_to(to).clamp(-0.42, 0.42);
            q.dir(l.stand + Vec2::from_angle(turn).rotate(out) * 1000.0, self.radius)
        }).next()
    }

    /// The buildings within `reach` metres of a direction.
    pub fn rooftops(&self, town: &Town, dir: DVec3, reach: f32) -> roofs::Rooftops {
        let far = 26_000.0 + reach as f64;
        roofs::Rooftops::new(self.held.values().map(|h| &h.quarter).filter(|q| q.at.distance(dir) * self.radius < far), town.tops.clone(), dir, self.radius, reach)
    }

    /// The plates that hover within `reach` metres of a direction.
    pub fn plates(&self, town: &Town, dir: DVec3, reach: f32) -> Vec<decks::Plate> {
        let far = 26_000.0 + reach as f64;
        let near = self.held.values().map(|h| &h.quarter).filter(|q| q.at.distance(dir) * self.radius < far);
        near.flat_map(|q| q.plates(q.local(dir, self.radius), reach).map(|s| decks::Plate::new(q, s, self.radius, town.decks.clone())).collect::<Vec<_>>()).collect()
    }

    /// What one may bump into within `reach` metres of a direction.
    pub fn houses(&self, dir: DVec3, reach: f32) -> Vec<walls::House> {
        let far = 26_000.0 + reach as f64;
        self.held.values().map(|h| &h.quarter).filter(|q| q.at.distance(dir) * self.radius < far).flat_map(|q| walls::House::round(q, dir, self.radius, reach)).collect()
    }

    /// Tells the GPU what shines round a direction, in the frame of an anchor, once one has gone some way.
    pub fn light(&self, queue: &wgpu::Queue, buffer: &wgpu::Buffer, town: &Town, l: &Look) {
        let r = self.radius;
        let due = |k: usize, most: f64, step: f64| {
            let told = self.told[k].get().is_some_and(|t| t.0 == self.changes && t.1 == l.anchor && t.2.distance(l.dir) * r < step);
            if told || l.altitude > most { return false; }
            self.told[k].set(Some((self.changes, l.anchor, l.dir)));
            true
        };
        let plane = |d: DVec3| { let k = r / d.dot(l.anchor); Vec2::new((d.dot(l.t1) * k) as f32, (d.dot(l.t2) * k) as f32) };
        let near = || self.held.values().map(|h| &h.quarter).filter(|q| q.at.distance(l.dir) * r < 30_000.0);
        // (From higher up they are too small to tell apart.)
        if due(0, 400.0, 24.0) {
            queue.write_buffer(buffer, 0, bytemuck::cast_slice(&glows::near(near(), &town.glows, town.style, self.cold, l.dir, r, &plane)));
        }
        if due(1, 9_000.0, 160.0) {
            queue.write_buffer(buffer, glows::FAR_OFF, bytemuck::cast_slice(&glows::far(near(), &town.glows, town.style, l.dir, r, &plane)));
        }
    }

    /// Finds which batches are in view and tells the GPU; how many.
    pub fn see(&self, queue: &wgpu::Queue, town: &Town, l: &Look, landing: bool) -> u32 {
        let r = self.radius;
        let mut u: PlanU = bytemuck::Zeroable::zeroed();
        let tangent = |d: DVec3| { let k = r / d.dot(l.anchor); [(d.dot(l.t1) * k) as f32, (d.dot(l.t2) * k) as f32] };
        // What is under the eye: a square, or roofs to clear.
        let [x, z] = tangent(l.dir);
        // (And the floor of the city about here.)
        let floor = (l.elevation as f32 - DECK).max(0.0);
        let mut foot = [x, z, DECK, floor];
        if let Some(q) = self.at(l.dir).filter(|_| !l.told) {
            let p = q.local(l.dir, r);
            let spare = (l.altitude as f32 - 6.0).max(0.0);
            for (s, tall, kind) in q.round(p, (l.altitude * 0.5).clamp(0.8, 30.0) as f32) {
                if tall > 160.0 || is_small(kind as usize) {
                    continue;
                }
                // (Squares a few metres lower or higher than the deck are walked on as they are.)
                let own = kind == 20 && s.away(p) <= 0.0;
                let over = if own { tall + (DECK - tall) * (spare / 30.0).min(1.0) } else { (tall - spare).max(DECK) };
                if own { foot[2] = foot[2].min(over); }
                if over > foot[2] || (kind == 20 && s.away(p) <= 0.0 && foot[2] <= DECK) {
                    let [x, z] = tangent(q.dir(s.c, r));
                    foot = [x, z, over, floor];
                }
            }
        }
        u.foot = foot;
        u.giants = self.giants;
        // The squares to land on.
        let mut spots: Vec<[f32; 4]> = Vec::new();
        if landing {
            for h in self.held.values().filter(|h| h.quarter.at.distance(l.dir) * r < 24_000.0) {
                for s in &h.quarter.places {
                    let d = h.quarter.dir(s.stand, r);
                    let away = d.distance(l.dir) * r;
                    if away < 9_000.0 {
                        let [x, z] = tangent(d);
                        spots.push([x, z, (away * 0.35) as f32 + 9_000.0 * (1.15 - s.fine), 0.0]);
                    }
                }
            }
            spots.sort_by(|a, b| a[2].total_cmp(&b[2]));
            spots.truncate(SPOTS - 1 - ASKED);
        }
        u.count = [spots.len() as f32, CRUST, std::env::var("PGLOD").ok().and_then(|v| v.parse().ok()).unwrap_or(1.0), l.solid as u32 as f32];
        u.spots[..spots.len()].copy_from_slice(&spots);
        // (The last one is no square: the plate one asks about.)
        if let Some((d, own)) = l.plate {
            let [x, z] = tangent(d);
            u.spots[SPOTS - 1] = [x, z, own as f32, 1.0];
        }
        for (k, &(d, own, hangs)) in l.walls.iter().take(ASKED).enumerate() {
            let [x, z] = tangent(d);
            u.spots[SPOTS - 1 - ASKED + k] = [x, z, own as f32, if hangs { 2.0 } else { 1.0 }];
        }
        u.fades.copy_from_slice(&town.fades);
        queue.write_buffer(&self.fades, 0, bytemuck::cast_slice(&town.draws(false)));
        // The batches: each a ball, and the shadow it throws.
        let mut seen: Vec<(f32, u32)> = Vec::new();
        let local = |v: DVec3| DVec3::new(v.dot(l.t1), v.dot(l.anchor), v.dot(l.t2));
        let planes = [l.fore * l.open.x + l.right, l.fore * l.open.x - l.right, l.fore * l.open.y + l.up, l.fore * l.open.y - l.up].map(|n| n.normalize().as_vec3());
        let sun = l.sun.as_vec3();
        let throw = if l.sun.y > 0.03 { (1.0 / l.sun.y as f32).min(14.0) } else { 0.0 };
        for h in self.held.values() {
            let q = &h.quarter;
            let (x, z) = (local(q.x), local(q.z));
            let line = |t: DVec3| [(q.at.dot(t) * r) as f32, q.x.dot(t) as f32, q.z.dot(t) as f32, 0.0];
            let c = [q.at.dot(l.anchor) as f32, (q.x.dot(l.anchor) / r) as f32, (q.z.dot(l.anchor) / r) as f32, 0.0];
            u.quarters[h.slot] = [line(l.t1), line(l.t2), c];
            u.quarters[h.slot][0][3] = x.z.atan2(x.x) as f32;
            // (Its tint, three numbers in two: `tint_of` in ground_city_sow.wgsl.)
            u.quarters[h.slot][1][3] = (h.tint[0] * 1000.0).floor() + (h.tint[1] * 0.5).min(0.999);
            u.quarters[h.slot][2][3] = h.tint[2];
            let middle = local(q.at - l.anchor) * r + local(q.at) * l.elevation - l.eye;
            let hidden = |o: glam::Vec3, reach: f32, tall: f32| {
                let far = o - sun * (tall * throw);
                planes.iter().any(|n| n.dot(o) < -reach && n.dot(far) < -reach)
            };
            let (o, x, z) = (middle.as_vec3(), x.as_vec3(), z.as_vec3());
            if hidden(o, 20_000.0, 2_500.0) {
                continue;
            }
            for (k, b) in q.batches.iter().enumerate() {
                let p = o + x * b.at[0] + z * b.at[1];
                let away = Vec2::new(p.x, p.z).length() - b.at[2];
                // (What smokes is there as long as its plume may be in view: `lane` tells how far that goes.)
                if away > (b.what[3] & 0xffff) as f32 * 2.0 || hidden(p, b.at[2] + b.at[3] + 40.0 + if b.what[2] == 0 { b.lane[0] } else { 0.0 }, b.at[3]) {
                    continue;
                }
                seen.push((away, (h.slot * BATCHES + k) as u32));
            }
        }
        // (The nearest first: the lists are short of room for the last, if for any.)
        seen.sort_unstable_by(|a, b| a.0.total_cmp(&b.0));
        seen.truncate(65_535);
        let list: Vec<u32> = seen.iter().map(|s| s.1).collect();
        queue.write_buffer(&self.plan, 0, bytemuck::bytes_of(&u));
        if !list.is_empty() {
            queue.write_buffer(&self.seen, 0, bytemuck::cast_slice(&list));
        }
        list.len() as u32
    }
}
