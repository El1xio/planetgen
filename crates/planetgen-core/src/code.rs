//! Exact planet codes: `ARC-SEED` recreates the generated planet, and an optional `.PAYLOAD`
//! carries every setting changed since, so the code alone recreates the planet as it is now.
//!
//! The payload lists the settings that differ from the planet generated from `ARC-SEED`, each
//! with its exact value (an f32 for numbers, three bytes for a colour, one for a switch), in
//! base64url. Since version 4 a setting is named by a hash of its path in the preset's JSON
//! (`/terrain/plates`) plus its type, not by its rank among the settings: adding settings to
//! planetgen no longer breaks the codes already shared, and a code naming a setting this
//! version does not know is still read (that setting is skipped).

use serde_json::Value;

use crate::preset::Preset;
use crate::random::parse_code;

/// Payload format: 4 names settings by path hash. 3 (by rank, fragile) is still read.
const VERSION: u8 = 4;
const LEGACY: u8 = 3;

/// Types of the values in a payload, with their size in bytes.
const T_NUM: u32 = 0;
const T_BOOL: u32 = 1;
const T_COLOR: u32 = 2;
fn type_len(t: u32) -> Option<usize> {
    match t {
        T_NUM => Some(4),
        T_BOOL => Some(1),
        T_COLOR => Some(3),
        _ => None,
    }
}

/// 22-bit name of a setting: FNV-1a of its JSON path.
fn path_id(path: &str) -> u32 {
    let mut h: u32 = 0x811c_9dc5;
    for b in path.bytes() {
        h ^= b as u32;
        h = h.wrapping_mul(0x0100_0193);
    }
    (h ^ (h >> 22)) & 0x3f_ffff
}

/// The 3-byte header of a setting in the payload: its name and its type.
fn header(id: u32, t: u32) -> [u8; 3] {
    let v = id << 2 | t;
    [(v >> 16) as u8, (v >> 8) as u8, v as u8]
}

/// Fields the code itself carries, or that do not change the planet.
const SKIP: [&str; 4] = ["format", "name", "code", "seed"];

/// The leaves of a preset's JSON, in a fixed order (keys sorted, arrays in order).
fn leaves(v: &Value) -> Vec<(String, Value)> {
    fn walk(v: &Value, path: String, out: &mut Vec<(String, Value)>) {
        match v {
            Value::Object(m) => {
                let mut keys: Vec<&String> = m.keys().collect();
                keys.sort();
                for k in keys {
                    if path.is_empty() && SKIP.contains(&k.as_str()) {
                        continue;
                    }
                    walk(&m[k], format!("{path}/{k}"), out);
                }
            }
            Value::Array(a) => {
                for (i, x) in a.iter().enumerate() {
                    walk(x, format!("{path}/{i}"), out);
                }
            }
            _ => out.push((path, v.clone())),
        }
    }
    let mut out = Vec::new();
    walk(v, String::new(), &mut out);
    out
}

impl Preset {
    /// The code that recreates this planet exactly as it is: `ARC-SEED` while it is as
    /// generated, `ARC-SEED.PAYLOAD` once settings have been changed. Empty for hand-made
    /// presets, which have no code to start from.
    pub fn exact_code(&self) -> String {
        let Ok((arch, seed)) = parse_code(&self.code) else { return String::new() };
        let base_code = crate::random::planet_code(arch, seed);
        let base = Preset::generate(arch, seed);
        let (Ok(a), Ok(b)) = (serde_json::to_value(&base), serde_json::to_value(self)) else {
            return base_code;
        };
        let (la, lb) = (leaves(&a), leaves(&b));
        let mut bytes = vec![VERSION];
        for ((pa, va), (pb, vb)) in la.iter().zip(lb.iter()) {
            if pa != pb || va == vb {
                continue;
            }
            let (t, encoded) = match (va, vb) {
                (Value::Number(_), Value::Number(n)) => (T_NUM, (n.as_f64().unwrap_or(0.0) as f32).to_le_bytes().to_vec()),
                (Value::Bool(_), Value::Bool(x)) => (T_BOOL, vec![*x as u8]),
                (Value::String(_), Value::String(s)) if s.len() == 7 && s.starts_with('#') => {
                    match u32::from_str_radix(&s[1..], 16) {
                        Ok(c) => (T_COLOR, c.to_be_bytes()[1..].to_vec()),
                        Err(_) => continue,
                    }
                }
                _ => continue,
            };
            bytes.extend(header(path_id(pb), t));
            bytes.extend(encoded);
        }
        if bytes.len() == 1 {
            return base_code;
        }
        format!("{base_code}.{}", base64url(&bytes))
    }

    /// Applies the payload of an exact code (the part after the '.') to a generated preset.
    pub(crate) fn apply_payload(&mut self, payload: &str) -> anyhow::Result<()> {
        let bytes = unbase64url(payload).ok_or_else(|| anyhow::anyhow!("code invalide : réglages illisibles"))?;
        let version = *bytes.first().ok_or_else(|| anyhow::anyhow!("code invalide"))?;
        anyhow::ensure!(version == VERSION || version == LEGACY, "code d'une version plus récente de planetgen");
        let mut value = serde_json::to_value(&*self)?;
        let paths: Vec<(String, Value)> = leaves(&value);
        // Settings younger than version 3 have no rank there.
        let ranked: Vec<&(String, Value)> = paths.iter().filter(|(p, _)| p != "/terrain/simulation" && p != "/terrain/faults").collect();
        let take = |at: &mut usize, n: usize| -> anyhow::Result<Vec<u8>> {
            let s = bytes.get(*at..*at + n).ok_or_else(|| anyhow::anyhow!("code tronqué"))?;
            *at += n;
            Ok(s.to_vec())
        };
        let decode = |old: &Value, raw: &[u8]| -> Option<Value> {
            Some(match old {
                Value::Number(n) if raw.len() == 4 => {
                    let x = f32::from_le_bytes(raw.try_into().ok()?);
                    if n.is_f64() { Value::from(x as f64) } else { Value::from(x.round().max(0.0) as u64) }
                }
                Value::Bool(_) if raw.len() == 1 => Value::Bool(raw[0] != 0),
                // A setting that was a number and became a switch (tidal locking).
                Value::Bool(_) if raw.len() == 4 => Value::Bool(f32::from_le_bytes(raw.try_into().ok()?) > 0.5),
                Value::String(_) if raw.len() == 3 => Value::String(format!("#{:02x}{:02x}{:02x}", raw[0], raw[1], raw[2])),
                _ => return None,
            })
        };
        let mut at = 1;
        while at < bytes.len() {
            if version == LEGACY {
                // By rank among the settings of the version that made the code.
                let i = read_varint(&bytes, &mut at).ok_or_else(|| anyhow::anyhow!("code tronqué"))? as usize;
                let (path, old) = ranked.get(i).ok_or_else(|| anyhow::anyhow!("code invalide : réglage inconnu"))?;
                let n = match old {
                    Value::Number(_) => 4,
                    Value::Bool(_) => 1,
                    Value::String(_) => 3,
                    _ => anyhow::bail!("code invalide"),
                };
                let raw = take(&mut at, n)?;
                let new = decode(old, &raw).ok_or_else(|| anyhow::anyhow!("code invalide"))?;
                if let Some(slot) = value.pointer_mut(path) {
                    *slot = new;
                }
            } else {
                let h = take(&mut at, 3)?;
                let v = (h[0] as u32) << 16 | (h[1] as u32) << 8 | h[2] as u32;
                let (id, t) = (v >> 2, v & 3);
                let n = type_len(t).ok_or_else(|| anyhow::anyhow!("code invalide"))?;
                let raw = take(&mut at, n)?;
                // A setting this version does not know (or no longer has) is skipped.
                if let Some((path, old)) = paths.iter().find(|(p, _)| path_id(p) == id) {
                    if let Some(new) = decode(old, &raw) {
                        if let Some(slot) = value.pointer_mut(path) {
                            *slot = new;
                        }
                    }
                }
            }
        }
        let (code, seed, name) = (self.code.clone(), self.seed, self.name.clone());
        *self = serde_json::from_value(value)?;
        (self.code, self.seed, self.name) = (code, seed, name);
        Ok(())
    }
}

fn read_varint(b: &[u8], at: &mut usize) -> Option<u32> {
    let mut v = 0u32;
    for shift in (0..35).step_by(7) {
        let x = *b.get(*at)?;
        *at += 1;
        v |= ((x & 0x7f) as u32) << shift;
        if x & 0x80 == 0 {
            return Some(v);
        }
    }
    None
}

const B64: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";

fn base64url(b: &[u8]) -> String {
    let mut s = String::new();
    for c in b.chunks(3) {
        let n = (c[0] as u32) << 16 | (*c.get(1).unwrap_or(&0) as u32) << 8 | *c.get(2).unwrap_or(&0) as u32;
        for k in 0..=c.len() {
            s.push(B64[(n >> (18 - 6 * k)) as usize & 63] as char);
        }
    }
    s
}

fn unbase64url(s: &str) -> Option<Vec<u8>> {
    let vals: Vec<u32> = s.trim().bytes().map(|c| B64.iter().position(|&x| x == c).map(|p| p as u32)).collect::<Option<_>>()?;
    let mut out = Vec::new();
    for c in vals.chunks(4) {
        if c.len() < 2 {
            return None;
        }
        let n = c.iter().enumerate().fold(0u32, |n, (k, v)| n | v << (18 - 6 * k));
        for k in 0..c.len() - 1 {
            out.push((n >> (16 - 8 * k)) as u8);
        }
    }
    Some(out)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::random::ARCHETYPES;

    #[test]
    fn base64_round_trip() {
        for n in 0..20 {
            let b: Vec<u8> = (0..n).map(|i| (i * 37 + 11) as u8).collect();
            assert_eq!(unbase64url(&base64url(&b)).unwrap(), b);
        }
    }

    #[test]
    fn setting_names_are_unique() {
        let p = Preset::generate(&ARCHETYPES[0], 1);
        let v = serde_json::to_value(&p).unwrap();
        let mut ids: Vec<u32> = leaves(&v).iter().map(|(p, _)| path_id(p)).collect();
        let n = ids.len();
        ids.sort_unstable();
        ids.dedup();
        assert_eq!(ids.len(), n, "two settings share a name in exact codes");
    }

    #[test]
    fn unknown_settings_are_skipped() {
        // A code from a future version that names a setting this one does not have.
        let mut p = Preset::generate(&ARCHETYPES[3], 0x77);
        p.terrain.octaves = 4;
        let code = p.exact_code();
        let (base, payload) = code.split_once('.').unwrap();
        let mut bytes = unbase64url(payload).unwrap();
        bytes.extend(header(path_id("/future/setting"), T_NUM));
        bytes.extend(1.5f32.to_le_bytes());
        let q = Preset::from_code(&format!("{base}.{}", base64url(&bytes))).unwrap();
        assert_eq!(q.terrain.octaves, 4);
    }

    #[test]
    fn version_3_codes_still_work() {
        // Version 3 named a setting by its rank among the leaves.
        let p = Preset::generate(&ARCHETYPES[2], 0x42);
        let v = serde_json::to_value(&p).unwrap();
        let i = leaves(&v).iter().filter(|(path, _)| path != "/terrain/faults").position(|(path, _)| path == "/terrain/octaves").unwrap();
        let mut bytes = vec![LEGACY];
        let mut x = i as u32;
        loop {
            let b = (x & 0x7f) as u8;
            x >>= 7;
            if x == 0 {
                bytes.push(b);
                break;
            }
            bytes.push(b | 0x80);
        }
        bytes.extend(5.0f32.to_le_bytes());
        let q = Preset::from_code(&format!("{}.{}", p.code, base64url(&bytes))).unwrap();
        assert_eq!(q.terrain.octaves, 5);
    }

    #[test]
    fn codes_only_simulate_the_relief_when_they_say_so() {
        for arch in ARCHETYPES.iter() {
            let p = Preset::generate(arch, 0x1234);
            assert_eq!(p.simulation(), 0.0, "{}", p.code);
            let q = p.clone().simulated();
            assert_eq!(q.exact_code() == p.code, !p.can_simulate());
            assert_eq!(Preset::from_code(&q.exact_code()).unwrap().simulation(), q.simulation());
        }
    }

    #[test]
    fn codes_only_cut_faults_when_they_say_so() {
        for arch in ARCHETYPES.iter() {
            let p = Preset::generate(arch, 0x1234);
            assert!(!p.faults(), "{}", p.code);
            let q = p.clone().simulated().faulted();
            assert_eq!(q.faults(), p.can_simulate());
            assert_eq!(Preset::from_code(&q.exact_code()).unwrap().to_json(), q.to_json());
        }
        // A preset saved before the setting existed.
        let old = r#"{ "seed": 7, "terrain": { "fractures": 0.8, "canyons": 0.5 } }"#;
        assert!(!Preset::from_json(old).unwrap().faults());
    }

    #[test]
    fn unchanged_planet_has_the_short_code() {
        let p = Preset::generate(&ARCHETYPES[8], 0x1234);
        assert_eq!(p.exact_code(), p.code);
    }

    #[test]
    fn exact_code_recreates_the_edited_planet() {
        for (k, arch) in ARCHETYPES.iter().enumerate().step_by(5) {
            let mut p = Preset::generate(arch, 0xbeef + k as u32);
            p.gas.storms = 0.123_456_7;
            p.gas.enabled = !p.gas.enabled;
            p.terrain.octaves = 3;
            p.rings.color = crate::Rgb::hex(0x12ab34);
            p.atmosphere.scattering[1] = 1.111;
            p.reroll_colors(crate::ColorPart::All, 99);
            let code = p.exact_code();
            assert!(code.contains('.'), "{code}");
            let q = Preset::from_code(&code).unwrap();
            assert_eq!(q.to_json(), p.to_json(), "{code}");
            assert_eq!(q.exact_code(), code);
        }
    }
}
