// ---------------------------------------------------------------- what is set by hand (touches.rs)
// For each kind of object and each of its matters: luminance, light by night, colour, warmth. Where nothing is set the
// colours go through untouched, to the bit.

@group(1) @binding(16) var<storage, read> hands: array<vec4f>;

const HAND_KINDS: i32 = 176;
const HAND_ROWS: i32 = 96;
const HAND_LAND: i32 = 150;
const HAND_TOWER_LAMPS: i32 = 151;
const HAND_PLANTS: i32 = 160;
const HAND_BULBS: i32 = 64;

fn hand_at(kind: i32, row: i32) -> vec4f { return hands[clamp(kind, 0, HAND_KINDS - 1) * HAND_ROWS + clamp(row, 0, HAND_ROWS - 1)]; }

// The row of a matter. (The lamps of the streets and shops by their tint.)
fn hand_row(part: vec2f) -> i32 {
    let row = i32(part.x + 0.5);
    if (row == 54) { return HAND_BULBS + i32((u32(part.y + 0.5) >> 18u) & 31u); }
    return row;
}

// What is under the pointer: its kind and its matter in one number (0: nothing), how far, m, and where it stands.
fn told(kind: i32, row: i32, away: f32, home: vec2f) -> vec4f { return vec4f(f32(kind * HAND_ROWS + row + 1), away, home); }

fn by_hand(c: vec3f, h: vec4f) -> vec3f {
    if (h.x == 1.0 && h.z == 1.0 && h.w == 0.0) { return c; }
    let grey = vec3f(dot(c, vec3f(0.2126, 0.7152, 0.0722)));
    // (Warmer or colder, it gives as much light.)
    let tint = exp2(vec3f(0.6, 0.0, -0.6) * h.w);
    return max(mix(grey, c, h.z), vec3f(0.0)) * tint / dot(tint, vec3f(0.2126, 0.7152, 0.0722)) * h.x;
}
