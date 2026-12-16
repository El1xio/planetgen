"""Builds crates/planetgen-core/src/catalogue.json: the catalogue of planet, moon and star types.

Each entry is a base archetype (one of the hand-made presets) plus the few settings that make
the type what it is. Run from the repository root:  python scripts/catalogue.py

The planet families follow the "Planetary Diversity" type list (continental, ocean, tropical,
desert, arid, savannah, arctic, tundra, alpine, volcanic, uncommon, uninhabitable), plus Gaia
worlds, brown dwarfs and stars by spectral class. The names come from that list; the look of each
type is an interpretation of its name.
"""

import json
import pathlib

BUILTIN = {"TER", "ATO", "EXO", "DES", "GLA", "LAV", "LUN", "MAR", "GAZ", "CHA", "OCE", "JUN", "TOX",
           "ROU", "NEP", "AST", "EUR", "SOU", "BRU", "FOU", "PLU", "JOV", "TID", "CAL", "VEN", "CAR",
           "CHT", "HYC", "STG"}

entries = []


def pal(beach, dry, wet, high, rock, snow=None, fracture=None):
    p = {"beach": beach, "lowland_dry": dry, "lowland_wet": wet, "highland": high, "rock": rock}
    if snow:
        p["snow"] = snow
    if fracture:
        p["fracture"] = fracture
    return p


def add(prefix, name, family, base, **patch):
    entries.append({"prefix": prefix, "name": name, "family": family, "base": base, "patch": patch})


# ------------------------------------------------------------------ wet worlds: continental
F = "Humides — continentaux"
add("RET", "Rétinienne", F, "TER", palette=pal("#d8b8a0", "#b0607a", "#6e1f4c", "#8a5068", "#5a4048"),
    clouds={"coverage": 0.36})
add("FOR", "Forestière", F, "TER", palette=pal("#c8b88a", "#4e6e2a", "#173d18", "#3a5428", "#4e4a3e"),
    climate={"moisture_frequency": 3.0, "pole_temperature": -0.2}, clouds={"coverage": 0.4})
add("LAC", "Lacustre", F, "TER", terrain={"continents": 0.35, "warp": 0.95, "frequency": 2.2},
    liquid={"level": -0.06}, palette=pal("#c8b890", "#7a8a4a", "#2f6030", "#5a6044", "#4e4a40"))
add("TIE", "Tiède", F, "TER", palette=pal("#d0c090", "#8a8a48", "#4a6a2c", "#6e6448", "#5a5244"),
    climate={"equator_temperature": 1.3, "pole_temperature": 0.1}, atmosphere={"haze": 1.0})
add("MYC", "Champignonnière", F, "TER", palette=pal("#c4b0a0", "#9a7a8e", "#5e3e5e", "#8a6a7a", "#4a3e44"),
    clouds={"coverage": 0.4}, atmosphere={"haze": 1.1})
add("SAK", "Sakura", F, "TER", palette=pal("#ecd8c8", "#e8a8c0", "#c8608e", "#a07080", "#6a5a5e"),
    climate={"pole_temperature": -0.15})
add("MOU", "Moussue", F, "TER", terrain={"ridged": 0.15, "warp": 0.6},
    palette=pal("#c8c090", "#a8b848", "#6a8a24", "#7a8a44", "#5a5a44"), clouds={"coverage": 0.4})
add("MAI", "Marais", F, "TER", liquid={"level": 0.0, "shallow": "#5a7a4a", "deep": "#203a2a", "depth_fade": 0.05},
    terrain={"ridged": 0.1, "continents": 0.4, "warp": 0.8},
    palette=pal("#7a7650", "#6a7a3a", "#2f4e26", "#58603a", "#4a4a38"), atmosphere={"haze": 1.6})
add("CRT", "Carotène", F, "TER", palette=pal("#e0c8a0", "#e08a3a", "#b0501c", "#9a6440", "#5a4434"))
add("MEG", "Mégaflore (rare)", F, "TER", palette=pal("#b8a878", "#2e6a2a", "#0e3412", "#244a20", "#3e3a30"),
    climate={"moisture_frequency": 2.0, "pole_temperature": 0.1}, clouds={"coverage": 0.48, "thickness": 0.012})
add("PET", "Bois pétrifiés (rare)", F, "TER", palette=pal("#b8aa96", "#8e8478", "#6a6058", "#9a9086", "#4e4844"),
    clouds={"coverage": 0.24})

# ------------------------------------------------------------------ wet worlds: ocean
F = "Humides — océaniques"
add("CAS", "Cascadienne", F, "OCE", palette=pal("#a8a088", "#3e6a3a", "#173a20", "#3a4a36", "#3e403c"),
    clouds={"coverage": 0.51, "cyclones": 0.8}, climate={"pole_temperature": -0.5})
add("CRA", "Escarpée", F, "OCE", terrain={"ridged": 0.85, "frequency": 2.8},
    palette=pal("#9a948a", "#6a6a5a", "#4a5a40", "#7a7a74", "#4a4846"))
add("MRC", "Marécageuse", F, "OCE", liquid={"shallow": "#4f7a55", "deep": "#1d3b33", "depth_fade": 0.06},
    palette=pal("#6e7050", "#5a6a3a", "#2a4a26", "#4a5034", "#3e4036"), atmosphere={"haze": 1.5})
add("BRM", "Brumes", F, "OCE", atmosphere={"haze": 3.0, "density": 1.6},
    clouds={"coverage": 0.6, "thickness": 0.005})
add("VAR", "Varech", F, "OCE", liquid={"shallow": "#3a7a5a", "deep": "#0e3030"},
    palette=pal("#a89a70", "#5a6a34", "#2e4a22", "#4e5034", "#3e3e34"))
add("ALG", "Algues roses", F, "OCE", liquid={"shallow": "#e07aa8", "deep": "#4a1238", "depth_fade": 0.16},
    palette=pal("#e8c8c0", "#b8789a", "#7a3a5e", "#8a6070", "#4e3a44"))
add("COL", "Colonnaire", F, "OCE", terrain={"ridged": 0.9, "frequency": 3.2, "craters": 0.0},
    palette=pal("#4a4848", "#3a3a3c", "#2c3a2c", "#4a4a4e", "#1e1e22"))
add("FLA", "Flaques de marée", F, "OCE", liquid={"level": 0.12, "depth_fade": 0.24, "shallow": "#3ac0d0"},
    terrain={"continents": 0.3, "frequency": 3.0})
add("BAR", "Bernacles", F, "OCE", palette=pal("#e8e0d0", "#b8a890", "#7a7060", "#c8c0b0", "#6a6258"),
    terrain={"ridged": 0.6, "frequency": 3.4})
add("REC", "Récifs (rare)", F, "OCE", liquid={"level": 0.2, "shallow": "#30e0d0", "deep": "#08305a", "depth_fade": 0.2},
    terrain={"frequency": 3.4, "continents": 0.3})
add("ARC", "Archipel (rare)", F, "OCE", terrain={"frequency": 4.0, "continents": 0.25, "warp": 0.9},
    liquid={"level": 0.12})

# ------------------------------------------------------------------ wet worlds: tropical
F = "Humides — tropicaux"
add("TAT", "Atoll tropical", F, "ATO", clouds={"coverage": 0.36, "cyclones": 0.7})
add("MAN", "Mangrove", F, "JUN", liquid={"level": 0.02, "shallow": "#5a8060", "deep": "#183a3a", "depth_fade": 0.04},
    terrain={"ridged": 0.1, "warp": 0.9}, palette=pal("#6e6a48", "#3e6a2a", "#183e1a", "#3a5028", "#3a3a30"))
add("TEP", "Tepuys", F, "JUN", terrain={"ridged": 0.95, "canyons": 0.8, "frequency": 2.6},
    palette=pal("#c8a880", "#4a7a2a", "#1e4a1a", "#a06a48", "#6a4434"))
add("CEN", "Cénotes", F, "JUN", terrain={"canyons": 0.5, "craters": 0.15}, liquid={"level": -0.12})
add("FON", "Fongique tropicale", F, "JUN", palette=pal("#d0b090", "#d07a3a", "#8a3a5a", "#a05a4a", "#4a3a3a"))
add("AER", "Aérienne", F, "JUN", atmosphere={"haze": 1.6, "density": 1.4, "height": 0.09},
    clouds={"coverage": 0.55, "thickness": 0.02, "cyclones": 0.6})
add("NEN", "Nénuphars", F, "JUN", liquid={"level": 0.1, "shallow": "#5a9a3a", "deep": "#1e4a28", "depth_fade": 0.05})
add("OBS", "Obsidienne", F, "JUN", terrain={"volcanoes": 0.7, "ridged": 0.7},
    palette=pal("#3a3638", "#2a5a2a", "#123418", "#1e1c22", "#0e0c10"))
add("ORA", "Orageuse", F, "JUN", clouds={"coverage": 0.65, "cyclones": 1.0, "thickness": 0.018, "density": 1.4})
add("GEO", "Géothermique (rare)", F, "JUN", terrain={"volcanoes": 0.8, "fractures": 0.3},
    liquid={"shallow": "#40d0b0", "deep": "#10405a"},
    palette=pal("#e0d090", "#c0a040", "#3a7a3a", "#9a7a4a", "#5a4a3a", fracture="#e0c040"),
    atmosphere={"haze": 1.8})
add("BIO", "Bioluminescente (rare)", F, "JUN", liquid={"shallow": "#20e0c0", "deep": "#06283a", "emission": 0.35},
    palette=pal("#b0c0a0", "#2a6a5a", "#0e3a3a", "#2a4a4a", "#1e2a2e"))

# ------------------------------------------------------------------ dry worlds: desert
F = "Secs — déserts"
add("DUN", "Dunes", F, "DES", terrain={"ridged": 0.3})
add("OAS", "Oasis", F, "DES", liquid={"level": -0.3, "shallow": "#3aa0a0", "deep": "#0e3a5a"},
    palette=pal("#e0c088", "#d0a868", "#5a8a3a", "#a87850", "#7a5238"))
add("OUT", "Outback", F, "DES", palette=pal("#d88a50", "#c0602e", "#9a4a24", "#8a4428", "#5a2e1e"))
add("CTE", "Côtière", F, "DES", liquid={"level": -0.05, "shallow": "#40b0c0", "deep": "#0e3a6a"},
    palette=pal("#e8d0a0", "#d8b078", "#b89058", "#a87850", "#7a5238"))
add("FNG", "Fongique", F, "DES", palette=pal("#c8b8b0", "#9a8090", "#7a5a70", "#8a7078", "#4e4048"))
add("FER", "Sables ferreux", F, "DES", palette=pal("#4a4a50", "#3a3a40", "#2e2e34", "#5a565a", "#1e1e22"))
add("CAC", "Cactus", F, "DES", palette=pal("#e0c890", "#c8a870", "#6a8a4a", "#a88058", "#6e5038"))
add("POU", "Poussière", F, "DES", palette=pal("#d8d0c0", "#c8bca8", "#b0a490", "#a89c88", "#7a7266"),
    atmosphere={"haze": 2.0})
add("SOD", "Sodalite", F, "DES", palette=pal("#a8b0d8", "#4a5aa0", "#2e3a7a", "#6a7ab8", "#1e2448"))
add("SEL", "Salines (rare)", F, "DES", liquid={"level": 0.0}, climate={"boiling": 0.4, "equator_temperature": 1.6},
    palette=pal("#f0ece0", "#e0d8c4", "#cfc4ac", "#c8bca4", "#8a8070"))
add("AQU", "Aquifère (rare)", F, "DES", liquid={"level": -0.22, "shallow": "#3a9ab0", "deep": "#0e3a5a"},
    palette=pal("#e0c890", "#c8a870", "#4a7a3a", "#a87850", "#6e5038"), climate={"moisture_frequency": 4.0})

# ------------------------------------------------------------------ dry worlds: arid
F = "Secs — arides"
ARID = {"liquid": {"level": -0.2, "shallow": "#3a9ab0", "deep": "#0e3a5a"}}
add("MES", "Mésa", F, "DES", terrain={"canyons": 0.85, "ridged": 0.8},
    palette=pal("#e0a070", "#c86a3a", "#a85a34", "#9a4a2a", "#6a3220"), **ARID)
add("DBR", "Désert de brouillard", F, "DES", atmosphere={"haze": 2.4, "density": 1.3},
    liquid={"level": -0.08, "shallow": "#5aa0b0", "deep": "#1a4060"}, clouds={"coverage": 0.32, "thickness": 0.004})
add("MED", "Méditerranéenne", F, "DES", liquid={"level": -0.04, "shallow": "#30a0c8", "deep": "#0a2e60"},
    palette=pal("#e8d8b0", "#b0a060", "#6a7a3a", "#a08a60", "#7a6a50"), clouds={"coverage": 0.19})
add("BAD", "Badlands", F, "DES", terrain={"canyons": 0.9, "ridged": 0.7},
    palette=pal("#d8b8a0", "#a87a6a", "#8a5a4e", "#b8988a", "#5a3e36"), **ARID)
add("SUC", "Succulentes", F, "DES", palette=pal("#d8c8a0", "#88a878", "#4a7a5a", "#a09070", "#6a5a48"), **ARID)
add("STR", "Striée", F, "DES", terrain={"canyons": 0.7},
    palette=pal("#e8d0b0", "#d08a6a", "#a85a4a", "#e0c0a0", "#7a4a3a"), **ARID)
add("AME", "Améthyste", F, "DES", palette=pal("#d8c0e0", "#9a70b8", "#6a4a90", "#b090d0", "#3a2a50"), **ARID)
add("PRI", "Primordiale (rare)", F, "DES", terrain={"volcanoes": 0.8, "ridged": 0.7},
    liquid={"level": -0.1, "shallow": "#4a9a8a", "deep": "#103a3a"},
    palette=pal("#a89070", "#6a7a3a", "#2e5a2a", "#5a4a3a", "#2e2622"), atmosphere={"haze": 1.6})
add("COR", "Corallienne (rare)", F, "DES", liquid={"level": -0.06, "shallow": "#40e0d0", "deep": "#0a3a6a", "depth_fade": 0.2},
    palette=pal("#f0c8b8", "#e89a8a", "#c86a6a", "#d8a090", "#8a5a50"))

# ------------------------------------------------------------------ dry worlds: savannah
F = "Secs — savanes"
SAV = {"climate": {"equator_temperature": 1.3, "pole_temperature": 0.0}}
add("STE", "Steppe", F, "TER", palette=pal("#d0c098", "#a8a070", "#7a7a4a", "#8a7a5a", "#5a5244"), **SAV)
add("PRA", "Prairie", F, "TER", palette=pal("#e0c890", "#c8b058", "#8a9a3a", "#9a8a5a", "#5e5444"), **SAV)
add("VEL", "Veld", F, "TER", palette=pal("#d8c088", "#b8a050", "#6a8a34", "#8a7a50", "#5a5040"), **SAV)
add("SEM", "Semi-aride", F, "TER", palette=pal("#e0c8a0", "#c8a878", "#8a8a50", "#a88a60", "#6a5644"),
    liquid={"level": -0.12}, **SAV)
add("TRE", "Trembles", F, "TER", palette=pal("#e0d0a0", "#e0c050", "#c8b040", "#a89a6a", "#6a6050"), **SAV)
add("GRE", "Grès", F, "TER", palette=pal("#e8b890", "#c87a50", "#9a8a4a", "#b0603a", "#6a3a26"), **SAV)
add("TUR", "Turquoise", F, "TER", palette=pal("#c8d8c8", "#5ab0a0", "#2a8a7a", "#5a8a7a", "#3a4a48"), **SAV)
add("CLC", "Calcite", F, "TER", palette=pal("#f0ece0", "#e0d8c0", "#b8b890", "#d8d0c0", "#9a9488"), **SAV)
add("MOS", "Mousson", F, "TER", palette=pal("#d0c090", "#8aa04a", "#3a7a2a", "#7a7a4a", "#5a5244"),
    clouds={"coverage": 0.55, "cyclones": 0.8}, **SAV)
add("HAR", "Herbes d'argent", F, "TER", palette=pal("#d8d8d0", "#c0c4bc", "#8a9a8a", "#a8aca4", "#5e605c"), **SAV)
add("DOL", "Dolines (rare)", F, "TER", terrain={"canyons": 0.6, "craters": 0.2}, liquid={"level": -0.1},
    palette=pal("#d8c898", "#b0a060", "#6a8a3a", "#8a7a5a", "#5a5244"), **SAV)
add("SUP", "Supercontinent (rare)", F, "TER", terrain={"continents": 1.0, "frequency": 1.1},
    liquid={"level": -0.25}, palette=pal("#e0c898", "#b89a60", "#6a8a3a", "#8a7454", "#5a4e40"), **SAV)

# ------------------------------------------------------------------ cold worlds: arctic
F = "Froids — arctiques"
add("FRI", "Frigide", F, "GLA", climate={"equator_temperature": -0.2, "pole_temperature": -1.2})
add("GLC", "Glaciaire", F, "GLA", terrain={"ridged": 0.8}, palette=pal("#d8e4ec", "#c8d8e4", "#b0c8d8", "#e8f0f4", "#8a98a8"))
add("ANT", "Antarctique", F, "GLA", climate={"equator_temperature": 0.0, "pole_temperature": -1.0},
    liquid={"level": -0.1})
add("EOL", "Éolienne", F, "GLA", liquid={"level": -2.0}, terrain={"ridged": 0.2},
    palette=pal("#e8ecf0", "#dce4ec", "#cfd8e2", "#f0f4f8", "#9aa4b0"), clouds={"coverage": 0.16})
add("PIC", "Pics de glace", F, "GLA", terrain={"ridged": 1.0, "frequency": 2.8, "bump": 9.0})
add("CRV", "Crevasses", F, "GLA", terrain={"fractures": 0.7}, palette=pal("#d8e4ec", "#c8d8e4", "#b0c8d8", "#e8f0f4", "#7a8a9a", fracture="#3a5a7a"))
add("DUG", "Dunes de glace", F, "GLA", liquid={"level": -2.0}, terrain={"ridged": 0.1, "craters": 0.0},
    palette=pal("#eef2f6", "#e4eaf0", "#d6dee8", "#f4f6f8", "#a8b0ba"))
add("FES", "Sources ferreuses", F, "GLA", terrain={"fractures": 0.6, "volcanoes": 0.3},
    palette=pal("#e0dcd8", "#d8d0cc", "#c8bcb4", "#ece8e4", "#7a5a48", fracture="#a04a28"))
add("LSG", "Lacs supraglaciaires", F, "GLA", climate={"equator_temperature": 0.35, "pole_temperature": -0.4},
    liquid={"level": 0.0, "shallow": "#40b8e8", "deep": "#103a7a"})
add("TEM", "Tempêtes (rare)", F, "GLA", clouds={"coverage": 0.63, "cyclones": 1.0, "thickness": 0.016})
add("ICE", "Icebergs (rare)", F, "GLA", liquid={"level": 0.25},
    climate={"equator_temperature": 0.3, "pole_temperature": -0.6})

# ------------------------------------------------------------------ cold worlds: tundra
F = "Froids — toundras"
TUN = {"climate": {"equator_temperature": 0.5, "pole_temperature": -0.7, "freezing": 0.0}}
add("TOU", "Tourbière", F, "GLA", palette=pal("#8a7a5a", "#6a5a3a", "#4a4026", "#7a6a50", "#3e3628"),
    liquid={"level": 0.0, "shallow": "#5a6a4a", "deep": "#1e2a22"}, **TUN)
add("MYE", "Mycélium", F, "GLA", palette=pal("#e0dcd0", "#cfc8b8", "#b8ae9c", "#d8d2c4", "#7a7266"), **TUN)
add("BOU", "Boue", F, "GLA", palette=pal("#7a6a50", "#6a5a40", "#4e4230", "#7a6a54", "#3a3226"), **TUN)
add("BAS", "Basalte", F, "GLA", palette=pal("#4a4a4c", "#3a3a3e", "#2e3430", "#505054", "#1e1e22"), **TUN)
add("TUY", "Tuya", F, "GLA", terrain={"volcanoes": 0.6}, palette=pal("#8a8478", "#6e7a5a", "#4a5a40", "#8a8a80", "#3e3c38"), **TUN)
add("CRY", "Cryovolcanique", F, "GLA", terrain={"volcanoes": 0.8, "fractures": 0.3},
    palette=pal("#c8d8e0", "#b0c4d0", "#9ab0c0", "#d8e4ec", "#5a6a7a", fracture="#7ab8e0"), **TUN)
add("LIS", "Lisière", F, "GLA", palette=pal("#a09878", "#5a6a3a", "#1e3e24", "#6a6a50", "#4a4a40"), **TUN)
add("TBE", "Tourbes", F, "GLA", palette=pal("#6a5a40", "#5a4a30", "#3a2e1e", "#6a5a44", "#2e281e"), **TUN)
add("TRA", "Travertin", F, "GLA", palette=pal("#f0e8d4", "#e4d8bc", "#c8b89a", "#ece2cc", "#9a8a70"), **TUN)
add("CFL", "Cryoflore (rare)", F, "GLA", palette=pal("#c8e0e8", "#7ab8d0", "#3a7ab0", "#9ac8e0", "#3a4a5a"), **TUN)
add("LIC", "Lichens (rare)", F, "GLA", palette=pal("#c8b890", "#d0902a", "#6a8a3a", "#a87a4a", "#4a4436"), **TUN)

# ------------------------------------------------------------------ cold worlds: alpine
F = "Froids — alpins"
ALP = {"terrain": {"ridged": 0.85, "frequency": 2.0}, "climate": {"equator_temperature": 0.7, "pole_temperature": -0.7, "lapse_rate": 3.2}}
add("BOR", "Boréale", F, "TER", palette=pal("#b0a890", "#3a5a34", "#173a22", "#4a5040", "#4a4840"), **ALP)
add("NEI", "Neigeuse", F, "TER", climate={"equator_temperature": 0.3, "pole_temperature": -1.0, "lapse_rate": 3.2},
    terrain={"ridged": 0.85})
add("HTE", "Hautes terres", F, "TER", palette=pal("#b8a888", "#7a7a50", "#4a6a34", "#8a7a64", "#5a5248"), **ALP)
add("FDU", "Forêt des dunes", F, "TER", terrain={"ridged": 0.3},
    palette=pal("#e0c890", "#c8a870", "#2e5a2a", "#a08a60", "#5a4e40"),
    climate={"equator_temperature": 0.8, "pole_temperature": -0.5, "lapse_rate": 3.0})
add("FJO", "Fjords", F, "TER", terrain={"ridged": 0.9, "canyons": 0.8, "frequency": 2.4},
    liquid={"level": 0.02}, climate={"equator_temperature": 0.5, "pole_temperature": -0.8, "lapse_rate": 3.2})
add("FLO", "Floraison", F, "TER", palette=pal("#e8d8d0", "#e0a8c0", "#8a5a8a", "#b08898", "#5a4e54"), **ALP)
add("TAI", "Taïga", F, "TER", palette=pal("#a8a088", "#2e4a2e", "#12301e", "#3e463a", "#3e3c38"), **ALP)
add("CRN", "Craton", F, "TER", terrain={"ridged": 0.2, "frequency": 1.4, "craters": 0.15},
    palette=pal("#d8c0b0", "#b89a8a", "#8a7a6a", "#c0a898", "#6a5850"),
    climate={"equator_temperature": 0.7, "pole_temperature": -0.7})
add("RAV", "Ravins", F, "TER", terrain={"canyons": 0.9, "ridged": 0.8}, **{"climate": ALP["climate"]})
add("GVO", "Glaciovolcanique (rare)", F, "TER", terrain={"volcanoes": 0.8, "ridged": 0.85},
    climate={"equator_temperature": 0.2, "pole_temperature": -1.0, "lapse_rate": 3.5},
    palette=pal("#5a5654", "#4a4a44", "#3a3e34", "#5e5a56", "#1e1e20"))
add("LAN", "Lanthanides (rare)", F, "TER", palette=pal("#b8c8b0", "#6a9a8a", "#3a6a6a", "#8a7aa8", "#3a3448"), **ALP)

# ------------------------------------------------------------------ volcanic
F = "Volcaniques"
add("ASH", "Cendres", F, "TER", liquid={"level": -2.0, "emission": 1.5},
    climate={"equator_temperature": 2.3, "pole_temperature": 1.7, "freezing": -5.0},
    terrain={"volcanoes": 0.9, "ridged": 0.6, "fractures": 0.3},
    palette=pal("#6a6662", "#5a5652", "#4a4644", "#6e6a66", "#2e2c2a", fracture="#c05020"),
    atmosphere={"scattering": [0.6, 0.55, 0.5], "haze": 2.2, "density": 1.2},
    clouds={"coverage": 0.36, "color": "#8a8682", "thickness": 0.012})

# ------------------------------------------------------------------ uncommon
F = "Peu communs"
add("SHH", "Superhabitable humide", F, "TER", size=1.35,
    palette=pal("#c8b888", "#4e8a2e", "#1a5a22", "#3e6a2e", "#4e4a3e"),
    climate={"equator_temperature": 1.2, "pole_temperature": 0.0, "moisture_frequency": 2.0},
    liquid={"level": 0.02}, clouds={"coverage": 0.4})
add("SHS", "Superhabitable sec", F, "DES", size=1.35, liquid={"level": -0.18, "shallow": "#3aa0b0", "deep": "#0e3a5a"},
    palette=pal("#e0c890", "#b8a060", "#6a8a3a", "#a08058", "#6e5038"))
add("SHF", "Superhabitable froid", F, "TER", size=1.35,
    climate={"equator_temperature": 0.6, "pole_temperature": -0.8},
    palette=pal("#b0a890", "#3a6a3a", "#1a4a2a", "#4a5a44", "#4a4a44"))
add("KAH", "Karstique humide", F, "JUN", terrain={"canyons": 0.8, "ridged": 0.95, "frequency": 3.2, "craters": 0.2},
    liquid={"level": -0.05})
add("KAS", "Karstique sec", F, "DES", terrain={"canyons": 0.85, "ridged": 0.95, "frequency": 3.0, "craters": 0.2},
    palette=pal("#e8dcc8", "#d8c8a8", "#c0b090", "#e0d4c0", "#8a7a66"))
add("KAF", "Karstique froid", F, "GLA", terrain={"canyons": 0.8, "ridged": 0.95, "frequency": 3.0})
add("VEH", "Verrouillée humide", F, "TID")
add("VES", "Verrouillée sèche", F, "TID", liquid={"level": -0.25}, climate={"boiling": 1.2},
    palette=pal("#e0c890", "#c8a070", "#8a7a40", "#a07850", "#6a4a30"))
add("VEF", "Verrouillée froide", F, "TID", climate={"equator_temperature": 1.4, "pole_temperature": -2.0, "boiling": 2.2})

# ------------------------------------------------------------------ gaia
F = "Gaïa"
GAIA = {"size": 1.15, "terrain": {"canyons": 0.0, "craters": 0.0},
        "clouds": {"coverage": 0.4, "cyclones": 0.5}, "atmosphere": {"haze": 0.7}}
add("GAH", "Gaïa humide", F, "TER", palette=pal("#e8d8a8", "#5aa03a", "#1e6e2a", "#3e7a34", "#5a5a48"),
    climate={"equator_temperature": 1.1, "pole_temperature": 0.05, "moisture_frequency": 2.2},
    liquid={"level": 0.04, "shallow": "#2ab0c8", "deep": "#08306a"}, **GAIA)
add("GAS", "Gaïa aride", F, "TER", palette=pal("#f0d8a0", "#c8b060", "#5a9a3a", "#a08a5a", "#6a5a44"),
    climate={"equator_temperature": 1.3, "pole_temperature": 0.2},
    liquid={"level": -0.08, "shallow": "#30c0c8", "deep": "#0a3a6a"}, **GAIA)
add("GAF", "Gaïa froide", F, "TER", palette=pal("#d0c8a8", "#4a8a4a", "#1a5a32", "#4a6a4a", "#5a5a52"),
    climate={"equator_temperature": 0.7, "pole_temperature": -0.45},
    liquid={"level": 0.02, "shallow": "#3aa8d0", "deep": "#0a2e60"}, **GAIA)

# ------------------------------------------------------------------ uninhabitable
F = "Inhabitables"
add("SER", "Monde de serre", F, "VEN", clouds={"coverage": 1.0, "color": "#e8d8b8"})
add("DIA", "Monde de diamant", F, "CAR", liquid={"level": -2.0}, atmosphere={"enabled": False},
    terrain={"fractures": 0.5, "ridged": 0.9},
    palette=pal("#c8dce8", "#b0c8d8", "#9ab4c8", "#e0eef6", "#5a6a7a", "#f4fbff", "#ffffff"),
    clouds={"coverage": 0.0, "opacity": 0.0})
add("SGL", "Subglaciaire", F, "EUR", terrain={"fractures": 0.9},
    palette=pal("#d8e4ec", "#cddce6", "#b8cad8", "#e6eef4", "#8aa0b4", "#f2f6f8", "#3a7ab0"))
add("VOL", "Volcanique", F, "LAV")
add("ETH", "Océan d'éthane", F, "BRU", liquid={"level": 0.05, "shallow": "#3a2a18", "deep": "#100a04", "roughness": 0.05})
add("HYD", "Hydrocarbures", F, "CAR", liquid={"level": 0.08, "shallow": "#4a3a20", "deep": "#120c04"},
    atmosphere={"haze": 2.2, "scattering": [0.8, 0.6, 0.3]})
add("FEM", "Monde de fer", F, "CHT", liquid={"level": -2.0, "emission": 0.0}, terrain={"fractures": 0.0, "craters": 0.7},
    palette=pal("#5e5650", "#5a3a2e", "#46302a", "#6e7278", "#2a2a2e", "#9a9ea4"))
# More hostile worlds.
add("ACI", "Monde d'acide", F, "TOX", liquid={"level": 0.05, "shallow": "#d8e060", "deep": "#6a7a10"},
    palette=pal("#e8e0b0", "#c8b070", "#9a8a50", "#b09060", "#6a5a40", "#f0ecd0"),
    atmosphere={"scattering": [0.9, 0.95, 0.35], "haze": 3.0, "density": 1.6},
    clouds={"coverage": 0.48, "color": "#e0dc90"})
add("VRE", "Monde de verre", F, "CAL", liquid={"emission": 2.0, "lava_temperature": 1700.0},
    palette=pal("#2a3040", "#1e2636", "#141a28", "#3a4458", "#0a0e16", "#5a6a88"),
    atmosphere={"scattering": [0.4, 0.6, 1.0], "haze": 2.0, "density": 0.6})
add("SAL", "Monde de sel", F, "DES", liquid={"level": 0.0, "shallow": "#e8f0f0", "deep": "#a8c0c8"},
    climate={"boiling": 1.2, "equator_temperature": 2.0, "pole_temperature": 1.2},
    palette=pal("#f4f2ec", "#e8e4d8", "#d8d0c0", "#ece8e0", "#9a9488", "#ffffff"))
add("SLF", "Mers de soufre", F, "SOU", liquid={"level": -0.05, "shallow": "#e8a020", "deep": "#8a3a08", "roughness": 0.3})
add("VAP", "Monde à vapeur", F, "OCE", liquid={"shallow": "#5a9ab0", "deep": "#1a4a6a"},
    climate={"equator_temperature": 2.4, "pole_temperature": 1.6},
    atmosphere={"scattering": [0.9, 0.92, 1.0], "haze": 3.0, "density": 2.6},
    clouds={"coverage": 0.75, "thickness": 0.016})
add("GSE", "Glace sèche", F, "PLU", palette=pal("#e8e8ea", "#d0d0d4", "#a8a8b0", "#f0f0f2", "#5a5a62", "#ffffff"))
add("ERR", "Planète errante", F, "GLA", liquid={"level": -2.0}, atmosphere={"enabled": False},
    climate={"equator_temperature": -1.5, "pole_temperature": -2.0},
    star={"intensity": 1.2, "color": "#8a90b0"},
    palette=pal("#5a6070", "#4a5060", "#3a4050", "#6a7080", "#20242c", "#8a90a0"),
    clouds={"coverage": 0.0, "opacity": 0.0})
add("IRR", "Monde irradié", F, "DES", atmosphere={"enabled": False}, terrain={"craters": 0.4},
    star={"intensity": 22.0, "color": "#ff9070"},
    palette=pal("#5a3a30", "#4a2a22", "#3a201a", "#6a4232", "#1e1210", "#7a5a4a"),
    clouds={"coverage": 0.0, "opacity": 0.0})
add("HGM", "Mers de mercure", F, "CHT", liquid={"level": -0.05, "emission": 0.0, "shallow": "#8a9096", "deep": "#4a5058", "roughness": 0.04},
    atmosphere={"enabled": True, "scattering": [0.6, 0.6, 0.65], "density": 0.3, "haze": 0.5},
    palette=pal("#4a4440", "#3e3834", "#2e2a28", "#5a544e", "#1a1816", "#6a6460", "#5a5048"))
add("TPP", "Tempêtes de poussière", F, "ROU", atmosphere={"scattering": [1.0, 0.6, 0.3], "haze": 3.2, "density": 1.4},
    clouds={"coverage": 0.5, "opacity": 0.7, "color": "#c89060", "thickness": 0.012})
add("AMM", "Océan d'ammoniac", F, "GLA", liquid={"level": 0.1, "shallow": "#9aa4b0", "deep": "#4a5262"},
    climate={"equator_temperature": -0.4, "pole_temperature": -1.2, "freezing": -2.0},
    atmosphere={"scattering": [0.7, 0.5, 1.0], "haze": 1.5},
    palette=pal("#d8d4dc", "#b8b0c0", "#9a90a8", "#c8c0d0", "#5a5464", "#f0eef4"))
add("SAN", "Mers de rouille", F, "OCE", liquid={"shallow": "#c05a30", "deep": "#5a1408"},
    palette=pal("#b87a50", "#8a4a2a", "#6a2e1a", "#9a5a3a", "#3a2218"),
    atmosphere={"scattering": [1.0, 0.7, 0.5], "haze": 1.2}, clouds={"color": "#f0d8c8"})
add("DCH", "Monde déchiré", F, "LAV", liquid={"level": -0.3, "emission": 2.5},
    terrain={"fractures": 1.0, "volcanoes": 0.9})
add("MET", "Glaces de méthane", F, "PLU", palette=pal("#8a4a3a", "#6a2e20", "#4a1e18", "#9a6a5a", "#2a1410", "#e8d8d0"))
add("GFR", "Géante froide", "Géantes et naines brunes", "GAZ")
add("GCH", "Géante chaude", "Géantes et naines brunes", "CHA")
add("GSN", "Géante sans nuages", "Géantes et naines brunes", "GAZ",
    gas={"volumetric": False, "layers": 0.0, "haze_layer": 0.0, "contrast": 1.3, "storms": 0.6},
    rings={"enabled": False})
add("NBR", "Naine brune", "Géantes et naines brunes", "CHA", size=1.6,
    gas={"glow": 0.6, "glow_temperature": 1000.0, "bands": 14.0, "turbulence": 0.8, "contrast": 1.0,
         "colors": ["#6a1838", "#24061a", "#8a2a48", "#140410"],
         "deck_color": "#3a1020", "deck_color2": "#24081a", "haze_color": "#2a0a18",
         "accent": "#e06a40", "accent2": "#6a1a5a"},
    atmosphere={"scattering": [0.35, 0.18, 0.32], "density": 0.6, "haze": 0.8})

# ------------------------------------------------------------------ stars, by spectral class
F = "Étoiles"
def star(prefix, name, temperature, size, granulation, spots, corona, brightness=1.1):
    add(prefix, name, F, "STG", size=size,
        stellar={"temperature": temperature, "granulation": granulation, "spots": spots,
                 "corona": corona, "brightness": brightness})

star("STO", "Étoile O (bleue)", 38000.0, 3.0, 40.0, 0.0, 1.6, 1.3)
star("STB", "Étoile B (bleu-blanc)", 18000.0, 2.7, 45.0, 0.05, 1.4, 1.25)
star("STA", "Étoile A (blanche)", 9000.0, 2.4, 55.0, 0.1, 1.2, 1.2)
star("STF", "Étoile F (blanc-jaune)", 6800.0, 2.2, 65.0, 0.2, 1.1)
star("STK", "Étoile K (orange)", 4600.0, 1.8, 75.0, 0.45, 0.9)
star("STM", "Naine rouge M", 3200.0, 1.3, 85.0, 0.7, 0.8, 1.0)
star("GRG", "Géante rouge", 3400.0, 3.2, 9.0, 0.4, 0.7, 1.0)
star("SGB", "Supergéante bleue", 22000.0, 3.2, 30.0, 0.0, 1.8, 1.35)
star("NBL", "Naine blanche", 16000.0, 0.35, 0.0, 0.0, 0.7, 1.3)
star("NEU", "Étoile à neutrons", 600000.0, 0.18, 0.0, 0.0, 2.2, 1.5)

# ------------------------------------------------------------------ checks and output
seen = set(BUILTIN)
for e in entries:
    assert e["prefix"] not in seen, f"duplicate prefix {e['prefix']}"
    seen.add(e["prefix"])

out = pathlib.Path(__file__).resolve().parent.parent / "crates" / "planetgen-core" / "src" / "catalogue.json"
out.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"{len(entries)} types -> {out}")
