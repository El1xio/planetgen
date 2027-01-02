"""What the generator can make: number of the kind in the program (CityForm), size in metres, height of the
roofs round it (blocks only: how deep its streets are), most triangles near, middle and far, the finest cut
for the shade, how high the blocks across the street hide the foot of what is not a block (croute; "air": it
flies, "mur": it hangs on a wall), whether people walk on it (marche: nothing there is too small), and the
parameters of its recipe (a function of the same name in recettes.py). `dessin`: the size its recipe draws it at, and
the height of its foot, which stays: all over it is brought down to the size said here (`reduire` in atelier.py)."""

from plancher_tailles import TAILLES

BLOC, TOUR, REPERE, MASSIF = (16000, 2000, 220), (14000, 2000, 220), (26000, 3000, 300), (18000, 2400, 260)

# Where the recipes of a style are looked for, in this order: recettes_<style><end>.py, for each of these ends.
SUITES = ("", "_blocs", "_tours", "_quartiers", "_plus_blocs", "_plus_tours", "_nouvelles_tours", "_sculta", "_port", "_astroports", "_gradins", "_dalle_sols", "_dalle_lieux", "_dalle_niveaux", "_place")

SORTES = {
    "court": dict(numero=0, large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "terrace": dict(numero=1, large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "works": dict(numero=2, large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "vaults": dict(numero=3, large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "deco": dict(numero=4, large=170, haut=900, toits=None, croute=72, triangles=TOUR, fin=3.0, params=dict(pas=7.0)),
    "twin": dict(numero=5, large=150, haut=700, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "fin": dict(numero=6, large=110, haut=800, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "arch": dict(numero=7, large=90, haut=450, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "needle": dict(numero=8, large=40, haut=900, toits=None, croute=72, triangles=TOUR, fin=2.0, params={}),
    "lantern_tower": dict(numero=9, large=120, haut=550, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "strata": dict(numero=10, large=200, haut=320, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "cascade": dict(numero=21, large=220, haut=300, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "shell": dict(numero=11, large=420, haut=75, toits=None, croute=20, triangles=REPERE, fin=5.0, params={}),
    "assembly": dict(numero=12, large=900, haut=260, toits=None, croute=40, triangles=REPERE, fin=8.0, params={}),
    "nave": dict(numero=13, large=700, haut=420, toits=None, croute=40, triangles=REPERE, fin=7.0, params={}),
    "speeder": dict(numero=14, large=7, haut=2, toits=None, croute="air", triangles=(1600, 230, 12), fin=0.3, params={}),
    "barge": dict(numero=15, large=45, haut=10, toits=None, croute="air", triangles=(1200, 200, 12), fin=0.9, params={}),
    "mast": dict(numero=16, large=1.2, haut=14, toits=None, triangles=(1200, 100, 16), fin=0.4, params={}),
    "bridge": dict(numero=17, large=40, haut=9, toits=None, croute="air", triangles=(1500, 120, 12), fin=0.8, params={}),
    "rail": dict(numero=18, large=8, haut=1.3, toits=None, triangles=(800, 60, 12), fin=0.4, params={}),
    "statue": dict(numero=19, large=5, haut=16, toits=None, triangles=(1500, 200, 24), fin=0.4, params={}),
    "ledge": dict(numero=22, large=46, haut=12, toits=None, croute="mur", triangles=(3000, 260, 44), fin=0.8, params={}),
    "steps": dict(numero=23, large=40, haut=4, toits=None, marche=True, triangles=(1600, 160, 24), fin=0.6, params={}),
    "plaza": dict(numero=20, large=110, haut=90, toits=90, marche=True, triangles=(60000, 2000, 220), fin=0.9, params={}),
    # More of each, the same for every style, each style with recipes of its own (recettes_<style>_blocs.py,
    # recettes_<style>_tours.py). `cousin`: the kind whose place it may take in the plan (plan.rs: PARENT).
    "bloc1": dict(numero=24, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc2": dict(numero=25, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc3": dict(numero=26, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc4": dict(numero=27, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc5": dict(numero=28, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc6": dict(numero=29, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc7": dict(numero=30, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc8": dict(numero=31, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc9": dict(numero=32, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc10": dict(numero=33, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "bloc11": dict(numero=34, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "bloc12": dict(numero=35, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "tour1": dict(numero=36, cousin="deco", large=160, haut=860, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour2": dict(numero=37, cousin="deco", large=190, haut=720, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour3": dict(numero=38, cousin="twin", large=160, haut=760, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour4": dict(numero=39, cousin="twin", large=140, haut=600, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour5": dict(numero=40, cousin="fin", large=120, haut=900, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour6": dict(numero=41, cousin="fin", large=100, haut=700, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour7": dict(numero=42, cousin="arch", large=110, haut=480, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour8": dict(numero=43, cousin="lantern_tower", large=130, haut=520, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour9": dict(numero=44, cousin="strata", large=180, haut=360, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour10": dict(numero=45, cousin="cascade", large=200, haut=320, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    # Towers as wide as several blocks: two by two (large1, 2, 4), or three in an L with a low one in its angle (large3).
    "large1": dict(numero=46, large=260, haut=620, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large2": dict(numero=47, large=300, haut=460, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large3": dict(numero=48, large=280, haut=820, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large4": dict(numero=49, large=240, haut=1000, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    # What gives the quarters of a city each a face of its own (recettes_<style>_quartiers.py): the port, industry, homes in
    # steps, gardens; the seat of power, homes, games. Blocks first, then towers, then the great ones.
    "port1": dict(numero=50, large=110, haut=70, toits=45, triangles=BLOC, fin=1.6, params={}),
    "port2": dict(numero=51, large=110, haut=80, toits=52, triangles=BLOC, fin=1.6, params={}),
    "cuves": dict(numero=52, large=110, haut=80, toits=48, triangles=BLOC, fin=1.6, params={}),
    # (Homes in steps, of cells: six that stand for one another, recettes_<style>_gradins.py.)
    "gradin1": dict(numero=53, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "gradin2": dict(numero=54, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "gradin3": dict(numero=95, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "gradin4": dict(numero=96, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "gradin5": dict(numero=97, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "gradin6": dict(numero=98, large=110, haut=90, toits=54, triangles=BLOC, fin=1.4, params={}),
    "parc": dict(numero=55, large=110, haut=95, toits=70, triangles=BLOC, fin=1.4, params={}),
    "centrale": dict(numero=57, large=150, haut=120, dessin=(240, 230, 46), toits=None, croute=50, triangles=TOUR, fin=3.0, params={}),
    "cheminees": dict(numero=58, large=60, haut=155, dessin=(110, 420, 46), toits=None, croute=52, triangles=TOUR, fin=2.5, params={}),
    "campanile": dict(numero=59, large=80, haut=380, toits=None, croute=60, triangles=TOUR, fin=2.0, params={}),
    "ruche": dict(numero=60, large=240, haut=290, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "palais": dict(numero=61, large=360, haut=190, toits=None, croute=60, triangles=REPERE, fin=5.0, params={}),
    "arene": dict(numero=62, large=320, haut=95, toits=None, croute=50, triangles=REPERE, fin=5.0, params={}),
    # A starport: a whole deck of the city, nine hundred metres and more across; people look at it from its own floor.
    # The control tower that goes with it, by itself among the blocks of the port.
    "tour_port": dict(numero=56, large=90, haut=260, toits=None, croute=48, triangles=(26000, 3000, 300), fin=2.0, params={}),
    "spatioport": dict(numero=88, large=960, haut=300, toits=None, croute=84, triangles=(120000, 24000, 2600), fin=5.0, params={}),
    "parc2": dict(numero=63, large=110, haut=95, toits=70, triangles=BLOC, fin=1.4, params={}),
    # More again: recettes_<style>_plus_blocs.py, for the styles that have them (flora_city.rs: `has_more`), and
    # recettes_<style>_plus_tours.py, for all.
    "bloc13": dict(numero=64, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc14": dict(numero=65, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc15": dict(numero=66, cousin="court", large=110, haut=90, toits=75, triangles=BLOC, fin=1.6, params={}),
    "bloc16": dict(numero=67, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc17": dict(numero=68, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc18": dict(numero=69, cousin="terrace", large=110, haut=100, toits=70, triangles=BLOC, fin=1.6, params={}),
    "bloc19": dict(numero=70, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc20": dict(numero=71, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc21": dict(numero=72, cousin="works", large=110, haut=85, toits=64, triangles=BLOC, fin=1.6, params={}),
    "bloc22": dict(numero=73, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "bloc23": dict(numero=74, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "bloc24": dict(numero=75, cousin="vaults", large=110, haut=95, toits=68, triangles=BLOC, fin=1.6, params={}),
    "tour11": dict(numero=76, cousin="deco", large=170, haut=940, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour12": dict(numero=77, cousin="deco", large=210, haut=640, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour13": dict(numero=78, cousin="twin", large=180, haut=700, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour14": dict(numero=79, cousin="fin", large=130, haut=980, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour15": dict(numero=80, cousin="arch", large=140, haut=420, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour16": dict(numero=81, cousin="lantern_tower", large=150, haut=480, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour17": dict(numero=82, cousin="strata", large=220, haut=300, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour18": dict(numero=83, cousin="cascade", large=240, haut=360, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "large5": dict(numero=84, large=260, haut=700, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large6": dict(numero=85, large=320, haut=380, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large7": dict(numero=86, large=280, haut=900, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large8": dict(numero=87, large=300, haut=540, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    # Small plates that hover beside the great towers: one sets down on them and goes over in a shuttle. Every style takes
    # these six from recettes.py, in its own matters. Their back (+y, the quay) looks at the tower.
    "plaque1": dict(numero=89, large=54, haut=20, toits=None, croute="air", triangles=(5000, 500, 60), fin=0.8, params={}),
    "plaque2": dict(numero=90, large=84, haut=20, toits=None, croute="air", triangles=(7000, 1000, 110), fin=0.9, params={}),
    "plaque3": dict(numero=91, large=36, haut=14, toits=None, croute="air", triangles=(3500, 420, 60), fin=0.6, params={}),
    "plaque4": dict(numero=92, large=58, haut=20, toits=None, croute="air", triangles=(6000, 800, 120), fin=0.8, params={}),
    "plaque5": dict(numero=93, large=80, haut=20, toits=None, croute="air", triangles=(6000, 700, 60), fin=0.9, params={}),
    "plaque6": dict(numero=94, large=34, haut=14, toits=None, croute="air", triangles=(4000, 600, 100), fin=0.6, params={}),
    # And again, for the styles that had tower11 to large8 before the others: recettes_<style>_nouvelles_tours.py.
    "tour19": dict(numero=99, cousin="deco", large=170, haut=940, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour20": dict(numero=100, cousin="twin", large=180, haut=700, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour21": dict(numero=101, cousin="fin", large=130, haut=980, toits=None, croute=72, triangles=TOUR, fin=3.0, params={}),
    "tour22": dict(numero=102, cousin="arch", large=140, haut=420, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour23": dict(numero=103, cousin="lantern_tower", large=150, haut=480, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "tour24": dict(numero=104, cousin="cascade", large=240, haut=360, toits=None, croute=72, triangles=TOUR, fin=2.5, params={}),
    "large9": dict(numero=105, large=260, haut=700, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "large10": dict(numero=106, large=300, haut=540, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
}

# More models of the speeder, the same silhouettes for every style, each dressed its own way (recettes.py). Their numbers are
# not of CityForm: in the program they are lists of the speeder (flora_city.rs: MODELS), which draws them all alike from afar.
for _n in range(7):
    SORTES[f"speeder{_n + 2}"] = dict(SORTES["speeder"], numero=1000 + _n)

# The blocks of the first style are full of ribs, vaults and drums, looked at from the squares: near, as many sides to
# what is round as it takes not to see them (Mason.sides), and the room for it.
for _n in ("court", "terrace", "works", "vaults", *(f"bloc{_i}" for _i in range(1, 13))):
    SORTES[_n]["faille"] = dict(triangles=(24000, 2000, 220), ronds=True)
for _s in ("faille", "beton"):
    SORTES["plaza"][_s] = dict(ronds=True)


# The four other towns of steel: their towers narrow and widen as their boards had it (the user chose them so), and they are
# simpler than the others.
ACIERS = ("monolithes", "articulees", "bastions", "falaises", "plancher")


def de(nom, style):
    """A kind as a style makes it."""
    # (The town on a floor puts its own houses, at their true size, in the place of any kind: town/plan/floored.rs knows which.)
    if style == "plancher":
        return SORTES[nom] | TAILLES.get(nom, {}) | (dict(autour=7) if SORTES[nom]["numero"] < 107 else {})
    if style in ACIERS:
        return SORTES[nom] | dict(triangles=(9000, 2600, 900))
    return {c: v for c, v in SORTES[nom].items() if c not in ("faille", "beton")} | SORTES[nom].get(style, {})


# The slab of the quarters of affairs (recettes_acier_dalle_sols.py, recettes_acier_dalle_lieux.py; `slab` in town/plan.rs), in steel
# alone so far: a floor laid between the towers, level with the deck. (107 to 114 are kept for the starports in the shape of a star.)
# First what goes down into the dark: its tiles, the walk along its edge (the void at -y). Then what is set on it, z = 0 the pavement: a
# footbridge along x, the podiums round the feet of towers (narrow, wide), shops, places with a monument, small things.
for _n, (_nom, _large, _haut, _tri, _fin) in enumerate((
    ("dalle1", 80, 90, (3500, 500, 40), 0.9), ("dalle2", 80, 90, (3500, 500, 40), 0.9), ("dalle3", 40, 90, (1200, 200, 30), 0.7), ("quai", 40, 90, (2600, 320, 40), 0.6),
    ("passerelle", 100, 12, (5000, 700, 70), 0.9), ("socle1", 90, 10, (9000, 1400, 140), 1.0), ("socle2", 200, 12, (14000, 2200, 220), 1.8),
    ("boutiques1", 72, 14, (14000, 2000, 220), 0.7), ("boutiques2", 72, 14, (14000, 2000, 220), 0.7), ("boutiques3", 72, 18, (14000, 2000, 220), 0.7),
    ("monument1", 90, 70, (9000, 1200, 160), 0.9), ("monument2", 90, 60, (9000, 1200, 160), 0.9), ("monument3", 90, 34, (9000, 1200, 160), 0.9), ("monument4", 80, 45, (9000, 1200, 160), 0.9),
    ("mobilier", 36, 9, (3500, 400, 40), 0.4), ("kiosque", 34, 9, (4500, 600, 70), 0.4), ("bouche", 36, 10, (4500, 600, 70), 0.4),
    # (The edges of what is some two metres higher or lower: the low side at -y, 2.4 m from floor to floor.)
    ("niveau_mur", 40, 4.8, (3500, 450, 90), 0.4), ("niveau_marches", 40, 4.8, (3500, 450, 90), 0.4), ("niveau_assises", 40, 4.8, (3500, 450, 90), 0.4),
)):
    SORTES[_nom] = dict(numero=115 + _n, large=_large, haut=_haut, toits=90 if _n < 4 else None, marche=True, **(dict(croute="air") if _nom == "passerelle" else {}), triangles=_tri, fin=_fin, params={})

# The statues of Malitia, in the town on a floor alone (sculta/statues.py says their sizes, eight times a woman's; the same in `natural`
# of flora_city.rs, in this order): the program sets each at the scale of its place.
STATUES = (
    ("sentinelle", 11.7, 26.4),
    ("appel", 15.9, 23.0),
    ("linceul", 7.6, 19.0),
)
for _n, (_nom, _large, _haut) in enumerate(STATUES):
    SORTES[f"statue_{_nom}"] = dict(numero=147 + _n, large=_large, haut=_haut, toits=None, marche=True, facettes=True, triangles=(5000, 3000, 1300), fin=2.5, params={})

# Those that must go from the widest, at their foot, to the finest (silhouette.py): all towers.
TOURS = [n for n, s in SORTES.items() if s["numero"] < 107 and s["triangles"] in (TOUR, MASSIF) or n in ("nave", "tour_port")]

# The files of a style, ville-<style>-<famille>.bin: one new building sends only its own again (flora_city.rs names them too).
FAMILLES = ("blocs", "tours", "quartiers", "gradins", "port", "petits")


def famille(nom):
    s = SORTES[nom]
    if nom.startswith("gradin"):
        return "gradins"
    if nom in ("port1", "port2", "spatioport", "tour_port"):
        return "port"
    if nom in ("cuves", "parc", "parc2", "centrale", "cheminees", "campanile", "ruche", "palais", "arene") or 115 <= s["numero"] < 1000:
        return "quartiers"
    if s["toits"]:
        return "blocs"
    return "tours" if s["triangles"] in (TOUR, MASSIF, REPERE) else "petits"
