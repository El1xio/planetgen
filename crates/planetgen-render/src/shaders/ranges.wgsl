// The mountains as they show from far out. Appended to the surface layer (planet.wgsl).
//
// From orbit a range is a few pixels wide, and the normals of the fields, a texel each, average
// out to flat ground: the great ranges were hard to find on a whole planet. Here the relief is
// read again at the size of a pixel or two: its slopes catch the light, its ridges and its
// valleys part in tone whatever the hour, and under a low sun it casts shadows. It fades out on
// the way down, where the relief shows by itself (all of it gone before the ground view starts).

struct Ranges { slope: vec3f, tone: f32, lit: f32, bare: f32 }

fn altitude_at(d: vec3f, lod: f32) -> f32 { return textureSampleLevel(surface_tex, lin, d, lod).w; }

// d: planet-fixed direction; l: the star's, in the same frame; footprint: a pixel on the ground,
// planet radii.
fn ranges_at(d: vec3f, l: vec3f, footprint: f32) -> Ranges {
    var o = Ranges(vec3f(0.0), 1.0, 1.0, 0.0);
    // Solid worlds only; a city has its own relief.
    let far = smoothstep(0.00008, 0.0009, footprint);
    if (far <= 0.0 || u.detail.z < 0.5 || u.city.w > 0.0) { return o; }
    var up = vec3f(0.0, 1.0, 0.0);
    if (abs(d.y) > 0.99) { up = vec3f(1.0, 0.0, 0.0); }
    let e1 = normalize(cross(up, d));
    let e2 = cross(d, e1);
    let texel = 1.5708 / f32(textureDimensions(surface_tex).x);
    // Lumpy little bodies stand out already, and so do the dunes where a pixel is no wider than a
    // texel.
    let k = far * clamp(0.012 / max(u.planet.y, 1e-4), 0.0, 1.0) * mix(0.65, 1.0, smoothstep(0.5, 2.5, footprint / texel));

    // Slopes, and height over the ground around, over a pixel and a half.
    let s = max(footprint * 1.5, texel * 1.5);
    let lod = max(log2(s / texel), 0.0);
    let h = altitude_at(d, max(lod - 1.0, 0.0));
    let xp = altitude_at(normalize(d + e1 * s), lod);
    let xm = altitude_at(normalize(d - e1 * s), lod);
    let yp = altitude_at(normalize(d + e2 * s), lod);
    let ym = altitude_at(normalize(d - e2 * s), lod);
    let g = (e1 * (xp - xm) + e2 * (yp - ym)) / (2.0 * s) * 0.12;
    o.slope = g * k / (1.0 + 0.8 * length(g));
    let over = h - 0.5 * (0.25 * (xp + xm + yp + ym) + altitude_at(d, lod + 2.5));
    o.tone = 1.0 + k * clamp(over * 16.0, -0.45, 0.38);

    // High ground is barer: paler, greyer rock.
    o.bare = k * smoothstep(0.09, 0.24, h);

    // Shadows, long ones only: from a high sun they would hide at the foot of what casts them.
    let mu = dot(d, l);
    if (mu > 0.0 && mu < 0.6) {
        let tall = u.planet.y * 1.5;
        let from_ = tall * altitude_at(d, lod);
        var t = s * 1.2;
        var lit = 1.0;
        for (var i = 0; i < 10; i++) {
            let p = d + l * t;
            let r = length(p);
            let gap = r - 1.0 + from_ - tall * altitude_at(p / r, lod);
            lit = min(lit, 1.0 + gap / (t * 0.05 + tall * 0.02));
            if (lit <= 0.0 || r - 1.0 > tall * 0.6) { break; }
            t *= 1.5;
        }
        o.lit = 1.0 - k * 0.8 * (1.0 - clamp(lit, 0.0, 1.0)) * smoothstep(0.6, 0.35, mu);
    }
    return o;
}
