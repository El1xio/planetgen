// The deserts of one landscape each (Preset::biota 34 to 36): sand seas, oases, outback. Appended
// to drylands.wgsl.

const SANDSEA: i32 = 34;
const OASES: i32 = 35;
const OUTBACK: i32 = 36;

fn tropic_ground(b: i32, p: Place, usual: Mono, stream: f32) -> Mono {
    var o = usual;
    let s = g.v[5].xyz;
    let d = p.d;
    let beach = g.v[8].rgb;
    let dry = g.v[9].rgb;
    let wet = g.v[10].rgb;
    let high = g.v[11].rgb;
    let rock = g.v[12].rgb;
    let desert = g.v[30].rgb;
    let n_big = p.n.x;
    let n_mid = p.n.y;
    let n_fine = p.n.z;
    // Altitude over the common ground: a world without a sea stands half a unit higher.
    let alt = p.e - (1.0 - smoothstep(-0.45, -0.35, g.v[3].x)) * 0.5;
    let fray = noise_at(d, 2600.0, s.yxz + 1.7, 7.0) * seen(1.0 / 2600.0);
    let stand = noise_at(d, 95.0, s.zyx, 8.0) + 0.22 * fray;
    let stand2 = noise_at(d, 310.0, s.xzy + 3.0, 8.0) + 0.3 * fray;
    let grain = 1.0 + 0.16 * n_fine + 0.10 * stand2;
    // Sand and gravel cover all but the steepest slopes: the relief shows through, not its rock.
    // (Slopes here are those of the look from orbit, some ten times the real ones.)
    let rocky = smoothstep(0.15, 0.42, p.slope + 0.06 * n_mid);
    let flat_g = 1.0 - smoothstep(0.10, 0.26, p.slope);
    let province = noise_at(d, 3.1, s.zxy, 7.0);
    let damp = old_damp(d, p.tc);
    let bed = dry_rivers(d, s);
    let dry_bed = max(bed.x, stream * 0.8);
    let near_bed = max(bed.y, stream);
    o.open = 0.0;
    o.falls = 0.0;
    o.trees = 0.0;
    o.forest = 0.0;
    switch (b) {
        case SANDSEA: {
            // Sand almost everywhere, a country of dunes to each wind; dark massifs come through
            // it, stony plains and pale clay between them.
            let e = erg_at(d, s, 3.6);
            let massif = smoothstep(0.17, 0.25, 0.55 * noise_at(d, 2.4, s.yzx, 12.0) + 0.25 * noise_at(d, 12.0, s, 9.0) + 0.9 * alt + 0.05 * stand);
            let hard = max(rocky, massif * 0.9);
            let ground = smoothstep(-0.36, -0.28, province + 0.35 * noise_at(d, 14.0, s, 9.0));
            let sea = (1.0 - hard) * ground * (1.0 - smoothstep(0.26, 0.55, p.slope));
            var r = sand_at(d, e, s, 3200.0, 0.80);
            // Between two winds the sand lies in a sheet.
            let calm = smoothstep(0.0, 0.13, e.edge + 0.04 * stand);
            r.lift *= calm;
            r.tone = mix(0.40, r.tone, calm);
            // Out on the plains, only the tallest: crescents on their own.
            let alone = (1.0 - hard) * smoothstep(0.50, 0.74, r.lift);
            let heap = max(sea, alone);
            own_step = r.lift * heap;
            own_lean = r.lean * heap * calm * 0.62;
            own_bury = sea * 0.85;
            // Cream near the old lakes, orange and red where the sand has travelled far.
            let far = clamp(0.42 + 0.25 * (e.tint - 0.5) * calm + 1.1 * noise_at(d, 3.4, s.xzy, 9.0), 0.0, 1.0);
            var grit = mix(mix(beach, vec3f(0.66, 0.50, 0.30), 0.35), desert, smoothstep(0.05, 0.55, far));
            grit = mix(grit, sat(mix(desert, high, 0.45), 1.2), smoothstep(0.62, 1.0, far) * 0.8);
            // Drawn out by the wind, country after country.
            let along = (d - e.a * dot(d, e.a) * 0.86) * 60.0 + s.yxz;
            let streak = fbm_f(along + warp3(along * 0.3) * 0.5, octaves_for(60.0, max_freq(), 2.1, 7.0), 2.1, 0.58);
            grit = mix(grit, mix(beach, vec3f(0.70, 0.55, 0.36), 0.4), smoothstep(0.08, 0.42, streak) * 0.55);
            grit = mix(grit, sat(mix(desert, rock, 0.35), 1.15), smoothstep(0.05, 0.42, -streak) * 0.45);
            grit *= 0.42 + 1.42 * r.tone;
            // The palest sands keep some body.
            grit *= 1.0 / (1.0 + max(luma(grit) - 0.36, 0.0) * 1.3);
            // Lanes the wind keeps clear of sand.
            let lane = smoothstep(0.045, 0.0, r.lift + 0.02 * n_fine) * seen(1.0 / 3200.0) * smoothstep(-0.05, 0.2, stand);
            let gravel = mix(mix(rock, beach, 0.42), vec3f(0.36, 0.31, 0.25), 0.35) * (1.0 + 0.25 * stand2);
            grit = mix(grit, gravel, lane * 0.75);
            // Stony plains, black with varnish, seamed by dry valleys.
            var stony = mix(mix(dry, rock, 0.45), rock * 0.62, smoothstep(-0.15, 0.3, stand + 0.4 * stand2));
            stony = mix(stony, high * 0.9, smoothstep(0.05, 0.35, n_mid) * 0.5);
            stony = mix(stony, rock * (0.55 + 0.35 * n_fine), hard * 0.75);
            stony = mix(stony, beach * 0.85, dry_bed * (1.0 - 0.6 * hard) * smoothstep(0.35, 0.05, sea));
            // Sand blown against and between the rocks.
            let drift = smoothstep(0.02, 0.3, n_mid + 0.5 * stand2 - 0.35 * hard);
            stony = mix(stony, grit, drift * 0.55);
            let pan = salt_lakes(d, s, 26.0, 0.30, 0.30);
            let clay = mix(vec3f(0.60, 0.53, 0.42), vec3f(0.74, 0.70, 0.62), smoothstep(-0.1, 0.3, stand2));
            stony = mix(stony, clay, pan.x * flat_g * (1.0 - hard));
            o.soil = mix(stony, grit, heap) * grain;
            // A little grass and a few trees, where a flood passes once in ten years.
            let green = near_bed * smoothstep(0.35, 0.05, sea) * (1.0 - 0.7 * rocky) * (1.0 - pan.x);
            o.herb = mix(vec3f(0.30, 0.255, 0.115), vec3f(0.19, 0.185, 0.075), near_bed) * grain;
            o.sward = green * 0.42 * smoothstep(-0.2, 0.25, stand2 + 0.2);
            o.grass = o.sward;
            o.trees = green * 0.30 * smoothstep(0.0, 0.3, stand2 + 0.3 * n_fine);
            o.forest = o.trees * 0.5;
            o.wood = vec3f(0.105, 0.110, 0.045) * grain;
            o.bare = rocky * 0.85;
            own_damp = green * 0.5 + 0.05 * (1.0 - hard);
        }
        case OASES: {
            // Springs in the sand: blue eyes ringed with reeds, palms and gardens, strung along
            // valleys that the water follows under the ground.
            let belt = smoothstep(-0.30, 0.18, noise_at(d, 6.5, s, 6.0) + 0.9 * (damp - 0.5));
            let c = round_pools(d, s, 30.0, 0.10 + 0.42 * belt);
            let can = 1.0 - smoothstep(0.26, 0.55, p.slope);
            let x = c.x + 0.20 * stand + 0.12 * stand2;
            o.pond = (1.0 - smoothstep(0.60, 0.63, c.x + 0.16 * stand + 0.08 * stand2)) * can;
            let palms = (1.0 - smoothstep(1.15, 1.45, x)) * smoothstep(0.62, 0.78, x + 0.10 * stand2) * can;
            let fields = (1.0 - smoothstep(1.5, 2.2, x)) * can;
            // Water that comes from the rivers and the lakes, and the valleys over an aquifer.
            let banks = smoothstep(0.30, 0.75, p.m);
            let vale = max(near_bed * smoothstep(0.30, 0.55, damp), banks);
            let steppe = smoothstep(0.62, 0.80, damp + 0.16 * stand + 0.10 * n_mid) * (1.0 - 0.8 * rocky);
            let e = erg_at(d, s, 4.6);
            let ground = smoothstep(-0.12, 0.02, province + 0.35 * noise_at(d, 14.0, s, 9.0) - 0.25 * (damp - 0.5)) * smoothstep(0.0, 0.05, e.edge + 0.02 * stand2);
            let sea = ground * (1.0 - rocky) * (1.0 - smoothstep(0.26, 0.55, p.slope)) * (1.0 - steppe * 0.9) * (1.0 - max(fields, vale)) * smoothstep(0.0006, 0.003, p.e);
            let r = sand_at(d, e, s, 5200.0, 0.72);
            own_step = r.lift * sea;
            own_lean = r.lean * sea * 0.55;
            own_bury = sea * 0.85;
            var grit = mix(mix(beach, vec3f(0.64, 0.48, 0.29), 0.4), desert, smoothstep(-0.25, 0.35, n_big + 0.3 * n_mid)) * (0.50 + 1.20 * r.tone);
            var stony = mix(mix(dry, beach, 0.35), mix(rock, dry, 0.35) * 0.85, smoothstep(-0.12, 0.3, stand + 0.35 * stand2));
            stony = mix(stony, high * 0.85, smoothstep(0.05, 0.35, n_mid) * 0.45);
            stony = mix(stony, beach * 0.92, dry_bed * 0.85);
            // White crusts around the springs and in the hollows.
            let crust = max((1.0 - smoothstep(0.0, 0.22, abs(x - 2.1))) * can * smoothstep(-0.1, 0.25, stand2), salt_lakes(d, s, 45.0, 0.34, 0.20).x * flat_g * (1.0 - steppe));
            stony = mix(stony, vec3f(0.74, 0.69, 0.60), crust * 0.65);
            o.soil = mix(stony, grit, sea) * grain;
            // Grass and gardens in small fields, scrub further out.
            let plot = cells_id(d * 9000.0 + s);
            var tilled = mix(mix(vec3f(0.080, 0.112, 0.036), vec3f(0.185, 0.170, 0.075), plot.y), vec3f(0.27, 0.195, 0.105), step(0.66, plot.z));
            tilled = mix(vec3f(0.150, 0.148, 0.064), tilled, seen(1.0 / 9000.0));
            let scrub = mix(mix(dry, vec3f(0.27, 0.245, 0.105), 0.65), mix(wet, vec3f(0.150, 0.152, 0.066), 0.82), smoothstep(-0.15, 0.3, stand + 0.4 * n_mid));
            let lush = max(fields, vale * 0.85);
            o.herb = mix(scrub, tilled, lush) * grain;
            o.sward = max(lush * 0.92, steppe * mix(0.62, 0.86, smoothstep(-0.2, 0.3, stand2)));
            o.sward *= 1.0 - 0.8 * rocky;
            o.grass = o.sward;
            let grove = smoothstep(-0.12, 0.18, stand2 + 0.4 * fray);
            o.trees = max(palms * mix(0.72, 1.0, grove), max(vale * grove * 0.75, steppe * smoothstep(0.16, 0.36, stand2 + 0.3 * n_fine) * 0.55));
            o.trees *= (1.0 - o.pond) * (1.0 - 0.8 * rocky);
            o.forest = o.trees * 0.94;
            // Palms where the water is close, acacias on the steppe.
            o.wood = mix(vec3f(0.112, 0.125, 0.042), mix(vec3f(0.034, 0.080, 0.022), vec3f(0.072, 0.120, 0.034), smoothstep(-0.2, 0.3, stand2)), max(palms, vale)) * grain;
            o.bare = rocky * 0.85;
            own_damp = max(max(palms, lush), max(steppe * 0.45, 0.04));
            // Shelves of green around a deep blue eye.
            let deep = smoothstep(0.56, 0.22, c.x);
            own_pool = vec4f(1.0, mix(mix(vec3f(0.060, 0.235, 0.200), vec3f(0.050, 0.150, 0.110), c.y), vec3f(0.006, 0.062, 0.110), deep));
        }
        case OUTBACK: {
            // Red plains. Long low dunes side by side, clumps of spinifex, dark mulga in bands,
            // scars of the fires, white salt lakes, creeks lined with gums, and lone rocks.
            var e = erg_at(d, s, 3.0);
            // Always the long kind here.
            e.kind = 0.6;
            let shrub = smoothstep(0.44, 0.56, damp + 0.10 * stand + 0.08 * n_mid);
            let gibber = smoothstep(0.08, 0.17, noise_at(d, 7.5, s.yzx, 9.0) + 0.05 * stand) * (1.0 - shrub);
            let pan = salt_lakes(d, s, 8.5, 0.30, 0.55) * (1.0 - smoothstep(0.25, 0.60, p.slope));
            let mono = lone_rocks(d, s, 0.13) * (1.0 - pan.x) * (1.0 - smoothstep(0.15, 0.35, p.slope));
            let ridgy = smoothstep(0.78, 0.66, e.tint + 0.35 * noise_at(d, 9.0, s, 9.0)) * smoothstep(0.0, 0.06, e.edge)
                * (1.0 - gibber) * (1.0 - pan.y) * (1.0 - 0.75 * shrub) * (1.0 - rocky) * (1.0 - smoothstep(0.20, 0.45, p.slope)) * (1.0 - near_bed);
            let r = sand_at(d, e, s, 8200.0, 0.85);
            own_step = select(0.25 * clamp(r.lift, 0.0, 1.0) * ridgy, 0.25 + 0.75 * mono, mono > 0.004);
            own_lean = r.lean * ridgy * 0.55;
            own_bury = max(ridgy * 0.8, pan.x);
            // The red of rust, darker or paler from one plain to the next.
            let red = mix(sat(dry, 0.85), vec3f(0.350, 0.128, 0.056), 0.6);
            let brick = mix(sat(wet, 0.9), vec3f(0.225, 0.082, 0.045), 0.6);
            let pale = mix(beach, vec3f(0.48, 0.225, 0.108), 0.8);
            var soil = mix(red, brick, smoothstep(-0.08, 0.16, n_big + 0.3 * stand));
            soil = mix(soil, pale, smoothstep(0.10, 0.42, n_mid - 0.3 * stand2) * 0.55);
            soil = mix(soil, mix(pale, red, 0.35) * (0.42 + 1.50 * r.tone), ridgy * 0.9);
            // Loose orange crests over the firm dark floor between them.
            let crest = mix(0.4, smoothstep(0.12, 0.55, r.lift), seen(1.0 / 8200.0));
            soil = mix(soil, mix(brick, red, 0.35) * 0.92, ridgy * (1.0 - crest) * 0.75);
            soil = mix(soil, mix(pale, vec3f(0.56, 0.265, 0.115), 0.5), ridgy * crest * 0.55);
            // Pebbles polished by the wind.
            soil = mix(soil, vec3f(0.150, 0.062, 0.040) * (1.0 + 0.5 * stand2), gibber * 0.75);
            soil = mix(soil, vec3f(0.57, 0.39, 0.245), dry_bed * 0.8);
            // Salt, pink where algae live in what brine is left, rust around it.
            let brine = smoothstep(0.06, 0.24, noise_at(d, 75.0, s.xzy, 8.0));
            let salt = mix(vec3f(0.69, 0.625, 0.550), vec3f(0.56, 0.31, 0.265), brine * 0.8) * (1.0 + 0.12 * stand2);
            soil = mix(soil, vec3f(0.44, 0.265, 0.160), pan.y * 0.6);
            soil = mix(soil, salt, pan.x);
            soil = mix(soil, mix(vec3f(0.330, 0.105, 0.045), vec3f(0.205, 0.070, 0.038), smoothstep(-0.15, 0.25, n_fine + 0.5 * fray)), step(0.004, mono) * smoothstep(0.0, 0.12, mono));
            o.soil = soil * grain;
            // Plants: grey-green shrubs in the wetter country, golden hummocks elsewhere.
            let clump = noise_at(d, 1900.0, s.zyx, 5.0);
            let tuft = mix(0.42, smoothstep(-0.10, 0.22, clump + 0.35 * stand2), seen(1.0 / 1900.0));
            let clear = (1.0 - pan.x) * (1.0 - 0.75 * rocky) * (1.0 - smoothstep(0.0, 0.1, mono)) * (1.0 - 0.8 * gibber) * (1.0 - 0.7 * dry_bed);
            let fire = burns(d, s);
            o.herb = mix(vec3f(0.300, 0.190, 0.080), vec3f(0.215, 0.172, 0.074), smoothstep(-0.2, 0.3, stand + 0.3 * n_big));
            o.sward = tuft * clear * mix(0.56, 0.52, shrub) * smoothstep(-0.45, 0.1, stand + 0.2);
            // On the dunes it keeps to the hollows.
            o.sward *= 1.0 - 0.9 * ridgy * smoothstep(0.30, 0.62, r.lift);
            // Black at first, then greener than what never burnt.
            let fresh = smoothstep(0.55, 0.25, fire.y);
            o.soil = mix(o.soil, o.soil * mix(0.86, 0.42, fresh), fire.x * clear * 0.9);
            o.sward *= 1.0 - fire.x * fresh * 0.85;
            o.herb = mix(o.herb, vec3f(0.185, 0.195, 0.066), fire.x * (1.0 - fresh) * 0.6) * grain;
            o.grass = o.sward;
            // Mulga grows in stripes across the slope, where each keeps the rain of the last.
            let bands = 0.5 + 0.5 * sin(noise_at(d, 260.0, s.yxz, 5.0) * 260.0 + 9.0 * stand2 + 5.0 * fray);
            let mulga = shrub * clear * mix(0.52, mix(smoothstep(-0.10, 0.22, stand2 + 0.7 * fray), smoothstep(0.10, 0.95, bands + 1.2 * stand2 + 1.6 * fray), 0.7 * smoothstep(-0.02, 0.20, noise_at(d, 40.0, s.zxy, 6.0))), seen(1.0 / 9000.0)) * smoothstep(-0.35, 0.05, stand + 0.3 * stand2);
            let gums = near_bed * smoothstep(-0.18, 0.12, stand2 + 0.3 * fray) * (1.0 - 0.8 * dry_bed) * (1.0 - pan.x) * (1.0 - 0.7 * rocky);
            o.trees = max(mulga * 0.80, gums * 0.85) * (1.0 - fire.x * fresh * 0.6);
            o.forest = o.trees;
            o.wood = mix(vec3f(0.098, 0.090, 0.046), vec3f(0.108, 0.128, 0.058), gums) * grain;
            o.bare = rocky * 0.8;
            own_damp = max(gums, max(shrub * 0.5, 0.25)) * (1.0 - pan.x) * (1.0 - smoothstep(0.0, 0.1, mono));
        }
        default: {}
    }
    return o;
}

// Their few seas and lakes. As ocean_sea.
fn tropic_sea(b: i32, d: vec3f, depth: f32, tc: f32, col0: vec3f) -> vec3f {
    let s = g.v[5].xyz;
    let near = exp(-depth / 0.004);
    let shelf = exp(-depth / 0.03);
    let fine = noise_at(d, 1900.0, s.zyx, 9.0) * seen(1.0 / 1900.0);
    var col = mix(col0, sat(col0, 0.8) * 0.68, exp(-depth / 0.05));
    var make = vec4f(0.0);
    if (b == OASES) {
        // Green shallows over pale sand, streaked by the wind; reeds along the shores.
        let bar = smoothstep(-0.3, 0.3, noise_at(d, 260.0, s, 9.0));
        col = mix(col, mix(vec3f(0.045, 0.210, 0.190), vec3f(0.150, 0.330, 0.250), bar), shelf * 0.72);
        let reed = smoothstep(0.0011, 0.0006, depth + 0.0009 * noise_at(d, 170.0, s.yzx, 8.0));
        col = mix(col, vec3f(0.075, 0.110, 0.034), reed * 0.8);
        make.x = reed;
    } else {
        // What is left of them turns to brine.
        let algae = smoothstep(-0.2, 0.25, noise_at(d, 60.0, s.yzx, 9.0) + 0.2 * fine);
        col = mix(col, mix(vec3f(0.30, 0.22, 0.14), vec3f(0.40, 0.17, 0.13), algae), max(near, 0.45 + 0.35 * shelf));
    }
    gr_make = make;
    gr_life = vec2f(1.0, tc);
    return max(col, vec3f(0.0));
}
