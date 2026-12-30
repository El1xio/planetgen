//! planetgen-core: procedural planet generation on the GPU, without any window.
//!
//! A [`Preset`] fully describes a planet. A [`Generator`] turns it into data fields on a
//! cube-sphere ([`PlanetTextures`]) that render layers, exporters or other apps can consume.

mod climate;
mod code;
mod collection;
mod conveyor;
mod generate;
mod geology;
mod gpu;
mod par;
mod preset;
mod physics;
mod random;
mod rivers;
pub mod pipelines;
pub mod streams;
pub mod system;
pub mod tectonics;
pub mod turns;
mod weather;
mod map;

pub use collection::{COLLECTION_FILE, Collection, Specimen};
pub use conveyor::{CONVEYOR_GRID, CONVEYOR_LAYERS, Conveyor, Seas};
pub use generate::{Generator, PatchJob, PatchSpec, PatchTextures, PlanetTextures};
pub use map::{MapImage, MapMaker, MapMode, MapStats, Projection};
pub use physics::{EARTH_MASS_KG, EARTH_RADIUS_KM, Facts, JUPITER_MASS_KG, JUPITER_RADIUS_KM, SUN_MASS_KG, SUN_RADIUS_KM, facts, kelvin};
pub use physics::kind_of as physics_kind;
pub use gpu::{Gpu, memory_report, read_buffer, read_texture, unchecked};
pub use system::{AU_KM, BeltKind, Belt, Body, BodyInfo, LIGHT_YEAR_KM, Layout, Orbit, Role, StarInfo, StarSystem, SYSTEM_LIGHT, Zone, light_color, role_label, star_intensity, Spin};
pub use preset::*;
pub use rivers::cell_dir;
pub use random::{ARCHETYPES, Archetype, BodyClass, ColorPart, Style, body_class, parse_code, planet_code, styles};

/// Simplex noise, fBm and cube-face helpers in WGSL, shared with render layers.
pub const NOISE_WGSL: &str = include_str!("shaders/noise.wgsl");
