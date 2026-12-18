//! The right-hand panel: the planet's data sheet.

use eframe::egui;
use planetgen_core::{
    EARTH_MASS_KG, EARTH_RADIUS_KM, JUPITER_MASS_KG, JUPITER_RADIUS_KM, MapStats, Preset, SUN_MASS_KG, SUN_RADIUS_KM,
    facts, hex_grid_cells, parse_code,
};

/// A number the French way: decimal comma, thin spaces between thousands.
pub fn num(x: f64, decimals: usize) -> String {
    let s = format!("{:.*}", decimals, x.abs());
    let (int, frac) = s.split_once('.').map_or((s.as_str(), ""), |(a, b)| (a, b));
    let mut out = String::new();
    for (i, c) in int.chars().enumerate() {
        if i > 0 && (int.len() - i) % 3 == 0 {
            out.push('\u{202f}');
        }
        out.push(c);
    }
    if !frac.is_empty() {
        out.push(',');
        out.push_str(frac);
    }
    if x < 0.0 && x.abs() >= 0.5 * 10f64.powi(-(decimals as i32)) {
        out.insert(0, '−');
    }
    out
}

/// Integer with thousands separators (for slider read-outs).
pub fn thousands(x: f64) -> String {
    if x < 10.0 { num(x, 1) } else { num(x, 0) }
}

/// Scientific notation with superscript exponent: 5,97 × 10²⁴.
fn sci(x: f64) -> String {
    if x == 0.0 {
        return "0".into();
    }
    let e = x.abs().log10().floor() as i32;
    let m = x / 10f64.powi(e);
    let sup: String = e
        .to_string()
        .chars()
        .map(|c| match c {
            '-' => '⁻',
            '0' => '⁰',
            '1' => '¹',
            '2' => '²',
            '3' => '³',
            '4' => '⁴',
            '5' => '⁵',
            '6' => '⁶',
            '7' => '⁷',
            '8' => '⁸',
            _ => '⁹',
        })
        .collect();
    format!("{} × 10{sup}", num(m, 2))
}

/// A value with sensible precision for its size.
fn smart(x: f64) -> String {
    let a = x.abs();
    if a >= 100.0 {
        num(x, 0)
    } else if a >= 10.0 {
        num(x, 1)
    } else if a >= 0.1 {
        num(x, 2)
    } else if a >= 0.001 {
        num(x, 4)
    } else {
        sci(x)
    }
}

fn celsius(k: f32) -> String {
    format!("{} °C  ({} K)", num(k as f64 - 273.15, 0), num(k as f64, 0))
}

/// Kilometres per map pixel at the equator, for a map this wide.
pub fn km_per_pixel(p: &Preset, width: u32) -> f64 {
    2.0 * std::f64::consts::PI * facts(p).radius_km / width.max(1) as f64
}

fn row(ui: &mut egui::Ui, label: &str, value: String) {
    ui.label(egui::RichText::new(label).weak());
    ui.label(value);
    ui.end_row();
}

fn section(ui: &mut egui::Ui, title: &str, id: &str, body: impl FnOnce(&mut egui::Ui)) {
    ui.add_space(6.0);
    ui.label(egui::RichText::new(title).strong());
    egui::Grid::new(id).num_columns(2).spacing([12.0, 3.0]).striped(true).show(ui, body);
}

fn shares(ui: &mut egui::Ui, items: &[(&'static str, f32)]) {
    for (name, pct) in items {
        let v = if *pct >= 1.0 { num(*pct as f64, 1) } else { smart(*pct as f64) };
        row(ui, name, format!("{v} %"));
    }
}

pub fn panel(ui: &mut egui::Ui, p: &Preset, stats: Option<&MapStats>) {
    let f = facts(p);
    ui.heading(if p.stellar.enabled { "Fiche de l'étoile" } else { "Fiche de la planète" });
    ui.label(egui::RichText::new(&p.name).strong());
    ui.label(f.category);
    if let Ok((a, _)) = parse_code(&p.code) {
        ui.small(format!("{} — {}", a.family, a.name));
    }
    ui.small("Valeurs estimées d'après le type de corps et ses réglages.");
    about(ui, p, stats);
    ui.separator();

    section(ui, "Dimensions", "dims", |ui| {
        let r = f.radius_km;
        let rel = if p.stellar.enabled {
            format!("{} R☉", smart(r / SUN_RADIUS_KM))
        } else if r > 20_000.0 {
            format!("{} R♃", smart(r / JUPITER_RADIUS_KM))
        } else {
            format!("{} R⊕", smart(r / EARTH_RADIUS_KM))
        };
        row(ui, "Rayon", format!("{} km  ({rel})", smart(r)));
        row(ui, "Diamètre", format!("{} km", smart(2.0 * r)));
        row(ui, "Circonférence", format!("{} km", smart(2.0 * std::f64::consts::PI * r)));
        let m = f.mass_kg;
        let mrel = if p.stellar.enabled {
            format!("{} M☉", smart(m / SUN_MASS_KG))
        } else if m > 50.0 * EARTH_MASS_KG {
            format!("{} M♃", smart(m / JUPITER_MASS_KG))
        } else {
            format!("{} M⊕", smart(m / EARTH_MASS_KG))
        };
        row(ui, "Masse", format!("{} kg  ({mrel})", sci(m)));
        row(ui, "Densité", format!("{} g/cm³", smart(f.density)));
        row(ui, "Gravité", format!("{} g  ({} m/s²)", smart(f.gravity_g), smart(f.gravity_g * 9.81)));
        row(ui, "Libération", format!("{} km/s", smart(f.escape_kms)));
        if f.tidally_locked && !p.gas.enabled && !p.stellar.enabled {
            row(ui, "Rotation", "verrouillée sur son étoile".into());
        } else {
            let d = p.rotation.period as f64;
            let day = if d >= 48.0 { format!("{} h  ({} jours)", num(d, 1), num(d / 24.0, 1)) } else { format!("{} h", num(d, 1)) };
            row(ui, "Durée du jour", day);
            let t = p.rotation.tilt as f64;
            row(ui, "Inclinaison", format!("{}°{}", num(t, 1), if t > 90.0 { "  (rotation rétrograde)" } else { "" }));
            let season = match ((p.rotation.season.rem_euclid(360.0) + 45.0) / 90.0) as u32 % 4 {
                0 => "été au nord, hiver au sud",
                1 | 3 => "équinoxe",
                _ => "hiver au nord, été au sud",
            };
            if t > 2.0 && t < 178.0 {
                row(ui, "Saison", season.into());
            }
        }
    });

    if let Some(s) = &f.star {
        section(ui, "Étoile", "star", |ui| {
            row(ui, "Type spectral", s.spectral.clone());
            row(ui, "Température", format!("{} K", num(s.temperature_k as f64, 0)));
            row(ui, "Luminosité", format!("{} L☉", smart(s.luminosity)));
        });
    } else {
        section(ui, "Températures", "temps", |ui| {
            if p.gas.enabled {
                row(ui, "Température effective", celsius(f.temp_mean));
            } else {
                // A locked world is hottest under its star and coldest opposite, not at its
                // equator and poles.
                let (hot, cold) = if f.tidally_locked { ("Sous l'étoile", "Face nocturne") } else { ("Équateur", "Pôles") };
                row(ui, hot, celsius(f.temp_equator));
                row(ui, cold, celsius(f.temp_poles));
                row(ui, "Moyenne", celsius(f.temp_mean));
            }
        });
    }

    if !f.atmosphere.is_empty() || f.pressure_bar.is_some() {
        section(ui, "Atmosphère", "atm", |ui| {
            match f.pressure_bar {
                Some(b) => row(ui, "Pression au sol", format!("{} bar", smart(b as f64))),
                None if p.gas.enabled => row(ui, "Pression", "pas de surface".into()),
                None => row(ui, "Pression", "quasi nulle".into()),
            }
            if !p.gas.enabled && p.clouds.opacity > 0.0 {
                row(ui, "Couverture nuageuse", format!("{} % de la surface", num(p.clouds.coverage.clamp(0.0, 1.0) as f64 * 100.0, 0)));
            }
            shares(ui, &f.atmosphere);
        });
    }

    if let Some(st) = stats {
        section(ui, "Surface", "surface", |ui| {
            let liquid = if p.liquid.emission > 0.0 { "Lave" } else { "Océans et mers" };
            if p.liquid.level > -0.4 {
                row(ui, liquid, format!("{} %", num(st.liquid as f64 * 100.0, 1)));
            }
            row(ui, "Glaces et neiges", format!("{} %", num(st.ice as f64 * 100.0, 1)));
            row(ui, "Terres", format!("{} %", num(st.land as f64 * 100.0, 1)));
            let k = f.km_per_height as f64;
            row(ui, "Point culminant", format!("{} km", num(st.highest as f64 * k, 1)));
            if p.liquid.level > -0.4 {
                row(ui, "Fosse la plus profonde", format!("{} km", num(-st.lowest as f64 * k, 1)));
            }
            if let Some((n, c)) = f.plates {
                row(ui, "Plaques tectoniques", format!("{n} (dont {c} continentales)"));
            }
            row(ui, "Surface totale", format!("{} km²", sci(4.0 * std::f64::consts::PI * f.radius_km * f.radius_km)));
        });
    }

    section(ui, "Composition", "comp", |ui| shares(ui, &f.interior));
}

/// What kind of body this is, in a few sentences.
fn kind_text(kind: &str, prefix: &str) -> &'static str {
    match prefix {
        "STO" => return "Étoile de type O : une géante bleue extrêmement chaude et lumineuse, des dizaines de fois plus massive que le Soleil, qui brûle son combustible en quelques millions d'années seulement.",
        "STB" => return "Étoile de type B : bleu-blanc, très chaude et lumineuse. Ces étoiles massives vivent peu et finissent souvent en supernova.",
        "STA" => return "Étoile de type A : blanche, plus chaude et deux fois plus massive que le Soleil, comme Sirius ou Véga.",
        "STF" => return "Étoile de type F : blanc-jaune, un peu plus chaude et plus massive que le Soleil, stable pendant quelques milliards d'années.",
        "STK" => return "Étoile de type K : une naine orange, plus petite et plus froide que le Soleil, très stable et très longue à vivre ; ses planètes sont parmi les plus propices à la vie.",
        "STM" => return "Naine rouge de type M : l'étoile la plus répandue de la galaxie, petite, froide et peu lumineuse, qui peut briller des milliers de milliards d'années. Ses éruptions peuvent toutefois balayer ses planètes.",
        "GRG" => return "Géante rouge : une étoile en fin de vie qui a épuisé l'hydrogène de son cœur et s'est enflée jusqu'à des centaines de fois sa taille ; sa surface froide est agitée d'immenses cellules de convection.",
        "SGB" => return "Supergéante bleue : l'une des étoiles les plus massives et lumineuses qui soient, promise à une explosion en supernova.",
        "NBL" => return "Naine blanche : le cœur mis à nu d'une étoile morte, de la taille de la Terre mais aussi massif que le Soleil. Elle ne produit plus d'énergie et refroidit lentement pendant des milliards d'années.",
        "NEU" => return "Étoile à neutrons : le résidu ultra-dense de l'effondrement d'une étoile massive. Une cuillère de sa matière pèserait des milliards de tonnes ; elle tourne sur elle-même des centaines de fois par seconde.",
        "NBR" => return "Naine brune : trop massive pour être une planète, pas assez pour allumer la fusion de l'hydrogène comme une vraie étoile. Elle rougeoie encore de la chaleur de sa formation, sous des nuages de silicates et de fer.",
        _ => {}
    }
    match kind {
        "TER" => "Planète tellurique tempérée : un monde rocheux comme la Terre, avec des continents, des océans d'eau liquide et une atmosphère d'azote et d'oxygène. Les températures y permettent l'eau liquide, et donc la vie.",
        "ATO" => "Monde d'archipels : un océan presque planétaire, parsemé d'îles volcaniques et d'atolls coralliens sur les sommets de volcans engloutis.",
        "EXO" => "Planète tellurique à la chimie inhabituelle : végétation, ciel ou océans prennent des couleurs inattendues, signe d'une autre biochimie ou d'autres minéraux.",
        "DES" => "Monde désertique : l'eau y a presque disparu. Mers de dunes, plateaux érodés par le vent et lits de rivières fossiles.",
        "GLA" => "Monde glaciaire : la planète est prise par les glaces, inlandsis, banquise et glaciers. Seule une bande proche de l'équateur dégèle.",
        "LAV" => "Planète en fusion, trop jeune ou trop chauffée pour refroidir : des mers de lave sous une croûte fragile qui se brise sans cesse, des volcans en éruption permanente.",
        "LUN" => "Corps rocheux sans atmosphère, façonné par les impacts : cratères de toutes tailles, mers de basalte figé, régolithe gris. Sans air ni eau, rien n'efface ses cicatrices.",
        "MAR" => "Monde marécageux : chaud et très humide, couvert de marais, de deltas et de forêts inondées.",
        "GAZ" => "Géante gazeuse d'hydrogène et d'hélium, sans surface solide : on voit le sommet de ses nuages, étirés en bandes par une rotation rapide et des vents de centaines de km/h.",
        "JOV" => "Géante de type Jupiter : bandes très contrastées de zones claires et de ceintures sombres, grandes tempêtes ovales qui durent des siècles.",
        "CHA" => "Jupiter chaud : une géante gazeuse si proche de son étoile que son atmosphère dépasse 1000 °C et rougeoie d'elle-même. Elle n'a pas pu se former là : elle a migré vers l'intérieur.",
        "NEP" => "Géante de glace : un épais manteau d'eau, d'ammoniac et de méthane sous une atmosphère d'hydrogène ; le méthane absorbe le rouge et lui donne sa teinte bleue.",
        "OCE" => "Monde océan : un océan planétaire de plusieurs centaines de kilomètres de profondeur couvre presque tout ; seules quelques îles émergent.",
        "JUN" => "Monde jungle : chaud et humide d'un pôle à l'autre, dominé par des forêts denses, de grands fleuves et des pluies constantes.",
        "TOX" => "Monde toxique : son atmosphère acide et soufrée, ses mers chargées d'acides et ses sols décolorés le rendent hostile à toute vie terrestre.",
        "ROU" => "Monde rouillé : froid et sec, rougi par les oxydes de fer, sous une atmosphère ténue de gaz carbonique, comme Mars.",
        "AST" => "Astéroïde : trop petit pour s'arrondir sous sa propre gravité. Un bloc irrégulier, criblé de cratères et couvert de poussière, vestige de la formation du système.",
        "EUR" => "Lune glacée : une coquille de glace, fracturée par les marées de sa planète, recouvre sans doute un océan d'eau liquide. Les fissures laissent remonter des sels qui les teintent de brun-rouge.",
        "SOU" => "Lune volcanique soufrée : malaxée par les marées de sa planète, elle est le corps le plus volcanique du système. Ses volcans projettent du soufre qui retombe en jaune, en orange et en givre blanc.",
        "BRU" => "Monde brumeux : une épaisse brume d'hydrocarbures, comme sur Titan, cache presque toute la surface, où peuvent couler des rivières de méthane.",
        "FOU" => "Monde fournaise : couvert de volcans et de fissures en éruption sous une atmosphère enfumée.",
        "PLU" => "Planète naine glacée des confins : glaces d'azote, de méthane et de monoxyde de carbone, teintées de brun-rouge par les tholins, des composés organiques formés par la lumière.",
        "TID" => "Monde verrouillé : une face toujours tournée vers l'étoile, brûlante, l'autre plongée dans une nuit glacée éternelle. La vie se tiendrait sur la bande du terminateur.",
        "CAL" => "Planète calcinée : si proche de son étoile que sa face éclairée est un océan de lave, tandis que sa face nocturne s'est figée en verre noir.",
        "VEN" => "Monde de serre : un couvert total de nuages d'acide sulfurique sur une atmosphère de gaz carbonique. Au sol, la pression écrase et la chaleur ferait fondre le plomb.",
        "CAR" => "Planète carbonée : plus riche en carbone qu'en oxygène. Sols de graphite, mers de goudron, et peut-être des couches de diamant en profondeur.",
        "CHT" => "Planète chthonienne : le noyau mis à nu d'une ancienne géante gazeuse, dont l'étoile trop proche a soufflé toute l'atmosphère. Il reste une boule de fer et de roche brûlante.",
        "HYC" => "Monde hycéen : un océan planétaire sous une épaisse atmosphère d'hydrogène, plus grand que la Terre. Un candidat sérieux pour la vie microbienne.",
        "ECU" => "Écuménopolis continentale : une civilisation a bâti chaque continent d'un rivage à l'autre. Plus une forêt, plus une plaine : des districts aux plans tracés, des avenues, des tours, et des mers restées libres entre les terres. La nuit, les continents s'allument.",
        "ECT" => "Écuménopolis totale : la planète entière n'est plus qu'une ville, comme Coruscant. Mers, lacs et fleuves ont disparu sous les plates-formes, il n'y reste ni forêt ni parc ; le relief d'origine ne se devine plus qu'aux ondulations de la ville qui le recouvre. Sa face nocturne ne connaît jamais l'obscurité : de vastes nappes de lumière orangée sur une rumeur rouge sombre.",
        "STG" => "Étoile de type G, comme le Soleil : jaune, stable pendant une dizaine de milliards d'années.",
        _ => "Un corps du catalogue de planetgen.",
    }
}

/// The "what is this planet" section: kind, catalogue variant, and what this one is like.
pub fn about(ui: &mut egui::Ui, p: &Preset, stats: Option<&MapStats>) {
    let f = facts(p);
    let (kind, prefix) = planetgen_core::physics_kind(p);
    let mut lines: Vec<String> = vec![kind_text(kind, prefix).to_string()];
    if let Ok((a, _)) = parse_code(&p.code) {
        if a.prefix != a.kind && !matches!(a.prefix, "STO" | "STB" | "STA" | "STF" | "STK" | "STM" | "GRG" | "SGB" | "NBL" | "NEU" | "NBR") {
            let what = crate::variants::variant_text(a.prefix).unwrap_or("");
            lines.push(format!("Variante « {} » ({}) : {what}", a.name, a.family.to_lowercase()).trim_end_matches([' ', ':']).to_string());
        }
    }
    let mut more = Vec::new();
    if let Some((n, c)) = f.plates {
        more.push(format!("Sa croûte est découpée en {n} plaques tectoniques, dont {c} portent des continents ; leurs collisions dressent les chaînes de montagnes, leurs écartements ouvrent dorsales et rifts."));
    }
    if let Some(st) = stats {
        if p.liquid.level > -0.4 && p.liquid.emission <= 0.0 && st.liquid > 0.01 {
            more.push(format!("Les mers couvrent {} % de sa surface et les glaces {} %.", num(st.liquid as f64 * 100.0, 0), num(st.ice as f64 * 100.0, 0)));
        } else if st.ice > 0.05 {
            more.push(format!("Les glaces couvrent {} % de sa surface.", num(st.ice as f64 * 100.0, 0)));
        }
    }
    if p.liquid.emission > 0.0 && !p.gas.enabled {
        more.push(format!("Sa lave la plus fraîche atteint environ {} °C.", num(p.liquid.lava_temperature as f64 - 273.15, 0)));
    }
    if p.palette.biolum > 0.0 && p.liquid.emission <= 0.0 && !p.gas.enabled && !p.stellar.enabled {
        more.push("Sa vie est bioluminescente : la nuit, tapis fongiques, réseaux de mycélium et efflorescences de plancton côtier s'illuminent d'une lumière froide qui pulse lentement.".into());
    }
    if p.city.coverage > 0.0 && !p.gas.enabled && !p.stellar.enabled && p.liquid.emission <= 0.0 {
        let plan = match p.city.layout {
            1 => "dessinent des anneaux concentriques autour de mégastructures, coupés d'avenues rayonnantes",
            2 => "sont des ruches d'îlots hexagonaux, une tour ronde au cœur de chacun",
            3 => "sont des damiers de longs îlots, traversés de boulevards en diagonale",
            4 => "sont de vieilles villes aux rues irrégulières",
            5 => "ne se distinguent plus : vue d'orbite, la ville est un gravier de constructions sans rues visibles, de toutes tailles et de toutes nuances",
            _ => "mêlent anneaux concentriques autour de mégastructures, ruches hexagonales, damiers et vieilles villes",
        };
        let extent = if p.city.coverage >= 0.999 && p.city.oceans >= 0.999 {
            "La ville couvre toute la planète, mers comprises".to_string()
        } else if p.city.coverage >= 0.999 && p.city.oceans > 0.0 {
            "La ville couvre toutes les terres et a gagné les mers peu profondes".to_string()
        } else if p.city.coverage >= 0.999 {
            "La ville couvre toutes les terres".to_string()
        } else {
            format!("De grandes métropoles couvrent environ {} % des terres, surtout le long des côtes et dans les plaines", num(p.city.coverage as f64 * 100.0, 0))
        };
        more.push(format!("{extent}. Ses districts {plan} ; des corridors de transport les séparent. La nuit, ses avenues et ses tours s'allument."));
        if p.city.monuments > 0.0 {
            let shape = match p.city.mega_shape {
                1 => "triangles emboîtés autour de phares, des tours à leurs sommets",
                2 => "carrés emboîtés autour de phares",
                3 => "hexagones emboîtés autour de phares",
                4 => "cercles, triangles, carrés et hexagones emboîtés autour de phares",
                _ => "anneaux concentriques autour de phares",
            };
            more.push(format!("Des mégastructures s'y superposent : {shape}, arcs géants qui traversent des régions entières, tous reliés en réseau par de longues liaisons droites, dorés le jour, lumineux la nuit."));
        }
        if p.city.hex_grid > 0 {
            more.push(format!("Toute la planète est découpée en {} cellules hexagonales murées d'or, une tour à chaque jonction ; douze d'entre elles, dont celles des pôles, sont des pentagones, comme l'exige la sphère.", hex_grid_cells(p.city.hex_grid)));
        }
    }
    if p.gas.enabled && p.gas.glow > 0.0 {
        more.push(format!("Sa chaleur interne la fait rougeoyer, vers {} K dans les couches profondes.", num(p.gas.glow_temperature as f64, 0)));
    }
    if f.tidally_locked && !p.stellar.enabled {
        more.push("Elle tourne en rotation synchrone : une face toujours au jour, l'autre toujours à la nuit.".into());
    }
    if !p.gas.enabled && !p.stellar.enabled && p.atmosphere.enabled && p.clouds.opacity > 0.0 && p.clouds.coverage >= 0.95 {
        more.push("Un couvert nuageux total cache entièrement son sol.".into());
    }
    if p.rings.enabled {
        more.push("Elle est entourée d'un système d'anneaux de glace et de poussière.".into());
    }
    lines.extend(more);

    // Habitability, for bodies with a surface.
    if !p.stellar.enabled {
        let verdict = if p.gas.enabled {
            "Habitabilité : aucune surface où se poser ; seules des couches nuageuses tempérées pourraient, en théorie, abriter des micro-organismes flottants."
        } else {
            let t = f.temp_mean;
            let water = p.liquid.level > -0.4 && p.liquid.emission <= 0.0;
            let air = f.pressure_bar.unwrap_or(0.0);
            if p.liquid.emission > 0.0 {
                "Habitabilité : nulle, la surface est en fusion."
            } else if air < 0.05 {
                "Habitabilité : pas d'atmosphère respirable ni protectrice ; la vie ne pourrait survivre que sous la surface."
            } else if air > 20.0 {
                "Habitabilité : pression écrasante et chaleur extrême, hostile à toute vie connue."
            } else if water && (255.0..=320.0).contains(&t) {
                "Habitabilité : favorable. Températures douces et eau liquide en surface."
            } else if water && t < 255.0 {
                "Habitabilité : rude et froide ; la vie se tiendrait près de l'équateur ou sous la glace."
            } else if t > 320.0 {
                "Habitabilité : trop chaude pour la vie terrestre, sauf des organismes extrêmophiles."
            } else {
                "Habitabilité : marginale, l'eau liquide y est rare."
            }
        };
        lines.push(verdict.to_string());
    }

    ui.add_space(6.0);
    ui.label(egui::RichText::new(if p.stellar.enabled { "Qu'est-ce que cette étoile ?" } else { "Qu'est-ce que cette planète ?" }).strong());
    for l in lines {
        ui.label(l);
        ui.add_space(2.0);
    }
}
