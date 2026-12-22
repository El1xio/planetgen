// The worlds of one flora seen from close by (Preset::biota): patterns of the ground too fine
// for the generated fields. Appended to ground.wgsl; G.flora.x is 0 on every other world.

const RETINAL: i32 = 1;
const WOODED: i32 = 2;
const LAKES: i32 = 3;
const MILD: i32 = 4;
const FUNGAL: i32 = 5;
const SAKURA: i32 = 6;
const MOSSY: i32 = 7;
const MARSH: i32 = 8;
const CAROTENE: i32 = 9;
const GIANT: i32 = 10;
const PETRIFIED: i32 = 11;

fn biota() -> i32 { return i32(G.flora.x + 0.5); }

// Winding lines, the zeros of a noise of wavelength lam: 1 on the line, 0 at `w` from it.
fn line_at(p: vec3f, lam: f32, w: f32) -> f32 {
    return 1.0 - smoothstep(w * 0.55, w, abs(wave_at(p, lam).x));
}

// The smallest vessels, too thin for the fields: rows of trees.
fn capillaries(p: vec3f) -> f32 {
    let q = p + 40.0 * wave_at(p + 90.0, 256.0).yzw * vec3f(0.6);
    return max(line_at(q, 1024.0, 0.035), max(line_at(q + 311.0, 512.0, 0.05) * smoothstep(-0.25, 0.1, wave_at(p + 77.0, 2048.0).x), line_at(q + 57.0, 256.0, 0.055) * smoothstep(-0.05, 0.2, wave_at(p + 33.0, 1024.0).x)));
}

// Fungal colonies growing outwards as rings, one or none to a cell. x: ring, y: inside it.
fn colony(p: vec3f, cell: f32) -> vec2f {
    let q = p / cell;
    let c = floor(q);
    let n = i32(NOISE_PERIOD / cell);
    let h = hash_u(vec3<i32>(c), n);
    let k = hash_u(vec3<i32>(c) + vec3<i32>(17, 5, 29), n);
    if (k.x < -0.1) { return vec2f(0.0); }
    let f = q - c - 0.5 - h * 0.13;
    let r = 0.2 + 0.07 * k.y;
    let l = length(f) + 0.035 * wave_at(p, cell / 8.0).x;
    return vec2f(1.0 - smoothstep(0.012, 0.03, abs(l - r)), smoothstep(r, r * 0.8, l));
}

fn colonies(p: vec3f) -> vec2f {
    let a = colony(p, 512.0);
    let b = colony(p + vec3f(71.0, 133.0, 29.0), 256.0);
    let c = colony(p + vec3f(19.0, 47.0, 83.0), 128.0);
    return max(a, max(b, c));
}

// Water lies flat, in its own hollow: no fine relief on it.
fn settle(h: f32, water: f32) -> f32 { return mix(h, min(h * 0.1, 0.0) - 0.6, smoothstep(0.25, 0.6, water)); }

struct Floor { alb: vec3f, g: vec2f }

// The ground between the plants: `alb` as the fields have it, at the lattice point p, `h`
// metres above the sea; `fp` the size of a pixel, metres. Returns a slope of its own too.
fn mono_floor(b: i32, alb0: vec3f, p: vec3f, h: f32, soil: Soil, mott: f32, fp: f32) -> Floor {
    var alb = alb0;
    var g = vec3f(0.0);
    let f32m = smoothstep(1.5, 4.0, 32.0 / fp);
    let f8 = smoothstep(1.5, 4.0, 8.0 / fp);
    let f2 = smoothstep(1.5, 4.0, 2.0 / fp);
    let a = wave_at(p + 19.0, 128.0).x + 0.5 * wave_at(p + 7.0, 32.0).x * f32m + 0.3 * wave_at(p + 3.0, 8.0).x * f8;
    let c = wave_at(p + 211.0, 64.0).x * f32m + 0.6 * wave_at(p + 101.0, 16.0).x * f8 + 0.35 * wave_at(p + 51.0, 4.0).x * f2;
    let l = dot(alb, vec3f(0.2126, 0.7152, 0.0722));
    switch (b) {
        case RETINAL: {
            // Roots run in the soil as the vessels do above it.
            let v = capillaries(p) * f32m;
            let root = max(line_at(p, 64.0, 0.05) * f32m, line_at(p + 9.0, 16.0, 0.06) * f8);
            alb = mix(alb, G.wood.rgb * 0.75, v * 0.6);
            alb = mix(alb, G.wood.rgb * 0.9, root * 0.45);
            alb *= 1.0 + 0.3 * c;
        }
        case WOODED, GIANT: {
            // Ferns, moss and dead leaves.
            alb = mix(alb, vec3f(0.095, 0.062, 0.032), smoothstep(0.05, 0.4, c) * 0.6);
            alb = mix(alb, vec3f(0.06, 0.10, 0.025), smoothstep(0.0, 0.35, -a) * 0.5);
        }
        case LAKES: {
            // Hummocks of peat moss between the sedges, red where it is wettest.
            let wet = smoothstep(0.02, 0.35, soil.mat.x);
            alb = mix(alb, vec3f(0.19, 0.065, 0.035), smoothstep(0.1, 0.4, c + 0.4 * wet) * 0.55);
            alb = mix(alb, vec3f(0.27, 0.23, 0.12), smoothstep(0.08, 0.4, a) * 0.45);
            alb = mix(alb, vec3f(0.05, 0.04, 0.03), wet * 0.6);
            let n = wave_at(p + 5.0, 8.0);
            g += n.yzw * 0.35 * f8;
        }
        case MILD: {
            // Drifts of flowers in the grass.
            let d1 = smoothstep(0.12, 0.34, a) * (0.55 + 0.45 * smoothstep(-0.1, 0.3, c));
            let d2 = smoothstep(0.14, 0.36, -a + 0.3 * c);
            alb = mix(alb, vec3f(0.60, 0.47, 0.13), d1 * 0.5);
            alb = mix(alb, vec3f(0.34, 0.22, 0.44), d2 * 0.42);
            alb = mix(alb, vec3f(0.70, 0.66, 0.56), smoothstep(0.3, 0.5, c) * 0.5);
        }
        case FUNGAL: {
            // Threads spread over the mat; spent ground inside the rings, fresh growth on them.
            let k = colonies(p);
            let web = max(line_at(p, 128.0, 0.03) * f32m, max(line_at(p + 13.0, 32.0, 0.05) * f8, line_at(p + 31.0, 8.0, 0.08) * f2 * 0.7));
            alb = mix(alb, vec3f(0.20, 0.13, 0.13), smoothstep(0.0, 0.45, -a) * 0.55);
            alb = mix(alb, alb * vec3f(0.62, 0.55, 0.55), k.y * 0.6);
            alb = mix(alb, vec3f(0.72, 0.66, 0.60), max(web * 0.6, k.x * 0.75));
        }
        case SAKURA: {
            // Petals, blown into drifts, over the grass.
            let grass = vec3f(0.105, 0.145, 0.05);
            let petals = smoothstep(-0.18, 0.3, a + 0.5 * c);
            alb = mix(mix(alb, grass, 0.72), mix(alb, G.dry.rgb, 0.5) * 1.05, petals * 0.8);
            alb = mix(alb, vec3f(0.78, 0.60, 0.62), smoothstep(0.22, 0.5, c) * 0.45);
        }
        case MOSSY: {
            // Cushions grown into one another, down to the size of a fist.
            var lam = 32.0;
            var dark = 0.0;
            for (var i = 0; i < 4; i++) {
                let v = smoothstep(2.0, 5.0, lam / fp);
                if (v <= 0.0) { break; }
                let n = wave_at(p + f32(i) * 37.0, lam);
                let s = sqrt(n.x * n.x + 0.0025);
                // Round tops, creases between.
                g += n.yzw * (n.x / s) * 0.42 * v;
                dark = max(dark, (1.0 - smoothstep(0.0, 0.13, abs(n.x))) * v * (0.75 - 0.1 * f32(i)));
                lam *= 0.25;
            }
            alb = mix(alb, alb * vec3f(0.55, 0.75, 0.4), smoothstep(0.0, 0.35, a));
            alb = mix(alb, vec3f(0.22, 0.10, 0.04), smoothstep(0.26, 0.5, -a + 0.35 * c) * 0.6);
            alb = mix(alb, vec3f(0.36, 0.40, 0.27), smoothstep(0.28, 0.5, c) * 0.5);
            alb *= 1.0 - 0.62 * dark;
        }
        case MARSH: {
            // Black mud, floating green, flattened reeds.
            let wet = smoothstep(0.0, 0.3, soil.mat.x);
            alb = mix(alb, vec3f(0.19, 0.155, 0.08), smoothstep(0.02, 0.35, a) * 0.55);
            alb = mix(alb, vec3f(0.035, 0.03, 0.02), max(smoothstep(0.1, 0.4, -c), wet * 0.8) * 0.7);
            alb = mix(alb, vec3f(0.09, 0.14, 0.03), smoothstep(0.16, 0.4, c) * 0.5);
        }
        case CAROTENE: {
            // Fallen leaves of every colour.
            alb = mix(alb, vec3f(0.40, 0.19, 0.04), smoothstep(-0.02, 0.3, c) * 0.55);
            alb = mix(alb, vec3f(0.23, 0.055, 0.02), smoothstep(0.1, 0.4, a) * 0.5);
            alb = mix(alb, vec3f(0.13, 0.115, 0.04), smoothstep(0.1, 0.4, -a + 0.3 * c) * 0.55);
        }
        case PETRIFIED: {
            // Beds of ash and clay, each with its mineral, worn into steps; chips of stone wood.
            let z = h * 0.055 + wave_at(p, 512.0).x * 2.2 + wave_at(p + 5.0, 64.0).x * 0.35 * f32m;
            let t = fract(z * 0.5);
            let k1 = smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(0.22, 0.32, t));
            let k2 = smoothstep(0.38, 0.45, t) * (1.0 - smoothstep(0.5, 0.6, t));
            let k3 = smoothstep(0.7, 0.8, t) * (1.0 - smoothstep(0.86, 0.95, t));
            alb = mix(alb, vec3f(0.40, 0.19, 0.075), k1 * 0.55);
            alb = mix(alb, vec3f(0.29, 0.07, 0.035), k2 * 0.6);
            alb = mix(alb, vec3f(0.22, 0.16, 0.22), k3 * 0.55);
            let chip = smoothstep(0.3, 0.42, c) * f8;
            alb = mix(alb, mix(vec3f(0.33, 0.09, 0.05), vec3f(0.55, 0.44, 0.30), smoothstep(-0.2, 0.2, a)), chip * 0.65);
        }
        default: {}
    }
    // Pale grounds would dazzle at noon.
    if (b == FUNGAL || b == PETRIFIED || b == MOSSY) { alb *= 0.74; }
    // As much light as the fields give the place, seen from above.
    let to = max(dot(alb, vec3f(0.2126, 0.7152, 0.0722)), 1e-4);
    alb *= mix(1.0, clamp(l / to, 0.6, 1.6), 0.45);
    return Floor(alb, vec2f(dot(g, G.t1.xyz), dot(g, G.t2.xyz)));
}
