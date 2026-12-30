// World maps of a generated planet: the cube-sphere fields resampled onto a Mercator or
// equirectangular grid, as a satellite view, a relief map or a plate map. Rendered by tiles.

struct MapU {
    // tile width, tile height, tile x0, tile y0 (pixels)
    a: vec4f,
    // full width, full height, projection (0 Mercator, 1 equirectangular), mode (0 satellite, 1 relief, 2 plates)
    b: vec4f,
    // sea level, graticule, Mercator y extent, face resolution
    c: vec4f,
    // relief shading scale, has sea, lava emission, city world (no plate motion stored)
    d: vec4f,
}

@group(0) @binding(0) var<uniform> m: MapU;
@group(0) @binding(1) var albedo_tex: texture_cube<f32>;
@group(0) @binding(2) var material_tex: texture_cube<f32>;
@group(0) @binding(3) var height_tex: texture_cube<f32>;
@group(0) @binding(4) var lin: sampler;
@group(0) @binding(5) var near: sampler;
@group(0) @binding(6) var out_img: texture_storage_2d<OUT_FORMAT, write>;

const PI: f32 = 3.14159265;

fn lat_lon(px: vec2f, w: f32, h: f32, proj: f32) -> vec2f {
    let lon = (px.x / w - 0.5) * 2.0 * PI;
    var lat: f32;
    if (proj < 0.5) {
        let ym = (0.5 - px.y / h) * 2.0 * m.c.z;
        lat = 2.0 * atan(exp(ym)) - 0.5 * PI;
    } else {
        lat = (0.5 - px.y / h) * PI;
    }
    return vec2f(lat, lon);
}

fn sphere(ll: vec2f) -> vec3f {
    return vec3f(cos(ll.x) * sin(ll.y), sin(ll.x), cos(ll.x) * cos(ll.y));
}

fn height_at(d: vec3f) -> f32 {
    return textureSampleLevel(height_tex, near, d, 0.0).r;
}

fn plate_at(d: vec3f) -> f32 {
    return textureSampleLevel(material_tex, near, d, 0.0).b;
}

fn to_srgb(c: vec3f) -> vec3f {
    let x = clamp(c, vec3f(0.0), vec3f(1.0));
    return select(1.055 * pow(x, vec3f(1.0 / 2.4)) - 0.055, x * 12.92, x <= vec3f(0.0031308));
}

fn srgb(c: vec3f) -> vec3f {
    return pow(c, vec3f(2.2));
}

fn hash11(x: f32) -> f32 {
    return fract(sin(x * 127.1 + 31.7) * 43758.5453);
}

// Hypsometric tints: sea from pale shelves to deep blue, land from green lowlands through
// ochre and brown to grey rock and white summits.
fn relief_color(e: f32, sea: bool) -> vec3f {
    if (sea) {
        let t = smoothstep(0.0, 0.3, -e);
        return srgb(mix(vec3f(0.62, 0.8, 0.92), vec3f(0.06, 0.16, 0.38), sqrt(t)));
    }
    var c = mix(vec3f(0.36, 0.56, 0.32), vec3f(0.62, 0.7, 0.42), smoothstep(0.0, 0.05, e));
    c = mix(c, vec3f(0.84, 0.76, 0.5), smoothstep(0.05, 0.12, e));
    c = mix(c, vec3f(0.62, 0.46, 0.32), smoothstep(0.12, 0.22, e));
    c = mix(c, vec3f(0.56, 0.52, 0.5), smoothstep(0.22, 0.34, e));
    c = mix(c, vec3f(0.96, 0.96, 0.98), smoothstep(0.34, 0.46, e));
    return srgb(c);
}

@compute @workgroup_size(8, 8, 1)
fn map_main(@builtin(global_invocation_id) id: vec3u) {
    if (f32(id.x) >= m.a.x || f32(id.y) >= m.a.y) { return; }
    let w = m.b.x;
    let h = m.b.y;
    let px = vec2f(f32(id.x) + m.a.z + 0.5, f32(id.y) + m.a.w + 0.5);
    let ll = lat_lon(px, w, h, m.b.z);
    let d = sphere(ll);
    let level = m.c.x;
    let has_sea = m.d.y > 0.5;

    // Hillshading from the height field, lit from the north-west as on printed maps.
    let east = vec3f(cos(ll.y), 0.0, -sin(ll.y));
    let north = vec3f(-sin(ll.x) * sin(ll.y), cos(ll.x), -sin(ll.x) * cos(ll.y));
    let eps = 1.5 / m.c.w;
    let h0 = height_at(d);
    var he = height_at(normalize(d + east * eps));
    var hw = height_at(normalize(d - east * eps));
    var hn = height_at(normalize(d + north * eps));
    var hs = height_at(normalize(d - north * eps));
    let mode = i32(m.b.w);
    let alb = textureSampleLevel(albedo_tex, lin, d, 0.0);
    // (The liquid mask is the material's red; the albedo's alpha holds the cities' trenches.)
    let liquid = textureSampleLevel(material_tex, lin, d, 0.0).r;
    if (mode != 1 && has_sea) {
        // Satellite and plates: the water surface is flat.
        he = max(he, level);
        hw = max(hw, level);
        hn = max(hn, level);
        hs = max(hs, level);
    }
    let k = m.d.x / (2.0 * eps);
    let nrm = normalize(vec3f(-(he - hw) * k, -(hn - hs) * k, 1.0));
    let light = normalize(vec3f(-0.55, 0.6, 0.58));
    let shade = clamp(dot(nrm, light) / light.z, 0.25, 1.8);

    var col: vec3f;
    if (mode == 1) {
        // Worlds without a sea are lifted by 0.5 when generated: measure from that datum.
        let e = h0 - level - select(0.5, 0.0, has_sea);
        let sea = has_sea && e < 0.0;
        col = relief_color(e, sea) * mix(1.0, shade, select(0.9, 0.5, sea));
    } else {
        col = alb.rgb * mix(shade, 1.0, liquid) * 1.15;
        // Molten worlds: the lava's own light, dull red to yellow with its heat.
        if (m.d.z > 0.0) {
            let heat = clamp(textureSampleLevel(material_tex, lin, d, 0.0).g, 0.0, 1.0);
            let glow = mix(vec3f(0.55, 0.04, 0.0), vec3f(1.0, 0.72, 0.25), smoothstep(0.3, 1.0, heat));
            col += glow * pow(heat, 2.2) * m.d.z * 0.6;
        }
        if (mode == 2) {
            let pid = plate_at(d);
            if (pid >= 0.0) {
                let hue = vec3f(hash11(pid), hash11(pid + 7.3), hash11(pid + 13.1));
                let grey = vec3f(dot(col, vec3f(0.2126, 0.7152, 0.0722)));
                col = mix(grey * 1.2 + 0.03, srgb(0.35 + 0.6 * hue), 0.38);
                // Boundaries: where the plate changes within a pixel or two.
                // One pixel on the sphere, east and north (lines about two pixels wide,
                // a little wider on very large maps so they stay visible).
                let s = max(1.0, w / 4096.0);
                let pe = 2.0 * PI / w * cos(ll.x) * s;
                let pn = 2.0 * PI / w * select(1.0, cos(ll.x), m.b.z < 0.5) * s;
                let edge = plate_at(normalize(d + east * pe)) != pid || plate_at(normalize(d - east * pe)) != pid
                    || plate_at(normalize(d + north * pn)) != pid || plate_at(normalize(d - north * pn)) != pid;
                if (edge) {
                    let conv = textureSampleLevel(material_tex, near, d, 0.0).a;
                    var line = vec3f(1.0, 0.85, 0.2);
                    if (m.d.w < 0.5 && conv > 0.12) { line = vec3f(1.0, 0.15, 0.1); }
                    if (m.d.w < 0.5 && conv < -0.12) { line = vec3f(0.15, 0.75, 1.0); }
                    col = srgb(line);
                }
            }
        }
    }

    // Graticule: every 15 degrees, the equator and the prime meridian stronger.
    if (m.c.y > 0.5) {
        let deg = degrees(ll);
        // Line half-widths in degrees: about one pixel.
        let lw = 1.2 * 360.0 / w;
        let lat_w = lw * select(1.0, cos(ll.x), m.b.z < 0.5);
        let fy = abs(fract(deg.x / 15.0 + 0.5) - 0.5) * 15.0;
        let fx = abs(fract(deg.y / 15.0 + 0.5) - 0.5) * 15.0;
        let on = max(1.0 - smoothstep(0.0, lat_w, fy), 1.0 - smoothstep(0.0, lw, fx));
        let main = max(1.0 - smoothstep(0.0, lat_w, abs(deg.x)), 1.0 - smoothstep(0.0, lw, abs(deg.y)));
        col = mix(col, vec3f(1.0), on * 0.28 + main * 0.3);
    }
    textureStore(out_img, vec2i(id.xy), vec4f(to_srgb(col), 1.0));
}

// Statistics, on an equirectangular grid: liquid, ice and snow, raw height.
@compute @workgroup_size(8, 8, 1)
fn stats_main(@builtin(global_invocation_id) id: vec3u) {
    if (f32(id.x) >= m.a.x || f32(id.y) >= m.a.y) { return; }
    let px = vec2f(f32(id.x) + 0.5, f32(id.y) + 0.5);
    let d = sphere(lat_lon(px, m.a.x, m.a.y, 1.0));
    let alb = textureSampleLevel(albedo_tex, lin, d, 0.0);
    let c = alb.rgb;
    let mx = max(c.r, max(c.g, c.b));
    let mn = min(c.r, min(c.g, c.b));
    let lum = dot(c, vec3f(0.2126, 0.7152, 0.0722));
    let made = textureSampleLevel(material_tex, lin, d, 0.0);
    let wet = made.r;
    let ice = select(0.0, 1.0, lum > 0.45 && (mx - mn) < 0.18 * mx && wet < 0.5);
    textureStore(out_img, vec2i(id.xy), vec4f(wet, ice, height_at(d), made.g));
}
